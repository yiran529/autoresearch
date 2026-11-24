"""Shared public output navigation for execution publishers."""
from __future__ import annotations

import json
from pathlib import Path


def artifact_locations(outputs: Path) -> dict:
    """List only log files actually retained beside a public execution record."""
    inventory = outputs / 'artifact_inventory.json'
    preserved = None
    if inventory.is_file():
        preserved = {row['path'] for row in json.loads(inventory.read_text())['files']
                     if row.get('preserved')}
    logs = {'stdout': [], 'stderr': []}
    for path in sorted(outputs.rglob('*.log')) if outputs.is_dir() else ():
        if path.is_symlink() or not path.resolve().is_relative_to(outputs.resolve()):
            raise ValueError('execution log escapes output directory')
        if not path.is_file() or (preserved is not None and path.relative_to(outputs).as_posix() not in preserved):
            continue
        for stream in logs:
            if stream in path.name:
                logs[stream].append(path.relative_to(outputs.parent).as_posix())
    return {'outputs': 'outputs' if outputs.is_dir() else None,
            'inventory': 'outputs/artifact_inventory.json' if inventory.is_file() else None,
            **logs}
