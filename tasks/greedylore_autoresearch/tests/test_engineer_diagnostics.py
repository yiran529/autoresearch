"""Engineer diagnostics use live claim identity and durable, separate budgets."""

# ruff: noqa: S101, F811
import json
import os
from pathlib import Path

import pytest
from autoresearch import diagnostics
from test_diagnostics import request
from test_workflow_state import _engineer_with_attempts, _git, _state, _store
from test_workflow_state import engineering_ready as engineering_ready
from test_workflow_state import root_run as root_run

from coral.grader.trusted_writes import (
    AgentBinding,
    process_start_time,
    write_trusted_agent_registry,
)


@pytest.fixture
def engineer(engineering_ready):
    coral, repo, sha = engineering_ready
    assignment = _store(coral, repo).reconcile(0, 1)[0]
    binding = AgentBinding(assignment.agent_id, os.getpid(), process_start_time(os.getpid()),
                           str(repo), None)
    write_trusted_agent_registry(coral, [binding])
    scripts = repo / 'experiments'
    scripts.mkdir()
    (scripts / 'probe.py').write_text('print("probe")\n')
    return coral, repo, sha, assignment.agent_id, scripts


def test_live_engineer_runs_with_frozen_candidate_and_separate_budget(engineer):
    coral, repo, sha, agent, scripts = engineer
    payload = request(scripts_dir=str(scripts))

    def execute(task, payload, cancelled):
        cancelled()
        state = task.read()
        assert state['source_role'] == 'engineer'
        assert (task.workspace / 'code' / sha / 'model.txt').read_text() == 'candidate\n'
        assert (task.workspace / 'experiments/probe.py').read_text() == 'print("probe")\n'
        return {'status': 'completed', 'started': True}

    result = diagnostics.handle_diagnostic(payload, {'coral_dir': str(coral),
        'peer_pid': os.getpid()}, executor=execute)
    record = json.loads(Path(result['record_path']).read_text())
    assert record['candidate_sha'] == sha
    assert record['owner_agent_id'] == agent
    assert record['analysis_version'] is None
    assert list((coral / 'public/attempts').glob('*.json'))
    task = diagnostics.DiagnosticTask(coral, result['diagnostic_id'].split('/')[0])
    assert task.read()['executions'] == 1
    assert diagnostics.handle_diagnostic(payload, {'coral_dir': str(coral),
        'peer_pid': os.getpid()}, executor=lambda *_: pytest.fail('duplicate')) == result


