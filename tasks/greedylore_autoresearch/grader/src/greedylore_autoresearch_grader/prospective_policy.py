"""Host-owned policy epochs without relabeling immutable workload contracts.

The installation process freezes the existing Node IDs in this append-only
policy document. Future Nodes use its gates even when their Parent is legacy.
Only quality gates change; original contracts and historical attempts remain
unchanged. Communication requirements are not part of this policy.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping
from dataclasses import dataclass, fields, replace
from pathlib import Path

from .contract import _freeze

_FIELDS = {'schema_version', 'base_contract_hash', 'grandfathered_nodes', 'quality'}
_QUALITY = {'max_relative_eval_loss': 1.04, 'max_accuracy_drop_pp': 0.75}


def _copy(value):
    if isinstance(value, Mapping):
        return {key: _copy(child) for key, child in value.items()}
    if isinstance(value, (tuple, list)):
        return [_copy(child) for child in value]
    return value


@dataclass(frozen=True)
class ProspectivePolicy:
    raw: Mapping
    policy_hash: str

    @property
    def identity(self):
        return {'policy_hash': self.policy_hash,
                'base_contract_hash': self.raw['base_contract_hash'],
                'policy_schema_version': self.raw['schema_version']}

    def effective_contract(self, contract):
        """Return an in-memory view; serialized contract identity remains unchanged."""
        if contract.contract_hash != self.raw['base_contract_hash']:
            raise ValueError('prospective policy base contract mismatch')
        raw = _copy(contract.raw)
        raw['quality']['max_relative_eval_loss'] = self.raw['quality']['max_relative_eval_loss']
        raw['vision']['max_accuracy_drop_pp'] = self.raw['quality']['max_accuracy_drop_pp']
        updates = {'raw': _freeze(raw)}
        if any(field.name == 'policy_identity' for field in fields(contract)):
            updates['policy_identity'] = _freeze(self.identity)
        return replace(contract, **updates)


def load_all(coral_dir, *, contract_hash=None):
    """Validate the installed policy independently of Node membership."""
    path = Path(coral_dir) / 'private/prospective_policy.json'
    if not path.exists():
        return None
    try:
        raw = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        raise ValueError('cannot read prospective policy') from exc
    if (not isinstance(raw, dict) or set(raw) != _FIELDS
            or type(raw['schema_version']) is not int or raw['schema_version'] != 1
            or not isinstance(raw['base_contract_hash'], str)
            or not re.fullmatch(r'[0-9a-f]{64}', raw['base_contract_hash'])
            or raw['quality'] != _QUALITY):
        raise ValueError('invalid prospective policy schema or gates')
    nodes = raw['grandfathered_nodes']
    if (not isinstance(nodes, list) or not nodes or 'N000' not in nodes
            or any(not isinstance(node, str) or not re.fullmatch(r'N[0-9]{3}', node) for node in nodes)
            or len(set(nodes)) != len(nodes)):
        raise ValueError('invalid frozen grandfathered Node set')
    if contract_hash is not None and contract_hash != raw['base_contract_hash']:
        raise ValueError('prospective policy base contract mismatch')
    digest = hashlib.sha256(json.dumps(raw, sort_keys=True, separators=(',', ':'),
                                      allow_nan=False).encode()).hexdigest()
    return ProspectivePolicy(_freeze(raw), digest)


def load(coral_dir, node_id, *, contract_hash=None):
    """Return the validated policy for new Nodes; grandfathered Nodes stay legacy."""
    policy = load_all(coral_dir, contract_hash=contract_hash)
    if policy is None:
        return None
    if not isinstance(node_id, str) or not re.fullmatch(r'N[0-9]{3}', node_id):
        raise ValueError('prospective policy requires a Node identity')
    return None if node_id in policy.raw['grandfathered_nodes'] else policy


def publish(coral_dir, notes_root):
    """Publish current quality rules without exposing or editing private artifacts."""
    from coral.grader.trusted_writes import _atomic_json

    policy = load_all(coral_dir)
    if policy is None:
        return None
    document = {'identity': policy.identity,
                'grandfathered_nodes': _copy(policy.raw['grandfathered_nodes']),
                'quality': _copy(policy.raw['quality']), 'communication_enabled': False}
    path = Path(notes_root) / 'toolkit/evaluation_policy.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    _atomic_json(path, document, mode=0o644)
    return document


def apply(coral_dir, node_id, contract):
    """Resolve a Node's effective policy while retaining its workload identity."""
    policy = load(coral_dir, node_id, contract_hash=contract.contract_hash)
    return (policy.effective_contract(contract), policy) if policy else (contract, None)


def require_identity(metadata, contract):
    """Prevent jobs/cache entries from silently crossing a policy boundary."""
    identity = getattr(contract, 'policy_identity', None)
    if identity:
        if any(metadata.get(key) != identity[key] for key in ('policy_hash', 'base_contract_hash')):
            raise ValueError('prospective policy identity mismatch')
    elif metadata.get('policy_hash') is not None:
        raise ValueError('unexpected prospective policy identity on legacy Node')
