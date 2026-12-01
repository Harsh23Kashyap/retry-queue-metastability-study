# Exposure ledger

Everything seen before the seal, so the evaluation cohort stays unseen.

| When (2026-12-01) | What ran | Seeds or inputs | What was seen |
|---|---|---|---|
| Before seal | scripts/baseline.py | deterministic arrivals, r35 s40 and r30 s35, Δ in {5, 10, 15, 20, 25, 30, 40} | full outputs in results/baseline/baseline.json |
| Before seal | tests/test_model.py | deterministic arrivals; seed 3 for the repeatability test | pass or fail only, plus one deterministic shock (20 extra for 16 steps) recovering under priority |
| Before seal | scripts/dev_power.py | development seeds 9000 to 9019 (20 units), arms fifo, backoff cap 64, priority | recovery counts and the paired priority minus capped-backoff pending difference (results/dev/power.json) |

Not seen: evaluation cohort seeds 1 to 48 in any arm, and the uncapped-backoff arm on any seed. The uncapped arm was added after the development check showed capped backoff recovering on 0 of 19 FIFO-unsafe units; see PROTOCOL.md, Methods.
