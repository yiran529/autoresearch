"""Host aggregation and fixed-Root gates for modeled NCCL communication volume."""
from __future__ import annotations

import json
import math
from pathlib import Path

ACCOUNTING = 'collective-ring-bytes-v1'
_IDENTITY = ('accounting', 'contract_hash', 'workload', 'phase', 'start_step', 'end_step', 'world_size')


def collect_measurement(directories, *, contract_hash, workload, phase, start_step, end_step, world_size):
    """Join complete rank intervals, preferring the newest resumed trajectory.

    Checkpoint prefixes survive interruption. A later segment at the same start
    replaces discarded work; retries/cache replay never add a prefix twice.
    """
    result, _ = _measure(directories, contract_hash=contract_hash, workload=workload, phase=phase,
                         start_step=start_step, end_step=end_step, world_size=world_size)
    return result


def _measure(directories, *, contract_hash, workload, phase, start_step, end_step, world_size, policy_hash=None):
    intervals = {}
    for directory in dict.fromkeys(map(Path, directories)):
        groups = {}
        for rank in range(world_size):
            path = directory / f'rank-{rank}.jsonl'
            if not path.exists():
                continue
            for line in path.read_text().splitlines():
                try:
                    row = json.loads(line)
                except ValueError as exc:
                    raise ValueError('malformed communication evidence') from exc
                if not isinstance(row, dict) or not isinstance(row.get('metadata', {}), dict):
                    raise ValueError('malformed communication evidence')
                row = {**row.get('metadata', {}), **row}
                begin, end = row.get('start_step'), row.get('end_step')
                amount = row.get('sent_bytes')
                if (row.get('accounting_version') != ACCOUNTING
                        or row.get('measurement_id') != f'{contract_hash}:{workload}'
                        or row.get('rank') != rank or row.get('world_size') != world_size
                        or row.get('phase') != phase or row.get('valid') is not True
                        or (policy_hash is not None and row.get('policy_hash') != policy_hash)
                        or type(begin) is not int or type(end) is not int or not 0 <= begin < end
                        or type(amount) not in (int, float) or not math.isfinite(amount) or amount < 0):
                    raise ValueError('invalid communication evidence identity or counters')
                if begin < start_step or end > end_step:
                    continue
                group = groups.setdefault((begin, end), {})
                if rank in group:
                    raise ValueError('duplicate communication interval')
                group[rank] = amount
                # Native records append in event order. Once the requested
                # checkpoint endpoint is recorded, later work is discarded on
                # resume; even a torn final write must not poison this prefix.
                # The complete all-rank interval chain is still checked below.
                if end == end_step:
                    break
        for (begin, end), ranks in groups.items():
            if len(ranks) == world_size:
                intervals[begin] = (end, sum(ranks.values()))
    cursor, total = start_step, 0
    cumulative_bytes = {}
    while cursor < end_step:
        if cursor not in intervals:
            raise ValueError(f'incomplete communication evidence at step {cursor}')
        cursor, amount = intervals[cursor]
        total += amount
        cumulative_bytes[cursor] = total
    if cursor != end_step:
        raise ValueError('mismatched communication window')
    return (dict(accounting=ACCOUNTING, contract_hash=contract_hash, workload=workload,
                 phase=phase, start_step=start_step, end_step=end_step,
                 world_size=world_size, modeled_bytes=total), cumulative_bytes)


def collect_first_hit(directory, *, contract_hash, workload, start_step, end_step, world_size,
                      policy_hash, target_loss, validation_steps):
    """Pair the first observed target crossing with the exact training prefix."""
    result, cumulative_bytes = _measure([directory], contract_hash=contract_hash, workload=workload,
        phase='quality', start_step=start_step, end_step=end_step, world_size=world_size,
        policy_hash=policy_hash)
    expected = {'accounting_version': ACCOUNTING, 'measurement_id': f'{contract_hash}:{workload}',
                'phase': 'quality', 'rank': 0, 'world_size': world_size, 'policy_hash': policy_hash}
    first_hit = end_validation_loss = None
    for step in validation_steps:
        path = Path(directory) / 'validation' / f'step-{step:08d}.json'
        try:
            row = json.loads(path.read_text())
        except (OSError, ValueError) as exc:
            raise ValueError(f'missing or malformed communication validation at step {step}') from exc
        loss = row.get('loss') if isinstance(row, dict) else None
        if (type(loss) not in (int, float) or not math.isfinite(loss) or loss <= 0
                or row.get('step') != step or any(row.get(key) != value for key, value in expected.items())
                or step not in cumulative_bytes):
            raise ValueError(f'communication validation evidence does not match step {step}')
        if first_hit is None and loss <= target_loss:
            first_hit = {'step': step, 'loss': loss, 'modeled_bytes': cumulative_bytes[step]}
        if step == end_step:
            end_validation_loss = loss
    return {**result, 'policy_hash': policy_hash, 'target_loss': target_loss,
            'first_hit': first_hit, 'end_validation_loss': end_validation_loss}


