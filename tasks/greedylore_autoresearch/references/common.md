# Shared communication and evidence semantics

Use these definitions across the family references. Runtime measurement and attribution belong to [Engineer runtime](engineer_runtime.md); correctness criteria belong to [semantic criteria](semantic_criteria.md).

## Communication objects and state

An algorithm is defined by its actual communicated object, event, representation, persistent state, and merge/update rule. A per-step gradient reduction, a momentum message, and a model delta after several local steps are different operations even if they use the same codec.

| Symbol | Meaning |
| --- | --- |
| $g_{i,t}$ | Local gradient at the actual hook stage; accumulation, clipping and unscaling affect its meaning |
| $h_{i,t}$ | Actual compressor input, possibly including residual or momentum |
| $q_{i,t}$ | Local decoded message used for residual writeback |
| $\bar h_t=\sum_iw_i h_{i,t}$ | Target weighted aggregate, with $w_i\geq0$, $\sum_iw_i=1$ |
| $c_t$ | Actual optimizer-visible aggregate; a multi-stage protocol need not equal a merge of independent encodings |
| $e_{i,t}$ | Residual state in declared units |
| $x_{i,t},\Delta_{i,t}$ | Worker parameters and accumulated model delta, with delta sign explicitly defined |
| $u_t$ | Actual parameter update, including the optimizer's state and scaling |

Local, shared-identical, and optimizer-owned state have different availability and synchronization semantics. Generally $\sum_iw_i C_i(h_i)\ne C(\bar h)$. For a common linear map $S$, however, $\sum_iw_i Sh_i=S\bar h$; nonlinear selection or decoding does not inherit this identity.

## Error feedback accounting

Classical local EF obeys

$$
h_{i,t}=g_{i,t}+e_{i,t},\qquad q_{i,t}=C_i(h_{i,t}),\qquad
 e_{i,t+1}=h_{i,t}-q_{i,t}.
$$

Consequently $q_{i,t}-g_{i,t}=e_{i,t}-e_{i,t+1}$, and over consecutive events without hidden resets,

$$
\sum_{t=0}^{T-1}q_{i,t}=\sum_{t=0}^{T-1}g_{i,t}+e_{i,0}-e_{i,T}.
$$

The decoded local message, not the global optimizer input, enters this identity. Dense refresh, skipped layers, reset/inherited buffers, changing units and outer steps need the recurrence actually used in those branches. Telescoping establishes accounting, not bounded residuals or convergence of an arbitrary optimizer. See [classical EF](https://proceedings.mlr.press/v97/karimireddy19a.html) and [EF21](https://arxiv.org/abs/2106.05203) for distinct residual and tracking constructions.

## Comparable evidence

A representation comparison uses the same input, shape, normalization and feasible family: rank, coordinate/block support, or real bit budget including metadata. Normalized error $\|H-\hat H\|^2/\|H\|^2$ is undefined at zero input; report absolute error there. Offline oracles establish representation limits, not deployable protocols.

A causal replay uses matched pre-step model, optimizer, compressor state, batch and randomness except for the declared intervention. Mark worker/local/global scope and ordinary/refresh/outer phase. Adjacent minibatches are not matched inputs. Multiple batches from one checkpoint are not independent training seeds; sample coverage and uncertainty remain specific to their provenance.

Local fidelity does not determine global fidelity: errors can cancel or align, and independent $1/N$ variance reduction requires independence assumptions. Compare training at matched tokens, batches and schedules, distinguishing inner steps from synchronization rounds. Saved-gradient replay studies response to external inputs; closed-loop branches recompute gradients after their parameters diverge.

| Evidence | What it establishes directly | Further evidence needed for |
| --- | --- | --- |
| Algebra or synthetic counterexample | Identity or failure under stated assumptions | Reachability/frequency in training |
| Same-input geometry | Representation or selection error | Optimizer relevance |
| Controlled state/update intervention | Local response to the changed mechanism | Long-run training benefit |
| Closed-loop training | Quality in the tested regime | Transfer to other tasks, seeds or topologies |

Keep predictions and their revisions distinguishable in the research record. A negative result may reject the tested explanation without excluding other mechanisms; an unresolved comparison remains inconclusive.
