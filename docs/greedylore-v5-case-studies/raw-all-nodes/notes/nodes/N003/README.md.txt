# N003 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N000](../N000/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `6783119d01865945d98786e002ed51594a83c46b`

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
| research | `489a849bf34e076b969402ca9d8cd3d0cdec969d` | crashed | real | current | [record](../../../attempts/489a849bf34e076b969402ca9d8cd3d0cdec969d.json) | unavailable |
| research | `6783119d01865945d98786e002ed51594a83c46b` | regressed | real | current | [record](../../../attempts/6783119d01865945d98786e002ed51594a83c46b.json) | unavailable |
| engineering | `939384e93e7328fe2295644b98153cd86d1e48c3` | improved | real | current | [record](../../../attempts/939384e93e7328fe2295644b98153cd86d1e48c3.json) | [b04e8b5c73f448f3be2e2a7f93386cfc](../../../eval_logs/939384e93e7328fe2295644b98153cd86d1e48c3/b04e8b5c73f448f3be2e2a7f93386cfc) |
| engineering | `cdb5831fbdb45cd3062f7251456253c7e0657f01` | improved | real | current | [record](../../../attempts/cdb5831fbdb45cd3062f7251456253c7e0657f01.json) | [7587f1a5987840eea45f83a1f728195d](../../../eval_logs/cdb5831fbdb45cd3062f7251456253c7e0657f01/7587f1a5987840eea45f83a1f728195d) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N003-research-N003/attachments/n003-selfcheck1/manifest.json](../../../diagnostics/N003-research-N003/attachments/n003-selfcheck1/manifest.json)
- [diagnostics/N003-research-N003/attachments/n003-diagnostic-infra/manifest.json](../../../diagnostics/N003-research-N003/attachments/n003-diagnostic-infra/manifest.json)
- [diagnostics/N003-research-N003/attachments/n003-selfcheck2/manifest.json](../../../diagnostics/N003-research-N003/attachments/n003-selfcheck2/manifest.json)
- [diagnostics/N003-engineer-E0004/attachments/n003-formal-extraction/manifest.json](../../../diagnostics/N003-engineer-E0004/attachments/n003-formal-extraction/manifest.json)
- [diagnostics/N003-engineer-E0004/attachments/n003-final-history/manifest.json](../../../diagnostics/N003-engineer-E0004/attachments/n003-final-history/manifest.json)

## Managed diagnostics

- [diagnostics/N003-engineer-E0004/records](../../../diagnostics/N003-engineer-E0004/records)
- [diagnostics/N003-research-v1/records](../../../diagnostics/N003-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
