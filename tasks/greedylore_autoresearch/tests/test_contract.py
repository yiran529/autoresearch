from pathlib import Path

import pytest
import yaml
from greedylore_autoresearch_grader.contract import (
    ContractError,
    EvalContract,
    canonical_contract_hash,
)

SOURCE = Path(__file__).parents[1] / "taskdata" / "eval_contract_v1.yaml"


def make_contract(tmp_path):
    raw = yaml.safe_load(SOURCE.read_text())
    data = tmp_path / "c4"
    data.mkdir(parents=True)
    tok = tmp_path / "tokenizer"
    tok.mkdir()
    raw["data"]["c4_path"] = str(data)
    raw["data"]["tokenizer_path"] = str(tok)
    path = tmp_path / "contract.yaml"
    path.write_text(yaml.safe_dump(raw, sort_keys=False))
    return path


def test_contract_is_immutable_and_hash_stable(tmp_path):
    path = make_contract(tmp_path)
    first = EvalContract.load(path)
    second = EvalContract.load(path)
    assert first.contract_hash == second.contract_hash
    assert first.contract_hash == canonical_contract_hash(path)
    assert first.hardware.gpu_count == 4
    assert first.budget_class == "real"
    with pytest.raises(TypeError):
        first.raw["training"] = {}


def test_legacy_contract_remains_readable_without_rewriting_hash(tmp_path):
    path = make_contract(tmp_path)
    raw = yaml.safe_load(path.read_text())
    raw['efficiency'].pop('max_measured_iterations')
    raw['quality']['max_relative_eval_loss'] = 1.06
    path.write_text(yaml.safe_dump(raw))
    old_hash = canonical_contract_hash(path)
    assert EvalContract.load(path).contract_hash == old_hash


def test_contract_rejects_unknown_keys_and_missing_paths(tmp_path):
    path = make_contract(tmp_path)
    raw = yaml.safe_load(path.read_text())
    raw["surprise"] = True
    path.write_text(yaml.safe_dump(raw))
    with pytest.raises(ContractError, match="unknown"):
        EvalContract.load(path)
    path = make_contract(tmp_path / "again")
    raw = yaml.safe_load(path.read_text())
    raw["data"]["c4_path"] = str(tmp_path / "missing")
    path.write_text(yaml.safe_dump(raw))
    with pytest.raises(ContractError, match="does not exist"):
        EvalContract.load(path)


def test_validation_mode_has_distinct_budget_and_hash(tmp_path):
    formal = EvalContract.load(make_contract(tmp_path))
    smoke = EvalContract.load(formal.path, validation=True)
    assert smoke.budget_class == "validation"
    assert smoke.contract_hash != formal.contract_hash
    assert (
        smoke.raw["efficiency"]["measured_iterations"]
        < formal.raw["efficiency"]["measured_iterations"]
    )


def test_contract_fails_closed_without_fixed_schema(tmp_path, monkeypatch):
    import greedylore_autoresearch_grader.contract as module

    path = make_contract(tmp_path)
    monkeypatch.setattr(module, "_SCHEMA", None)
    with pytest.raises(ContractError, match="fixed contract schema"):
        EvalContract.load(path)


def test_contract_rejects_invalid_scalar_invariants(tmp_path):
    path = make_contract(tmp_path)
    raw = yaml.safe_load(path.read_text())
    raw["hardware"]["gpu_count"] = True
    path.write_text(yaml.safe_dump(raw))
    with pytest.raises(ContractError, match="gpu_count"):
        EvalContract.load(path)


TASKDATA = SOURCE.parent


def _write_contract(tmp_path, raw):
    for field in ('c4_path', 'tokenizer_path'):
        directory = tmp_path / field
        directory.mkdir(exist_ok=True)
        raw['data'][field] = str(directory)
    if 'vision' in raw:
        directory = tmp_path / 'vision'
        directory.mkdir(exist_ok=True)
        raw['vision']['data_path'] = str(directory)
    path = tmp_path / 'contract.yaml'
    path.write_text(yaml.safe_dump(raw))
    return path


@pytest.mark.parametrize('seed', ['greedylore', 'arctopk'])
def test_v6_contract_exposes_immutable_root_budget_to_all_workloads(tmp_path, seed):
    raw = yaml.safe_load((TASKDATA / seed / 'eval_contract.yaml').read_text())
    raw['schema_version'] = 6
    raw['communication'] = {'max_root_ratio': 1.05, 'accounting': 'collective-ring-bytes-v1'}
    raw['quality']['max_relative_eval_loss'] = 1.04
    raw['vision']['max_accuracy_drop_pp'] = .75
    path = _write_contract(tmp_path, raw)
    contract = EvalContract.load(path)
    assert contract.contract_hash == canonical_contract_hash(path)
    assert contract.raw['quality']['max_relative_eval_loss'] == 1.04
    assert contract.quality['resnet18_cifar100_muon']['max_accuracy_drop_pp'] == .75
    profiles = [*contract.quality.values(), *contract.efficiency.cells.values()]
    for profile in profiles:
        assert dict(profile['communication']) == {
            'max_root_ratio': 1.05, 'accounting': 'collective-ring-bytes-v1',
        }
        with pytest.raises(TypeError):
            profile['communication']['max_root_ratio'] = 2


