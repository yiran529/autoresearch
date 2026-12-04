"""Recover completed final work across the external-to-private cache window."""
# ruff: noqa: S101
from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml
from test_final_contract import final_contract


def final_run(tmp_path, workload='llama60m_adamw', *, validated_cache=True, first_hit=False):
    from autoresearch.runtime_artifacts import RuntimeArtifacts
    from autoresearch.staged_execution import Execution
    from greedylore_autoresearch_grader.quality import build_quality_command

    contract = final_contract(tmp_path)
    if first_hit:
        from greedylore_autoresearch_grader.contract import EvalContract

        raw = yaml.safe_load(contract.path.read_text())
        raw.pop('communication')
        raw.update(schema_version=7, utility={'version': 'root-loss-bytes-timing-v1',
            'communication': {'accounting': 'collective-ring-bytes-v1', 'max_root_ratio': 1.05,
                'targets': {name: {'target_loss': 3.5, 'eval_every': 500}
                            for name in raw['quality']['workloads']}}})
        contract.path.write_text(yaml.safe_dump(raw))
        contract = EvalContract.load(contract.path)
    coral = tmp_path / '.coral'
    (coral / 'private').mkdir(parents=True)
    (coral / 'private/eval_contract.yaml').write_text(contract.path.read_text())
    (coral / 'config.yaml').write_text(yaml.safe_dump({'grader': {'args': {
        'dynamic_artifact_root': str(tmp_path / 'runtime'), 'dynamic_artifact_min_free_bytes': 0}}}))
    execution = Execution.__new__(Execution)
    execution.coral = coral
    execution.host = SimpleNamespace(node_id='N001',
        store=SimpleNamespace(coral_dir=coral), record=SimpleNamespace(read=lambda: {'version': 4}))
    execution.interval = 1000
    execution.artifacts = RuntimeArtifacts(coral)
    job = dict(kind='final_quality', sha='b' * 40, request_id='final-quality-one',
               workload=workload, canonical={'contract_hash': contract.contract_hash})
    work = execution.artifacts.path('N001', 'runs/final-quality-one')
    output = work / 'quality' / workload
    output.mkdir(parents=True)
    code = execution.artifacts.path('N001', f"code/{job['sha']}")
    code.mkdir(parents=True)
    profile = contract.quality[workload]
    spec = build_quality_command(profile, code, output, [0, 1, 2, 3],
        checkpoint_root=work / 'checkpoints' / workload, checkpoint_interval_steps=1000,
        training_metrics=work / 'training_metrics.jsonl')
    # Host records the actual from-scratch launch before children write meter
    # segments at complete update/checkpoint boundaries.
    (work / 'communication-resume.json').write_text(json.dumps({'checkpoint': None}))
    for rank in range(profile['gpu_count']):
        rows = []
        for start in range(0, profile['stop_after_steps'], 1000):
            end = min(start + 1000, profile['stop_after_steps'])
            rows.append(json.dumps({
                'metadata': {'accounting_version': 'collective-ring-bytes-v1',
                    'measurement_id': f'{contract.contract_hash}:{workload}',
                    'rank': rank, 'world_size': profile['gpu_count'], 'phase': 'quality',
                    'start_step': start, 'end_step': end},
                'sent_bytes': (end - start) * 150_000_000, 'valid': True,
            }))
        (output / 'communication' / f'rank-{rank}.jsonl').write_text('\n'.join(rows) + '\n')
    process = dict(command=list(spec.command), returncode=0, timed_out=False,
                   infra_failure=None, stdout_log='train.stdout.log', stderr_log='train.stderr.log')
    (work / 'process.json').write_text(json.dumps(process))
    result = dict(status='completed', contract_hash=contract.contract_hash,
                  world_size=4, update_step=profile['stop_after_steps'])
    if profile['model'] == 'resnet18':
        from test_validation_vision import validation_payload
        result.update(validation_payload(profile))
    else:
        result['final_eval_loss'] = 3.
    result_path = work / 'quality-result.json' if validated_cache else output / 'all_results.json'
    result_path.write_text(json.dumps(result))
    return execution, job, work, result_path, process


