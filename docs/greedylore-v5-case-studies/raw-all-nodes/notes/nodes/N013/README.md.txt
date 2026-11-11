# N013 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N012](../N012/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `0d0484ad943c289ad02132ebf03ac8feb7d29401`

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
| research | `83910848284ceff948c30d729fe3ca241b89abc2` | crashed | real | current | [record](../../../attempts/83910848284ceff948c30d729fe3ca241b89abc2.json) | unavailable |
| research | `0d0484ad943c289ad02132ebf03ac8feb7d29401` | regressed | real | current | [record](../../../attempts/0d0484ad943c289ad02132ebf03ac8feb7d29401.json) | unavailable |
| engineering | `3da5efd4860b1d7f01e2db55da12480b32e92a45` | improved | real | current | [record](../../../attempts/3da5efd4860b1d7f01e2db55da12480b32e92a45.json) | [9589269a05e54b9ebcf73de0bb33fb59](../../../eval_logs/3da5efd4860b1d7f01e2db55da12480b32e92a45/9589269a05e54b9ebcf73de0bb33fb59) |
| engineering | `ce524f18c38e5ada4a7114750301191a0843de68` | regressed | real | current | [record](../../../attempts/ce524f18c38e5ada4a7114750301191a0843de68.json) | [54464db57ea94783b07f1ce336040d5b](../../../eval_logs/ce524f18c38e5ada4a7114750301191a0843de68/54464db57ea94783b07f1ce336040d5b) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N013-research-N013/attachments/n013-selfcheck1/manifest.json](../../../diagnostics/N013-research-N013/attachments/n013-selfcheck1/manifest.json)
- [diagnostics/N013-research-N013/attachments/n013-payload/manifest.json](../../../diagnostics/N013-research-N013/attachments/n013-payload/manifest.json)
- [diagnostics/N013-research-N013/attachments/n013-diagnostic-infra/manifest.json](../../../diagnostics/N013-research-N013/attachments/n013-diagnostic-infra/manifest.json)
- [diagnostics/N013-research-N013/attachments/n013-alternate-findings/manifest.json](../../../diagnostics/N013-research-N013/attachments/n013-alternate-findings/manifest.json)
- [diagnostics/N013-research-N013/attachments/n013-candidate-checks/manifest.json](../../../diagnostics/N013-research-N013/attachments/n013-candidate-checks/manifest.json)
- [diagnostics/N013-research-N013/attachments/n013-candidate-checks-fixed/manifest.json](../../../diagnostics/N013-research-N013/attachments/n013-candidate-checks-fixed/manifest.json)
- [diagnostics/N013-research-N013/attachments/n013-range-boundary/manifest.json](../../../diagnostics/N013-research-N013/attachments/n013-range-boundary/manifest.json)
- [diagnostics/N013-research-N013/attachments/n013-oracle-failure/manifest.json](../../../diagnostics/N013-research-N013/attachments/n013-oracle-failure/manifest.json)
- [diagnostics/N013-research-N013/attachments/n013-selfcheck2/manifest.json](../../../diagnostics/N013-research-N013/attachments/n013-selfcheck2/manifest.json)
- [diagnostics/N013-research-N013/attachments/n013-status-infra/manifest.json](../../../diagnostics/N013-research-N013/attachments/n013-status-infra/manifest.json)
- [diagnostics/N013-research-N013/attachments/n013-lease-infra/manifest.json](../../../diagnostics/N013-research-N013/attachments/n013-lease-infra/manifest.json)
- [diagnostics/N013-research-N013/attachments/n013-infra-final-records/manifest.json](../../../diagnostics/N013-research-N013/attachments/n013-infra-final-records/manifest.json)
- [diagnostics/N013-engineer-E0013/attachments/n013-metrics-a/manifest.json](../../../diagnostics/N013-engineer-E0013/attachments/n013-metrics-a/manifest.json)
- [diagnostics/N013-engineer-E0013/attachments/n013-support/manifest.json](../../../diagnostics/N013-engineer-E0013/attachments/n013-support/manifest.json)
- [diagnostics/N013-engineer-E0013/attachments/n013-metrics-b/manifest.json](../../../diagnostics/N013-engineer-E0013/attachments/n013-metrics-b/manifest.json)

## Managed diagnostics

- [diagnostics/N013-engineer-E0013/records](../../../diagnostics/N013-engineer-E0013/records)
- [diagnostics/N013-research-v1/records](../../../diagnostics/N013-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
