"""Official Root-normalized scoring for the versioned bytes-to-target protocol."""

from __future__ import annotations

import math
from statistics import mean

from .communication import ACCOUNTING
from .contract import FIRST_HIT_UTILITY_VERSION
from .gpu import EfficiencyEnvironment, validate_efficiency_comparability

LANGUAGE_WORKLOADS = ('llama130m_muon', 'llama60m_adamw')
TIMING_CELLS = ('350m_adamw_bf16', '350m_adamw_fp32')
MAX_ROOT_RATIO = 1.05
FORMULA = 'log U = -7 * mean(loss delta) - 0.30 * mean(log(bytes ratio)) + 0.10 * mean(log(timing speedup))'


def unavailable_utility(reason, *, quality_source='incomplete'):
    return {'version': FIRST_HIT_UTILITY_VERSION, 'advisory_only': False, 'eligible': False,
            'formula': FORMULA, 'quality_source': quality_source, 'value': None, 'log_value': None,
            'reason': reason, 'reasons': [reason]}


def _positive(value):
    return type(value) in (int, float) and math.isfinite(value) and value > 0


def _hit_status(profile, measurement, *, root=False):
    """Validate a trusted interval summary before using any of its counters."""
    target = profile['communication_first_hit']
    if not isinstance(measurement, dict):
        return 'invalid_or_missing_evidence', None
    end = profile['stop_after_steps']
    expected = {
        'accounting': ACCOUNTING, 'workload': profile['name'], 'phase': 'quality',
        'contract_hash': profile['contract_hash'], 'policy_hash': target['policy_hash'],
        'target_loss': target['target_loss'], 'world_size': profile['gpu_count'],
        'start_step': 0, 'end_step': end,
    }
    end_loss, total = measurement.get('end_validation_loss'), measurement.get('modeled_bytes')
    if (any(measurement.get(key) != value for key, value in expected.items())
            or not _positive(end_loss) or not _positive(total) or 'first_hit' not in measurement):
        return 'invalid_or_missing_evidence', None
    hit = measurement['first_hit']
    if hit is None:
        return ('target_not_reached' if end_loss > target['target_loss']
                else 'invalid_or_missing_evidence'), None
    if not isinstance(hit, dict):
        return 'invalid_or_missing_evidence', None
    step, loss, amount = hit.get('step'), hit.get('loss'), hit.get('modeled_bytes')
    if (type(step) is not int or not 0 < step <= end
            or (step not in (1, end) and step % target['eval_every'] != 0)
            or not _positive(loss) or loss > target['target_loss']
            or not _positive(amount) or amount > total
            or (step == end and (amount != total or loss != end_loss))):
        return 'invalid_or_missing_evidence', None
    if root and step <= profile['compressor']['quality_start_step']:
        return 'target_reached_before_compression', hit
    return 'reached', hit


def first_hit_check(profile, measurement, root_measurement):
    """Check one workload; a saving on another workload cannot offset a failure."""
    candidate_status, candidate_hit = _hit_status(profile, measurement)
    root_status, root_hit = _hit_status(profile, root_measurement, root=True)
    ratio = None
    if candidate_status != 'reached':
        reason = ('invalid_or_missing_candidate_evidence' if candidate_status == 'invalid_or_missing_evidence'
                  else candidate_status)
    elif root_status != 'reached':
        reason = ('invalid_or_missing_root_evidence' if root_status == 'invalid_or_missing_evidence'
                  else f'root_{root_status}')
    else:
        ratio = candidate_hit['modeled_bytes'] / root_hit['modeled_bytes']
        reason = None if ratio <= MAX_ROOT_RATIO else 'communication_budget_exceeded'
    return {
        'phase': 'quality', 'workload': profile['name'], 'passed': reason is None, 'reason': reason,
        'target_loss': profile['communication_first_hit']['target_loss'],
        'candidate_status': candidate_status, 'root_status': root_status,
        'candidate_hit': candidate_hit, 'root_hit': root_hit,
        'root_modeled_bytes': root_hit['modeled_bytes'] if root_hit else None,
        'ratios': [ratio] if ratio is not None else [],
    }


def timing_environment(value, gpu_count):
    """Recover the required GPU identity and optional topology provenance."""
    environment = EfficiencyEnvironment(
        value['gpu_uuids'], value['gpu_names'], value.get('topology_fingerprint') or '',
        value.get('numa_nodes') or (), value['nccl_env'],
    )
    if (any(len(items) != gpu_count for items in
            (environment.gpu_uuids, environment.gpu_names))
            or any(not isinstance(name, str) or not name for name in (*environment.gpu_uuids, *environment.gpu_names))
            or len(set(environment.gpu_uuids)) != gpu_count
            or not isinstance(environment.nccl_env, dict)):
        raise ValueError('incomplete timing hardware')
    return environment


def _timing_reason(timing_protocol, hardware, reference, gpu_count):
    root_protocol = reference.get('timing_protocol') or {}
    if (not timing_protocol or type(timing_protocol.get('measured_iterations')) is not int
            or timing_protocol['measured_iterations'] <= 0
            or timing_protocol['measured_iterations'] != root_protocol.get('measured_iterations')):
        return 'reference_window_mismatch'
    try:
        root_env = timing_environment(reference['hardware_comparison']['candidate'], gpu_count)
        candidate_env = timing_environment(hardware['candidate'], gpu_count)
        if not validate_efficiency_comparability(root_env, candidate_env).valid:
            return 'incomparable_root_hardware'
    except (KeyError, TypeError, ValueError):
        return 'invalid_or_missing_timing_hardware'
    return None


