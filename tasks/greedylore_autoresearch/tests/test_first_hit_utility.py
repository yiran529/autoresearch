"""Contract and host scoring for the first-hit Research protocol."""
# ruff: noqa: S101
from pathlib import Path

import pytest
import yaml
from greedylore_autoresearch_grader.contract import ContractError, EvalContract
from greedylore_autoresearch_grader.grader import score_results

TASKDATA = Path(__file__).resolve().parents[1] / 'taskdata'
WORKLOADS = ('llama130m_muon', 'llama60m_adamw')


@pytest.fixture
def v7_config(tmp_path):
    raw = yaml.safe_load((TASKDATA / 'eval_contract_v7.yaml').read_text())
    for name in WORKLOADS:
        raw['utility']['communication']['targets'][name]['target_loss'] = 3.5
    raw['data'].update(c4_path=str(tmp_path), tokenizer_path=str(tmp_path))
    raw['vision']['data_path'] = str(tmp_path)
    return raw


def load(tmp_path, raw):
    path = tmp_path / 'eval_contract.yaml'
    path.write_text(yaml.safe_dump(raw))
    return EvalContract.load(path)


def test_new_contract_freezes_targets_only_for_language_workloads(tmp_path, v7_config):
    contract = load(tmp_path, v7_config)
    assert contract.utility_version == 'root-loss-bytes-timing-v1'
    assert contract.quality[WORKLOADS[0]]['communication_first_hit']['target_loss'] == 3.5
    assert contract.quality[WORKLOADS[1]]['communication_first_hit']['eval_every'] == 500
    assert 'communication_first_hit' not in contract.quality['resnet18_cifar100_muon']
    assert not any('communication' in cell for cell in contract.efficiency.cells)
    v7_config['utility']['communication']['targets'][WORKLOADS[0]]['target_loss'] = 3.55
    changed = load(tmp_path, v7_config)
    assert changed.contract_hash != contract.contract_hash
    assert changed.quality[WORKLOADS[0]]['communication_first_hit']['policy_hash'] != (
        contract.quality[WORKLOADS[0]]['communication_first_hit']['policy_hash'])


@pytest.mark.parametrize(('field', 'value'), [('target_loss', None), ('target_loss', True),
                                               ('target_loss', float('nan')), ('eval_every', 4000)])
def test_new_contract_rejects_unset_target_or_no_post_compression_checkpoint(tmp_path, v7_config, field, value):
    v7_config['utility']['communication']['targets'][WORKLOADS[0]][field] = value
    with pytest.raises(ContractError, match=field):
        load(tmp_path, v7_config)


def measurement(profile, *, amount=100, step=2000, loss=3.4):
    policy = profile['communication_first_hit']
    return {
        'contract_hash': profile['contract_hash'], 'accounting': 'collective-ring-bytes-v1',
        'workload': profile['name'], 'phase': 'quality', 'world_size': profile['gpu_count'],
        'start_step': 0, 'end_step': profile['stop_after_steps'], 'modeled_bytes': 200,
        'policy_hash': policy['policy_hash'], 'target_loss': policy['target_loss'],
        'end_validation_loss': 3.3,
        'first_hit': {'step': step, 'loss': loss, 'modeled_bytes': amount} if step is not None else None,
    }


