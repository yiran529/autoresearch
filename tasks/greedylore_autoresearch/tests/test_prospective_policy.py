"""Prospective rules preserve historical contract and Node identities."""
# ruff: noqa: S101
import json
from dataclasses import dataclass
from types import MappingProxyType

import pytest
from greedylore_autoresearch_grader.prospective_policy import load


def policy(tmp_path, **changes):
    value = dict(schema_version=1, base_contract_hash='a' * 64,
                 grandfathered_nodes=['N000', 'N001'],
                 quality=dict(max_relative_eval_loss=1.04, max_accuracy_drop_pp=0.75),
)
    value.update(changes)
    (tmp_path / 'private').mkdir(exist_ok=True)
    (tmp_path / 'private/prospective_policy.json').write_text(json.dumps(value))
    return value


def test_absent_and_grandfathered_are_legacy(tmp_path):
    assert load(tmp_path, 'N002') is None
    policy(tmp_path)
    assert load(tmp_path, 'N001', contract_hash='a' * 64) is None
    assert load(tmp_path, 'N002', contract_hash='a' * 64) is not None


def test_overlay_preserves_frozen_contract_and_identity(tmp_path):
    policy(tmp_path)
    @dataclass(frozen=True)
    class Contract:
        contract_hash: str
        raw: object
        policy_identity: object = None
    original = Contract('a' * 64, MappingProxyType(dict(schema_version=5,
        quality=MappingProxyType(dict(max_relative_eval_loss=1.05)),
        vision=MappingProxyType(dict(max_accuracy_drop_pp=1.0)))))
    overlay = load(tmp_path, 'N002')
    effective = overlay.effective_contract(original)
    assert effective.contract_hash == original.contract_hash
    assert effective.policy_identity == overlay.identity
    assert effective.raw['schema_version'] == 5
    assert effective.raw['quality']['max_relative_eval_loss'] == 1.04
    assert effective.raw['vision']['max_accuracy_drop_pp'] == 0.75
    assert 'communication' not in effective.raw
    assert original.raw['quality']['max_relative_eval_loss'] == 1.05
    assert len(overlay.identity['policy_hash']) == 64
    assert original.policy_identity is None


@pytest.mark.parametrize('changes', [dict(grandfathered_nodes=['N001']),
    dict(grandfathered_nodes=['N000', 'N000']), dict(communication={}),
    dict(quality=dict(max_relative_eval_loss=1.05, max_accuracy_drop_pp=0.75)),
    dict(unknown=True), dict(schema_version=True)])
def test_invalid_policy_fails_even_for_legacy_node(tmp_path, changes):
    policy(tmp_path, **changes)
    with pytest.raises(ValueError):
        load(tmp_path, 'N000')


def test_base_mismatch_and_hash_are_explicit(tmp_path):
    value = policy(tmp_path)
    first = load(tmp_path, 'N002').identity
    (tmp_path / 'private/prospective_policy.json').write_text(json.dumps(value, indent=4))
    assert load(tmp_path, 'N002').identity == first
    with pytest.raises(ValueError, match='contract'):
        load(tmp_path, 'N002', contract_hash='b' * 64)


def test_policy_identity_required_for_new_jobs_and_absent_for_legacy():
    from types import SimpleNamespace

    from greedylore_autoresearch_grader.prospective_policy import require_identity
    contract = SimpleNamespace(policy_identity={'policy_hash': 'p', 'base_contract_hash': 'b'})
    require_identity({'policy_hash': 'p', 'base_contract_hash': 'b'}, contract)
    with pytest.raises(ValueError):
        require_identity({}, contract)
    with pytest.raises(ValueError):
        require_identity({'policy_hash': 'other', 'base_contract_hash': 'b'}, contract)
    legacy = SimpleNamespace(policy_identity=None)
    require_identity({}, legacy)
    with pytest.raises(ValueError):
        require_identity({'policy_hash': 'p'}, legacy)


def test_apply_legacy_is_exact_original(tmp_path):
    from types import SimpleNamespace

    from greedylore_autoresearch_grader.prospective_policy import apply
    policy(tmp_path)
    contract = SimpleNamespace(contract_hash='a' * 64)
    actual, overlay = apply(tmp_path, 'N000', contract)
    assert actual is contract
    assert overlay is None


def test_real_v5_profiles_remain_unmetered(tmp_path):
    from pathlib import Path

    import yaml
    from greedylore_autoresearch_grader.contract import EvalContract
    from greedylore_autoresearch_grader.prospective_policy import apply

    source = Path(__file__).resolve().parents[1] / 'taskdata/eval_contract_v5.yaml'
    raw = yaml.safe_load(source.read_text())
    raw['data']['c4_path'] = str(tmp_path)
    raw['data']['tokenizer_path'] = str(tmp_path)
    raw['vision']['data_path'] = str(tmp_path)
    target = tmp_path / 'contract.yaml'
    target.write_text(yaml.safe_dump(raw))
    contract = EvalContract.load(target)
    policy(tmp_path, base_contract_hash=contract.contract_hash)
    effective, overlay = apply(tmp_path, 'N002', contract)
    assert effective.contract_hash == contract.contract_hash
    assert effective.raw['schema_version'] == 5
    assert effective.policy_identity == overlay.identity
    assert all('communication' not in profile for profile in effective.quality.values())
    assert all('communication' not in cell for cell in effective.efficiency.cells.values())


def test_publish_validated_policy_without_mutating_private(tmp_path):
    from greedylore_autoresearch_grader.prospective_policy import publish

    notes = tmp_path / 'public/notes'
    assert publish(tmp_path, notes) is None
    original = policy(tmp_path)
    private = tmp_path / 'private/prospective_policy.json'
    before = private.read_bytes()
    publish(tmp_path, notes)
    public = json.loads((notes / 'toolkit/evaluation_policy.json').read_text())
    assert public['grandfathered_nodes'] == original['grandfathered_nodes']
    assert public['quality'] == original['quality']
    assert public['communication_enabled'] is False
    assert public['identity'] == load(tmp_path, 'N002').identity
    assert private.read_bytes() == before
    private.write_text('{}')
    with pytest.raises(ValueError):
        publish(tmp_path, notes)
