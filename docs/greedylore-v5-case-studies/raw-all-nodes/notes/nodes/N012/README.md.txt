# N012 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N009](../N009/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `d7666099b837dd037d7b85fe0cba4a2f81655109`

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
| research | `d7666099b837dd037d7b85fe0cba4a2f81655109` | regressed | real | current | [record](../../../attempts/d7666099b837dd037d7b85fe0cba4a2f81655109.json) | unavailable |
| engineering | `78bcc9947c3aad75a05e9996317805168a1a619d` | improved | real | current | [record](../../../attempts/78bcc9947c3aad75a05e9996317805168a1a619d.json) | [d59cc39fcab444378c133a15bbe86b0f](../../../eval_logs/78bcc9947c3aad75a05e9996317805168a1a619d/d59cc39fcab444378c133a15bbe86b0f) |
| engineering | `d60f9fab5ebaba7c4e8bc5a28d2e45d4f332c150` | improved | real | current | [record](../../../attempts/d60f9fab5ebaba7c4e8bc5a28d2e45d4f332c150.json) | [6b9543b1d2454c069dc936b7efcd79e4](../../../eval_logs/d60f9fab5ebaba7c4e8bc5a28d2e45d4f332c150/6b9543b1d2454c069dc936b7efcd79e4) |
| engineering | `cea4bba0cd00abb2887fb0d50c3b3e11273056af` | regressed | real | current | [record](../../../attempts/cea4bba0cd00abb2887fb0d50c3b3e11273056af.json) | [0524f2cd50ff4353ad0d8ecc5f0c072b](../../../eval_logs/cea4bba0cd00abb2887fb0d50c3b3e11273056af/0524f2cd50ff4353ad0d8ecc5f0c072b) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N012-research-N012/attachments/n012-selfcheck1/manifest.json](../../../diagnostics/N012-research-N012/attachments/n012-selfcheck1/manifest.json)
- [diagnostics/N012-research-N012/attachments/n012-static-interpretation/manifest.json](../../../diagnostics/N012-research-N012/attachments/n012-static-interpretation/manifest.json)
- [diagnostics/N012-research-N012/attachments/n012-diag-infra/manifest.json](../../../diagnostics/N012-research-N012/attachments/n012-diag-infra/manifest.json)
- [diagnostics/N012-engineer-E0011/attachments/n012-metrics-a/manifest.json](../../../diagnostics/N012-engineer-E0011/attachments/n012-metrics-a/manifest.json)
- [diagnostics/N012-engineer-E0011/attachments/n012-metrics-b/manifest.json](../../../diagnostics/N012-engineer-E0011/attachments/n012-metrics-b/manifest.json)
- [diagnostics/N012-engineer-E0011/attachments/n012-publication-citations/manifest.json](../../../diagnostics/N012-engineer-E0011/attachments/n012-publication-citations/manifest.json)

## Managed diagnostics

- [diagnostics/N012-engineer-E0011/records](../../../diagnostics/N012-engineer-E0011/records)
- [diagnostics/N012-research-v1/records](../../../diagnostics/N012-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
