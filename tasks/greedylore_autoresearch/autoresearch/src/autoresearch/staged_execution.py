"""Expensive execution boundary for the trusted staged controller."""
from __future__ import annotations

import hashlib
import json
import math
import os
import shutil
import time
from datetime import UTC, datetime
from pathlib import Path

import yaml

from coral.grader.trusted_writes import _atomic_json, trusted_writes_lock
from coral.hub.attempts import read_attempt, write_attempt
from coral.types import Attempt, ScoreBundle, Task

from .execution_storage import ExecutionStorage
from .research import comparable_status
from .runtime_artifacts import RuntimeArtifacts, safe_path, settings


class Execution:
    def __init__(self, host):
        self.host = host
        self.coral = host.store.coral_dir
        self.artifacts = RuntimeArtifacts(self.coral)
        self.options = settings(self.coral)
        self.interval = self.options.get('research_checkpoint_interval_steps', 1000)
        if type(self.interval) is not int or self.interval <= 0:
            raise ValueError('research_checkpoint_interval_steps must be a positive integer')
        from .lease import ResearchLease
        self.lease = ResearchLease(self.coral, host.node_id)

    @property
    def records(self):
        return ExecutionStorage(self.host)

    def _check(self):
        from greedylore_autoresearch_grader.gpu import InfraFailure
        owner = self.host.record._owner()
        if owner.get('status') != 'active' or not self.lease.check():
            raise InfraFailure('Researcher assignment or GPU lease ended')
        if (self.coral / 'private/workflow_stopping').exists():
            raise InfraFailure('workflow is stopping')

    def _ready(self, context):
        from greedylore_autoresearch_grader.gpu import InfraFailure
        deadline = time.monotonic() + self.options.get('gpu_wait_timeout_seconds', 86400)
        while not self.lease.ensure(context):
            if time.monotonic() >= deadline:
                raise InfraFailure('Researcher GPU reservation queue timed out')
            time.sleep(0.1)
        self._check()

    def run(self, host, job):
        self.records.write(job, 'running')
        result = None
        try:
            result = self._execute(host, job)
            if self.records.unified:
                result.update(self.records.evidence(job))
            return result
        except Exception as exc:
            from greedylore_autoresearch_grader.gpu import InfraFailure
            result = {'status': 'infra_failed' if isinstance(exc, (InfraFailure, OSError)) else 'failed',
                      'reason': f'{type(exc).__name__}: {exc}'}
            if getattr(exc, 'phase', None):
                result['phase'] = exc.phase
            raise
        finally:
            work = safe_path(self.artifacts.namespace / 'nodes' / host.node_id / 'runs' / self.records.identity(job))
            if work.exists():
                self._archive(work, self.records.public(job))
            if result is not None:
                self.records.write(job, result['status'], result)

    def _effective_contract(self, contract):
        from greedylore_autoresearch_grader.prospective_policy import apply
        return apply(self.coral, self.host.node_id, contract)[0]

    def _execute(self, host, job):
        from greedylore_autoresearch_grader.contract import EvalContract
        from greedylore_autoresearch_grader.gpu import InfraFailure
        from greedylore_autoresearch_grader.process import run_process_group
        from greedylore_autoresearch_grader.quality import build_quality_command
        from greedylore_autoresearch_grader.resources import ResourceOptions
        from greedylore_autoresearch_grader.results import quality_gate

        from .engineer_diagnostics import _snapshot_commit

        root = self.artifacts.require_space(host.node_id)
        document = host.record.read()
        row = document['iterations'][job['iteration'] - 1]
        sha = job.get('sha') or row['code_sha']
        code = self.artifacts.path(host.node_id, f'code/{sha}')
        _snapshot_commit(host.store.repo_path, sha, code, root)
        run_id = job['request_id'] + ('-transfer' if job['kind'] == 'transfer' else '')
        work = self.artifacts.path(host.node_id, f'runs/{run_id}')
        public = self.records.public(job)
        work.mkdir(parents=True, exist_ok=True)
        public.mkdir(parents=True, exist_ok=True)
        if job['kind'] != 'diagnostic':
            self._prepare_environment(code, work)
        try:
            self._ready(job['context'])
        except InfraFailure as exc:
            exc.phase = 'before_launch'
            raise
        contract = self._effective_contract(EvalContract.load(self.coral / 'private/eval_contract.yaml'))
        from greedylore_autoresearch_grader.prospective_policy import require_identity
        if job.get('canonical'):
            require_identity(job['canonical'], contract)
        if job['kind'] == 'diagnostic':
            return self._diagnostic(job, code, work, public, row)
        if job['kind'] in {'timing', 'final_timing'}:
            return self._timing(job, code, work, public, contract)
        if job['kind'] == 'final_quality':
            recovered = self.recover_final(job)
            if recovered is not None:
                return recovered
        name = job['workload'] if job['kind'] == 'final_quality' else (
            contract.final_workloads[0] if job['kind'] == 'transfer' else contract.development_workload)
        profile = contract.quality[name]
        meter_quality = 'communication' in profile or 'communication_first_hit' in profile
        target = job.get('pause_after_steps') or profile['stop_after_steps']
        if target > profile['stop_after_steps']:
            raise ValueError('pause endpoint exceeds fixed training budget')
        output = work / 'quality' / name
        # A segment result cache prevents a crash during publication from
        # rerunning already-completed quality training.
        cache = work / 'quality-result.json'
        if not cache.exists() and job['kind'] == 'train':
            for previous in reversed(row['runs'][:-1]):
                old = self.artifacts.path(host.node_id,
                    f"runs/{previous['request_id'].removesuffix('.begin')}/quality-result.json")
                if old.exists():
                    saved = json.loads(old.read_text())
                    if saved.get('status') == 'completed':
                        if meter_quality:
                            _atomic_json(work / 'communication-source.json', {'work': str(old.parent)})
                        _atomic_json(cache, saved)
                        break
        if cache.exists():
            payload = json.loads(cache.read_text())
            require_identity(payload, contract)
        else:
            resume = self._resume(row, name, target) if job['kind'] == 'train' else None
            if meter_quality:
                _atomic_json(work / 'communication-resume.json', {'checkpoint': str(resume) if resume else None})
            spec = build_quality_command(profile, code, output, self.lease.borrow().indices,
                checkpoint_root=work / 'checkpoints' / name, checkpoint_interval_steps=self.interval,
                resume_checkpoint=resume, pause_after_steps=job.get('pause_after_steps'),
                training_metrics=work / 'training_metrics.jsonl')
            from dataclasses import replace
            spec = replace(spec, env={**spec.env, **self._environment(work)})
            reservation = self.lease.borrow()
            result = run_process_group(spec, check_cancelled=self._check,
                monitor=reservation.check_exclusive,
                monitor_interval=ResourceOptions.from_args(self.options).monitor_interval,
                on_start=lambda pid: self.lease.register_job(pid, job['kind'] == 'train'),
                on_finish=self.lease.clear_job)
            if (job['kind'] == 'train' and result.returncode and not result.timed_out
                    and not result.infra_failure and not (work / 'training_metrics.jsonl').exists()
                    and '/torch/distributed/rendezvous.py"' in result.stderr_tail
                    and 'in _create_c10d_store' in result.stderr_tail
                    and any('RuntimeError: The server socket has failed to listen' in line
                            and 'EADDRINUSE' in line for line in result.stderr_tail.splitlines())):
                result = replace(result, infra_failure='PyTorch rendezvous port already in use (EADDRINUSE)',
                                 failure_phase='distributed_init')
            _atomic_json(work / 'process.json', {
                'command': list(spec.command), 'returncode': result.returncode,
                'timed_out': result.timed_out, 'infra_failure': result.infra_failure,
                'failure_phase': getattr(result, 'failure_phase', None),
                'stdout_log': result.stdout_log, 'stderr_log': result.stderr_log}, mode=0o644)
            self._archive(work, public)
            if result.infra_failure:
                failure = InfraFailure(result.infra_failure)
                failure.phase = getattr(result, 'failure_phase', None)
                raise failure
            if result.returncode != 0 or result.timed_out:
                raise ValueError(f'candidate training failed: {result.stderr_tail}')
            try:
                payload = json.loads((output / 'all_results.json').read_text())
            except (OSError, ValueError) as exc:
                raise ValueError(f'candidate quality result missing or malformed: {exc}') from exc
            if profile['model'] == 'resnet18':
                from greedylore_autoresearch_grader.vision import validate_vision_result
                validate_vision_result(payload, profile)
            elif (payload.get('status') not in {'paused', 'completed'}
                    or payload.get('contract_hash') != contract.contract_hash
                    or payload.get('world_size') != contract.hardware.gpu_count
                    or payload.get('update_step') != target
                    or (target < profile['stop_after_steps']) != (payload['status'] == 'paused')):
                raise ValueError('invalid staged quality result')
            if profile['model'] != 'resnet18' and payload['status'] == 'completed' and not math.isfinite(float(payload.get('final_eval_loss', math.nan))):
                raise ValueError('invalid final evaluation loss')
            checkpoint_value = payload.get('checkpoint_path') or (payload.get('diagnostic_checkpoint') or {}).get('path')
            if profile['model'] == 'resnet18' and (payload.get('diagnostic_checkpoint') or {}).get('status') == 'complete':
                checkpoint_value = str(work / 'checkpoints' / name / f"step-{payload['update_step']:08d}")
            if checkpoint_value:
                checkpoint = safe_path(Path(checkpoint_value))
                if not checkpoint.is_relative_to(work / 'checkpoints' / name):
                    raise ValueError('candidate checkpoint path escapes this segment')
                self.artifacts.publish_checkpoint(host.node_id, checkpoint,
                    public / 'checkpoints' / name / 'manifest.json')
            payload.update(dict(contract.policy_identity or {}))
            _atomic_json(cache, payload)
        if meter_quality:
            self._attach_quality_communication(work, profile, target, payload)
            _atomic_json(cache, payload)
        observation = {**payload, 'run_id': run_id, 'evidence_path': public.relative_to(self.coral / 'public').as_posix(),
                       'eligible': False}
        if payload['status'] == 'completed' and job['kind'] == 'train':
            reference = self._grader(code, work, job['canonical'])._load_references(contract.contract_hash)
            passed = quality_gate(payload['final_eval_loss'],
                reference['quality']['workloads'][name]['final_eval_loss'],
                max_relative=contract.raw['quality']['max_relative_eval_loss'])
            observation.update(quality_pass=passed)
            if 'communication_first_hit' in profile:
                from greedylore_autoresearch_grader.first_hit_utility import first_hit_check
                from greedylore_autoresearch_grader.utility import load_utility_reference

                root_reference, bootstrap_sha = load_utility_reference(contract, self.coral, 'research',
                    node_id=host.node_id, commit_hash=sha)
                root_measurement = ((root_reference or {}).get('communication') or {}).get(name)
                if root_reference is None and bootstrap_sha:
                    root_measurement = payload['communication']
                check = first_hit_check(profile, payload['communication'], root_measurement)
                observation.update(communication_pass=check['passed'], communication_budget=check)
            elif 'communication' in profile:
                from greedylore_autoresearch_grader.communication import budget_report, fixed_root
                root_measurements, root_identity = fixed_root(self.coral, contract.contract_hash)
                report = budget_report(contract.raw['communication'], {'quality':{name:payload['communication']}},
                    root_measurements, expected={'quality':[name]}, root_identity=root_identity)
                observation.update(communication_pass=report['passed'], communication_budget=report)
        if job['kind'] == 'final_quality':
            self._save_final_quality(job, observation)
        self._archive(work, public)
        return observation

    def _attach_quality_communication(self, work, profile, target, payload):
        first_hit = 'communication_first_hit' in profile
        try:
            evidence = self._quality_communication(work, profile, target)
            if (first_hit and payload['status'] == 'completed'
                    and evidence['end_validation_loss'] != payload['final_eval_loss']):
                raise ValueError('final loss does not match communication validation evidence')
        except (OSError, KeyError, TypeError, ValueError) as exc:
            if not first_hit:
                raise
            payload.update(communication=None, communication_error=str(exc))
        else:
            payload['communication'] = evidence
            payload.pop('communication_error', None)

    def _quality_communication(self, work, profile, target, visited=None):
        """Follow the actual checkpoint ancestry, never splice unrelated retry tails."""
        from greedylore_autoresearch_grader.quality import collect_quality_communication
        work = safe_path(work)
        visited = set() if visited is None else visited
        if work in visited:
            raise ValueError('cyclic communication checkpoint ancestry')
        visited.add(work)
        source = work / 'communication-source.json'
        if source.exists():
            original = safe_path(Path(json.loads(source.read_text())['work']))
            if not original.is_relative_to(self.artifacts.node_root(self.host.node_id) / 'runs'):
                raise ValueError('communication cache source escapes Node runs')
            return self._quality_communication(original, profile, target, visited)
        saved = json.loads((work / 'communication-resume.json').read_text())
        checkpoint = saved.get('checkpoint')
        prefix, start = None, 0
        if checkpoint:
            path = safe_path(Path(checkpoint))
            if not path.is_relative_to(self.artifacts.node_root(self.host.node_id)):
                raise ValueError('communication checkpoint escapes Node artifacts')
            manifest = json.loads((path / 'manifest.json').read_text())
            start = manifest['update_step']
            if manifest.get('status') != 'complete' or type(start) is not int or not 0 < start <= target:
                raise ValueError('invalid communication checkpoint boundary')
            prefix = self._quality_communication(path.parents[2], profile, start, visited)
        if start == target:
            return prefix
        result = collect_quality_communication(work / 'quality' / profile['name'] / 'communication',
                                               profile, start_step=start, end_step=target)
        if prefix:
            if 'first_hit' in result:
                if prefix['first_hit'] is not None:
                    result['first_hit'] = prefix['first_hit']
                elif result['first_hit'] is not None:
                    result['first_hit']['modeled_bytes'] += prefix['modeled_bytes']
            result['modeled_bytes'] += prefix['modeled_bytes']
            result['start_step'] = 0
        return result

    def _final_cache(self, job):
        return safe_path(self.coral / 'private/research_final_results' / self.host.node_id / f"{job['request_id']}.json")

    def _save_final_quality(self, job, result):
        _atomic_json(self._final_cache(job), {'sha': job['sha'], 'workload': job['workload'],
            'contract_hash': job['canonical']['contract_hash'], 'result': result,
            'sha256': hashlib.sha256(json.dumps(result, sort_keys=True).encode()).hexdigest()})

    def publish_final(self, job, result):
        if job['kind'] == 'final_timing':
            return self.publish_timing(job, result)
        work = self.artifacts.path(self.host.node_id, f"runs/{job['request_id']}")
        work.mkdir(parents=True, exist_ok=True)
        public = self.records.public(job)
        result.update(self.records.evidence(job))
        _atomic_json(work / 'final-result.json', result, mode=0o644)
        self._archive(work, public)
        self.records.write(job, result['status'], result)

    def _validate_final_quality(self, result, job, contract):
        from greedylore_autoresearch_grader.prospective_policy import require_identity
        require_identity(job['canonical'], contract)
        if job['canonical']['contract_hash'] != contract.contract_hash:
            raise ValueError('final request contract mismatch')
        if not isinstance(result, dict):
            raise ValueError('final quality result must be an object')
        require_identity(result, contract)
        profile = contract.quality[job['workload']]
        if profile['model'] == 'resnet18':
            from greedylore_autoresearch_grader.vision import validate_vision_result
            validate_vision_result(result, profile)
        else:
            loss = result.get('final_eval_loss')
            if (result.get('status') != 'completed' or result.get('contract_hash') != contract.contract_hash
                    or type(result.get('world_size')) is not int
                    or result['world_size'] != contract.hardware.gpu_count
                    or type(result.get('update_step')) is not int
                    or result['update_step'] != profile['stop_after_steps']
                    or type(loss) not in (int, float) or not math.isfinite(loss) or loss <= 0):
                raise ValueError('invalid cached final language result')
            if 'communication_first_hit' in profile:
                evidence = result.get('communication')
                policy = profile['communication_first_hit']
                error = result.get('communication_error')
                if evidence is None and isinstance(error, str) and error:
                    return
                if (not isinstance(evidence, dict) or evidence.get('policy_hash') != policy['policy_hash']
                        or evidence.get('target_loss') != policy['target_loss']
                        or evidence.get('end_validation_loss') != loss):
                    raise ValueError('invalid cached communication validation evidence')

    def _recover_external_final(self, job, contract):
        from greedylore_autoresearch_grader.quality import build_quality_command

        work = self.artifacts.path(self.host.node_id, f"runs/{job['request_id']}")
        output = work / 'quality' / job['workload']
        result_path = safe_path(work / 'quality-result.json')
        if not result_path.exists():
            result_path = safe_path(output / 'all_results.json')
        process_path = safe_path(work / 'process.json')
        if not result_path.exists() or not process_path.exists():
            return None
        process = json.loads(process_path.read_text())
        profile = contract.quality[job['workload']]
        code = self.artifacts.path(self.host.node_id, f"code/{job['sha']}")
        expected = build_quality_command(profile, code, output,
            list(range(contract.hardware.gpu_count)),
            checkpoint_root=work / 'checkpoints' / job['workload'],
            checkpoint_interval_steps=self.interval,
            training_metrics=work / 'training_metrics.jsonl')
        # process.json is host-produced after the child exits. Match its complete
        # command, including candidate snapshot, contract and request-local output;
        # self-declared payload identity cannot certify a different run.
        if (not isinstance(process, dict) or process.get('command') != list(expected.command)
                or type(process.get('returncode')) is not int or process['returncode'] != 0
                or process.get('timed_out') is not False or process.get('infra_failure') is not None):
            raise ValueError('external final process is incomplete or belongs to another run')
        payload = json.loads(result_path.read_text())
        if 'communication' in profile or 'communication_first_hit' in profile:
            self._attach_quality_communication(work, profile, profile['stop_after_steps'], payload)
        payload.update(dict(contract.policy_identity or {}))
        self._validate_final_quality(payload, job, contract)
        public = self.records.public(job)
        result = {**payload, 'run_id': job['request_id'],
                  'evidence_path': public.relative_to(self.coral / 'public').as_posix(), 'eligible': False}
        # Persist completed work before public projection, including when the
        # previous host stopped between all_results and quality-result writes.
        self._save_final_quality(job, result)
        self._archive(work, public)
        return result

    def recover_final(self, job):
        if job['kind'] == 'final_timing':
            return self.recover_timing(job)
        from greedylore_autoresearch_grader.contract import EvalContract
        from greedylore_autoresearch_grader.gpu import InfraFailure
        cache = self._final_cache(job)
        try:
            contract = self._effective_contract(EvalContract.load(self.coral / 'private/eval_contract.yaml'))
            if not cache.exists():
                return self._recover_external_final(job, contract)
            saved = json.loads(cache.read_text())
            result = saved['result']
            if (saved['sha'] != job['sha'] or saved['workload'] != job['workload']
                    or saved['contract_hash'] != job['canonical']['contract_hash']
                    or saved['sha256'] != hashlib.sha256(json.dumps(result, sort_keys=True).encode()).hexdigest()):
                raise ValueError('final cache identity mismatch')
            self._validate_final_quality(result, job, contract)
        except (OSError, KeyError, TypeError, ValueError) as exc:
            raise InfraFailure(f'invalid final component cache: {exc}') from exc
        return result

    def recover_timing(self, job):
        from greedylore_autoresearch_grader.gpu import InfraFailure

        from .staged_timing import timing_context, validate_result
        cache = self._timing_cache(job)
        if not cache.exists():
            return None
        try:
            saved = json.loads(cache.read_text())
            result = saved['result']
            digest = hashlib.sha256(json.dumps(result, sort_keys=True).encode()).hexdigest()
            if (saved.get('version') != 1 or saved.get('sha') != job['sha']
                    or saved.get('context') != job['timing_context'] or saved.get('result_sha256') != digest
                    or job['timing_context'] != timing_context(self.host, job['canonical'])):
                raise ValueError('timing cache identity mismatch')
            validate_result(result, job['timing_context'])
        except (KeyError, TypeError, ValueError) as exc:
            raise InfraFailure(f'invalid durable timing cache: {exc}') from exc
        return result

    def _timing_cache(self, job):
        return safe_path(self.coral / 'private/research_timing_results' / self.host.node_id / f"{job['request_id']}.json")

    def publish_timing(self, job, result):
        work = self.artifacts.path(self.host.node_id, f"runs/{job['request_id']}")
        work.mkdir(parents=True, exist_ok=True)
        public = self.records.public(job)
        result.update(self.records.evidence(job))
        _atomic_json(work / 'timing-result.json', result, mode=0o644)
        self._archive(work, public)
        self.records.write(job, result['status'], result)

    def _timing(self, job, code, work, public, contract):
        recovered = self.recover_timing(job)
        if recovered is not None:
            return recovered
        grader = self._grader(code, work / 'timing', {**job['canonical'], 'commit_hash': job['sha']})
        reference = grader._load_references(contract.contract_hash)
        bundle = grader._formal(contract, 'timing', reference)
        # This is an efficiency measurement, not an Engineering Attempt or a
        # provisional inherited-quality result. Final Research scoring is later.
        bundle.scores = {key: value for key, value in bundle.scores.items()
                         if key.endswith(('_timing_mean', '_timing_spread', '_speedup')) or key == 'efficiency_score'}
        bundle.metadata.pop('utility', None)
        bundle.metadata.update(measurement_kind='research_timing', quality_source='not_measured',
                               source_commit=job['sha'])
        result = {'status': 'completed', 'bundle': bundle.to_dict(),
                  'performance_eligible': bool(bundle.metadata.get('performance_eligible')),
                  'evidence_path': public.relative_to(self.coral / 'public').as_posix()}
        from .staged_timing import validate_result
        validate_result(result, job['timing_context'])
        _atomic_json(self._timing_cache(job), {'version': 1, 'sha': job['sha'],
            'context': job['timing_context'], 'result': result,
            'result_sha256': hashlib.sha256(json.dumps(result, sort_keys=True).encode()).hexdigest()})
        return result

    def _prepare_environment(self, code, work):
        """Warm a snapshot's locked environment before reserving training GPUs."""
        import subprocess

        from greedylore_autoresearch_grader.gpu import InfraFailure

        environment = {**os.environ, **self._environment(work), 'UV_OFFLINE': '1'}
        command = ['uv', 'sync', '--frozen', '--offline', '--project', str(code)]
        command_path = work / 'environment-command.json'
        _atomic_json(command_path, {'command': command, 'uv_cache_dir': environment['UV_CACHE_DIR']})
        try:
            with (work / 'environment.stdout.log').open('w') as stdout, (work / 'environment.stderr.log').open('w') as stderr:
                result = subprocess.run(command, cwd=code, env=environment, stdout=stdout, stderr=stderr, timeout=600)
            if result.returncode:
                raise RuntimeError((work / 'environment.stderr.log').read_text()[-4000:])
        except (OSError, subprocess.TimeoutExpired, RuntimeError) as error:
            detail = {'phase': 'environment_setup', 'node_id': self.host.node_id,
                      'reason': str(error), 'evidence': str(command_path)}
            _atomic_json(self.coral / 'private/research_infrastructure_block.json', detail)
            failure = InfraFailure(f'candidate environment preparation failed: {error}')
            failure.phase = 'environment_setup'
            raise failure from error
        self._prepare_runtime(code, work)

    def _prepare_runtime(self, code, work):
        """Exercise actual DataLoader tensor IPC before reserving any GPUs."""
        from greedylore_autoresearch_grader.process import ProcessSpec, run_process_group
        from greedylore_autoresearch_grader.runtime import InfraFailure

        script = (
            'import torch\n'
            'from torch.utils.data import DataLoader, TensorDataset\n'
            'loader = DataLoader(TensorDataset(torch.arange(8)), batch_size=2, '
            'num_workers=1, timeout=10)\n'
            'assert sum(batch[0].sum().item() for batch in loader) == 28\n'
            'print("CPU tensor IPC preflight passed", flush=True)\n'
        )
        environment = {**os.environ, **self._environment(work),
                       'CUDA_VISIBLE_DEVICES': '', 'OMP_NUM_THREADS': '1'}
        try:
            result = run_process_group(ProcessSpec(
                (str(code / '.venv/bin/python'), '-c', script), work / 'runtime-preflight.process',
                environment, (), 30, terminate_grace=1, cwd=code))
            for name in ('stdout', 'stderr'):
                (work / f'runtime-preflight.{name}.log').write_bytes(Path(getattr(result, f'{name}_log')).read_bytes())
            if result.returncode or result.timed_out or result.infra_failure:
                raise RuntimeError(result.infra_failure or result.stderr_tail or 'CPU IPC preflight timed out')
        except (OSError, RuntimeError) as error:
            detail = {'phase': 'runtime_preflight', 'node_id': self.host.node_id,
                      'reason': str(error), 'evidence': str(work / 'runtime-preflight.stderr.log')}
            _atomic_json(self.coral / 'private/research_infrastructure_block.json', detail)
            failure = InfraFailure(f'runtime preflight failed: {error}')
            failure.phase = 'runtime_preflight'
            raise failure from error

    def _environment(self, work):
        root = self.artifacts.node_root(self.host.node_id) / 'caches'
        temporary = self.artifacts.temporary_directory(self.host.node_id, str(work))
        return {'TMPDIR': str(temporary), 'UV_CACHE_DIR': str(Path(self.options.get('research_uv_cache_dir') or os.environ.get('UV_CACHE_DIR') or Path.home() / '.cache/uv').expanduser()),
                'TORCHINDUCTOR_CACHE_DIR': str(root / 'torchinductor'),
                'TRITON_CACHE_DIR': str(root / 'triton'), 'CUDA_CACHE_PATH': str(root / 'cuda'),
                'XDG_CACHE_HOME': str(root / 'xdg'), 'HF_HOME': str(root / 'huggingface'),
                'HF_DATASETS_CACHE': str(root / 'datasets')}

    def _archive(self, work, public):
        records = self.artifacts.preserve_small(self.host.node_id, work, public)
        _atomic_json(public / 'artifact_inventory.json', {'files': records}, mode=0o644)

    def _resume(self, row, name, target):
        # Only private host-produced checkpoint roots are considered. A partial
        # save cannot replace an older complete optimizer boundary.
        from greedylore_autoresearch_grader.gpu import InfraFailure
        roots = []
        for run in row['runs'][:-1]:
            root = self.artifacts.path(self.host.node_id,
                f"runs/{run['request_id'].removesuffix('.begin')}/checkpoints/{name}")
            for path in root.glob('step-*/manifest.json'):
                value = json.loads(safe_path(path).read_text())
                if value.get('status') == 'complete':
                    roots.append((value['update_step'], path.parent))
        earlier = max((item for item in roots if item[0] < target),
                      key=lambda item: item[0], default=None)
        if earlier is not None:
            return earlier[1]
        if any(step == target for step, _ in roots):
            # The runner needs a nonempty training segment to produce the result.
            # With only an endpoint checkpoint, rerun under the accepted retry.
            return None
        setup_phases = {'environment_setup', 'runtime_preflight', 'before_launch', 'distributed_init'}
        setup_only = row.get('observations') and all(
            observation.get('status') == 'infra_failed' and observation.get('phase') in setup_phases
            for observation in row['observations'])
        if len(row['runs']) > 1 and not setup_only:
            raise InfraFailure('no complete checkpoint remains for exact continuation; stop and redesign')
        return None

    def _grader(self, code, output, canonical):
        from greedylore_autoresearch_grader.grader import Grader
        from greedylore_autoresearch_grader.process import run_process_group
        from greedylore_autoresearch_grader.resources import ResourceOptions

        from coral.config import GraderConfig, ParallelGraderConfig
        execution = self
        class BorrowedGrader(Grader):
            @property
            def eval_logs_dir(self):
                output.mkdir(parents=True, exist_ok=True)
                return output
            def _run(self, spec):
                from dataclasses import replace
                spec = replace(spec, env={**spec.env, **execution._environment(output)})
                reservation = execution.lease.borrow()
                return run_process_group(spec, check_cancelled=execution._check,
                    monitor=reservation.check_exclusive,
                    monitor_interval=ResourceOptions.from_args(execution.options).monitor_interval,
                    on_start=execution.lease.register_job, on_finish=execution.lease.clear_job)
        config = yaml.safe_load((self.coral / 'config.yaml').read_text())['grader']
        grader = BorrowedGrader(GraderConfig(args=config.get('args', {}),
            parallel=ParallelGraderConfig(**config.get('parallel', {}))))
        grader.codebase_path, grader.private_dir, grader.island_id = str(code), str(self.coral / 'private'), None
        grader.tasks = [Task(id='staged', name='staged', description='host-controlled stage', metadata=canonical)]
        grader._staged_reservation = self.lease.borrow
        grader._journal = None
        return grader

    def release(self):
        self.lease.release()

    def finish(self, host, selected):
        from greedylore_autoresearch_grader.contract import FIRST_HIT_UTILITY_VERSION, EvalContract
        from greedylore_autoresearch_grader.efficiency import timing_cell_labels
        from greedylore_autoresearch_grader.grader import score_results
        from greedylore_autoresearch_grader.utility import load_utility_reference
        document, state = host.record.read(), host._read()
        rows = [row for row in document['iterations'] if row['code_sha']]
        if not rows:
            raise ValueError('finish requires at least one committed candidate trajectory')
        selected_row = document['iterations'][selected - 1] if selected else rows[-1]
        rows.sort(key=lambda row: row['id'] == selected)
        contract = self._effective_contract(EvalContract.load(self.coral / 'private/eval_contract.yaml'))
        official = contract.utility_version == FIRST_HIT_UTILITY_VERSION
        for row in rows:
            sha = row['code_sha']
            jobs = [job for job in state['jobs'].values() if job.get('sha') == sha and job.get('canonical')]
            canonical = jobs[0]['canonical']
            bundle = None
            if row['id'] == selected and (official or state['transfer']['status'] == 'completed'):
                from .staged_timing import latest_timing, timing_context
                observation = row['observations'][-1]
                canonical = host.validate_candidate(sha)
                final_components = state.get('final_evaluation', {}).get('components')
                if final_components:
                    attempts = final_components.get('timing') or []
                    timing_entry = attempts[-1] if attempts else None
                else:
                    timing_entry = latest_timing(row, timing_context(host, canonical))
                if not official and timing_entry is None and observation.get('timing'):
                    # A Node frozen under the previous staged protocol retains
                    # its original certified measurement; never relabel its context.
                    timing_entry = {'result': {'bundle': observation['timing']}}
                timing_result = (timing_entry or {}).get('result') or {}
                timing, metadata = {}, {}
                if timing_result.get('bundle'):
                    timing_bundle = ScoreBundle.from_dict(timing_result['bundle'])
                    timing = {cell: {'mean': timing_bundle.scores[f'{label}_timing_mean'].value,
                                    'relative_spread': timing_bundle.scores[f'{label}_timing_spread'].value}
                              for cell, label in timing_cell_labels(contract.efficiency.cells).items()}
                    metadata = timing_bundle.metadata
                reference = self._grader(self.artifacts.path(host.node_id, f'code/{sha}'),
                    self.artifacts.path(host.node_id, 'publication'), canonical)._load_references(contract.contract_hash)
                from greedylore_autoresearch_grader.timing_policy import reference_for_window
                reference, _ = reference_for_window(reference,
                    (metadata.get('timing_protocol') or {}).get('measured_iterations', contract.raw['efficiency']['measured_iterations']),
                    contract.raw['efficiency']['measured_iterations'])
                quality = {contract.development_workload: observation}
                if final_components:
                    for name in contract.final_workloads:
                        attempts = final_components.get(name) or []
                        result = attempts[-1].get('result', {}) if attempts else {}
                        if result and result.get('status', 'completed') == 'completed':
                            quality[name] = result
                elif not official:
                    quality[contract.final_workloads[0]] = state['transfer']
                from greedylore_autoresearch_grader.communication import evaluate_communication
                measurements = {'quality': {name: result.get('communication') for name, result in quality.items()},
                    'timing': (metadata.get('communication') or {}).get('measurements', {}).get('timing', {})}
                utility_reference, bootstrap_sha = (None, None)
                if official:
                    utility_reference, bootstrap_sha = load_utility_reference(
                        contract, self.coral, 'research', node_id=host.node_id, commit_hash=sha,
                    )
                bundle = score_results('research', quality, timing, reference,
                    contract_hash=contract.contract_hash,
                    comparable=comparable_status(metadata.get('comparability')) == 'comparable', evidence_paths=[],
                    max_relative_eval_loss=contract.raw['quality']['max_relative_eval_loss'],
                    hardware_comparison=metadata.get('hardware_comparison'),
                    timing_protocol=metadata.get('timing_protocol'),
                    performance_eligible=metadata.get('performance_eligible', False), quality_profiles=contract.quality,
                    communication=evaluate_communication(contract, measurements, self.coral,
                        mode='research', node_id=host.node_id, commit_hash=sha),
                    policy_identity=contract.policy_identity,
                    utility_version=contract.utility_version, utility_reference=utility_reference,
                    utility_bootstrap_sha=bootstrap_sha)
            previous = read_attempt(self.coral, sha)
            if previous and previous.agent_id != host.agent_id:
                raise PermissionError('cannot overwrite another assignment Attempt')
            paths = [ob['evidence_path'] for candidate in rows for ob in candidate['observations'] if ob.get('evidence_path')]
            # Include failed/partial attempts and probes even when execution
            # raised before producing a normal trajectory observation.
            for job in state['jobs'].values():
                candidate_sha = job.get('sha') or (document['iterations'][job['iteration'] - 1]['code_sha'] if job.get('iteration') else None)
                if candidate_sha:
                    relative = self.records.evidence(job)['evidence_path']
                    if (self.coral / 'public' / relative).exists():
                        paths.append(relative)
            if state['transfer'].get('evidence_path'):

                paths.append(state['transfer']['evidence_path'])
            for component in state.get('final_evaluation', {}).get('components', {}).values():
                paths.extend(item['result']['evidence_path'] for item in component
                             if item.get('result', {}).get('evidence_path'))
            # Diagnostic evidence and research.json are added independently to
            # Analyzer's immutable evidence envelope.
            metadata = {**canonical, **(bundle.metadata if bundle else {}),
                'staged_research': True, 'budget_class': 'real', 'evidence_paths': sorted(set(paths)),
                'performance_eligible': bool(bundle and bundle.metadata.get('performance_eligible')),
                'scores': bundle.to_dict()['scores'] if bundle else {},
                'failure_class': bundle.metadata.get('failure_class') if bundle else (
                    'infra' if state['transfer'].get('status') == 'infra_failed' else 'candidate'),
                'max_infra_retries': 0}
            if bundle is None and official:
                from greedylore_autoresearch_grader.first_hit_utility import unavailable_utility

                metadata['utility'] = unavailable_utility(
                    'incomplete_final_evidence' if row['id'] == selected else 'not_selected_for_final',
                )
            attempt = Attempt(sha, host.agent_id, 'Staged Research', bundle.aggregated if bundle else None,
                'regressed' if bundle else 'crashed', document['origin'].get('parent_commit'),
                previous.timestamp if previous else datetime.now(UTC).isoformat(),
                feedback=bundle.feedback or '' if bundle else 'Development/transfer incomplete; see research.json',
                metadata=metadata)
            write_attempt(self.coral, attempt)
        with trusted_writes_lock(self.coral):
            workflow = host.store._load_unlocked()
            workflow['nodes'][host.node_id]['research'].update(
                protocol='staged-v2', transfer_terminal=True, finish_requested=True,
                selected_sha=selected_row['code_sha'])
            host.store._save_unlocked(workflow)
        host.store.advance()

    def _diagnostic(self, job, code, work, public, row):
        from .artifact_paths import PathView
        from .staged_diagnostics import execute
        result = execute(self, job, code, work, row)
        self._archive(work, public)
        result = {**PathView([(work, public)]).project_result(result, published=True),
                  'evidence_path': public.relative_to(self.coral / 'public').as_posix()}
        return self.publish_diagnostic(job, result)

    def publish_diagnostic(self, job, result):
        """Retry only the small mirror, even after dynamic artifacts are cleaned."""
        from .artifact_paths import research_diagnostics_root

        if self.records.unified:
            result = {**result, **self.records.evidence(job),
                      'publication': {'status': 'completed', **self.records.evidence(job)}}
            self.records.write(job, result['status'], result)
            return result
        try:
            public = safe_path(self.coral / 'public' / result['evidence_path'])
            target = safe_path(research_diagnostics_root(self.coral)
                               / self.host.node_id / job['request_id'])
            inventory = json.loads((public / 'artifact_inventory.json').read_text())
            for record in inventory['files']:
                if not record.get('preserved'):
                    continue
                relative = Path(record['path'])
                if relative.is_absolute() or '..' in relative.parts:
                    raise ValueError('diagnostic inventory escapes archive')
                source, destination = safe_path(public / relative), safe_path(target / relative)
                if hashlib.sha256(source.read_bytes()).hexdigest() != record['sha256']:
                    raise ValueError('diagnostic archive differs from preserved inventory')
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, destination)
            _atomic_json(target / 'artifact_inventory.json', inventory, mode=0o644)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            publication = {'status': 'failed', 'reason': f'{type(exc).__name__}: {exc}'}
        else:
            publication = {'status': 'completed',
                           'evidence_path': target.relative_to(self.coral / 'public').as_posix()}
        return {**result, 'publication': publication}

    def recover_diagnostic(self, job):
        """Read an authenticated durable execution result, without GPU execution."""
        from .artifact_paths import PathView

        public = self.records.public(job)
        relative = public.relative_to(self.coral / 'public').as_posix()
        saved = public / 'diagnostic-result.json'
        if not saved.is_file():
            return None
        inventory = json.loads((public / 'artifact_inventory.json').read_text())
        entry = next((item for item in inventory['files']
                      if item['path'] == 'diagnostic-result.json' and item.get('preserved')), None)
        contents = safe_path(saved).read_bytes()
        if entry is None or hashlib.sha256(contents).hexdigest() != entry['sha256']:
            raise ValueError('diagnostic execution result differs from preserved inventory')
        result = json.loads(contents)
        if result.get('status') not in {'completed', 'failed', 'infra_failed', 'cancelled', 'timed_out'}:
            raise ValueError('invalid saved diagnostic status')
        work = self.artifacts.namespace / 'nodes' / self.host.node_id / 'runs' / job['request_id']
        result = {**PathView([(work, public)]).project_result(result, published=True),
                  'evidence_path': relative}
        return self.publish_diagnostic(job, result)
