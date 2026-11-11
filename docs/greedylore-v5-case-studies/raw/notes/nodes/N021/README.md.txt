# N021 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N019](../N019/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `44418c701d22a8c33e25476e88de7a5d7f1da95d`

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
| research | `44418c701d22a8c33e25476e88de7a5d7f1da95d` | regressed | real | current | [record](../../../attempts/44418c701d22a8c33e25476e88de7a5d7f1da95d.json) | unavailable |
| engineering | `87f7b32e01eb590dcf0a2895a74c4bfb9fa0f83b` | improved | real | current | [record](../../../attempts/87f7b32e01eb590dcf0a2895a74c4bfb9fa0f83b.json) | [75fdf56413094992b1d0428a7dad9a27](../../../eval_logs/87f7b32e01eb590dcf0a2895a74c4bfb9fa0f83b/75fdf56413094992b1d0428a7dad9a27) |
| engineering | `ab2a963f2c27f1c109446ecfa0fc18cf9ff2cdba` | improved | real | current | [record](../../../attempts/ab2a963f2c27f1c109446ecfa0fc18cf9ff2cdba.json) | [54faa9214a524d10b7835f359c43cc57](../../../eval_logs/ab2a963f2c27f1c109446ecfa0fc18cf9ff2cdba/54faa9214a524d10b7835f359c43cc57) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N021-research-N021/attachments/n021-cpu-checks/manifest.json](../../../diagnostics/N021-research-N021/attachments/n021-cpu-checks/manifest.json)
- [diagnostics/N021-research-N021/attachments/n021-runtime-findings/manifest.json](../../../diagnostics/N021-research-N021/attachments/n021-runtime-findings/manifest.json)
- [diagnostics/N021-research-N021/attachments/n021-probe-plan/manifest.json](../../../diagnostics/N021-research-N021/attachments/n021-probe-plan/manifest.json)
- [diagnostics/N021-research-N021/attachments/n021-global-probe-plan/manifest.json](../../../diagnostics/N021-research-N021/attachments/n021-global-probe-plan/manifest.json)
- [diagnostics/N021-research-N021/attachments/n021-development-reflection/manifest.json](../../../diagnostics/N021-research-N021/attachments/n021-development-reflection/manifest.json)
- [diagnostics/N021-engineer-E0019/attachments/n021-e-packing-reflection/manifest.json](../../../diagnostics/N021-engineer-E0019/attachments/n021-e-packing-reflection/manifest.json)
- [diagnostics/N021-engineer-E0019/attachments/n021-e-decoder-reflection/manifest.json](../../../diagnostics/N021-engineer-E0019/attachments/n021-e-decoder-reflection/manifest.json)

## Managed diagnostics

- [diagnostics/N021-engineer-E0019/records](../../../diagnostics/N021-engineer-E0019/records)
- [diagnostics/N021-research-v1/records](../../../diagnostics/N021-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
