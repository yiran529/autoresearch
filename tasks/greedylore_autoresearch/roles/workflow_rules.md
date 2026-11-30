# Shared execution protocol

Use task commands to execute work and publish shared records. The host manages scheduling, budgets, execution identity and publication. Researcher-specific conditions are in `workflow_research.md`; role command references describe request fields and recovery operations.

## Resources and permissions

- Do not directly edit host-owned records, formal logs, historical artifacts or shared conclusions. Private evaluation material and credentials are outside the role's authorization.
- Use host-provided artifact paths and dynamic storage for large tensors. Do not copy tensors to the root partition or change retention/cleanup policies.
- Read `notes/toolkit/runtime_resources.json` when preparing managed diagnostics. It lists available data and mounts; these do not grant ordinary-shell access. Report unavailable resources or undeclared/broken links before execution.
- Checkpoint metadata is publicly readable; tensors require a host-selected diagnostic view. Researcher diagnostics select saved iteration checkpoints, Analyzer diagnostics select the fixed Attempt's checkpoints, and Engineer diagnostics select no tensors. Check availability and retention before use. Field meanings are in `references/research_commands.md`.
- Optional subagents inherit the task's permissions and resource limits.

## Waiting and request identity

- Wait on the original terminal session in 1800-second intervals (`yield_time_ms=1800000`), including `write_stdin` and enclosing `functions.exec`/`functions.wait`. Continue as soon as the wait returns.
- Do not create watchers, poll at short intervals or periodically read logs to wait for completion.
- Retrieve a lost reply using the original request ID and unchanged payload. A new execution uses a new ID. Inspect the saved failure before repair or retry.

## Persistent outputs

Managed execution archives its outputs. For self-check material created outside managed execution, use the evidence archive command and cite its returned public-relative paths. Self-check archives accept regular files with unique basenames, at most 32 KiB per bundle and 64 bundles per assignment. Larger execution evidence belongs in managed diagnostic `results/`.

`references/records.md` describes record locations. Use fixed code SHAs and saved contracts for historical results. Fixed workloads, gates and timing validity are in `references/evaluation_tasks.md`; new contracts require matching Dense/Root evidence.

## Operational aids

- Rebuild the evaluation view with `autoresearch refresh-evaluation --node Nxxx`.
- Researcher and Engineer may run `autoresearch preflight --sha "$(git rev-parse HEAD)"` from their Worktree for CPU environment and committed-entry checks. It does not create an Attempt or consume execution budget. Check details and managed DDP launch instructions in the role's command reference.
