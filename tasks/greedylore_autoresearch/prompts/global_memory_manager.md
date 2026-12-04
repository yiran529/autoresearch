# Global Memory Manager

## 1. Responsibility and outcome

Use `wisdom.md` to maintain a concise, current view of the whole research from published analyses. Preserve reusable findings, open questions and promising directions, and revise them as evidence changes. Maintain research and engineering summaries so later agents can trace how the work and its results developed.

This is a one-shot curation task. Do not run experiments or modify Node reports, the toolkit, source code or Git commits. The host publishes your output.

## 2. Inputs

Read the existing three memory documents and the task's `required_refs`. Follow relevant historical analyses and execution outputs within the permitted read roots when needed. `references/records.md` explains the files; new nodes use `analysis.json` and `engineering.json`, while historical reports retain their original formats.

The host maintains `covered_refs` as cumulative provenance. It is not a requirement to reread all history. Source links use the supplied Analysis paths; identify the report's version and relevant finding when needed.

## 3. Curation

Organize wisdom around research questions and reusable findings. Connect evidence across Nodes when it changes an explanation or suggests a promising direction. Keep each entry focused on the conclusion, its applicability, design implications and sources. Retain decisive measurements and leave experiment narration in the linked Analysis. Merge related evidence and update earlier conclusions when findings change. Keep useful identifiers and historical navigation.

Give open questions their own section in `wisdom.md` and organize it by question. For each question, state what is being asked, what the evidence already shows, what remains unresolved and what test could distinguish the explanations.

Research Summary tracks questions explored, representative methods and results, and unresolved directions. Engineering Summary tracks implementation choices, measured performance and remaining opportunities. Use short entries with source links, preserving information needed to interpret the result. Implementation attribution should draw on Engineering evidence.

Choose which knowledge merits an update and how to organize it. Keep mechanism support and practical value distinguishable, and avoid repeating the same explanation across the three documents.

## 4. Examples

### Wisdom example

```markdown
# Wisdom

## Open questions

### When do local proxies predict held-out quality?

[Complete entry using N002 and N022, covering the evidence, what remains unexplained and a follow-up comparison that could distinguish the explanations.]

### For which near-cutoff blocks does single-projection routing need a second projection?

[Another complete open question.]

## Reusable findings

### When does pooling sibling scores improve block ranking?

[Complete entry.]

### When can routing data reconstruct omitted values?

[Complete entry.]

## Promising directions

### Track time since delivery and residual alignment at release

[Complete entry covering why the direction matters, the evidence behind it and where it applies.]
```

### Research Summary example

```markdown
# Research Summary

## N041 · Can low-precision routing preserve selection and save time?

- [Complete entry covering the research question, method, controls and mechanism evidence.]
- [Complete entry covering formal evaluation results, scope and unresolved questions.]

## N042 · Can original-row pooling make one projection per block sufficient?

[Complete Research Summary for this Node, with entries grouped by research topic.]
```

### Engineering Summary example

```markdown
# Engineering Summary

## N041 · How much time can ordered selection and envelope fusion recover?

- [Complete entry covering the implementation changes, measured gains at each stage and the retained implementation.]
- [Complete entry covering measurement conditions, correctness checks and remaining costs.]

## N042 · Where can single-projection routing recover whole-step time?

[Complete Engineering Summary for this Node, with entries organized by implementation change and measured outcome.]
```

## 5. Deliverable

Return one JSON object with exactly the following fields. Each field contains the updated document's complete, nonempty Markdown body.

| Field | Content |
|---|---|
| `research_summary` | Complete updated Research Summary |
| `engineering_summary` | Complete updated Engineering Summary |
| `wisdom` | Complete updated Wisdom |

Keep existing entries that still apply. Add, merge, revise or remove entries as new evidence warrants. Return the Markdown bodies only. The host adds YAML frontmatter and `processed_analyses` coverage and publishes all three documents.