@pytest.fixture
def scoring_inputs(tmp_path, v7_config):
    contract = load(tmp_path, v7_config)
    profiles = contract.quality
    cells = contract.efficiency.cells
    hw = {'gpu_uuids': ['a', 'b', 'c', 'd'], 'gpu_names': ['A100'] * 4,
          'topology_fingerprint': 'x', 'numa_nodes': [0] * 4, 'nccl_env': {}}
    protocol = {'measured_iterations': 400, 'reference_window_matches': True}
    quality = {name: {'final_eval_loss': 3.3, 'communication': measurement(profiles[name], amount=80)}
               for name in WORKLOADS}
    vision = 'resnet18_cifar100_muon'
    quality[vision] = {'final_validation_accuracy': 69.25, 'split_sha256': 'split'}
    dense_reference = {
        'quality': {'workloads': {**{name: {'final_eval_loss': 3.25} for name in WORKLOADS},
                                   vision: {'final_validation_accuracy': 70.0, 'split_sha256': 'split'}}},
        'efficiency': {'cells': {name: {'mean_iteration_seconds': 0.11} for name in cells}},
    }
    root_reference = {
        'commit_hash': 'root', 'quality_anchor': 'root', 'contract_hash': contract.contract_hash,
        'quality': {name: 3.35 for name in WORKLOADS},
        'timing': dict.fromkeys(cells, 0.12),
        'communication': {name: {**measurement(profiles[name]), 'end_validation_loss': 3.35} for name in WORKLOADS},
        'timing_protocol': protocol.copy(), 'hardware_comparison': {'candidate': hw},
    }
    return dict(
        mode='research', quality=quality,
        timing={name: {'mean': 0.06 if name.endswith('bf16') else 0.12, 'relative_spread': 0} for name in cells},
        reference=dense_reference, contract_hash=contract.contract_hash, comparable=True, evidence_paths=[],
        max_relative_eval_loss=1.04, hardware_comparison={'candidate': hw, 'warnings': [], 'status': 'comparable'},
        quality_profiles=profiles, utility_reference=root_reference, utility_version=contract.utility_version,
        timing_protocol=protocol, performance_eligible=True)


def test_research_uses_each_first_hit_ratio_and_all_three_utility_terms(scoring_inputs):
    import math

    bundle = score_results(**scoring_inputs)
    expected = -7 * (3.3 - 3.35) - 0.30 * math.log(0.8) + 0.10 * math.log(2) / 2
    utility = bundle.metadata['utility']
    assert utility['eligible'] is True
    assert utility['log_value'] == pytest.approx(expected)
    assert bundle.aggregated == pytest.approx(math.exp(expected))
    assert bundle.scores['root_utility'].value == bundle.aggregated
    assert bundle.scores['communication_gate'].value == 1
    assert bundle.scores['resnet18_quality_pass'].value == 1


@pytest.mark.parametrize(('fault', 'reason'), [
    ('not_reached', 'target_not_reached'),
    ('missing', 'invalid_or_missing_candidate_evidence'),
    ('root_too_early', 'root_target_reached_before_compression'),
    ('over_budget', 'communication_budget_exceeded'),
])
def test_one_language_failure_disqualifies_even_if_other_language_uses_less(scoring_inputs, fault, reason):
    first, second = WORKLOADS
    quality = scoring_inputs['quality']
    good = quality[second]['communication']
    good['first_hit']['modeled_bytes'] = 10
    bad = quality[first]['communication']
    if fault == 'not_reached':
        bad['first_hit'] = None
        bad['end_validation_loss'] = quality[first]['final_eval_loss'] = 3.6
    elif fault == 'missing':
        quality[first]['communication'] = None
    elif fault == 'root_too_early':
        scoring_inputs['utility_reference']['communication'][first]['first_hit']['step'] = 1000
    else:
        bad['first_hit']['modeled_bytes'] = 106
    result = score_results(**scoring_inputs)
    assert result.metadata['communication']['checks'][0]['reason'] == reason
    assert result.metadata['communication']['checks'][1]['passed']
    assert result.metadata['utility']['value'] is None
    assert result.metadata['performance_eligible'] is False


@pytest.mark.parametrize(('fault', 'reason'), [('quality', 'quality_gate_failed'),
    ('hardware', 'incomparable_root_hardware'), ('empty_gpus', 'invalid_or_missing_timing_hardware'),
    ('window', 'reference_window_mismatch'),
    ('timing', 'timing_evidence_unconfirmed'), ('inherited', 'inherited_quality')])
