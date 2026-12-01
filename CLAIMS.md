# Claims

Every sentence and number for the site or the email. Machine-readable copy: claims.json.

| id | claim | label | evidence |
|---|---|---|---|
| C1 | Serving originals before retries recovered on 48 of 48 shocks that were unsafe under FIFO (Wilson 95% lower bound 0.926). | measured, fresh reproduced | results/extension/analysis.json (priority_recovered, fifo_unsafe, priority_wilson_lower); results/rerun.json |
| C2 | Mean pending after the shock was lower with separate queues than with uncapped exponential backoff on 48 of 48 units; median paired difference -3,249 requests, mean -3,230, sign test p = 7.1e-15. | measured, fresh reproduced | results/extension/analysis.json (latency_priority_minus_backoff_uncapped) |
| C3 | FIFO with fixed retries recovered on 0 of 48 units; capped and uncapped exponential backoff each recovered on 0 of 48. | measured, fresh reproduced | results/extension/units.jsonl; analysis.json (backoff_recovered, backoff_uncapped_recovered) |
| C4 | Median mean pending from shock end to step 299 was 3,883 under FIFO, 3,356 under both backoff arms and 109 under separate queues. | writer summary of validated units.jsonl | results/writer/arm-summary.json |
| C5 | Under separate queues the median share of served items that were originals in the 50 steps after the shock was 1.0 (threshold 0.79), and median useful acks per step were 36.2 (threshold 31.5). | measured, fresh reproduced | results/extension/analysis.json (mechanism) |
| C6 | Capped and uncapped backoff produced identical outputs on 48 of 48 units, so the latency comparator never recovered and the cause is not investigated. | limitation | results/writer/arm-summary.json; units.jsonl |
| C7 | With no shock the reimplemented model gives goodput 35 and pending 70; extra load 5 is safe and extra load 10 is unsafe, with pending 1,425 at step 99. | reproduced, reimplementation | results/baseline/baseline.json; BASELINE_FIDELITY.md |
| C8 | A clean rerun reproduced analysis.json and units.jsonl byte for byte, and an independent validator passed 6 of 6 checks and rejected 8 of 8 corruptions. | verified | results/rerun.json; results/extension-validation.json |
| C9 | Setting: r = 35, s = 40, T = 4, 300 steps, seeds 1 to 48, shock extra load 10 to 40 per step for 8 to 24 steps starting at step 20. | protocol | PROTOCOL.md; results/freeze.json |

C4 and C6 come from units.jsonl, which the validator checked. The summary script that produced results/writer/arm-summary.json is not covered by the validator.
