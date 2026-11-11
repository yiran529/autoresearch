---
name: testing-agent-workflows
description: Use when changes affect agent-visible commands, sandbox mounts, artifact publication, or handoffs between roles, and unit tests cannot establish correct agent behavior.
---

# Testing Agent Workflows

Test the agent's observable behavior under representative constraints, beyond
the underlying functions. A successful producer command alone does not establish
that another role can consume its output.

## Choose checks within authorization

Follow [AGENTS](../../../AGENTS.md) for scope and existing authorization. Ordinary
local tests, static checks, source review and bounded read-only coding-agent
reviews using available tools within existing resource authorization are part of
authorized verification; they do not need a separate approval at every step.
A read-only label does not authorize an additional paid external service call.
A text-only scenario review establishes interpretation, not runtime workflow
effectiveness.

Before a model-backed runtime simulation, external model campaign, repeated
behavioral sampling or GPU exercise, establish whether the user's authorization
already covers its scope and resource use. If it does, proceed within that bound.
A generic request to check documentation does not authorize a costly campaign or
live-system changes. If coverage is missing, prepare the scenarios, observable
behavior, model/agent count, maximum repetitions, time/token/spend estimate and
scarce-resource use, then obtain explicit approval for that concrete execution.
Unknown prices remain unknown. Continue ordinary checks while awaiting a required
decision; elapsed time is not consent.

Use the smallest representative exercise and an observable stopping condition.
Do not increase cost or scope beyond the agreed bounds, or ask again for an
already authorized run. When a resource decision is required, explain the missing
authorization and link this skill. No simulation may weaken frozen scientific
contracts or silently modify a live Run.

## Build a representative simulation

- Use an isolated environment with representative prompts, command entrypoints,
  permissions, and filesystem views. Use small synthetic tasks to exercise the
  workflow without requiring full training.
- Give an independent agent the task, inputs, and normal documentation. Avoid
  extra coaching that reveals the intended path, expected answer, or internal
  implementation. Where available and approved, use a fresh context.
- For path changes, exercise producer and consumer separately. Verify the
  producer uses paths visible inside its environment and a later role can read
  artifacts through the published interface after the producer workspace retires.
- Choose boundary scenarios relevant to the change: symlink targets, retired
  workspaces, publication failures, duplicate requests, oversized status
  responses, or interrupted execution. These are examples, not a mandatory
  suite for every change.
- Use the authoritative operation entrypoints. Keep simulations isolated from
  live runs unless the user explicitly authorizes live-system effects.

## Evaluate and report

Use executed commands, accessed paths, publication records, exit outcomes, and
consumer reads as evidence. An agent's claim that it used a mount or published a
file is insufficient on its own. Inspect unexpected behavior before proposing
changes; repeat simulations only within the approved scope and stopping bound.

Report coverage and gaps separately for automated local tests, live-model
simulations, GPU execution, and scientific quality/performance validation.
Synthetic workflow success establishes execution and handoff behavior, not
training quality or speed. Include observed resource usage when available.
