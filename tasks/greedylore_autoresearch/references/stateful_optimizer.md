# Optimizer state and compression

Residual memory, tracking estimates, momentum and preconditioners retain different information. Their units, ownership and update events determine how compression affects optimization. [Common](common.md) owns the classical EF recurrence and its telescoping identity.

## Established mechanisms

Classical EF stores the difference between compressor input and the actual decoded local message. EF21 instead maintains a corrected gradient estimate; MARINA uses occasional fuller refreshes with compressed gradient differences; 3PC describes state-dependent compression under specific operator assumptions. These are different state programs, not interchangeable buffer names.

An illustrative tracking recurrence is

$$
z_{i,t+1}=z_{i,t}+C_i(g_{i,t+1}-z_{i,t}).
$$

Here the correction depends on the tracked target and its drift. This schematic expression is not a universal specification of EF21 or MARINA. Their sampling, gradient versions, refresh decisions and compressor properties come from the actual algorithm.

Momentum compression retains historical first-moment information. 1-bit Adam warms up and then fixes a preconditioner, enabling momentum-oriented error compensation. Schematically, with $D_\star=\operatorname{diag}((\sqrt{v_\star}+\epsilon)^{-1})$, the update map $u_t=D_\star m_t$ is linear in momentum. Bias corrections, weight decay and ordering still belong to the actual implementation; holding $v$ fixed is a deliberate optimizer change, not exact vanilla Adam. 0/1 Adam further combines state approximation and local steps.

## State-sensitive analysis

Residual norm, tracking error and compressor MSE measure different objects. Tracking error mixes target drift with approximation error; a residual disappearing can mean a reset rather than successful correction. State before/after refresh or outer steps reveals those transitions. A large local residual can cancel across workers and is not itself a global lost-information metric.

A matched optimizer comparison requires the full pre-update model, optimizer, compressor and batch/RNG state. Actual parameter increments include momentum, preconditioning, bias correction, learning-rate scaling and weight decay. Inspecting $m_t$, $v_t$ and preconditioner drift across warmup and compression addresses the fixed/stale-state assumption; stability on one phase or layer does not establish stability elsewhere.

For Muon, compression may act on gradients, momentum/Nesterov updates, orthogonalization inputs or outputs. Generally

$$
\operatorname{Ortho}\left(\sum_iw_iM_i\right)\ne
\sum_iw_i\operatorname{Ortho}(M_i).
$$

Distributing orthogonalization of shared inputs and gathering results differs from averaging independently orthogonalized local inputs. Moving compression across that operation can change the optimizer itself. A matched realized-update comparison, including scaling and weight decay, explains local effects; lower gradient MSE or Adam preconditioner stability does not establish Muon benefit.

Local/outer optimizer interactions depend on the exact transmitted delta, worker weights, state resets and event order. Fixed-delta replay isolates an outer transition, while closed-loop branches recompute their future inputs. See [temporal](temporal.md) and [hybrid](hybrid.md).

## Analytical tools

| Tool or contrast | Preconditions | What it exposes | Frequent misuse |
| --- | --- | --- | --- |
| Telescoping EF identity | Exact local $h=g+e,\ e'=h-q$ and no unmodeled resets | Delayed correction accounting | Applying EF algebra directly to Adam's nonlinear parameter update |
| Contractivity or conditional unbiasedness | Exact compressor law conditioned on history/state | Possible state-error recurrences | Assuming every history-dependent codec satisfies a static bound |
| Tracking recursion / Lyapunov drift | Correct target, sampling, Markov state and refresh event | Whether state error contracts or accumulates | Importing EF21/MARINA rates to a different optimizer |
| Frozen preconditioner thought experiment | Specified stable $D_\star$ and momentum semantics | Linear map from moment input to schematic update | Calling the result exactly vanilla Adam after state freezing |
| One-step shadow optimizer | Full identical pre-update model and optimizer state | Perturbation of the actual realized parameter update | Predicting final training quality from one step |

## Sources and scope

1. **[Error Feedback Fixes SignSGD and other Gradient Compression Schemes](https://proceedings.mlr.press/v97/karimireddy19a.html)**, Karimireddy et al., ICML 2019. **Mechanism:** local residual correction and virtual iterates. **Reuse:** exact omitted-information accounting. **Limit:** the theorem's compressor/SGD assumptions do not automatically cover AdamW, Muon or altered refresh rules.
2. **[EF21](https://papers.nips.cc/paper_files/paper/2021/hash/231141b34c82aa95e48810a9d1b33a79-Abstract.html)**, Richtárik et al., NeurIPS 2021. **Mechanism:** a modern Markovian gradient estimate induced by compression. **Reuse:** tracked-state construction. **Limit:** not textbook EF residual writeback.
3. **[MARINA](https://proceedings.mlr.press/v139/gorbunov21a.html)**, Gorbunov et al., ICML 2021. **Mechanism:** occasional fuller communication plus compressed gradient differences with a maintained estimator. **Reuse:** estimator/refresh trade-off. **Limit:** exact gradient versions, randomness and compressor assumptions matter.
4. **[3PC: Three Point Compressors](https://proceedings.mlr.press/v162/richtarik22a.html)**, Richtárik et al., ICML 2022. **Mechanism:** state-dependent compressor family that includes EF21-type constructions. **Reuse:** broadening the state-dependent operator design space. **Limit:** a named 3PC assumption must be checked for the proposed method.
5. **[1-bit Adam](https://proceedings.mlr.press/v139/tang21a.html)**, Tang et al., ICML 2021. **Mechanism:** warmup/fixed preconditioner with momentum-oriented error-compensated 1-bit communication. **Reuse:** isolate optimizer nonlinearity before redesigning communication. **Limit:** phase and variance-stability assumptions.
6. **[0/1 Adam](https://arxiv.org/abs/2202.06009)**, Lu et al., ICLR 2023. **Mechanism:** optimizer-state approximations with low-bit communication and local steps. **Reuse:** temporal and nonlinear-state coupling. **Limit:** not equivalent to compressing standard Adam independently at every local step.
7. **[EF21 with Bells & Whistles](https://www.jmlr.org/papers/v26/24-0059.html)**, Fatkhullin et al., JMLR 2025. **Mechanism:** several EF21 extensions, including momentum and bidirectional compression, under stated analysis conditions. **Reuse:** examples of stateful mechanism composition. **Limit:** theory/algorithm variants are not universal LLM training guarantees.
