---
name: maintaining-autoresearch-docs
description: Use when changing AutoResearch requirements, design, behavior, seeds, evaluation, scheduling, role instructions, commands, artifacts or recovery, including shared CORAL changes affecting the task and project documentation maintenance.
---

# Maintaining AutoResearch Documentation

Maintain useful current explanations and traceable significant decisions as part
of delivering the user's objective. Start with [PROJECT](../../../docs/PROJECT.md)
and the relevant documents; paths below are relative to the repository root.
Follow [AGENTS](../../../AGENTS.md) for authority, autonomy and scope.

## Intent → Spec → Implementation

The user has final authority over Intent and Spec. The agent owns implementation
choices and maintains the alignment between all three. These are responsibilities,
not a mandatory development sequence or a requirement for a new Spec file.

**Intent — grounded in the user.** Use explicit user statements or a faithful,
evidence-based synthesis of actual requirements. Investigate relevant messages,
history and records; do not invent or change Intent, or present inference as
confirmed intent. Latest explicit user intent takes precedence over older design
and implementation, within applicable safety and permission limits.

**Spec — agent-drafted, user-confirmed.** Spec means the agreed observable behavior,
constraints and acceptance criteria, whether recorded in a conversation or an
existing document. A technical detail is part of Spec only when the user made it
a requirement; not every Architecture edit or refactor changes Spec. The agent
may draft, clarify and propose revisions. Meaning-preserving refinements need no
new approval. New Specs and material changes to confirmed behavior, constraints
or acceptance criteria require user agreement before becoming effective.
An explicit user instruction or approval covering that same change is sufficient;
do not ask for the same agreement twice. A broad goal or a generic request to fix
a bug does not itself approve unrelated changes to accepted behavior. Identify
which requirements actually have user confirmation; file existence, passing tests
and agent-authored descriptions alone do not establish it.

For unclear requirements, first investigate relevant history. Label reasonable
assumptions as provisional and distinguish them from confirmed Spec. Low-risk,
reversible development within authorization may continue; this does not make a
proposal effective, override confirmed requirements, authorize deployment or expand
scope. Present material assumptions and consequences together at delivery for
user review. A decision needed for authorization or a high-risk action must be
resolved before that dependent action.

**Implementation — agent-owned within the agreement.** Choose technical design,
code, refactoring, tests and documentation autonomously within authorized scope,
unless the user explicitly constrained a choice through Intent or Spec. Follow
the effective agreement; do not lower requirements, change acceptance criteria,
relax tests or conceal deviations to accommodate existing code. A stale test may
be corrected to an authorized requirement; tests do not define user intent by
merely passing. Mark exploration and proposed behavior as such rather than
reporting an unconfirmed result as completed delivery of the agreed requirement.

**Consistency — continuous and behavioral.** Exploration, trial and iteration are
allowed without a fixed Intent → Spec → Implementation order. Check whether Spec
faithfully expresses Intent and implementation actually satisfies Spec, including
relevant role prompts, command interfaces, generators, schemas and validators.
Use tests, actual execution and necessary counterexamples appropriate to the
changed behavior, rather than only making documents agree. Documentation-only
changes need source/link/consistency checks, not GPU training; if needed execution
is unavailable, report the unverified behavior and limits. When a mismatch appears,
use user intent to determine whether Spec, design, code or tests need correction;
apply the Spec agreement boundary above. Do not align them around a wrong
implementation. Retain significant reasons in Changes and reconcile the final
diff before delivery.

Project design documents may evolve. Run-local frozen Specs, saved evaluation
Contracts, selected SHAs, original measurements and published Analysis versions
remain historical evidence: a new project agreement does not authorize rewriting
them. Migrations, deployments and reruns retain their own authorization and
compatibility boundaries.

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

Current documents explain the present system, its purpose and consequential
boundaries. Exact commands/schemas belong in existing task references, generators
and validators. Other documents give brief context and links rather than copying
the primary explanation. Historical cases, prompt reviews and validation archives
remain evidence, not competing current specifications.

Inspect the implementation and saved-contract compatibility for every affected
area. New Seed support may affect structure, preparation, provenance and result
interpretation together. An internal refactor can leave all descriptions accurate:
state the concrete no-impact reason at delivery; do not manufacture documentation
edits. Unrelated framework or website work needs no AutoResearch edits.

## Retain significant history without ceremony

Add or update a small topical entry in `docs/changes/` for a lasting goal or
non-goal change, consequential architecture/role/evaluation decision, compatibility
boundary, or reversal that a future maintainer needs to understand. Ordinary bug
fixes, wording, small implementation details and routine tests need no entry;
Git and current documentation suffice. No mandatory ADR numbering, templates,
separate Spec or plan per task, or per-item human sign-off.

Give the entry enough context to recover the requirement, decision, reason and
consequences, including a rejected alternative when it explains the choice. Link
the current authoritative document and identifiable evidence: commit plus path,
user-message date/session and a short relevant excerpt, or a retained record.
Label reconstructed history, provisional assumptions and unknowns explicitly.
Preserve the original reason when a decision is superseded; append the changed
requirement and replacement, and update the index. Do not rewrite earlier intent
as if the latest design had always existed or invent missing user approval.

Prefer portable repository references. For local session evidence, record the
session ID, message date/time and a locating excerpt; line numbers are secondary
hints. Retain a concise relevant excerpt and its interpretation in the entry so
others can understand it without private logs. Do not publish raw transcripts,
credentials or unrelated private material. If only a commit or agent summary is
available, say that direct user evidence is missing.

## Completion check

Check the final diff against the ownership map, follow changed relative links
and code paths, and search affected guidance for contradictory old rules. Verify
historical commits/paths and the attribution of important quotations. After a
rename/deletion, check callers including documentation subdirectories; preserve
referenced paths when callers are outside scope. Keep AGENTS and CLAUDE consistent,
with core principles there and detailed maintenance rules here.

Run `git diff --check` and checks appropriate to the actual change. Documentation
work needs link, consistency and source checks; it does not justify expensive
training or a new validation framework. Use [contract maintenance](../maintaining-agent-contracts/SKILL.md)
for cross-file instructions and [workflow testing](../testing-agent-workflows/SKILL.md)
when actual agent execution is needed. Report what changed, actual verification,
material assumptions and remaining limits. Distinguish repository, deployment,
CPU/synthetic checks and scientific GPU results; never refresh historical test
counts as if rerun today. Source edits alone do not deploy an active Run.
