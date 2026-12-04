"""Build the two fixed formal quality commands."""

from __future__ import annotations

import os
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from .compression import compression_arguments
from .process import ProcessSpec

_MODEL_CONFIG = {
    "llama60m": "c4/configs/llama_60m_table_iv.json",
    "llama130m": "c4/configs/llama_130m.json",
}
_ENV_ALLOWLIST = (
    "CUDA_VISIBLE_DEVICES", "WANDB_MODE", "HF_HUB_OFFLINE",
    "TRANSFORMERS_OFFLINE", "TOKENIZERS_PARALLELISM", "OMP_NUM_THREADS",
)

def _value(value: Any) -> str:
    return str(value).lower() if isinstance(value, bool) else str(value)


def quality_validation_steps(profile, *, start_step, end_step):
    cadence = profile['communication_first_hit'].get('eval_every', profile['scheduler_steps'])
    interval = range((start_step // cadence + 1) * cadence, end_step + 1, cadence)
    steps = set(interval)
    if start_step < 1 <= end_step:
        steps.add(1)
    if end_step == profile['stop_after_steps']:
        steps.add(end_step)
    return sorted(steps)


def collect_quality_communication(directory, profile, *, start_step, end_step):
    from .communication import collect_first_hit, collect_measurement

    identity = dict(contract_hash=profile['contract_hash'], workload=profile['name'],
                    start_step=start_step, end_step=end_step, world_size=profile['gpu_count'])
    if 'communication_first_hit' in profile:
        policy = profile['communication_first_hit']
        return collect_first_hit(directory, **identity,
            policy_hash=policy['policy_hash'], target_loss=policy['target_loss'],
            validation_steps=quality_validation_steps(profile, start_step=start_step, end_step=end_step))
    return collect_measurement([directory], phase='quality', **identity)


def build_quality_command(
    profile: Mapping[str, Any], candidate: str | Path, output: str | Path,
    gpus: Sequence[int], *, checkpoint_root: str | Path | None = None,
    checkpoint_interval_steps: int = 1000, resume_checkpoint: str | Path | None = None,
    pause_after_steps: int | None = None, training_metrics: str | Path | None = None,
) -> ProcessSpec:
    if profile['model'] == 'resnet18':
        if resume_checkpoint is not None or pause_after_steps is not None:
            raise ValueError('vision final task supports bounded from-scratch retries, not staged continuation')
        from .vision import build_vision_command
        return build_vision_command(profile, candidate, output, gpus,
            checkpoint_root=checkpoint_root, checkpoint_interval_steps=checkpoint_interval_steps,
            training_metrics=training_metrics)
    candidate = Path(candidate).resolve()
    output = Path(output).resolve()
    compressor = profile["compressor"]
    count = int(profile["gpu_count"])
    first_hit = profile.get('communication_first_hit')
    eval_every = first_hit.get('eval_every', profile['scheduler_steps']) if first_hit else profile['scheduler_steps']
    command = [
        "uv", "run", "--frozen", "--project", str(candidate),
        "python", "-m", "torch.distributed.run", "--standalone",
        "--nproc_per_node", str(count), "--", "c4/run_llama_pretraining.py",
        "--model_config", _MODEL_CONFIG[str(profile["model"])],
        "--dataset_path", str(profile["c4_path"]),
        "--tokenizer_path", str(profile["tokenizer_path"]),
        "--batch_size", str(profile["per_device_batch_size"]),
        "--total_batch_size", str(int(profile["per_device_batch_size"]) * count),
        "--gradient_accumulation", "1", "--max_length", str(profile["max_length"]),
        "--dtype", "bfloat16" if profile["precision"] == "bf16" else "float32",
        "--num_training_steps", str(profile["scheduler_steps"]),
        "--stop_after_steps", str(profile["stop_after_steps"]),
        "--warmup_steps", str(1000 if profile["model"] == "llama60m" else 2000),
        "--eval_every", str(eval_every),
        "--save_every", str(int(profile["scheduler_steps"]) + 1),
        "--workers", str(profile["workers"]), "--seed", str(profile["seed"]),
        "--optimizer", str(profile["optimizer"]),
    ]
    if profile["optimizer"] == "muon":
        command += ["--lr", _value(profile["matrix_learning_rate"]),
                    "--muon_scalar_lr", _value(profile["scalar_learning_rate"]),
                    "--muon_mu", "0.95", "--muon_adjust_lr", "spectral_norm"]
    else:
        command += ["--lr", _value(profile["learning_rate"]),
                    "--beta1", "0.9", "--beta2", "0.999", "--eps", "1e-8"]
    command += [
        "--weight_decay", "0", "--grad_clipping", "1",
        "--contract_hash", str(profile["contract_hash"]),
        "--output_dir", str(output),
    ]
    command += compression_arguments(compressor, compressor["quality_start_step"])
    # Old fixed-SHA candidates predate the diagnostic save API. Do not make an
    # otherwise valid historical evaluation fail on an unknown CLI argument.
    if checkpoint_root is not None:
        if type(checkpoint_interval_steps) is not int or checkpoint_interval_steps <= 0:
            raise ValueError('checkpoint_interval_steps must be a positive integer')
        if pause_after_steps is not None and (type(pause_after_steps) is not int
                or not 0 < pause_after_steps <= profile['stop_after_steps']):
            raise ValueError('pause_after_steps must be within the fixed training budget')
        command += ['--checkpoint_root', str(checkpoint_root),
                    '--checkpoint_interval_steps', str(checkpoint_interval_steps)]
        if resume_checkpoint is not None:
            command += ['--resume_checkpoint', str(resume_checkpoint)]
        if pause_after_steps is not None:
            command += ['--pause_after_steps', str(pause_after_steps)]
        if training_metrics is not None:
            command += ['--training_metrics', str(training_metrics)]
    elif (candidate / "diagnostic_checkpoint.py").is_file():
        command += ["--diagnostic_checkpoint", str(output.parent.parent / "checkpoints" / output.name)]
    if profile["activation_checkpointing"]:
        command.append("--activation_checkpointing")
    env = {
        "CUDA_VISIBLE_DEVICES": ",".join(str(gpu) for gpu in gpus),
        "WANDB_MODE": "disabled", "HF_HUB_OFFLINE": "1",
        "TRANSFORMERS_OFFLINE": "1", "TOKENIZERS_PARALLELISM": "false",
        "OMP_NUM_THREADS": "4", "PYTHONPATH": str(candidate),
        "CORAL_WORKLOAD": str(profile['name']),
    }
    if 'communication' in profile or first_hit is not None:
        from .communication_meter import prepare_environment
        meter_env = prepare_environment(
            output / 'communication', f"{profile['contract_hash']}:{profile['name']}",
            int(profile['gpu_count']), **({'policy_hash': first_hit['policy_hash']} if first_hit is not None else {}),
        )
        meter_env['PYTHONPATH'] = os.pathsep.join((meter_env['PYTHONPATH'], env['PYTHONPATH']))
        env.update(meter_env)
    return ProcessSpec(tuple(command), output.parent / f"{output.name}.process", env,
                       _ENV_ALLOWLIST, 24 * 60 * 60, cwd=candidate)
