"""Current registration: authored origin plus host-owned lineage, no legacy Spec."""
from __future__ import annotations

import copy
import re

from coral.grader.trusted_writes import _atomic_json, trusted_writes_lock

from .planning import release_owned, require_lease
from .research_record import validate_design

FIELDS = {'parent_node', 'problem_ref', 'question', 'rationale', 'approach', 'checks'}
CONTROLS = {'planning_token', 'overlap_review'}


def normalize(data):
    if not isinstance(data, dict) or not FIELDS <= data.keys() or data.keys() - FIELDS - CONTROLS:
        raise ValueError('registration requires parent_node, problem_ref, question, rationale, approach and checks')
    origin = {k: copy.deepcopy(data[k]) for k in FIELDS}
    for key in ('parent_node', 'question', 'rationale'):
        if not isinstance(origin[key], str) or not origin[key].strip():
            raise ValueError(f'{key} must be nonempty text')
        origin[key] = origin[key].strip()
    if not re.fullmatch(r'N[0-9]{3}', origin['parent_node']):
        raise ValueError('invalid parent Node')
    design = validate_design({key: origin[key] for key in ('approach', 'checks')})
    origin.update(approach=design['approach'].strip(), checks=[x.strip() for x in design['checks']])
    return origin


def parent_question(notes, parent_id, reference, analysis_ref):
    """Resolve only identity/navigation; scientific response is agent-authored."""
    if reference is None:
        return
    from .handover import _safe_file
    from .validation import load_document
    path = _safe_file(notes, analysis_ref)
    document = load_document(path)
    questions = document.get('open_questions')
    if questions is None:
        legacy = (document.get('handover') or {}).get('follow_up_questions', [])
        question_ids = [item['id'] for item in legacy]
    else:
        question_ids = [f'Q{i}' for i in range(1, len(questions) + 1)]
    allowed = {f'{parent_id}:current', *(f'{parent_id}:{qid}' for qid in question_ids)}
    if not isinstance(reference, str) or reference not in allowed:
        raise ValueError('problem_ref does not identify a parent question')


def register(host, data, request_id, identity):
    store, owner, node = host.store, host.agent_id, host.node_id
    origin = normalize(data)
    token, overlap = data.get('planning_token'), data.get('overlap_review')
    with trusted_writes_lock(store.coral_dir):
        state = store._load_unlocked()
        row = state['nodes'].get(node, {}).get('research', {})
        if row.get('agent_id') != owner:
            raise ValueError('Research reservation owner does not match')
        if host.record.private.exists():
            current = host.record.read()
            if any(current['origin'].get(k) != v for k, v in origin.items()):
                raise ValueError('immutable research registration conflicts')
            if overlap is not None and overlap != (current['origin'].get('method_registration') or {}).get('overlap_review'):
                raise ValueError('immutable overlap review conflicts')
            _atomic_json(host.record.public, host.record.public_view(current, publish_details=True), mode=0o644)
            release_owned(state, owner, token)
            row.pop('pending_registration', None)
            row['status'] = 'active' if row.get('status') == 'reserved' else row['status']
            store._save_unlocked(state)
            return current
        if row.get('status') not in {'reserved', 'active'}:
            raise ValueError('Research reservation is not active')
        store._require_node_slot_unlocked(state, node)
        pending = row.get('pending_registration')
        authored = {'origin': origin, 'overlap_review': overlap}
        if pending:
            if pending['authored'] != authored:
                raise ValueError('immutable pending registration conflicts')
            if store.research_planning_lease_seconds:
                require_lease(state, owner, token, identity)
            metadata = pending['metadata']
        else:
            if store.research_planning_lease_seconds:
                require_lease(state, owner, token, identity)
                if not isinstance(overlap, str) or not overlap.strip():
                    raise ValueError('overlap_review must be nonempty text')
            parent = origin['parent_node']
            if parent not in state['nodes'] or not store._node_completed_unlocked(state, parent):
                raise ValueError('selected Parent Node is not completed')
            anchor = store._terminal_research_unlocked(parent)
            research_ref = store._validated_analysis_ref_unlocked(parent, 'research')
            parent_question(store.notes_root, parent, origin['problem_ref'], research_ref)
            engineering_ref = (store._validated_analysis_ref_unlocked(parent, 'engineering')
                               if state['nodes'][parent].get('engineering_status') == 'completed' else None)
            metadata = {'node_id': node, 'parent_commit': anchor.commit_hash, 'base_commit': anchor.commit_hash,
                        'research_origin_version': 5,
                        'analysis_refs': {'parent_research': research_ref, 'parent_engineering': engineering_ref}}
            if overlap is not None:
                metadata['method_registration'] = {'overlap_review': overlap}
            row['pending_registration'] = {'authored': authored, 'metadata': metadata}
            row.update(protocol='staged-v2', spec_ref=f'nodes/{node}/research.json')
            store._save_unlocked(state)
        # Persist the record before releasing the planning lease. A failed write
        # retries against the saved authored request, never a generated intent.
        result = host.record.initialize(metadata, {k: origin[k] for k in ('approach', 'checks')},
                                        request_id, origin=origin, _already_locked=True)
        state = store._load_unlocked()
        state['nodes'][node]['research'].pop('pending_registration', None)
        state['nodes'][node]['research']['status'] = 'active'
        release_owned(state, owner, token)
        store._save_unlocked(state)
        return result
