# Sketching and global statistics

A sketch communicates a compact statistic rather than necessarily reconstructing the full tensor. The target may be a support, direction choice or score. Linear merge semantics are in [common](common.md); the final representations are covered by [sparsification](sparsification.md) and [low rank](low_rank.md).

## Mechanisms and tradeoffs

Common random projections preserve linear aggregation before a nonlinear decision. CountSketch uses shared hash/sign structure to summarize coordinates and support heavy-hitter recovery under appropriate recovery assumptions. Two-stage protocols first discover candidates and then exchange their values; candidate coverage and extra dependent messages determine whether this is useful. Seed, hash and basis lifetimes are part of shared state, especially when choices adapt to earlier measurements.

Reducing a linear sketch before nonlinear decoding differs from decoding locally and reducing outputs. The equality $\sum_iw_iSh_i=S\bar h$ requires the same map, weights and compatible arithmetic on all workers; it does not make the nonlinear decoder unbiased. Local/global score discrepancies may arise from cancellation even with correct code.

## Conditional estimation and selection

**Random-direction energy example:** fix a matrix $H=\bar H$, a candidate direction $u$ and a fresh $v\sim\mathcal N(0,I)$ independent of the conditioned input and basis. Set $Z=u^\top H v$. Then

$$
\mathbb E[Z^2\mid H,u]=\|u^\top H\|_2^2,
\qquad
\operatorname{Var}(Z^2\mid H,u)=2\|u^\top H\|_2^4.
$$

For $K$ conditionally independent draws with the same fixed $H,u$, averaging $Z_k^2$ divides the conditional variance by $K$. If $Z$ is built by first reducing $u^\top H_i v$ across workers and **then squaring**, it targets global energy; locally squaring and then reducing targets a different expression. Correlations, reused probes, and adaptive choices alter the conditioning. Even exactly unbiased energy estimates can produce a suboptimal selected support or direction set.

For fixed candidate utilities, estimation error and decision error are different quantities. One useful measure is selection regret:

$$
\mathcal R=\sum_{j\in S^*}s_j-\mathbb E\left[\sum_{j\in\hat S}s_j\right]\ge 0,
$$

where $S^*$ is the exact size-$r$ maximizer of **fixed nonnegative utilities** $s_j$ in the same candidate family, and $\hat S$ is the random size-$r$ selection. Low overlap between selected direction sets can coexist with small regret when candidate energies are tied or nearly equal. The regret is defined for this selection objective, not training loss.

Candidate coverage measures whether global high-utility coordinates are present before value recovery; it does not establish that the decoder reconstructs them accurately. A small candidate set can miss important coordinates, while an accurate set may cost more than dense communication after discovery, indices, value exchange and reconstruction.

Fresh independent probe moments do not automatically apply to reused randomness or history-adaptive choices. Inspecting fixed-input repeated draws separates sampling variance from input drift; comparing true selected utility separates noisy estimation from harmful decisions. An unbiased estimator with close score margins can still select weak directions, and low index overlap can coexist with nearly identical utility.

## Analytical tools

| Tool | Assumptions / inputs | Useful question | Common misuse |
| --- | --- | --- | --- |
| Linear sketch merge | Identical $S$, matching weights/dtypes and legal collective | What exact global linear statistic is available? | Equating nonlinear local scores with a global score |
| Gaussian projection moments | Proper Gaussian law and independence conditioned on the input | Direction-energy estimation variance | Unbiased score $\Rightarrow$ optimal top-$r$ selection |
| CountSketch / heavy-hitter recovery | Appropriate hash/sign layout and recoverability assumptions | Approximate global coordinate selection | Assuming candidate discovery is free or always complete |
| Sampling and decision regret | Defined fixed utilities and common feasible set | Selection loss beyond estimator bias | Treating support overlap as an optimization objective |
| Communication / information constraints | Full packet, seed, index, refresh and stage costs | Whether the protocol is legal and potentially economical | Counting encoded coefficients but ignoring collective dependencies |

## Sources and scope

1. **[Communication-efficient Distributed SGD with Sketching (Sketched-SGD)](https://papers.nips.cc/paper/2019/hash/75da5036f659fe64b53f3d9b39412967-Abstract.html)**, Ivkin et al., NeurIPS 2019. **Mechanism:** distributed linear sketches supporting a global sparse/heavy-hitter-oriented update. **Reuse:** sketch merge before support recovery. **Limit:** recovery cost and original convergence/SGD assumptions do not imply generic AdamW+LLM improvements.
2. **[Greedy Low-Rank Gradient Compression for Distributed Learning with Convergence Guarantees (GreedyLoRE)](https://arxiv.org/abs/2507.08784)**, Chen et al., 2025. **Mechanism:** randomized global direction scoring with shared state. **Reuse:** estimator target and order of aggregation/nonlinearity. **Limit:** conditional score unbiasedness does not prove exact selected top-$r$ directions.
3. **[PowerSGD](https://arxiv.org/abs/1905.13727)**, Vogels et al., NeurIPS 2019. **Mechanism:** a shared-factor protocol enabling aggregation of intermediate low-rank statistics. **Reuse:** lawful staging of linear collectives around nonlinear basis construction. **Limit:** low-rank factor communication is not automatically a one-message sketch.
4. **[ATOMO: Communication-efficient Learning via Atomic Sparsification](https://papers.nips.cc/paper_files/paper/2018/hash/33b3214d792caf311e1f00fd22b392c5-Abstract.html)**, Wang et al., NeurIPS 2018. **Mechanism:** unbiased sparsification over a chosen atomic decomposition. **Reuse:** rethink the coordinate system of a sparse representation. **Limit:** atom recovery/encoding costs and assumptions vary; it is not a drop-in global-sketch algorithm.
5. **[ScaleCom: Scalable Sparsified Gradient Compression](https://proceedings.nips.cc/paper_files/paper/2020/hash/9d58963592071dbf38a0fa114269959c-Abstract.html)**, Chen et al., NeurIPS 2020. **Mechanism:** worker-aware sparsification with a scalable communication structure. **Reuse:** coordinate selection and aggregation may be co-designed. **Limit:** practical/scaling claims depend on structure, backend and tested workloads.
