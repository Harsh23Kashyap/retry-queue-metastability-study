# Unslop review

Method: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), references/signs.md, applied to the QA screenshots. Screenshots opened: 3 of the 3 allowed (desktop-home.png from the first QA run, tablet-text-200.png and phone-text-250.png from the second).

## Signs found on the first run and fixed

- Chart: the axis caption under the backlog ladder was cut off at the bottom of the viewBox. Fixed by making the viewBox taller.
- Numbers in mixed formats in the evidence table: whole counts had thousands separators, the last-20-steps mean did not (7739.9 next to 4,261). Fixed: one en-US format with separators everywhere.
- Row labels in the evidence table rendered at the browser's bold weight. Set to 500, inside the 400 to 600 range.
- Automatic hyphenation split words in body copy ("ex-ponential", "nev-er"). Turned off for paragraphs, list items and cells.

## Signs checked and not present

- No hue gradients, gradient text, glows, coloured shadows or blobs. Surfaces are graphite neutrals with hairline borders.
- No emoji, no icons, no badges, no exclamation marks, no uppercase tracked labels, no italic for emphasis.
- One accent (#94605c): the primary action, the export button, links and the selected tick in the chart. Every other tick sits in a neutral step.
- One measured chart; the saved example is a label and value list, not a second chart.
- No looping or entrance motion. The only motion is the user-started walk through the 48 shocks, which is hidden under reduced motion.

## Enlarged text

- Tablet at 200%: reads in one column; the chart and the evidence table scroll inside their labelled regions; no text squeezed.
- Phone at 250%: the QA checks for overflow and squeezed columns passed. The full-page screenshot is 26,181 px tall and scales down too far to read as one image, so it was not judged by eye. Not independently verified by eye: phone 250% legibility.

## Template check

The headline, the backlog ladder and the step-range signature name this study's own objects (retries, shocks, pending requests). Swapping in another product name would not fit the page.

## QA

First run: 35 passed, 3 failed (reduced-motion play button still shown because a display rule overrode `hidden`; layout shift 0.115 and 0.114 in Lighthouse). Report kept in qa/history/. Second run after the fixes: 38 passed, 0 failed.
