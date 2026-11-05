# Concise AutoResearch records

Approved in conversation on 2026-11-05. Agent-facing records center on questions,
methods, evidence and decisions; host records retain execution and validation
information. Preserve budgets, quality gates, permissions, SHA binding, recovery,
legacy records and frozen evidence. Do not deploy to existing runs.

Research registration accepts parent_node, problem_ref, question, rationale,
approach and checks (nonempty text list), plus existing planning controls. Derive
legacy Spec fields on the host. Support old registration/designs for saved clients.
New designs may use approach/checks; question/core hypothesis remain fixed.

Public research.json omits bulky host metadata only after archiving an exact,
publicly accessible detail record with a stable reference. Preserve original
predictions, decisions, failures, metrics, comparability and evidence. Private
records remain authoritative. Do not infer checkpoint payload availability from
a manifest. CLI status defaults to existing bounded summary; wait/registration
responses must not reintroduce omitted metadata. No new query framework.

Research Analysis author format: assessment {answer: nonempty string list,
mechanism_verdict, practical_verdict}; findings [{text, evidence_refs}];
open_questions [{question, test}] (zero to two). Retain existing verdict enum.
No duplicated authored handover. Host derives compatibility handover and Q1/Q2
IDs, preserving source validation. Legacy Analyses remain readable and publishable.
Separate new Analysis reading content from its complete evidence envelope, with
verified references and snapshot transport; never rewrite old publications.
Engineering continues using concise research.json; no new assignment layer or
Engineering report schema. Research process is prompt guidance + JSON shape,
not new host scientific-decision gates. Wisdom/summary changes are prose only.

User requires a new branch and commits after verified major steps. All prompt,
role and agent-facing reference/template edits remain UNCOMMITTED for review.
No merges, pushes, run migrations or new training are authorized by this task.
