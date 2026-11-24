"""Immutable Analysis records and deterministic Markdown reading views.

Writers must hold the run's trusted write lock. JSON is written before the view,
so an interrupted publication can complete without another model invocation.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from pathlib import Path

_NAME = re.compile(r'(research|engineering)_analysis_v([1-9][0-9]*)\.md')


def _serialized(document: dict) -> str:
    return json.dumps(document, sort_keys=True, ensure_ascii=False, indent=2) + '\n'


def _reading_record(document: dict, filename: str) -> dict:
    keys = ('node_id', 'mode', 'research_sha', 'assessment', 'findings', 'open_questions')
    if any(key not in document for key in keys):
        raise ValueError('Analysis reading record is missing authored fields')
    return {**{key: document[key] for key in keys},
            'evidence_ref': {'path': Path(filename).with_suffix('.evidence.json').name,
                             'sha256': hashlib.sha256(_serialized(document).encode()).hexdigest()}}


def _render_concise(document: dict, filename: str, title: str) -> str:
    assessment = document['assessment']
    lines = [title, '', f'Research SHA: `{document.get("research_sha", "")}`', '',
             f'Reading record: [{Path(filename).with_suffix(".json").name}]'
             f'({Path(filename).with_suffix(".json").name})', '',
             '## Assessment', '']
    lines.extend('- ' + item.replace('\n', '\n  ') for item in assessment['answer'])
    lines.extend([f'- Mechanism: {assessment["mechanism_verdict"]}',
                  f'- Practical outcome: {assessment["practical_verdict"]}', '', '## Findings', ''])
    for item in document['findings']:
        lines.append('- ' + item['text'].replace('\n', '\n  '))
        if item['evidence_refs']:
            lines.append('  Evidence: ' + ', '.join(f'`{ref}`' for ref in item['evidence_refs']))
    lines.extend(['', '## Open questions', ''])
    for index, item in enumerate(document['open_questions'], 1):
        lines.extend([f'- Q{index}: ' + item['question'].replace('\n', '\n  '),
                      '  Test: ' + item['test'].replace('\n', '\n  ')])
    if not document['open_questions']:
        lines.append('None recorded.')
    return '\n'.join(lines) + '\n'


def render_analysis(document: dict, filename: str, *, legacy_navigation: bool = False) -> str:
    match = _NAME.fullmatch(filename)
    if not isinstance(document, dict) or match is None or document.get('mode') != match[1]:
        raise ValueError('invalid Analysis identity')
    node = document.get('node_id')
    if not isinstance(node, str) or not re.fullmatch(r'N[0-9]{3}', node):
        raise ValueError('invalid Analysis identity')
    if 'assessment' in document:
        if match[1] != 'research':
            raise ValueError('assessment belongs to Research Analysis')
        return _render_concise(document, filename,
                               f'# {node} Research Analysis · v{match[2]}')
    summary = document.get('summary')
    if not isinstance(summary, str) or not summary.strip():
        raise ValueError('Analysis summary must be nonempty')
    record = Path(filename).with_suffix('.json').name
    lines = [f'# {node} {match[1].title()} Analysis · v{match[2]}', '',
             f'Research SHA: `{document.get("research_sha", "")}`', '',
             f'Full record: [{record}]({record})', '', '## Summary', '', summary]
    for key in ('findings', 'limitations'):
        items = document.get(key)
        if (not isinstance(items, list) or not items
                or any(not isinstance(item, str) or not item.strip() for item in items)):
            raise ValueError(f'Analysis {key} must be nonempty text items')
        lines.extend(['', f'## {key.title()}', ''])
        for item in items:
            lines.append('- ' + item.replace('\n', '\n  '))
    handover = document.get('handover')
    if isinstance(handover, dict):
        lines.extend(['', '## Research handover', '',
                      f"- Mechanism: {handover['mechanism_verdict']}",
                      f"- Practical outcome: {handover['practical_verdict']}"])
        for item in handover['new_information']:
            lines.append('- New information: ' + item.replace('\n', '\n  '))
        for question in handover['follow_up_questions']:
            lines.append(f"- {question['id']}: {question['question']} "
                         f"Importance: {question['importance']} "
                         f"Discriminator: {question['discriminator']}".replace('\n', '\n  '))
    if match[1] == 'research' and legacy_navigation:
        root = f'../../../diagnostics/{node}-research-v{match[2]}'
        lines.extend(['', '## Evidence navigation', '',
                      f'- [Diagnostic records (when enabled)]({root}/records/)',
                      '- The full JSON record preserves the frozen evaluation and evidence manifest.',
                      '- Paths beginning `code/`, `evidence/` or `results/` in the text refer to '
                      f'the [Analyzer workspace]({root}/workspace/). For diagnostic results, '
                      'use the cited request ID under records/ for the immutable copy.'])
    elif match[1] == 'research':
        root = f'diagnostics/{node}-research-v{match[2]}'
        lines.extend(['', '## Evidence navigation', '',
                      '- The full JSON record preserves the frozen evaluation and evidence manifest.',
                      '- This Node\'s README.md lists the available diagnostic directories. '
                      'A session without managed diagnostics has no persistent Analyzer workspace.',
                      f'- When enabled, managed diagnostic inputs live at `{root}/workspace/` '
                      f'and immutable execution records at `{root}/records/`, relative to public state.',
                      '- References beginning `evidence/diagnostics/` map to `diagnostics/` '
                      'under public state; supporting attachment manifests identify their provenance. '
                      'For `code/<SHA>/...`, read the fixed commit from run/repo. '
                      'Other evidence/results references describe the supplied Analyzer session inputs '
                      'and outputs; prefer the cited request record for a persistent diagnostic result.'])
    return '\n'.join(lines) + '\n'


def _safe(path: Path) -> None:
    if any(item.is_symlink() for item in (path, *path.parents)):
        raise ValueError('Analysis path traverses a symlink')


def _load_record(path: Path) -> dict:
    _safe(path)
    document = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(document, dict):
        raise ValueError('Artifact must be a JSON object')
    if 'evidence_ref' not in document:
        return document
    filename = path.with_suffix('.md').name
    reference = document['evidence_ref']
    expected = path.with_suffix('.evidence.json').name
    if (not _NAME.fullmatch(filename) or not isinstance(reference, dict)
            or set(reference) != {'path', 'sha256'} or reference['path'] != expected
            or not isinstance(reference['sha256'], str)
            or not re.fullmatch('[a-f0-9]{64}', reference['sha256'])):
        raise ValueError('invalid Analysis evidence reference')
    evidence_path = path.parent / expected
    _safe(evidence_path)
    data = evidence_path.read_bytes()
    if hashlib.sha256(data).hexdigest() != reference['sha256']:
        raise ValueError('Analysis evidence digest does not match')
    full = json.loads(data)
    if (not isinstance(full, dict) or 'assessment' not in full
            or document != _reading_record(full, filename)):
        raise ValueError('Analysis reading record does not match sealed evidence')
    return full


def analysis_sidecars(path: Path) -> tuple[Path, ...]:
    """Return validated fixed siblings that must travel with a reading view."""
    path = Path(path)
    document = load_analysis(path)
    if path.name in {'analysis.json', 'engineering.json'}:
        return ()
    record = path.with_suffix('.json')
    siblings = [record] if record.exists() else []
    if 'assessment' in document:
        evidence = path.with_suffix('.evidence.json')
        _safe(evidence)
        if not evidence.is_file():
            raise ValueError('Analysis sealed evidence is missing')
        siblings.append(evidence)
    return tuple(siblings)


def load_analysis(path: Path) -> dict:
    """Read legacy reports or verify reading content against its sealed record."""
    path = Path(path)
    _safe(path)
    text = path.read_text(encoding='utf-8')
    try:
        json.loads(text)
    except json.JSONDecodeError:
        if not _NAME.fullmatch(path.name):
            raise ValueError('invalid Analysis document') from None
        document = _load_record(path.with_suffix('.json'))
        if text not in {render_analysis(document, path.name),
                        render_analysis(document, path.name, legacy_navigation=True)}:
            raise ValueError('Analysis view does not match its JSON record')
        return document
    return _load_record(path)


def _atomic_text(path: Path, text: str, *, mode: int = 0o600) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f'.{path.name}.', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as stream:
            os.fchmod(stream.fileno(), mode)
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        directory_fd = os.open(path.parent, os.O_DIRECTORY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def publish_analysis(path: Path, document: dict, *, history_root: Path | None = None) -> Path:
    """Publish evidence first, then reading JSON and Markdown, without rewriting."""
    path = Path(path)
    if path.name in {'analysis.json', 'engineering.json'}:
        mode = 'research' if path.name == 'analysis.json' else 'engineering'
        if (document.get('mode') != mode or path.parent.name != document.get('node_id')
                or type(document.get('version')) is not int or document['version'] < 1):
            raise ValueError('invalid Analysis identity')
        _safe(path)
        if path.exists():
            previous = load_analysis(path)
            if previous == document:
                return path
            if (history_root is None or document['version'] != previous['version'] + 1):
                raise ValueError('immutable Analysis already exists')
            backup = Path(history_root) / f"{mode}_v{previous['version']}.json"
            _safe(backup)
            if backup.exists() and load_analysis(backup) != previous:
                raise ValueError('immutable Analysis history conflict')
            if not backup.exists():
                _atomic_text(backup, _serialized(previous))
        _atomic_text(path, _serialized(document), mode=0o644)
        return path
    text = render_analysis(document, path.name)
    if path.parent.name != document['node_id']:
        raise ValueError('Analysis target identity does not match Node')
    record = path.with_suffix('.json')
    evidence = path.with_suffix('.evidence.json') if 'assessment' in document else None
    targets = (path, record, evidence) if evidence else (path, record)
    for target in targets:
        _safe(target)
        if target.exists() and load_analysis(target) != document:
            raise ValueError('immutable Analysis already exists')
    if evidence is not None:
        if evidence.exists() and evidence.read_bytes() != _serialized(document).encode():
            raise ValueError('immutable Analysis evidence has different bytes')
        if not evidence.exists():
            _atomic_text(evidence, _serialized(document), mode=0o644)
    if not record.exists():
        reading = _reading_record(document, path.name) if evidence else document
        _atomic_text(record, _serialized(reading), mode=0o644)
    if not path.exists():
        _atomic_text(path, text, mode=0o644)
    return path


def convert_legacy_analysis(path: Path, backup: Path) -> Path:
    """Explicit host migration only: preserve the exact original before replacing it."""
    path, backup = Path(path), Path(backup)
    _safe(path)
    _safe(backup)
    original = path.read_text(encoding='utf-8')
    try:
        document = json.loads(original)
    except json.JSONDecodeError:
        return publish_analysis(path, load_analysis(path))
    rendered = render_analysis(document, path.name)
    if backup.exists():
        if backup.read_text(encoding='utf-8') != original:
            raise ValueError('migration backup already contains different bytes')
    else:
        _atomic_text(backup, original)
    publish_analysis(path, document)
    _atomic_text(path, rendered, mode=0o644)
    return path
