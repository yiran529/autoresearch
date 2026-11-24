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
- [ ] Consolidate node specification and direct analysis handoff; registration, parent selection, recovery, and historical-read tests.
- [ ] Consolidate execution records and node-local artifacts; success/failure/replay tests.
- [ ] Simplify analysis publication, validation, and permitted-public-input access; publication/consumer/recovery tests.
- [ ] Update maintained architecture/workflow/artifact/reliability docs. Leave new agent-facing instructions unstaged.
- [ ] End-to-end CPU workflow checks and one bounded gpt-6-luna consumer simulation, no GPU, at most one model session, inspect artifact discovery and judgments.
- [ ] Review full diff, commit independently runnable implementation steps, report remaining limitations.

Implementation uses subagent-driven-development for bounded component work and root integration. Coordinate shared files explicitly. No changes to /home/wyr/CORAL or active experiment runs.
