# N017 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N015](../N015/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `2218bbc785acd7d30219fbc31313ad2a00aedf1d`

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
| research | `b5d4fe3c6cddc439b8401f131442aade47b41275` | crashed | real | current | [record](../../../attempts/b5d4fe3c6cddc439b8401f131442aade47b41275.json) | unavailable |
| research | `2218bbc785acd7d30219fbc31313ad2a00aedf1d` | regressed | real | current | [record](../../../attempts/2218bbc785acd7d30219fbc31313ad2a00aedf1d.json) | unavailable |
| engineering | `01414bf24c5b1696e3e180b507dd00a752f176f2` | improved | real | current | [record](../../../attempts/01414bf24c5b1696e3e180b507dd00a752f176f2.json) | [30397cd44ae44100b03415d389261983](../../../eval_logs/01414bf24c5b1696e3e180b507dd00a752f176f2/30397cd44ae44100b03415d389261983) |
| engineering | `8394f9d9132bf6f54e3118823b39943b99e90ae6` | improved | real | current | [record](../../../attempts/8394f9d9132bf6f54e3118823b39943b99e90ae6.json) | [65dcec418b2742a3aecb31c8f91e23ec](../../../eval_logs/8394f9d9132bf6f54e3118823b39943b99e90ae6/65dcec418b2742a3aecb31c8f91e23ec) |
| engineering | `20631e715a1b01caac54d3d272f995a8aaaf8242` | improved | real | current | [record](../../../attempts/20631e715a1b01caac54d3d272f995a8aaaf8242.json) | [2bd20706fe304cafac0ebd66241bcff4](../../../eval_logs/20631e715a1b01caac54d3d272f995a8aaaf8242/2bd20706fe304cafac0ebd66241bcff4) |
| engineering | `a2f26f1a15edb5ad6090adc8850a62ff0d7aec0d` | regressed | real | current | [record](../../../attempts/a2f26f1a15edb5ad6090adc8850a62ff0d7aec0d.json) | [24794df3997045b8b38ca264ef75727d](../../../eval_logs/a2f26f1a15edb5ad6090adc8850a62ff0d7aec0d/24794df3997045b8b38ca264ef75727d) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N017-research-N017/attachments/n017-selfcheck1/manifest.json](../../../diagnostics/N017-research-N017/attachments/n017-selfcheck1/manifest.json)
- [diagnostics/N017-research-N017/attachments/n017-dispatch-and-payload/manifest.json](../../../diagnostics/N017-research-N017/attachments/n017-dispatch-and-payload/manifest.json)
- [diagnostics/N017-research-N017/attachments/n017-selfcheck2/manifest.json](../../../diagnostics/N017-research-N017/attachments/n017-selfcheck2/manifest.json)
- [diagnostics/N017-research-N017/attachments/n017-reference-backend/manifest.json](../../../diagnostics/N017-research-N017/attachments/n017-reference-backend/manifest.json)
- [diagnostics/N017-research-N017/attachments/n017-reference-backend-corrected/manifest.json](../../../diagnostics/N017-research-N017/attachments/n017-reference-backend-corrected/manifest.json)
- [diagnostics/N017-research-N017/attachments/n017-eligibility-protocol/manifest.json](../../../diagnostics/N017-research-N017/attachments/n017-eligibility-protocol/manifest.json)
- [diagnostics/N017-engineer-E0016/attachments/n017-engineering-selfchecks/manifest.json](../../../diagnostics/N017-engineer-E0016/attachments/n017-engineering-selfchecks/manifest.json)
- [diagnostics/N017-engineer-E0016/attachments/n017-engineering-formal-reflection/manifest.json](../../../diagnostics/N017-engineer-E0016/attachments/n017-engineering-formal-reflection/manifest.json)

## Managed diagnostics

- [diagnostics/N017-engineer-E0016/records](../../../diagnostics/N017-engineer-E0016/records)
- [diagnostics/N017-research-v1/records](../../../diagnostics/N017-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
