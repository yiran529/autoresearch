"""Communication budgets remain gates across scoring and fixed-Root lookup."""
# ruff: noqa: S101
import json
from copy import deepcopy

import pytest
from greedylore_autoresearch_grader.communication import (
    ACCOUNTING,
    evaluate_communication,
    fixed_root,
)
from greedylore_autoresearch_grader.grader import score_results
from test_final_contract import final_contract

from coral.hub.attempts import write_attempt
from coral.types import Attempt

ROOT_SHA = 'a' * 40


@pytest.fixture
def protocol(tmp_path):
    return final_contract(tmp_path)


def measurements(contract, amount=100):
    result = {'quality': {}, 'timing': {}}
    for phase, profiles in [('quality', contract.quality), ('timing', contract.efficiency.cells)]:
        for name, profile in profiles.items():
            start = profile['warmup_iterations'] if phase == 'timing' else 0
            end = start + profile['measured_iterations'] if phase == 'timing' else profile['stop_after_steps']
            row = dict(accounting=ACCOUNTING, contract_hash=contract.contract_hash, workload=name,
                       phase=phase, start_step=start, end_step=end,
                       world_size=contract.hardware.gpu_count, modeled_bytes=amount)
            result[phase][name] = [deepcopy(row), deepcopy(row)] if phase == 'timing' else row
    return result


def save_attempt(coral, contract, sha, *, node='N000', mode='research', amount=100, **metadata):
    report = {'passed': True, 'measurements': measurements(contract, amount)}
    attempt = Attempt(sha, f'{mode}-{node}', 'fixture', 10.0, 'baseline', None,
                      '2026-01-01T00:00:00Z', metadata={
                          'node_id': node, 'mode': mode, 'contract_hash': contract.contract_hash,
                          'budget_class': 'real', 'performance_eligible': True,
                          'communication': report, **metadata})
    write_attempt(coral, attempt)
    return attempt


def pin_root(coral, sha=ROOT_SHA):
    path = coral / 'private/autoresearch_state.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({'nodes': {'N000': {'research': {'selected_sha': sha}},
                                       'N001': {'research': {'selected_sha': 'b' * 40}}}}))


def scored(contract, report, mode='research'):
    quality = {'llama60m_adamw': {'final_eval_loss': 1.0},
               'llama130m_muon': {'final_eval_loss': 1.0},
               'resnet18_cifar100_muon': {'final_validation_accuracy': 99.0, 'split_sha256': 'same'}}
    reference = {'quality': {'workloads': {
        'llama60m_adamw': {'final_eval_loss': 3.0}, 'llama130m_muon': {'final_eval_loss': 3.0},
        'resnet18_cifar100_muon': {'final_validation_accuracy': 75.0, 'split_sha256': 'same'}}},
        'efficiency': {'cells': {name: {'mean_iteration_seconds': 1.0}
                                  for name in contract.efficiency.cells}}}
    timing = {name: {'mean': .1, 'relative_spread': .01} for name in contract.efficiency.cells}
    return score_results(mode, quality if mode == 'research' else {}, timing, reference,
                         contract_hash=contract.contract_hash, comparable=True, evidence_paths=[],
                         quality_profiles=contract.quality, communication=report)


@pytest.mark.parametrize('mode', ['research', 'engineering'])
@pytest.mark.parametrize('report', [None, {'passed': False, 'checks': [], 'measurements': {}}])
def test_missing_or_failed_communication_prevents_excellent_candidate_scoring(protocol, mode, report):
    bundle = scored(protocol, report, mode)
    assert bundle.scores['efficiency_score'].value == pytest.approx(10)
    if mode == 'research':
        assert bundle.scores['quality_gate'].value == 1
    assert bundle.scores['communication_gate'].value == 0
    assert bundle.aggregated == 0
    assert bundle.metadata['performance_eligible'] is False
    assert bundle.metadata['failure_class'] == 'candidate'
    assert 'communication_gate_failed' in bundle.metadata['ineligibility_reasons']


@pytest.mark.parametrize('mode', ['research', 'engineering'])
def test_actual_passing_budget_report_preserves_quality_and_efficiency_gate(protocol, tmp_path, mode):
    pin_root(tmp_path)
    save_attempt(tmp_path, protocol, ROOT_SHA)
    report = evaluate_communication(protocol, measurements(protocol), tmp_path,
                                    mode=mode, node_id='N002', commit_hash='c' * 40)
    bundle = scored(protocol, report, mode)
    assert report['passed'] and bundle.scores['communication_gate'].value == 1
    assert bundle.aggregated == pytest.approx(10)
    assert bundle.metadata['performance_eligible'] is True
    assert bundle.metadata['communication'] == report


