# N007 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N005](../N005/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `a8fa9cdcae9569d024f0cfd732605baddf87cb94`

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
| research | `a8fa9cdcae9569d024f0cfd732605baddf87cb94` | regressed | real | current | [record](../../../attempts/a8fa9cdcae9569d024f0cfd732605baddf87cb94.json) | unavailable |
| engineering | `095265cf9020a70d07c2c5b7a2709945412de3f7` | improved | real | current | [record](../../../attempts/095265cf9020a70d07c2c5b7a2709945412de3f7.json) | [7eb21e1ed8334e37b932f5654207c6cf](../../../eval_logs/095265cf9020a70d07c2c5b7a2709945412de3f7/7eb21e1ed8334e37b932f5654207c6cf) |
| engineering | `d1cb31bd5d9d5ba86046b08448c7799684824833` | improved | real | current | [record](../../../attempts/d1cb31bd5d9d5ba86046b08448c7799684824833.json) | [98f5174b897b43048c76c7b5696478d7](../../../eval_logs/d1cb31bd5d9d5ba86046b08448c7799684824833/98f5174b897b43048c76c7b5696478d7) |
| engineering | `a22f45a869b7900128d273f9f7bbe4c4083fcbaf` | improved | real | current | [record](../../../attempts/a22f45a869b7900128d273f9f7bbe4c4083fcbaf.json) | [2bef985a2226487c8929c7a7b54bb0c7](../../../eval_logs/a22f45a869b7900128d273f9f7bbe4c4083fcbaf/2bef985a2226487c8929c7a7b54bb0c7) |
| engineering | `5f8fdcd63dde66c9f26502205e20c6db5da51b3e` | improved | real | current | [record](../../../attempts/5f8fdcd63dde66c9f26502205e20c6db5da51b3e.json) | [e3e7939c162f4fd1b9079a2f878cc919](../../../eval_logs/5f8fdcd63dde66c9f26502205e20c6db5da51b3e/e3e7939c162f4fd1b9079a2f878cc919) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N007-research-N007/attachments/n007-selfcheck1/manifest.json](../../../diagnostics/N007-research-N007/attachments/n007-selfcheck1/manifest.json)
- [diagnostics/N007-research-N007/attachments/n007-diagnostic-infra/manifest.json](../../../diagnostics/N007-research-N007/attachments/n007-diagnostic-infra/manifest.json)
- [diagnostics/N007-research-N007/attachments/n007-timing-queue-blocker/manifest.json](../../../diagnostics/N007-research-N007/attachments/n007-timing-queue-blocker/manifest.json)
- [diagnostics/N007-research-N007/attachments/n007-learning-evidence/manifest.json](../../../diagnostics/N007-research-N007/attachments/n007-learning-evidence/manifest.json)
- [diagnostics/N007-engineer-E0010/attachments/n007-cpu-checks/manifest.json](../../../diagnostics/N007-engineer-E0010/attachments/n007-cpu-checks/manifest.json)
- [diagnostics/N007-engineer-E0010/attachments/n007-metrics/manifest.json](../../../diagnostics/N007-engineer-E0010/attachments/n007-metrics/manifest.json)
- [diagnostics/N007-engineer-E0010/attachments/n007-final-checks/manifest.json](../../../diagnostics/N007-engineer-E0010/attachments/n007-final-checks/manifest.json)

## Managed diagnostics

- [diagnostics/N007-engineer-E0010/records](../../../diagnostics/N007-engineer-E0010/records)
- [diagnostics/N007-research-v1/records](../../../diagnostics/N007-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
