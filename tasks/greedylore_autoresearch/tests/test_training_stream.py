"""Run staged checkpoint contracts in the existing real PyTorch environment."""
import os
import subprocess
from pathlib import Path

SEED = Path(__file__).resolve().parents[1] / 'seed'


def test_staged_replay_and_periodic_checkpoints(tmp_path):
    result = subprocess.run(
        ['/home/wyr/greedy_lore/.venv/bin/python',
         str(Path(__file__).with_name('training_stream_cpu_cases.py')), str(SEED), str(tmp_path)],
        env={**os.environ, 'CUDA_VISIBLE_DEVICES': '', 'OMP_NUM_THREADS': '1'},
        capture_output=True, text=True, timeout=60,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_real_c4_runner_staged_segments_on_cpu(tmp_path):
    result = subprocess.run(
        ['/home/wyr/greedy_lore/.venv/bin/python',
         str(Path(__file__).with_name('training_runner_cpu_cases.py')), str(SEED), str(tmp_path)],
        env={**os.environ, 'CUDA_VISIBLE_DEVICES': '', 'OMP_NUM_THREADS': '1'},
        capture_output=True, text=True, timeout=60,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_real_c4_runner_records_each_scheduled_loss_once(tmp_path):
    from greedylore_autoresearch_grader.communication_meter import prepare_environment

    meter = prepare_environment(tmp_path / 'meter', 'runner-test:language', 1,
                                build_directory=tmp_path / 'build', policy_hash='first-hit-test')
    result = subprocess.run(
        ['/home/wyr/greedy_lore/.venv/bin/python',
         str(Path(__file__).with_name('training_runner_cpu_cases.py')), str(SEED), str(tmp_path)],
        env={**os.environ, 'CUDA_VISIBLE_DEVICES': '', 'OMP_NUM_THREADS': '1', **meter},
        capture_output=True, text=True, timeout=60,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_staged_two_rank_fresh_ddp_restarts(tmp_path):
    result = subprocess.run(
        ['/home/wyr/greedy_lore/.venv/bin/python',
         str(Path(__file__).with_name('staged_checkpoint_distributed_cases.py')), str(SEED), str(tmp_path)],
        env={**os.environ, 'CUDA_VISIBLE_DEVICES': '', 'OMP_NUM_THREADS': '1', 'GLOO_SOCKET_IFNAME': 'lo'},
        capture_output=True, text=True, timeout=60,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_ordered_multiworker_c4_stream_replay(tmp_path):
    result = subprocess.run(
        ['/home/wyr/greedy_lore/.venv/bin/python',
         str(Path(__file__).with_name('training_stream_workers_cpu_cases.py')), str(SEED), str(tmp_path)],
        env={**os.environ, 'CUDA_VISIBLE_DEVICES': '', 'OMP_NUM_THREADS': '1'},
        capture_output=True, text=True, timeout=60,
    )
    assert result.returncode == 0, result.stdout + result.stderr
