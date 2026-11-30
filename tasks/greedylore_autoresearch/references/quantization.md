# Quantized communication

Quantizers trade levels and metadata against reconstruction error. The encoded object may be a gradient, residual-augmented tensor, momentum, delta or low-rank factor; these define different algorithms. Shared object and comparison definitions are in [common](common.md).

## Mechanisms and tradeoffs

QSGD and stochastic rounding expose a bits–variance tradeoff under a specified randomization law. Sign and ternary codecs use very few levels plus a scale; dynamic range and clipping can dominate their distortion. Block quantizers reduce outlier influence within each group at the cost of more scales and metadata. The wire format includes signed encoding, scale/zero-point representation, grouping and clipping rules, not only nominal bitwidth.

For fixed $H$, conditional unbiasedness means $\mathbb E_\omega[Q(H;\omega)\mid H]=H$. Repeated independent quantizer draws on the same input estimate bias and variance separately; changing minibatches also changes gradient noise. A small empirical mean error does not prove unbiasedness for all inputs. Clipping, saturation, overflow and scale estimation can alter the intended rounding law. Zero inputs and extreme ranges expose different numerical conditions.

Worker-local scales generally prevent summing integer codes and decoding with one factor. A shared scale needs a legal establishment protocol; alternatively, reconstruct local messages before weighted aggregation. Local distortion and global aggregate distortion differ when errors align or cancel. Scale consistency and metadata decoding are therefore part of the algorithm, not incidental formatting.

## Optimizer coupling

1-bit Adam warms up and then holds a preconditioner fixed while communicating momentum with error compensation. It is an optimizer-specific state program, not vanilla Adam with a sign-coded gradient. The approximation depends on phase-specific variance stability. 0/1 Adam further couples optimizer approximations and local steps; see [stateful optimizer](stateful_optimizer.md) and [hybrid](hybrid.md).

A matched full-state update comparison can reveal amplification by momentum or preconditioning despite small tensor MSE. Newly initialized Adam cannot substitute for missing historical optimizer state. Fixed-input rounding/clipping comparisons explain the codec; preconditioner drift across warmup and compression explains the state approximation; neither alone establishes final quality.

## Sources and scope

1. **[QSGD: Communication-Efficient SGD via Gradient Quantization and Encoding](https://proceedings.neurips.cc/paper/2017/hash/6c340f25839e6acdc73414517203f5f0-Abstract.html)** (Alistarh et al., NeurIPS 2017). **Why:** controllable bandwidth–variance compromise. **How:** randomized quantization and encoding with convergence analysis. **Limits:** variance, quantization assumptions and workload dependence; compare the implementation with the specified randomized rule.
2. **[TernGrad: Ternary Gradients to Reduce Communication in Distributed Deep Learning](https://arxiv.org/abs/1705.07878)** (Wen et al., 2017). **Why:** very-low-bit gradient communication. **How:** scaled stochastic ternary representation. **Limits:** dynamic range, layer scales and noise; do not extrapolate to LLM Adam without evidence.
3. **[1-bit Adam: Communication Efficient Large-Scale Training with Adam's Convergence Speed](https://proceedings.mlr.press/v139/tang21a.html)** (Tang et al., ICML 2021). **Why:** nonlinear Adam cannot simply use classic gradient EF. **How:** warmup a preconditioner, then compress momentum communication. **Limits:** preconditioner drift, state transitions.
4. **[Maximizing Communication Efficiency for Large-scale Training via 0/1 Adam](https://arxiv.org/abs/2202.06009)** (Lu et al., 2022). **Why:** combine low-bit and infrequent sync with an adaptive optimizer. **How:** approximate stale-state/linearized Adam-like updates. **Limits:** stale state and nonlinear effects; significant prior art for quantization × temporal hybrids.
5. **[Error Feedback Fixes SignSGD and other Gradient Compression Schemes](https://proceedings.mlr.press/v97/karimireddy19a.html)** (Karimireddy et al., ICML 2019). **Why:** repair biased sign/compression through residual compensation. **How:** EF and virtual iterates. **Limits:** only under matching compressor/optimizer assumptions.
