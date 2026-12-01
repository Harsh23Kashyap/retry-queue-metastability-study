# GAP

## Demonstrated

- arXiv 2606.00942v2, Section 2.2: a two-agent lock-step model (retrier with a fixed 4-step retry timer, server with s CPU units per step and an unbounded FIFO queue) under an open-loop client at rate r. Three 100-step runs (no shock, safe shock, unsafe shock) show bounded pending requests in the first two and unbounded pending with collapsed goodput in the third (Figure 2).
- The data is synthetic; there is no trace or production system. Assumptions: indefinite retries, infinite server queue, lock-step steps, a single centralized retrier standing in for all clients.
- Section 2.3 and Section 6 state two remedies in words: exponential backoff "eliminates the failure", and prioritizing original requests over retries (separate queues) eliminates it "without the latency penalty of backoff". No run, figure or number is given for either remedy in the published text; the source bundle holds an unreferenced figure file named `retry-storm-exp-backoff-vector-field.pdf` whose inclusion is commented out.

## Reproducible here

- The model is about 25 lines of pseudocode with no data and no released code; it is reimplemented in `src/retry_storm.py` with the Python standard library. The 100-step baseline runs in under 1 second of CPU (receipt in `results/baseline/`).
- Shock size and duration are not stated, and the Figure 2 caption (s = 35, r = 30) disagrees with the file names and plotted values (r = 35, s = 40). Both settings are run; the target is the ordering, not exact values.

## Weakness

- The remedy claims, including the comparative latency claim (separate queues beat backoff on latency), have no measurement behind them in the paper.
- Exponential backoff is unspecified: no cap, no jitter. Whether backoff "eliminates" the storm can depend on the cap, because with a cap c and W pending requests the retrier still sends about W/c retries per step.
- Figure 2 is three hand-picked runs with deterministic load; how often a random shock is unsafe, and how often each remedy recovers, is not reported.

## Prior work

- Huang et al., "Metastable Failures in the Wild" (OSDI 2022), cited by the paper as the prevailing characterization, describes retry-driven workload amplification and lists retry and queueing policies as mitigations; it was not read for this package, so whether it measures priority queueing against backoff is not known here.
- Bronson et al., "Metastable failures in distributed systems" (HotOS 2021), cited by the paper, introduces the term. Not read here.
- No literature search was run (quick depth).

## Outcomes

- Useful: on randomized shocks that are unsafe under FIFO with fixed retries, a measured recovery rate for priority queueing and for backoff, plus a paired post-shock pending comparison that either confirms or contradicts the "no latency penalty" sentence.
- Tie: priority and uncapped backoff both recover on every unit and their paired post-shock pending does not separate under the sign test.
- Failure: the reimplementation does not show the Figure 2 ordering (baseline outside tolerance), which would make any remedy result uninterpretable.
