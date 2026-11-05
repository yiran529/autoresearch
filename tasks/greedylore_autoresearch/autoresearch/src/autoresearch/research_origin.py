"""One authored research origin; compatibility intent is derived by the host."""
from __future__ import annotations

import copy
import hashlib
import json
import re

from .research_record import validate_design

_ORIGIN_FIELDS = {
    'parent_node', 'question', 'hypothesis', 'selection_rationale', 'delta', 'risk',
    'falsification_criteria', 'problem_ref', 'parent_response', 'engineering_review',
}
_REGISTRATION_FIELDS = {
    'parent_node', 'hypothesis', 'selection_rationale', 'delta', 'risk', 'falsification_criteria',
}
_CONCISE_FIELDS = {'parent_node', 'problem_ref', 'question', 'rationale', 'approach', 'checks'}
_CONTROLS = {'planning_token', 'overlap_review'}


def registration_from_origin(node_id, data):
    """Validate before publishing Spec or releasing the planning lease."""
    if isinstance(data, dict) and _CONCISE_FIELDS <= data.keys() and not data.keys() - _CONCISE_FIELDS - _CONTROLS:
        return _concise_registration(node_id, data)
    if (not isinstance(data, dict) or not {'origin', 'design'} <= data.keys()
            or data.keys() - {'origin', 'design', 'planning_token', 'overlap_review'}):
        raise ValueError('register requires origin and design; only planning controls are optional')
    origin = data['origin']
    if not isinstance(origin, dict) or set(origin) != _ORIGIN_FIELDS:
        raise ValueError('origin has invalid fields')
    for key in _ORIGIN_FIELDS - {'problem_ref'}:
        if not isinstance(origin[key], str) or not origin[key].strip() or len(origin[key]) > 4000:
            raise ValueError(f'origin {key} must be nonempty text of at most 4000 characters')
    origin = {key: value.strip() if isinstance(value, str) else value for key, value in origin.items()}
    if not re.fullmatch(r'N[0-9]{3}', origin['parent_node']):
        raise ValueError('origin parent_node is invalid')
    if origin['problem_ref'] is not None and not isinstance(origin['problem_ref'], str):
        raise ValueError('origin problem_ref must be a parent question reference or null')
    design = validate_design(data['design'])
    # Point to the immutable initial design rather than asking the agent to
    # duplicate its predictions/tests in another interface or truncating them.
    digest = hashlib.sha256(json.dumps(design, sort_keys=True).encode()).hexdigest()
    source = f'notes/nodes/{node_id}/research.json: iterations[0].design (sha256 {digest})'
    intent = {
        'problem_ref': origin['problem_ref'], 'question': origin['question'],
        'mechanism_test': f'Judge the mechanism predictions and matched tests in {source} '
                          '(predictions and tests fields). Keep mechanism and practical verdicts separate.',
        'practical_test': f'Judge the quality and complete-cycle cost predictions/tests in {source} '
                          'against the authoritative evaluation contract; interim diagnostics do not replace its gates.',
        'handover_response': origin['parent_response'],
        'engineering_review': origin['engineering_review'],
    }
    if 'approach' in design:
        intent['mechanism_test'] = (
            f'Judge mechanism evidence using the approach and checks in {source}. '
            'Keep mechanism and practical verdicts separate.')
        intent['practical_test'] = (
            f'Judge quality and complete-cycle cost using the approach and checks in {source} '
            'against the authoritative evaluation contract; interim diagnostics do not replace its gates.')
    registration = {key: origin[key] for key in _REGISTRATION_FIELDS}
    registration['research_intent'] = intent
    registration.update({key: data[key] for key in ('planning_token', 'overlap_review') if key in data})
    return registration, design, copy.deepcopy(origin)


def _concise_registration(node_id, data):
    origin = {key: copy.deepcopy(data[key]) for key in _CONCISE_FIELDS}
    for key in ('parent_node', 'question', 'rationale'):
        value = origin[key]
        if not isinstance(value, str) or not value.strip() or len(value) > 4000:
            raise ValueError(f'origin {key} must be nonempty text of at most 4000 characters')
        origin[key] = value.strip()
    if not re.fullmatch(r'N[0-9]{3}', origin['parent_node']):
        raise ValueError('origin parent_node is invalid')
    if origin['problem_ref'] is not None and not isinstance(origin['problem_ref'], str):
        raise ValueError('origin problem_ref must be a parent question reference or null')
    design = validate_design({key: origin[key] for key in ('approach', 'checks')})
    design = {'approach': design['approach'].strip(),
              'checks': [check.strip() for check in design['checks']]}
    origin.update(copy.deepcopy(design))
    digest = hashlib.sha256(json.dumps(design, sort_keys=True).encode()).hexdigest()
    source = f'notes/nodes/{node_id}/research.json: iterations[0].design (sha256 {digest})'
    registration = {
        'parent_node': origin['parent_node'],
        'hypothesis': origin['question'],
        'selection_rationale': origin['rationale'],
        'delta': origin['approach'],
        'risk': f'Assess limitations and failure modes using the approach and checks in {source}.',
        'falsification_criteria': f'Judge the authored checks in {source}; retain failures as evidence.',
        'research_intent': {
            'problem_ref': origin['problem_ref'], 'question': origin['question'],
            'mechanism_test': f'Judge mechanism evidence using the approach and checks in {source}. '
                              'Keep mechanism and practical verdicts separate.',
            'practical_test': f'Judge quality and complete-cycle cost using the approach and checks in {source} '
                              'against the authoritative evaluation contract; interim diagnostics do not replace its gates.',
            'handover_response': 'Investigate the selected parent question using the authored rationale, approach and checks.',
            'engineering_review': 'Review the frozen parent Engineering evidence when present and assess its relevance to the approach.',
        },
    }
    registration.update({key: data[key] for key in _CONTROLS if key in data})
    return registration, design, origin
