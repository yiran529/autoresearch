"""Deterministically rebuild Node evaluation summaries from formal records."""

from __future__ import annotations

import json
import subprocess
from collections.abc import Iterable
from pathlib import Path
from typing import Any
from urllib.parse import quote

import yaml

from coral.types import Attempt

from .research import comparable_status


class EvaluationConsistencyError(ValueError):
    pass


def _display(value: Any) -> str:
    if value is None or value == "":
        return "—"
    if isinstance(value, bool):
        return "yes" if value else "no"
    return str(value)


def _submission_identity(attempt: Attempt) -> str:
    # Canonical submission metadata survives retirement of the producer Worktree.
    if attempt.metadata.get("submission_hash"):
        mode, node_id = attempt.metadata.get("mode"), attempt.metadata.get("node_id")
        if isinstance(mode, str) and isinstance(node_id, str):
            return f"{mode}:{node_id}"
    worktree = attempt.metadata.get("source_worktree")
    if not isinstance(worktree, str):
        return "—"
    try:
        result = subprocess.run(
            ["git", "show", f"{attempt.commit_hash}:submission.yaml"],
            cwd=worktree,
            capture_output=True,
            text=True,
        )
    except OSError:
        return "—"
    if result.returncode != 0:
        return "—"
    try:
        declaration = yaml.safe_load(result.stdout)
    except yaml.YAMLError:
        return "—"
    if not isinstance(declaration, dict):
        return "—"
    mode = declaration.get("mode")
    node_id = declaration.get("node_id")
    if not isinstance(mode, str) or not isinstance(node_id, str):
        return "—"
    return f"{mode}:{node_id}"


def _result_links(log_root: Path, attempt: Attempt) -> str:
    """Small reading view; the Attempt retains the complete evidence inventory."""
    public = log_root.parent
    references = [f"attempts/{attempt.commit_hash}.json"]
    for run in attempt.metadata.get("grader_runs", []):
        run_id = run.get("run_id")
        if isinstance(run_id, str):
            reference = run.get("execution_record") or run.get("log_dir")
            candidate = public / reference if isinstance(reference, str) else log_root / attempt.commit_hash / run_id
            if candidate.exists() and candidate.resolve().is_relative_to(public.resolve()):
                references.append(candidate.relative_to(public).as_posix())
    return "; ".join(
        f"[{reference}](../../../{quote(reference, safe='/')})"
        for reference in dict.fromkeys(references) if (public / reference).exists()
    ) or "—"


