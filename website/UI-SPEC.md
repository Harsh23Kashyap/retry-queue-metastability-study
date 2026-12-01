# UI-SPEC: retry storm study site

## Audience and job

A systems researcher (first reader: Robbert van Renesse) who knows metastable failures and wants to check, in about five minutes, what the paper's retry-storm model shows, how close our reimplementation came, and whether serving originals before retries recovers where FIFO does not. The page's job: show one saved shock, let the reader pick any of the 48 cohort shocks, compare two queueing policies on it and export the comparison.

## Visual direction (from the research object)

- Product: a reading of one model of a retry storm, a queue that keeps growing after a load spike ends.
- Character: exact, sober, a little mechanical.
- World: an operations backlog board. Requests pile up on rails; the one thing that matters is how high the pile sits after the shock is over.
- Moment: the backlog ladder, one measured chart. Four horizontal rails, one per policy (FIFO, capped backoff, uncapped backoff, separate queues). Each of the 48 shocks is a tick at its mean pending after the shock, on a log axis from 10 to 10,000 requests. The selected shock is drawn in the accent; all others are neutral. The no-shock reference band sits as a pale strip.
- Signature: the shock window written as a step range, for example "steps 20 to 43, +32 per step", shown in the same tabular form in the case picker, the evidence sheet and the export.

## Type pairing

Avenir Next for headings and text (system face on macOS, falls back to Segoe UI or the system sans), Menlo for seed ids and step ranges only. Weights 400 and 500, 600 for the finding figure. Sizes: 14, 16, 18, 22, 30 px at 1x; every size in rem so 200% and 250% text scale.

## Palette and contrast

Graphite neutrals with a slight cool tint; accent #94605c (a dusty brick, the colour of a backlog marker), claimed in the design registry. Dark scheme uses #e0b2ac for the accent as text. Every pair is in palette.json and checked by `prt contrast`.

| Role | Light | Dark |
|---|---|---|
| Page | #f6f7f8 | #17191c |
| Surface | #ffffff | #202327 |
| Text | #1d2126 | #e8eaed |
| Secondary text | #4a525c | #b3bac3 |
| Accent | #94605c | #e0b2ac |
| Hairline | #c9ced4 | #3a3f45 |

## Spacing

4 px grid: 4, 8, 12, 16, 24, 32, 48. Cards pad 20 to 24; page edge 24 at desktop, 16 at phone.

## Layout archetype

Backlog-ladder first screen: question and finding on the left, the saved shock's evidence card on the right, the ladder full width under them; then the paper half and our half as two labelled sections; then the case bench (seed picker, evidence sheet, compare picker, export); then closed disclosures for methods, limits, evidence, sources and licenses. Single column below 900 px.

## Control states

Buttons and selects: rest, hover (surface step), focus-visible (2 px accent ring, 2 px offset), pressed (surface step down), disabled (secondary text, no ring). Minimum target 44 px. The selected seed in the ladder is announced through the evidence sheet's live heading.

## Motion

One finite playback: "Walk the 48 shocks" steps the selected seed from 1 to 48, one per 600 ms, then stops. User-started, pausable, pauses on a hidden tab, hidden entirely under reduced motion (the seed picker gives the same view). No entrance animation, no looping motion.

## Copy tone

Plain sentences, denominators on every count, the setting in every heading that carries a claim. No hype, no exclamation marks, sentence case labels.

## Numbers

Every number in the static page text comes from claims.json display_values (structural tokens such as figure and section numbers are in claims-allow.txt). Per-shock numbers in the case bench come from data.json, which build/project_data.py writes from the validated results/extension/units.jsonl and build/check_projection.py compares back field by field.

## References used and the decision each informed

1. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), signs.md: one accent per chart, sentence-case labels, no mono data-label chrome; led to mono only for seed ids and step ranges.
2. The paper's Figure 2 (pending requests over steps): pending is the quantity that tells recovery apart, so the chart plots pending, not goodput.
3. /ui skill design-thinking rules: avoid the cream, serif and terracotta default; led to graphite neutrals and a sans pairing around a brick accent.
4. Toolkit site starter: loading, Retry, storage-safe preferences and provenance exports reused as is; only design and application are written here.
