# N016 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N000](../N000/README.md)

Research mode: EXPLORE

## Reports

Selected Research SHA: `872743cf2dfb575b9f117daa6ab6268142113966`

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
| research | `872743cf2dfb575b9f117daa6ab6268142113966` | regressed | real | current | [record](../../../attempts/872743cf2dfb575b9f117daa6ab6268142113966.json) | unavailable |
| engineering | `e1d53a5190a436e95832de56beaee70fc9fd6982` | improved | real | current | [record](../../../attempts/e1d53a5190a436e95832de56beaee70fc9fd6982.json) | [e94b61783a2641f7b09ffbaae7484b97](../../../eval_logs/e1d53a5190a436e95832de56beaee70fc9fd6982/e94b61783a2641f7b09ffbaae7484b97) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N016-research-N016/attachments/n016-cpu-checks/manifest.json](../../../diagnostics/N016-research-N016/attachments/n016-cpu-checks/manifest.json)
- [diagnostics/N016-research-N016/attachments/n016-diagnostic-infra/manifest.json](../../../diagnostics/N016-research-N016/attachments/n016-diagnostic-infra/manifest.json)
- [diagnostics/N016-research-N016/attachments/n016-development-findings/manifest.json](../../../diagnostics/N016-research-N016/attachments/n016-development-findings/manifest.json)
- [diagnostics/N016-research-N016/attachments/n016-status-interface/manifest.json](../../../diagnostics/N016-research-N016/attachments/n016-status-interface/manifest.json)
- [diagnostics/N016-engineer-E0015/attachments/n016-engineering-checks/manifest.json](../../../diagnostics/N016-engineer-E0015/attachments/n016-engineering-checks/manifest.json)
- [diagnostics/N016-engineer-E0015/attachments/n016-engineering-metrics/manifest.json](../../../diagnostics/N016-engineer-E0015/attachments/n016-engineering-metrics/manifest.json)
- [diagnostics/N016-engineer-E0015/attachments/n016-engineering-reflection/manifest.json](../../../diagnostics/N016-engineer-E0015/attachments/n016-engineering-reflection/manifest.json)

## Managed diagnostics

- [diagnostics/N016-engineer-E0015/records](../../../diagnostics/N016-engineer-E0015/records)
- [diagnostics/N016-research-v1/records](../../../diagnostics/N016-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
