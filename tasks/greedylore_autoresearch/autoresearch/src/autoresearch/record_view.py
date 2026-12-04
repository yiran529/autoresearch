"""Concise reading views with exact, content-addressed public detail records.

Only host-authored result metadata is reduced. Scientific prose, metrics,
failures and comparability remain in place; unknown fields are preserved.
"""
from __future__ import annotations

import copy
import hashlib
import json
import re
from pathlib import Path

from .atomic import atomic_write_text
from .research import comparable_status
from .runtime_artifacts import safe_path

_DETAIL = re.compile(r'notes/nodes/N[0-9]{3}/research_details/([0-9a-f]{64})\.json')


def detail_references(value):
    """Return public detail references without following arbitrary paths."""
    refs = set()
    if isinstance(value, dict):
        ref = value.get('detail_ref')
        if isinstance(ref, str):
            if not _DETAIL.fullmatch(ref):
                raise ValueError('invalid research detail reference')
            refs.add(ref)
        for child in value.values():
            refs.update(detail_references(child))
    elif isinstance(value, list):
        for child in value:
            refs.update(detail_references(child))
    return refs


def verify_detail(public_root, reference):
    match = _DETAIL.fullmatch(reference) if isinstance(reference, str) else None
    if match is None:
        raise ValueError('invalid research detail reference')
    path = safe_path(Path(public_root) / reference)
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != match[1]:
        raise ValueError('research detail content does not match reference')
    json.loads(data)
    return data


def _archive(public_root, node_id, value, publish):
    if not re.fullmatch(r'N[0-9]{3}', node_id):
        raise ValueError('invalid research detail node')
    data = (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()
    ref = f'notes/nodes/{node_id}/research_details/{hashlib.sha256(data).hexdigest()}.json'
    path = safe_path(Path(public_root) / ref)
    if publish and not path.exists():
        atomic_write_text(path, data.decode(), mode=0o644)
    if verify_detail(public_root, ref) != data:
        raise ValueError('research detail content conflicts with host record')
    return ref


def _trim(value, *, timing_details=False, normalize_hardware=False):
    if isinstance(value, list):
        return [_trim(child, timing_details=timing_details, normalize_hardware=normalize_hardware) for child in value]
    if not isinstance(value, dict):
        return value
    result = {}
    for key, child in value.items():
        if key == 'diagnostic_checkpoint' and isinstance(child, dict):
            result[key] = {k: copy.deepcopy(v) for k, v in child.items()
                           if k not in {'config', 'model_layout', 'files'}}
        elif key == 'parent_handover' and isinstance(child, dict):
            result[key] = {k: copy.deepcopy(v) for k, v in child.items() if k != 'snapshot'}
        else:
            result[key] = _trim(child, timing_details=timing_details, normalize_hardware=normalize_hardware)
    # The canonical execution remains the full, directly readable result.
    ref = value.get('execution_record')
    bundle = result.get('bundle')
    if normalize_hardware and isinstance(bundle, dict) and isinstance(bundle.get('metadata'), dict):
        metadata = bundle['metadata']
        if 'comparability' in metadata:
            metadata['comparability'] = comparable_status(metadata['comparability'])
        comparison = metadata.get('hardware_comparison')
        if isinstance(comparison, dict):
            if 'status' in comparison:
                comparison['status'] = comparable_status(comparison['status'])
            comparison.pop('warnings', None)
        if isinstance(bundle.get('feedback'), str):
            bundle['feedback'] = '\n'.join(line for line in bundle['feedback'].split('\n')
                                           if not line.startswith('Warning [cross_topology]:'))
    if (timing_details and isinstance(ref, str)
            and re.fullmatch(r'notes/nodes/N[0-9]{3}/executions/[A-Za-z0-9_.-]+/execution\.json', ref)
            and isinstance(bundle, dict)
            and 'bf16_timing_mean' in bundle.get('scores', {})
            and isinstance(bundle.get('metadata'), dict)):
        for key in ('hardware_comparison', 'evidence_paths', 'evaluation_policy',
                    'contract_hash', 'source_commit'):
            bundle['metadata'].pop(key, None)
    return result


def project_result(value, public_root, node_id, *, publish=False):
    """Project one public result, never a private job/authentication envelope."""
    canonical_execution = any(
        isinstance(value.get(key), str)
        and Path(value[key]).parts[:4] == ('notes', 'nodes', node_id, 'executions')
        and '..' not in Path(value[key]).parts
        for key in ('execution_record', 'evidence_path')) if isinstance(value, dict) else False
    result = _trim(value, timing_details=True, normalize_hardware=canonical_execution)
    if result != value and not canonical_execution:
        result['detail_ref'] = _archive(public_root, node_id, value, publish)
    return result


def project_record(document, public_root, *, publish=False):
    if document.get('version', 0) >= 5:
        return _trim(document, timing_details=True, normalize_hardware=True)
    result = copy.deepcopy(document)
    node = document['node_id']
    if 'origin' in result:
        result['origin'] = project_result(result['origin'], public_root, node, publish=publish)
    for row in result.get('iterations', []):
        for field in ('observations', 'timings'):
            row[field] = [project_result(item, public_root, node, publish=publish)
                          for item in row.get(field, [])]
    for key, values in result.get('final_evaluation', {}).items():
        result['final_evaluation'][key] = [project_result(item, public_root, node, publish=publish)
                                         for item in values]
    return result


def validate_record_view(public, document, public_root):
    """Accept unchanged historical records or an exact verified reading view."""
    if not isinstance(document, dict):
        raise ValueError('invalid host research record')
    if public == document:
        return
    if public == project_record(document, public_root):
        return
    if document.get('version', 0) >= 5 and public in (_trim(document), _trim(document, timing_details=True)):
        return  # Previously published v5 views remain valid during deployment.
    raise ValueError('research reading view differs from host record')


def project_response(value, public_root, node_id):
    """Reduce returned records/jobs without publishing private execution envelopes."""
    if isinstance(value, list):
        return [project_response(item, public_root, node_id) for item in value]
    if not isinstance(value, dict):
        return value
    if 'iterations' in value and 'node_id' in value:
        return project_record(value, public_root, publish=True)
    private_keys = {'context', 'canonical', 'digest', 'timing_context'} if 'kind' in value and 'request_id' in value else set()
    result = {}
    for key, child in value.items():
        if key in private_keys:
            continue
        if key == 'result' and isinstance(child, dict):
            result[key] = project_result(child, public_root, node_id, publish=True)
        else:
            result[key] = project_response(child, public_root, node_id)
    return result
