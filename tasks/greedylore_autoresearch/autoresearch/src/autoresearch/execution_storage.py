"""One durable, node-local entry point for staged execution evidence.

Large mutable checkpoints remain in RuntimeArtifacts and authenticated recovery
caches remain private. The public record references adapter originals; it does
not invent log files or duplicate a second evidence tree.
"""
from __future__ import annotations

import json
import re
from datetime import UTC, datetime

from coral.grader.trusted_writes import _atomic_json

from .runtime_artifacts import safe_path


class ExecutionStorage:
    def __init__(self, host):
        self.host = host
        self.coral = host.store.coral_dir

    @property
    def unified(self):
        return self.host.record.read().get('version', 0) >= 5

    def identity(self, job):
        request = job['request_id']
        if not isinstance(request, str) or not re.fullmatch(r'[A-Za-z0-9_.-]+', request) or request in {'.', '..'}:
            raise ValueError('invalid execution request identity')
        return request + ('-transfer' if job['kind'] == 'transfer' else '')

    def sha(self, job):
        return job.get('sha') or self.host.record.read()['iterations'][job['iteration'] - 1]['code_sha']

    def public(self, job):
        identity = self.identity(job)
        if self.unified:
            return safe_path(self.host.store.notes_root / 'nodes' / self.host.node_id
                             / 'executions' / identity / 'outputs')
        return safe_path(self.coral / 'public/eval_logs' / self.sha(job) / identity)

    def evidence(self, job):
        public = self.public(job)
        result = {'evidence_path': public.relative_to(self.coral / 'public').as_posix()}
        if self.unified:
            result['execution_record'] = (public.parent / 'execution.json').relative_to(self.coral / 'public').as_posix()
        return result

    def write(self, job, state, result=None):
        if not self.unified:
            return
        outputs = self.public(job)
        path = outputs.parent / 'execution.json'
        identity = {'execution_id': self.identity(job), 'node_id': self.host.node_id,
                    'request_id': job['request_id'], 'kind': job['kind'],
                    'code_sha': self.sha(job), 'iteration': job.get('iteration')}
        previous = json.loads(path.read_text()) if path.exists() else {}
        if previous and any(previous.get(key) != value for key, value in identity.items()):
            raise ValueError('execution record identity mismatch')
        now = datetime.now(UTC).isoformat()
        logs = {'stdout': [], 'stderr': []}
        inventory = outputs / 'artifact_inventory.json'
        preserved = None
        if inventory.is_file():
            preserved = {row['path'] for row in json.loads(inventory.read_text())['files'] if row.get('preserved')}
        if outputs.exists():
            for log in sorted(outputs.rglob('*.log')):
                safe_path(log)
                if preserved is not None and log.relative_to(outputs).as_posix() not in preserved:
                    continue
                for stream in logs:
                    if stream in log.name:
                        logs[stream].append(log.relative_to(outputs.parent).as_posix())
        record = {'version': 1, **identity, 'agent_id': self.host.agent_id,
                  'state': state, 'created_at': previous.get('created_at', now), 'updated_at': now,
                  'budget': {key: job[key] for key in ('pause_after_steps', 'timeout', 'workload') if key in job},
                  'context': job.get('timing_context') or job.get('canonical', {}),
                  'artifacts': {'outputs': 'outputs' if outputs.is_dir() else None,
                                'inventory': 'outputs/artifact_inventory.json' if inventory.is_file() else None, **logs},
                  'reused_from': job.get('reused_from'),
                  'result': result if result is not None else previous.get('result')}
        _atomic_json(path, record, mode=0o644)