def test_official_utility_requires_end_quality_and_comparable_measured_evidence(scoring_inputs, fault, reason):
    if fault == 'quality':
        scoring_inputs['quality']['resnet18_cifar100_muon']['final_validation_accuracy'] = 69.24
    elif fault in {'hardware', 'empty_gpus'}:
        changed = {
            'hardware': {'gpu_names': ['V100'] * 4},
            'empty_gpus': {'gpu_uuids': [], 'gpu_names': [], 'numa_nodes': []},
        }
        scoring_inputs['utility_reference']['hardware_comparison'] = {
            'candidate': {**scoring_inputs['hardware_comparison']['candidate'], **changed[fault]}}
    elif fault == 'window':
        scoring_inputs['utility_reference']['timing_protocol']['measured_iterations'] = 800
    elif fault == 'timing':
        scoring_inputs['performance_eligible'] = False
    else:
        scoring_inputs['mode'] = 'engineering'
        scoring_inputs['inherited_quality'] = {name: 3.3 for name in WORKLOADS}
        scoring_inputs['quality'] = {}
    bundle = score_results(**scoring_inputs)
    assert bundle.metadata['utility']['value'] is None
    assert bundle.metadata['utility']['reason'] == reason
    assert bundle.scores['root_utility'].value is None
    if fault == 'inherited':
        assert bundle.aggregated == bundle.scores['efficiency_score'].value
        assert bundle.metadata['performance_eligible'] is True


def test_qualified_root_bootstrap_normalizes_to_one(scoring_inputs):
    scoring_inputs.update(utility_reference=None, utility_bootstrap_sha='pinned-root')
    bundle = score_results(**scoring_inputs)
    assert bundle.aggregated == 1.0
    assert bundle.metadata['utility']['reference']['commit_hash'] == 'pinned-root'
    assert bundle.metadata['utility']['reference']['bootstrap'] is True


def test_candidate_early_hit_and_dense_timing_mismatch_can_still_beat_the_root(scoring_inputs):
    scoring_inputs['quality'][WORKLOADS[0]]['communication']['first_hit']['step'] = 1000
    scoring_inputs['hardware_comparison']['dense_timing_comparable'] = False
    scoring_inputs['timing_protocol']['reference_window_matches'] = False
    bundle = score_results(**scoring_inputs)
    assert bundle.metadata['utility']['eligible'] is True
    assert bundle.scores['efficiency_score'].value is None


@pytest.mark.parametrize('provenance', [
    {'topology_fingerprint': 'different', 'numa_nodes': [1] * 4},
    {'topology_fingerprint': '', 'numa_nodes': [None] * 4},
    {},
])
def test_official_utility_allows_different_or_missing_topology_provenance(scoring_inputs, provenance):
    root_env = scoring_inputs['utility_reference']['hardware_comparison']['candidate']
    root_env = {key: value for key, value in root_env.items()
                if key not in {'topology_fingerprint', 'numa_nodes'}}
    scoring_inputs['utility_reference']['hardware_comparison']['candidate'] = {**root_env, **provenance}
    bundle = score_results(**scoring_inputs)
    assert bundle.metadata['utility']['eligible'] is True
    assert bundle.metadata['comparability'] == 'comparable'
    assert not bundle.feedback


def test_communication_gate_includes_the_exact_ratio_limit(scoring_inputs):
    scoring_inputs['quality'][WORKLOADS[0]]['communication']['first_hit']['modeled_bytes'] = 105
    bundle = score_results(**scoring_inputs)
    assert bundle.metadata['communication']['checks'][0]['ratios'] == [1.05]
    assert bundle.metadata['utility']['eligible'] is True


def test_incomplete_evidence_preserves_available_loss_and_byte_components(scoring_inputs):
    del scoring_inputs['quality'][WORKLOADS[1]]
    scoring_inputs['timing'] = {}
    bundle = score_results(**scoring_inputs)
    assert bundle.aggregated is None
    assert bundle.metadata['utility']['reason'] == 'incomplete_final_evidence'
    assert bundle.metadata['utility']['loss_deltas'][WORKLOADS[0]] == pytest.approx(-0.05)
    assert bundle.metadata['communication']['checks'][0]['passed'] is True


