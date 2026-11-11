# N024 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N021](../N021/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `a8c72f04ac1e59d1a450123a99a46afef7997eb5`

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
| research | `a8c72f04ac1e59d1a450123a99a46afef7997eb5` | regressed | real | current | [record](../../../attempts/a8c72f04ac1e59d1a450123a99a46afef7997eb5.json) | unavailable |
| engineering | `e4199e86fe20e82c280ae007e99fb3c342d0a90e` | improved | real | current | [record](../../../attempts/e4199e86fe20e82c280ae007e99fb3c342d0a90e.json) | [009a731029fe4c6a972a997c76053703](../../../eval_logs/e4199e86fe20e82c280ae007e99fb3c342d0a90e/009a731029fe4c6a972a997c76053703) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N024-research-N024/attachments/n024-cpu-checks/manifest.json](../../../diagnostics/N024-research-N024/attachments/n024-cpu-checks/manifest.json)
- [diagnostics/N024-research-N024/attachments/n024-locked-geometry/manifest.json](../../../diagnostics/N024-research-N024/attachments/n024-locked-geometry/manifest.json)
- [diagnostics/N024-research-N024/attachments/n024-synthetic-geometry/manifest.json](../../../diagnostics/N024-research-N024/attachments/n024-synthetic-geometry/manifest.json)
- [diagnostics/N024-engineer-E0022/attachments/n024-e-decoder-reflection/manifest.json](../../../diagnostics/N024-engineer-E0022/attachments/n024-e-decoder-reflection/manifest.json)

## Managed diagnostics

- [diagnostics/N024-engineer-E0022/records](../../../diagnostics/N024-engineer-E0022/records)
- [diagnostics/N024-research-v1/records](../../../diagnostics/N024-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
