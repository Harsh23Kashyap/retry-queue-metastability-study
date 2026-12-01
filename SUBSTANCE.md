# Substance

## What an expert learns

In this reimplementation of the Figure 1 retry-storm model (r = 35, s = 40, T = 4), serving originals before retries recovered on 48 of 48 FIFO-unsafe shocks, while FIFO, capped backoff and uncapped backoff each recovered on 0 of 48.

## Strongest objection

The latency comparison is weak. Uncapped backoff, added so that backoff would have its best chance, gave outputs identical to capped backoff on 48 of 48 units and never recovered. So "lower pending than backoff" compares a policy that recovers with one that does not. The cause of the identical outputs has not been investigated. A second point: the mechanism follows almost directly from s > r once originals get strict priority, so the recovery result confirms the model's arithmetic more than it tells us anything new about real systems.

## Auditor verdict

Accept (auditor, 2026-12-01). Every claim traced and recomputed from the validated units, and the clean rerun matched byte for byte. The strongest objection above stands and is disclosed on the site and in the email. See AUDIT.md.
