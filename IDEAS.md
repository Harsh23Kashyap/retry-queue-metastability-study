# IDEAS

## Candidates

1. Remedy comparison on randomized shocks: FIFO with fixed retries (control), FIFO with exponential backoff (capped at 64 steps and uncapped), and separate queues with originals first. Measures recovery rate and post-shock pending. Tests the Section 2.3 sentence directly. Cost: seconds of CPU.
2. Safe and unsafe boundary map: sweep shock size and duration on a grid and report the smallest unsafe shock for each (r, T) pair. The source bundle has a commented-out figure of this kind (`retry-storm_criticalQ_basedon_timer_s40.pdf`), so the authors may already hold it; it would add little.
3. Finite retries: bound retries per request at k and test the footnote claim that finite retries do not remove metastability. Cheap, but the footnote is a side remark.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Huang et al., "Metastable Failures in the Wild" (OSDI 2022), cited in arXiv 2606.00942v2 as the prevailing account of retry storms. Whether it or later work already measures priority queueing against exponential backoff in this model is unknown.

## Chosen hypothesis

Candidate 1. Mechanism: with separate queues the server serves all original requests first, so while s > r every original is acked within one service step and pending drains regardless of the retry backlog; with FIFO the retries sit in front of originals and useful acks fall below r.

Hypothesis: across FIFO-unsafe random shocks, separate queues recover on every unit (Wilson 95% lower bound at least 0.90) and have lower mean post-shock pending than uncapped exponential backoff on most units.

Outcomes that can be told apart:
- Supported: priority recovery lower bound at least 0.90 and priority lower on more paired units than higher, sign test p < 0.05.
- Partly supported: priority recovers, but uncapped backoff has lower post-shock pending (the latency sentence fails).
- Not supported: priority fails to recover on some FIFO-unsafe units and the lower bound is below 0.90.
- Inconclusive: fewer than 35 FIFO-unsafe units, or the latency comparison does not separate.
