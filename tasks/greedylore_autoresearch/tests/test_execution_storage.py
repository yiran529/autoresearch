"""Canonical execution evidence keeps originals and identity across replay."""
# ruff: noqa: S101
import json
from types import SimpleNamespace

import pytest


def storage(tmp_path):
    from autoresearch.execution_storage import ExecutionStorage
    coral = tmp_path / '.coral'
    host = SimpleNamespace(node_id='N001', agent_id='researcher',
        store=SimpleNamespace(coral_dir=coral, notes_root=coral / 'public/notes'),
        record=SimpleNamespace(read=lambda: {'version': 5}))
    return ExecutionStorage(host)


def test_record_failure_and_replay_preserve_identity_and_original_logs(tmp_path):
    records = storage(tmp_path)
    job = {'kind': 'train', 'request_id': 'segment-1', 'sha': 'a' * 40,
           'iteration': 1, 'pause_after_steps': 20}
    outputs = records.public(job)
    outputs.mkdir(parents=True)
    (outputs / 'child.stdout.log').write_text('actual child output\n')
    records.write(job, 'running')
    records.write(job, 'infra_failed', {'status': 'infra_failed', 'reason': 'interrupted'})
    path = outputs.parent / 'execution.json'
    failed = json.loads(path.read_text())
    assert failed['execution_id'] == 'segment-1'
    assert failed['state'] == 'infra_failed'
    assert failed['code_sha'] == job['sha']
    assert failed['budget']['pause_after_steps'] == 20
    assert failed['artifacts']['stdout'] == ['outputs/child.stdout.log']
    records.write(job, 'completed', {'status': 'completed', 'update_step': 20})
    recovered = json.loads(path.read_text())
    assert recovered['created_at'] == failed['created_at']
    assert recovered['result']['update_step'] == 20
    assert (outputs / 'child.stdout.log').read_text() == 'actual child output\n'
    with pytest.raises(ValueError, match='identity'):
        records.write({**job, 'sha': 'b' * 40}, 'running')


def test_legacy_layout_and_transfer_identity(tmp_path):
    records = storage(tmp_path)
    job = {'kind': 'transfer', 'request_id': 'finish', 'sha': 'a' * 40}
    assert records.public(job).parts[-3:] == ('executions', 'finish-transfer', 'outputs')
    records.host.record.read = lambda: {'version': 4}
    assert records.public(job).parts[-3:] == ('eval_logs', 'a' * 40, 'finish-transfer')
    records.write(job, 'completed', {'status': 'completed'})
    assert not list(tmp_path.rglob('execution.json'))


def test_execution_path_rejects_traversal(tmp_path):
    records = storage(tmp_path)
    with pytest.raises(ValueError):
        records.public({'request_id': '../escape', 'kind': 'train', 'sha': 'a' * 40})


@pytest.mark.parametrize('failure', [False, True])
def test_executor_archives_node_local_originals_on_success_and_failure(tmp_path, failure):
    import yaml
    from autoresearch.runtime_artifacts import RuntimeArtifacts
    from autoresearch.staged_execution import Execution

    records = storage(tmp_path)
    coral = records.coral
    coral.mkdir(parents=True)
    (coral / 'config.yaml').write_text(yaml.safe_dump({'grader': {'args': {
        'dynamic_artifact_root': str(tmp_path / 'dynamic'), 'dynamic_artifact_min_free_bytes': 0}}}))
    backend = Execution.__new__(Execution)
    backend.host, backend.coral = records.host, coral
    backend.artifacts = RuntimeArtifacts(coral)
    job = {'kind': 'diagnostic', 'request_id': 'probe', 'sha': 'a' * 40, 'iteration': 1}
    records.host.record.read = lambda: {'version': 5, 'iterations': [{'code_sha': 'a' * 40}]}

    def execute(host, current):
        work = backend.artifacts.path('N001', 'runs/probe')
        work.mkdir(parents=True)
        (work / 'probe.stdout.log').write_text('actual output\n')
        (work / 'probe.stderr.log').write_text('actual error\n' if failure else '')
        result = {'status': 'failed' if failure else 'completed'}
        (work / 'diagnostic-result.json').write_text(json.dumps(result))
        if failure:
            raise ValueError('candidate failed')
        return result

    backend._execute = execute
    if failure:
        with pytest.raises(ValueError, match='candidate failed'):
            backend.run(records.host, job)
    else:
        backend.run(records.host, job)
    public = records.public(job)
    record = json.loads((public.parent / 'execution.json').read_text())
    assert record['state'] == ('failed' if failure else 'completed')
    assert record['artifacts']['stdout'] == ['outputs/probe.stdout.log']
    assert (public / 'probe.stdout.log').read_text() == 'actual output\n'
    assert not (coral / 'public/eval_logs').exists()
    recovered = backend.recover_diagnostic(job)
    assert recovered['status'] == record['state']
    assert recovered['publication']['status'] == 'completed'
    assert not (coral / 'public/research_diagnostics').exists()


