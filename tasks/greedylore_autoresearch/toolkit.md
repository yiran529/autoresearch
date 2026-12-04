# AutoResearch toolkit

Use the active role prompt and saved Run policy. The host publishes this directory under `notes/toolkit/`.

| Need | Reference |
|---|---|
| Shared execution rules, including the 1800-second wait and request recovery | [Execution protocol](workflow_rules.md) |
| Researcher registration, budgets, code binding and Final recovery | [Researcher supplement](workflow_research.md) |
| Run commands and request examples | [Researcher guide](references/research_commands.md), [Engineer guide](references/engineer_commands.md) |
| Workloads, U, communication and quality gates, timing declaration and telemetry | [Evaluation reference](references/evaluation_tasks.md) |
| Locate current and historical results, analyses and execution evidence | [Research records](references/records.md) |
| Correctness and optional method references | [Correctness criteria](references/semantic_criteria.md), [Algorithm construction](references/algorithm_construction.md) |
| Declare a candidate or register a Research question | [Submission template](templates/submission.yaml), [Registration template](templates/research_origin.json) |
| Data and checkpoint locations for managed diagnostics | [Run resource catalog](runtime_resources.json) |

Researcher reads `notes/wisdom.md` before choosing a direction. Start or resume with `autoresearch research status --node Nxxx`; use the execution and evaluation references for the next action. Interpret historical evidence under its saved contract.
