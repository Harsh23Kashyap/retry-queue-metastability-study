# Findings

## Primary result

We reimplemented the Figure 1 retry-storm model (r = 35, s = 40, T = 4, 300 steps, seeds 1 to 48). In that model, all 48 of 48 cohort shocks were unsafe under FIFO, which is above the floor of 35. Serving originals before retries (separate queues) recovered on 48 of 48 of them. The Wilson 95% lower bound is 0.926, above the 0.90 target. Label: fresh reproduced. Evidence: results/extension/analysis.json, results/rerun.json.

## Control beside it

FIFO with fixed retries recovered on 0 of 48. Capped exponential backoff recovered on 0 of 48, and uncapped backoff also recovered on 0 of 48 (Wilson lower bound 0.0 for each). From shock end to step 299, median mean pending was 3,883 requests under FIFO, 3,356 under both backoff arms and 109 under separate queues. The tail median was 70.65 for the no-shock reference and 70.375 for separate queues.

Against uncapped backoff on paired units, mean pending after the shock was lower with separate queues on 48 of 48 units, higher on 0 and tied on 0. The median paired difference was -3,249 requests and the mean was -3,230 (sign test p = 7.1e-15, target p < 0.05).

Mechanism check: under separate queues, in the 50 steps after the shock, the median share of served items that were originals was 1.0 (threshold 0.79). The share was exactly 1.0 on 32 of 48 units. Median useful acks per step were 36.2 (threshold 31.5), compared with 7.4 under FIFO and 11.9 under backoff.

## What failed

- The latency comparator was meant to be the strongest case for backoff, and it did not work as intended. Capped and uncapped backoff produced identical outputs on 48 of 48 units, so the uncapped arm added at the seal never differed from the capped arm. We have not looked into why.
- No backoff arm ever recovered, so the latency result compares a policy that recovers with one that does not.

## Limits

- This is a reimplementation of one model, not the authors' code (Nyx is not released). The paper leaves three things open, and we chose them: a one-step delay in each direction, an ack that carries the request id, and goodput counted as acks that remove a pending request.
- Every cohort unit was FIFO-unsafe (19 of 20 on the dev slice), so the cohort tells us nothing about shocks that FIFO survives.
- We chose the shock size and duration ourselves (extra load of 10 to 40 per step for 8 to 24 steps, starting at step 20). The paper does not give them. Its Figure 2 caption (s = 35, r = 30) also disagrees with its file names and plot values (r = 35, s = 40).
- When originals get strict priority and s > r, recovery follows almost directly from the arithmetic. The result is a check on the model, and on its own it says little about real systems.
- The per-arm medians come from results/writer/arm-summary.json, which a writer script built from the validated units.jsonl. The validator does not check that summary script.

## Verification

A clean rerun reproduced analysis.json and units.jsonl byte for byte. A separately written validator passed 6 of 6 checks and rejected 8 of 8 corruptions. Label: separately implemented local validation, clean rerun.

## Unrun

- Why capped and uncapped backoff match: not investigated, and there is no command for it yet.
- A cohort that includes FIFO-safe shocks: not designed or run.
- The baseline model at the caption setting (r = 30, s = 35) was checked for ordering only. It was not run through the extension.
