# N029 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N028](../N028/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `33bcc3dacb88d06ab75e4658f20b688f20c92bdd`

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
| research | `33bcc3dacb88d06ab75e4658f20b688f20c92bdd` | regressed | real | current | [record](../../../attempts/33bcc3dacb88d06ab75e4658f20b688f20c92bdd.json) | unavailable |
| engineering | `51b4677905a11cf70c69bd8b6f3b64b5bf3cfe04` | crashed | real | current | [record](../../../attempts/51b4677905a11cf70c69bd8b6f3b64b5bf3cfe04.json) | [440da938f4894f118d45aad62063a393](../../../eval_logs/51b4677905a11cf70c69bd8b6f3b64b5bf3cfe04/440da938f4894f118d45aad62063a393), [6952061a893546a5882a88d1c80daf48](../../../eval_logs/51b4677905a11cf70c69bd8b6f3b64b5bf3cfe04/6952061a893546a5882a88d1c80daf48), [478249bbfc0242838033e41fb093ce72](../../../eval_logs/51b4677905a11cf70c69bd8b6f3b64b5bf3cfe04/478249bbfc0242838033e41fb093ce72) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N029-research-N029/attachments/n029-cpu-checks/manifest.json](../../../diagnostics/N029-research-N029/attachments/n029-cpu-checks/manifest.json)
- [diagnostics/N029-research-N029/attachments/n029-synthetic-corrected/manifest.json](../../../diagnostics/N029-research-N029/attachments/n029-synthetic-corrected/manifest.json)
- [diagnostics/N029-research-N029/attachments/n029-design-review/manifest.json](../../../diagnostics/N029-research-N029/attachments/n029-design-review/manifest.json)
- [diagnostics/N029-research-N029/attachments/n029-prior-context/manifest.json](../../../diagnostics/N029-research-N029/attachments/n029-prior-context/manifest.json)
- [diagnostics/N029-research-N029/attachments/n029-onset-reflection/manifest.json](../../../diagnostics/N029-research-N029/attachments/n029-onset-reflection/manifest.json)
- [diagnostics/N029-research-N029/attachments/n029-timing-reflection/manifest.json](../../../diagnostics/N029-research-N029/attachments/n029-timing-reflection/manifest.json)
- [diagnostics/N029-research-N029/attachments/n029-completed-reflection/manifest.json](../../../diagnostics/N029-research-N029/attachments/n029-completed-reflection/manifest.json)
- [diagnostics/N029-engineer-E0026/attachments/n029-e-final-evidence/manifest.json](../../../diagnostics/N029-engineer-E0026/attachments/n029-e-final-evidence/manifest.json)

## Managed diagnostics

- [diagnostics/N029-engineer-E0026/records](../../../diagnostics/N029-engineer-E0026/records)
- [diagnostics/N029-research-v1/records](../../../diagnostics/N029-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
