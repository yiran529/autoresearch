---
name: using-superpowers
description: Use when starting work in this repository to choose relevant skills while respecting user intent, scope and autonomous delivery.
---

# Using Skills in This Repository

Follow [AGENTS](../../../AGENTS.md) and the latest user instruction. Use relevant
skills for their practical guidance; loading a skill does not add authorization
or replace the user's objective. Review [PROJECT](../../../docs/PROJECT.md) for
project intent and document ownership.

## Choose proportional guidance

Select skills by the actual task and consult their canonical sources. Announce
those being applied briefly. Shared repository skills live under `.agents/skills/`;
Claude entrypoints may link there. Framework-specific skills remain under
`.claude/skills/`. Avoid loading unrelated skills merely because a keyword matches.

- Understand the requirement, investigate context, choose a design, implement,
  verify and synchronize documentation within the authorized scope.
- Brainstorming and planning may be internal, in chat or written when useful.
  They do not require a fixed Spec/plan template, document-first sequence,
  isolated worktree or human approval at every stage. The
  [Spec agreement boundary](../maintaining-autoresearch-docs/SKILL.md#intent--spec--implementation)
  still applies: no fixed sequence does not waive user agreement for a new Spec
  or a material change. Reuse explicit authorization covering the same change.
- Scope expansion and unresolved high-risk effects still require a decision;
  use existing authorization and do not request it again for agreed work.
- Select verification by the actual change. A documentation edit needs source,
  link and consistency checks; a runtime behavior change needs relevant tests.
  Neither requires a new testing framework or costly simulation by default.

For AutoResearch document ownership and significant history use
[maintaining-autoresearch-docs](../maintaining-autoresearch-docs/SKILL.md).
For cross-file behavior use [maintaining-agent-contracts](../maintaining-agent-contracts/SKILL.md).
These skills hold the detailed maintenance rules. Do not weaken requirements or
historical scientific evidence to satisfy an implementation or a workflow.

## Delivery

Follow the user's target branch and commit instructions. After a coherent major
step and necessary verification, commit by default unless the user requests
otherwise. Preserve unrelated changes. A local commit does not authorize push,
publication, deployment or reruns. Report actual checks, material uncertainty and
remaining work; retain upstream human-review requirements when submitting a PR.

Harness reference files under `references/` describe tool usage, not an obligation
to spawn subagents, create worktrees or change models. Use only available tools
and delegation authorized by the task or applicable instructions.
