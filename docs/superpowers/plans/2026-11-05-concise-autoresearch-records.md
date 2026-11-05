# Concise AutoResearch Records Implementation Plan

**Goal:** Reduce default agent context while retaining complete, verifiable evidence.
**Architecture:** Deterministic public projections and backward-compatible author
formats reuse current host records, publication and CLI paths.
**Tech Stack:** Python, pytest, JSON Schema, existing CORAL publication code.
**Spec:** docs/superpowers/specs/2026-11-05-concise-autoresearch-records.md

## Global Constraints

Preserve saved contracts, budgets, SHA identity, permissions and recovery.
No live-run deployment. Prompt/roles/references/templates remain uncommitted.
Use /home/wyr/CORAL/.venv/bin/python with PYTHONPATH=. for tests in this worktree.

## Task 1: Research author format and public projection

Files: research_origin.py, research_record.py, new record_view.py, staged_research.py,
cli.py, analysis_sources.py only if required for evidence staging (coordinate).
Tests: test_origin_registration.py, test_research_record.py, test_research_wait.py.
Interface: ResearchRecord.read() remains full host document; public_view() returns
agent record; archive full omitted sections before emitting detail_ref.

- [ ] Add tests for concise registration and revisions, preserved private detail,
  safe stable public references, metrics/failure preservation and idempotency.
- [ ] Run tests and observe failures before implementation.
- [ ] Implement exact-detail archives and projections without changing gate inputs.
- [ ] Default CLI status to summary; project large response payloads.
- [ ] Verify saved records and consumer behavior; update maintained artifact/workflow
  documentation; commit only code/tests/maintained docs.

## Task 2: Unified Research Analysis and handover

Files: analysis.schema.json, validation.py, analysis_sources.py, handover.py,
coral/grader/analysis_artifacts.py, evidence staging consumers as needed.
Tests: test_problem_handover.py, test_handover_evidence.py,
tests/test_analysis_artifacts.py, recovery and memory tests.
Interface: validate new author body, seal full host envelope, render three-section
reading view, derive compatible handover. Keep legacy forms unchanged.

- [ ] Add failing tests for answer-list author shape, reference sealing,
  derived handover, evidence sidecar integrity, transport and immutable recovery.
- [ ] Implement schema and consumers, including fixed snapshot references.
- [ ] Run relevant suites; update maintained architecture/artifacts docs; commit.

## Task 3: Prompt and integration review

- [ ] Update Researcher/Analyzer/Engineer/Memory and shared rules with concise
  reading order and output shapes. Update registration template and command
  references. No new host scientific-decision gate or Engineer handoff layer.
- [ ] Leave ALL these instruction/template edits unstaged and uncommitted.
- [ ] Run full task tests and relevant framework publication tests, diff checks.
- [ ] Independent review of evidence preservation, compatibility and prompt
  delivery. Fix issues; commit code fixes separately, never prompt changes.
- [ ] Report branch, worktree, commits, verification and uncommitted review files.
