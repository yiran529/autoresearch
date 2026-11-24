# Simple AutoResearch implementation plan

Approved in conversation: simplify authoritative records and validations, keep work in this worktree. Existing prompt edits committed first; subsequent prompts/roles/templates/reference instructions remain uncommitted for human review. No live-run migration, deployment, or GPU jobs.

## Target
- New nodes use research.json as initial specification and iteration journal; legacy spec is read through a compatibility accessor.
- Analysis is the handoff, without a separately authored or derived public handover. New analysis publication uses a single JSON authority, host metadata retained internally as needed. Historical formats remain readable.
- Node-local executions contain execution.json, stdout/stderr, outputs; execution identity, budget, fixed code, recovery remain host responsibilities. Training/timing/diagnostic adapters retain task-specific evaluation.
- Agents browse permitted public records from a common guide; host identifies task/node/version. Avoid whole-tree copies and per-file citation certification in the new path.
- Relax scientific-content limits; preserve basic structure, permissions, budgets, execution identity, and evaluation validity.

## Tasks and checks
- [x] Commit previously reviewed instructions after focused checks (39 passed, 1 skipped).
- [x] Consolidate node specification and direct analysis handoff; registration, parent selection, recovery, and historical-read tests.
- [ ] Consolidate execution records for all roles, formal Engineering timing and attachments; success/failure/replay tests.
- [x] Simplify analysis publication, validation, and permitted-public-input access; publication/consumer/recovery tests.
- [x] Update maintained architecture/workflow/artifact/reliability docs. Leave new agent-facing instructions unstaged.
- [ ] Fresh CPU lifecycle through registration, experiments, authored Analysis, Engineering, Memory and successor registration; five independent Luna roles, up to two repair sessions, no GPU.
- [x] Review full diff, commit independently runnable implementation steps, report remaining limitations.

Implementation uses subagent-driven-development for bounded component work and root integration. Coordinate shared files explicitly. No changes to /home/wyr/CORAL or active experiment runs.

## Completion notes

Implementation committed as `3a4c3a6`; new role prompts, templates, references, startup instructions, and the Memory prompt wording remain uncommitted for human review. The new Analyzer host context supplies identities and paths; scientific instructions remain in the role prompt. Tests cover the working tree including pending instructions, not a deployment of the committed tree alone.

Selected integrated suite: 333 passed, 2 skipped. Synthetic staged execution success/retry checks use real host controllers and archival adapters with CPU measurement substitutes; real GPU behavior was not tested. One gpt-6-luna read-only session inspected ten files and followed execution references successfully. Review defects in canonical Memory revision detection and legacy schema compatibility were fixed and rechecked. No changes to live runs or main checkout.

Known repository-wide validation gaps remain: old workflow fixtures depend on absent `workflow_rules_legacy.md`; bootstrap simulation depends on a missing `.DS_Store` seed source. These are not represented as passing full-suite checks. See `docs/autoresearch-simple-records-validation-20261124.md`.

## Completion audit and follow-up

The previous completion statement covered only Researcher execution storage and separate component checks. Analyzer/Engineer diagnostics, Engineering formal timing and attachments were not unified. The earlier read-only Luna trial did not exercise producer roles. These are now explicit unfinished tasks above.

- Native concise registration bypasses synthetic Spec/research_intent generation; historical registration adapters remain for old inputs.
- Remove scientific-prose length caps; retain structural identity, execution, resource and permission checks.
- Keep README.md and evaluation.md as host-derived navigation/summary views, not authored handoff protocols. List them in the actual node layout.
- Commit implementation/tests by runnable steps; all pending prompt/role/template/reference instruction edits stay uncommitted for human review.
- Model simulation uses fresh generated CPU data/control, actual role-authored code/requests/reports and normal host operations with explicit CPU execution seams. Each role gets fresh context and a bounded assignment; producer workspaces retire before consumers.
