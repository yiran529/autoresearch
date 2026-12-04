# Committed entry and diagnostic setup

## Preflight a candidate

After committing `submission.yaml` and candidate code, run from the authenticated Worktree:

```bash
autoresearch preflight --sha "$(git rev-parse HEAD)"
```

- Checks the committed source, saved contract, active assignment and host-declared resources. Reports `candidate_sha`, `contract_hash`, `entry_sources` and per-phase `checks`. Failures return a nonzero exit with `phase` and `reason`.
- Identifies fixed runner Git blobs and checks static entry syntax and the CPU namespace. AST checks do not import code, resolve dependencies or establish semantic equivalence. The staged runtime check separately exercises CPU tensor IPC after setup.
- Reports missing legacy assets without restoring them or switching protocols. This diagnostic aid spends no Attempt, execution, lease or budget and adds no gate.

## Run a single-node DDP diagnostic

Use this as the argv of a managed diagnostic:

```bash
python /run/coral-ipv4-launch.py --nproc-per-node 2 --port 0 experiments/probe.py
```

The task package also exposes `python -m autoresearch.ipv4_launch`. Diagnostics supply localhost and IPv4 loopback, subject to explicit host name-service mounts. The helper uses the chosen interpreter and static rendezvous at `127.0.0.1`. It neither reserves devices nor changes formal recipes.

Port 0 chooses an available IPv4 port. There is a short race between releasing the probe socket and torchrun binding it. A managed fixed port can use `--port 23456`. A bind failure requires a new diagnostic request under the normal budget.
