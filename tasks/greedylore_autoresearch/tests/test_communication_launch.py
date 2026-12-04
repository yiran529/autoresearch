"""Meter activation reaches child environments only for budgeted contracts."""
# ruff: noqa: S101
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest
import yaml
from greedylore_autoresearch_grader.contract import EvalContract
from greedylore_autoresearch_grader.efficiency import build_timing_command
from greedylore_autoresearch_grader.quality import build_quality_command


@pytest.mark.parametrize('workload', ['llama130m_muon', 'resnet18_cifar100_muon', '350m_adamw_bf16'])
@pytest.mark.parametrize('metered', [False, True])
def test_launch_meter_reaches_children_without_changing_legacy_path(tmp_path, workload, metered):
    raw = yaml.safe_load((Path(__file__).parents[1] / 'taskdata/eval_contract.yaml').read_text())
    for key in ('c4_path', 'tokenizer_path'):
        raw['data'][key] = str(tmp_path)
    raw['vision']['data_path'] = str(tmp_path)
    path = tmp_path / 'contract.yaml'
    path.write_text(yaml.safe_dump(raw))
    contract = EvalContract.load(path)
    timing = workload in contract.efficiency.cells
    profile = dict(contract.efficiency.cells[workload] if timing else contract.quality[workload])
    if not metered:
        profile.pop('communication')
    candidate = tmp_path / 'candidate'
    candidate.mkdir()
    output = tmp_path / 'out'
    spec = (build_timing_command(profile, 0, candidate, output, (0, 1, 2, 3)) if timing
            else build_quality_command(profile, candidate, output, (0, 1, 2, 3)))
    if not metered:
        assert spec.env['PYTHONPATH'] == str(candidate)
        assert 'LD_PRELOAD' not in spec.env
        return
    assert spec.env['CORAL_COMMUNICATION_DIR'] == str(output / 'communication')
    assert spec.env['CORAL_COMMUNICATION_ID'] == f'{contract.contract_hash}:{workload}'
    assert spec.env['CORAL_COMMUNICATION_WORLD_SIZE'] == '4'
    assert Path(spec.env['LD_PRELOAD'].split(':')[0]).is_file()
    assert str(candidate) in spec.env['PYTHONPATH'].split(os.pathsep)
    child = subprocess.run(
        [sys.executable, '-c', 'import greedylore_autoresearch_grader.communication_meter'],
        env={**os.environ, **spec.env}, cwd=candidate,
        capture_output=True, text=True, check=False,
    )
    assert child.returncode == 0, child.stderr


def test_first_hit_launch_injects_meter_and_frozen_cadence(tmp_path, contract):
    profile = {**contract.quality['llama130m_muon'], 'communication_first_hit': {
        'policy_hash': 'test-policy', 'target_loss': 3.5, 'eval_every': 500,
    }}
    output = tmp_path / 'out'
    spec = build_quality_command(profile, tmp_path, output, (0, 1, 2, 3))
    assert spec.argv[spec.argv.index('--eval_every') + 1] == '500'
    assert spec.env['CORAL_COMMUNICATION_POLICY_HASH'] == 'test-policy'
    assert spec.env['CORAL_COMMUNICATION_DIR'] == str(output / 'communication')
    assert Path(spec.env['CORAL_COMMUNICATION_LIBRARY']).is_file()
