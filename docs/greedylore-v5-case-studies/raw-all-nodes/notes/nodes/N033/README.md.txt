# N033 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N024](../N024/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `2410afc4f56b989b4040e0b9930011dfbf428102`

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
| research | `a14aeb5bce87326fe6f47419415640c964b916f8` | crashed | real | current | [record](../../../attempts/a14aeb5bce87326fe6f47419415640c964b916f8.json) | unavailable |
| research | `2410afc4f56b989b4040e0b9930011dfbf428102` | regressed | real | current | [record](../../../attempts/2410afc4f56b989b4040e0b9930011dfbf428102.json) | unavailable |
| engineering | `9e0844ab3f32e55cc85206082baf1a3dcef722ed` | improved | real | current | [record](../../../attempts/9e0844ab3f32e55cc85206082baf1a3dcef722ed.json) | [2ae551a9f79e4a9abe098e9200310ba1](../../../eval_logs/9e0844ab3f32e55cc85206082baf1a3dcef722ed/2ae551a9f79e4a9abe098e9200310ba1) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N033-research-N033/attachments/n033-cpu-checks/manifest.json](../../../diagnostics/N033-research-N033/attachments/n033-cpu-checks/manifest.json)
- [diagnostics/N033-research-N033/attachments/n033-research-context/manifest.json](../../../diagnostics/N033-research-N033/attachments/n033-research-context/manifest.json)
- [diagnostics/N033-research-N033/attachments/n033-checkpoint-check/manifest.json](../../../diagnostics/N033-research-N033/attachments/n033-checkpoint-check/manifest.json)
- [diagnostics/N033-research-N033/attachments/n033-infra-note/manifest.json](../../../diagnostics/N033-research-N033/attachments/n033-infra-note/manifest.json)
- [diagnostics/N033-research-N033/attachments/n033-corrected-checks/manifest.json](../../../diagnostics/N033-research-N033/attachments/n033-corrected-checks/manifest.json)
- [diagnostics/N033-research-N033/attachments/n033-subnormal-note/manifest.json](../../../diagnostics/N033-research-N033/attachments/n033-subnormal-note/manifest.json)
- [diagnostics/N033-research-N033/attachments/n033-complementarity/manifest.json](../../../diagnostics/N033-research-N033/attachments/n033-complementarity/manifest.json)
- [diagnostics/N033-research-N033/attachments/n033-guard-plan/manifest.json](../../../diagnostics/N033-research-N033/attachments/n033-guard-plan/manifest.json)
- [diagnostics/N033-research-N033/attachments/n033-development-reflection/manifest.json](../../../diagnostics/N033-research-N033/attachments/n033-development-reflection/manifest.json)
- [diagnostics/N033-engineer-E0030/attachments/n033-engineering-reflection/manifest.json](../../../diagnostics/N033-engineer-E0030/attachments/n033-engineering-reflection/manifest.json)

## Managed diagnostics

- [diagnostics/N033-engineer-E0030/records](../../../diagnostics/N033-engineer-E0030/records)
- [diagnostics/N033-research-v1/records](../../../diagnostics/N033-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
