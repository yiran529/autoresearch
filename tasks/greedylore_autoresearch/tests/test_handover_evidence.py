"""Real publication/recovery contracts for Analyzer-visible evidence references."""

# ruff: noqa: S101

from __future__ import annotations

import json
import os
import subprocess
from dataclasses import replace

import pytest
from autoresearch.analysis import _artifact_evidence, analyze, resolve_evidence
from autoresearch.validation import load_document, validate_analysis
from test_analysis_recovery import _attempt, _context, _fake_code_snapshot, _publisher
from test_workflow_state import root_run as root_run


def payload(refs):
    return {'summary': 'Measured mechanism.', 'findings': ['Bounded observation.'],
            'limitations': ['Not a full quality trial.'], 'handover': {
                'mechanism_verdict': 'partially_solved', 'practical_verdict': 'inconclusive',
                'evidence_refs': refs, 'new_information': ['One controlled observation.'],
                'follow_up_questions': []}}


@pytest.fixture
def context(tmp_path):
    ctx = _context(tmp_path)
    repo = ctx.checkout_root
    repo.mkdir()
    for args in [('init', '-q'), ('config', 'user.name', 'Test'),
                 ('config', 'user.email', 'test@example.invalid')]:
        subprocess.run(['git', '-C', str(repo), *args], check=True)
    (repo / 'model.py').write_text('value = 1\n')
    subprocess.run(['git', '-C', str(repo), 'add', '.'], check=True)
    subprocess.run(['git', '-C', str(repo), 'commit', '-qm', 'fixed model'], check=True)
    sha = subprocess.check_output(['git', '-C', str(repo), 'rev-parse', 'HEAD'], text=True).strip()
    attempt = _attempt(sha, 'research', '2026-01-01T00:00:00+00:00')
    ctx = replace(ctx, attempts=(attempt,))
    log = ctx.log_root / sha / 'raw.json'
    log.parent.mkdir(parents=True)
    log.write_text('{"loss":3.8}')
    return ctx


def runner_with(refs):
    def runner(_prompt, _roots, _schema, scratch):
        out = scratch / 'output.json'
        out.write_text(json.dumps(payload(refs)))
        return out
    return runner


def test_staged_file_reference_publishes_as_canonical_and_recovers(context):
    sha = context.attempts[0].commit_hash
    ref = f'eval_logs/{sha}/run-{sha}/quality/all_results.json'
    nested = context.log_root / sha / f'run-{sha}/quality/all_results.json'
    nested.parent.mkdir(parents=True)
    nested.write_text('{"loss":3.8}')
    result = analyze('N001', 'research', context=context, runner=runner_with(['evidence/' + ref]),
                     publisher=_publisher(context.notes_root))
    doc = load_document(result.analysis_path)
    assert doc['handover']['evidence_refs'] == [ref]
    recovered = analyze('N001', 'research', context=context,
                        runner=lambda *_: pytest.fail('published report must not call model again'),
                        publisher=_publisher(context.notes_root))
    assert load_document(recovered.analysis_path) == doc


@pytest.mark.parametrize('prefix', ['', 'evidence/'])
def test_frozen_directory_reference_keeps_a_valid_canonical_alias(context, prefix):
    sha = context.attempts[0].commit_hash
    ref = f'eval_logs/{sha}/run-{sha}'
    result = analyze('N001', 'research', context=context, runner=runner_with([prefix + ref]),
                     publisher=_publisher(context.notes_root))
    assert load_document(result.analysis_path)['handover']['evidence_refs'] == [ref]


@pytest.mark.parametrize('prefix', ['', 'evidence/'])
def test_nested_formal_directory_expands_only_frozen_files_and_recovers(context, prefix):
    sha = context.attempts[0].commit_hash
    directory = f'eval_logs/{sha}/run-{sha}/efficiency'
    refs = [directory + '/bf16/all_results.json', directory + '/fp32/config.json']
    for ref in refs:
        path = context.log_root / ref.removeprefix('eval_logs/')
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('{"measured":1}')

    def runner(*args):
        # A post-snapshot file must never become part of a directory citation.
        (path.parent / 'late.json').write_text('{"unfrozen":1}')
        return runner_with([prefix + directory, refs[0]])(*args)

    result = analyze('N001', 'research', context=context, runner=runner,
                     publisher=_publisher(context.notes_root))
    doc = load_document(result.analysis_path)
    assert doc['handover']['evidence_refs'] == refs
    (path.parent / 'late.json').unlink()
    recovered = analyze('N001', 'research', context=context,
                        runner=lambda *_: pytest.fail('published report must recover'),
                        publisher=_publisher(context.notes_root))
    assert load_document(recovered.analysis_path) == doc


