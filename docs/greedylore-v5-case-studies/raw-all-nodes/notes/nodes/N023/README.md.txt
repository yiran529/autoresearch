# N023 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N019](../N019/README.md)

Research mode: EXPLORE

## Reports

Selected Research SHA: `ad5d1065060ba7ba7fc92ec0bff25ef2fb1dac77`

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
| research | `809dab9ca2bbf5824747df3caf48baf1f58c0a8b` | crashed | real | current | [record](../../../attempts/809dab9ca2bbf5824747df3caf48baf1f58c0a8b.json) | unavailable |
| research | `ad5d1065060ba7ba7fc92ec0bff25ef2fb1dac77` | regressed | real | current | [record](../../../attempts/ad5d1065060ba7ba7fc92ec0bff25ef2fb1dac77.json) | unavailable |
| engineering | `aee2853e94dfdcb7803185c2d689b34f2c4cb3ea` | improved | real | current | [record](../../../attempts/aee2853e94dfdcb7803185c2d689b34f2c4cb3ea.json) | [4ba939ecdc1c49b99ba9b48184c7096e](../../../eval_logs/aee2853e94dfdcb7803185c2d689b34f2c4cb3ea/4ba939ecdc1c49b99ba9b48184c7096e) |
| engineering | `04aeb36d45e42036f2b207d656f9bfae15ce0001` | improved | real | current | [record](../../../attempts/04aeb36d45e42036f2b207d656f9bfae15ce0001.json) | [398f26d165094ae1a34c4a648d3c75a5](../../../eval_logs/04aeb36d45e42036f2b207d656f9bfae15ce0001/398f26d165094ae1a34c4a648d3c75a5) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N023-research-N023/attachments/n023-cpu-checks/manifest.json](../../../diagnostics/N023-research-N023/attachments/n023-cpu-checks/manifest.json)
- [diagnostics/N023-research-N023/attachments/n023-runtime-findings/manifest.json](../../../diagnostics/N023-research-N023/attachments/n023-runtime-findings/manifest.json)
- [diagnostics/N023-research-N023/attachments/n023-probe-plan/manifest.json](../../../diagnostics/N023-research-N023/attachments/n023-probe-plan/manifest.json)
- [diagnostics/N023-research-N023/attachments/n023-timing-reflection/manifest.json](../../../diagnostics/N023-research-N023/attachments/n023-timing-reflection/manifest.json)
- [diagnostics/N023-research-N023/attachments/n023-probe-plan-stratified/manifest.json](../../../diagnostics/N023-research-N023/attachments/n023-probe-plan-stratified/manifest.json)
- [diagnostics/N023-research-N023/attachments/n023-probe-coordinate-control/manifest.json](../../../diagnostics/N023-research-N023/attachments/n023-probe-coordinate-control/manifest.json)
- [diagnostics/N023-research-N023/attachments/n023-probe-control-correction/manifest.json](../../../diagnostics/N023-research-N023/attachments/n023-probe-control-correction/manifest.json)
- [diagnostics/N023-research-N023/attachments/n023-mid-geometry-summary/manifest.json](../../../diagnostics/N023-research-N023/attachments/n023-mid-geometry-summary/manifest.json)
- [diagnostics/N023-research-N023/attachments/n023-endpoint-probe-plan/manifest.json](../../../diagnostics/N023-research-N023/attachments/n023-endpoint-probe-plan/manifest.json)
- [diagnostics/N023-research-N023/attachments/n023-equalbit-probe-plan/manifest.json](../../../diagnostics/N023-research-N023/attachments/n023-equalbit-probe-plan/manifest.json)
- [diagnostics/N023-research-N023/attachments/n023-development-conclusion/manifest.json](../../../diagnostics/N023-research-N023/attachments/n023-development-conclusion/manifest.json)
- [diagnostics/N023-engineer-E0021/attachments/n023-e-reflection1/manifest.json](../../../diagnostics/N023-engineer-E0021/attachments/n023-e-reflection1/manifest.json)
- [diagnostics/N023-engineer-E0021/attachments/n023-e-final-reflection/manifest.json](../../../diagnostics/N023-engineer-E0021/attachments/n023-e-final-reflection/manifest.json)

## Managed diagnostics

- [diagnostics/N023-engineer-E0021/records](../../../diagnostics/N023-engineer-E0021/records)
- [diagnostics/N023-research-v1/records](../../../diagnostics/N023-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