@pytest.mark.parametrize('workload', ['llama60m_adamw', 'resnet18_cifar100_muon'])
@pytest.mark.parametrize('validated_cache', [True, False])
def test_completed_external_result_is_promoted_without_training(tmp_path, workload, validated_cache):
    execution, job, work, result_path, _ = final_run(tmp_path, workload, validated_cache=validated_cache)
    original = result_path.read_bytes()
    result = execution.recover_final(job)
    assert result is not None
    assert result['status'] == 'completed'
    assert result['run_id'] == 'final-quality-one'
    assert result['evidence_path'] == f"eval_logs/{job['sha']}/final-quality-one"
    assert result['eligible'] is False
    assert result['communication']['modeled_bytes'] == result['update_step'] * 4 * 150_000_000
    assert result['communication']['start_step'] == 0
    assert result['communication']['end_step'] == result['update_step']
    saved = json.loads(execution._final_cache(job).read_text())
    assert saved['result'] == result
    assert result_path.read_bytes() == original
    public = execution.coral / 'public' / result['evidence_path']
    assert json.loads((public / 'process.json').read_text())['returncode'] == 0
    assert (public / result_path.relative_to(work)).read_bytes() == original
    # The host-owned cache survives loss of the external runtime result.
    result_path.unlink()
    (work / 'process.json').unlink()
    assert execution.recover_final(job) == result


@pytest.mark.parametrize('change', ['candidate', 'request', 'contract', 'failed', 'timed_out', 'infra'])
def test_foreign_or_incomplete_process_cannot_certify_external_result(tmp_path, change):
    from greedylore_autoresearch_grader.gpu import InfraFailure
    execution, job, work, _, process = final_run(tmp_path)
    if change in {'candidate', 'request', 'contract'}:
        flag = {'candidate': '--project', 'request': '--output_dir', 'contract': '--contract_hash'}[change]
        process['command'][process['command'].index(flag) + 1] = 'foreign'
    elif change == 'failed':
        process['returncode'] = 1
    elif change == 'timed_out':
        process['timed_out'] = True
    else:
        process['infra_failure'] = 'process ownership lost'
    (work / 'process.json').write_text(json.dumps(process))
    with pytest.raises(InfraFailure):
        execution.recover_final(job)
    assert not execution._final_cache(job).exists()


@pytest.mark.parametrize('workload,field,value', [
    ('llama60m_adamw', 'status', 'paused'),
    ('llama60m_adamw', 'update_step', 1),
    ('llama60m_adamw', 'world_size', 1),
    ('llama60m_adamw', 'contract_hash', 'foreign'),
    ('llama60m_adamw', 'final_eval_loss', float('nan')),
    ('llama60m_adamw', 'final_eval_loss', True),
    ('resnet18_cifar100_muon', 'status', 'smoke_completed'),
    ('resnet18_cifar100_muon', 'epoch', 39),
    ('resnet18_cifar100_muon', 'validation_samples', 4999),
    ('resnet18_cifar100_muon', 'final_validation_accuracy', 101),
])
def test_external_payload_is_revalidated_before_promotion(tmp_path, workload, field, value):
    from greedylore_autoresearch_grader.gpu import InfraFailure
    execution, job, _, result_path, _ = final_run(tmp_path, workload)
    result = json.loads(result_path.read_text())
    result[field] = value
    result_path.write_text(json.dumps(result))
    with pytest.raises(InfraFailure):
        execution.recover_final(job)
    assert not execution._final_cache(job).exists()


def test_external_result_cannot_supply_host_observation_identity(tmp_path):
    execution, job, _, result_path, _ = final_run(tmp_path)
    payload = json.loads(result_path.read_text())
    payload.update(run_id='foreign', evidence_path='eval_logs/foreign', eligible=True)
    result_path.write_text(json.dumps(payload))
    result = execution.recover_final(job)
    assert result['run_id'] == job['request_id']
    assert result['evidence_path'] == f"eval_logs/{job['sha']}/{job['request_id']}"
    assert result['eligible'] is False


def test_missing_process_record_is_not_proof_of_completion(tmp_path):
    execution, job, work, _, _ = final_run(tmp_path)
    (work / 'process.json').unlink()
    assert execution.recover_final(job) is None
    assert not execution._final_cache(job).exists()


def test_validated_result_remains_durable_when_public_archive_fails(tmp_path, monkeypatch):
    from greedylore_autoresearch_grader.gpu import InfraFailure

    execution, job, _, _, _ = final_run(tmp_path)
    def fail_archive(*args):
        raise OSError('interrupted publication')
    with monkeypatch.context() as scoped:
        scoped.setattr(execution, '_archive', fail_archive)
        with pytest.raises(InfraFailure, match='interrupted publication'):
            execution.recover_final(job)
    assert execution._final_cache(job).exists()
    assert execution.recover_final(job)['status'] == 'completed'


