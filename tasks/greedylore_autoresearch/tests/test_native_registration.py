"""Current registrations use authored fields directly, not synthetic legacy intent."""
# ruff: noqa: S101
import copy
import json

import pytest
from test_origin_registration import register
from test_origin_registration import staged as staged
from test_workflow_state import root_run as root_run


def request():
    return dict(parent_node='N000', problem_ref='N000:Q1', question='Does retained error help?',
                rationale='Parent observation motivates a matched comparison.',
                approach='Retain compression residual between updates.', checks=['Compare matched trajectories.'])


def test_native_registration_does_not_derive_or_validate_legacy_spec(staged, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError('legacy registration adapter used')
    monkeypatch.setattr('autoresearch.research_origin.registration_from_origin', forbidden)
    monkeypatch.setattr('autoresearch.nodes.build_node_spec', forbidden)
    first = register(staged, request())
    assert first['origin']['research_origin_version'] == 5
    from autoresearch.node_records import initial_spec
    spec = initial_spec(staged.notes_root, 'N001')
    assert spec['question'] == request()['question']
    assert not {'research_intent', 'risk', 'delta', 'falsification_criteria', 'parent_handover'} & spec.keys()
    assert register(staged, request()) == first
    assert 'pending_registration' not in json.loads(staged.state_path.read_text())['nodes']['N001']['research']


def test_native_registration_recovery_freezes_authored_request(staged, monkeypatch):
    from autoresearch.research_record import ResearchRecord
    original = ResearchRecord.initialize
    def fail(*args, **kwargs):
        raise OSError('publication interrupted')
    monkeypatch.setattr(ResearchRecord, 'initialize', fail)
    with pytest.raises(OSError):
        register(staged, request())
    state = json.loads(staged.state_path.read_text())
    assert state['nodes']['N001']['research']['status'] == 'reserved'
    assert state['nodes']['N001']['research']['pending_registration']
    monkeypatch.setattr(ResearchRecord, 'initialize', original)
    changed = {**request(), 'approach': 'different'}
    with pytest.raises(ValueError, match='conflict|immutable'):
        register(staged, changed)
    result = register(staged, request())
    assert result['origin']['approach'] == request()['approach']


def test_native_long_reason_and_question_reference(staged):
    value = request()
    value['rationale'] = 'x' * 8000
    value['overlap_review'] = 'x' * 8000
    bad = copy.deepcopy(value)
    bad['problem_ref'] = 'N000:Q99'
    with pytest.raises(ValueError, match='parent question'):
        register(staged, bad)
    assert register(staged, value)['origin']['rationale'] == value['rationale']



def test_native_registration_preserves_published_legacy_question_id(staged):
    report = staged.notes_root / 'nodes/N000/research_analysis_v1.md'
    document = json.loads(report.read_text())
    document['handover']['follow_up_questions'][0]['id'] = 'Q2'
    report.write_text(json.dumps(document))

    with pytest.raises(ValueError, match='parent question'):
        register(staged, request())
    result = register(staged, {**request(), 'problem_ref': 'N000:Q2'})
    assert result['origin']['problem_ref'] == 'N000:Q2'


def test_pending_registration_requires_current_planning_lease(staged, monkeypatch):
    from autoresearch.research_record import ResearchRecord
    staged.research_planning_lease_seconds = 60
    calls = []
    def lease(*args):
        calls.append(1)
        if len(calls) > 1:
            raise ValueError('planning lease expired')
    monkeypatch.setattr('autoresearch.registration.require_lease', lease)
    original = ResearchRecord.initialize
    def fail(*args, **kwargs):
        raise OSError('publication interrupted')
    monkeypatch.setattr(ResearchRecord, 'initialize', fail)
    data = {**request(), 'overlap_review': 'Distinct matched test', 'planning_token': 'lease'}
    with pytest.raises(OSError):
        register(staged, data)
    monkeypatch.setattr(ResearchRecord, 'initialize', original)
    with pytest.raises(ValueError, match='lease expired'):
        register(staged, data)
    assert len(calls) == 2
    assert not (staged.notes_root / 'nodes/N001/research.json').exists()
