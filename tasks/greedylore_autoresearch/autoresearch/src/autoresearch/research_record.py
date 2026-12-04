"""Append-only research designs and decisions, published by the trusted host."""

from __future__ import annotations

import copy
import hashlib
import json
import re
from contextlib import nullcontext
from pathlib import Path

import yaml

from coral.grader.trusted_writes import _atomic_json, trusted_writes_lock

from .runtime_artifacts import safe_path, settings


def validate_design(design):
    if isinstance(design, dict) and set(design) == {'approach', 'checks'}:
        approach, checks = design['approach'], design['checks']
        if not isinstance(approach, str) or not approach.strip():
            raise ValueError('design approach must be nonempty text')
        if (not isinstance(checks, list) or not checks
                or any(not isinstance(check, str) or not check.strip()
                       for check in checks)):
            raise ValueError('design checks must be a nonempty list of nonempty text')
        return copy.deepcopy(design)
    required = {'method', 'mechanism', 'predictions', 'tests'}
    if not isinstance(design, dict) or set(design) != required:
        raise ValueError('design requires approach and checks, or legacy method, mechanism, predictions and tests')
    if any(not isinstance(value, str) or not value.strip()
           for value in design.values()):
        raise ValueError('design fields must be nonempty text')
    return copy.deepcopy(design)


