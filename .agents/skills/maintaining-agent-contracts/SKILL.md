---
name: maintaining-agent-contracts
description: Use when agent-facing behavior spans role prompts, command references, runtime instructions or validators, and ownership, intent or consistency is unclear.
---

# Maintaining Agent Contracts

Give each rule an authoritative home and propagate it through references or
generation. Apply [AGENTS](../../../AGENTS.md) and the
[agreement boundaries](../maintaining-autoresearch-docs/SKILL.md#intent--spec--implementation);
this skill covers how rules reach their consumers.

## Locate the authority

Identify the target repository/branch, development checkout and deployed source.
Track modified, committed, integrated and deployed states separately; a temporary
worktree does not establish delivery or authorize deployment.

| Concern | Authoritative home |
| --- | --- |
| Project goal and preferences | Latest user intent, reflected in PROJECT and significant Changes |
| Runtime shared research objective | Shared objective source, with current user-authorized wording |
| Operations and arguments | Command reference and implementation defining the interface |
| Environment and execution constraints | Runtime guidance and enforcement |
| Assignment ownership and state transitions | Lifecycle rules and enforcing implementation |
| Accepted data and artifact formats | Schemas and validators |
| Historical scientific behavior | Saved Run Contract, fixed code and original evidence |

Use the existing layout and link operational references from roles rather than
copying command instructions into every prompt.

## Propagate and verify

- Resolve discrepancies at their authoritative source under the linked agreement
  boundaries. Check schemas, validators and tests as well as prose; none may
  silently weaken the requirement.
- Trace roles, references, templates, generated instructions, installed copies
  and workspaces. Update generators rather than only rendered files. Synchronize
  deployed copies only within authorization.
- Verify file synchronization separately from process reload; source changes do
  not prove a running agent uses them. Use [updating-live-runs](../updating-live-runs/SKILL.md)
  for authorized deployment and recovery.
- Keep current behavior and compatibility in the owning document, significant
  reasons in Changes, and historical scientific identities intact.
- Verify observable behavior with relevant tests, execution and necessary
  counterexamples. Report unverified behavior and limits. Follow the user's
  branch and commit instructions and preserve unrelated working-tree changes.

## Handoff

Identify authoritative files, affected consumers, actual verification, material
assumptions and delivery/deployment status. Distinguish repository changes,
deployment adaptations and temporary operator tools. Text review alone does not
establish runtime agent behavior.