@pytest.mark.parametrize('unified', [False, True])
def test_dynamic_engineer_returns_public_paths_without_rewriting_host_evidence(engineer, tmp_path, unified):
    import yaml
    from autoresearch.runtime_artifacts import RuntimeArtifacts

    coral, _, _, agent, scripts = engineer
    state = _state(coral)
    node_id = state['engineering_workers'][agent]['node_id']
    state['nodes'][node_id]['research'].update(protocol='staged-v2', transfer_terminal=True)
    (coral / 'private/autoresearch_state.json').write_text(json.dumps(state))
    (coral / 'config.yaml').write_text(yaml.safe_dump({'grader': {'args': {
        'staged_research': True, 'dynamic_artifact_root': str(tmp_path / 'dynamic'),
        'dynamic_artifact_min_free_bytes': 0}}}))
    from autoresearch.runtime_resources import configured_resources
    data, target = tmp_path / 'data', tmp_path / 'target'
    data.mkdir()
    target.mkdir()
    (target / 'shard').write_text('engineer stream')
    (data / 'shard').symlink_to(target / 'shard')
    config = yaml.safe_load((coral / 'config.yaml').read_text())
    config['grader']['args']['diagnostic_resources'] = [
        {'id': 'c4', 'path': str(data), 'target_roots': [str(target)], 'view': '/resources/c4'}]
    (coral / 'config.yaml').write_text(yaml.safe_dump(config))
    expected_resources = configured_resources(config['grader']['args'])
    RuntimeArtifacts(coral).node_root(node_id)
    if unified:
        (coral / 'public/notes/nodes' / node_id / 'research.json').write_text(json.dumps({'version': 5}))

    def execute(task, payload, cancelled):
        cancelled()
        record = task.records / payload['request_id']
        assert task.read()['runtime']['resources'] == expected_resources
        (record / 'stdout.log').write_text('engineer probe output')
        (record / 'stderr.log').write_text('')
        (record / 'results').mkdir()
        (record / 'results/value.json').write_text('{"valid":true}')
        return {'status': 'completed', 'started': True,
                'stdout_path': str(record / 'stdout.log'), 'stderr_path': str(record / 'stderr.log'),
                'results_path': str(record / 'results')}

    payload = request(scripts_dir=str(scripts))
    context = {'coral_dir': str(coral), 'peer_pid': os.getpid()}
    result = diagnostics.handle_diagnostic(payload, context, executor=execute)
    for field in ('record_path', 'stdout_path', 'stderr_path', 'results_path'):
        assert Path(result[field]).is_relative_to(coral / 'public'), result
        assert Path(result[field]).exists()
    record = json.loads(Path(result['record_path']).read_text())
    if unified:
        assert record['stdout_path'] == result['stdout_path']
        assert Path(result['record_path']).name == 'execution.json'
        assert '/executions/engineer-' in result['record_ref']
    else:
        assert record['stdout_path'].startswith(str(tmp_path / 'dynamic'))
    assert diagnostics.handle_diagnostic(payload, context,
        executor=lambda *_: pytest.fail('reexecuted')) == result
    RuntimeArtifacts(coral).cleanup_node(node_id, terminal=True)
    assert Path(result['stdout_path']).read_text() == 'engineer probe output'
    assert json.loads((Path(result['results_path']) / 'value.json').read_text()) == {'valid': True}


@pytest.mark.parametrize('change', ['completed', 'finalizing', 'foreign', 'dirty', 'escape'])
def test_engineer_diagnostic_rejects_invalid_owner_stage_or_inputs(engineer, change, tmp_path):
    coral, repo, _, agent, scripts = engineer
    state = _state(coral)
    if change == 'completed':
        state['engineering_workers'][agent]['status'] = 'completed'
    elif change == 'finalizing':
        state['engineering_workers'][agent]['finish_requested'] = True
    elif change == 'foreign':
        state['engineering_workers'][agent]['node_id'] = 'N099'
    elif change == 'dirty':
        (repo / 'model.txt').write_text('dirty')
    else:
        scripts = tmp_path
    (coral / 'private/autoresearch_state.json').write_text(json.dumps(state))
    with pytest.raises((ValueError, PermissionError)):
        diagnostics.handle_diagnostic(request(scripts_dir=str(scripts)),
            {'coral_dir': str(coral), 'peer_pid': os.getpid()}, executor=lambda *_: pytest.fail('ran'))


@pytest.mark.parametrize('result_status,limit', [('completed', 10), ('failed', 20)])
def test_engineer_diagnostic_requires_own_scripts_and_does_not_reset_on_resume(engineer, result_status, limit):
    coral, _, _, _, scripts = engineer
    context = {'coral_dir': str(coral), 'peer_pid': os.getpid()}
    with pytest.raises((ValueError, PermissionError), match='scripts'):
        diagnostics.handle_diagnostic(request(), context)
    for n in range(limit):
        diagnostics.handle_diagnostic(request(str(n), scripts_dir=str(scripts)), context,
            executor=lambda *_: {'status': result_status, 'started': True})
    with pytest.raises(ValueError, match='budget'):
        diagnostics.handle_diagnostic(request('beyond-limit', scripts_dir=str(scripts)), context,
            executor=lambda *_: pytest.fail('ran'))


