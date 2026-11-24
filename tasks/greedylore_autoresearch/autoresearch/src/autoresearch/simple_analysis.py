"""Single-record Analysis for the simple research protocol."""

import json
from pathlib import Path

from .validation import ArtifactValidationError


def is_simple_node(notes_root: Path, node_id: str) -> bool:
    path = notes_root / 'nodes' / node_id / 'research.json'
    if not path.is_file():
        return False
    value = json.loads(path.read_text())
    return isinstance(value.get('version'), int) and value['version'] >= 5


def validate_simple_analysis(document, evidence, version=None):
    """Validate identity and authored types, without certifying citations."""
    def require(condition, message):
        if not condition:
            raise ArtifactValidationError(message)

    def text(value):
        return isinstance(value, str) and bool(value.strip())

    require(isinstance(document, dict), 'Analysis must be an object')
    for key in ('node_id', 'mode', 'research_sha'):
        require(document.get(key) == getattr(evidence, key), f'{key} does not match Node')
    require(type(document.get('version')) is int and document['version'] > 0,
            'Analysis version must be a positive integer')
    if version is not None:
        require(document['version'] == version, 'Analysis version does not match target')
    common = {'node_id', 'mode', 'research_sha', 'version'}
    if evidence.mode == 'engineering':
        require(set(document) == common | {'summary', 'findings', 'limitations'}, 'invalid Analysis schema')
        require(text(document['summary']), 'summary must be text')
        for key in ('findings', 'limitations'):
            require(isinstance(document[key], list) and all(text(x) for x in document[key]),
                    f'{key} must be text items')
        return document
    require(set(document) == common | {'assessment', 'findings', 'open_questions'}, 'invalid Analysis schema')
    assessment = document['assessment']
    require(isinstance(assessment, dict) and set(assessment) == {'answer', 'mechanism_verdict', 'practical_verdict'},
            'invalid assessment')
    require(isinstance(assessment['answer'], list) and bool(assessment['answer'])
            and all(text(x) for x in assessment['answer']), 'answer must contain text')
    for key in ('mechanism_verdict', 'practical_verdict'):
        require(assessment[key] in ('solved', 'partially_solved', 'not_solved', 'inconclusive'), 'invalid verdict')
    for key, fields in (('findings', {'text', 'evidence_refs'}), ('open_questions', {'question', 'test'})):
        require(isinstance(document[key], list), f'{key} must be a list')
        for item in document[key]:
            require(isinstance(item, dict) and set(item) == fields, f'invalid {key} item')
            for field in fields:
                value = item[field]
                require(isinstance(value, list) and all(text(x) for x in value)
                        if field == 'evidence_refs' else text(value), f'invalid {field}')
    return document


def resolve_simple_evidence(node_id, mode, context):
    """Retain formal identity and checkpoint discovery without a file inventory."""
    import hashlib
    from .analysis import EvidenceBundle, EvidenceRecord, _attempt_evidence
    from .research import frozen_research_attempt, research_attempts
    from .research_record import ResearchRecord
    from .state import WorkflowStore

    state = json.loads((context.coral_dir / 'private/autoresearch_state.json').read_text())
    owner = state['nodes'][node_id]['research']['agent_id']
    record = ResearchRecord(WorkflowStore(context.coral_dir), owner, node_id).read()
    public_path = context.notes_root / 'nodes' / node_id / 'research.json'
    from .record_view import validate_record_view
    validate_record_view(json.loads(public_path.read_text()), record, context.coral_dir / 'public')
    if not record.get('frozen'):
        raise ArtifactValidationError('research record must match the frozen host record')
    attempts = sorted((a for a in research_attempts(context.attempts, node_id) if a.status != 'pending'),
                      key=lambda a: (a.timestamp, a.commit_hash))
    anchor = frozen_research_attempt(context.coral_dir, node_id, attempts)
    engineering = tuple(_attempt_evidence(a) for a in context.attempts
                        if a.metadata.get('node_id') == node_id and a.metadata.get('mode') == 'engineering'
                        and a.status != 'pending' and a.budget_class in {'real', 'grader_error'}) if mode == 'engineering' else ()
    records = []
    # Only checkpoint manifests are needed for capability-controlled checkpoint mounts.
    for attempt in attempts:
        for reference in _attempt_evidence(attempt).eval_refs:
            from .analysis import _reference_path
            if reference.startswith(f'notes/nodes/{node_id}/executions/'):
                root = context.coral_dir / 'public' / reference
                if ('..' in Path(reference).parts or root.is_symlink()
                        or not root.resolve().is_relative_to((context.coral_dir / 'public').resolve())):
                    raise ArtifactValidationError('execution evidence escapes public root')
            else:
                root = _reference_path(reference, context)
            manifests = root.glob('**/checkpoints/*/manifest.json') if root.is_dir() else [root]
            for path in manifests:
                if path.name == 'manifest.json' and path.parent.parent.name == 'checkpoints':
                    relative = (path.relative_to(context.coral_dir / 'public').as_posix()
                                if reference.startswith('notes/') else path.relative_to(context.log_root).as_posix())
                    records.append(EvidenceRecord(relative, 'present', None))
    evaluation_path = public_path.with_name('evaluation.md')
    evaluation = evaluation_path.read_text()
    digest = hashlib.sha256(evaluation.encode()).hexdigest()
    identity = hashlib.sha256(json.dumps(
        {'record': record, 'research_sha': anchor.commit_hash},
        sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    return EvidenceBundle(node_id=node_id, mode=mode, research_sha=anchor.commit_hash,
                          contract_hash=str(anchor.metadata.get('contract_hash', '—')),
                          evaluation_version=digest, evaluation_snapshot=evaluation,
                          spec_sha256='', spec_path=str(public_path), evaluation_path=str(evaluation_path),
                          engineering_attempts=engineering,
                          research_attempts=tuple(_attempt_evidence(a, candidate=True) for a in attempts),
                          evidence_paths=(), evidence_records=tuple(records), manifest_hash=identity)
