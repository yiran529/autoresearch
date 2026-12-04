# Evaluation tasks and compression policy
The recorded evaluation contract and applicable Run policy are authoritative. The staged workflow separates **Development experiments** from **Final evaluation**. The v6 default and opt-in v7 use different communication objectives. Saved contracts and results retain their original behavior and references. Establish new, matching Dense and Root evidence for a new contract.

## Fixed-Root utility (opt-in v7)

The `root-loss-bytes-timing-v1` objective compares a frozen candidate with the fixed, evaluated Root under the same contract. It reports `U = exp(log U)`, with arithmetic means over the relevant language workloads or timing cells.

| Component of `log U` | Comparison |
| --- | --- |
| `-7 × mean(L_candidate − L_Root)` | Final validation loss on Llama130M/Muon and Llama60M/AdamW |
| `-0.30 × mean(log(B_candidate / B_Root))` | Collective-ring bytes from the start of each language training run through the first scheduled validation that meets its frozen loss target |
| `+0.10 × mean(log(T_Root / T_candidate))` | Comparable mean step times for the fixed 350M/AdamW BF16 and FP32 timing cells |

Each language workload requires final loss at most `1.04` times its same-contract Dense final loss and a bytes-to-target ratio at most `1.05` against the fixed Root. CIFAR100 final validation accuracy may be at most `0.75` percentage points below Dense. The bytes gate applies to each language workload individually. Vision and timing have no communication-ratio gate under this objective. Parent changes leave the Root references fixed.

For each language workload, use the first observed scheduled validation with loss at or below the frozen target. Both Root and candidate need compatible evidence, including complete cumulative training communication from step zero. The target must first be reached after compression starts in the Root run. Candidates receive credit for their first observed attainment at any scheduled validation. The template schedules validation at the first update, every 500 updates and the terminal update, with each scheduled update evaluated once. Set both `utility.communication.targets.<workload>.target_loss` values before contract activation. Each `eval_every` must schedule at least one validation after the Root compression onset and before the terminal update. Earlier v6 and migrated v5 measurements do not establish the v7 targets or an eligible v7 Root. Measure validation overhead separately from communication-metering overhead.