def test_staged_publication_reads_same_contract_pinned_root_and_displays_utility(tmp_path, v7_config, scoring_inputs):
    import json
    from types import SimpleNamespace

    from autoresearch.evaluation import refresh_node_evaluation
    from autoresearch.staged_execution import Execution
    from greedylore_autoresearch_grader.utility import load_utility_reference

    from coral.hub.attempts import read_attempt, write_attempt
    from coral.types import Attempt, Score, ScoreBundle

    contract = load(tmp_path, v7_config)
    root_sha, engineering_sha, candidate_sha = ('a' * 40, 'b' * 40, 'c' * 40)
    coral = tmp_path / '.coral'
    private = coral / 'private'
    private.mkdir(parents=True)
    (private / 'eval_contract.yaml').write_bytes(contract.path.read_bytes())
    state = {'nodes': {'N000': {'research': {'selected_sha': root_sha}}, 'N001': {'research': {}}}}
    (private / 'autoresearch_state.json').write_text(json.dumps(state))

    scoring_inputs.update(utility_bootstrap_sha=root_sha, utility_reference=None)
    root = score_results(**scoring_inputs)
    for mode, node, sha, bundled in [
        ('research', 'N000', root_sha, root),
        ('engineering', 'N000', engineering_sha, root),
    ]:
        write_attempt(coral, Attempt(sha, 'agent', 'test', bundled.aggregated, 'baseline', None,
            '2026-01-01T00:00:00Z', metadata={**bundled.metadata, 'mode': mode, 'node_id': node,
                                             'budget_class': 'real', 'scores': bundled.to_dict()['scores']}))
    actual, bootstrap = load_utility_reference(contract, coral, 'engineering', node_id='N001', commit_hash=candidate_sha)
    assert bootstrap is None
    assert actual['commit_hash'] == root_sha
    assert actual['timing']['350m_adamw_bf16'] == 0.06
    assert actual['communication'][WORKLOADS[0]]['first_hit']['modeled_bytes'] == 80

    backend = object.__new__(Execution)
    backend.coral = coral
    backend.artifacts = SimpleNamespace(path=lambda node, value: coral / 'public' / node / value)
    backend._grader = lambda *_args: SimpleNamespace(_load_references=lambda _: scoring_inputs['reference'])
    canonical = {'mode': 'research', 'node_id': 'N001', 'contract_hash': contract.contract_hash,
                 'timing_declaration': {'period_steps': None}}
    quality = scoring_inputs['quality']
    row = {'id': 1, 'code_sha': candidate_sha, 'observations': [quality[WORKLOADS[0]]]}
    timing_bundle = ScoreBundle(
        scores={f'{precision}_timing_{metric}': Score(value, f'{precision}_timing_{metric}')
                for precision, value in [('bf16', 0.06), ('fp32', 0.12)]
                for metric, value in [('mean', value), ('spread', 0.0)]},
        aggregated=1.0,
        metadata={'performance_eligible': True, 'comparability': 'comparable',
                  'timing_protocol': scoring_inputs['timing_protocol'],
                  'hardware_comparison': scoring_inputs['hardware_comparison']},
    )
    stages = {'timing': [{'result': {'bundle': timing_bundle.to_dict()}}],
              **{name: [{'result': quality[name]}] for name in contract.final_workloads}}
    staged_state = {'jobs': {'formal': {'sha': candidate_sha, 'canonical': canonical,
                                       'request_id': 'formal', 'kind': 'final_timing'}},
                    'transfer': {'status': 'completed'}, 'final_evaluation': {'components': stages}}
    host = SimpleNamespace(
        node_id='N001', agent_id='agent',
        record=SimpleNamespace(read=lambda: {'iterations': [row], 'origin': {'parent_commit': root_sha}}),
        store=SimpleNamespace(coral_dir=coral, _load_unlocked=lambda: state,
                              _save_unlocked=lambda value: None, advance=lambda: None),
        _read=lambda: staged_state, validate_candidate=lambda sha: canonical,
    )

    backend.host = host
    backend.finish(host, 1)

    attempt = read_attempt(coral, candidate_sha)
    assert attempt.score == 1.0
    assert attempt.metadata['utility']['reference']['commit_hash'] == root_sha
    assert attempt.metadata['utility']['eligible'] is True
    report = refresh_node_evaluation('N001', [attempt], coral / 'public/eval_logs')
    assert 'Root-normalized Research utility' in report
    assert 'Advisory utility' not in report
    assert 'Modeled training bytes through the first scheduled validation hit' in report
