# N006 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N004](../N004/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `0d9f3fb5b821825c20446427ccbd9f137a18c27a`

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
| research | `46cbac9206d8e513c2b07c1edf4e77af71ed5662` | crashed | real | current | [record](../../../attempts/46cbac9206d8e513c2b07c1edf4e77af71ed5662.json) | unavailable |
| research | `0d9f3fb5b821825c20446427ccbd9f137a18c27a` | regressed | real | current | [record](../../../attempts/0d9f3fb5b821825c20446427ccbd9f137a18c27a.json) | unavailable |
| engineering | `bd6c0b686a2962d8e07210e43b36c71531052304` | improved | real | current | [record](../../../attempts/bd6c0b686a2962d8e07210e43b36c71531052304.json) | [5ab03bed76044841b1e0b31ebde8766d](../../../eval_logs/bd6c0b686a2962d8e07210e43b36c71531052304/5ab03bed76044841b1e0b31ebde8766d) |
| engineering | `1ffa9c759efd0e954c9204008968f0fb5008e1ff` | improved | real | current | [record](../../../attempts/1ffa9c759efd0e954c9204008968f0fb5008e1ff.json) | [de0795072f0d49e884fc647eeb8bf35b](../../../eval_logs/1ffa9c759efd0e954c9204008968f0fb5008e1ff/de0795072f0d49e884fc647eeb8bf35b) |
| engineering | `e238d8142b5e65aa5672c3a81bbc24130a3f8e34` | regressed | real | current | [record](../../../attempts/e238d8142b5e65aa5672c3a81bbc24130a3f8e34.json) | [3a4bdfa7cad246879ebeafd4bcbc436c](../../../eval_logs/e238d8142b5e65aa5672c3a81bbc24130a3f8e34/3a4bdfa7cad246879ebeafd4bcbc436c) |
| engineering | `7a25166ed96b07740b6b90c9f274c51fa4a765ac` | regressed | real | current | [record](../../../attempts/7a25166ed96b07740b6b90c9f274c51fa4a765ac.json) | [9fb239a1e8c44ad6b51dc3a43be64ea6](../../../eval_logs/7a25166ed96b07740b6b90c9f274c51fa4a765ac/9fb239a1e8c44ad6b51dc3a43be64ea6) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N006-research-N006/attachments/n006-selfcheck1/manifest.json](../../../diagnostics/N006-research-N006/attachments/n006-selfcheck1/manifest.json)
- [diagnostics/N006-research-N006/attachments/n006-diag-infra/manifest.json](../../../diagnostics/N006-research-N006/attachments/n006-diag-infra/manifest.json)
- [diagnostics/N006-research-N006/attachments/n006-selfcheck2/manifest.json](../../../diagnostics/N006-research-N006/attachments/n006-selfcheck2/manifest.json)
- [diagnostics/N006-engineer-E0007/attachments/n006-engineering-evidence/manifest.json](../../../diagnostics/N006-engineer-E0007/attachments/n006-engineering-evidence/manifest.json)

## Managed diagnostics

- [diagnostics/N006-engineer-E0007/records](../../../diagnostics/N006-engineer-E0007/records)
- [diagnostics/N006-research-v1/records](../../../diagnostics/N006-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
