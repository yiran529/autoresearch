# Optional diagnostic lookup

Look up measurements when a research question needs them. D1–D5 are stable labels for reference, not a required first pass, order or checklist. [Common](common.md) defines matching inputs, evidence levels and provenance; family references supply the relevant mechanisms and analytical assumptions.

| Label | Question and measurement | Required information | Interpretation limit |
| --- | --- | --- | --- |
| D1 — Representation | Normalized reconstruction error and gap to a matched rank/support/bit-budget oracle | Actual pre-encoder input, reconstruction, feasible representation and local/global scope | Oracle error concerns that representation objective, not final quality; zero input needs absolute error |
| D2 — State across events | Residual/tracking error, retained energy or optimizer state by ordinary/refresh/outer phase | Comparable snapshots, event definitions and actual state recurrence | Phase correlation can reflect changing inputs or reset rules; it is not a matched intervention |
| D3 — Distributed aggregate | Local decoded messages and actual weighted aggregate against the dense target | Same-event worker inputs, weights, shared state and merge rule | Local errors can cancel or align; no automatic independent $1/N$ reduction |
| D4 — Optimizer effect | Realized update cosine, norm ratio, discrepancy; optionally a common independent development-probe loss | Identical full pre-update model, optimizer, compressor, batch/RNG state | One-step response does not establish long-run quality; zero update norms need separate treatment |
| D5 — Numerical/boundary behavior | Finite values, rank/shape behavior, shared randomness, state transitions and collective order | Reproducible zero, rank-deficient, tied-spectrum, extreme-range or dtype/world-size inputs | A synthetic counterexample can refute a universal claim without proving a reachable training failure |

Without real saved gradient, residual, basis or optimizer state, logs and code invariants can still answer narrower questions; synthetic inputs cannot establish an actual training bottleneck. Replaying an external gradient sequence tests state response, while a true closed-loop comparison recomputes gradients on each branch.

Useful family-specific quantities include the [low-rank approximation decomposition](low_rank.md), [sparse tail energy and support age](sparsification.md), [quantizer bias and variance](quantization.md), [worker dispersion and outer updates](temporal.md), [composition interaction](hybrid.md), [sketch decision regret](sketching.md), and [optimizer-state perturbations](stateful_optimizer.md). An informative measurement is one that distinguishes explanations relevant to the current question; a normal result does not establish that the protocol is optimal.