def refresh_node_evaluation(
    node_id: str,
    attempts: Iterable[Attempt],
    log_root: str | Path,
    *,
    coral_dir: str | Path | None = None,
) -> str:
    """Return canonical Markdown; the caller publishes it as evaluation.md."""
    selected = [attempt for attempt in attempts if attempt.metadata.get("node_id") == node_id]
    research = [attempt for attempt in selected
                if attempt.metadata.get("mode") == "research"
                and attempt.budget_class in {"real", "grader_error"}]
    anchor = None
    root = Path(log_root)
    if coral_dir is None:
        coral_dir = next((parent for parent in root.parents
                          if (parent / "private/autoresearch_state.json").is_file()), None)
    frozen_sha = None
    if coral_dir is not None:
        state_path = Path(coral_dir) / "private/autoresearch_state.json"
        if state_path.exists():
            state = json.loads(state_path.read_text())
            frozen_sha = state.get("nodes", {}).get(node_id, {}).get("research", {}).get("selected_sha")
    if frozen_sha and research:
        from .research import frozen_research_attempt

        try:
            anchor = frozen_research_attempt(Path(coral_dir), node_id, research).commit_hash
        except ValueError as exc:
            raise EvaluationConsistencyError(str(exc)) from exc
    ordered = sorted(selected, key=lambda item: (item.timestamp, item.commit_hash))
    lines = [
        f"# Evaluation {node_id}",
        "",
        "| mode | commit | submission | status | score | contract | comparable | run IDs | evidence |",
        "| --- | --- | --- | --- | ---: | --- | --- | --- | --- |",
    ]
    if len(research) > 1 or frozen_sha:
        selection = f"Selected Research SHA: `{anchor}`" if anchor else "Selected Research SHA: pending Research finish."
        lines[2:2] = [selection, ""]
    rendered = 0
    for attempt in ordered:
        mode = attempt.metadata.get("mode")
        if mode not in {"research", "engineering"}:
            continue
        runs = attempt.metadata.get("grader_runs", [])
        run_summaries = []
        for run in runs:
            run_id = run.get("run_id")
            if not run_id:
                continue
            status = _display(run.get("status"))
            failure = run.get("failure_class")
            suffix = f"/{failure}" if failure else ""
            run_summaries.append(f"{run_id}:{status}{suffix}")
        run_ids = ", ".join(run_summaries) or "—"
        evidence = _result_links(root, attempt)
        comparable = comparable_status(attempt.metadata.get("comparability", attempt.metadata.get("comparable")))
        lines.append(
            "| "
            + " | ".join(
                (
                    mode,
                    attempt.commit_hash,
                    _submission_identity(attempt),
                    attempt.status,
                    _display(attempt.score),
                    _display(attempt.metadata.get("contract_hash")),
                    _display(comparable),
                    run_ids,
                    evidence,
                )
            )
            + " |"
        )
        rendered += 1
    if rendered == 0:
        lines.extend(("", "No formal evaluations recorded."))
    utilities = [(a.commit_hash, a.metadata["utility"]) for a in ordered
                 if isinstance(a.metadata.get("utility"), dict) and a.metadata["utility"].get("advisory_only") is not False]
    if utilities:
        lines.extend(("", "Advisory utility (optional; never a selection or exploration gate):", "",
                      "| commit | U | S | worst loss increase | reference | quality source | unavailable reason |",
                      "| --- | ---: | ---: | ---: | --- | --- | --- |"))
        for sha, value in utilities:
            ref = value.get("reference") or {}
            fields = (sha, value.get("value"), value.get("speedup"), value.get("loss_penalty"),
                      ref.get("commit_hash"), value.get("quality_source"), value.get("reason"))
            lines.append("| " + " | ".join(_display(item) for item in fields) + " |")
    official = [a for a in ordered if isinstance(a.metadata.get('utility'), dict)
                and a.metadata['utility'].get('advisory_only') is False]
    if official:
        lines.extend(('', 'Root-normalized Research utility', '',
                      '| commit | eligible | U | log U | loss term | bytes term | timing term | N000 Research | quality source | eligibility reasons |',
                      '| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |'))
        for attempt in official:
            value = attempt.metadata['utility']
            terms = value.get('log_terms', {})
            reference = value.get('reference') or {}
            fields = (attempt.commit_hash, value.get('eligible'), value.get('value'), value.get('log_value'),
                      terms.get('quality'), terms.get('communication'), terms.get('timing'),
                      reference.get('commit_hash'), value.get('quality_source'),
                      ', '.join(value.get('reasons', [])))
            lines.append('| ' + ' | '.join(_display(item) for item in fields) + ' |')
        checks = [(a.commit_hash, check) for a in official
                  for check in (a.metadata.get('communication') or {}).get('checks', [])]
        if checks:
            lines.extend(('', 'Modeled training bytes through the first scheduled validation hit', '',
                          '| commit | workload | target loss | hit step | candidate bytes | Root hit step | Root bytes | bytes ratio | passed | reason |',
                          '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |'))
            for sha, check in checks:
                hit = check.get('candidate_hit') or {}
                root_hit = check.get('root_hit') or {}
                ratios = check.get('ratios') or [None]
                fields = (sha, check['workload'], check.get('target_loss'), hit.get('step'), hit.get('modeled_bytes'),
                          root_hit.get('step'), root_hit.get('modeled_bytes'), ratios[0], check.get('passed'),
                          check.get('reason'))
                lines.append('| ' + ' | '.join(_display(item) for item in fields) + ' |')
    lines.extend(("", "Evidence labels are relative to the public state directory; links resolve from this Node. "
                  "Open the Attempt JSON for the complete evidence inventory and the run directory for raw results. "
                  "Analysis JSON records preserve their frozen evidence manifests."))
    return "\n".join(lines) + "\n"
