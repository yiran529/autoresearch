# N031 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N024](../N024/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `9c4bc15ded28a85afd3799708f287f0596204b0c`

- [spec.md](spec.md)
- [evaluation.md](evaluation.md)
- [handover.json](handover.json)
- Latest research Analysis: [research_analysis_v2.md](research_analysis_v2.md)
  - Full frozen record: [research_analysis_v2.json](research_analysis_v2.json)
- Latest engineering Analysis: [engineering_analysis_v1.md](engineering_analysis_v1.md)
  - Full frozen record: [engineering_analysis_v1.json](engineering_analysis_v1.json)

## Code and evaluation history

Code lives in the run/repo Git repository, not in a retired agent directory. From any worktree of this run, use `git show <SHA>:<file>` or `git diff <Research-SHA> <Engineering-SHA> -- <file>`. The current checked-out HEAD may differ from the candidate below.

The selected Research SHA is the frozen Engineering anchor. All Research candidates, including archived attempts and grader errors, remain evidence; tune rows do not count toward formal Research selection.

| Mode | Candidate SHA | Status | Budget | Visibility | Attempt | Runs |
| --- | --- | --- | --- | --- | --- | --- |
| research | `9c4bc15ded28a85afd3799708f287f0596204b0c` | regressed | real | current | [record](../../../attempts/9c4bc15ded28a85afd3799708f287f0596204b0c.json) | unavailable |
| engineering | `ccfcfd58accb20c67e4f6a74550421726cb8920c` | improved | real | current | [record](../../../attempts/ccfcfd58accb20c67e4f6a74550421726cb8920c.json) | [4d0b613130414bcebbee7d2ca551cee6](../../../eval_logs/ccfcfd58accb20c67e4f6a74550421726cb8920c/4d0b613130414bcebbee7d2ca551cee6) |
| engineering | `0d8b2a6f6f1041617d23ddf4f2c15aa221ab4036` | improved | real | current | [record](../../../attempts/0d8b2a6f6f1041617d23ddf4f2c15aa221ab4036.json) | [d63b4ecb2b1240019aefdfb3c0e0b65b](../../../eval_logs/0d8b2a6f6f1041617d23ddf4f2c15aa221ab4036/d63b4ecb2b1240019aefdfb3c0e0b65b) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N031-research-N031/attachments/n031-literature/manifest.json](../../../diagnostics/N031-research-N031/attachments/n031-literature/manifest.json)
- [diagnostics/N031-research-N031/attachments/n031-cpu-checks/manifest.json](../../../diagnostics/N031-research-N031/attachments/n031-cpu-checks/manifest.json)
- [diagnostics/N031-research-N031/attachments/n031-infra-record/manifest.json](../../../diagnostics/N031-research-N031/attachments/n031-infra-record/manifest.json)
- [diagnostics/N031-research-N031/attachments/n031-locked-probes/manifest.json](../../../diagnostics/N031-research-N031/attachments/n031-locked-probes/manifest.json)
- [diagnostics/N031-research-N031/attachments/n031-support-budget/manifest.json](../../../diagnostics/N031-research-N031/attachments/n031-support-budget/manifest.json)
- [diagnostics/N031-research-N031/attachments/n031-support-budget-clarified/manifest.json](../../../diagnostics/N031-research-N031/attachments/n031-support-budget-clarified/manifest.json)
- [diagnostics/N031-research-N031/attachments/n031-closure/manifest.json](../../../diagnostics/N031-research-N031/attachments/n031-closure/manifest.json)
- [diagnostics/N031-research-N031/attachments/n031-recovery-alignment-plan/manifest.json](../../../diagnostics/N031-research-N031/attachments/n031-recovery-alignment-plan/manifest.json)
- [diagnostics/N031-research-N031/attachments/n031-recovery-onset-reflection/manifest.json](../../../diagnostics/N031-research-N031/attachments/n031-recovery-onset-reflection/manifest.json)
- [diagnostics/N031-research-N031/attachments/n031-recovery-stage-reflection/manifest.json](../../../diagnostics/N031-research-N031/attachments/n031-recovery-stage-reflection/manifest.json)
- [diagnostics/N031-research-N031/attachments/n031-recovery-development-reflection/manifest.json](../../../diagnostics/N031-research-N031/attachments/n031-recovery-development-reflection/manifest.json)
- [diagnostics/N031-engineer-E0028/attachments/n031-e0028-decoder-reflection/manifest.json](../../../diagnostics/N031-engineer-E0028/attachments/n031-e0028-decoder-reflection/manifest.json)
- [diagnostics/N031-engineer-E0028/attachments/n031-e0028-binary-reflection/manifest.json](../../../diagnostics/N031-engineer-E0028/attachments/n031-e0028-binary-reflection/manifest.json)
- [diagnostics/N031-engineer-E0028/attachments/n031-e0028-unroll-reflection/manifest.json](../../../diagnostics/N031-engineer-E0028/attachments/n031-e0028-unroll-reflection/manifest.json)

## Managed diagnostics

- [diagnostics/N031-engineer-E0028/records](../../../diagnostics/N031-engineer-E0028/records)
- [diagnostics/N031-research-v1/records](../../../diagnostics/N031-research-v1/records)
- [diagnostics/N031-research-v2/records](../../../diagnostics/N031-research-v2/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
