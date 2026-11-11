# N011 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N000](../N000/README.md)

Research mode: EXPLORE

## Reports

Selected Research SHA: `bc2b7ab9c145fd6437b56933bc123fc9220f9d56`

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
| research | `e1f37f2ed59196b94f94bcdaefa5b5703320d58f` | crashed | real | current | [record](../../../attempts/e1f37f2ed59196b94f94bcdaefa5b5703320d58f.json) | unavailable |
| research | `bc2b7ab9c145fd6437b56933bc123fc9220f9d56` | regressed | real | current | [record](../../../attempts/bc2b7ab9c145fd6437b56933bc123fc9220f9d56.json) | unavailable |
| engineering | `46f24d6e0b393a5ed80fd5bf61da501e93bf961e` | improved | real | current | [record](../../../attempts/46f24d6e0b393a5ed80fd5bf61da501e93bf961e.json) | [d2869655a779485d8b65a5015482e5e2](../../../eval_logs/46f24d6e0b393a5ed80fd5bf61da501e93bf961e/d2869655a779485d8b65a5015482e5e2) |
| engineering | `ffe8eb4c0513c6dd4c4ad26558fc11399354ae18` | improved | real | current | [record](../../../attempts/ffe8eb4c0513c6dd4c4ad26558fc11399354ae18.json) | [a4b55feec7c24eae913f747032362148](../../../eval_logs/ffe8eb4c0513c6dd4c4ad26558fc11399354ae18/a4b55feec7c24eae913f747032362148) |
| engineering | `a098686007211a02d1bf0deb97def03acf1bd06c` | improved | real | current | [record](../../../attempts/a098686007211a02d1bf0deb97def03acf1bd06c.json) | [08da1cf79e9341d0bb3b5ded92581620](../../../eval_logs/a098686007211a02d1bf0deb97def03acf1bd06c/08da1cf79e9341d0bb3b5ded92581620) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N011-research-N011/attachments/n011-cpu-checks/manifest.json](../../../diagnostics/N011-research-N011/attachments/n011-cpu-checks/manifest.json)
- [diagnostics/N011-research-N011/attachments/n011-corrected-checks/manifest.json](../../../diagnostics/N011-research-N011/attachments/n011-corrected-checks/manifest.json)
- [diagnostics/N011-research-N011/attachments/n011-infra-and-payload/manifest.json](../../../diagnostics/N011-research-N011/attachments/n011-infra-and-payload/manifest.json)
- [diagnostics/N011-research-N011/attachments/n011-contraction-check/manifest.json](../../../diagnostics/N011-research-N011/attachments/n011-contraction-check/manifest.json)
- [diagnostics/N011-research-N011/attachments/n011-ieee-checks/manifest.json](../../../diagnostics/N011-research-N011/attachments/n011-ieee-checks/manifest.json)
- [diagnostics/N011-research-N011/attachments/n011-fresh-probe-plan/manifest.json](../../../diagnostics/N011-research-N011/attachments/n011-fresh-probe-plan/manifest.json)
- [diagnostics/N011-research-N011/attachments/n011-timing-interpretation/manifest.json](../../../diagnostics/N011-research-N011/attachments/n011-timing-interpretation/manifest.json)
- [diagnostics/N011-research-N011/attachments/n011-status-response-limit/manifest.json](../../../diagnostics/N011-research-N011/attachments/n011-status-response-limit/manifest.json)
- [diagnostics/N011-engineer-E0012/attachments/n011-engineering-cpu-evidence/manifest.json](../../../diagnostics/N011-engineer-E0012/attachments/n011-engineering-cpu-evidence/manifest.json)
- [diagnostics/N011-engineer-E0012/attachments/n011-engineering-reflections/manifest.json](../../../diagnostics/N011-engineer-E0012/attachments/n011-engineering-reflections/manifest.json)
- [diagnostics/N011-engineer-E0012/attachments/n011-engineering-final-reflection/manifest.json](../../../diagnostics/N011-engineer-E0012/attachments/n011-engineering-final-reflection/manifest.json)

## Managed diagnostics

- [diagnostics/N011-engineer-E0012/records](../../../diagnostics/N011-engineer-E0012/records)
- [diagnostics/N011-research-v1/records](../../../diagnostics/N011-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
