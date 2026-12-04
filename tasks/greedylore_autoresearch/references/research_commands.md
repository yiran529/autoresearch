# Research commands

Use managed commands from the authenticated Worktree. Follow the [shared 1800-second wait](../workflow_rules.md#waiting-and-request-identity) on the original session. Consult the [execution supplement](../workflow_research.md) for budgets, leases and SHA binding, the [evaluation reference](evaluation_tasks.md) for gates and timing, and [committed-entry preflight](managed_preflight.md) for CPU or DDP setup.

## Action lookup

Use `autoresearch research <action> --node Nxxx --file /absolute/scratch/request.json --request-id <id>`. Prepare requests in scratch. Give each deliberate new execution a new ID. Follow the recovery table when reusing an existing ID.

| Action | Request fields | Effect |
| --- | --- | --- |
| `register` | `parent_node`, `problem_ref`, `question`, `rationale`, `approach`, `checks`, active `planning_token` and `overlap_review` if required | Fix origin, first design and Parent Research base from a clean Worktree |
| `design` | `approach`, `checks` | Append a design after the old trajectory ends |
| `train` | `iteration`, full `sha`, optional `pause_after_steps` | Start or continue one trajectory |
| `timing` | `iteration`, full `sha`, optional `repeat_reason` | Run independent timing or return a matching result |
| `diagnostic` | `iteration`, `argv`, `timeout`, `scripts_dir` | Probe a paused or completed trajectory |
| `decision` | `iteration`, `action`, `reason` | Record `continue`, `revise` or `stop` and cite evidence |
| `finish` | `selected_iteration` or null, `reason`, `sha` if no design has a bound candidate SHA | Freeze selection, run Final and publish the evaluation record |
| `status` | No file | Inspect host state and request IDs |
| `wait` | No file, original `--request-id` | Wait for an existing request or retrieve its result |
| `recover` | No file | Schedule host recovery or replay publication |

`train`, `timing`, `diagnostic` and `finish` wait by default. Continue waiting on the original terminal session. It returns early when the operation reaches a result. A result may be `paused`, `completed`, `failed`, `infra_failed`, `cancelled` or `skipped`. Inspect `result.status` for the scientific action outcome and the outer status for request execution/publication. Failures print the result and exit nonzero. `--no-wait` is submit-only for host automation.

## Register

Acquire the planning lease with `autoresearch node planning acquire --wait` before reviewing the registry returned by the command. Hold it through the choice of method and Parent, overlap review and registration. Renew or release it through the [execution supplement](../workflow_research.md#registration-and-planning-lease). If staged Research is unavailable, report it without changing the run or using a different workflow.

Write `/tmp/register.json`:

```json
{
  "parent_node": "N000",
  "problem_ref": null,
  "question": "Can allocating slots across views improve loss at the same byte budget?",
  "rationale": "Explain the Parent choice, evidence gap and Engineering lessons.",
  "approach": "Explain the mechanism, competitor, communication costs, state and risks.",
  "checks": [
    "Compare support on common gradients against fixed quota.",
    "Compare validation loss, bytes to target and complete-cycle timing."
  ],
  "planning_token": "TOKEN_RETURNED_BY_PLANNING",
  "overlap_review": "Identify inspected methods and substantive differences."
}
```

```bash
autoresearch research register --node N001 --file /tmp/register.json --request-id n001-register
```

The host stores the initial specification in `research.json` and freezes its design hash before publication. The CLI creates the new assignment branch at the Parent's Research SHA after registration. `checks` is a nonempty list of predicted observations and discriminating tests. Use a real Parent question reference or null. Existing `origin + design` registrations and four-field designs remain readable and accepted for compatibility.

## Train, pause and continue

Commit the design and `submission.yaml`. Write `/tmp/train.json` with `{"iteration":1,"sha":"FULL_COMMIT_SHA","pause_after_steps":1000}`, substituting the full 40-character SHA.

```bash
autoresearch research train --node N001 --file /tmp/train.json --request-id n001-train1
```

- `pause_after_steps` is an absolute optimizer update. Periodic checkpoints alone do not pause training. Wait for the result, then review the returned record.
- At the pause, record a supported `continue` decision with `research decision`. Write `/tmp/continue.json` with the same iteration and SHA. Omit the pause field to finish or choose a larger absolute pause endpoint.

```bash
autoresearch research train --node N001 --file /tmp/continue.json --request-id n001-continue1
```

To revise, record `revise`, end nonterminal work as needed, submit `research design`, then implement, check and commit before starting a new iteration from scratch. Use a new Node for a change to the core question or hypothesis. Normal actions of a declared adaptive policy stay in the current design. A `decision` or `design` receipt records the action without starting a training job. Replaying the same request with `--full-output` exposes the concise public record without repeating the write.

## Probe, time or finish

| Action | Example | Important condition |
| --- | --- | --- |
| Diagnostic | `autoresearch research diagnostic --node N001 --file /tmp/probe.json --request-id n001-probe1` | Stage scripts from an authorized Worktree or agent scratch directory. Run inside the managed workspace and write durable results under `results/`. |
| Timing | `autoresearch research timing --node N001 --file /tmp/timing.json --request-id n001-timing1` | Use before training, during a pause or after completion. It does not load a training checkpoint or change training state. |
| Finish | `autoresearch research finish --node N001 --file /tmp/finish.json --request-id n001-finish` | Nominate a completed eligible iteration after other development work is terminal. Wait for Final and publication. |

- **Diagnostic request.** Example content is `{"iteration":1,"argv":["python","experiments/probe.py","--output","results/probe.json"],"timeout":600,"scripts_dir":"/tmp/research-N001/probe-scripts"}`. Use an absolute `scripts_dir` in your Worktree or under `/tmp/<your-agent-id>/`. The host stages it as `experiments/` and runs from the diagnostic workspace root. Read `.codex/notes/toolkit/runtime_resources.json` for data views. The host sets `CORAL_DIAGNOSTIC_CODE` and selects permitted checkpoints. Use the host interpreter and cite the returned records.
- **Timing request.** Use `{"iteration":1,"sha":"FULL_COMMIT_SHA"}`. First accepted training or timing binds the design to that SHA. For the same SHA and host timing context, the host reuses the latest completed measurement for free even with a new ID. Deliberately repeat with a nonempty `repeat_reason` and a new ID. Use the latest completed match for decisions. Host-classified infrastructure recovery defaults to two retries per SHA. Fix candidate failures through a new design/SHA. Results appear under `timings[]` and job status.
- **Finish request.** Use `{"selected_iteration":1,"reason":"Evidence supporting selection"}` or set `selected_iteration` to null if none qualifies. Supply a committed representative `sha` if neither training nor timing has bound a candidate SHA. The example command waits by default through freeze, fresh Final timing and quality, and publication. The host retires the Researcher after publication. [Final rules](evaluation_tasks.md#final-evaluation)

## Recover an existing execution

| Situation | Action | Identity |
| --- | --- | --- |
| Terminal wait or connection lost | Use `research status` to find the request. Run `autoresearch research wait --node N001 --request-id n001-train1`. | Original ID. No execution or budget charge. |
| Acceptance uncertain and `wait` reports unknown ID | Repeat the original action. | Same ID and unchanged payload. |
| Accepted host job interrupted | Inspect status and use `autoresearch research recover --node N001` before resubmitting. | Keep the accepted request. Publication replay must not rerun completed work. |
| Development infrastructure failure | Follow host recovery before retrying `train`. Preserve failures and evidence. | Same iteration/SHA. A classified `distributed_init` port conflict may use a new request ID under the existing retry limit. |
| `finish` returned `infra_failed` with component retries remaining | Run `autoresearch research finish --node N001 --file /tmp/finish.json --request-id n001-finish-retry1`. | New ID, unchanged payload and frozen selection. The host retains completed components. Vision retries start from scratch. |

Exact continuation uses a complete checkpoint before the requested endpoint. A setup-only failure can start without a checkpoint. If the only complete checkpoint is at the endpoint, an accepted retry can replay from step zero. A deliberate corrected probe is a new request and spends its applicable budget. Recovery does not reopen development or allow tuning from Final results.

## Find evidence and resources

- `research status` defaults to a bounded summary of up to 256 jobs. Use `--full-output` for details and `wait` for a particular request. Inspect `progress.development`, `progress.final`, publication and formal eligibility separately. A passing component alone does not establish candidate eligibility.
- The host writes observations, timing and diagnostic records under the Node's public files. Use execution records for details and read running results via the host commands. Use `decision.reason` for interpretation and stable evidence links. Follow `detail_ref` for exact archived content omitted from the public reading view when available. [Records](records.md)
- `checkpoint.manifest_path` or its public-relative `ref` identifies metadata. `checkpoint_path` is also metadata only. Pass `checkpoint.diagnostic_path` only inside the authorized managed diagnostic workspace. Check `access` and `retention`. Pruned payloads may leave readable metadata. Legacy paths with explicit access information obey the same boundary.
- Preserve self-check scripts and logs needed by Analysis before managed experiments with `autoresearch evidence archive --node Nxxx --request-id self-check-1 --files /absolute/scratch/check.py /absolute/scratch/check.log`. Cite the returned public-relative references. These uploads are agent-provided evidence. Record the actual command, inputs and limits.
- Managed training, timing and diagnostics borrow the host's four-GPU reservation serially through Development and Final. Use host-controlled checkpoint locations and retention. Checkpoint interval defaults to 1000 updates, with additional saves at pauses and training end. Report space or recovery failures. Temporary memory storage provides no restart guarantee.
