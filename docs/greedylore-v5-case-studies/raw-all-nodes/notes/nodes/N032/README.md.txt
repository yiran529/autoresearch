# N032 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N024](../N024/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `d1f08287cc8e8d116b494f7ede57c5e697e0087f`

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
| research | `08683534cc6c8c5705c6801027ec93d3feab10dc` | crashed | real | current | [record](../../../attempts/08683534cc6c8c5705c6801027ec93d3feab10dc.json) | unavailable |
| research | `d1f08287cc8e8d116b494f7ede57c5e697e0087f` | regressed | real | current | [record](../../../attempts/d1f08287cc8e8d116b494f7ede57c5e697e0087f.json) | unavailable |
| engineering | `d03dab9f4e5832dbdca367c033f4db4223809c82` | improved | real | current | [record](../../../attempts/d03dab9f4e5832dbdca367c033f4db4223809c82.json) | [cb607e780560483a92100f5572020d80](../../../eval_logs/d03dab9f4e5832dbdca367c033f4db4223809c82/cb607e780560483a92100f5572020d80) |
| engineering | `b4c03023e61b3caeeb427c3cc9edca7555f7a1d1` | improved | real | current | [record](../../../attempts/b4c03023e61b3caeeb427c3cc9edca7555f7a1d1.json) | [05b9bb330b1f407784587bcb29272e49](../../../eval_logs/b4c03023e61b3caeeb427c3cc9edca7555f7a1d1/05b9bb330b1f407784587bcb29272e49) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N032-research-N032/attachments/n032-cpu-checks/manifest.json](../../../diagnostics/N032-research-N032/attachments/n032-cpu-checks/manifest.json)
- [diagnostics/N032-research-N032/attachments/n032-compiler-issue/manifest.json](../../../diagnostics/N032-research-N032/attachments/n032-compiler-issue/manifest.json)
- [diagnostics/N032-research-N032/attachments/n032-locked-geometry/manifest.json](../../../diagnostics/N032-research-N032/attachments/n032-locked-geometry/manifest.json)
- [diagnostics/N032-research-N032/attachments/n032-fixed-compiler/manifest.json](../../../diagnostics/N032-research-N032/attachments/n032-fixed-compiler/manifest.json)
- [diagnostics/N032-research-N032/attachments/n032-native-reflection/manifest.json](../../../diagnostics/N032-research-N032/attachments/n032-native-reflection/manifest.json)
- [diagnostics/N032-research-N032/attachments/n032-onset-reflection/manifest.json](../../../diagnostics/N032-research-N032/attachments/n032-onset-reflection/manifest.json)
- [diagnostics/N032-research-N032/attachments/n032-ef-control-plan/manifest.json](../../../diagnostics/N032-research-N032/attachments/n032-ef-control-plan/manifest.json)
- [diagnostics/N032-research-N032/attachments/n032-development-selection/manifest.json](../../../diagnostics/N032-research-N032/attachments/n032-development-selection/manifest.json)
- [diagnostics/N032-engineer-E0029/attachments/n032-reflection1/manifest.json](../../../diagnostics/N032-engineer-E0029/attachments/n032-reflection1/manifest.json)
- [diagnostics/N032-engineer-E0029/attachments/n032-final-evidence2/manifest.json](../../../diagnostics/N032-engineer-E0029/attachments/n032-final-evidence2/manifest.json)

## Managed diagnostics

- [diagnostics/N032-engineer-E0029/records](../../../diagnostics/N032-engineer-E0029/records)
- [diagnostics/N032-research-v1/records](../../../diagnostics/N032-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
