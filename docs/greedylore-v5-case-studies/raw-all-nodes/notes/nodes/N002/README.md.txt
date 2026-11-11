# N002 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N000](../N000/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `adf6bf321d6b4a4d26ff5f3972081b919e92619f`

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
| research | `adf6bf321d6b4a4d26ff5f3972081b919e92619f` | regressed | real | current | [record](../../../attempts/adf6bf321d6b4a4d26ff5f3972081b919e92619f.json) | unavailable |
| engineering | `fee01e9f6834815b25af6a5d73fe842b2704afb9` | improved | real | current | [record](../../../attempts/fee01e9f6834815b25af6a5d73fe842b2704afb9.json) | [97964baa1cd2498b9886f5a364331493](../../../eval_logs/fee01e9f6834815b25af6a5d73fe842b2704afb9/97964baa1cd2498b9886f5a364331493) |
| engineering | `160d4825b94ecd32464164fe3bf1669391e4c393` | regressed | real | current | [record](../../../attempts/160d4825b94ecd32464164fe3bf1669391e4c393.json) | [e8a1a438694c4ec8bd2622f903f26010](../../../eval_logs/160d4825b94ecd32464164fe3bf1669391e4c393/e8a1a438694c4ec8bd2622f903f26010) |
| engineering | `0b7131cb3e312545001eaf01d54dcabeb51d8933` | improved | real | current | [record](../../../attempts/0b7131cb3e312545001eaf01d54dcabeb51d8933.json) | [5d5de785026d4bdd88391ca3775a0448](../../../eval_logs/0b7131cb3e312545001eaf01d54dcabeb51d8933/5d5de785026d4bdd88391ca3775a0448) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N002-research-N002/attachments/n002-selfcheck1/manifest.json](../../../diagnostics/N002-research-N002/attachments/n002-selfcheck1/manifest.json)
- [diagnostics/N002-research-N002/attachments/n002-diagnostic-infra/manifest.json](../../../diagnostics/N002-research-N002/attachments/n002-diagnostic-infra/manifest.json)
- [diagnostics/N002-engineer-E0003/attachments/n002-v5-engineering-history/manifest.json](../../../diagnostics/N002-engineer-E0003/attachments/n002-v5-engineering-history/manifest.json)

## Managed diagnostics

- [diagnostics/N002-engineer-E0003/records](../../../diagnostics/N002-engineer-E0003/records)
- [diagnostics/N002-research-v1/records](../../../diagnostics/N002-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
