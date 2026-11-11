# N025 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N024](../N024/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `9c1c218ca5550ae0167d8dabca899ada9cfe4fb9`

- [spec.md](spec.md)
- [evaluation.md](evaluation.md)
- [handover.json](handover.json)
- Latest research Analysis: [research_analysis_v1.md](research_analysis_v1.md)
  - Full frozen record: [research_analysis_v1.json](research_analysis_v1.json)
- Latest engineering Analysis: [engineering_analysis_v1.md](engineering_analysis_v1.md)
  - Full frozen record: [engineering_analysis_v1.json](engineering_analysis_v1.json)

## Code and evaluation history

Code lives in the run/repo Git repository, not in a retired agent directory. From any worktree of this run, use `git show <SHA>:<file>` or `git diff <Research-SHA> <Engineering-SHA> -- <file>`. The current checked-out HEAD may differ from the candidate below.

The selected Research SHA is the frozen Engineering anchor. All Research candidates, including archived attempts and grader errors, remain evidence; tune rows do not count toward formal Research selection.

| Mode | Candidate SHA | Status | Budget | Visibility | Attempt | Runs |
| --- | --- | --- | --- | --- | --- | --- |
| research | `9c1c218ca5550ae0167d8dabca899ada9cfe4fb9` | regressed | real | current | [record](../../../attempts/9c1c218ca5550ae0167d8dabca899ada9cfe4fb9.json) | unavailable |
| engineering | `4a6feade972d443f0054b462d27219f24c3a6362` | improved | real | current | [record](../../../attempts/4a6feade972d443f0054b462d27219f24c3a6362.json) | [6733f36f8ef04ca99ea461bb5561b5c2](../../../eval_logs/4a6feade972d443f0054b462d27219f24c3a6362/6733f36f8ef04ca99ea461bb5561b5c2) |
| engineering | `feb0fa088df5035e63347c5cba42cdfb1b79ca16` | improved | real | current | [record](../../../attempts/feb0fa088df5035e63347c5cba42cdfb1b79ca16.json) | [c72d4bca9a6d45a7a781beaaef85f520](../../../eval_logs/feb0fa088df5035e63347c5cba42cdfb1b79ca16/c72d4bca9a6d45a7a781beaaef85f520) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N025-research-N025/attachments/n025-cpu-checks/manifest.json](../../../diagnostics/N025-research-N025/attachments/n025-cpu-checks/manifest.json)
- [diagnostics/N025-research-N025/attachments/n025-synthetic-counterexample/manifest.json](../../../diagnostics/N025-research-N025/attachments/n025-synthetic-counterexample/manifest.json)
- [diagnostics/N025-research-N025/attachments/n025-harness-correction/manifest.json](../../../diagnostics/N025-research-N025/attachments/n025-harness-correction/manifest.json)
- [diagnostics/N025-research-N025/attachments/n025-development-reflection/manifest.json](../../../diagnostics/N025-research-N025/attachments/n025-development-reflection/manifest.json)
- [diagnostics/N025-research-N025/attachments/n025-final-timing-lease/manifest.json](../../../diagnostics/N025-research-N025/attachments/n025-final-timing-lease/manifest.json)
- [diagnostics/N025-engineer-E0023/attachments/n025-e-vector-reflection/manifest.json](../../../diagnostics/N025-engineer-E0023/attachments/n025-e-vector-reflection/manifest.json)
- [diagnostics/N025-engineer-E0023/attachments/n025-e-final-checks/manifest.json](../../../diagnostics/N025-engineer-E0023/attachments/n025-e-final-checks/manifest.json)

## Managed diagnostics

- [diagnostics/N025-engineer-E0023/records](../../../diagnostics/N025-engineer-E0023/records)
- [diagnostics/N025-research-v1/records](../../../diagnostics/N025-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
