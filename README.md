# Separate retry queues in a metastable retry-storm model

An independent study of the Figure 1 model in "Characterizing Metastable Faults and Failures" (arXiv 2606.00942v2, CC BY 4.0). We reimplemented the model in plain Python and tested one remedy: serving original requests before retries.

## Question

When a load shock leaves a FIFO server stuck in a retry storm, does serving originals first recover it more often than exponential backoff?

## Finding

- Setting: r = 35 new requests per step, s = 40 served per step, timeout T = 4, 300 steps, seeds 1 to 48, shocks of 10 to 40 extra requests per step for 8 to 24 steps from step 20.
- All 48 of 48 shocks were FIFO-unsafe. Separate queues recovered on 48 of 48 (Wilson 95% lower bound 0.926, target 0.90). Label: fresh reproduced.
- Control: FIFO with fixed retries recovered on 0 of 48; capped and uncapped exponential backoff each recovered on 0 of 48.
- Against uncapped backoff, mean pending after the shock was lower on 48 of 48 paired units; median difference -3,249 requests, sign test p = 7.1e-15.
- Limit: capped and uncapped backoff gave identical outputs on 48 of 48 units, and we have not investigated the cause. The comparison is against an arm that also never recovered.

## What was reproduced, extended and built

- Reproduced (reimplementation): the no-shock steady state (goodput 35, pending 70) and the safe/unsafe boundary (extra load 5 safe, 10 unsafe). See BASELINE_FIDELITY.md.
- Extended and measured: the four-arm comparison above under a protocol sealed before the run (PROTOCOL.md, results/freeze.json).
- Application: website/ shows the 48 shocks, a per-seed evidence table for the 4 arms, a two-arm comparison, step playback and a JSON export with provenance.

## Run it

```
cd environment && uv sync && cd ..
environment/.venv/bin/python -m pytest -q tests
python3 -B validate/validate_extension.py results/extension validate-check.json
environment/.venv/bin/python -B -I scripts/rerun_clean.py     # clean rerun into results/rerun-1
cd website && npm ci && npm run build && npm run check && npm run preview
```

The first sealed run (scripts/run_extension.py) already wrote results/extension/; rerun_clean.py repeats it in a separate folder so the first outputs stay untouched. The preview binds 127.0.0.1. Set SITE_BASE to the serving path before `npm run build` (default `./`).

## Evidence labels

fresh reproduced (primary result), separately implemented local validation (validate/, 6 of 6 checks, 8 of 8 corruptions rejected), clean rerun (byte-identical outputs), locally QA checked (38 of 38 QA checks), awaiting deployment (site).

## Limits

- A reimplementation, not the authors' code. We chose a one-step delay each way, acks that carry the request id, goodput as acks that remove a pending request, and the shock range.
- Every cohort unit was FIFO-unsafe, so nothing here covers shocks FIFO survives.
- With strict priority and s > r, recovery follows almost directly from the arithmetic.
- The Figure 2 caption (s = 35, r = 30) disagrees with its plot values (r = 35, s = 40); we used the plot values.

## Licenses and credits

Our code and text: MIT (LICENSE). The paper is CC BY 4.0 and is summarised in our own words. Design checklist: Unslop by Damir Sokolovsky, CC BY 4.0. See THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

Written by Harsh Kashyap with AI assistance. Not affiliated with or endorsed by the paper's authors or Cornell University.
