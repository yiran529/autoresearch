# N015 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N009](../N009/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `78e46f77e7f75937675fb273795b090cffaab948`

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
| research | `78e46f77e7f75937675fb273795b090cffaab948` | regressed | real | current | [record](../../../attempts/78e46f77e7f75937675fb273795b090cffaab948.json) | unavailable |
| engineering | `3698d82f747bd98b8848ce097a061daf75ff32f0` | improved | real | current | [record](../../../attempts/3698d82f747bd98b8848ce097a061daf75ff32f0.json) | [5a5dc595076344a9bdad9d17a7a66afb](../../../eval_logs/3698d82f747bd98b8848ce097a061daf75ff32f0/5a5dc595076344a9bdad9d17a7a66afb) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N015-research-N015/attachments/n015-cpu-checks/manifest.json](../../../diagnostics/N015-research-N015/attachments/n015-cpu-checks/manifest.json)
- [diagnostics/N015-research-N015/attachments/n015-payload-check/manifest.json](../../../diagnostics/N015-research-N015/attachments/n015-payload-check/manifest.json)
- [diagnostics/N015-research-N015/attachments/n015-diagnostic-infra/manifest.json](../../../diagnostics/N015-research-N015/attachments/n015-diagnostic-infra/manifest.json)
- [diagnostics/N015-engineer-E0014/attachments/n015-engineering-self-checks/manifest.json](../../../diagnostics/N015-engineer-E0014/attachments/n015-engineering-self-checks/manifest.json)
- [diagnostics/N015-engineer-E0014/attachments/n015-engineering-formal-reflection/manifest.json](../../../diagnostics/N015-engineer-E0014/attachments/n015-engineering-formal-reflection/manifest.json)

## Managed diagnostics

- [diagnostics/N015-engineer-E0014/records](../../../diagnostics/N015-engineer-E0014/records)
- [diagnostics/N015-research-v1/records](../../../diagnostics/N015-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