class ResearchRecord:
    def __init__(self, store, agent_id, node_id):
        if not isinstance(node_id, str) or not re.fullmatch(r'N[0-9]{3}', node_id):
            raise ValueError('invalid research record node')
        self.store, self.agent_id, self.node_id = store, agent_id, node_id
        self.private = safe_path(store.coral_dir / 'private/research_records' / f'{node_id}.json')
        self.public = safe_path(store.notes_root / 'nodes' / node_id / 'research.json')

    def _owner(self):
        if settings(self.store.coral_dir).get('staged_research') is not True:
            raise ValueError('staged_research is not enabled by the host')
        state = json.loads((self.store.coral_dir / 'private/autoresearch_state.json').read_text())
        research = state['nodes'].get(self.node_id, {}).get('research', {})
        if research.get('agent_id') != self.agent_id:
            raise PermissionError('research record requires the assigned Researcher')
        return research

    def read(self):
        self._owner()
        return copy.deepcopy(json.loads(self.private.read_text())['document'])

    def public_view(self, document=None, *, publish_details=False):
        from .record_view import project_record

        return project_record(self.read() if document is None else document,
                              self.store.coral_dir / 'public', publish=publish_details)

    def _change(self, request_id, operation, payload, update, *, initial=None, _already_locked=False, _allow_frozen=False):
        if not isinstance(request_id, str) or not re.fullmatch(r'[A-Za-z0-9_.-]{1,96}', request_id):
            raise ValueError('invalid research request ID')
        digest = hashlib.sha256(json.dumps([operation, payload], sort_keys=True).encode()).hexdigest()
        with (nullcontext() if _already_locked else trusted_writes_lock(self.store.coral_dir)):
            owner = self._owner()
            state = json.loads(self.private.read_text()) if self.private.exists() else {
                'document': initial, 'requests': {}}
            document = state['document']
            if request_id in state['requests']:
                if state['requests'][request_id] != digest:
                    raise ValueError('research request ID conflicts with previous payload')
                _atomic_json(self.public, self.public_view(document, publish_details=True), mode=0o644)
                return copy.deepcopy(document)
            pending_initialization = (_already_locked and operation == 'initialize'
                                      and owner.get('status') == 'reserved' and owner.get('pending_registration'))
            if owner.get('status') != 'active' and not pending_initialization:
                raise PermissionError('research assignment is not active')
            if document is None:
                raise ValueError('research record is not initialized')
            if document.get('frozen') and not _allow_frozen:
                raise ValueError('research record is frozen')
            update(document)
            state['requests'][request_id] = digest
            _atomic_json(self.private, state)
            _atomic_json(self.public, self.public_view(document, publish_details=True), mode=0o644)
            return copy.deepcopy(document)

    def initialize(self, spec, design, request_id, *, origin=None, _already_locked=False):
        design = validate_design(design)
        unified = origin is not None
        simple = unified and not (self.public.parent / "spec.md").exists()
        origin = copy.deepcopy(origin if unified else spec)
        if unified:
            origin['initial_design_sha256'] = hashlib.sha256(json.dumps(design, sort_keys=True).encode()).hexdigest()
            origin.update({key: copy.deepcopy(spec[key]) for key in (
                'node_id', 'parent_commit', 'base_commit',
                'analysis_refs', 'parent_handover') if key in spec})
            # Keep historical registration digests stable without imposing a mode.
            if 'research_mode' in spec:
                origin['research_mode'] = copy.deepcopy(spec['research_mode'])
            if simple:
                origin.update({key: copy.deepcopy(spec[key]) for key in (
                    'research_origin_version', 'method_registration') if key in spec})
        if simple and 'parent_handover' in origin:
            origin['parent_handover'].pop('snapshot', None)
        version = 5 if simple else 4 if unified and 'rationale' in origin else 3 if unified else 2
        document = {'version': version, 'node_id': self.node_id, 'agent_id': self.agent_id,
                    'question': origin['question'] if unified else (spec.get('research_intent') or {}).get('question', spec.get('hypothesis')),
                    'origin': origin, 'iterations': [], 'selected_iteration': None,
                    'selection_rationale': None, 'frozen': False}
        contract_path = self.store.coral_dir / 'private/eval_contract.yaml'
        contract = yaml.safe_load(contract_path.read_text()) if contract_path.exists() else {}
        if contract.get('schema_version', 1) >= 2:
            document['evaluation_stages'] = copy.deepcopy(contract['evaluation'])
            document['final_evaluation'] = {}

        def update(value):
            if value['iterations']:
                raise ValueError('research record is already initialized')
            value['iterations'].append(self._iteration(1, design))

        return self._change(request_id, 'initialize', [origin, design], update, initial=document, _already_locked=_already_locked)

    @staticmethod
    def _iteration(index, design):
        return {'id': index, 'design': design, 'status': 'planned', 'code_sha': None,
                'observations': [], 'decisions': [], 'runs': [], 'timings': []}

    def _require_idle(self):
        path = self.store.coral_dir / 'private/research_staged' / f'{self.node_id}.json'
        jobs = json.loads(path.read_text())['jobs'] if path.exists() else {}
        if any(job['status'] in {'queued', 'running'} or (
                job['kind'] == 'timing' and 'result' in job and not job.get('reused_from') and not job.get('record_published'))
                for job in jobs.values()):
            raise ValueError('another research job is active; recover or wait')

    def publish(self):
        """Replay the public projection, including a privately committed freeze."""
        with trusted_writes_lock(self.store.coral_dir):
            document = self.read()
            _atomic_json(self.public, self.public_view(document, publish_details=True), mode=0o644)
            return document

    def bind_candidate(self, iteration, sha, request_id, *, _already_locked=False):
        """The first admitted measurement or training pins this design's code."""
        if not isinstance(sha, str) or not re.fullmatch(r'[0-9a-f]{40}', sha):
            raise ValueError('candidate SHA must be a full commit hash')
        def update(value):
            row = self._row(value, iteration)
            if row['code_sha'] is not None and row['code_sha'] != sha:
                raise ValueError('candidate SHA is fixed; append a new design to change it')
            row['code_sha'] = sha
        return self._change(request_id, 'bind_candidate', [iteration, sha], update,
                            _already_locked=_already_locked)

    def add_timing(self, iteration, entry, request_id):
        def update(value):
            row = self._row(value, iteration)
            if row['code_sha'] != entry['sha']:
                raise ValueError('timing SHA does not match the fixed candidate')
            row.setdefault('timings', []).append(copy.deepcopy(entry))
        return self._change(request_id, 'timing', [iteration, entry], update)

    def _compact_observation(self, observation):
        """Omit duplicate checkpoint details only after verifying a public copy."""
        result = copy.deepcopy(observation)
        checkpoint = result.get('diagnostic_checkpoint')
        evidence = result.get('evidence_path')
        if (not isinstance(checkpoint, dict) or not isinstance(evidence, str)
                or not {'config', 'model_layout'} & checkpoint.keys()):
            return result
        relative = Path(evidence)
        if relative.is_absolute() or '..' in relative.parts or not (relative.parts[:1] == ('eval_logs',) or
                relative.parts[:4] == ('notes', 'nodes', self.node_id, 'executions')):
            return result
        public = self.store.coral_dir / 'public'
        try:
            directory = safe_path(public / relative / 'checkpoints')
            for path in sorted(directory.glob('*/manifest.json')):
                try:
                    path = safe_path(path)
                    if not path.is_file() or path.stat().st_size > 1024 * 1024:
                        continue
                    content = path.read_bytes()
                    # Preserve JSON types too: Python considers True == 1.
                    if json.dumps(json.loads(content), sort_keys=True) != json.dumps(
                            checkpoint, sort_keys=True):
                        continue
                except (OSError, ValueError):
                    continue
                result['diagnostic_checkpoint'] = {
                    key: value for key, value in checkpoint.items()
                    if key not in {'model_layout', 'config'}
                }
                result['diagnostic_checkpoint'].update(
                    manifest_ref=path.relative_to(public).as_posix(),
                    manifest_sha256=hashlib.sha256(content).hexdigest())
                break
        except (OSError, ValueError):
            pass  # Legacy/missing manifests keep the original complete observation.
        return result

    def final_observe(self, component, entry, request_id):
        """Only the host appends final evidence; the candidate remains frozen."""
        def update(value):
            if not value['frozen'] or value['selected_iteration'] is None:
                raise ValueError('final evidence requires a frozen selected candidate')
            row = self._row(value, value['selected_iteration'])
            if entry['sha'] != row['code_sha']:
                raise ValueError('final evidence SHA mismatch')
            recorded = copy.deepcopy(entry)
            recorded['result'] = self._compact_observation(entry['result'])
            value['final_evaluation'].setdefault(component, []).append(recorded)
        return self._change(request_id, 'final_observe', [component, entry], update, _allow_frozen=True)

    @staticmethod
    def _row(value, iteration):
        if type(iteration) is not int or not 1 <= iteration <= len(value['iterations']):
            raise ValueError('unknown research iteration')
        return value['iterations'][iteration - 1]

    def append_design(self, design, request_id):
        design = validate_design(design)

        def update(value):
            self._require_idle()
            if len(value['iterations']) >= 3:
                raise ValueError('research budget is at most 3 trajectories')
            if value['iterations'][-1]['status'] not in {'completed', 'failed', 'stopped'}:
                raise ValueError('previous trajectory is not terminal')
            value['iterations'].append(self._iteration(len(value['iterations']) + 1, design))

        return self._change(request_id, 'append_design', design, update)

    def begin(self, iteration, sha, request_id):
        if not isinstance(sha, str) or not re.fullmatch(r'[0-9a-f]{40}', sha):
            raise ValueError('candidate SHA must be a full commit hash')

        def update(value):
            row = self._row(value, iteration)
            if any(r['status'] == 'running' for r in value['iterations']):
                raise ValueError('a trajectory is already running')
            if row['status'] not in {'planned', 'paused', 'infra_failed'}:
                raise ValueError('trajectory cannot continue; append a new design to restart')
            if row['code_sha'] is not None and row['code_sha'] != sha:
                raise ValueError('resume must keep the original candidate SHA')
            if row['status'] == 'infra_failed':
                cap = settings(self.store.coral_dir).get('research_infra_retry_limit', 2)
                if sum(r['status'] == 'infra_failed' for r in row['runs']) > cap:
                    raise ValueError('infrastructure retry budget exhausted')
            row['code_sha'], row['status'] = sha, 'running'
            row['runs'].append({'request_id': request_id, 'status': 'running'})

        return self._change(request_id, 'begin', [iteration, sha], update)

    def observe(self, iteration, observation, request_id):
        observation = copy.deepcopy(observation)
        status = observation.get('status')
        if status not in {'paused', 'completed', 'failed', 'stopped', 'infra_failed'}:
            raise ValueError('invalid trajectory observation status')

        def update(value):
            row = self._row(value, iteration)
            if row['status'] != 'running':
                raise ValueError('observation requires a running trajectory')
            row['observations'].append(self._compact_observation(observation))
            row['status'] = status
            row['runs'][-1]['status'] = status

        return self._change(request_id, 'observe', [iteration, observation], update)

    def decide(self, iteration, action, reason, request_id):
        if action not in {'continue', 'revise', 'stop'} or not isinstance(reason, str) or not reason.strip():
            raise ValueError('decision requires continue/revise/stop and a reason')

        def update(value):
            self._require_idle()
            row = self._row(value, iteration)
            if row['status'] == 'running':
                raise ValueError('cannot decide while training is running')
            row['decisions'].append({'action': action, 'reason': reason})
            if action != 'continue' and row['status'] in {'paused', 'infra_failed', 'planned'}:
                row['status'] = 'stopped'

        return self._change(request_id, 'decide', [iteration, action, reason], update)

    def freeze(self, selected, reason, request_id):
        if selected is not None and type(selected) is not int:
            raise ValueError('selected_iteration must be an integer or null')
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError('selection requires a reason')

        def update(value):
            if any(row['status'] in {'running', 'paused', 'infra_failed', 'planned'}
                   for row in value['iterations']):
                raise ValueError('all trajectories must end before freeze')
            if selected is not None:
                row = self._row(value, selected)
                from .staged_timing import eligible
                development_ok = (row['status'] == 'completed' and row['observations']
                    and row['observations'][-1].get('quality_pass'))
                contract_path = self.store.coral_dir / 'private/eval_contract.yaml'
                contract = yaml.safe_load(contract_path.read_text()) if contract_path.exists() else {}
                from greedylore_autoresearch_grader.prospective_policy import load
                policy = load(self.store.coral_dir, self.node_id)
                if policy:
                    if not row['observations'] or any(row['observations'][-1].get(k) != v for k, v in policy.identity.items()):
                        raise ValueError('selected iteration policy mismatch')
                if contract.get('schema_version', 1) >= 6:
                    development_ok = development_ok and row['observations'][-1].get('communication_pass') is True
                if contract.get('schema_version') == 7 and row['observations']:
                    check = row['observations'][-1].get('communication_budget') or {}
                    if row['observations'][-1].get('communication_pass') is not True:
                        raise ValueError(f"selected iteration failed the 130M first-hit bytes gate: {check.get('reason') or 'invalid_or_missing_candidate_evidence'}")
                if not (development_ok if value.get('evaluation_stages') or policy else eligible(row)):
                    raise ValueError('selected iteration must have completed eligible 130M evidence')
            value.update(selected_iteration=selected, selection_rationale=reason, frozen=True)

        return self._change(request_id, 'freeze', [selected, reason], update)

    def bind_unrun(self, sha, request_id):
        """Host-only: give an unexecuted, stopped design a committed code witness."""
        if not isinstance(sha, str) or not re.fullmatch(r'[0-9a-f]{40}', sha):
            raise ValueError('representative SHA must be a full commit')
        def update(value):
            if any(row['code_sha'] for row in value['iterations']):
                raise ValueError('an executed candidate already represents this Node')
            row = value['iterations'][-1]
            if row['status'] != 'stopped':
                raise ValueError('unexecuted design must be explicitly stopped')
            row['code_sha'] = sha
            row['observations'].append({'status': 'stopped', 'executed': False,
                'reason': 'development ended before training; committed code witness only'})
        return self._change(request_id, 'bind_unrun', sha, update)