def test_nested_directory_with_no_frozen_files_is_rejected(context):
    sha = context.attempts[0].commit_hash
    ref = f'eval_logs/{sha}/run-{sha}/quality'
    (context.log_root / sha / f'run-{sha}/quality').mkdir(parents=True)
    with pytest.raises(ValueError, match='not in the frozen evidence'):
        analyze('N001', 'research', context=context, runner=runner_with([ref]),
                publisher=_publisher(context.notes_root))


def test_fixed_code_is_sealed_from_git_and_ignores_worktree_changes(context):
    sha = context.attempts[0].commit_hash
    ref = f'code/{sha}/model.py'
    result = analyze('N001', 'research', context=context, runner=runner_with([ref]),
                     publisher=_publisher(context.notes_root))
    doc = load_document(result.analysis_path)
    assert any(r['path'] == ref and r['status'] == 'present'
               for r in doc['evidence_manifest']['evidence_records'])
    (context.checkout_root / 'model.py').write_text('uncommitted = True\n')
    evidence = resolve_evidence('N001', 'research', context=context)
    validate_analysis(doc, _artifact_evidence(doc, evidence, context))


@pytest.mark.parametrize('scenario', ['completed', 'timed_out', 'large_uncited_log',
                                     'interrupted_placeholder', 'interrupted_missing_record'])
def test_own_diagnostic_is_sealed_without_changing_frozen_research(context, scenario):
    frozen = resolve_evidence('N001', 'research', context=context)
    (context.notes_root / 'wisdom.md').write_text('Existing bounded knowledge.')
    context_ref = 'diagnostics/analysis-context-N001-research-v1/notes/wisdom.md'
    captured = {}

    def diagnostic_runner(_prompt, _roots, _schema, scratch, task):
        task.bind(os.getpid())
        captured['task'] = task
        assert task.read()['evidence_hash'] == frozen.manifest_hash
        assert (scratch / 'evidence' / context_ref).read_text() == 'Existing bounded knowledge.'

        def execute(item, request, cancelled):
            cancelled()
            folder = item.records / request['request_id'] / 'results'
            folder.mkdir()
            (folder / 'output.json').write_text('{"gap":0.2}')
            if scenario == 'large_uncited_log':
                (folder.parent / 'stdout.log').write_bytes(b'x' * (1024 * 1024 + 1))
            if scenario == 'timed_out':
                return {'status': 'timed_out', 'started': True, 'reason': 'time budget'}
            return {'status': 'completed', 'started': True, 'exit_code': 0}

        task.run({'request_id': 'probe', 'argv': ['python', 'experiments/probe.py'],
                  'gpus': 1, 'timeout': 30}, os.getpid(), execute)
        if scenario.startswith('interrupted_'):
            from coral.grader.trusted_writes import _atomic_json

            state = task.read()
            request = {**state['requests']['probe']['request'], 'request_id': 'interrupted'}
            result = {'status': 'interrupted', 'started': True,
                      'diagnostic_id': task.task_id + '/interrupted', 'reason': 'worker interrupted'}
            state['requests']['interrupted'] = {'request': request, 'result': result}
            state['executions'] += 1
            _atomic_json(task.path, state)
            record = json.loads((task.records / 'probe/record.json').read_text())
            record.update(request)
            record.update(result)
            record.pop('finished_at')
            record.pop('record_path')
            if scenario == 'interrupted_placeholder':
                _atomic_json(task.records / 'interrupted/record.json', record)
        out = scratch / 'results/output.json'
        body = payload(['records/probe/results/output.json', context_ref])
        body['findings'] = ['Evidence: diagnostics/N001-research-v1/records/probe/results/output.json']
        out.write_text(json.dumps(body))
        return out

    result = analyze('N001', 'research', context=context, diagnostic_runner=diagnostic_runner,
                     publisher=_publisher(context.notes_root))
    doc = load_document(result.analysis_path)
    ref = 'diagnostics/N001-research-v1/records/probe/results/output.json'
    assert doc['handover']['evidence_refs'] == [ref, context_ref]
    assert any(r['path'] == ref for r in doc['evidence_manifest']['evidence_records'])
    if scenario == 'large_uncited_log':
        assert not any(r['path'].endswith('/stdout.log') for r in doc['evidence_manifest']['evidence_records'])
    if scenario.startswith('interrupted_'):
        assert not any('/interrupted/' in r['path'] for r in doc['evidence_manifest']['evidence_records'])
    current = resolve_evidence('N001', 'research', context=context)
    assert current.manifest_hash == frozen.manifest_hash
    validate_analysis(doc, _artifact_evidence(doc, current, context))
    (captured['task'].records / 'probe/results/output.json').write_text('{"gap":99}')
    with pytest.raises(ValueError, match='evidence changed'):
        _artifact_evidence(doc, current, context)


