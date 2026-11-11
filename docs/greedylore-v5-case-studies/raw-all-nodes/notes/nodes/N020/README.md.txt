# N020 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N017](../N017/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `9e6eb70cbc9034e1b360addddce39a20eab92b4e`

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
| research | `9e6eb70cbc9034e1b360addddce39a20eab92b4e` | regressed | real | current | [record](../../../attempts/9e6eb70cbc9034e1b360addddce39a20eab92b4e.json) | unavailable |
| engineering | `135036f3ee53003beaaefd8f21562dc2c0d3f8f3` | improved | real | current | [record](../../../attempts/135036f3ee53003beaaefd8f21562dc2c0d3f8f3.json) | [5ebb05d4735f41a8a1503c2c12959463](../../../eval_logs/135036f3ee53003beaaefd8f21562dc2c0d3f8f3/5ebb05d4735f41a8a1503c2c12959463) |
| engineering | `ed73f875dbb50a2e8da63fa2e7eae3106e094ea4` | improved | real | current | [record](../../../attempts/ed73f875dbb50a2e8da63fa2e7eae3106e094ea4.json) | [d7368b085eef442cb56f68087da91ad8](../../../eval_logs/ed73f875dbb50a2e8da63fa2e7eae3106e094ea4/d7368b085eef442cb56f68087da91ad8) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N020-research-N020/attachments/n020-selfcheck1/manifest.json](../../../diagnostics/N020-research-N020/attachments/n020-selfcheck1/manifest.json)
- [diagnostics/N020-research-N020/attachments/n020-temporal-scope/manifest.json](../../../diagnostics/N020-research-N020/attachments/n020-temporal-scope/manifest.json)
- [diagnostics/N020-engineer-E0018/attachments/n020-eng-selfchecks/manifest.json](../../../diagnostics/N020-engineer-E0018/attachments/n020-eng-selfchecks/manifest.json)
- [diagnostics/N020-engineer-E0018/attachments/n020-eng-final-audits/manifest.json](../../../diagnostics/N020-engineer-E0018/attachments/n020-eng-final-audits/manifest.json)
- [diagnostics/N020-engineer-E0018/attachments/n020-eng-final-reflection/manifest.json](../../../diagnostics/N020-engineer-E0018/attachments/n020-eng-final-reflection/manifest.json)

## Managed diagnostics

- [diagnostics/N020-engineer-E0018/records](../../../diagnostics/N020-engineer-E0018/records)
- [diagnostics/N020-research-v1/records](../../../diagnostics/N020-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
