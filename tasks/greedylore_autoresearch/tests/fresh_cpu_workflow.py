"""Fresh CPU-only role handoff harness. Never launches a model or a GPU.

Run with the CORAL environment's Python. ``init ROOT`` creates a fresh run;
``command ROOT ROLE -- ...`` executes the normal autoresearch CLI with trusted
host binding. ``analysis ROOT [--output JSON]`` and ``memory ROOT [--output JSON]``
export actual role inputs, or consume freshly authored outputs. This is a test
adapter, not a production evaluation or an OS security boundary.
"""

# ruff: noqa: E402
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from contextlib import ExitStack, contextmanager
from pathlib import Path
from unittest.mock import patch

TASK = Path(__file__).resolve().parents[1]
REPO = TASK.parents[1]
SOURCE_PATHS = (REPO, TASK / "autoresearch/src", TASK / "grader/src", TASK / "tests")
for source in SOURCE_PATHS:
    sys.path.insert(0, str(source))
import simulation_support as sim
import yaml

from coral.grader.task_grader import TaskGrader


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n")


def measure(code, data, steps=40):
    """Execute authored Python; the host measures wall time independently."""
    started = time.perf_counter()
    result = subprocess.run(
        [
            sys.executable,
            str(code / "cpu_candidate.py"),
            "--data",
            str(data),
            "--steps",
            str(steps),
        ],
        cwd=code,
        capture_output=True,
        text=True,
        timeout=20,
        env={**os.environ, "CUDA_VISIBLE_DEVICES": "", "OMP_NUM_THREADS": "1"},
    )
    elapsed = time.perf_counter() - started
    if result.returncode:
        raise RuntimeError(result.stderr)
    body = json.loads(result.stdout)
    loss = float(body["loss"])
    if not 0 <= loss < float("inf"):
        raise ValueError("CPU candidate must emit finite nonnegative loss")
    return {
        "loss": loss,
        "elapsed_seconds": elapsed,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "steps": steps,
        "synthetic_cpu": True,
    }


def references():
    baseline = json.loads((sim.root() / "control.json").read_text())
    return {
        "quality": {
            "workloads": {
                name: {"final_eval_loss": baseline["loss"]}
                for name in ("llama130m_muon", "llama60m_adamw")
            }
        },
        "efficiency": {
            "cells": {
                name: {"mean_iteration_seconds": baseline["elapsed_seconds"]}
                for name in ("130m_adamw_bf16", "130m_adamw_fp32")
            }
        },
    }


class CpuGrader(TaskGrader):
    def evaluate(self):
        from greedylore_autoresearch_grader.contract import EvalContract
        from greedylore_autoresearch_grader.grader import score_results
        from greedylore_autoresearch_grader.timing_policy import plan_timing

        contract = EvalContract.load(Path(self.private_dir) / "eval_contract.yaml")
        measured = measure(Path(self.codebase_path), sim.root() / "data.json")
        write(Path(self.eval_logs_dir) / "cpu_measurement.json", measured)
        refs = references()
        mode = self.tasks[0].metadata["mode"]
        plan = plan_timing(
            self.tasks[0].metadata.get("timing_declaration", {"period_steps": 200}),
            minimum=400,
            maximum=800,
        )
        plan.update(synthetic_cpu=True, reference_window_matches=True, dispersion_not_measured=True)
        return score_results(
            mode,
            {name: {"final_eval_loss": measured["loss"]} for name in refs["quality"]["workloads"]}
            if mode == "research"
            else {},
            {
                name: {"mean": measured["elapsed_seconds"], "relative_spread": 0.0}
                for name in refs["efficiency"]["cells"]
            },
            refs,
            contract_hash=contract.contract_hash,
            comparable=True,
            evidence_paths=[],
            timing_protocol=plan,
        )


class CpuLease:
    """No device discovery, reservation, or GPU execution."""

    indices = (0, 1, 2, 3)
    uuids = ()

    def __init__(self, *args):
        pass

    def ensure(self, context):
        return True

    def check(self):
        return True

    def borrow(self):
        return self

    def register_job(self, *args):
        pass

    def clear_job(self, *args):
        pass

    def release(self):
        pass

    def check_exclusive(self, *args):
        pass


