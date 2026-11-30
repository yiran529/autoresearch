# Temporal and low-frequency communication

Temporal methods change when workers synchronize, often communicating a model delta after H inner steps instead of a per-step gradient. A research-tree Node/Island is not an algorithmic worker/group. [Common](common.md) defines comparable events, objects and budgets.

## Mechanisms and tradeoffs

Local SGD and periodic averaging run H local updates before merging parameters. SlowMo adds slow momentum over base-optimizer rounds. DiLoCo combines inner AdamW-like updates with outer momentum applied to accumulated model deltas. Streaming/fragment synchronization changes which parameters synchronize when, introducing partial-update and model-version dependencies. Asynchronous methods additionally need actual delay and version semantics; infrequent synchronization alone is not asynchrony.

Fewer rounds can increase worker disagreement, optimizer-state drift or per-event payload. Inner steps, outer events, gradient accumulation, per-worker/total tokens and scheduler progress are distinct counters. The sign and reference model of each delta, worker weights, inner-state resets and outer update determine what the protocol implements. A weights-only checkpoint cannot replay inner/outer optimizer, RNG, data cursor, scheduler and window-phase effects.

## Analytical quantities

Weighted model dispersion is

$$
\bar x_t=\sum_iw_ix_{i,t},\qquad D_t=\sum_iw_i\|x_{i,t}-\bar x_t\|^2.
$$

It describes disagreement, not a loss certificate. Data heterogeneity, local trajectories and unequal states can all contribute. Gradients evaluated at diverged local models cannot isolate data heterogeneity as gradients at a common reference model can. A matched-start window with shared versus real worker data can distinguish these effects when that uncertainty matters.

The weighted delta $\bar\Delta=\sum_iw_i\Delta_i$ and actual outer update are different quantities. Holding deltas fixed while replaying the outer transition isolates weighting or momentum effects, but cannot predict a new closed-loop trajectory. Phase-aligned states before/after synchronization help locate boundary effects; adjacent different minibatches do not provide causal controls.

Adaptive synchronization needs a common decision event and agreed trigger before branching into collectives; independent rank-local decisions can deadlock. Changing H also changes the distribution of actual deltas, so per-step gradient oracles do not characterize delta compression.

## Analytical tools

| Tool | Preconditions | Helps answer | Common misuse |
|---|---|---|---|
| Local-SGD dispersion/consensus recursion | well-defined inner optimizer, aggregation and sampling | H/noise/heterogeneity vs average-path drift | exporting convex bounds to arbitrary AdamW LLM training |
| Smoothness-based drift bounds | appropriate Lipschitz gradients | parameter divergence vs gradient changes | treating measured drift as a loss lower bound |
| Inner/outer momentum recursion | exact update equations | how boundary state affects the update | equating accumulated delta with current stochastic gradient |
| Bounded staleness | actual version/delay semantics | additional stale-update mismatch | using shared-memory Hogwild claims for cross-node DiLoCo |

## Sources and scope

1. **[Local SGD Converges Fast and Communicates Little](https://arxiv.org/abs/1805.09767)**, Stich, ICLR 2019. **Motivation:** fewer synchronization rounds with suitable statistical efficiency. **Method:** H local SGD steps followed by averaging. **Reuse:** worker disagreement and round accounting. **Limitation:** main classical theory assumes convex objectives, not arbitrary AdamW+LLM.
2. **[Communication-Efficient Learning of Deep Networks from Decentralized Data](https://proceedings.mlr.press/v54/mcmahan17a.html)**, McMahan et al., AISTATS 2017. **Motivation:** communication-limited, possibly non-IID clients. **Method:** FedAvg/periodic model averaging. **Reuse:** data heterogeneity and worker weighting controls. **Limitation:** federated client assumptions differ from homogeneous datacenter workers.
3. **[SlowMo: Improving Communication-Efficient Distributed SGD with Slow Momentum](https://arxiv.org/abs/1910.00643)**, Wang et al., ICLR 2020. **Motivation:** improve convergence/quality with infrequent communication. **Method:** slow momentum over periodic base-optimizer rounds. **Reuse:** outer-state diagnosis. **Limitation:** optimizer/state/benchmark assumptions must match.
4. **[DiLoCo: Distributed Low-Communication Training of Language Models](https://arxiv.org/abs/2311.08105)**, Douillard et al., 2023. **Motivation:** LLM training across weakly interconnected groups. **Method:** many inner AdamW steps and outer momentum over model deltas. **Reuse:** window/worker/outer-update diagnostics. **Limitation:** optimizer-state preservation, outer-update and data assumptions.
5. **[0/1 Adam](https://arxiv.org/abs/2202.06009)**, Lu et al., ICLR 2023. **Motivation:** combine low-bit exchange and local optimizer steps for Adam. **Method:** approximate/stale optimizer state to support efficient communication. **Reuse:** state-drift and update diagnostics. **Limitation:** not a generic plug-in replacement for AdamW.
6. **[Streaming DiLoCo](https://arxiv.org/abs/2501.18512)**, Douillard et al., 2025. **Motivation:** reduce blocking/peak inter-group communication. **Method:** staggered model-fragment synchronization, communication/compute overlap and quantization. **Reuse:** communicating *which fragment when* as an algorithmic design dimension. **Limitation:** delayed partial updates change protocol semantics; speed/quality claims depend on the actual tested setup.
