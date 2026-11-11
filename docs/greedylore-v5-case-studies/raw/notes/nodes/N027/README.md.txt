# N027 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N024](../N024/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `1e1d84cd7e5a9b053c5ac0895a47460a03d4faf7`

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
| research | `1e1d84cd7e5a9b053c5ac0895a47460a03d4faf7` | regressed | real | current | [record](../../../attempts/1e1d84cd7e5a9b053c5ac0895a47460a03d4faf7.json) | unavailable |
| engineering | `3c70cca4344d2b4990a8a36b1850db1e7086575d` | improved | real | current | [record](../../../attempts/3c70cca4344d2b4990a8a36b1850db1e7086575d.json) | [0988028377ad43a3a9e178dc10550715](../../../eval_logs/3c70cca4344d2b4990a8a36b1850db1e7086575d/0988028377ad43a3a9e178dc10550715) |
| engineering | `e1e105201071ca98145fe644e3f5441c8bc8c269` | improved | real | current | [record](../../../attempts/e1e105201071ca98145fe644e3f5441c8bc8c269.json) | [92533998a89240b6989c480bf621419a](../../../eval_logs/e1e105201071ca98145fe644e3f5441c8bc8c269/92533998a89240b6989c480bf621419a), [6a3a5074186640fb8aad1945aae043b6](../../../eval_logs/e1e105201071ca98145fe644e3f5441c8bc8c269/6a3a5074186640fb8aad1945aae043b6), [19dc26990e614c03bfb8d1aa9ca68627](../../../eval_logs/e1e105201071ca98145fe644e3f5441c8bc8c269/19dc26990e614c03bfb8d1aa9ca68627) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N027-research-N027/attachments/n027-basis-checks/manifest.json](../../../diagnostics/N027-research-N027/attachments/n027-basis-checks/manifest.json)
- [diagnostics/N027-research-N027/attachments/n027-basis-plan/manifest.json](../../../diagnostics/N027-research-N027/attachments/n027-basis-plan/manifest.json)
- [diagnostics/N027-research-N027/attachments/n027-basis-literature-source/manifest.json](../../../diagnostics/N027-research-N027/attachments/n027-basis-literature-source/manifest.json)
- [diagnostics/N027-research-N027/attachments/n027-basis-literature-review/manifest.json](../../../diagnostics/N027-research-N027/attachments/n027-basis-literature-review/manifest.json)
- [diagnostics/N027-research-N027/attachments/n027-basis-runtime-note/manifest.json](../../../diagnostics/N027-research-N027/attachments/n027-basis-runtime-note/manifest.json)
- [diagnostics/N027-research-N027/attachments/n027-basis-update-plan/manifest.json](../../../diagnostics/N027-research-N027/attachments/n027-basis-update-plan/manifest.json)
- [diagnostics/N027-research-N027/attachments/n027-basis-development-reflection/manifest.json](../../../diagnostics/N027-research-N027/attachments/n027-basis-development-reflection/manifest.json)
- [diagnostics/N027-research-N027/attachments/n027-basis-selection/manifest.json](../../../diagnostics/N027-research-N027/attachments/n027-basis-selection/manifest.json)
- [diagnostics/N027-research-N027/attachments/n027-basis-final-lease/manifest.json](../../../diagnostics/N027-research-N027/attachments/n027-basis-final-lease/manifest.json)
- [diagnostics/N027-research-N027/attachments/n027-basis-final-interference/manifest.json](../../../diagnostics/N027-research-N027/attachments/n027-basis-final-interference/manifest.json)
- [diagnostics/N027-engineer-E0025/attachments/n027-e-handoff-reflection/manifest.json](../../../diagnostics/N027-engineer-E0025/attachments/n027-e-handoff-reflection/manifest.json)

## Managed diagnostics

- [diagnostics/N027-engineer-E0025/records](../../../diagnostics/N027-engineer-E0025/records)
- [diagnostics/N027-research-v1/records](../../../diagnostics/N027-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