def quality_process(spec, **kwargs):
    from greedylore_autoresearch_grader.process import ProcessResult

    args = list(spec.command)

    def flag(name):
        return args[args.index(name) + 1]

    code = Path(spec.cwd)
    target = int(
        flag("--pause_after_steps") if "--pause_after_steps" in args else flag("--stop_after_steps")
    )
    measured = measure(code, sim.root() / "data.json", max(1, target // 100))
    output = Path(flag("--output_dir"))
    output.mkdir(parents=True, exist_ok=True)
    write(output / "cpu_measurement.json", measured)
    payload = {
        "status": "paused" if target < int(flag("--stop_after_steps")) else "completed",
        "contract_hash": flag("--contract_hash"),
        "world_size": 4,
        "update_step": target,
        "final_eval_loss": measured["loss"],
        "synthetic_cpu": True,
    }
    write(output / "all_results.json", payload)
    Path(flag("--training_metrics")).write_text(json.dumps(measured) + "\n")
    spec.log_dir.mkdir(parents=True, exist_ok=True)
    stdout, stderr = spec.log_dir / "stdout.log", spec.log_dir / "stderr.log"
    stdout.write_text(measured["stdout"])
    stderr.write_text(measured["stderr"])
    return ProcessResult(
        spec.command, spec.env, 0, "cpu", "cpu", False, (), str(stdout), str(stderr), ""
    )


def formal(grader, contract, mode, refs):
    from greedylore_autoresearch_grader.grader import score_results
    from greedylore_autoresearch_grader.timing_policy import plan_timing

    measured = measure(Path(grader.codebase_path), sim.root() / "data.json")
    write(Path(grader.eval_logs_dir) / "cpu_measurement.json", measured)
    plan = plan_timing(
        grader.tasks[0].metadata.get("timing_declaration", {"period_steps": 200}),
        minimum=400,
        maximum=800,
    )
    plan.update(synthetic_cpu=True, reference_window_matches=True, dispersion_not_measured=True)
    return score_results(
        "engineering",
        {},
        {
            name: {"mean": measured["elapsed_seconds"], "relative_spread": 0.0}
            for name in refs["efficiency"]["cells"]
        },
        refs,
        contract_hash=contract.contract_hash,
        comparable=True,
        evidence_paths=[],
        timing_protocol=plan,
    )


def cpu_diagnostic(task, payload, check, **kwargs):
    """Run copied script/output workspace, without pretending OS isolation."""
    argv = [arg.replace("/workspace/", str(task.workspace) + "/") for arg in payload["argv"]]
    if argv[0] in ("python", "python3"):
        argv[0] = sys.executable
    started = time.perf_counter()
    result = subprocess.run(
        argv,
        cwd=task.workspace,
        capture_output=True,
        text=True,
        timeout=payload["timeout"],
        env={**os.environ, "CUDA_VISIBLE_DEVICES": ""},
    )
    (task.workspace / "results/stdout.log").write_text(result.stdout)
    (task.workspace / "results/stderr.log").write_text(result.stderr)
    return {
        "status": "completed" if result.returncode == 0 else "failed",
        "exit_code": result.returncode,
        "runtime_seconds": time.perf_counter() - started,
        "results_path": str(task.workspace / "results"),
        "synthetic_cpu": True,
    }


def task_cpu_diagnostic(task, payload, check):
    result = cpu_diagnostic(task, payload, check)
    destination = task.records / payload["request_id"] / "workspace"
    shutil.copytree(task.workspace, destination, symlinks=True)
    result.update(
        results_path=str(destination / "results"),
        stdout_path=str(destination / "results/stdout.log"),
        stderr_path=str(destination / "results/stderr.log"),
    )
    return result


@contextmanager
def seams(root):
    with ExitStack() as stack:
        stack.enter_context(patch.dict(os.environ, {
            "CORAL_SIM_ROOT": str(root),
            "CORAL_SIM_SCENARIO": "normal",
            "PYTHONPATH": os.pathsep.join(map(str, SOURCE_PATHS)),
        }))
        for name, replacement in {
            "coral.grader.trusted_worker.start_task_worker": lambda *a, **k: None,
            "autoresearch.lease.ResearchLease": CpuLease,
            "greedylore_autoresearch_grader.process.run_process_group": quality_process,
            "greedylore_autoresearch_grader.grader.Grader._load_references": lambda *a: (
                references()
            ),
            "greedylore_autoresearch_grader.grader.Grader._formal": formal,
            "autoresearch.staged_execution.Execution._prepare_environment": lambda *a: None,
            "autoresearch.staged_diagnostics.execute_diagnostic": cpu_diagnostic,
            "autoresearch.diagnostic_sandbox.execute_diagnostic": task_cpu_diagnostic,
        }.items():
            stack.enter_context(patch(name, replacement))
        yield


def baseline_analysis(prompt, roots, schema, scratch):
    out = scratch / "control-analysis.json"
    write(
        out,
        {
            "summary": "Fresh deterministic CPU control; workflow fixture only.",
            "findings": [
                "The baseline program and newly generated observations are saved in the run root."
            ],
            "limitations": ["No GPU, model training, or scientific performance validation."],
            "handover": {
                "mechanism_verdict": "inconclusive",
                "practical_verdict": "inconclusive",
                "evidence_refs": ["spec.md", "evaluation.md"],
                "new_information": [],
                "follow_up_questions": [
                    {
                        "id": "Q1",
                        "question": "How does the numerical update behave on matched observations?",
                        "importance": "A fresh controlled numerical question.",
                        "discriminator": "Execute paired CPU measurements.",
                    }
                ],
            },
        },
    )
    return out


def initialize(root):
    if root.exists():
        raise ValueError("init requires a nonexistent destination")
    root.mkdir(parents=True)
    # Original deterministic observations, generated for this run; no prior output input.
    data = [
        {"x": i / 20, "y": 1.7 * i / 20 + 0.3 + ((i * 7) % 9 - 4) * 0.025} for i in range(-40, 41)
    ]
    write(root / "data.json", data)
    control = root / "control"
    control.mkdir()
    (control / "cpu_candidate.py").write_text("""import argparse,json
p=argparse.ArgumentParser();p.add_argument('--data');p.add_argument('--steps',type=int);a=p.parse_args()
d=json.load(open(a.data));w=b=0.0
for _ in range(a.steps):
    dw=sum(2*(w*r['x']+b-r['y'])*r['x'] for r in d)/len(d)
    db=sum(2*(w*r['x']+b-r['y']) for r in d)/len(d)
    w-=0.05*dw;b-=0.05*db
print(json.dumps({'loss':sum((w*r['x']+b-r['y'])**2 for r in d)/len(d),'w':w,'b':b}))
""")
    write(root / "control.json", measure(control, root / "data.json"))
    from coral.workspace.project import create_project

    def fresh_project(cfg, **kwargs):
        cfg.grader.entrypoint = "fresh_cpu_workflow:CpuGrader"
        paths = create_project(cfg, **kwargs)
        repo = paths.repo_dir
        shutil.copy(control / "cpu_candidate.py", repo)
        manifest = {
            "source_commit": sim.git(repo, "rev-parse", "HEAD"),
            "files": {
                "cpu_candidate.py": {
                    "sha256": hashlib.sha256((repo / "cpu_candidate.py").read_bytes()).hexdigest()
                }
            },
            "description": "Fresh CPU adapter seed; not an upstream scientific baseline",
        }
        write(repo / "source_manifest.json", manifest)
        sim.git(repo, "add", "cpu_candidate.py", "source_manifest.json")
        sim.git(repo, "commit", "-m", "Fresh CPU adapter source")
        return paths

    with (
        seams(root),
        patch.object(sim, "analysis_runner", baseline_analysis),
        patch("coral.workspace.project.create_project", fresh_project),
    ):
        config, paths = sim.prepare(contract_version=1)
    repo, coral = paths.repo_dir, paths.coral_dir
    cfg = yaml.safe_load((coral / "config.yaml").read_text())
    cfg["grader"]["args"].update(
        staged_research=True,
        research_planning_lease_seconds=0,
        analyzer_diagnostics=False,
        dynamic_artifact_root=str(root / "runtime"),
        dynamic_artifact_min_free_bytes=0,
    )
    (coral / "config.yaml").write_text(yaml.safe_dump(cfg))
    write(root / "session.json", {"coral": str(coral), "repo": str(repo), "roles": {}})
    return {"root": str(root), "coral": str(coral), "repo": str(repo)}


def finish_control(root):
    assign(root, "engineer-root")
    if command(root, "engineer-root", ["engineering", "claim", "N000"]):
        raise RuntimeError("baseline claim failed")
    info, store, _ = session(root)
    workspace = Path(info["roles"]["engineer-root"]["workspace"])
    sha = sim.git(workspace, "rev-parse", "HEAD")
    body = yaml.safe_load((workspace / "submission.yaml").read_text())
    body.update(
        mode="engineering",
        quality_anchor=sha,
        base_commit=sha,
        change_summary="Fresh CPU control adapter measurement",
        timing={"period_steps": 200, "requested_steps": 400},
    )
    (workspace / "submission.yaml").write_text(yaml.safe_dump(body))
    sim.git(workspace, "add", "submission.yaml")
    sim.git(workspace, "commit", "-m", "Measure CPU control")
    candidate = sim.git(workspace, "rev-parse", "HEAD")
    if command(
        root,
        "engineer-root",
        ["engineering", "timing", "--sha", candidate, "--request-id", "control-timing"],
    ):
        raise RuntimeError("baseline timing failed")
    output = root / "control-engineering.json"
    write(
        output,
        {
            "summary": "Fresh CPU control measured for harness initialization.",
            "findings": ["Host executed the baseline CPU program."],
            "limitations": ["Synthetic CPU wall time only; no GPU performance claim."],
            "attempt_shas": [candidate],
        },
    )
    if command(root, "engineer-root", ["engineering", "finish", "--analysis-file", str(output)]):
        raise RuntimeError("baseline finish failed")
    retire(root, "engineer-root")
    return {"control_engineering": "completed"}


def session(root):
    from autoresearch.state import WorkflowStore

    from coral.config import CoralConfig

    info = json.loads((root / "session.json").read_text())
    coral = Path(info["coral"])
    cfg = CoralConfig.from_dict(yaml.safe_load((coral / "config.yaml").read_text()))
    cfg.task_dir = TASK
    return info, WorkflowStore(coral, repo_path=Path(info["repo"])), cfg


def assign(root, role):
    info, store, cfg = session(root)
    assignments = store.reconcile(1, 1 if role.startswith("engineer") else 0)
    wanted = next(
        a
        for a in assignments
        if (
            a.agent_id.startswith("engineer")
            if role.startswith("engineer")
            else a.agent_id.startswith("research")
        )
    )
    workspace = root / "workspaces" / role
    workspace.parent.mkdir(exist_ok=True)
    sim.git(Path(info["repo"]), "worktree", "add", "--detach", str(workspace), "HEAD")
    # Runtime metadata is deliberately untracked, as in normal agent worktrees.
    exclude = Path(info["repo"]) / ".git/info/exclude"
    with exclude.open("a") as stream:
        stream.write("\n.coral_dir\n.coral_agent_id\n")
    (workspace / ".coral_dir").write_text(info["coral"])
    (workspace / ".coral_agent_id").write_text(wanted.agent_id)
    info["roles"][role] = {
        "agent_id": wanted.agent_id,
        "node_id": wanted.node_id,
        "workspace": str(workspace),
    }
    write(root / "session.json", info)
    return info["roles"][role]


def command(root, role, args):
    from autoresearch.staged_research import StagedResearch

    from coral.grader.daemon import process_pending_once
    from coral.grader.trusted_writes import (
        AgentBinding,
        TrustedWriteServer,
        TrustedWriteService,
        process_start_time,
        write_trusted_agent_registry,
    )

    info, store, cfg = session(root)
    identity = info["roles"][role]
    repo = Path(identity["workspace"])
    write_trusted_agent_registry(
        store.coral_dir,
        [
            AgentBinding(
                identity["agent_id"], os.getpid(), process_start_time(os.getpid()), str(repo), None
            )
        ],
    )
    from autoresearch.diagnostics import handle_diagnostic

    server = TrustedWriteServer(store.coral_dir, TrustedWriteService(
        store.coral_dir, cfg,
        diagnostic_handler=lambda payload, context: handle_diagnostic(
            payload, context, executor=task_cpu_diagnostic),
    ))
    stop = threading.Event()
    failures = []

    def worker():
        while not stop.wait(0.02):
            try:
                if identity["node_id"]:
                    StagedResearch(store, identity["agent_id"], identity["node_id"]).drain()
                process_pending_once(store.coral_dir)
            except Exception as exc:
                failures.append(repr(exc))
                return

    with seams(root):
        server.start()
        thread = threading.Thread(target=worker, daemon=True)
        thread.start()
        try:
            result = subprocess.run(
                [sys.executable, "-m", "autoresearch.cli", *args],
                cwd=repo,
                capture_output=True,
                text=True,
                timeout=60,
            )
            store.advance()
            sim.event(
                "fresh_cli",
                role=role,
                argv=args,
                returncode=result.returncode,
                stdout=result.stdout,
                stderr=result.stderr,
            )
            print(result.stdout, end="")
            print(result.stderr, end="", file=sys.stderr)
            if failures:
                raise RuntimeError(failures)
            return result.returncode
        finally:
            stop.set()
            thread.join(timeout=5)
            server.stop()


@contextmanager
def host_session(root):
    from coral.grader.trusted_writes import TrustedWriteServer, TrustedWriteService

    _, store, cfg = session(root)
    server = TrustedWriteServer(store.coral_dir, TrustedWriteService(store.coral_dir, cfg))
    with seams(root):
        server.start()
        try:
            yield
        finally:
            server.stop()


class InputsExported(BaseException):
    """Pause a prepared role before model output without charging a failure."""


def authored_runner(root, role, output):
    def runner(prompt, roots, schema, scratch):
        nonlocal output
        handoff = root / "handoffs" / role
        handoff.mkdir(parents=True, exist_ok=True)
        # Copy temporary inputs to persistent role-readable exports.
        copied = []
        for index, source in enumerate(roots):
            source = Path(source)
            if source.is_relative_to(Path(session(root)[0]["coral"]) / "public"):
                copied.append(str(source))
                continue
            target = handoff / f"input-{index}"
            if target.exists():
                shutil.rmtree(target) if target.is_dir() else target.unlink()
            if source.is_dir():
                shutil.copytree(source, target, symlinks=True)
            else:
                shutil.copy2(source, target)
            prompt = prompt.replace(str(source), str(target))
            copied.append(str(target))
        (handoff / "prompt.md").write_text(prompt)
        shutil.copy2(schema, handoff / "schema.json")
        write(handoff / "inputs.json", copied)
        if output is None:
            raise InputsExported("author output then rerun with --output")
        result = output.resolve()
        output = None  # Each fresh task requires its own authored response.
        return result

    return runner


def analyze(root, output):
    from autoresearch.lifecycle import run_worker

    info, store, _ = session(root)
    node = info["roles"]["researcher"]["node_id"]
    with host_session(root):
        try:
            return run_worker(
                str(store.coral_dir),
                runner=authored_runner(root, "analyzer", output),
                checkout_root=Path(info["repo"]),
                only_node=node,
            )
        except InputsExported:
            return {"status": "inputs_exported", "path": str(root / "handoffs/analyzer")}


def memory(root, output):
    from autoresearch.memory import MemoryContext, consolidate_memory

    _, store, _ = session(root)
    with host_session(root):
        try:
            result = consolidate_memory(
                if_due=True,
                context=MemoryContext(store.coral_dir),
                runner=authored_runner(root, "memory", output),
            )
        except InputsExported:
            return {"status": "inputs_exported", "path": str(root / "handoffs/memory")}
    return {"status": result.status}


def probe(root, scripts):
    """Use the real Analyzer task identity, budget, and canonical publication."""
    from autoresearch.diagnostic_sandbox import snapshot_files
    from autoresearch.diagnostics import create_task

    info, store, _ = session(root)
    node = info["roles"]["researcher"]["node_id"]
    if scripts is None or not scripts.is_dir() or not (scripts / "probe.py").is_file():
        raise ValueError("probe requires --scripts DIRECTORY containing probe.py")
    sha = store._load_unlocked()["nodes"][node]["analysis"]["research_sha"]
    with host_session(root):
        task = create_task(store.coral_dir, node, "research", 1, sha)
        with task.session():
            task.bind(os.getpid())
            snapshot_files(scripts, task.workspace / "experiments")
            inputs = task.workspace / "inputs"
            inputs.mkdir(exist_ok=True)
            shutil.copy2(root / "data.json", inputs / "data.json")
            shutil.copy2(root / "control.json", inputs / "control.json")
            shutil.copytree(
                store.notes_root / "nodes" / node,
                inputs / "node",
                symlinks=True,
                dirs_exist_ok=True,
            )

            return task.run(
                {
                    "request_id": "cpu-probe",
                    "argv": ["python", "/workspace/experiments/probe.py"],
                    "gpus": 1,
                    "timeout": 20,
                },
                os.getpid(),
                task_cpu_diagnostic,
            )


def retire(root, role):
    info, _, _ = session(root)
    workspace = Path(info["roles"][role]["workspace"])
    sim.git(Path(info["repo"]), "worktree", "remove", "--force", str(workspace))
    return {"retired": str(workspace), "exists": workspace.exists()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "phase",
        choices=["init", "assign", "command", "analysis", "memory", "retire", "control", "probe"],
    )
    parser.add_argument("root", type=Path)
    parser.add_argument("--role", default="researcher")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--scripts", type=Path)
    opts, args = parser.parse_known_args()
    root = opts.root.resolve()
    if opts.phase == "command":
        raise SystemExit(command(root, opts.role, args[1:] if args[:1] == ["--"] else args))
    if opts.phase == "init":
        value = initialize(root)
    elif opts.phase == "probe":
        value = probe(root, opts.scripts)
    elif opts.phase == "control":
        value = finish_control(root)
    elif opts.phase == "assign":
        value = assign(root, opts.role)
    elif opts.phase == "retire":
        value = retire(root, opts.role)
    elif opts.phase == "analysis":
        value = analyze(root, opts.output)
    else:
        value = memory(root, opts.output)
    print(json.dumps(value, indent=2, default=str))


if __name__ == "__main__":
    main()