@pytest.mark.parametrize('ref', [
    'invented/results.json', '../private/key', '/etc/passwd',
    'code/' + 'f' * 40 + '/model.py', 'records/unknown/results/probe.json',
    'diagnostics/N002-research-v1/records/probe/results/probe.json',
    'diagnostics/N001-research-v2/records/probe/results/probe.json',
])
def test_rejects_unknown_foreign_or_unsafe_sources(context, ref):
    with pytest.raises(ValueError):
        analyze('N001', 'research', context=context, runner=runner_with([ref]),
                publisher=_publisher(context.notes_root))
    assert not (context.notes_root / 'nodes/N001/research_analysis_v1.md').exists()


def test_unknown_reference_error_identifies_the_exact_reference(context):
    with pytest.raises(ValueError, match='invented/results.json'):
        analyze('N001', 'research', context=context,
                runner=runner_with(['invented/results.json']), publisher=_publisher(context.notes_root))


def test_validation_retries_receive_feedback_and_stop_after_three_failures(root_run):
    from autoresearch.lifecycle import run_worker
    from autoresearch.state import WorkflowStore

    (root_run / 'public/notes/nodes/N000/research_analysis_v1.md').unlink()
    prompts = []

    def runner(prompt, _roots, _schema, scratch):
        prompts.append(prompt)
        out = scratch / 'output.json'
        out.write_text(json.dumps(payload(['invented/results.json'])))
        return out

    for index in range(5):
        run_worker(str(root_run), runner=runner, code_snapshotter=_fake_code_snapshot,
                   now=lambda: 100000 + index * 10000)
    state = json.loads(WorkflowStore(root_run).state_path.read_text())
    job = state['nodes']['N000']['analysis']
    assert len(prompts) == 3
    assert 'invented/results.json' in prompts[1]
    assert job['status'] == 'blocked'
    assert job['validation_failures'] == 3


def test_analyze_rejects_dead_citation_then_accepts_corrected_submission(context):
    ref = f'eval_logs/{context.attempts[0].commit_hash}/raw.json'

    def runner(text):
        def run(_prompt, _roots, _schema, scratch):
            body = payload([ref])
            body['limitations'] = [text]
            out = scratch / 'output.json'
            out.write_text(json.dumps(body))
            return out
        return run

    with pytest.raises(ValueError, match='prompt.txt'):
        analyze('N001', 'research', context=context,
                runner=runner('Evidence: evidence/eval_logs/missing.json (missing); prompt.txt.'),
                publisher=_publisher(context.notes_root))
    assert not list((context.notes_root / 'nodes/N001').glob('research_analysis_v*.md'))
    result = analyze('N001', 'research', context=context,
                     runner=runner('output.json was not archived.'),
                     publisher=_publisher(context.notes_root))
    assert load_document(result.analysis_path)['limitations'] == ['output.json was not archived.']


def test_local_citation_retry_feedback_reaches_next_analyzer(root_run):
    from autoresearch.lifecycle import run_worker

    (root_run / 'public/notes/nodes/N000/research_analysis_v1.md').unlink()
    prompts = []

    def runner(prompt, _roots, _schema, scratch):
        prompts.append(prompt)
        body = payload(['spec.md'])
        body['limitations'] = ['Evidence: prompt.txt.']
        out = scratch / 'output.json'
        out.write_text(json.dumps(body))
        return out

    for index in range(2):
        run_worker(str(root_run), runner=runner, code_snapshotter=_fake_code_snapshot,
                   now=lambda: 100000 + index * 10000)
    assert len(prompts) == 2
    assert 'prompt.txt' in prompts[1] and 'record_ref' in prompts[1]