def test_engineer_cli_uses_current_run_without_analyzer_environment(engineer, monkeypatch, capsys):
    from autoresearch import cli
    coral, repo, _, _, scripts = engineer
    monkeypatch.chdir(repo)
    monkeypatch.delenv('CORAL_DIAGNOSTIC_RUN', raising=False)
    monkeypatch.setattr(cli, '_coral_dir', lambda: coral)
    def trusted(run, operation, payload, **_):
        assert run == coral and operation == 'run_diagnostic'
        assert payload['scripts_dir'] == str(scripts)
        return {'status': 'completed'}
    monkeypatch.setattr(cli, 'request_trusted', trusted)
    cli.main(['diagnostic', 'run', '--scripts-dir', str(scripts), '--',
              'python', 'experiments/probe.py'])
    assert 'completed' in capsys.readouterr().out


def test_diagnostic_records_are_sealed_and_cannot_change_after_publication(engineer, engineering_ready):
    from autoresearch.analysis import AnalysisContext, _artifact_evidence, resolve_evidence
    from autoresearch.lifecycle import run_worker

    coral, repo, _, agent, scripts = engineer
    result = diagnostics.handle_diagnostic(request(scripts_dir=str(scripts)),
        {'coral_dir': str(coral), 'peer_pid': os.getpid()},
        executor=lambda *_: {'status': 'completed', 'started': True})
    store, node, body = _engineer_with_attempts(engineering_ready, count=1)
    store.submit_engineering_analysis(agent, body)
    assert run_worker(str(coral))['errors'] == {}
    document = json.loads((node / 'engineering_analysis_v1.json').read_text())
    records = document['evidence_manifest']['evidence_records']
    diagnostic_records = [r for r in records if r['path'].startswith('diagnostics/')]
    assert diagnostic_records and all(r['status'] == 'present' and r['sha256'] for r in diagnostic_records)
    with pytest.raises(PermissionError):
        diagnostics.handle_diagnostic(request('after-finish', scripts_dir=str(scripts)),
            {'coral_dir': str(coral), 'peer_pid': os.getpid()})
    from coral.hub.attempts import read_attempts
    context = AnalysisContext(coral, coral / 'public/notes', None, tuple(read_attempts(coral)),
                              coral / 'public/eval_logs', repo)
    current = resolve_evidence('N001', 'engineering', context=context)
    _artifact_evidence(document, current, context)
    Path(result['record_path']).write_text('changed evidence')
    with pytest.raises(ValueError, match='changed'):
        _artifact_evidence(document, current, context)


def test_finish_rejects_running_diagnostic(engineer, engineering_ready):
    coral, _, _, agent, scripts = engineer
    def execute(task, *_):
        store, _, body = _engineer_with_attempts(engineering_ready, count=1)
        with pytest.raises(ValueError, match='running Engineering diagnostic'):
            store.submit_engineering_analysis(agent, body)
        return {'status': 'completed', 'started': True}
    diagnostics.handle_diagnostic(request(scripts_dir=str(scripts)),
        {'coral_dir': str(coral), 'peer_pid': os.getpid()}, executor=execute)


def test_finish_waits_for_brief_workflow_recovery_without_reporting_active_diagnostic(
    engineer, engineering_ready,
):
    import fcntl
    from concurrent.futures import ThreadPoolExecutor
    from concurrent.futures import TimeoutError as FutureTimeoutError

    coral, _, _, agent, _ = engineer
    store, _, body = _engineer_with_attempts(engineering_ready, count=1)
    with ThreadPoolExecutor(max_workers=1) as pool:
        with (coral / 'private/workflow-recovery.lock').open('a+b') as gate:
            fcntl.flock(gate, fcntl.LOCK_EX)
            future = pool.submit(store.submit_engineering_analysis, agent, body)
            try:
                with pytest.raises(FutureTimeoutError):
                    future.result(timeout=0.05)
            finally:
                fcntl.flock(gate, fcntl.LOCK_UN)
        future.result(timeout=5)
    state = json.loads(store.state_path.read_text())
    assert state['engineering_workers'][agent]['finish_requested'] is True