@pytest.mark.parametrize('fault', ['missing_resume', 'missing_rank', 'foreign', 'invalid'])
def test_final_recovery_rejects_missing_or_invalid_native_communication(tmp_path, fault):
    from greedylore_autoresearch_grader.gpu import InfraFailure

    execution, job, work, _, _ = final_run(tmp_path)
    meter_file = work / 'quality' / job['workload'] / 'communication/rank-0.jsonl'
    if fault == 'missing_resume':
        (work / 'communication-resume.json').unlink()
    elif fault == 'missing_rank':
        meter_file.unlink()
    else:
        rows = [json.loads(line) for line in meter_file.read_text().splitlines()]
        if fault == 'foreign':
            rows[0]['metadata']['measurement_id'] = 'other-contract:other-workload'
        else:
            rows[0]['valid'] = False
        meter_file.write_text('\n'.join(json.dumps(row) for row in rows) + '\n')
    with pytest.raises(InfraFailure):
        execution.recover_final(job)
    assert not execution._final_cache(job).exists()


def test_first_hit_recovery_retains_completed_quality_with_missing_communication_evidence(tmp_path):
    execution, job, work, result_path, _ = final_run(tmp_path, validated_cache=False, first_hit=True)
    (work / 'quality' / job['workload'] / 'communication' / 'rank-0.jsonl').unlink()
    result = execution.recover_final(job)
    assert result['status'] == 'completed'
    assert result['final_eval_loss'] == 3.0
    assert result['communication'] is None
    assert result['communication_error']
    assert result['eligible'] is False
    result_path.unlink()
    assert execution.recover_final(job) == result


def test_staged_development_retains_quality_when_communication_evidence_is_missing(tmp_path, monkeypatch):
    from autoresearch import engineer_diagnostics

    execution, job, work, _, _ = final_run(tmp_path, workload='llama130m_muon', first_hit=True)
    job.update(kind='train', iteration=1, context={})
    execution.host.store.repo_path = tmp_path
    execution.host.record.read = lambda: {'version': 4, 'iterations': [{'code_sha': job['sha']}]}
    monkeypatch.setattr(engineer_diagnostics, '_snapshot_commit', lambda *args: None)
    monkeypatch.setattr(execution, '_prepare_environment', lambda *args: None)
    monkeypatch.setattr(execution, '_ready', lambda *args: None)
    monkeypatch.setattr(execution, '_grader', lambda *args: SimpleNamespace(_load_references=lambda _: {
        'quality': {'workloads': {job['workload']: {'final_eval_loss': 3.0}}}}))
    (work / 'quality' / job['workload'] / 'communication' / 'rank-0.jsonl').unlink()

    result = execution._execute(execution.host, job)
    assert result['status'] == 'completed'
    assert result['final_eval_loss'] == 3.0
    assert result['quality_pass'] is True
    assert result['communication_pass'] is False
    assert result['communication_budget']['reason'] == 'invalid_or_missing_candidate_evidence'


