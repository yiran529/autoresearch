# N001 artifact index

Start here. Links point to persistent shared files; producer worktrees may have retired.

Parent: [N000](../N000/README.md)

Research mode: REFINE

## Reports

Selected Research SHA: `91a6bb8666216f284a8a684c575f6d0d8b4e9790`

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
| research | `4439d53973ee24b69f0e3d8d051599827c00ad11` | crashed | real | current | [record](../../../attempts/4439d53973ee24b69f0e3d8d051599827c00ad11.json) | unavailable |
| research | `f45cc0b18cb9ee66689f8137a8377c6787c78d72` | crashed | real | current | [record](../../../attempts/f45cc0b18cb9ee66689f8137a8377c6787c78d72.json) | unavailable |
| research | `91a6bb8666216f284a8a684c575f6d0d8b4e9790` | regressed | real | current | [record](../../../attempts/91a6bb8666216f284a8a684c575f6d0d8b4e9790.json) | unavailable |
| engineering | `2d8c7db924e75fc0f719a70fa3cd400d2a53484c` | improved | real | current | [record](../../../attempts/2d8c7db924e75fc0f719a70fa3cd400d2a53484c.json) | [50ab30c19e6a4c15af4ee58f45bea3ca](../../../eval_logs/2d8c7db924e75fc0f719a70fa3cd400d2a53484c/50ab30c19e6a4c15af4ee58f45bea3ca) |
| engineering | `07d3f904b1d6b05c8c4c68089cef7a1fc4f9c500` | improved | real | current | [record](../../../attempts/07d3f904b1d6b05c8c4c68089cef7a1fc4f9c500.json) | [d6425f5cc7bd4936bbcbfcefa8c10f74](../../../eval_logs/07d3f904b1d6b05c8c4c68089cef7a1fc4f9c500/d6425f5cc7bd4936bbcbfcefa8c10f74) |
| engineering | `4f611b36131f7f73e3fec1ef241f1fc3c61d756c` | improved | real | current | [record](../../../attempts/4f611b36131f7f73e3fec1ef241f1fc3c61d756c.json) | [7d99fd96e43f46dabefea252da85af27](../../../eval_logs/4f611b36131f7f73e3fec1ef241f1fc3c61d756c/7d99fd96e43f46dabefea252da85af27) |

## Supporting evidence

Attachments are agent-provided files, not host-verified executions. Use their manifest for author, code SHA and content hashes.
- [diagnostics/N001-research-N001/attachments/n001-selfcheck1/manifest.json](../../../diagnostics/N001-research-N001/attachments/n001-selfcheck1/manifest.json)
- [diagnostics/N001-research-N001/attachments/n001-selfcheck2/manifest.json](../../../diagnostics/N001-research-N001/attachments/n001-selfcheck2/manifest.json)
- [diagnostics/N001-research-N001/attachments/n001-selfcheck3/manifest.json](../../../diagnostics/N001-research-N001/attachments/n001-selfcheck3/manifest.json)
- [diagnostics/N001-engineer-E0002/attachments/n001-runtime-cpu/manifest.json](../../../diagnostics/N001-engineer-E0002/attachments/n001-runtime-cpu/manifest.json)
- [diagnostics/N001-engineer-E0002/attachments/n001-final-checks/manifest.json](../../../diagnostics/N001-engineer-E0002/attachments/n001-final-checks/manifest.json)
- [diagnostics/N001-engineer-E0002/attachments/n001-engineering-history/manifest.json](../../../diagnostics/N001-engineer-E0002/attachments/n001-engineering-history/manifest.json)

## Managed diagnostics

- [diagnostics/N001-engineer-E0002/records](../../../diagnostics/N001-engineer-E0002/records)
- [diagnostics/N001-research-v1/records](../../../diagnostics/N001-research-v1/records)

Workspace code/evidence are fixed session inputs; experiments/results are working files. For a completed diagnostic, prefer its immutable records/<request-id>/ copy. Do not use historical source_worktree paths as code recovery locations.
