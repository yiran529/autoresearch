"""Direction selection is agent-owned; obsolete metadata is archival only."""
# ruff: noqa: S101
import json
from dataclasses import asdict

import pytest
import yaml
from autoresearch.handover import validate_intent
from autoresearch.node_records import initial_spec
from autoresearch.state import WorkflowStore
from test_origin_registration import staged as staged  # noqa: F401
from test_problem_handover import intent, parent_handover
from test_workflow_state import _research_request
from test_workflow_state import root_run as root_run  # noqa: F401


def test_new_assignments_and_registration_have_no_direction_mode(root_run):
    # An old saved config cannot constrain new research directions.
    (root_run / 'config.yaml').write_text(yaml.safe_dump({'grader': {'args': {'p_explore': 1, 'staged_research': True}}}))
    store = WorkflowStore(root_run)
    first = store.reconcile(2, 0)
    assert all(set(asdict(a)) == {'agent_id', 'role', 'node_id', 'status'} for a in first)
    assert WorkflowStore(root_run).reconcile(2, 0) == first
    result = store.initialize_research(first[0].agent_id, first[0].node_id, _research_request())
    assert 'research_mode' not in result
    spec = yaml.safe_load((store.notes_root / 'nodes/N001/spec.md').read_text())
    assert 'research_mode' not in spec
    assert 'research_mode' not in json.loads(store.state_path.read_text())['nodes']['N001']['research']
    assert 'Research mode' not in store.tree_path.read_text()
    with pytest.raises(ValueError, match='invalid fields'):
        store.initialize_research(first[1].agent_id, first[1].node_id,
                                  {**_research_request(), 'research_mode': 'REFINE'})


@pytest.mark.parametrize('old_mode', ['REFINE', 'EXPLORE'])
def test_resume_preserves_frozen_spec_without_reimposing_old_mode(root_run, old_mode):
    (root_run / 'config.yaml').write_text(yaml.safe_dump({'grader': {'args': {'staged_research': True}}}))
    store = WorkflowStore(root_run)
    assignment = store.reconcile(1, 0)[0]
    store.initialize_research(assignment.agent_id, assignment.node_id, _research_request())
    path = store.notes_root / 'nodes/N001/spec.md'
    spec = yaml.safe_load(path.read_text())
    spec['research_mode'] = old_mode
    path.write_text(yaml.safe_dump(spec))
    before = path.read_bytes()
    state = json.loads(store.state_path.read_text())
    state['nodes']['N001']['research']['research_mode'] = old_mode
    store.state_path.write_text(json.dumps(state))
    restored = WorkflowStore(root_run)
    active = restored.reconcile(1, 0)[0]
    assert 'research_mode' not in asdict(active)
    restored.initialize_research(active.agent_id, active.node_id, _research_request())
    assert path.read_bytes() == before
    assert 'Research mode' not in (path.parent / 'README.md').read_text()


def test_independent_question_needs_no_mode_or_fabricated_parent_problem():
    assert validate_intent(intent(None), parent_handover())['problem_ref'] is None
    with pytest.raises(ValueError, match='problem_ref'):
        validate_intent(intent('N001:Q9'), parent_handover())


def test_historical_registration_replay_keeps_original_request_digest(staged):
    from autoresearch.research_record import ResearchRecord
    from test_origin_registration import register

    register(staged)
    record = ResearchRecord(staged, 'research-N001', 'N001')
    # Reconstruct the archived Spec interface before recording its registration.
    spec_path = staged.notes_root / 'nodes/N001/spec.md'
    spec = initial_spec(staged.notes_root, 'N001')
    spec['research_mode'] = 'EXPLORE'
    spec_path.write_text(yaml.safe_dump(spec))
    record.private.unlink()
    record.public.unlink()
    first = register(staged)
    assert first['origin']['research_mode'] == 'EXPLORE'
    before = record.private.read_bytes()
    assert register(staged) == first
    assert record.private.read_bytes() == before


def test_concise_registration_has_no_direction_mode(staged):
    from test_origin_registration import register

    result = register(staged, {
        'parent_node': 'N000', 'problem_ref': None,
        'question': 'Can sparse state reduce complete-cycle cost?',
        'rationale': 'Test a desired property of the Parent.',
        'approach': 'Retain sparse residual state with bounded updates.',
        'checks': ['Measure matched quality and complete-cycle cost.'],
    })
    assert result['version'] == 5
    assert 'research_mode' not in result['origin']
    assert not (staged.notes_root / 'nodes/N001/spec.md').exists()
