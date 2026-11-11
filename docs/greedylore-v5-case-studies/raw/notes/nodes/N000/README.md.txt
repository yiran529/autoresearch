# N000 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: Root

Research mode: —

## Reports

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
| research | `5b9a4b0b3276d8e0a4ec4eda1df4ba640db1088e` | improved | real | current | [record](../../../attempts/5b9a4b0b3276d8e0a4ec4eda1df4ba640db1088e.json) | [f15900495f44424692e156e5789d9b0f](../../../eval_logs/5b9a4b0b3276d8e0a4ec4eda1df4ba640db1088e/f15900495f44424692e156e5789d9b0f) |
| engineering | `5cb52c9cbad3ae9681c7ef5383951cd302d7f652` | improved | real | current | [record](../../../attempts/5cb52c9cbad3ae9681c7ef5383951cd302d7f652.json) | [d21a51f5690740a086affa02d83ad5ea](../../../eval_logs/5cb52c9cbad3ae9681c7ef5383951cd302d7f652/d21a51f5690740a086affa02d83ad5ea) |
| engineering | `d885e90de5b1991518b206183a1606dcb48871bc` | regressed | real | current | [record](../../../attempts/d885e90de5b1991518b206183a1606dcb48871bc.json) | [7f1fcf4a51c24de390357d8e8e74db7c](../../../eval_logs/d885e90de5b1991518b206183a1606dcb48871bc/7f1fcf4a51c24de390357d8e8e74db7c) |
| engineering | `91d446f3e87139df100d1979cfe0f23fcd8eae26` | improved | real | current | [record](../../../attempts/91d446f3e87139df100d1979cfe0f23fcd8eae26.json) | [d6788fe776ac4b6d97fc1b6a3862c6b3](../../../eval_logs/91d446f3e87139df100d1979cfe0f23fcd8eae26/d6788fe776ac4b6d97fc1b6a3862c6b3) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N000-engineer-E0001/attachments/runtime-selfcheck/manifest.json](../../../diagnostics/N000-engineer-E0001/attachments/runtime-selfcheck/manifest.json)
- [diagnostics/N000-engineer-E0001/attachments/semantic-selfcheck/manifest.json](../../../diagnostics/N000-engineer-E0001/attachments/semantic-selfcheck/manifest.json)
- [diagnostics/N000-engineer-E0001/attachments/semantic-final/manifest.json](../../../diagnostics/N000-engineer-E0001/attachments/semantic-final/manifest.json)
- [diagnostics/N000-engineer-E0001/attachments/engineering-history/manifest.json](../../../diagnostics/N000-engineer-E0001/attachments/engineering-history/manifest.json)

## Managed diagnostics

- [diagnostics/N000-engineer-E0001/records](../../../diagnostics/N000-engineer-E0001/records)
- [diagnostics/N000-engineer-E0001/workspace](../../../diagnostics/N000-engineer-E0001/workspace)
- [diagnostics/N000-research-v1/records](../../../diagnostics/N000-research-v1/records)
- [diagnostics/N000-research-v1/workspace](../../../diagnostics/N000-research-v1/workspace)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
