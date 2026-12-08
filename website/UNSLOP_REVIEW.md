# Unslop review

Method: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), signs list in references/signs.md. Screens looked at as images after the passing QA run: desktop-home.png (1440 wide), tablet-text-200.png and phone-text-250.png.

## Direction

- Product: an independent check of whether the MAML++ training changes help after 60 outer iterations, with each seed open to inspect.
- Character: exact, patient, a little handmade.
- World: Omniglot handwriting on squared exercise paper.
- Moment: the paired-difference strip, the only chart.
- Signature: the paired tick joining each seed's MAML and MAML++ strokes, used in the chart and in the seed cards only.

## Audit, sign by sign

- Surfaces and color: no gradients, glows, blobs or neon borders. One accent (#0a65c1) on the selected seed, the interval, links and the primary buttons; all other marks in muted ink. Hairlines at 10% of the text color. None found.
- Type: headings at weight 400, labels at 600 at most, sentence case, no tracked uppercase, no italic, figures in Menlo with tabular numbers. None found.
- Icons: no emoji, no icons. None found.
- Spacing: steps on the 4px grid (rem multiples of 0.25); equal seed buttons and cards share padding. None found.
- Copy: no exclamation marks, no hype, labels without trailing periods, every figure with its denominator. One sign found: automatic hyphenation split words inside claim sentences ("in-terval", "sensi-tive") on desktop. Fixed by setting hyphens to manual on paragraphs, list items and values.
- Components: one chart, muted grid, mono labels, one highlight color; seed cards hold numbers and the pair tick, no sparklines or badges. None found.
- Hero: asymmetric split, question and finding left, chart right, one primary action. None found.
- Motion: only the user-started step-through, finite, hidden under reduced motion; hover is a 120 ms color change. None found.
- Template check: the headline, kicker and chart name the setting (Omniglot 20-way 1-shot, 60 outer iterations, 5 seeds) and would not fit another study.

## Enlarged text

- Tablet at 200%: reads in one column; the chart scrolls sideways inside its labelled region, so its right edge is cut in the static screenshot by design.
- Phone at 250%: the screenshot is 33,133 px tall and too small to read at review scale; the QA runner's overflow and narrow-column checks pass for it. Not judged by eye.

## Result

QA rerun after the fix: 40 of 40 checks passed.
