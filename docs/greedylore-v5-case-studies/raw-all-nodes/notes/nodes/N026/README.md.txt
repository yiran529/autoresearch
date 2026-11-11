# N026 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N000](../N000/README.md)

Research mode: EXPLORE

## Reports

Selected Research SHA: `14fdccb70a391d43e3a32cc796ed1e1fef86ccbd`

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
| research | `14fdccb70a391d43e3a32cc796ed1e1fef86ccbd` | regressed | real | current | [record](../../../attempts/14fdccb70a391d43e3a32cc796ed1e1fef86ccbd.json) | unavailable |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N026-research-N026/attachments/n026-selfcheck/manifest.json](../../../diagnostics/N026-research-N026/attachments/n026-selfcheck/manifest.json)
- [diagnostics/N026-research-N026/attachments/n026-preflight-findings/manifest.json](../../../diagnostics/N026-research-N026/attachments/n026-preflight-findings/manifest.json)
- [diagnostics/N026-research-N026/attachments/n026-cycle-analysis/manifest.json](../../../diagnostics/N026-research-N026/attachments/n026-cycle-analysis/manifest.json)
- [diagnostics/N026-research-N026/attachments/n026-diagnostic-findings/manifest.json](../../../diagnostics/N026-research-N026/attachments/n026-diagnostic-findings/manifest.json)
- [diagnostics/N026-research-N026/attachments/n026-conditional-analysis/manifest.json](../../../diagnostics/N026-research-N026/attachments/n026-conditional-analysis/manifest.json)
- [diagnostics/N026-research-N026/attachments/n026-confirm-plan/manifest.json](../../../diagnostics/N026-research-N026/attachments/n026-confirm-plan/manifest.json)

## Managed diagnostics

- [diagnostics/N026-research-v1/records](../../../diagnostics/N026-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
