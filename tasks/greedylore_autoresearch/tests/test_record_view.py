"""Agent records retain decisions while exact details remain independently readable."""
# ruff: noqa: S101
import copy
import json

import pytest
from test_research_record import initialize, record


def test_public_observation_keeps_failure_and_metrics_without_checkpoint_inventory(tmp_path):
    r = record(tmp_path)
    initialize(r)
    r.begin(1, 'b' * 40, 'run1')
    observation = {'status': 'infra_failed', 'quality_pass': False,
                   'final_eval_loss': 3.7, 'reason': 'worker interrupted',
                   'diagnostic_checkpoint': {'config': {'layers': list(range(1000))},
                     'model_layout': ['weight'] * 1000, 'files': {'rank0.pt': {'sha256': 'x'}},
                     'limitations': ['optimizer state missing'], 'status': 'incomplete'}}
    original = copy.deepcopy(observation)
    r.observe(1, observation, 'obs1')
    full = r.read()['iterations'][0]['observations'][0]
    public = json.loads(r.public.read_text())['iterations'][0]['observations'][0]
    assert full == original and observation == original
    assert public['reason'] == 'worker interrupted'
    assert public['quality_pass'] is False and public['final_eval_loss'] == 3.7
    assert public['diagnostic_checkpoint'] == {
        'limitations': ['optimizer state missing'], 'status': 'incomplete'}
    ref = public['detail_ref']
    from autoresearch.record_view import verify_detail
    assert json.loads(verify_detail(r.store.coral_dir / 'public', ref)) == original
    assert len(json.dumps(public)) < len(json.dumps(original)) / 5
    r.decide(1, 'stop', 'Infrastructure is not an algorithm result.', 'stop')
    published = r.public.read_bytes()
    r.publish()
    assert r.public.read_bytes() == published
    assert json.loads(r.public.read_text())['iterations'][0]['decisions'][0]['reason'].startswith('Infrastructure')


def test_detail_tampering_is_not_silently_overwritten_on_republication(tmp_path):
    r = record(tmp_path)
    initialize(r)
    r.begin(1, 'b' * 40, 'run1')
    r.observe(1, {'status': 'failed', 'diagnostic_checkpoint': {'config': {'x': 1}}}, 'obs')
    value = json.loads(r.public.read_text())['iterations'][0]['observations'][0]
    path = r.store.coral_dir / 'public' / value['detail_ref']
    path.write_text('{}')
    with pytest.raises(ValueError, match='detail'):
        r.publish()


def test_detail_reader_rejects_escape_symlink_and_content_mismatch(tmp_path):
    from autoresearch.record_view import verify_detail
    public = tmp_path / 'public'
    public.mkdir()
    for ref in ('../private/a.json', '/tmp/a.json', 'notes/nodes/N001/research_details/../a.json'):
        with pytest.raises(ValueError):
            verify_detail(public, ref)
    path = public / ('notes/nodes/N001/research_details/' + 'a' * 64 + '.json')
    path.parent.mkdir(parents=True)
    path.write_text('{}')
    with pytest.raises(ValueError, match='detail'):
        verify_detail(public, str(path.relative_to(public)))
    path.unlink()
    target = tmp_path / 'target.json'
    target.write_text('{}')
    path.symlink_to(target)
    with pytest.raises(ValueError):
        verify_detail(public, str(path.relative_to(public)))


def test_engineer_accepts_projected_v4_and_rejects_missing_detail(tmp_path):
    r = record(tmp_path)
    initialize(r)
    r.begin(1, 'b' * 40, 'run1')
    r.observe(1, {'status': 'completed', 'eligible': True, 'diagnostic_checkpoint': {'config': {'x': 1}}}, 'obs')
    r.freeze(1, 'best observed candidate', 'freeze')
    private = json.loads(r.private.read_text())
    private['document']['version'] = 4
    r.private.write_text(json.dumps(private))
    r.publish()
    from autoresearch.state import WorkflowStore
    store = WorkflowStore(r.store.coral_dir)
    assert store._engineering_design_source('N001', 'b' * 40) == {
        'path': 'notes/nodes/N001/research.json', 'iteration': 1}
    ref = json.loads(r.public.read_text())['iterations'][0]['observations'][0]['detail_ref']
    (r.store.coral_dir / 'public' / ref).unlink()
    from autoresearch.state import WorkflowError
    with pytest.raises(WorkflowError, match='frozen host record'):
        store._engineering_design_source('N001', 'b' * 40)


