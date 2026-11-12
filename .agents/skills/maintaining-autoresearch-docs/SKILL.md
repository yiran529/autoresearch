---
name: maintaining-autoresearch-docs
description: Use when changing AutoResearch requirements, design, behavior, seeds, evaluation, scheduling, role instructions, commands, artifacts or recovery, including shared CORAL changes affecting the task and project documentation maintenance.
---

# Maintaining AutoResearch Documentation

Keep current explanations and significant decision history aligned with the
user's objective. Start with [PROJECT](../../../docs/PROJECT.md) and the affected
documents. Paths below are relative to the repository root.

## Intent → Spec → Implementation

[AGENTS](../../../AGENTS.md) defines the project-wide principles. This section
applies them when maintaining requirements, specifications and implementation.

- **Intent belongs to the user.** Use explicit statements or faithful synthesis
  of actual requirements; latest explicit intent takes precedence. Investigate
  relevant history and distinguish confirmed intent, inference and unknowns.
  Do not invent or change Intent, or present inference as confirmation.
- **Spec is agent-drafted and user-confirmed.** It records agreed behavior,
  constraints and acceptance criteria, in a conversation or existing document;
  no separate file is required. Meaning-preserving refinements are autonomous.
  New Specs and material changes require user agreement before taking effect;
  explicit authorization covering the same change is sufficient. Internal
  technical choices are not Spec unless the user made them requirements. Code,
  passing tests and agent-authored documents alone do not prove user confirmation.
- **Implementation is autonomous within the agreement.** Choose design, code,
  refactoring, tests and docs within authorized scope and effective Intent/Spec.
  Never lower requirements, change acceptance criteria, relax tests or conceal
  deviations to accommodate code. Correct stale tests to authorized requirements.
- **Consistency is continuous and behavioral.** No fixed development sequence is
  required. Check that Spec expresses Intent and implementation satisfies Spec,
  using appropriate tests, actual execution and necessary counterexamples. Resolve
  discrepancies in design, Spec, code or tests according to user intent and the
  agreement boundary above; do not make them agree around a wrong implementation.

For unclear requirements, investigate history first. Mark reasonable assumptions
as provisional; authorized low-risk, reversible development may continue without
replacing confirmed Spec or implying completed delivery. Present material
assumptions and consequences together for user review at delivery. This grants no
scope expansion or deployment; resolve authorization and high-risk decisions
before dependent actions.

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

Use maintained documents for current behavior and consequential boundaries;
exact commands and schemas belong in task references, generators and validators.
Give brief context
and links elsewhere. Historical archives provide evidence, not competing current
specifications.

Check the actual diff, implementation and saved-contract compatibility against
this map. One change may affect several documents. Update affected sections in
the same change; if existing descriptions remain accurate, give a concrete
no-impact reason rather than manufacturing edits. Unrelated work needs no
AutoResearch documentation changes.

## Retain significant history without ceremony

Record lasting goal changes, consequential architecture/role/evaluation choices,
compatibility boundaries and important reversals in a small topical Changes entry.
Ordinary fixes, wording and routine checks need only Git and current documentation.

Explain the requirement, decision, reason and consequences; include a rejected
alternative when it explains the choice. Link current documentation and locatable
evidence: commit plus path, retained record, or user message with session ID,
date/time and a short relevant excerpt. Line numbers are secondary hints. Prefer
portable repository references and include enough context to understand local
session evidence without private logs. Mark reconstructed history, inference and
missing user evidence explicitly; do not publish raw transcripts or secrets.
When a decision is superseded, retain its original reason, append the replacement
and update the index. Never invent approval or rewrite earlier intent to match
the latest design.

## Completion check

Check the final diff against the map, follow affected links, anchors and code
paths, and look for contradictions. Trace consumers after renames/deletions;
preserve referenced paths when callers are outside scope. Verify historical
sources when changing their attribution. Keep AGENTS and CLAUDE consistent.
Use [contract maintenance](../maintaining-agent-contracts/SKILL.md) for cross-file
rules and generated instructions.

Run `git diff --check` and checks proportional to the change. Documentation-only
work needs source, link and consistency checks, not training or a new validation
framework. Use [workflow testing](../testing-agent-workflows/SKILL.md) when actual
agent execution is needed, within its authorization/resource boundaries. Report
actual checks, unverified behavior, material assumptions and limitations.

Keep saved Run Contracts, frozen Node Specs, selected SHAs, original measurements
and published Analysis versions under their original interpretation. Project
changes do not authorize rewriting them. Distinguish source changes, deployment,
CPU/synthetic checks and scientific GPU results; never refresh historical test
counts as if rerun today. Migrations, deployments and reruns retain their own
authorization and compatibility boundaries.
