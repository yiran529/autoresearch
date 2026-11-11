# N004 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N000](../N000/README.md)

Research mode: EXPLORE

## Reports

Selected Research SHA: `36c654c06d5b3b0830444257cf26ee3e7a29c372`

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
| research | `d1de6aaa21306367d9da838d71fa8dbd85ce5d4d` | crashed | real | current | [record](../../../attempts/d1de6aaa21306367d9da838d71fa8dbd85ce5d4d.json) | unavailable |
| research | `36c654c06d5b3b0830444257cf26ee3e7a29c372` | regressed | real | current | [record](../../../attempts/36c654c06d5b3b0830444257cf26ee3e7a29c372.json) | unavailable |
| engineering | `8d44278ae572e34f57f09441ddbb8daab19101f2` | improved | real | current | [record](../../../attempts/8d44278ae572e34f57f09441ddbb8daab19101f2.json) | [0deaef69dc4146b394924e26bdc90318](../../../eval_logs/8d44278ae572e34f57f09441ddbb8daab19101f2/0deaef69dc4146b394924e26bdc90318) |
| engineering | `44be57d010414723acf5e5c7045894d9fffc0972` | improved | real | current | [record](../../../attempts/44be57d010414723acf5e5c7045894d9fffc0972.json) | [9ea2e979af0a4b46bb026e1a91a81668](../../../eval_logs/44be57d010414723acf5e5c7045894d9fffc0972/9ea2e979af0a4b46bb026e1a91a81668) |
| engineering | `d9019a8c82460b9cf92b2fd4caa54dc3f68b43ec` | improved | real | current | [record](../../../attempts/d9019a8c82460b9cf92b2fd4caa54dc3f68b43ec.json) | [18ecd90de55a4a279ac1e77e4feb2ac7](../../../eval_logs/d9019a8c82460b9cf92b2fd4caa54dc3f68b43ec/18ecd90de55a4a279ac1e77e4feb2ac7) |
| engineering | `95d9cd2d2c28c7118786cbe1980c90e38fd2af8f` | improved | real | current | [record](../../../attempts/95d9cd2d2c28c7118786cbe1980c90e38fd2af8f.json) | [72ff238fe14a4f9fabe83cccf8107cc0](../../../eval_logs/95d9cd2d2c28c7118786cbe1980c90e38fd2af8f/72ff238fe14a4f9fabe83cccf8107cc0) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N004-research-N004/attachments/n004-selfcheck1/manifest.json](../../../diagnostics/N004-research-N004/attachments/n004-selfcheck1/manifest.json)
- [diagnostics/N004-research-N004/attachments/n004-diag-infra/manifest.json](../../../diagnostics/N004-research-N004/attachments/n004-diag-infra/manifest.json)
- [diagnostics/N004-research-N004/attachments/n004-selfcheck2/manifest.json](../../../diagnostics/N004-research-N004/attachments/n004-selfcheck2/manifest.json)
- [diagnostics/N004-engineer-E0005/attachments/n004-engineering-selfchecks/manifest.json](../../../diagnostics/N004-engineer-E0005/attachments/n004-engineering-selfchecks/manifest.json)
- [diagnostics/N004-engineer-E0005/attachments/n004-engineering-metrics/manifest.json](../../../diagnostics/N004-engineer-E0005/attachments/n004-engineering-metrics/manifest.json)
- [diagnostics/N004-engineer-E0005/attachments/n004-engineering-metrics-corrected/manifest.json](../../../diagnostics/N004-engineer-E0005/attachments/n004-engineering-metrics-corrected/manifest.json)

## Managed diagnostics

- [diagnostics/N004-engineer-E0005/records](../../../diagnostics/N004-engineer-E0005/records)
- [diagnostics/N004-research-v1/records](../../../diagnostics/N004-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
