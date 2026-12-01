# BASELINE_FIDELITY

Sections Reported, Ours and Tolerance were written on 2026-12-01 before any simulation ran. Verdict was added after the run.

## Reported

- Source: arXiv 2606.00942v2, Section 2.2, Figure 1 (listing) and Figure 2 (goodput and pending requests over 100 steps, three runs: no shock, safe shock, unsafe shock).
- Text claims: under an unsafe shock the pending backlog grows unbounded and goodput collapses; a safe shock causes temporary disruption and a short goodput boost.
- Values read off the plot (approximate; the text gives none): no-shock goodput flat at 35; safe-shock goodput peaks near 40 and returns to 35 by about step 65; unsafe-shock goodput falls to about 7 to 12 by steps 70 to 100; no-shock and safe-shock pending stay below about 125; unsafe-shock pending passes 500 near step 45 and reaches about 1,700 at step 100.
- The authors released no code, logs or outputs, so this is a reimplementation, not a released-output replay.

## Ours

- Model: `src/retry_storm.py`, a stdlib Python reimplementation of the Figure 1 listing. No author code.
- Setting: r = 35, s = 40, T = 4 as the primary setting, because the figure file names (`r35_s40_t4`) and the plotted no-shock goodput of 35 fit it; the caption's r = 30, s = 35 is run as a second setting.
- Choices the paper does not state, fixed here: a message sent in step t is received in step t+1 in both directions; a retry and its ack carry the original request id, so an ack for any copy removes the request from pending; goodput counts only acks that remove a pending request (counting every ack would keep goodput at s during the storm, which contradicts the plotted collapse); arrivals are exactly r per step (no randomness) in the baseline.
- Shock: the paper does not give shock size or duration. The red lines sit near steps 20 and 36, so the shock adds Δ client requests per step for steps 20 to 35 (16 steps). Δ is swept over {5, 10, 15, 20, 25, 30, 40}. "Safe" is the largest swept Δ after which pending recovers; "unsafe" is the smallest swept Δ after which it does not.
- Run length: 100 steps, matching Figure 2.

## Tolerance

Stated before running. The target is the ordering and the shape, not exact plotted values, because the shock is unspecified.

1. No shock: 10-step moving-average goodput within 35 ± 2 over steps 20 to 99, and pending never above 125.
2. Safe shock: peak moving-average goodput above 35, and pending at step 99 within 10% of the no-shock pending at step 99.
3. Unsafe shock: pending at step 99 above 500 and higher than at step 79; mean useful acks over steps 70 to 99 below 17.5 (half of r).
4. At least one swept Δ is safe and at least one is unsafe, so the threshold exists inside the sweep.

All four must hold in the primary setting for "within tolerance". The caption setting is reported but does not decide the verdict.

## Verdict

Within tolerance (actual local execution, 2026-12-01, `results/baseline/baseline.json`, receipt `results/baseline/receipt-baseline.json.gz`).

Primary setting r = 35, s = 40, T = 4:
1. No shock: moving-average goodput 35.0 at every step from 20 to 99; pending maximum 70 (bound 125). Pass.
2. Safe shock, Δ = 5: peak moving-average goodput 40.0; pending at step 99 is 70, equal to no shock. Pass.
3. Unsafe shock, Δ = 10: pending 925 at step 79 and 1,425 at step 99; mean useful acks over steps 70 to 99 is 10.8 (bound 17.5). Pass.
4. Threshold inside the sweep: safe at Δ = 5, unsafe at every Δ from 10 to 40 (6 of 7 swept values). Pass.

Caption setting r = 30, s = 35: same ordering; safe at Δ = 5 (pending 60 at step 99, equal to no shock), unsafe from Δ = 10 (pending 1,260 at step 99, mean useful acks 9.0 over steps 70 to 99).

Discrepancies: the unsafe values (pending 1,425 to 2,100 at step 99, useful acks 7.0 to 10.8) sit in the range read off Figure 2 (about 1,700, 7 to 12), but the shock size behind Figure 2 is unknown, so this is agreement in shape and order of magnitude, not a value match. Figure 2 only bounds no-shock pending below about 125; ours is 70, a value set by our choice of a one-step delay each way, which the paper does not state.
