# N008 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N004](../N004/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `a6b554b319827f64b9d4792096f51cde724701f4`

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
| research | `2a267e633f1cd1be4c9d696e95b8edd9c2946a99` | crashed | real | current | [record](../../../attempts/2a267e633f1cd1be4c9d696e95b8edd9c2946a99.json) | unavailable |
| research | `a6b554b319827f64b9d4792096f51cde724701f4` | regressed | real | current | [record](../../../attempts/a6b554b319827f64b9d4792096f51cde724701f4.json) | unavailable |
| engineering | `19bedd7b78c29cccd35b72a515016b4eccd297b3` | improved | real | current | [record](../../../attempts/19bedd7b78c29cccd35b72a515016b4eccd297b3.json) | [82615359a75c4291934ee97b57f84649](../../../eval_logs/19bedd7b78c29cccd35b72a515016b4eccd297b3/82615359a75c4291934ee97b57f84649) |
| engineering | `ec08b1d119e55b2d7f0d3b2e19093f5c4d612fd1` | improved | real | current | [record](../../../attempts/ec08b1d119e55b2d7f0d3b2e19093f5c4d612fd1.json) | [72218760d8bd410bb99105741b9e0469](../../../eval_logs/ec08b1d119e55b2d7f0d3b2e19093f5c4d612fd1/72218760d8bd410bb99105741b9e0469) |
| engineering | `cd393ab4066ecefbe010a7e8f241d46334749a25` | regressed | real | current | [record](../../../attempts/cd393ab4066ecefbe010a7e8f241d46334749a25.json) | [fd62958c267d419c8fc103a856e190c9](../../../eval_logs/cd393ab4066ecefbe010a7e8f241d46334749a25/fd62958c267d419c8fc103a856e190c9) |
| engineering | `4b258bbb7ead166de0ab35a47e99b727f83600b2` | regressed | real | current | [record](../../../attempts/4b258bbb7ead166de0ab35a47e99b727f83600b2.json) | [2728be58f28d456795c0840023701d6b](../../../eval_logs/4b258bbb7ead166de0ab35a47e99b727f83600b2/2728be58f28d456795c0840023701d6b) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N008-research-N008/attachments/n008-selfcheck1/manifest.json](../../../diagnostics/N008-research-N008/attachments/n008-selfcheck1/manifest.json)
- [diagnostics/N008-research-N008/attachments/n008-diag-publication-infra/manifest.json](../../../diagnostics/N008-research-N008/attachments/n008-diag-publication-infra/manifest.json)
- [diagnostics/N008-research-N008/attachments/n008-selfcheck2/manifest.json](../../../diagnostics/N008-research-N008/attachments/n008-selfcheck2/manifest.json)
- [diagnostics/N008-engineer-E0008/attachments/n008-cpu-input-evidence/manifest.json](../../../diagnostics/N008-engineer-E0008/attachments/n008-cpu-input-evidence/manifest.json)
- [diagnostics/N008-engineer-E0008/attachments/n008-cpu-storage-evidence/manifest.json](../../../diagnostics/N008-engineer-E0008/attachments/n008-cpu-storage-evidence/manifest.json)
- [diagnostics/N008-engineer-E0008/attachments/n008-final-metrics/manifest.json](../../../diagnostics/N008-engineer-E0008/attachments/n008-final-metrics/manifest.json)

## Managed diagnostics

- [diagnostics/N008-engineer-E0008/records](../../../diagnostics/N008-engineer-E0008/records)
- [diagnostics/N008-research-v1/records](../../../diagnostics/N008-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