def test_candidate_snapshot_preserves_executable_helpers(engineer):
    coral, repo, _, _, scripts = engineer
    helper = repo / 'helper.sh'
    helper.write_text('#!/bin/sh\necho helper\n')
    helper.chmod(0o755)
    _git(repo, 'add', 'helper.sh')
    _git(repo, 'commit', '-m', 'executable helper')
    sha = _git(repo, 'rev-parse', 'HEAD')
    def execute(task, *_):
        assert (task.workspace / 'code' / sha / 'helper.sh').stat().st_mode & 0o100
        return {'status': 'completed', 'started': True}
    result = diagnostics.handle_diagnostic(request(scripts_dir=str(scripts)),
        {'coral_dir': str(coral), 'peer_pid': os.getpid()}, executor=execute)
    assert result['status'] == 'completed'


def test_engineer_executor_archives_outputs_and_reads_frozen_code(engineer, monkeypatch):
    """Real CPU subprocess; GPU reservation and namespace execution substituted."""
    import sys

    from autoresearch import diagnostic_sandbox as sandbox

    coral, repo, _, _, scripts = engineer
    source = ('import os\nfrom pathlib import Path\n'
              'p=Path(os.environ["CORAL_DIAGNOSTIC_CODE"])/"model.txt"\n'
              'assert p.read_text()=="candidate\\n"\n'
              'Path("results/value.json").write_text("verified frozen code")\n'
              'print("diagnostic completed")\n')
    (scripts / 'probe.py').write_text(source)
    class Reservation:
        indices = (0,)
        uuids = ('GPU-test',)
        def __enter__(self):
            return self
        def __exit__(self, *_):
            pass
        def check_exclusive(self, _):
            pass
    def reserve(*_, **kwargs):
        assert kwargs['source_role'] == 'engineer'
        (repo / 'model.txt').write_text('changed live code')
        return Reservation()
    original_build = sandbox.build_sandbox
    def cpu_command(workspace, roots, devices, argv, *, write_sources=None, **kwargs):
        original_build(workspace, roots, devices, argv, write_sources=write_sources, **kwargs)
        if not write_sources:
            return argv
        return [sys.executable, '-c',
                f'import os,runpy; os.chdir({str(write_sources["results"].parent)!r}); '
                'runpy.run_path("experiments/probe.py")']
    monkeypatch.setattr(sandbox.shutil, 'which', lambda _: '/unused/bwrap')
    monkeypatch.setattr(sandbox, 'reserve_idle_gpus', reserve)
    monkeypatch.setattr(sandbox, 'device_minors_for_uuids', lambda _: [0])
    monkeypatch.setattr(sandbox, 'build_sandbox', cpu_command)
    result = diagnostics.handle_diagnostic(request(scripts_dir=str(scripts)),
        {'coral_dir': str(coral), 'peer_pid': os.getpid()})
    assert result['status'] == 'completed'
    record = Path(result['record_path']).parent
    assert (record / 'stdout.log').read_text() == 'diagnostic completed\n'
    assert (record / 'scripts/probe.py').read_text() == source
    assert (record / 'results/value.json').read_text() == 'verified frozen code'


def test_registered_researcher_cannot_request_gpu_diagnostic(engineer):
    coral, repo, _, _, scripts = engineer
    binding = AgentBinding('research-N001', os.getpid(), process_start_time(os.getpid()), str(repo), None)
    write_trusted_agent_registry(coral, [binding])
    with pytest.raises(PermissionError, match='active Engineer'):
        diagnostics.handle_diagnostic(request(scripts_dir=str(scripts)),
            {'coral_dir': str(coral), 'peer_pid': os.getpid()}, executor=lambda *_: pytest.fail('ran'))


def test_engineer_scripts_cannot_follow_symlink(engineer, tmp_path):
    coral, _, _, _, scripts = engineer
    outside = tmp_path / 'outside'
    outside.mkdir()
    link = scripts / 'link'
    link.symlink_to(outside, target_is_directory=True)
    with pytest.raises(OSError):
        diagnostics.handle_diagnostic(request(scripts_dir=str(link)),
            {'coral_dir': str(coral), 'peer_pid': os.getpid()}, executor=lambda *_: pytest.fail('ran'))
    result = diagnostics.handle_diagnostic(request('fixed', scripts_dir=str(scripts)),
        {'coral_dir': str(coral), 'peer_pid': os.getpid()},
        executor=lambda *_: {'status': 'completed', 'started': True})
    assert result['status'] == 'completed'


