"""A prospective epoch changes new Nodes without changing saved v5 evidence."""
# ruff: noqa: S101
from dataclasses import replace
from types import SimpleNamespace

import pytest
import yaml
from greedylore_autoresearch_grader.communication import evaluate_communication
from greedylore_autoresearch_grader.contract import EvalContract
from greedylore_autoresearch_grader.grader import score_results
from greedylore_autoresearch_grader.prospective_policy import apply, load
from test_final_contract import final_contract
from test_prospective_policy import policy
from test_workflow_state import root_run as root_run  # noqa: F401


def install(coral, contract, *, grandfathered=('N000', 'N001')):
    policy(coral, base_contract_hash=contract.contract_hash,
           grandfathered_nodes=list(grandfathered))
    return load(coral, 'N002')


@pytest.fixture
def legacy(tmp_path):
    current = final_contract(tmp_path)
    raw = yaml.safe_load(current.path.read_text())
    raw['schema_version'] = 5
    raw.pop('communication')
    raw['quality']['max_relative_eval_loss'] = 1.05
    raw['vision']['max_accuracy_drop_pp'] = 1.0
    current.path.write_text(yaml.safe_dump(raw))
    return EvalContract.load(current.path)


def test_v5_quality_profiles_do_not_enable_communication(tmp_path, legacy):
    from greedylore_autoresearch_grader.efficiency import build_timing_command
    from greedylore_autoresearch_grader.quality import build_quality_command
    install(tmp_path, legacy)
    old, _ = apply(tmp_path, 'N001', legacy)
    new, active = apply(tmp_path, 'N002', legacy)
    assert old is legacy and old.policy_identity is None
    assert new.contract_hash == old.contract_hash and new.raw['schema_version'] == 5
    assert old.raw['quality']['max_relative_eval_loss'] == 1.05
    assert new.raw['quality']['max_relative_eval_loss'] == 1.04
    assert old.quality['resnet18_cifar100_muon']['max_accuracy_drop_pp'] == 1.0
    assert new.quality['resnet18_cifar100_muon']['max_accuracy_drop_pp'] == 0.75
    assert all('communication' not in profile for profile in new.quality.values())
    assert all('communication' not in cell for cell in new.efficiency.cells.values())
    for node, contract in [('N001', old), ('N002', new)]:
        assert evaluate_communication(contract, {}, tmp_path, mode='research', node_id=node) is None
    for profile in new.quality.values():
        launch = build_quality_command(profile, tmp_path, tmp_path / 'output', (0, 1, 2, 3))
        assert 'LD_PRELOAD' not in launch.env
        assert not any(key.startswith('CORAL_COMMUNICATION') for key in launch.env)
    for cell in new.efficiency.cells.values():
        launch = build_timing_command(cell, 0, tmp_path, tmp_path / 'output', (0, 1, 2, 3))
        assert 'LD_PRELOAD' not in launch.env
        assert not any(key.startswith('CORAL_COMMUNICATION') for key in launch.env)
    assert new.policy_identity['policy_hash'] == active.policy_hash


@pytest.mark.parametrize('loss,accuracy,expected', [(3.12, 74.25, True), (3.121, 74.25, False), (3.12, 74.24, False)])
def test_final_scoring_uses_language_and_vision_overlay(tmp_path, legacy, loss, accuracy, expected):
    install(tmp_path, legacy)
    contract, _ = apply(tmp_path, 'N002', legacy)
    quality = {name: {'final_eval_loss': loss} for name in ('llama60m_adamw', 'llama130m_muon')}
    quality['resnet18_cifar100_muon'] = {'final_validation_accuracy': accuracy, 'split_sha256': 'split'}
    reference = {'quality': {'workloads': {
        'llama60m_adamw': {'final_eval_loss': 3.0}, 'llama130m_muon': {'final_eval_loss': 3.0},
        'resnet18_cifar100_muon': {'final_validation_accuracy': 75.0, 'split_sha256': 'split'}}},
        'efficiency': {'cells': {name: {'mean_iteration_seconds': 1.0} for name in contract.efficiency.cells}}}
    report = evaluate_communication(contract, {}, tmp_path, mode='research', node_id='N002')
    bundle = score_results('research', quality,
        {name: {'mean': .5, 'relative_spread': .01} for name in contract.efficiency.cells}, reference,
        contract_hash=contract.contract_hash, comparable=True, evidence_paths=[],
        max_relative_eval_loss=contract.raw['quality']['max_relative_eval_loss'],
        quality_profiles=contract.quality, communication=report, policy_identity=contract.policy_identity)
    assert 'communication_gate' not in bundle.scores
    assert bool(bundle.scores['quality_gate'].value) is expected
    assert bundle.metadata['policy_hash'] == contract.policy_identity['policy_hash']
    old = score_results('research', quality,
        {name: {'mean': .5, 'relative_spread': .01} for name in legacy.efficiency.cells}, reference,
        contract_hash=legacy.contract_hash, comparable=True, evidence_paths=[],
        max_relative_eval_loss=legacy.raw['quality']['max_relative_eval_loss'], quality_profiles=legacy.quality)
    assert old.scores['quality_gate'].value == 1
    assert 'policy_hash' not in old.metadata


