---
name: maintaining-agent-contracts
description: Use when agent-facing behavior spans role prompts, command references, runtime instructions or validators, and ownership, intent or consistency is unclear.
---

# Maintaining Agent Contracts

Give each rule an authoritative home and propagate it through references or
generation. Follow [AGENTS](../../../AGENTS.md) and
[Intent → Spec → Implementation](../maintaining-autoresearch-docs/SKILL.md#intent--spec--implementation)
for user authority, Spec agreement, provisional assumptions and consistency.
Authority identifies where a rule lives;
it does not make an older rule override the latest user requirement.

## Locate the authority

Identify the target repository and delivery branch, development checkout and
deployed source. Track modified, committed, integrated and deployed states
separately. Complete delivery within existing authorization; a temporary worktree
does not itself establish integration or authorize deployment.

| Concern | Authoritative home |
| --- | --- |
| Project goal and preferences | Latest user intent, reflected in PROJECT and significant Changes |
| Runtime shared research objective | Shared objective source, with current user-authorized wording |
| Operations and arguments | Command reference and implementation defining the interface |
| Environment and execution constraints | Runtime guidance and enforcement |
| Assignment ownership and state transitions | Lifecycle rules and enforcing implementation |
| Accepted data and artifact formats | Schemas and validators |
| Historical scientific behavior | Saved Run Contract, fixed code and original evidence |

Follow the repository's actual layout. Link existing command references from
roles and runtime guidance rather than copying operations into every prompt.

## Reconcile and propagate the change

- Design, implementation, tests and authoritative descriptions may evolve in
  the order that best resolves the task. No fixed document-first sequence or
  per-step approval is required. Resolve conflicts at their source before delivery.
- Apply the linked Spec agreement boundary when revising project contracts;
  internal technical choices remain autonomous. Retain significant reasons in
  Changes. Do not weaken user intent through a permissive
  schema, missing validator, relaxed test or an unannounced editorial change.
- Trace roles, references, templates, generated instructions, installed copies
  and existing workspaces. Update generators rather than only rendered files.
  Do not edit unrelated deployed copies without authorization.
- Verify file synchronization separately from process reload. An updated source
  does not prove a running process or resumed agent uses it. Use the
  [live-run skill](../updating-live-runs/SKILL.md) for authorized updates.
- Explain new behavior and compatibility in the current document that owns the
  topic; keep prior reasons in history rather than duplicating old protocols
  throughout current instructions. Preserve saved scientific identities.
- Verify observable behavior with relevant tests, execution and necessary
  counterexamples; textual agreement alone is insufficient for a behavior claim.
  Follow the user's branch, stage and commit
  instructions; preserve unrelated working-tree changes.

## Handoff

State authoritative sources changed, affected consumers, actual verification,
material assumptions and commit/integration/deployment status. Distinguish
repository changes, deployment adaptations and temporary operator tools. Claims
about agent behavior require observable execution evidence, not just a text review.