@pytest.mark.parametrize('budget', [
    {}, {'max_root_ratio': 1.05},
    {'max_root_ratio': 1.05, 'accounting': 'unsupported'},
    {'max_root_ratio': 0, 'accounting': 'collective-ring-bytes-v1'},
    {'max_root_ratio': True, 'accounting': 'collective-ring-bytes-v1'},
    {'max_root_ratio': float('nan'), 'accounting': 'collective-ring-bytes-v1'},
    {'max_root_ratio': float('inf'), 'accounting': 'collective-ring-bytes-v1'},
    {'max_root_ratio': 1.05, 'accounting': 'collective-ring-bytes-v1', 'extra': 1},
])
def test_v6_contract_rejects_invalid_root_budget(tmp_path, budget):
    raw = yaml.safe_load((TASKDATA / 'arctopk/eval_contract.yaml').read_text())
    raw.update(schema_version=6, communication=budget)
    with pytest.raises(ContractError, match='communication'):
        EvalContract.load(_write_contract(tmp_path, raw))


@pytest.mark.parametrize('source', [
    'eval_contract_v1.yaml', 'eval_contract_v2.yaml', 'eval_contract_v3.yaml',
    'eval_contract_v4.yaml', 'eval_contract_v5.yaml',
])
def test_pre_v6_contracts_keep_hashes_and_have_no_root_budget(tmp_path, source):
    raw = yaml.safe_load((TASKDATA / source).read_text())
    path = _write_contract(tmp_path, raw)
    before = path.read_bytes()
    contract = EvalContract.load(path)
    assert path.read_bytes() == before
    assert contract.contract_hash == canonical_contract_hash(path)
    assert contract.raw['quality']['max_relative_eval_loss'] == 1.05
    assert all('communication' not in p for p in contract.quality.values())
    assert all('communication' not in p for p in contract.efficiency.cells.values())
    raw['communication'] = {'max_root_ratio': 1.05, 'accounting': 'collective-ring-bytes-v1'}
    with pytest.raises(ContractError, match='communication'):
        EvalContract.load(_write_contract(tmp_path, raw))


@pytest.mark.parametrize('source', [
    'eval_contract.yaml', 'greedylore/eval_contract.yaml', 'arctopk/eval_contract.yaml',
])
def test_active_contracts_load_new_quality_and_communication_limits(tmp_path, source):
    raw = yaml.safe_load((TASKDATA / source).read_text())
    contract = EvalContract.load(_write_contract(tmp_path, raw))
    assert contract.raw['schema_version'] == 6
    assert contract.raw['quality']['max_relative_eval_loss'] == 1.04
    assert contract.quality['resnet18_cifar100_muon']['max_accuracy_drop_pp'] == .75
    assert contract.raw['communication']['max_root_ratio'] == 1.05
    assert contract.raw['communication']['accounting'] == 'collective-ring-bytes-v1'


def test_v5_greedylore_keeps_seed_shape_and_original_quality_limits(tmp_path):
    raw = yaml.safe_load((TASKDATA / 'eval_contract_v5.yaml').read_text())
    greedy = yaml.safe_load((TASKDATA / 'greedylore/eval_contract.yaml').read_text())
    raw['seed'] = greedy['seed']
    raw['compressor'] = greedy['compressor']
    path = _write_contract(tmp_path, raw)
    contract = EvalContract.load(path)
    assert contract.contract_hash == canonical_contract_hash(path)
    assert contract.raw['quality']['max_relative_eval_loss'] == 1.05
    assert contract.quality['resnet18_cifar100_muon']['max_accuracy_drop_pp'] == 1.0
    assert contract.quality['resnet18_cifar100_muon']['compressor']['name'] == 'top_subspace'
    assert 'communication' not in contract.raw


def test_v6_requires_communication_and_valid_seed(tmp_path):
    raw = yaml.safe_load((TASKDATA / 'arctopk/eval_contract.yaml').read_text())
    communication = raw.pop('communication')
    with pytest.raises(ContractError, match='communication'):
        EvalContract.load(_write_contract(tmp_path, raw))
    raw['communication'] = communication
    raw['seed']['id'] = '../invalid'
    with pytest.raises(ContractError, match='seed'):
        EvalContract.load(_write_contract(tmp_path, raw))
