# N009 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N006](../N006/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `aacc67cbd70e8f8832c90cd1e145e91905b4b3f5`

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
| research | `82155be2b83757e54ccf867e752bcc7b7e083d73` | crashed | real | current | [record](../../../attempts/82155be2b83757e54ccf867e752bcc7b7e083d73.json) | unavailable |
| research | `aacc67cbd70e8f8832c90cd1e145e91905b4b3f5` | regressed | real | current | [record](../../../attempts/aacc67cbd70e8f8832c90cd1e145e91905b4b3f5.json) | unavailable |
| engineering | `d31f5475ef00e6956685736955bdad868f7758db` | improved | real | current | [record](../../../attempts/d31f5475ef00e6956685736955bdad868f7758db.json) | [501e0fe7d71141db866041f2cc76451f](../../../eval_logs/d31f5475ef00e6956685736955bdad868f7758db/501e0fe7d71141db866041f2cc76451f) |
| engineering | `6c68717811495ddc3e1def00fa3a1ff174109d59` | improved | real | current | [record](../../../attempts/6c68717811495ddc3e1def00fa3a1ff174109d59.json) | [6d0a146575f2418e9e0f21a750e5daed](../../../eval_logs/6c68717811495ddc3e1def00fa3a1ff174109d59/6d0a146575f2418e9e0f21a750e5daed) |
| engineering | `ccc3d5457a18f83f792521322149fc6023bb3d36` | regressed | real | current | [record](../../../attempts/ccc3d5457a18f83f792521322149fc6023bb3d36.json) | [db41619ded6349ca94012e6afbad67cf](../../../eval_logs/ccc3d5457a18f83f792521322149fc6023bb3d36/db41619ded6349ca94012e6afbad67cf) |
| engineering | `89a7d435d683b416b0e25d835aa6bb03fadc07f4` | regressed | real | current | [record](../../../attempts/89a7d435d683b416b0e25d835aa6bb03fadc07f4.json) | [35044e33c4094807abb699d41ca7eaff](../../../eval_logs/89a7d435d683b416b0e25d835aa6bb03fadc07f4/35044e33c4094807abb699d41ca7eaff) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N009-research-N009/attachments/n009-selfcheck1/manifest.json](../../../diagnostics/N009-research-N009/attachments/n009-selfcheck1/manifest.json)
- [diagnostics/N009-research-N009/attachments/n009-diag-publication-infra/manifest.json](../../../diagnostics/N009-research-N009/attachments/n009-diag-publication-infra/manifest.json)
- [diagnostics/N009-research-N009/attachments/n009-selfcheck2/manifest.json](../../../diagnostics/N009-research-N009/attachments/n009-selfcheck2/manifest.json)
- [diagnostics/N009-engineer-E0009/attachments/n009-cpu-evidence/manifest.json](../../../diagnostics/N009-engineer-E0009/attachments/n009-cpu-evidence/manifest.json)
- [diagnostics/N009-engineer-E0009/attachments/n009-formal-metrics/manifest.json](../../../diagnostics/N009-engineer-E0009/attachments/n009-formal-metrics/manifest.json)
- [diagnostics/N009-engineer-E0009/attachments/n009-support-audit/manifest.json](../../../diagnostics/N009-engineer-E0009/attachments/n009-support-audit/manifest.json)

## Managed diagnostics

- [diagnostics/N009-engineer-E0009/records](../../../diagnostics/N009-engineer-E0009/records)
- [diagnostics/N009-research-v1/records](../../../diagnostics/N009-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
