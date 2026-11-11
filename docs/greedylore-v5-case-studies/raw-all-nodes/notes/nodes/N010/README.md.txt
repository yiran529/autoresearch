# N010 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N009](../N009/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `a229445385bd9455da6c28cee5f88d36da4ebbb7`

- [spec.md](spec.md)
- [evaluation.md](evaluation.md)
- [handover.json](handover.json)
- Latest research Analysis: [research_analysis_v1.md](research_analysis_v1.md)
  - Full frozen record: [research_analysis_v1.json](research_analysis_v1.json)
- Engineering Analysis: not published yet.

## Code and evaluation history

Code lives in the run/repo Git repository, not in a retired agent directory. From any worktree of this run, use `git show <SHA>:<file>` or `git diff <Research-SHA> <Engineering-SHA> -- <file>`. The current checked-out HEAD may differ from the candidate below.

The selected Research SHA is the frozen Engineering anchor. All Research candidates, including archived attempts and grader errors, remain evidence; tune rows do not count toward formal Research selection.

| Mode | Candidate SHA | Status | Budget | Visibility | Attempt | Runs |
| --- | --- | --- | --- | --- | --- | --- |
| research | `2790b0fdf800209da5de0728ad65f6ab6b44e522` | crashed | real | current | [record](../../../attempts/2790b0fdf800209da5de0728ad65f6ab6b44e522.json) | unavailable |
| research | `a229445385bd9455da6c28cee5f88d36da4ebbb7` | crashed | real | current | [record](../../../attempts/a229445385bd9455da6c28cee5f88d36da4ebbb7.json) | unavailable |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N010-research-N010/attachments/n010-selfcheck1/manifest.json](../../../diagnostics/N010-research-N010/attachments/n010-selfcheck1/manifest.json)
- [diagnostics/N010-research-N010/attachments/n010-diag-infra/manifest.json](../../../diagnostics/N010-research-N010/attachments/n010-diag-infra/manifest.json)
- [diagnostics/N010-research-N010/attachments/n010-check256-failure/manifest.json](../../../diagnostics/N010-research-N010/attachments/n010-check256-failure/manifest.json)
- [diagnostics/N010-research-N010/attachments/n010-check256/manifest.json](../../../diagnostics/N010-research-N010/attachments/n010-check256/manifest.json)
- [diagnostics/N010-research-N010/attachments/n010-rpc-oversize/manifest.json](../../../diagnostics/N010-research-N010/attachments/n010-rpc-oversize/manifest.json)

## Managed diagnostics

- [diagnostics/N010-research-v1/records](../../../diagnostics/N010-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
