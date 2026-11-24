"""Canonical initial specification, with read-only historical compatibility."""
from __future__ import annotations

import copy
import json

import yaml


def spec_path(notes_root, node_id):
    from .handover import _safe_file
    research = _safe_file(notes_root, f'nodes/{node_id}/research.json')
    if research.is_file():
        document = json.loads(research.read_text())
        if document.get('version', 0) >= 5:
            return research
    return _safe_file(notes_root, f'nodes/{node_id}/spec.md')


def initial_spec(notes_root, node_id):
    path = spec_path(notes_root, node_id)
    if path.name == 'research.json':
        document = json.loads(path.read_text())
        origin = copy.deepcopy(document['origin'])
        if origin.get('research_origin_version') == 5:
            return origin
        from .research_origin import registration_from_origin
        if 'rationale' in origin:
            fields = ('parent_node', 'problem_ref', 'question', 'rationale', 'approach', 'checks')
            registration, _, _ = registration_from_origin(node_id, {k: origin[k] for k in fields})
        else:
            fields = ('parent_node', 'question', 'hypothesis', 'selection_rationale', 'delta', 'risk',
                      'falsification_criteria', 'problem_ref', 'parent_response', 'engineering_review')
            registration, _, _ = registration_from_origin(node_id, {
                'origin': {k: origin[k] for k in fields}, 'design': document['iterations'][0]['design']})
        return {**registration, **origin}
    value = yaml.safe_load(path.read_text())
    if not isinstance(value, dict):
        raise ValueError('initial specification must be an object')
    return value
