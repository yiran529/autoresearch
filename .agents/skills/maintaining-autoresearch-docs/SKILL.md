---
name: maintaining-autoresearch-docs
description: Use when changing AutoResearch requirements, design, behavior, seeds, evaluation, scheduling, role instructions, commands, artifacts or recovery, including shared CORAL changes affecting the task and project documentation maintenance.
---

# Maintaining AutoResearch Documentation

Maintain useful current explanations and traceable significant decisions as part
of delivering the user's objective. Start with [PROJECT](../../../docs/PROJECT.md)
and the relevant documents; paths below are relative to the repository root.
Follow [AGENTS](../../../AGENTS.md) for authority, autonomy and scope.

## Understand intent and reconcile the change

Use the latest explicit user requirement within applicable safety and permission
limits. Investigate relevant user messages, code, tests, saved contracts and Git
history; an implementation or an agent-authored design is evidence of a choice,
not proof the user requested it. Separate confirmed intent, reasonable inference
and unknowns. For ordinary ambiguity, investigate, adopt a bounded provisional
assumption and continue; disclose material assumptions, consequences and unresolved
questions together at delivery. Ask before scope expansion or an unresolved
high-risk action, not for every routine technical choice.

Choose the order of design, implementation, tests and documentation to suit the
work. Revise project Specs, Architecture and decisions autonomously when the
new requirement calls for it. Before delivery, reconcile all affected descriptions
and behavior contracts with the final diff. Do not silently lower a user requirement,
change a test's expected meaning or rewrite a gate to make existing behavior pass.
An intentional requirement change needs the user's actual authority and a visible
explanation. A stale test may be updated to the new requirement; it does not decide
what the requirement is.

Project design documents are mutable. Run-local frozen Specs, saved evaluation
Contracts, selected SHAs, original measurements and published Analysis versions
are historical evidence: changing the project design does not authorize rewriting
them. New contracts, migrations, deployments or reruns require their own applicable
authorization and compatibility treatment.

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
