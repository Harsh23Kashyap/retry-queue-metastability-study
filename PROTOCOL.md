# PROTOCOL: separate queues versus exponential backoff in the retry storm

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `python3 -m prt seal` (record in results/freeze.json). The baseline is within tolerance (BASELINE_FIDELITY.md). The development check used seeds 9000 to 9019 only (results/exposure-ledger.md).

## Question

In the retry-storm model of arXiv 2606.00942v2 (Figure 1), do separate queues with original requests served first recover from shocks that are unsafe under FIFO with fixed retries, and do they do so with lower post-shock pending than exponential backoff, as Section 2.3 states without measurement?

## Hypothesis

Mechanism: with originals served first and s > r, every original is acked within one service step, so pending drains however large the retry backlog is. Prediction: separate queues recover on every FIFO-unsafe unit (Wilson 95% lower bound at least 0.90) and have lower mean post-shock pending than uncapped exponential backoff on more units than not (sign test p < 0.05).

## Data

Synthetic. Each unit is one Poisson arrival stream at rate r = 35 (seeded `random.Random(seed)`) plus one shock drawn from `random.Random("shock-<seed>")`: extra load Δ uniform on integers 10 to 40 per step, duration uniform on integers 8 to 24 steps, starting at step 20. No external data.

## Evaluation cohort

Seeds 1 to 48 (48 units), fixed now. The endpoint is computed over the units that are FIFO-unsafe (FIFO fixed-retry arm not recovered). Development slice: seeds 9000 to 9019, used before the seal and never part of the cohort. If fewer than 35 units are FIFO-unsafe the run is inconclusive; seeds are not added afterwards.

## Methods

- Model: `src/retry_storm.py`, lock-step, one-step message delay each way, retry and ack carry the request id, goodput counts acks that remove a pending request.
- Setting: r = 35, s = 40, T = 4, 300 steps per run (the 100-step baseline window plus 200 steps to observe recovery).
- Arms per unit, same arrival stream and shock: `fifo` (FIFO queue, fixed 4-step retry, control that defines unsafe), `backoff` (FIFO, timeout doubles after each retry, cap 64 steps), `backoff_uncapped` (FIFO, doubling without a cap), `priority` (two queues, originals before retries, fixed 4-step retry). A no-shock run on the same stream gives the reference tail pending.
- Recovered: mean pending over the last 20 steps at most 2 times the no-shock reference over the same steps.
- Design change before the seal: on the development slice capped backoff recovered on 0 of 19 FIFO-unsafe units, so comparing priority only against capped backoff would test the cap, not backoff. The uncapped arm was added and made the latency comparator; the uncapped arm has not been run on any seed.
- Runner: `scripts/run_extension.py`, which checks the seal and opens every output in exclusive mode. Shared code: `src/cohort.py`.

## Control

The strongest equally informed alternative named by the paper is exponential backoff; the latency comparator is the uncapped version, because it gives backoff its best chance to recover. FIFO fixed-retry is the reference that defines the unsafe units.

## Primary endpoint

Two parts, both computed on FIFO-unsafe units:
1. Priority recovery proportion; target Wilson 95% lower bound at least 0.90.
2. Paired difference in mean pending from shock end to step 299, priority minus uncapped backoff; target more units with priority lower than higher, two-sided sign test p < 0.05.

## Analysis plan

- Independent unit: one seed (one arrival stream plus one shock). No clustering; arms within a unit are paired.
- Precision floor: if every unit recovers, the Wilson lower bound is n / (n + 3.84), which reaches 0.90 at n = 35. The development slice had 19 of 20 units FIFO-unsafe, so 48 seeds give about 45 unsafe units; the floor of 35 is the smallest count that still clears 0.90.
- Discriminating-power check (development slice): the paired priority minus capped-backoff difference had mean -3,261 and SD 240 over 19 units. With that SD, 35 pairs give a minimum detectable mean difference of (1.96 + 1.28) x 240 / sqrt(35) = 131 requests at alpha 0.05 and power 0.9. The script's own n_needed (6,039) used an MDE of 10 requests, which is below one request per step of the 300-step window and was not meaningful; the 131-request figure replaces it. The SD for the uncapped arm is not known; if it is larger the check may be underpowered, which is recorded as a limitation, not adjusted after the run.
- Discordant-pair floor: the sign test is reported only if at least 10 units differ; otherwise the latency part is inconclusive.
- Tie: priority and uncapped backoff both have Wilson lower bound at least 0.90 and the sign test p is 0.05 or higher; equivalence margin 131 requests on the median paired difference.
- Method: Wilson score interval for proportions; exact two-sided sign test for paired differences.
- Seeds: arrivals `random.Random(seed)`, shocks `random.Random("shock-<seed>")`, seeds 1 to 48.
- Inconclusive: fewer than 35 FIFO-unsafe units, fewer than 10 discordant pairs, or the verdict rules in the runner return "inconclusive".

## Secondary measures

- Recovery proportion and Wilson lower bound for capped and uncapped backoff.
- Mechanism check: under priority, median share of served items that are originals over the 50 steps after the shock at least 0.9 x r / s (0.79), and median useful acks per step after the shock at least 0.9 x r (31.5). If the endpoint is met but the mechanism check fails, the result is reported as not explained by the stated mechanism.

## Costs

About 25 s of CPU on the laptop (48 units x 5 runs of 300 steps), estimated from the development check (7.9 s for 20 units x 4 runs). Free, local, no network.

## Rerun tolerance

The model is deterministic given the seeds. A clean rerun must reproduce `results/extension/analysis.json` exactly; any difference is a failure to investigate.

## Failure handling

- A crash or a seal mismatch is kept with its logs; the fix goes in AMENDMENT-1.md and a new run directory. Outputs are never overwritten.
- If FIFO-unsafe units are fewer than 35, report inconclusive; no seeds are added.

## Validation scope

Claims cover this reimplementation of the Figure 1 model at r = 35, s = 40, T = 4 with the stated message-delay and ack choices. They do not cover the authors' Nyx toolkit, other (r, s, T), jittered backoff, finite retries or real systems.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- The uncapped-backoff arm on any seed.
- The caption setting (r = 30, s = 35) in the extension.