def test_scratch_identity_is_saved_per_worker_and_new_run(engineering_ready, tmp_path):
    import shutil

    coral, repo, _ = engineering_ready
    template = tmp_path / 'pre-allocation'
    shutil.copytree(coral, template)
    other = tmp_path / 'other-coral'
    shutil.copytree(template, other)
    store = _store(coral, repo)
    agent = store.reconcile(0, 1)[0].agent_id
    first = store.claim_engineering(agent, 'N001')['scratch_dir']
    assert store.claim_engineering(agent, 'N001')['scratch_dir'] == first
    assert _store(coral, repo).claim_engineering(agent, 'N001')['scratch_dir'] == first
    assert Path(first).parent.parent == Path('/tmp/coral-engineer')
    assert len(Path(first).parent.name) == 32
    other_store = _store(other, repo)
    assert other_store.reconcile(0, 1)[0].agent_id == agent
    assert other_store.claim_engineering(agent, 'N001')['scratch_dir'] != first
    shutil.rmtree(coral)
    shutil.copytree(template, coral)
    recreated = _store(coral, repo)
    assert recreated.reconcile(0, 1)[0].agent_id == agent
    assert recreated.claim_engineering(agent, 'N001')['scratch_dir'] != first


def test_scratch_owner_enforced_and_historical_request_replays(engineer, tmp_path):
    import shutil

    coral, repo, _, agent, _ = engineer
    scratch = Path(_store(coral, repo).claim_engineering(agent, 'N001')['scratch_dir'])
    scripts = scratch / 'experiments'
    scripts.mkdir(parents=True, exist_ok=True)
    (scripts / 'probe.py').write_text('print("probe")\n')
    context = {'coral_dir': str(coral), 'peer_pid': os.getpid()}
    try:
        payload = request('owned', scripts_dir=str(scripts))
        result = diagnostics.handle_diagnostic(payload, context,
            executor=lambda *_: {'status': 'completed', 'started': True})
        task = diagnostics.DiagnosticTask(coral, result['diagnostic_id'].split('/')[0])
        for forbidden in (Path('/tmp') / agent / 'experiments',
                          Path('/tmp/coral-engineer') / ('a' * 32) / agent / 'experiments'):
            with pytest.raises(PermissionError, match='claim|scratch'):
                diagnostics.handle_diagnostic(request('forbidden', scripts_dir=str(forbidden)), context,
                    executor=lambda *_: pytest.fail('foreign scripts executed'))
            assert task.read()['executions'] == 1
        # Represent an already accepted request under the previous path policy.
        state = task.read()
        old_payload = request('historic', scripts_dir=str(Path('/tmp') / agent / 'experiments'))
        historic_result = dict(state['requests']['owned']['result'])
        historic_result['diagnostic_id'] = f'{task.task_id}/historic'
        historic_result['record_path'] = str(task.records / 'historic' / 'record.json')
        historic_result['record_ref'] = f'diagnostics/{task.task_id}/records/historic/record.json'
        shutil.copytree(task.records / 'owned', task.records / 'historic')
        historic_record = json.loads((task.records / 'historic/record.json').read_text())
        historic_record.update(old_payload, **historic_result)
        (task.records / 'historic/record.json').write_text(json.dumps(historic_record))
        state['requests']['historic'] = {'request': old_payload, 'result': historic_result}
        state['executions'] = 2
        task.path.write_text(json.dumps(state))
        replay = diagnostics.handle_diagnostic(old_payload, context,
            executor=lambda *_: pytest.fail('historical request reexecuted'))
        assert replay == historic_result
        assert task.read()['executions'] == 2
        changed = dict(old_payload, timeout=old_payload['timeout'] + 1)
        with pytest.raises(ValueError, match='identity'):
            diagnostics.handle_diagnostic(changed, context, executor=lambda *_: pytest.fail('ran'))
    finally:
        shutil.rmtree(scratch.parent, ignore_errors=True)


