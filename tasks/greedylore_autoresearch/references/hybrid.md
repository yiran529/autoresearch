# Combined communication mechanisms

A combination is useful when components address complementary properties and their interaction preserves or improves the intended quality–cost tradeoff. Composition can change the communicated object, statistics, state and collective order; it need not behave like two independent savings factors. See [common](common.md) for shared comparison semantics.

## Common interactions

Quantized low-rank factors introduce decoding error on top of approximation error, with factor scaling affecting quantization even when the real-arithmetic product is unchanged. Sparse corrections can represent information outside another codec's output, but support discovery, indices and residual accounting add cost. A shared sketch can guide selection before values are communicated; its target must match the object later reconstructed.

Local training followed by compression acts on accumulated model deltas, whose spectrum, sparsity and scale differ from per-step gradients. Increasing the synchronization window changes both optimization and compressibility. EF and outer optimizer state must use compatible units and event timestamps; the actual update order determines whether omitted information is carried, cleared or duplicated. 0/1 Adam is an example of joint optimizer/communication design, not a justification for composing arbitrary Adam compression and local steps.

## Studying complementarity

For codecs acting on identical inputs, compare individual and composed reconstructions at a declared real budget including indices, scales and intermediate messages. Intermediate errors can identify where composition changes information loss, while final decoded error describes the representation actually used. Application order matters, and equal nominal rank/bitwidth need not mean equal cost.

When the question is interaction in training, a well-defined 2×2 comparison can distinguish component effects from their combination. For metric $Y$, the additive-scale interaction is $Y_{AB}-Y_A-Y_B+Y_0$ under matched conditions. Its meaning and desirable sign depend on the metric; a combination outperforming both components does not by itself prove synergy. Temporal interventions may alter the transmitted object and trajectory, so each cell needs its actual semantics rather than an assumed common tensor.

Fixed-input comparisons support representation complementarity; same-state optimizer comparisons support local update effects; closed-loop comparisons support quality in the tested regime. Joint costs include memory, encoding/decoding, metadata, dependent collectives and overlap effects. [Engineer runtime](engineer_runtime.md) owns their measured runtime attribution.

## Sources and scope

1. **[LoCoDL: Communication-Efficient Distributed Learning with Local Training and Compression](https://proceedings.iclr.cc/paper_files/paper/2025/hash/1ec69275e9f002ee068f5d68380f3290-Abstract-Conference.html)**, Condat et al., ICLR 2025. **Motivation:** combine local training with compression. **Method:** local updates plus a broad class of unbiased compressors with guarantees under particular strongly convex/heterogeneous assumptions. **Reuse:** prior art and joint rate analysis. **Limit:** not a general AdamW+LLM proof.
2. **[Maximizing Communication Efficiency for Large-scale Training via 0/1 Adam](https://arxiv.org/abs/2202.06009)**, Lu et al., ICLR 2023. **Motivation:** combine 1-bit communication and local steps for adaptive optimization. **Method:** approximate/stale optimizer states enabling communication reductions. **Reuse:** optimizer state interaction. **Limit:** nonlinear state and approximation assumptions are not a trivial Adam plug-in.
3. **[DiLoCo: Distributed Low-Communication Training of Language Models](https://arxiv.org/abs/2311.08105)**, Douillard et al., 2023. **Motivation:** train LLMs with weak interconnects. **Method:** many inner steps followed by model-delta outer updates. **Reuse:** meaning of the transmitted object. **Limit:** depends on H, outer optimizer and tested data/network.
4. **[1-bit Adam: Communication Efficient Large-Scale Training with Adam's Convergence Speed](https://proceedings.mlr.press/v139/tang21a.html)**, Tang et al., ICML 2021. **Motivation:** communication savings with Adam-style convergence speed. **Method:** preconditioner warmup and compression of optimizer-specific state. **Reuse:** optimizer-state-aware evidence. **Limit:** specific warmup/freeze rules; not generic SGD compression.