@pytest.mark.parametrize('has_earlier_checkpoint', [True, False])
def test_development_retry_replays_terminal_segment_and_excludes_discarded_bytes(
    tmp_path, monkeypatch, has_earlier_checkpoint,
):
    from autoresearch import engineer_diagnostics
    from greedylore_autoresearch_grader import process
    from greedylore_autoresearch_grader.contract import EvalContract

    execution, job, interrupted, result_path, _ = final_run(
        tmp_path, workload='llama130m_muon', first_hit=True,
    )
    result_path.unlink()
    (interrupted / 'process.json').unlink()
    workload = job['workload']
    profile = EvalContract.load(execution.coral / 'private/eval_contract.yaml').quality[workload]
    target = profile['stop_after_steps']
    policy_hash = profile['communication_first_hit']['policy_hash']
    identity = dict(accounting_version='collective-ring-bytes-v1', world_size=4,
                    measurement_id=f"{profile['contract_hash']}:{workload}", phase='quality',
                    policy_hash=policy_hash)
    interrupted_id = job['request_id']
    job.update(kind='train', iteration=1, context={}, request_id='endpoint-retry')
    runs = [{'request_id': f'{request_id}.begin'} for request_id in (interrupted_id, job['request_id'])]
    row = dict(code_sha=job['sha'], runs=runs, observations=[{'status': 'infra_failed'}])
    execution.host.store.repo_path = tmp_path
    execution.host.record.read = lambda: {'version': 4, 'iterations': [row]}
    execution.options = {}
    execution.lease = SimpleNamespace(borrow=lambda: SimpleNamespace(
        indices=(0, 1, 2, 3), check_exclusive=lambda: None),
        register_job=lambda *_: None, clear_job=lambda: None)
    monkeypatch.setattr(engineer_diagnostics, '_snapshot_commit', lambda *_: None)
    monkeypatch.setattr(execution, '_prepare_environment', lambda *_: None)
    monkeypatch.setattr(execution, '_ready', lambda *_: None)
    monkeypatch.setattr(execution, '_grader', lambda *_: SimpleNamespace(_load_references=lambda _: {
        'quality': {'workloads': {workload: {'final_eval_loss': 3.0}}}}))

    def write_meter(directory, segments, losses):
        (directory / 'validation').mkdir(parents=True, exist_ok=True)
        for rank in range(4):
            (directory / f'rank-{rank}.jsonl').write_text(''.join(json.dumps({
                'metadata': {**identity, 'rank': rank, 'start_step': start, 'end_step': end},
                'sent_bytes': amount, 'valid': True,
            }) + '\n' for start, end, amount in segments))
        for step, loss in losses.items():
            (directory / 'validation' / f'step-{step:08d}.json').write_text(
                json.dumps({**identity, 'rank': 0, 'step': step, 'loss': loss}))

    assert target == 4000
    for step in ([3000, 4000] if has_earlier_checkpoint else [4000]):
        checkpoint = interrupted / 'checkpoints' / workload / f'step-{step:08d}'
        checkpoint.mkdir(parents=True)
        (checkpoint / 'manifest.json').write_text(json.dumps({'status': 'complete', 'update_step': step}))
    prefix = [1, 500, 1000, 1500, 2000, 2500, 3000]
    prefix_segments = [(start, end, 11) for start, end in zip([0, *prefix], prefix)]
    write_meter(interrupted / 'quality' / workload / 'communication',
                [*prefix_segments, (3000, 3500, 999), (3500, 4000, 999)],
                {**dict.fromkeys(prefix, 4.0), 3500: 3.4})

    calls = []

    def run(spec, **_kwargs):
        calls.append(spec.command)
        if has_earlier_checkpoint:
            resume = Path(spec.command[spec.command.index('--resume_checkpoint') + 1])
            assert resume == interrupted / 'checkpoints' / workload / 'step-00003000'
            start, steps = 3000, [3500, 4000]
        else:
            assert '--resume_checkpoint' not in spec.command
            start, steps = 0, [*prefix, 3500, 4000]
        output = Path(spec.command[spec.command.index('--output_dir') + 1])
        write_meter(output / 'communication',
                    [(a, b, 23) for a, b in zip([start, *steps], steps)],
                    {**dict.fromkeys(steps, 4.0), 4000: 3.0})
        (output / 'all_results.json').write_text(json.dumps(dict(
            status='completed', contract_hash=profile['contract_hash'],
            world_size=4, update_step=4000, final_eval_loss=3.0)))
        return SimpleNamespace(returncode=0, timed_out=False, infra_failure=None,
                               stdout_log='train.stdout.log', stderr_log='train.stderr.log')

    monkeypatch.setattr(process, 'run_process_group', run)
    result = execution._execute(execution.host, job)
    assert result['status'] == 'completed'
    assert result['final_eval_loss'] == 3.0
    expected_bytes = 492 if has_earlier_checkpoint else 828
    assert result['communication']['modeled_bytes'] == expected_bytes
    assert result['communication']['first_hit'] == {
        'step': 4000, 'loss': 3.0, 'modeled_bytes': expected_bytes,
    }

    next_job = {**job, 'request_id': 'endpoint-replay'}
    runs.append({'request_id': 'endpoint-replay.begin'})
    replay = execution._execute(execution.host, next_job)
    assert len(calls) == 1
    assert replay['final_eval_loss'] == result['final_eval_loss']
    assert replay['communication'] == result['communication']