@pytest.mark.parametrize('mode,node,allowed', [
    ('research', 'N000', True), ('engineering', 'N000', False), ('research', 'N001', False),
])
def test_only_fresh_root_research_can_self_baseline(protocol, tmp_path, mode, node, allowed):
    report = evaluate_communication(protocol, measurements(protocol), tmp_path,
                                    mode=mode, node_id=node, commit_hash=ROOT_SHA)
    assert report['passed'] is allowed
    if allowed:
        assert report['reference'] == {'commit_hash': ROOT_SHA, 'contract_hash': protocol.contract_hash,
                                       'bootstrap': True}
    else:
        assert report['reference'] is None
        assert all(check['reason'] == 'communication_evidence_missing_or_mismatched'
                   for check in report['checks'])


def test_root_lookup_uses_pinned_research_not_newer_parent_or_engineering(protocol, tmp_path):
    pin_root(tmp_path)
    root = save_attempt(tmp_path, protocol, ROOT_SHA, amount=100)
    save_attempt(tmp_path, protocol, 'b' * 40, node='N001', amount=10000)
    save_attempt(tmp_path, protocol, 'c' * 40, mode='engineering', amount=10000)
    save_attempt(tmp_path, protocol, 'd' * 40, amount=10000)
    reference, identity = fixed_root(tmp_path, protocol.contract_hash)
    assert reference == root.metadata['communication']['measurements']
    assert identity == {'commit_hash': ROOT_SHA, 'contract_hash': protocol.contract_hash}
    report = evaluate_communication(protocol, measurements(protocol, 200), tmp_path,
                                    mode='research', node_id='N002', commit_hash='e' * 40)
    assert not report['passed']
    assert all(check['reason'] == 'communication_budget_exceeded' for check in report['checks'])


@pytest.mark.parametrize('metadata', [
    {'archived': True}, {'budget_class': 'tune'},
    {'contract_hash': 'other'}, {'communication': {'passed': False}},
])
def test_invalid_pinned_root_cannot_be_replaced_with_another_attempt(protocol, tmp_path, metadata):
    pin_root(tmp_path)
    save_attempt(tmp_path, protocol, ROOT_SHA, **metadata)
    save_attempt(tmp_path, protocol, 'b' * 40)
    assert fixed_root(tmp_path, protocol.contract_hash) == (None, None)
    report = evaluate_communication(protocol, measurements(protocol), tmp_path,
                                    mode='research', node_id='N002', commit_hash='c' * 40)
    assert not report['passed'] and report['reference'] is None


@pytest.mark.parametrize('communication_pass', [False, True])
def test_cached_eligible_timing_cannot_override_development_communication_gate(communication_pass):
    from autoresearch.staged_timing import eligible
    sha = 'a' * 40
    row = {'status': 'completed', 'code_sha': sha,
           'observations': [{'quality_pass': True, 'communication_pass': communication_pass}],
           'timings': [{'sha': sha, 'result': {'status': 'completed', 'performance_eligible': True}}]}
    assert eligible(row) is communication_pass


def test_quality_failed_fixed_root_still_defines_communication_budget(protocol, tmp_path):
    pin_root(tmp_path)
    root = save_attempt(tmp_path, protocol, ROOT_SHA, performance_eligible=False,
                        ineligibility_reasons=['quality_gate_failed'])
    reference, identity = fixed_root(tmp_path, protocol.contract_hash)
    assert reference == root.metadata['communication']['measurements']
    assert identity['commit_hash'] == ROOT_SHA


def test_noniterative_root_without_selected_sha_uses_only_root_research(protocol, tmp_path):
    pin_root(tmp_path, sha=None)
    path = tmp_path / 'private/autoresearch_state.json'
    state = json.loads(path.read_text())
    state['nodes']['N000']['research'] = {'status': 'completed'}
    path.write_text(json.dumps(state))
    root = save_attempt(tmp_path, protocol, ROOT_SHA)
    save_attempt(tmp_path, protocol, 'b' * 40, node='N001', amount=10000)
    save_attempt(tmp_path, protocol, 'c' * 40, mode='engineering', amount=10000)
    reference, identity = fixed_root(tmp_path, protocol.contract_hash)
    assert reference == root.metadata['communication']['measurements']
    assert identity['commit_hash'] == ROOT_SHA
