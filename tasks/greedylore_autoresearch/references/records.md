# Research records and outputs

Browse the public records permitted by your session according to the current question. The host supplies your Node, role and fixed code anchor. Paths below are relative to the run's public root.

## Current nodes

| Path | Responsibility |
|---|---|
| `notes/nodes/Nxxx/research.json` | Initial question and Parent in `origin`; iteration designs, decisions, results and candidate selection |
| `notes/nodes/Nxxx/analysis.json` | Independent Analyzer's assessment, findings, sources and open questions; the research handoff |
| `notes/nodes/Nxxx/engineering.json` | Engineer's implementation findings and limitations |
| `notes/nodes/Nxxx/executions/<id>/execution.json` | Host-recorded Researcher runs, Analyzer/Engineer diagnostics and Engineering timing: identity, state, result and output locations |
| `notes/nodes/Nxxx/attachments/<agent>/<request>/` | Manually archived supporting files and their manifest |
| `notes/nodes/Nxxx/README.md`, `evaluation.md` | Host-derived navigation and evaluation summaries |
| An execution's `outputs/` | Files produced by that task; follow the execution record for metrics, logs and checkpoint metadata |
| `notes/research_summary.md`, `notes/engineering_summary.md`, `notes/wisdom.md` | Cross-node progress and reusable knowledge, linked to original analyses |

Use the run's Git history or supplied fixed-SHA snapshots for code. Record research interpretation and continue/revise/stop reasoning in the research journal. The host publishes Analysis directly and keeps revision history; no separate handover or evidence manifest is submitted.

## Historical nodes

Older nodes may retain `spec.md`, `handover.json`, versioned Analysis Markdown/JSON, `.evidence.json` siblings, and outputs under `eval_logs/` or `research_diagnostics/`. Follow their saved references as needed; do not rewrite them into the current format.

## Detailed access

Follow record references when details affect your judgment. Managed outputs are archived by the host; preserve needed files from temporary workspaces using the evidence archive command. Checkpoint metadata and authorized tensor access are distinct; use the role's managed diagnostic interface for tensors. Shared execution and archive limits are in `workflow_rules.md`.