@pytest.mark.parametrize('migration', ['claim', 'reconcile'])
def test_legacy_worker_gets_scratch_without_losing_saved_state(engineer, migration):
    coral, repo, _, agent, _ = engineer
    state = _state(coral)
    worker = state['engineering_workers'][agent]
    worker.pop('scratch_identity', None)
    worker['saved_request_marker'] = {'request': 'accepted'}
    (coral / 'private/autoresearch_state.json').write_text(json.dumps(state))
    store = _store(coral, repo)
    if migration == 'reconcile':
        store.reconcile(0, 1)
    claim = store.claim_engineering(agent, 'N001')
    assert claim['scratch_dir'] == str(Path('/tmp/coral-engineer') /
                                       _state(coral)['engineering_workers'][agent]['scratch_identity'] / agent)
    assert _state(coral)['engineering_workers'][agent]['saved_request_marker'] == {'request': 'accepted'}


def test_inflight_legacy_diagnostic_uses_migrated_worker(engineer, monkeypatch):
    from autoresearch import engineer_diagnostics

    coral, repo, _, agent, _ = engineer
    state = _state(coral)
    state['engineering_workers'][agent].pop('scratch_identity')
    (coral / 'private/autoresearch_state.json').write_text(json.dumps(state))
    from uuid import uuid4

    token = uuid4().hex
    scratch = Path('/tmp/coral-engineer') / token / agent
    # Claim migrates the worker after the first authorization returns its snapshot.
    monkeypatch.setattr('autoresearch.engineer_scratch.secrets.token_hex', lambda _: token)
    original = engineer_diagnostics._authorize
    calls = 0
    def authorize(run, binding):
        nonlocal calls
        worker = original(run, binding)
        calls += 1
        if calls == 1:
            assert _store(coral, repo).claim_engineering(agent, 'N001')['scratch_dir'] == str(scratch)
        return worker
    monkeypatch.setattr(engineer_diagnostics, '_authorize', authorize)
    scripts = scratch / 'experiments'
    scripts.mkdir(parents=True, exist_ok=True)
    (scripts / 'probe.py').write_text('print("ok")\n')
    try:
        result = diagnostics.handle_diagnostic(request(scripts_dir=str(scripts)),
            {'coral_dir': str(coral), 'peer_pid': os.getpid()},
            executor=lambda *_: {'status': 'completed', 'started': True})
        assert result['status'] == 'completed'
    finally:
        import shutil
        shutil.rmtree(scratch.parent, ignore_errors=True)


def test_legacy_worker_can_run_worktree_scripts_before_migration(engineer):
    coral, _, _, agent, scripts = engineer
    state = _state(coral)
    state['engineering_workers'][agent].pop('scratch_identity')
    (coral / 'private/autoresearch_state.json').write_text(json.dumps(state))
    result = diagnostics.handle_diagnostic(request(scripts_dir=str(scripts)),
        {'coral_dir': str(coral), 'peer_pid': os.getpid()},
        executor=lambda *_: {'status': 'completed', 'started': True})
    assert result['status'] == 'completed'


def test_scratch_scripts_execute_from_staged_snapshot(engineer):
    import shutil
    import subprocess
    import sys

    coral, repo, _, agent, _ = engineer
    scratch = Path(_store(coral, repo).claim_engineering(agent, 'N001')['scratch_dir'])
    scripts = scratch / 'experiments'
    scripts.mkdir(parents=True, exist_ok=True)
    (scripts / 'probe.py').write_text('print("owned staged script executed")\n')
    def execute(task, *_):
        completed = subprocess.run([sys.executable, str(task.workspace / 'experiments/probe.py')],
                                   capture_output=True, text=True, check=True)
        assert completed.stdout == 'owned staged script executed\n'
        return {'status': 'completed', 'started': True}
    try:
        result = diagnostics.handle_diagnostic(request(scripts_dir=str(scripts)),
            {'coral_dir': str(coral), 'peer_pid': os.getpid()}, executor=execute)
        assert result['status'] == 'completed'
    finally:
        shutil.rmtree(scratch.parent, ignore_errors=True)