def test_controller_publishes_lifecycle_and_does_not_reexecute_completed_job(tmp_path):
    from test_staged_research import host

    controller, record, backend = host(tmp_path)
    private = json.loads(record.private.read_text())
    private['document']['version'] = 5
    record.private.write_text(json.dumps(private))
    controller.enqueue('train', {'iteration': 1, 'sha': 'b' * 40}, 'train-once', {})
    path = record.store.notes_root / 'nodes/N001/executions/train-once/execution.json'
    assert json.loads(path.read_text())['state'] == 'queued'
    controller.drain()
    controller.drain()
    saved = json.loads(path.read_text())
    assert saved['state'] == 'completed'
    assert saved['result']['update_step'] == 2500
    assert len(backend.calls) == 1
    # The test backend produces no files: the public record must say so.
    assert saved['artifacts']['outputs'] is None


@pytest.mark.parametrize('retry_final', [False, True])
def test_v5_train_timing_and_final_components_publish_originals_once(tmp_path, retry_final):
    """Real controller/archive adapters; synthetic expensive measurements only."""
    import yaml
    from autoresearch.runtime_artifacts import RuntimeArtifacts
    from autoresearch.staged_execution import Execution
    from test_final_evaluation import final_host, finish, train

    controller, record, measurements = final_host(tmp_path)
    private = json.loads(record.private.read_text())
    private['document']['version'] = 5
    record.private.write_text(json.dumps(private))
    coral = controller.store.coral_dir
    (coral / 'config.yaml').write_text(yaml.safe_dump({'grader': {'args': {
        'staged_research': True, 'dynamic_artifact_root': str(tmp_path / 'dynamic'),
        'dynamic_artifact_min_free_bytes': 0}}}))
    backend = Execution.__new__(Execution)
    backend.host, backend.coral = controller, coral
    backend.artifacts = RuntimeArtifacts(coral)
    backend.interval = 1000
    backend.release, backend.finish = measurements.release, measurements.finish

    def measure(host, job):
        work = backend.artifacts.path(host.node_id, 'runs/' + backend.records.identity(job))
        work.mkdir(parents=True)
        (work / 'measurement.stdout.log').write_text('synthetic ' + job['kind'] + '\n')
        (work / 'measurement.stderr.log').write_text('')
        result = measurements.run(host, job)
        (work / 'measurement.json').write_text(json.dumps(result))
        return result

    backend._execute = measure
    controller.backend = backend
    train(controller)
    controller.enqueue('timing', {'iteration': 1, 'sha': 'b' * 40}, 'dev-timing', {})
    controller.drain()
    if retry_final:
        measurements.fail_workload = 'resnet18_cifar100_muon'
    finish(controller)
    if retry_final:
        assert not controller.status()['transfer_terminal']
        measurements.fail_workload = None
        finish(controller, 'retry')
    assert controller.status()['transfer_terminal']
    assert record.read()['frozen']
    executions = controller.store.notes_root / 'nodes/N001/executions'
    saved = [json.loads(path.read_text()) for path in executions.glob('*/execution.json')]
    assert len(saved) == (6 if retry_final else 5)
    assert sum(row['kind'] == 'final_timing' for row in saved) == 1
    assert sum(row['state'] == 'infra_failed' for row in saved) == int(retry_final)
    for row in saved:
        directory = executions / row['execution_id']
        assert (directory / 'outputs/measurement.stdout.log').read_text() == 'synthetic ' + row['kind'] + '\n'
        assert row['artifacts']['stdout'] == ['outputs/measurement.stdout.log']
        if row['state'] == 'completed':
            assert (directory / 'outputs/measurement.json').is_file()
    for rows in record.read()['final_evaluation'].values():
        for row in rows:
            result = row['result']
            assert (coral / 'public' / result['evidence_path']).is_dir()
            assert (coral / 'public' / result['execution_record']).is_file()
    calls = list(measurements.calls)
    controller.drain()
    assert measurements.calls == calls
    assert not (coral / 'public/eval_logs').exists()


@pytest.mark.parametrize('prefix', ['analyzer-', 'engineer-', 'engineering-'])
def test_research_requests_cannot_collide_with_other_role_execution_ids(tmp_path, prefix):
    records = storage(tmp_path)
    with pytest.raises(ValueError, match='role namespace'):
        records.identity({'request_id': prefix + 'run', 'kind': 'train'})