def test_analyze_accepts_missing_evidence_description_and_rejects_list_citation(context):
    ref = f'eval_logs/{context.attempts[0].commit_hash}/raw.json'

    def runner(text):
        def run(_prompt, _roots, _schema, scratch):
            body = payload([ref])
            body['limitations'] = [text]
            out = scratch / 'output.json'
            out.write_text(json.dumps(body))
            return out
        return run

    with pytest.raises(ValueError, match='prompt.txt'):
        analyze('N001', 'research', context=context,
                runner=runner('Evidence: summary, prompt.txt'),
                publisher=_publisher(context.notes_root))
    assert not list((context.notes_root / 'nodes/N001').glob('research_analysis_v*.md'))
    result = analyze('N001', 'research', context=context,
                     runner=runner('Evidence: prompt.txt was not archived.'),
                     publisher=_publisher(context.notes_root))
    assert load_document(result.analysis_path)['limitations'] == ['Evidence: prompt.txt was not archived.']


def concise_payload(refs):
    return {'assessment': {'answer': ['The mechanism is supported within this test.'],
                           'mechanism_verdict': 'partially_solved',
                           'practical_verdict': 'inconclusive'},
            'findings': [{'text': 'One controlled observation.', 'evidence_refs': refs}],
            'open_questions': [{'question': 'Does it generalize?', 'test': 'Repeat held-out evaluation.'}]}


def concise_runner(body):
    def run(_prompt, _roots, _schema, scratch):
        out = scratch / 'output.json'
        out.write_text(json.dumps(body))
        return out
    return run


def test_concise_analysis_seals_each_finding_and_derives_compatible_questions(context):
    sha = context.attempts[0].commit_hash
    ref = f'code/{sha}/model.py'
    result = analyze('N001', 'research', context=context,
                     runner=concise_runner(concise_payload([ref, 'evidence/evaluation.md'])),
                     publisher=_publisher(context.notes_root))
    doc = load_document(result.analysis_path)
    assert doc['findings'][0]['evidence_refs'] == [ref, 'evaluation.md']
    assert doc['handover']['evidence_refs'] == [ref, 'evaluation.md']
    assert doc['handover']['new_information'] == ['One controlled observation.']
    question = doc['handover']['follow_up_questions'][0]
    assert question['id'] == 'Q1' and question['discriminator'] == 'Repeat held-out evaluation.'
    assert doc['handover']['mechanism_verdict'] == 'partially_solved'
    assert any(item['path'] == ref for item in doc['evidence_manifest']['evidence_records'])
    validate_analysis(doc, _artifact_evidence(doc, resolve_evidence('N001', 'research', context=context), context))
    recovered = analyze('N001', 'research', context=context,
                        runner=lambda *_: pytest.fail('recover without model'),
                        publisher=_publisher(context.notes_root))
    assert load_document(recovered.analysis_path) == doc


@pytest.mark.parametrize('mutation', ['answer_string', 'empty_answer', 'extra_question',
                                    'unsupported_ref', 'authored_handover', 'dead_citation',
                                    'findings_null', 'questions_null', 'refs_null'])
def test_concise_analysis_rejects_invalid_shape_and_unsealed_findings(context, mutation):
    body = concise_payload(['evaluation.md'])
    if mutation == 'answer_string':
        body['assessment']['answer'] = 'not a list'
    elif mutation == 'empty_answer':
        body['assessment']['answer'] = []
    elif mutation == 'extra_question':
        body['open_questions'] *= 3
    elif mutation == 'unsupported_ref':
        body['findings'][0]['evidence_refs'] = ['invented/results.json']
    elif mutation == 'authored_handover':
        body['handover'] = payload(['evaluation.md'])['handover']
    elif mutation == 'dead_citation':
        body['assessment']['answer'] = ['Evidence: prompt.txt.']
    elif mutation == 'findings_null':
        body['findings'] = None
    elif mutation == 'questions_null':
        body['open_questions'] = None
    elif mutation == 'refs_null':
        body['findings'][0]['evidence_refs'] = None
    with pytest.raises(ValueError):
        analyze('N001', 'research', context=context, runner=concise_runner(body),
                publisher=_publisher(context.notes_root))
    assert not (context.notes_root / 'nodes/N001/research_analysis_v1.md').exists()


