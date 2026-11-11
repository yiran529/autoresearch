# N028 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N025](../N025/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `846ca82072b4676947ba36a15f8e4d83078b53dd`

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
| research | `846ca82072b4676947ba36a15f8e4d83078b53dd` | regressed | real | current | [record](../../../attempts/846ca82072b4676947ba36a15f8e4d83078b53dd.json) | unavailable |
| engineering | `6a31bba4e03a3194f113ecbe8678260628c08318` | improved | real | current | [record](../../../attempts/6a31bba4e03a3194f113ecbe8678260628c08318.json) | [d8b3fc34ad9f4a86bf998b32f60a1fbd](../../../eval_logs/6a31bba4e03a3194f113ecbe8678260628c08318/d8b3fc34ad9f4a86bf998b32f60a1fbd) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N028-research-N028/attachments/n028-cpu-checks/manifest.json](../../../diagnostics/N028-research-N028/attachments/n028-cpu-checks/manifest.json)
- [diagnostics/N028-research-N028/attachments/n028-prior-art/manifest.json](../../../diagnostics/N028-research-N028/attachments/n028-prior-art/manifest.json)
- [diagnostics/N028-research-N028/attachments/n028-locked-geometry/manifest.json](../../../diagnostics/N028-research-N028/attachments/n028-locked-geometry/manifest.json)
- [diagnostics/N028-research-N028/attachments/n028-maximum-strata/manifest.json](../../../diagnostics/N028-research-N028/attachments/n028-maximum-strata/manifest.json)
- [diagnostics/N028-research-N028/attachments/n028-development-reflection/manifest.json](../../../diagnostics/N028-research-N028/attachments/n028-development-reflection/manifest.json)
- [diagnostics/N028-engineer-E0024/attachments/n028-e-final-evidence/manifest.json](../../../diagnostics/N028-engineer-E0024/attachments/n028-e-final-evidence/manifest.json)

## Managed diagnostics

- [diagnostics/N028-engineer-E0024/records](../../../diagnostics/N028-engineer-E0024/records)
- [diagnostics/N028-research-v1/records](../../../diagnostics/N028-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
