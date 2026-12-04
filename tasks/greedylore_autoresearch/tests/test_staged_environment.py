"""Provision fresh candidate snapshots before asking for retained GPUs."""
# ruff: noqa: S101
import os
from pathlib import Path

import pytest
import yaml
from autoresearch.staged_execution import Execution
from test_staged_research import host


def execution(tmp_path):
    h, _, _ = host(tmp_path)
    external=tmp_path/'external'
    (h.store.coral_dir/'config.yaml').write_text(yaml.safe_dump({'grader': {'args': {
        'staged_research': True, 'dynamic_artifact_root': str(external),
        'research_uv_cache_dir': str(tmp_path/'shared-cache')}}}))
    return Execution(h)


def test_dependency_cache_is_shared_but_generated_caches_are_node_owned(tmp_path):
    backend=execution(tmp_path)
    work=backend.artifacts.path('N001','runs/test')
    work.mkdir(parents=True)
    env=backend._environment(work)
    assert env['UV_CACHE_DIR']==str(tmp_path/'shared-cache')
    assert Path(env['TRITON_CACHE_DIR']).is_relative_to(backend.artifacts.node_root('N001'))


def test_real_offline_provisioning_failure_is_infra_and_blocks_admission(tmp_path, monkeypatch):
    from greedylore_autoresearch_grader.gpu import InfraFailure
    backend=execution(tmp_path)
    work=backend.artifacts.path('N001','runs/test')
    work.mkdir(parents=True)
    code=work/'code'
    code.mkdir()
    uv=work/'uv'
    uv.write_text('#!/bin/sh\necho "missing offline wheel" >&2\nexit 2\n')
    uv.chmod(0o755)
    monkeypatch.setenv('PATH',str(work)+os.pathsep+os.environ['PATH'])
    with pytest.raises(InfraFailure,match='environment'):
        backend._prepare_environment(code,work)
    assert (backend.coral/'private/research_infrastructure_block.json').is_file()
    assert 'missing offline wheel' in (work/'environment.stderr.log').read_text()


def test_setup_only_retry_does_not_require_nonexistent_checkpoint(tmp_path):
    backend=execution(tmp_path)
    row={'runs':[{'request_id':'one.begin'},{'request_id':'two.begin'}],
         'observations':[{'status':'infra_failed','phase':'environment_setup'}]}
    assert backend._resume(row, 'llama130m_muon', 4000) is None


@pytest.mark.parametrize(('socket_conflict', 'recorded_step'), [(True, False), (True, True), (False, False)])
def test_only_rendezvous_port_conflict_before_training_is_retryable(
    tmp_path, monkeypatch, socket_conflict, recorded_step,
):
    from types import SimpleNamespace

    from autoresearch import engineer_diagnostics
    from greedylore_autoresearch_grader import process

    backend = execution(tmp_path)
    h = backend.host
    h.store.repo_path = tmp_path
    h.backend = backend
    backend.lease = SimpleNamespace(borrow=lambda: SimpleNamespace(
        indices=(0, 1, 2, 3), check_exclusive=lambda *_: None),
        register_job=lambda *_: None, clear_job=lambda *_: None)
    monkeypatch.setattr(backend, '_ready', lambda _: None)
    monkeypatch.setattr(backend, '_prepare_environment', lambda *_: None)
    monkeypatch.setattr(engineer_diagnostics, '_snapshot_commit', lambda *_: None)
    calls = []

    def run(spec, **_kwargs):
        calls.append(spec.command)
        if recorded_step:
            Path(spec.command[spec.command.index('--training_metrics') + 1]).write_text('{"update_step":1}\n')
        stderr = ('  File "/venv/torch/distributed/rendezvous.py", line 185, in _create_c10d_store\n'
                  '    return TCPStore(\n'
                  'RuntimeError: The server socket has failed to listen on any local network address. '
                  'code: -98, name: EADDRINUSE, message: address already in use' if socket_conflict else
                  'RuntimeError: candidate error mentions EADDRINUSE')
        return process.ProcessResult(spec.command, {}, 1, '', '', False, (), '', '', stderr)

    monkeypatch.setattr(process, 'run_process_group', run)
    payload = {'iteration': 1, 'sha': 'b' * 40}
    h.enqueue('train', payload, 'first', {})
    h.drain()
    first = h.wait('first')['result']
    assert len(calls) == 1, first
    if socket_conflict and not recorded_step:
        assert first['status'] == 'infra_failed' and first['phase'] == 'distributed_init', first
        h.enqueue('train', payload, 'retry', {})
        h.drain()
        assert len(calls) == 2 and '--resume_checkpoint' not in calls[1]
        assert h.wait('retry')['result']['phase'] == 'distributed_init'
    else:
        assert first['status'] == 'failed' and 'candidate training failed' in first['reason']


def test_runtime_preflight_failure_is_infra_before_gpu_launch(tmp_path):
    from greedylore_autoresearch_grader.runtime import InfraFailure
    backend = execution(tmp_path)
    work = backend.artifacts.path('N001', 'runs/preflight')
    work.mkdir(parents=True)
    code = work / 'code'
    interpreter = code / '.venv/bin/python'
    interpreter.parent.mkdir(parents=True)
    interpreter.write_text('#!/bin/sh\necho "OSError: AF_UNIX path too long" >&2\nexit 1\n')
    interpreter.chmod(0o755)
    with pytest.raises(InfraFailure, match='preflight'):
        backend._prepare_runtime(code, work)
    assert 'AF_UNIX' in (work / 'runtime-preflight.stderr.log').read_text()
    assert (backend.coral / 'private/research_infrastructure_block.json').exists()


def test_research_diagnostic_returns_public_paths_and_preserves_host_record(tmp_path, monkeypatch):
    import json

    from autoresearch import staged_diagnostics

    backend = execution(tmp_path)
    work = backend.artifacts.path('N001', 'runs/probe')
    work.mkdir(parents=True)
    public = backend.coral / 'public/eval_logs/candidate/probe'

    def probe(_backend, job, code, work, row):
        record = work / 'records/probe'
        (record / 'results').mkdir(parents=True)
        (record / 'stdout.log').write_text('research probe output')
        (record / 'stderr.log').write_text('')
        result = {'status': 'failed', 'stdout_path': str(record / 'stdout.log'),
                  'stderr_path': str(record / 'stderr.log'), 'results_path': str(record / 'results')}
        (record / 'record.json').write_text(json.dumps(result))
        result['record_path'] = str(record / 'record.json')
        return result

    monkeypatch.setattr(staged_diagnostics, 'execute', probe)
    result = backend._diagnostic({'request_id': 'probe'}, work / 'code', work, public, {})
    for field in ('record_path', 'stdout_path', 'stderr_path'):
        assert Path(result[field]).is_relative_to(public), result
        assert Path(result[field]).exists()
    assert 'results_path' not in result  # Empty results directories are not archived.
    assert 'results_path' in result['unavailable_artifacts']
    record = json.loads(Path(result['record_path']).read_text())
    assert record['stdout_path'].startswith(str(backend.artifacts.root))
    backend.artifacts.cleanup_node('N001', terminal=True)
    assert Path(result['stdout_path']).read_text() == 'research probe output'
