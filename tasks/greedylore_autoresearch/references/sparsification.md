# Sparsification communication

Sparse methods transmit coordinates, blocks or coefficients in an atomic representation. Use [common](common.md) for the actual input, aggregation and residual definitions.

## Mechanisms and tradeoffs

Exact Top-k retains the largest coordinate magnitudes. For a fixed vector and k nonzeros it minimizes squared reconstruction error, with the discarded squared-energy tail as the residual. This is a coordinate-wise oracle, not a training optimum or an equal-byte optimum across different encodings. Structured blocks or reused masks restrict the feasible support; approximate thresholds exchange selection accuracy for compute savings.

Random-k selects coordinates without deterministic magnitude competition. Under uniform sampling of k out of d coordinates, scaling retained entries by d/k yields an unbiased reconstruction; the unscaled version has different bias and contraction properties. Waiting time and variance depend on the actual sampling rule. ATOMO generalizes randomized selection to atomic decompositions, whose atom descriptions and decoding costs differ from coordinate indices.

Sparse EF carries omitted input forward. Coordinate age, eventual transmission and residual growth describe delayed information, but long delay is not permanent loss or evidence of quality harm. DGC couples sparsity with momentum correction, clipping, masking and warmup; those components change the state program and cannot be interpreted as independent plug-ins.

## Selection, aggregation and useful comparisons

Compare the actual reconstruction with exact top-k on the same compressor input and effective k. A zero gap is expected when the implementation already computes that oracle; a large tail then measures capacity under that coordinate family. A nonzero gap may instead reflect grouped supports, stale masks, approximate selection, precision or a mismatched input.

Worker-local Top-k differs from Top-k of the global aggregate because gradients can cancel and supports can disagree. Support union/intersection describes coordination, but true weighted aggregate error is the relevant fidelity quantity. Global selection through sketches or candidate exchange has its own payload and stages; see [sketching](sketching.md). Duplicate indices, coalescing, worker weights and value/index alignment determine the decoded result. Sparse output cardinality alone does not measure wire size: AllGather and sparse AllReduce have different communication costs.

Cross-step support measurements need a stable parameter coordinate system and the actual EF/momentum units. Comparing local residual norms with the norm of the weighted mean exposes cancellation. For a quality claim, the resulting optimizer update or training trajectory matters beyond retained energy. EF guarantees require the real recurrence and compressor assumptions, not simply a buffer named residual.

## Sources and scope

1. **[Deep Gradient Compression: Reducing the Communication Bandwidth for Distributed Training](https://arxiv.org/abs/1712.01887)** (Lin et al., ICLR 2018). **Why:** Sparse communication in low-bandwidth distributed training. **How:** aggressive sparsity plus momentum correction, gradient clipping, masking and warmup. **Limits:** interconnected components, masking and optimizer-state interactions, workload dependence; attribute ablation effects carefully.
2. **[Sparsified SGD with Memory](https://proceedings.neurips.cc/paper/2018/hash/b440509a0106086a67bc2ea9df0a1dab-Abstract.html)** (Stich et al., NeurIPS 2018). **Why:** Understand convergence with sparse communication and residual memory. **How:** top-k/random-k sparsified SGD and memory. **Limits:** SGD-specific assumptions, not arbitrary Adam/residual resets or inconsistent aggregation.
3. **[The Convergence of Sparsified Gradient Methods](https://proceedings.neurips.cc/paper/2018/hash/314450613369e0ee72d0da7f6fee773c-Abstract.html)** (Alistarh et al., NeurIPS 2018). **Why:** Mathematical justification of magnitude sparsification and error correction. **How:** Analyze delayed corrections under smoothness assumptions. **Limits:** Assumptions and training dynamics must be checked before applying to LLM optimizers.
4. **[Error Feedback Fixes SignSGD and other Gradient Compression Schemes](https://proceedings.mlr.press/v97/karimireddy19a.html)** (Karimireddy et al., ICML 2019). **Why:** Error compensation for biased compressors. **How:** EF analysis. **Limits:** Require correct state and actual optimizer assumptions.
5. **[Sketched-SGD](https://papers.nips.cc/paper/2019/hash/75da5036f659fe64b53f3d9b39412967-Abstract.html)** (Ivkin et al., NeurIPS 2019). **Why:** coordinate choices may need global information. **How:** shared linear sketches and sparse/heavy-hitter-oriented recovery. **Limits:** candidate discovery and recovery consume messages and compute.
6. **[ScaleCom](https://proceedings.nips.cc/paper_files/paper/2020/hash/9d58963592071dbf38a0fa114269959c-Abstract.html)** (Chen et al., NeurIPS 2020). **Why:** sparse compression needs aggregation mechanisms that scale with worker count. **How:** coordinated/worker-aware sparsification. **Limits:** compression and communication structure are intertwined.
7. **[ATOMO](https://papers.nips.cc/paper_files/paper/2018/hash/33b3214d792caf311e1f00fd22b392c5-Abstract.html)** (Wang et al., NeurIPS 2018). **Why:** coordinate sparsity is only one possible atomic decomposition. **How:** randomized atomic sparsification with variance-aware probabilities. **Limits:** alternative atoms have different encoding and recovery costs.