def budget_report(policy, measurements, reference, *, expected, root_identity=None):
    """Compare each workload and repetition; missing/mismatched evidence fails closed."""
    checks = []
    for phase, names in expected.items():
        for name in names:
            candidate = measurements.get(phase, {}).get(name)
            baseline = (reference or {}).get(phase, {}).get(name)
            candidates = candidate if isinstance(candidate, list) else [candidate]
            baselines = baseline if isinstance(baseline, list) else [baseline]
            valid = bool(candidates and baselines and len(candidates) == len(baselines))
            identity = None
            for value in candidates + baselines:
                valid = valid and isinstance(value, dict)
                if not isinstance(value, dict):
                    continue
                key = tuple(value.get(field) for field in _IDENTITY)
                identity = identity or key
                amount = value.get('modeled_bytes')
                valid = (valid and key == identity and value.get('accounting') == policy['accounting']
                         and value.get('workload') == name and value.get('phase') == phase
                         and type(amount) in (int, float) and math.isfinite(amount) and amount >= 0)
            valid = valid and all(v['modeled_bytes'] > 0 for v in baselines)
            root_bytes = sum(v['modeled_bytes'] for v in baselines) / len(baselines) if valid else None
            ratios = [v['modeled_bytes'] / root_bytes for v in candidates] if valid else []
            passed = bool(valid and all(r <= policy['max_root_ratio'] + 1e-12 for r in ratios))
            checks.append(dict(phase=phase, workload=name, passed=passed,
                               root_modeled_bytes=root_bytes, ratios=ratios,
                               reason=None if passed else ('communication_budget_exceeded' if valid
                                                          else 'communication_evidence_missing_or_mismatched')))
    return dict(accounting=policy['accounting'], max_root_ratio=policy['max_root_ratio'],
                passed=bool(checks) and all(check['passed'] for check in checks),
                reference=root_identity, measurements=measurements, checks=checks)


def fixed_root(coral_dir, contract_hash):
    """Pin to N000 Research, even while comparing later Engineering implementations."""
    from coral.hub.attempts import read_attempts
    try:
        state = json.loads((Path(coral_dir) / 'private/autoresearch_state.json').read_text())
        root = state['nodes']['N000']['research']
        selected = root.get('selected_sha')
        attempts = [a for a in read_attempts(coral_dir, include_archived=True)
                    if (selected is None or a.commit_hash == selected) and a.metadata.get('node_id') == 'N000'
                    and a.metadata.get('mode') == 'research' and not a.archived
                    and a.metadata.get('contract_hash') == contract_hash
                    and a.budget_class == 'real']
        if len(attempts) == 1:
            report = attempts[0].metadata.get('communication') or {}
            if report.get('passed') is True:
                return report.get('measurements'), {'commit_hash':attempts[0].commit_hash, 'contract_hash':contract_hash}
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return None, None


def evaluate_communication(contract, measurements, coral_dir, *, mode, node_id=None, commit_hash=None):
    if 'communication' not in contract.raw:
        return None
    expected = {'timing': list(contract.efficiency.cells)}
    if mode == 'research':
        expected['quality'] = list(contract.quality)
    reference, identity = fixed_root(coral_dir, contract.contract_hash)
    if node_id == 'N000' and mode == 'research' and reference is None:
        reference = measurements
        identity = {'commit_hash':commit_hash, 'contract_hash':contract.contract_hash, 'bootstrap':True}
    return budget_report(contract.raw['communication'], measurements, reference,
                         expected=expected, root_identity=identity)