def test_agent_response_keeps_results_but_not_private_job_context(tmp_path, monkeypatch):
    from autoresearch import staged_research
    r = record(tmp_path)
    job = {'request_id': 'train1', 'status': 'failed', 'kind': 'train',
           'context': {'private': 'identity'}, 'canonical': {'private': 'submission'},
           'digest': 'host digest', 'timing_context': {'private': 'validation'},
           'result': {'status': 'infra_failed', 'reason': 'worker interrupted',
                      'diagnostic_checkpoint': {'config': {'huge': [1] * 1000},
                                                'limitations': ['partial']}}}
    original = copy.deepcopy(job)
    monkeypatch.setattr(staged_research, '_handle_action', lambda *a: job)
    result = staged_research.handle_action(r.store, 'r', {'node_id': 'N001'}, {})
    assert not {'context', 'canonical', 'digest', 'timing_context'} & result.keys()
    assert result['result']['reason'] == 'worker interrupted'
    assert result['result']['diagnostic_checkpoint'] == {'limitations': ['partial']}
    from autoresearch.record_view import verify_detail
    detail = json.loads(verify_detail(r.store.coral_dir / 'public', result['result']['detail_ref']))
    assert detail == original['result']
    assert job == original


def test_v5_timing_view_keeps_decisions_and_existing_execution_details(tmp_path):
    from autoresearch.record_view import project_record, validate_record_view
    ref = 'notes/nodes/N002/executions/timing1/execution.json'
    metadata = {
        'hardware_comparison': {'gpu_uuids': ['gpu-a', 'gpu-b']},
        'evidence_paths': ['logs/a', 'logs/b'],
        'evaluation_policy': {'quality_gate': 1.05},
        'contract_hash': 'a' * 64, 'source_commit': 'b' * 40,
        'comparability': 'cross_topology', 'failure_class': None,
        'timing_protocol': {'measured_iterations': 400},
        'unknown_future_field': {'keep': True},
    }
    result = {'execution_record': ref, 'status': 'completed',
              'bundle': {'metadata': metadata, 'scores': {'bf16_timing_mean': {'value': 0.14}},
                         'feedback': 'Warning [cross_topology]: topology_fingerprint differs'}}
    path = tmp_path / ref
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({'result': result}))
    doc = {'version': 5, 'node_id': 'N002',
           'origin': {'rationale': 'keep scientific explanation'},
           'iterations': [{'timings': [{'result': result}]}],
           'final_evaluation': {'timing': [{'result': copy.deepcopy(result)}]}}
    before = copy.deepcopy(doc)
    view = project_record(doc, tmp_path)
    for entry in [view['iterations'][0]['timings'][0], view['final_evaluation']['timing'][0]]:
        slim = entry['result']
        assert set(slim['bundle']['metadata']) == {
            'comparability', 'failure_class', 'timing_protocol', 'unknown_future_field'}
        assert slim['bundle']['scores'] == result['bundle']['scores']
        assert slim['bundle']['metadata']['comparability'] == 'comparable'
        assert slim['bundle']['feedback'] == ''
        assert json.loads((tmp_path / slim['execution_record']).read_text())['result'] == result
    assert doc == before
    assert view['origin'] == doc['origin']
    validate_record_view(view, doc, tmp_path)
    validate_record_view(before, doc, tmp_path)
    from autoresearch.record_view import project_response
    assert project_response({'result': result}, tmp_path, 'N002')['result'] == view['iterations'][0]['timings'][0]['result']
    # Deployment must also accept earlier views that already trimmed checkpoint detail.
    doc['diagnostic_checkpoint'] = {'config': {'layers': 12}, 'status': 'complete'}
    old_view = copy.deepcopy(doc)
    old_view['diagnostic_checkpoint'].pop('config')
    validate_record_view(old_view, doc, tmp_path)
    # Without a canonical execution entry, keep all metadata directly available.
    del doc['iterations'][0]['timings'][0]['result']['execution_record']
    expected = {**metadata, 'comparability': 'comparable'}
    assert project_record(doc, tmp_path)['iterations'][0]['timings'][0]['result']['bundle']['metadata'] == expected
