# N019 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N016](../N016/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `46277aadaeef254ee3dbb0b9c9f6c3e6a97a342c`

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
| research | `46277aadaeef254ee3dbb0b9c9f6c3e6a97a342c` | regressed | real | current | [record](../../../attempts/46277aadaeef254ee3dbb0b9c9f6c3e6a97a342c.json) | unavailable |
| engineering | `1658b5fe6e6306cc9498ed46da585517fb797a2f` | improved | real | current | [record](../../../attempts/1658b5fe6e6306cc9498ed46da585517fb797a2f.json) | [37d9cdeafa1d4f77ad74a9e2c1f23b99](../../../eval_logs/1658b5fe6e6306cc9498ed46da585517fb797a2f/37d9cdeafa1d4f77ad74a9e2c1f23b99) |
| engineering | `04181280fa6947fda9bbfdd95526866fe403dfb3` | improved | real | current | [record](../../../attempts/04181280fa6947fda9bbfdd95526866fe403dfb3.json) | [0bb9b25abe1f456fa22f703a269971ef](../../../eval_logs/04181280fa6947fda9bbfdd95526866fe403dfb3/0bb9b25abe1f456fa22f703a269971ef) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N019-research-N019/attachments/n019-cpu-checks/manifest.json](../../../diagnostics/N019-research-N019/attachments/n019-cpu-checks/manifest.json)
- [diagnostics/N019-research-N019/attachments/n019-cuda-findings/manifest.json](../../../diagnostics/N019-research-N019/attachments/n019-cuda-findings/manifest.json)
- [diagnostics/N019-research-N019/attachments/n019-development-analysis/manifest.json](../../../diagnostics/N019-research-N019/attachments/n019-development-analysis/manifest.json)
- [diagnostics/N019-research-N019/attachments/n019-development-reflection/manifest.json](../../../diagnostics/N019-research-N019/attachments/n019-development-reflection/manifest.json)
- [diagnostics/N019-engineer-E0017/attachments/n019-e-reflection/manifest.json](../../../diagnostics/N019-engineer-E0017/attachments/n019-e-reflection/manifest.json)
- [diagnostics/N019-engineer-E0017/attachments/n019-e-reflection-v2/manifest.json](../../../diagnostics/N019-engineer-E0017/attachments/n019-e-reflection-v2/manifest.json)

## Managed diagnostics

- [diagnostics/N019-engineer-E0017/records](../../../diagnostics/N019-engineer-E0017/records)
- [diagnostics/N019-research-v1/records](../../../diagnostics/N019-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
