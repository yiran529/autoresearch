from types import SimpleNamespace
import pytest
from autoresearch.simple_analysis import validate_simple_analysis


def test_simple_analysis_relaxed_content_and_identity():
    evidence = SimpleNamespace(node_id='N001', mode='research', research_sha='a'*40)
    body = dict(node_id='N001', mode='research', research_sha='a'*40, version=1,
                assessment=dict(answer=['x'*5000], mechanism_verdict='inconclusive', practical_verdict='not_solved'),
                findings=[], open_questions=[dict(question='why?', test='measure')]*4)
    assert validate_simple_analysis(body, evidence, 1) == body
    with pytest.raises(ValueError):
        validate_simple_analysis({**body, 'research_sha':'b'*40}, evidence, 1)
    with pytest.raises(ValueError):
        validate_simple_analysis({**body, 'findings':[1]}, evidence, 1)


def test_simple_analyzer_public_browsing_publication_and_recovery(tmp_path, monkeypatch):
    import json
    from autoresearch import analysis
    from coral.grader.analysis_artifacts import publish_analysis
    public = tmp_path / '.coral/public'
    node = public / 'notes/nodes/N001'
    node.mkdir(parents=True)
    (node / 'research.json').write_text('{"version":5}')
    context = analysis.AnalysisContext(tmp_path / '.coral', public / 'notes', None, (), public / 'eval_logs', tmp_path)
    evidence = analysis.EvidenceBundle('N001', 'research', 'a'*40, 'contract', 'eval', 'evaluation', '', str(node/'research.json'), str(node/'evaluation.md'), (), (), (), 'hash')
    monkeypatch.setattr(analysis, 'resolve_evidence', lambda *a, **k: evidence)
    monkeypatch.setattr(analysis, 'refresh_node_evaluation', lambda *a, **k: 'evaluation')
    def forbidden(*a, **k):
        raise AssertionError('legacy evidence copying or certification called')
    monkeypatch.setattr(analysis, '_prepare_evidence_snapshot', forbidden)
    monkeypatch.setattr('autoresearch.analysis_context.with_public_context', forbidden)
    monkeypatch.setattr('autoresearch.analysis_sources.seal_sources', forbidden)
    calls = []
    def runner(prompt, roots, schema, scratch):
        calls.append(prompt)
        assert public in roots
        assert 'selected Research SHA: ' + 'a'*40 in prompt
        path = scratch / 'output.json'
        path.write_text(json.dumps(dict(assessment=dict(answer=['unknown'], mechanism_verdict='inconclusive', practical_verdict='inconclusive'), findings=[], open_questions=[])))
        return path
    def publisher(kind, content, target):
        path = node / ('evaluation.md' if kind == 'evaluation' else 'analysis.json')
        if kind == 'evaluation':
            path.write_text(content)
        else:
            publish_analysis(path, json.loads(content), history_root=tmp_path/'private-history')
        return {'path': path.relative_to(public/'notes').as_posix()}
    def code(evidence, context, scratch):
        path = scratch / 'code'
        path.mkdir()
        return path
    first = analysis.analyze('N001','research',context=context,runner=runner,publisher=publisher,code_snapshotter=code)
    second = analysis.analyze('N001','research',context=context,runner=runner,publisher=publisher,code_snapshotter=code)
    assert first.analysis_path == second.analysis_path == node / 'analysis.json'
    assert len(calls) == 1
    assert set(json.loads(first.analysis_path.read_text())) == {'assessment','findings','open_questions','node_id','mode','research_sha','version'}
    revised = analysis.analyze('N001','research',revise=True,context=context,runner=runner,publisher=publisher,code_snapshotter=code)
    assert revised.analysis_version == 2 and len(calls) == 2
    assert (tmp_path/'private-history/research_v1.json').is_file()


def test_checkpoint_discovery_reads_node_execution_manifest(tmp_path):
    import json
    import hashlib
    from autoresearch.analysis import EvidenceRecord
    from autoresearch.checkpoints import discover_checkpoints
    public = tmp_path / '.coral/public'
    root = public / 'notes/nodes/N001/executions/run-1/outputs/checkpoints/model'
    root.mkdir(parents=True)
    files = {}
    for name in ('model.pt','rank-0.pt'):
        (root/name).write_bytes(b'tensor')
        files[name] = dict(size_bytes=6, sha256=hashlib.sha256(b'tensor').hexdigest())
    manifest = root/'manifest.json'
    manifest.write_text(json.dumps(dict(version=1,status='complete',world_size=1,update_step=10,contract_hash='contract',files=files)))
    context = SimpleNamespace(coral_dir=tmp_path/'.coral',log_root=public/'eval_logs')
    evidence = SimpleNamespace(contract_hash='contract',evidence_records=[EvidenceRecord(manifest.relative_to(public).as_posix(),'present',None)])
    roots, text = discover_checkpoints(evidence,context)
    assert roots == [root]
    assert str(root) in text
    (root/'model.pt').write_bytes(b'changed')
    with pytest.raises(ValueError, match='integrity'):
        discover_checkpoints(evidence,context)


def test_simple_identity_stays_stable_when_engineering_updates_evaluation(tmp_path, monkeypatch):
    import json
    from autoresearch.analysis import AnalysisContext
    from autoresearch.simple_analysis import resolve_simple_evidence
    node = tmp_path/'public/notes/nodes/N001'
    node.mkdir(parents=True)
    (tmp_path/'private').mkdir()
    (tmp_path/'private/autoresearch_state.json').write_text(json.dumps({'nodes':{'N001':{'research':{'agent_id':'owner'}}}}))
    record = {'node_id':'N001','version':5,'frozen':True}
    (node/'research.json').write_text(json.dumps(record))
    monkeypatch.setattr('autoresearch.research_record.ResearchRecord.read', lambda self: record)
    monkeypatch.setattr('autoresearch.state.WorkflowStore', lambda root: SimpleNamespace(coral_dir=root,notes_root=root/'public/notes'))
    monkeypatch.setattr('autoresearch.research.research_attempts', lambda *args: [])
    monkeypatch.setattr('autoresearch.research.frozen_research_attempt', lambda *args: SimpleNamespace(commit_hash='a'*40,metadata={'contract_hash':'contract'}))
    context = AnalysisContext(tmp_path,tmp_path/'public/notes',None,(),tmp_path/'public/eval_logs',tmp_path)
    (node/'evaluation.md').write_text('research evaluation')
    first = resolve_simple_evidence('N001','research',context)
    (node/'evaluation.md').write_text('research plus engineering evaluation')
    second = resolve_simple_evidence('N001','research',context)
    assert first.manifest_hash == second.manifest_hash


def test_legacy_concise_analysis_accepts_shared_schema_content(tmp_path):
    from autoresearch.analysis import resolve_evidence
    from autoresearch.validation import seal_document, validate_analysis
    from test_analysis_recovery import _context
    from coral.grader.analysis_artifacts import publish_analysis, load_analysis
    context = _context(tmp_path)
    evidence = resolve_evidence('N001', 'research', context=context)
    authored = dict(assessment=dict(answer=['x'*5000],mechanism_verdict='solved',practical_verdict='not_solved'),
                    findings=[],open_questions=[dict(question='q'*5000,test='measure') for _ in range(4)])
    document = validate_analysis(seal_document(authored,evidence),evidence)
    path = context.notes_root/'nodes/N001/research_analysis_v1.md'
    publish_analysis(path,document)
    assert load_analysis(path) == document
    assert document['handover']['follow_up_questions'][-1]['id'] == 'Q4'
    assert path.with_suffix('.evidence.json').is_file()
