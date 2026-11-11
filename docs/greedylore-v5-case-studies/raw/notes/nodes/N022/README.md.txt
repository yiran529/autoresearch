# N022 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N019](../N019/README.md)

Research mode: EXPLORE

## Reports

Selected Research SHA: `efa276e33a9488a7215391dac5be600c2c3a2379`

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
| research | `a828a159ff3f99ebb9bed41bf6f9c7aaf910a82a` | crashed | real | current | [record](../../../attempts/a828a159ff3f99ebb9bed41bf6f9c7aaf910a82a.json) | unavailable |
| research | `efa276e33a9488a7215391dac5be600c2c3a2379` | regressed | real | current | [record](../../../attempts/efa276e33a9488a7215391dac5be600c2c3a2379.json) | unavailable |
| engineering | `8cec48b5e58e89139ba368bfaae98817a475502f` | improved | real | current | [record](../../../attempts/8cec48b5e58e89139ba368bfaae98817a475502f.json) | [ed2d4552ae544e5fbdd13c17ff2f1f93](../../../eval_logs/8cec48b5e58e89139ba368bfaae98817a475502f/ed2d4552ae544e5fbdd13c17ff2f1f93) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N022-research-N022/attachments/n022-initial-harness/manifest.json](../../../diagnostics/N022-research-N022/attachments/n022-initial-harness/manifest.json)
- [diagnostics/N022-research-N022/attachments/n022-cpu-checks/manifest.json](../../../diagnostics/N022-research-N022/attachments/n022-cpu-checks/manifest.json)
- [diagnostics/N022-research-N022/attachments/n022-corrective-checks/manifest.json](../../../diagnostics/N022-research-N022/attachments/n022-corrective-checks/manifest.json)
- [diagnostics/N022-research-N022/attachments/n022-development-reflection/manifest.json](../../../diagnostics/N022-research-N022/attachments/n022-development-reflection/manifest.json)
- [diagnostics/N022-engineer-E0020/attachments/n022-e-scale-reflection/manifest.json](../../../diagnostics/N022-engineer-E0020/attachments/n022-e-scale-reflection/manifest.json)
- [diagnostics/N022-engineer-E0020/attachments/n022-e-final-reflection/manifest.json](../../../diagnostics/N022-engineer-E0020/attachments/n022-e-final-reflection/manifest.json)

## Managed diagnostics

- [diagnostics/N022-engineer-E0020/records](../../../diagnostics/N022-engineer-E0020/records)
- [diagnostics/N022-research-v1/records](../../../diagnostics/N022-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
