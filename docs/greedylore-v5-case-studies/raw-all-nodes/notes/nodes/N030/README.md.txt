# N030 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N024](../N024/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `b776e2291e6fe89a93bffdeab2a74b72f05fd4e3`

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
| research | `b776e2291e6fe89a93bffdeab2a74b72f05fd4e3` | regressed | real | current | [record](../../../attempts/b776e2291e6fe89a93bffdeab2a74b72f05fd4e3.json) | unavailable |
| engineering | `c5930107ca66c1a09bc1e3df797b4125ca145d98` | improved | real | current | [record](../../../attempts/c5930107ca66c1a09bc1e3df797b4125ca145d98.json) | [6225a26d5eb04ccab8d67832f6438eb6](../../../eval_logs/c5930107ca66c1a09bc1e3df797b4125ca145d98/6225a26d5eb04ccab8d67832f6438eb6) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N030-research-N030/attachments/n030-prior-context/manifest.json](../../../diagnostics/N030-research-N030/attachments/n030-prior-context/manifest.json)
- [diagnostics/N030-research-N030/attachments/n030-cpu-checks/manifest.json](../../../diagnostics/N030-research-N030/attachments/n030-cpu-checks/manifest.json)
- [diagnostics/N030-research-N030/attachments/n030-design-review/manifest.json](../../../diagnostics/N030-research-N030/attachments/n030-design-review/manifest.json)
- [diagnostics/N030-research-N030/attachments/n030-onset-reflection/manifest.json](../../../diagnostics/N030-research-N030/attachments/n030-onset-reflection/manifest.json)
- [diagnostics/N030-research-N030/attachments/n030-development-reflection/manifest.json](../../../diagnostics/N030-research-N030/attachments/n030-development-reflection/manifest.json)
- [diagnostics/N030-engineer-E0027/attachments/n030-e-reflection/manifest.json](../../../diagnostics/N030-engineer-E0027/attachments/n030-e-reflection/manifest.json)

## Managed diagnostics

- [diagnostics/N030-engineer-E0027/records](../../../diagnostics/N030-engineer-E0027/records)
- [diagnostics/N030-research-v1/records](../../../diagnostics/N030-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