@pytest.mark.parametrize('quality_pass,identity,allowed', [(True, True, True), (False, True, False), (True, False, False)])
def test_v5_nomination_requires_quality_policy_identity_but_no_communication(tmp_path, legacy, quality_pass, identity, allowed):
    from test_research_record import initialize, record
    r = record(tmp_path)
    (r.store.coral_dir / 'private/eval_contract.yaml').write_text(legacy.path.read_text())
    active = install(r.store.coral_dir, legacy, grandfathered=('N000',))
    initialize(r)
    r.begin(1, 'b' * 40, 'begin')
    observation = {'status': 'completed', 'eligible': True, 'quality_pass': quality_pass}
    if identity:
        observation.update(active.identity)
    r.observe(1, observation, 'observed')
    if allowed:
        assert r.freeze(1, 'supported', 'freeze')['frozen']
    else:
        with pytest.raises(ValueError, match='policy|eligible'):
            r.freeze(1, 'unsupported', 'freeze')


def test_final_cache_rejects_prior_policy_result(tmp_path, legacy):
    from autoresearch.staged_execution import Execution
    install(tmp_path, legacy)
    execution = Execution.__new__(Execution)
    execution.coral = tmp_path
    execution.host = SimpleNamespace(node_id='N002')
    effective = execution._effective_contract(legacy)
    job = {'canonical': {'contract_hash': legacy.contract_hash, **effective.policy_identity},
           'workload': 'llama60m_adamw'}
    result = {'status': 'completed', 'contract_hash': legacy.contract_hash,
              'world_size': 4, 'update_step': effective.quality['llama60m_adamw']['stop_after_steps'],
              'final_eval_loss': 3.0}
    with pytest.raises(ValueError, match='policy'):
        execution._validate_final_quality(result, job, effective)
    result.update(effective.policy_identity)
    execution._validate_final_quality(result, job, effective)
    assert execution._effective_contract(replace(legacy)).policy_identity == effective.policy_identity


@pytest.mark.parametrize('grandfathered', [True, False])
def test_submission_binds_policy_without_requiring_instrumented_runners(tmp_path, legacy, grandfathered):
    from autoresearch.submission import validate_submission
    from test_submission import _git, _repo, _submission, _write_node_spec
    repo, base = _repo(tmp_path)
    (repo / 'submission.yaml').write_text(yaml.safe_dump(_submission(base)))
    _git(repo, 'add', 'submission.yaml')
    _git(repo, 'commit', '-m', 'candidate without instrumentation')
    coral = tmp_path / '.coral'
    _write_node_spec(coral, base)
    install(coral, legacy, grandfathered=('N000', 'N023') if grandfathered else ('N000',))
    metadata = validate_submission(_git(repo, 'rev-parse', 'HEAD'), {
        'worktree': str(repo), 'coral_dir': str(coral), 'contract_path': str(legacy.path),
        'parent_hash': base, 'island_id': None})
    assert ('policy_hash' in metadata) is not grandfathered
    assert metadata['contract_hash'] == legacy.contract_hash


def test_reconcile_publishes_active_quality_policy(root_run):
    import json

    from autoresearch.state import WorkflowStore
    policy(root_run, base_contract_hash='a' * 64)
    store = WorkflowStore(root_run)
    store.reconcile(1, 0)
    public = json.loads((store.notes_root / 'toolkit/evaluation_policy.json').read_text())
    assert public['grandfathered_nodes'] == ['N000', 'N001']
    assert public['communication_enabled'] is False
    assert public['quality']['max_relative_eval_loss'] == 1.04