def _mean_if_complete(values):
    return mean(values.values()) if values and all(value is not None for value in values.values()) else None


def score_first_hit_utility(
    mode, quality, timing, reference, *, profiles, timing_protocol, hardware,
    comparable, timing_eligible, quality_ok, bootstrap_sha=None, inherited_quality=None,
):
    """Return official utility and the independent communication gate report."""
    measured = mode == 'research'
    losses = ({name: quality.get(name, {}).get('final_eval_loss') for name in LANGUAGE_WORKLOADS}
              if measured else dict(inherited_quality or {}))
    communication = {}
    for name in LANGUAGE_WORKLOADS:
        summary = quality.get(name, {}).get('communication')
        if isinstance(summary, dict) and summary.get('end_validation_loss') == losses[name]:
            communication[name] = summary

    if bootstrap_sha and reference is None and measured:
        reference = {
            'commit_hash': bootstrap_sha, 'quality_anchor': bootstrap_sha,
            'contract_hash': profiles[LANGUAGE_WORKLOADS[0]]['contract_hash'], 'bootstrap': True,
            'quality': losses, 'timing': timing, 'communication': communication,
            'timing_protocol': timing_protocol, 'hardware_comparison': hardware,
        }
    root = reference or {}
    root_losses = root.get('quality') or {}
    root_timing = root.get('timing') or {}
    root_communication = root.get('communication') or {}
    checks = []
    for name in LANGUAGE_WORKLOADS if measured else ():
        root_summary = root_communication.get(name)
        if isinstance(root_summary, dict) and root_summary.get('end_validation_loss') != root_losses.get(name):
            root_summary = None
        checks.append(first_hit_check(profiles[name], communication.get(name), root_summary))
        error = quality.get(name, {}).get('communication_error')
        if error:
            checks[-1]['evidence_error'] = error

    report = None
    if measured:
        report = {
            'scope': 'c4_training_through_first_scheduled_validation_hit',
            'accounting': ACCOUNTING, 'max_root_ratio': MAX_ROOT_RATIO,
            'passed': all(check['passed'] for check in checks),
            'measurements': {'quality': communication}, 'checks': checks,
        }
    losses_by_workload = {
        name: losses[name] - root_losses[name]
        if _positive(losses.get(name)) and _positive(root_losses.get(name)) else None
        for name in LANGUAGE_WORKLOADS
    }
    log_ratios = {check['workload']: math.log(check['ratios'][0]) if check['ratios'] else None for check in checks}
    timing_speedups = {name: root_timing[name] / timing[name]
                       if _positive(root_timing.get(name)) and _positive(timing.get(name)) else None
                       for name in TIMING_CELLS}
    log_speedups = {name: math.log(value) if _positive(value) else None for name, value in timing_speedups.items()}
    loss_delta = _mean_if_complete(losses_by_workload)
    log_ratio = _mean_if_complete(log_ratios)
    log_speedup = _mean_if_complete(log_speedups)
    terms = {
        'quality': -7 * loss_delta if loss_delta is not None else None,
        'communication': -0.30 * log_ratio if log_ratio is not None else None,
        'timing': 0.10 * log_speedup if log_speedup is not None else None,
    }
    reference_identity = ({key: root[key] for key in ('commit_hash', 'quality_anchor', 'contract_hash', 'bootstrap') if key in root}
                          if reference is not None else None)
    if report is not None:
        report['reference'] = reference_identity
    reasons = []
    complete = all(name in timing for name in TIMING_CELLS) and all(name in quality for name in profiles)
    if measured and not complete:
        reasons.append('incomplete_final_evidence')
    if not measured:
        reasons.append('inherited_quality')
    if not comparable:
        reasons.append('incomparable_hardware')
    if not timing_eligible:
        reasons.append('timing_evidence_unconfirmed')
    if measured and not quality_ok:
        reasons.append('quality_gate_failed')
    if reference is None:
        reasons.append('fixed_root_reference_unavailable')
    elif (not root.get('commit_hash') or root.get('quality_anchor') != root['commit_hash']
          or root.get('contract_hash') != profiles[LANGUAGE_WORKLOADS[0]]['contract_hash']):
        reasons.append('fixed_root_reference_mismatch')
    elif reason := _timing_reason(timing_protocol, hardware, root, profiles[LANGUAGE_WORKLOADS[0]]['gpu_count']):
        reasons.append(reason)
    if report is not None and not report['passed']:
        reasons.append('communication_gate_failed')
    if measured and any(value is None or not math.isfinite(value) for value in terms.values()) and not reasons:
        reasons.append('invalid_or_missing_measurement')
    log_value = value = None
    if not reasons:
        try:
            log_value = sum(terms.values())
            value = math.exp(log_value)
            if not _positive(value):
                raise ValueError('nonpositive utility')
        except (OverflowError, ValueError):
            log_value = value = None
            reasons.append('invalid_or_missing_measurement')
    return {
        'version': FIRST_HIT_UTILITY_VERSION, 'advisory_only': False,
        'formula': FORMULA, 'value': value, 'log_value': log_value, 'eligible': not reasons,
        'quality_source': ('measured' if complete else 'incomplete') if measured else 'inherited (provisional)',
        'reference': reference_identity, 'reason': reasons[0] if reasons else None, 'reasons': reasons,
        'loss_deltas': losses_by_workload, 'timing_speedups': timing_speedups,
        'mean_loss_delta': loss_delta, 'mean_log_bytes_ratio': log_ratio,
        'mean_log_timing_speedup': log_speedup, 'log_terms': terms,
    }, report