Use the shared [communication accounting rules](#communication-accounting-v6-and-v7). Checkpoint continuation retains metered bytes and validation points through the restored checkpoint, then adds evidence from the resumed segment. A complete trajectory with no qualifying validation records `target_not_reached`. Missing validation or communication coverage makes the measurement unavailable. The 350M timing cells run separately from this training communication measurement.

Official U requires passed quality and bytes-to-target gates plus complete, comparable evidence. A qualifying Root evaluated against itself has U = 1. Missing or incompatible evidence leaves the `root_utility` score unavailable. U does not add a magnitude threshold for research advancement. Engineering continues to report its implementation timing evidence and inherited, provisional quality separately.

## Fixed training tasks
| Phase/task | Fixed training settings | Quality evidence |
| --- | --- | --- |
| Development experiments: `llama130m_muon` | Llama130M, Muon, BF16, seed 1243, sequence length 256, per-device batch 128, 4000 updates within the fixed 20000-step schedule; matrix LR 0.01, scalar LR 0.001, activation checkpointing | Completed final loss / same-contract dense final loss <= 1.04 |
| Final evaluation: `llama60m_adamw` | Llama60M, AdamW, BF16, seed 1243, sequence length 256, per-device batch 128, 5000 updates within the fixed 8393-step schedule; LR 0.0025, activation checkpointing | Completed final loss / same-contract dense final loss <= 1.04 |
| Final evaluation: `resnet18_cifar100_muon` | ResNet18/CIFAR100, 40 epochs / 14080 updates, 4 GPUs, batch 32 per GPU, 2 workers, FP32, Muon matrix LR 0.02 / scalar LR 0.0005, weight decay 0.0005, seed 1243, epoch cosine schedule, no LR warmup | Final-epoch accuracy on 5000 fixed validation images from official training data; default drop <= 0.75 percentage point against same-contract dense, operator configurable; no best-epoch selection |
Vision optimizer/augmentation settings inherit CIFAR100 CM046/CM047; v3 changes the data protocol. Split official training data by class with a local RNG seeded 1243: shuffle each class in ascending label order, reserve its first 50 indices, and sort the resulting train/validation index lists. This gives 45000 training and 5000 validation images. Train alone uses random crop/flip; validation uses only tensor conversion/normalization. Both arms use identical split hashes and the fixed 40-epoch schedule. Daily evaluation never loads official test data. Compression choices belong to the candidate.
After search ends, the operator can freeze a few candidates and retrain with the same 45000-image recipe for one-off official-test confirmation. The seed runner supports `--evaluation-split test --validation-per-class 50 --split-seed 1243`; this does not authorize Researcher GPU work outside managed entrypoints or add a per-Node test stage. Keep that confirmation separate from search feedback.
Root bootstrap evaluates the already-fixed baseline A0 on all three quality tasks and fresh formal timing under this same contract. It has no development/selection loop. Establish matching dense references and reevaluate Root after a budget/contract change; do not reuse old scores by replacing their hash. Saved runs retain their recorded contract and budgets.
## Root communication budget (v6)
The fixed cap is `communication.max_root_ratio: 1.05` against the same-contract Root for each workload, with accounting `collective-ring-bytes-v1`. Parent selection does not reset or increase it. Establish new matching Root communication evidence before comparing candidates; missing or incompatible evidence cannot establish eligibility.

For v6 timing, compare every repetition against the fixed Root's mean communication for the same cell and measured window. A short timing window cannot substitute for full-training accounting.

## Communication accounting (v6 and v7)

The host models collective-ring bytes from supported standard NCCL collective operations, payload dtype/count and communicator size. The metric represents modeled collective payload, without measuring NIC traffic. Account for training communication from the dense prefix, compressed gradient values and indices, optimizer collectives, scalar synchronization, refreshes and adaptive updates. Setup, evaluation and checkpoint-only collectives are outside training windows. Preserve per-rank evidence and continuation coverage. Over-budget runs can inform research without qualifying for selection. Use supported NCCL and preserve metering boundaries. Other transports and CUDA graph replay are outside this accounting version.

## Candidate-owned method adaptation
- Commit `method_policy.py` with `configure_compression(args, workload)` and implement the method through the shared communication hook. Define the per-workload compression settings/mapping, including any state-dependent policy, before Final evaluation; verify support for matrix and convolution gradients.
- The runner passes the exact workload or timing-cell name from the active contract to `configure_compression`. Verify the dispatched compression settings in each measured workload, including both timing cells.
- Stock GreedyLoRE vision rank 64, dense prefix 4000 updates and refresh gap 1200 are method defaults only. They are not fixed constraints on candidate rank, compression start, refresh, communication or adaptive policy. Declare candidate choices and effective timing cycles/events consistently.
- The policy receives compression parameters only; returning training fields is rejected. Dense references keep compression disabled. Candidate policy must not change fixed data, training budget, optimizer, seed, precision or evaluation settings.
## Final evaluation and recovery
- `research finish` requires completed passing development validity/quality/resource evidence only. Development timing remains optional. Freeze the selected SHA/design/policy/workload mapping first; run fresh mandatory final timing and both final quality tasks afterward, without reopening development or tuning from feedback.
- Fixed timing uses Llama350M/AdamW, BF16 and FP32, four GPUs, batch 1 per GPU, the contract’s repetitions and complete-cycle policy. Match the measurement window, GPU count and models, and NCCL settings. Each run needs distinct GPU UUIDs. Timing remains comparable across topology and NUMA placements when those checks pass. Timing magnitude introduces no new promotion gate. Saved v1/v2/v3 contracts retain Llama130M timing; never reuse their timing as a 350M reference.
- Optional development timing has cumulative limits of 5 completed / 15 total executions. Mandatory final timing is separate and cannot reuse development measurements. Completed final-component results may be reused only to recover that same frozen evaluation.
- Default infrastructure retry limit is 2 per final component; retain other completed components. Vision retries start from scratch, with no exact checkpoint-resume claim. Retain failures and all measured results. All final components must be terminal or explicitly skipped before independent Analysis starts. Engineering also requires eligible Final evidence under the saved policy.
- Final results describe transfer/robustness of a development-selected method. Their reuse by later Nodes makes them available research evidence rather than independent campaign-level held-out evidence.

## Timing declaration and evidence

Declare `timing.period_steps` in new submissions. Use the full effective cycle, including interacting schedules, or null for a nonperiodic method. `requested_steps` is optional. Historical submissions may omit `timing`. The host aligns its window to complete cycles, normally 400 steps and at most 800, with two repetitions. Only `grader.args.timing_measured_iterations` can override the request, within those bounds and alignment rules.

The harness records `timing_cycle.period_steps` and per-rank `rank_event_steps` as 1-based update numbers. When timing enables it, the default hook records actual refreshes in `state.timing_refresh_steps`. Preserve this telemetry, and set `state.timing_period_steps` if the full cycle differs from `update_proj_gap` (null for nonperiodic methods). Record actual maintenance events for all schedules. Multiple events per step or cycle are allowed. Rank event lists must be ordered, within the measured window and consistent across ranks. Fixed-period evidence must repeat the pattern across measured cycles. Null-period events may be irregular or absent. This validates the declared schedule over the measured window. Rare events outside it remain unmeasured.

Cycles beyond the cap, missing or disagreeing events and missing matching reference windows leave raw timing available without establishing an eligible performance claim. Dense caches can supply an actually measured 800-step reference as `efficiency.json.timing_windows["800"]` with `measured_iterations: 800` and `cells` under the same contract and hardware protocol. Use a matching measured window for Root U as well. Extrapolation and relabeling are forbidden.

## Advisory utility
Contracts v3–v6 use `U = S * exp(-mean(candidate_loss - Root_loss over the two language tasks))`, version `mean-log-ppl-ratio-v2`. Changes are signed: language improvements raise U and regressions lower it. S uses the stage-matched Root timing reference. Vision validation accuracy has its own quality gate. This U is advisory. Saved v1/v2 contracts keep `worst-ppl-discount-v1`.

## Existing-Run prospective policies

A host-installed quality-only prospective policy can tighten language loss ratio to 1.04 and vision accuracy drop to 0.75 percentage points while preserving the saved v5 workload contract hash and original Dense references. `notes/toolkit/evaluation_policy.json` publishes the active policy hash, thresholds, `communication_enabled: false` and grandfathered Node IDs; their historical rules remain unchanged. New results carry an explicit policy hash and base contract hash. This migrated v5 policy does **not** enable communication accounting, a communication gate, runner instrumentation or a Root replay. The v6 communication protocol above applies only when the workload contract itself enables it.
