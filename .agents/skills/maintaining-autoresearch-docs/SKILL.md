---
name: maintaining-autoresearch-docs
description: Use when changing AutoResearch requirements, design, behavior, seeds, evaluation, scheduling, role instructions, commands, artifacts or recovery, including shared CORAL changes affecting the task and project documentation maintenance.
---

# Maintaining AutoResearch Documentation

Keep current explanations and significant decision history aligned with the
user's objective. Start with [PROJECT](../../../docs/PROJECT.md) and the affected
documents. Paths below are relative to the repository root.

## Intent → Spec → Implementation

[AGENTS](../../../AGENTS.md) defines the project-wide principles.

- **Intent belongs to the user.** Ground it in user statements or faithful
  synthesis of actual requirements; latest explicit intent takes precedence.
  Do not invent Intent or present inference as confirmation. Implementation and
  agent-authored designs do not establish user intent or agreement.
- **Spec is agent-drafted and user-confirmed.** Record agreed behavior,
  constraints and acceptance criteria in a conversation or existing document;
  no separate file is required. New Specs and material changes require user
  agreement before taking effect; existing authorization for the same change
  suffices. Meaning-preserving refinements are autonomous. Technical choices
  are implementation decisions unless the user made them requirements.
- **Implementation is autonomous within the agreement.** Choose design, code,
  refactoring, tests and docs within authorized scope and effective Intent/Spec.
  Do not lower requirements, change acceptance criteria, relax tests or conceal
  deviations to accommodate code. Correct stale tests to authorized requirements.
- **Consistency is continuous and behavioral.** No fixed sequence is required.
  Verify that Spec expresses Intent and implementation satisfies Spec through
  appropriate tests, actual execution and necessary counterexamples. Resolve
  discrepancies according to user intent and the agreement boundary above,
  rather than aligning documents and tests around a wrong implementation.

For unclear requirements, investigate history and mark unresolved assumptions as
provisional. Continue only authorized, low-risk, reversible work; do not replace
confirmed Spec or claim unresolved requirements are fulfilled. Report material
assumptions and consequences together at delivery. Resolve authorization and
high-risk decisions before dependent actions; assumptions authorize no scope
expansion or deployment.

## Give each topic one primary home

| Concern | Maintained document under `docs/` |
| --- | --- |
| Goals, durable intent, design preferences, non-goals, entry map | `PROJECT.md` |
| System structure, Seed support, responsibilities, handoffs, admission/scheduling | `greedylore-autoresearch-architecture.md` |
| Root preparation, research phases, evaluation tasks/gates/budgets, Engineering, compatibility | `greedylore-autoresearch-workflow.md` |
| Run layout, provenance, records, Analysis, evidence, retention/cleanup | `greedylore-autoresearch-artifacts.md` |
| Authentication, acceptance/wait/recovery, sandboxes, resources, scratch | `greedylore-runtime-reliability-design-20261029.md` |
| Executed validation worth retaining, with version and limits | `greedylore-runtime-reliability-validation-20261029.md` |
| Important requirements, decisions, alternatives and their evolution | `changes/` |

Keep current behavior and boundaries in the owning document; exact commands and
schemas belong in task references, generators and validators. Link instead of
duplicating. Use historical archives as evidence, not current specifications.

Check the diff, implementation and saved-contract compatibility against this map.
Update affected documents in the same change.

## Retain significant history without ceremony

Add or update a small topical entry in `docs/changes/` only for:

- Lasting goal or non-goal changes.
- Consequential architecture, role or evaluation decisions.
- Compatibility boundaries or important reversals.

Skip ordinary fixes, wording changes and routine checks.

Record the requirement, decision, reason and consequences; include alternatives
when useful. Link current docs and locatable evidence: commit plus path, retained
record, or user message with session ID, timestamp and a short excerpt. Prefer
portable repository references; make local session evidence understandable without
private logs. Label reconstruction, inference and missing user evidence; exclude
raw transcripts and secrets. Never invent approval or rewrite earlier intent.
For superseded decisions, keep the original reason, append the replacement and
update the index.

Preserve saved Run Contracts, frozen Node Specs, selected SHAs, original
measurements and published Analysis versions. Do not rewrite these records or
their interpretation to match a new project design.

## Completion check

- Check the final diff against document ownership.
- Follow affected links, anchors and code paths; trace consumers after renames
  or deletions. Preserve referenced paths when callers are outside scope.
- Resolve contradictory current rules; keep AGENTS and CLAUDE consistent.
- Verify historical sources when changing attribution.
- Run `git diff --check` and proportional checks; report actual results,
  unverified behavior, material assumptions and limitations.

Use [contract maintenance](../maintaining-agent-contracts/SKILL.md) for cross-file
rules and generated instructions. Documentation-only work needs source, link and
consistency checks. Use [workflow testing](../testing-agent-workflows/SKILL.md)
when actual agent execution is needed, within authorization and resource limits.

Distinguish source changes from deployment and CPU/synthetic checks from
scientific GPU results. Do not present historical test counts as fresh runs.
Migrations, deployments and reruns retain their authorization and compatibility
boundaries.
