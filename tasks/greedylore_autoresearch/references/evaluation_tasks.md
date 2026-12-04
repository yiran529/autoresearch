# v7 evaluation

Use the saved evaluation contract and active Run policy. v7 is opt-in. For the default v6 template and earlier contracts, use the [historical evaluation reference](evaluation_tasks_legacy.md).

## Fixed-Root utility (opt-in v7)

`root-loss-bytes-timing-v1` reports `U = exp(log U)` against the fixed same-contract Root. Changing Parent leaves Root fixed.

| Term of `log U` | Evidence |
| --- | --- |
| `-7 × mean(L_candidate − L_Root)` | Final validation loss for both language workloads |
| `-0.30 × mean(log(B_candidate / B_Root))` | Modeled collective-ring bytes to the first scheduled validation that meets each language target |
| `+0.10 × mean(log(T_Root / T_candidate))` | Comparable mean step time in both 350M AdamW timing cells |

| Gate | Requirement |
| --- | --- |
| Language final loss | At most `1.04 × Dense` on each language workload |
| Language communication | At most `1.05 × Root` to the target on each language workload |
| CIFAR100 quality | Final validation accuracy at most 0.75 percentage points below Dense |

For first-hit byte ratios of `1.02` and `1.06`, the first workload passes and the second fails, so the candidate fails the communication gate.

Use same-contract Dense evidence. Vision and timing have no communication-ratio gate. Official U requires passed gates and complete, comparable evidence. Root scoring against itself yields `U = 1` if eligible. Missing or incompatible evidence leaves `root_utility` unavailable. There is no U-magnitude advancement threshold. Engineering reports its implementation timing and inherited provisional quality separately.

## Fixed workloads

Language settings use seed 1243, sequence length 256, BF16, per-device batch 128 and activation checkpointing.

| Phase | Workload | Training settings |
| --- | --- | --- |
| Development | `llama130m_muon` | 4000 updates within a 20000-step schedule. Matrix LR 0.01, scalar LR 0.001. |
| Final | `llama60m_adamw` | 5000 updates within an 8393-step schedule. LR 0.0025. |
| Final | `resnet18_cifar100_muon` | 40 epochs / 14080 updates on four GPUs. Per-device batch 32, two workers, FP32, Muon matrix LR 0.02, scalar LR 0.0005, weight decay 0.0005, epoch cosine schedule, no warmup. |

CIFAR100 evaluates the final epoch on 5000 fixed validation images. The host shuffles the official training indices by class in ascending label order with a local RNG seeded 1243, holds out 50 per class and sorts the resulting indices. Both arms share the split hashes. Training uses random crop/flip. Validation uses tensor conversion and normalization only. The operator can run a separate frozen official-test confirmation after search using `--evaluation-split test --validation-per-class 50 --split-seed 1243`. During search, use the fixed validation split and managed entry points.

## Language communication

- **First hit.** Count from step zero through the first scheduled validation at or below the frozen loss target. Root must first reach the target after compression starts. The candidate may reach it at any scheduled validation.
- **Schedule.** The v7 template validates at step 1, every 500 steps and the final step, once per scheduled step. The operator sets `utility.communication.targets.<workload>.target_loss` before activation. Each `eval_every` must give at least one validation strictly between Root's compression onset and the final step.
- **Accounting.** The host uses supported NCCL collectives, element counts, dtypes and group size to model ring bytes. Include dense-prefix traffic, compressed values and indices, optimizer collectives, scalar synchronization, refreshes and adaptive updates. Setup, validation and checkpoint-only traffic are outside training windows. Use supported NCCL and preserve metering boundaries. Other transports and CUDA graph replay are outside this metric.
- **Continuation.** Keep per-rank byte and validation evidence through the checkpoint and add the new segment. A fully observed run with no hit records `target_not_reached`. Missing observations or coverage make the measure unavailable.
- **Baseline.** Establish matching Dense references and reevaluate fixed Root A0 across all quality tasks and fresh formal timing for the new contract. Earlier measurements do not establish v7 targets or an eligible v7 Root. Measure validation overhead separately from metering overhead. Root has no development or selection loop.

## Candidate method

Commit `method_policy.py::configure_compression(args, workload)` and implement the shared hook for matrix and convolution gradients. Set per-workload compression choices before Final and verify what was dispatched, including both timing cells. Candidate policy controls compression only. The contract fixes data, training budget, optimizer, seed, precision and evaluation. Dense disables compression. Stock GreedyLoRE vision rank 64, dense prefix 4000 and refresh gap 1200 are method defaults.

## Timing

- **Setup and comparison.** 350M AdamW, BF16 and FP32, batch 1 per GPU, four GPUs, two repetitions. Match measured windows, GPU count/models and NCCL settings. Use distinct GPU UUIDs per run. Matching runs can be compared across topology and NUMA.
- **Cycle.** Declare `timing.period_steps` as the full effective cycle, including interacting schedules, or null for nonperiodic methods. `requested_steps` is optional. The aligned measurement is normally 400 steps and capped at 800. Only the host's `grader.args.timing_measured_iterations` can override it within those constraints.
- **Events.** The harness records `timing_cycle.period_steps` and per-rank `rank_event_steps`. Record actual maintenance executions as 1-based, ordered, in-window steps. Preserve `state.timing_refresh_steps` in hooks and set `state.timing_period_steps` if the full cycle differs from `update_proj_gap`. Use null for nonperiodic methods. Multiple events per step/cycle are allowed. Ranks must agree. Fixed-period patterns repeat over measured cycles. Null-period events may be irregular or absent, so rare events outside the window remain unmeasured.
- **Eligibility.** Too-long cycles, incomplete or conflicting event evidence and missing matching windows preserve raw timing without establishing eligible performance. Dense caches may provide actually measured `efficiency.json.timing_windows["800"]` with `measured_iterations: 800` and `cells`. Match the contract and hardware protocol. Root U also requires a matching measured window. Never extrapolate or relabel.

## Final evaluation

- Nominate through `research finish` using completed Development validity, quality and resource evidence. Development timing is optional. [Budgets](../workflow_research.md#budgets-and-counting)
- The host freezes the SHA, design, policy and workload mapping, then runs fresh formal timing and both Final quality tasks. Final timing uses a separate budget. A speedup threshold is not an additional gate.
- Keep passed and failed results. Reuse completed component evidence only for recovery of that frozen evaluation. Retain the other completed components. Vision retries start from scratch. [Recovery commands](research_commands.md#recover-an-existing-execution)
- Final feedback cannot reopen Development or tune the frozen candidate. All Final components must be terminal or explicitly skipped before independent Analysis. Engineering requires eligible Final evidence. Once later Nodes use Final results, those results become search evidence of transfer and robustness. Independent campaign-level held-out evidence stays outside the search.
