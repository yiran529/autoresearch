"""Offline, freshly executed fixtures for the optional model lifecycle harness."""

# ruff: noqa: S101
import json
from pathlib import Path

import fresh_cpu_workflow as harness
import yaml


def test_fresh_cpu_lifecycle(tmp_path):
    root = tmp_path / "fresh"
    harness.initialize(root)
    harness.finish_control(root)
    assignment = harness.assign(root, "researcher")
    node = assignment["node_id"]
    work = Path(assignment["workspace"])
    info, store, _ = harness.session(root)
    state = store._load_unlocked()
    mode = state["nodes"][node]["research"]["research_mode"]

    def request(action, body, identity=None):
        source = root / f"{identity or action}.json"
        harness.write(source, body)
        assert (
            harness.command(
                root,
                "researcher",
                [
                    "research",
                    action,
                    "--node",
                    node,
                    "--file",
                    str(source),
                    "--request-id",
                    identity or action,
                ],
            )
            == 0
        )

    request(
        "register",
        dict(
            parent_node="N000",
            problem_ref="N000:Q1" if mode == "REFINE" else None,
            question="Does changing the gradient step affect fixed-budget error?",
            rationale="Fresh matched numerical observations.",
            approach="Change only the gradient step.",
            checks=["Compare original CPU measurements and publish the executed scripts."],
        ),
    )
    record_path = store.notes_root / f"nodes/{node}/research.json"
    record = json.loads(record_path.read_text())
    assert record["version"] == 5
    declaration = yaml.safe_load((work / "submission.yaml").read_text())
    declaration.update(
        node_id=node,
        node_type="research",
        base_commit=record["origin"]["base_commit"],
        analysis_refs=record["origin"]["analysis_refs"],
        change_summary="CPU test fixture",
        timing={"period_steps": 200, "requested_steps": 400},
    )
    (work / "submission.yaml").write_text(yaml.safe_dump(declaration))
    candidate = work / "cpu_candidate.py"
    candidate.write_text(candidate.read_text().replace("0.05*", "0.1*"))
    harness.sim.git(work, "add", "submission.yaml", "cpu_candidate.py")
    harness.sim.git(work, "commit", "-m", "Fresh deterministic test candidate")
    sha = harness.sim.git(work, "rev-parse", "HEAD")
    request("train", {"iteration": 1, "sha": sha})
    request("timing", {"iteration": 1, "sha": sha})
    scripts = work / "probe"
    scripts.mkdir()
    (scripts / "probe.py").write_text(
        "from pathlib import Path\nPath('results/probe.txt').write_text(str(sum(i*i for i in range(17))))\n"
    )
    request(
        "diagnostic",
        {
            "iteration": 1,
            "scripts_dir": str(scripts),
            "argv": ["python", "/workspace/experiments/probe.py"],
            "timeout": 5,
        },
    )
    request("finish", {"selected_iteration": 1, "reason": "Measured fixture is complete."})
    harness.retire(root, "researcher")
    assert not work.exists()
    public = store.coral_dir / "public"
    outputs = public / f"notes/nodes/{node}/executions"
    assert list(outputs.rglob("cpu_measurement.json"))
    assert any(p.read_text() == "1496" for p in outputs.rglob("probe.txt"))
    analyzer_scripts = root / "analyzer-scripts"
    analyzer_scripts.mkdir()
    (analyzer_scripts / "probe.py").write_text(
        "from pathlib import Path\nimport json\nd=json.loads(Path('inputs/data.json').read_text())\nPath('results/count.json').write_text(json.dumps({'count':len(d)}))\n"
    )
    probe = harness.probe(root, analyzer_scripts)
    assert probe["status"] == "completed"
    assert probe["record_ref"].endswith("/execution.json")
    published_probe = json.loads((public / probe["record_ref"]).read_text())
    assert published_probe["source_role"] == "analyzer"
    assert list((public / probe["record_ref"]).parent.rglob("count.json"))
    assert harness.analyze(root, None)["status"] == "inputs_exported"
    inputs = json.loads((root / "handoffs/analyzer/inputs.json").read_text())
    assert str(public) in inputs
    assert store._load_unlocked()["nodes"][node]["analysis"]["failures"] == 0
    analysis = root / "authored-analysis.json"
    harness.write(
        analysis,
        dict(
            assessment=dict(
                answer=["CPU fixtures executed; no scientific claim."],
                mechanism_verdict="inconclusive",
                practical_verdict="inconclusive",
            ),
            findings=[
                dict(
                    text="Published measurements survive producer retirement.",
                    evidence_refs=[
                        f"notes/nodes/{node}/executions/train/outputs/quality/llama130m_muon/cpu_measurement.json"
                    ],
                )
            ],
            open_questions=[
                dict(question="Does numerical precision matter?", test="Compare paired errors.")
            ],
        ),
    )
    result = harness.analyze(root, analysis)
    assert not result["errors"], result
    assert (store.notes_root / f"nodes/{node}/analysis.json").is_file()
    engineer = harness.assign(root, "engineer")
    assert harness.command(root, "engineer", ["engineering", "claim", node]) == 0
    ew = Path(engineer["workspace"])
    anchor = harness.sim.git(ew, "rev-parse", "HEAD")
    declaration = yaml.safe_load((ew / "submission.yaml").read_text())
    declaration.update(mode="engineering", quality_anchor=anchor, base_commit=anchor)
    (ew / "submission.yaml").write_text(yaml.safe_dump(declaration))
    harness.sim.git(ew, "add", "submission.yaml")
    harness.sim.git(ew, "commit", "-m", "Fresh CPU engineering fixture")
    esha = harness.sim.git(ew, "rev-parse", "HEAD")
    scripts = ew / "cpu-probe"
    scripts.mkdir()
    (scripts / "probe.py").write_text(
        "from pathlib import Path\nPath('results/engineer.txt').write_text('executed')\n"
    )
    assert harness.command(root, "engineer", [
        "diagnostic", "run", "--scripts-dir", str(scripts),
        "--request-id", "cpu-check", "--gpus", "1", "--timeout", "30",
        "--", harness.sys.executable, "experiments/probe.py",
    ]) == 0
    diagnostic = list(outputs.glob("engineer-*/execution.json"))
    assert len(diagnostic) == 1
    assert json.loads(diagnostic[0].read_text())["status"] == "completed"
    assert list(diagnostic[0].parent.rglob("engineer.txt"))[0].read_text() == "executed"
    assert (
        harness.command(
            root, "engineer", ["engineering", "timing", "--sha", esha, "--request-id", "measure"]
        )
        == 0
    )
    summary = root / "authored-engineering.json"
    harness.write(
        summary,
        dict(
            summary="Measured CPU fixture.",
            findings=["Actual Python subprocess executed."],
            limitations=["No GPU or scientific validation."],
            attempt_shas=[esha],
        ),
    )
    assert (
        harness.command(
            root, "engineer", ["engineering", "finish", "--analysis-file", str(summary)]
        )
        == 0
    )
    authored_memory = root / "authored-memory.json"
    harness.write(
        authored_memory,
        {
            key: "# CPU fixture\n\nFresh measurements are synthetic; do not infer GPU performance.\n"
            for key in ["research_summary", "engineering_summary", "wisdom"]
        },
    )
    assert harness.memory(root, None)["status"] == "inputs_exported"
    assert harness.memory(root, authored_memory)["status"] == "inputs_exported"
    task_inputs = json.loads((root / "handoffs/memory/input-2").read_text())
    assert task_inputs["trigger_node"] == node
    assert f"nodes/{node}/analysis.json" in task_inputs["required_refs"]
    harness.write(authored_memory, {
        key: "# Successor-ready CPU fixture\n\nN001 measurements remain CPU-only.\n"
        for key in ["research_summary", "engineering_summary", "wisdom"]
    })
    assert harness.memory(root, authored_memory)["status"] == "published"
    assert harness.memory(root, None)["status"] == "not_due"
    memory_state = json.loads((store.coral_dir / "private/memory_state.json").read_text())
    assert memory_state["nodes"][node]["status"] == "completed"
    for row in (outputs).glob('*/execution.json'):
        entry = json.loads(row.read_text())
        assert entry['node_id'] == node
        assert (row.parent / 'outputs').is_dir()
    assert list(outputs.glob('engineering-*/execution.json'))
    assert (store.notes_root / f'nodes/{node}/engineering.json').is_file()
    assert not (store.notes_root / f'nodes/{node}/handover.json').exists()
    assert not (store.notes_root / f'nodes/{node}/spec.md').exists()
    assert not (public / 'eval_logs' / esha).exists()
    harness.retire(root, 'engineer')
    assert not ew.exists()
    successor = harness.assign(root, "successor")
    assert successor["node_id"] != node

    mode = store._load_unlocked()["nodes"][successor["node_id"]]["research"]["research_mode"]
    origin = root / "successor-origin.json"
    harness.write(
        origin,
        dict(
            parent_node=node,
            problem_ref=f"{node}:Q1" if mode == "REFINE" else None,
            question="How does arithmetic precision alter the observed CPU errors?",
            rationale="Consume published Analysis and Memory after producer retirement.",
            approach="Use matched original observations and compare arithmetic precision.",
            checks=["Retain direct error measurements."],
        ),
    )
    assert (
        harness.command(
            root,
            "successor",
            ["research", "register", "--node", successor["node_id"], "--file", str(origin)],
        )
        == 0
    )
    assert (
        json.loads(
            (store.notes_root / "nodes" / successor["node_id"] / "research.json").read_text()
        )["version"]
        == 5
    )