def test_concise_evidence_only_publication_recovers_without_another_model(context):
    from coral.grader.analysis_artifacts import publish_analysis

    result = analyze('N001', 'research', context=context,
                     runner=concise_runner(concise_payload(['evaluation.md'])),
                     publisher=_publisher(context.notes_root))
    doc = load_document(result.analysis_path)
    # This is the first durable write of a new-format publication.
    publish_analysis(result.analysis_path, doc)
    result.analysis_path.unlink()
    result.analysis_path.with_suffix('.json').unlink()
    recovered = analyze('N001', 'research', context=context,
                        runner=lambda *_: pytest.fail('evidence-only recovery must not call model'),
                        publisher=_publisher(context.notes_root))
    assert load_document(recovered.analysis_path) == doc


def test_parent_concise_analysis_transports_sealed_sidecar_in_fixed_inputs(context):
    import yaml

    from coral.grader.analysis_artifacts import publish_analysis

    parent = context.notes_root / 'nodes/N000/research_analysis_v1.md'
    document = {**concise_payload(['evaluation.md']), 'node_id': 'N000',
                'mode': 'research', 'research_sha': 'a' * 40, 'evaluation_snapshot': 'parent snapshot'}
    publish_analysis(parent, document)
    spec_path = context.notes_root / 'nodes/N001/spec.md'
    spec = yaml.safe_load(spec_path.read_text())
    spec['analysis_refs']['parent_research'] = parent.relative_to(context.notes_root).as_posix()
    spec_path.write_text(yaml.safe_dump(spec))

    def runner(_prompt, roots, _schema, scratch):
        fixed = scratch / 'evidence/notes/nodes/N000/research_analysis_v1.md'
        assert load_document(fixed) == document
        foreign = scratch / 'evidence/diagnostics/analysis-context-N001-research-v1/notes/nodes/N000/research_analysis_v1.md'
        assert load_document(foreign) == document
        return concise_runner(concise_payload(['evaluation.md']))(_prompt, roots, _schema, scratch)

    result = analyze('N001', 'research', context=context, runner=runner, publisher=_publisher(context.notes_root))
    doc = load_document(result.analysis_path)
    assert any(item['path'] == 'notes/nodes/N000/research_analysis_v1.evidence.json'
               for item in doc['evidence_manifest']['evidence_records'])


def test_current_projected_research_record_and_exact_details_are_fixed_evidence(context):
    from autoresearch.analysis import _prepare_evidence_snapshot
    from test_research_record import initialize, record

    r = record(context.coral_dir.parent)
    initialize(r)
    sha = context.attempts[0].commit_hash
    r.begin(1, sha, 'train')
    r.observe(1, {'status': 'completed', 'eligible': True, 'final_eval_loss': 3.8,
                  'diagnostic_checkpoint': {'config': {'layers': [1, 2]},
                                            'files': {'rank0.pt': {'sha256': 'unavailable'}}}}, 'observe')
    r.freeze(1, 'best observed candidate', 'freeze')
    spec = (context.notes_root / 'nodes/N001/spec.md').read_bytes()
    notes = r.store.notes_root
    (notes / 'nodes/N001/spec.md').write_bytes(spec)
    (notes / 'nodes/N001/evaluation.md').write_bytes(
        (context.notes_root / 'nodes/N001/evaluation.md').read_bytes())
    current = replace(context, notes_root=notes)
    reading = json.loads(r.public.read_text())
    ref = reading['iterations'][0]['observations'][0]['detail_ref']
    evidence = resolve_evidence('N001', 'research', context=current)
    assert ref in {item.path for item in evidence.evidence_records}
    assert 'notes/nodes/N001/research.json' in {item.path for item in evidence.evidence_records}
    snapshot = _prepare_evidence_snapshot(evidence, current, context.coral_dir.parent / 'fixed')
    assert json.loads((snapshot / ref).read_text()) == r.read()['iterations'][0]['observations'][0]
    assert json.loads((snapshot / 'notes/nodes/N001/research.json').read_text()) == reading
    (current.coral_dir / 'public' / ref).write_text('{}')
    with pytest.raises(ValueError, match='frozen host record'):
        resolve_evidence('N001', 'research', context=current)
