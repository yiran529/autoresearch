# N005 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N003](../N003/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `7eb3e1c805709c9d69f6e59c6fff29e73f9bf1ee`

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
| research | `6b4ac4127a1c0881767b76513b5528d34fd51233` | crashed | real | current | [record](../../../attempts/6b4ac4127a1c0881767b76513b5528d34fd51233.json) | unavailable |
| research | `7eb3e1c805709c9d69f6e59c6fff29e73f9bf1ee` | regressed | real | current | [record](../../../attempts/7eb3e1c805709c9d69f6e59c6fff29e73f9bf1ee.json) | unavailable |
| engineering | `dce848d1bc30cc0cdc26500a6761e4bb92185083` | improved | real | current | [record](../../../attempts/dce848d1bc30cc0cdc26500a6761e4bb92185083.json) | [777c2babc43d4b14acb7a42ecd461da7](../../../eval_logs/dce848d1bc30cc0cdc26500a6761e4bb92185083/777c2babc43d4b14acb7a42ecd461da7) |
| engineering | `95f51164ffed11b3389c06ead60228464a0cb464` | improved | real | current | [record](../../../attempts/95f51164ffed11b3389c06ead60228464a0cb464.json) | [c971e6b7d5da4544b8df97c84ef30f7d](../../../eval_logs/95f51164ffed11b3389c06ead60228464a0cb464/c971e6b7d5da4544b8df97c84ef30f7d) |
| engineering | `f0a08060b45921645598a99a0c6feea8b331742e` | improved | real | current | [record](../../../attempts/f0a08060b45921645598a99a0c6feea8b331742e.json) | [62482d1dd7684e419a1e15f17b6cf619](../../../eval_logs/f0a08060b45921645598a99a0c6feea8b331742e/62482d1dd7684e419a1e15f17b6cf619) |
| engineering | `606ecff90a27feacc9927d305dcc0e8ab0ca1dd7` | regressed | real | current | [record](../../../attempts/606ecff90a27feacc9927d305dcc0e8ab0ca1dd7.json) | [d49e3358c9704151b9eabc00f109c60c](../../../eval_logs/606ecff90a27feacc9927d305dcc0e8ab0ca1dd7/d49e3358c9704151b9eabc00f109c60c) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N005-research-N005/attachments/n005-selfcheck1/manifest.json](../../../diagnostics/N005-research-N005/attachments/n005-selfcheck1/manifest.json)
- [diagnostics/N005-research-N005/attachments/n005-diag-infra/manifest.json](../../../diagnostics/N005-research-N005/attachments/n005-diag-infra/manifest.json)
- [diagnostics/N005-research-N005/attachments/n005-selfcheck2/manifest.json](../../../diagnostics/N005-research-N005/attachments/n005-selfcheck2/manifest.json)
- [diagnostics/N005-engineer-E0006/attachments/n005-final-checks/manifest.json](../../../diagnostics/N005-engineer-E0006/attachments/n005-final-checks/manifest.json)
- [diagnostics/N005-engineer-E0006/attachments/n005-metrics/manifest.json](../../../diagnostics/N005-engineer-E0006/attachments/n005-metrics/manifest.json)

## Managed diagnostics

- [diagnostics/N005-engineer-E0006/records](../../../diagnostics/N005-engineer-E0006/records)
- [diagnostics/N005-research-v1/records](../../../diagnostics/N005-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
