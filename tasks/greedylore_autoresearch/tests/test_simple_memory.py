"""Canonical records are discoverable without copying evidence per session."""
import json

from autoresearch.memory import MemoryContext, _stage_public_inputs, list_analysis_refs, memory_due


def test_canonical_reports_are_discovered_and_read_in_place(tmp_path):
    context = MemoryContext(tmp_path / '.coral')
    node = context.notes_root / 'nodes/N001'
    node.mkdir(parents=True)
    (node / 'research.json').write_text(json.dumps({'version': 5, 'node_id': 'N001'}))
    for name in ('analysis.json', 'engineering.json'):
        (node / name).write_text(json.dumps({'node_id': 'N001'}))
    result = node / 'executions/probe/outputs/result.csv'
    result.parent.mkdir(parents=True)
    result.write_text('error\n0.2\n')
    assert list_analysis_refs(context.notes_root) == ('nodes/N001/analysis.json', 'nodes/N001/engineering.json')
    assert list_analysis_refs(context.notes_root, 'research') == ('nodes/N001/analysis.json',)
    roots = _stage_public_inputs(context, tmp_path / 'scratch', analysis_refs=['nodes/N001/analysis.json'])
    assert roots[0] == context.notes_root
    assert any(result.is_relative_to(root) for root in roots)
    assert not (tmp_path / 'scratch/public').exists()


def test_completed_canonical_node_triggers_memory(tmp_path):
    context = MemoryContext(tmp_path / '.coral')
    node = context.notes_root / 'nodes/N001'
    node.mkdir(parents=True)
    (node / 'analysis.json').write_text('{}')
    state = context.coral_dir / 'private/autoresearch_state.json'
    state.parent.mkdir()
    state.write_text(json.dumps({'nodes': {'N001': {
        'research': {'status': 'completed'},
        'analysis': {'status': 'completed', 'analysis_ref': 'nodes/N001/analysis.json'},
        'engineering_status': 'skipped', 'engineering_skip_reason': 'quality_failed',
        'engineering_claims': []}}}))
    gate = memory_due(context.notes_root)
    assert gate.due
    assert gate.trigger_refs == frozenset({'nodes/N001/analysis.json'})


def test_canonical_engineering_is_included_in_memory_publication(tmp_path):
    from autoresearch.memory import consolidate_memory
    context = MemoryContext(tmp_path / '.coral')
    node = context.notes_root / 'nodes/N001'
    node.mkdir(parents=True)
    for name in ('analysis.json', 'engineering.json'):
        (node / name).write_text('{}')
    state = context.coral_dir / 'private/autoresearch_state.json'
    state.parent.mkdir()
    state.write_text(json.dumps({'nodes': {'N001': {
        'research': {'status': 'completed'},
        'analysis': {'status': 'completed', 'analysis_ref': 'nodes/N001/analysis.json'},
        'engineering_status': 'completed', 'engineering_claims': [{'status': 'completed'}]}}}))
    published = []
    def runner(prompt, roots, schema, scratch):
        assert context.island_root in roots
        task = json.loads((scratch / 'memory_task.json').read_text())
        assert set(task['required_refs']) == {'nodes/N001/analysis.json', 'nodes/N001/engineering.json'}
        assert not (context.notes_root / 'memory_task.json').exists()
        output = scratch / 'output.json'
        output.write_text(json.dumps({key: 'No new reusable finding.' for key in
                                     ('research_summary', 'engineering_summary', 'wisdom')}))
        return output
    result = consolidate_memory(if_due=True, context=context, runner=runner,
                                publisher=lambda kind, content: published.append(kind))
    assert result.status == 'published'
    assert len(published) == 3


def test_canonical_revision_refreshes_memory_and_invalidates_sealed_output(tmp_path):
    from autoresearch.memory import consolidate_memory
    context = MemoryContext(tmp_path / '.coral')
    node = context.notes_root / 'nodes/N001'
    node.mkdir(parents=True)
    analysis = node / 'analysis.json'
    analysis.write_text('{"version":1}')
    state = context.coral_dir / 'private/autoresearch_state.json'
    state.parent.mkdir()
    state.write_text(json.dumps({'nodes': {'N001': {
        'research': {'status': 'completed'},
        'analysis': {'status': 'completed', 'analysis_ref': 'nodes/N001/analysis.json'},
        'engineering_status': 'skipped', 'engineering_skip_reason': 'quality_failed',
        'engineering_claims': []}}}))
    calls = []
    def runner(prompt, roots, schema, scratch):
        version = json.loads(analysis.read_text())['version']
        calls.append(version)
        output = scratch / 'output.json'
        output.write_text(json.dumps({key: f'Revision {version}.' for key in
                                     ('research_summary', 'engineering_summary', 'wisdom')}))
        return output
    consolidate_memory(if_due=True, context=context, runner=runner)
    assert not memory_due(context.notes_root).due
    analysis.write_text('{"version":2}')
    assert memory_due(context.notes_root).due
    consolidate_memory(if_due=True, context=context, runner=runner)
    assert calls == [1, 2]
    assert 'Revision 2.' in (context.notes_root / 'wisdom.md').read_text()
    assert not memory_due(context.notes_root).due
