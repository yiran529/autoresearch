"""New records supply their specification and parent questions without sidecars."""
# ruff: noqa: S101
import json

import pytest
from autoresearch.handover import freeze_parent, publish_handovers
from autoresearch.node_records import initial_spec, spec_path
from autoresearch.record_view import project_record
from test_origin_registration import register
from test_origin_registration import staged as staged
from test_workflow_state import root_run  # noqa: F401


def test_new_spec_authority_and_legacy_fallback(staged):
    legacy = initial_spec(staged.notes_root, 'N000')
    assert legacy['node_id'] == 'N000'
    register(staged)
    node = staged.notes_root / 'nodes/N001'
    (node / 'spec.md').write_text('node_id: corrupt\n')
    assert spec_path(staged.notes_root, 'N001') == node / 'research.json'
    assert initial_spec(staged.notes_root, 'N001')['node_id'] == 'N001'


def test_parent_questions_use_analysis_without_handover(tmp_path):
    from test_problem_handover import intent
    node = tmp_path / 'nodes/N001'
    node.mkdir(parents=True)
    document = {'version': 1, 'node_id': 'N001', 'mode': 'research',
                'research_sha': 'a' * 40,
                'open_questions': [{'question': f'Question {i}', 'test': 'Compare results'}
                                   for i in range(4)]}
    path = node / 'analysis.json'
    path.write_text(json.dumps(document))
    snapshot = freeze_parent(tmp_path, 'N001', intent('N001:Q4'), 'REFINE')
    assert snapshot['path'] == 'nodes/N001/analysis.json'
    assert 'snapshot' not in snapshot
    with pytest.raises(ValueError, match='parent question'):
        freeze_parent(tmp_path, 'N001', intent('N001:Q5'), 'REFINE')
    from types import SimpleNamespace
    publish_handovers(SimpleNamespace(notes_root=tmp_path), {'nodes': {'N001': {
        'analysis': {'status': 'completed', 'analysis_ref': 'nodes/N001/analysis.json'},
        'engineering_status': 'skipped'}}})
    assert not (node / 'handover.json').exists()


def test_simple_public_projection_has_no_detail_sidecars(tmp_path):
    document = {'version': 5, 'node_id': 'N001', 'iterations': [
        {'observations': [{'status': 'completed', 'diagnostic_checkpoint': {
            'config': {'large': 'metadata'}, 'model_layout': {}, 'files': [], 'manifest_ref': 'outputs/checkpoint.json'}}]}]}
    result = project_record(document, tmp_path, publish=True)
    assert result['iterations'][0]['observations'][0]['diagnostic_checkpoint'] == {
        'manifest_ref': 'outputs/checkpoint.json'}
    assert not list(tmp_path.rglob('*'))


def test_registration_discards_pending_private_spec_after_success(staged):
    register(staged)
    state = json.loads(staged.state_path.read_text())
    assert 'initial_spec' not in state['nodes']['N001']['research']
    assert register(staged)['version'] == 5


@pytest.mark.parametrize('key,suffix', [('execution_record', 'execution.json'), ('evidence_path', 'outputs')])
def test_execution_responses_do_not_archive_duplicate_details(tmp_path, key, suffix):
    from autoresearch.record_view import project_response
    value = {'request_id': 'train1', 'kind': 'train', 'canonical': {'private': True},
             'result': {key: f'notes/nodes/N001/executions/train1/{suffix}',
                        'diagnostic_checkpoint': {'config': {'large': True}, 'step': 100}}}
    result = project_response(value, tmp_path, 'N001')
    assert 'canonical' not in result
    assert result['result']['diagnostic_checkpoint'] == {'step': 100}
    assert 'detail_ref' not in result['result']
    assert not list(tmp_path.rglob('*'))


def test_historical_unified_registration_replays_its_existing_spec_ref(staged):
    import yaml
    from autoresearch.research_origin import registration_from_origin
    from test_origin_registration import origin
    from test_research_record import design
    from test_workflow_state import _store
    payload = {'origin': origin(), 'design': design()}
    registration, _, _ = registration_from_origin('N001', payload)
    first = staged.initialize_research('research-N001', 'N001', registration, origin_version=3)
    node = staged.notes_root / 'nodes/N001'
    node.mkdir(exist_ok=True)
    (node / 'spec.md').write_text(yaml.safe_dump(first['initial_spec']))
    result = _store(staged.coral_dir).initialize_research('research-N001', 'N001', registration, origin_version=3)
    assert result['spec_ref'] == 'nodes/N001/spec.md'
