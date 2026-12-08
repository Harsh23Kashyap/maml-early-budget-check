# UI spec: MAML++ against MAML at 60 outer iterations

## Audience and job

A researcher in meta-learning, or a reader who knows what few-shot classification is, who wants to know in under a minute what this small study tested, what it found and how far it is from the paper. The job: read the question and the paired result, see the five seeds behind it, open one seed and download its record with a checker that accepts it.

## Direction

- Product: an independent check of whether the MAML++ training fixes from "How to train your MAML" already help at a tiny training budget, with the evidence one seed at a time.
- Character: exact, patient, a little handmade.
- World: Omniglot, the handwritten alphabets the models learn from. Ink strokes on squared exercise paper, a marking sheet with a tally for each episode.
- Moment: one chart, the paired-difference strip. Five seed marks for MAML++ minus MAML, the mean and its 95% interval drawn as a pen stroke across a zero line and the 2.0 point margin.
- Signature: the paired tick. Every MAML and MAML++ pair is drawn as two short strokes joined by a hairline, in the chart and in the seed inspector, and nowhere else.

## Type pairing

Iowan Old Style for headings and reading text (a book face that suits a paper about a paper), Avenir Next for labels and controls, Menlo for figures and counts with tabular numbers. Weights 400 and 600 only. Sentence case everywhere.

## Palette and contrast

Neutrals are warm paper greys, kept near neutral so the ink accent carries the colour.

Light: page #f6f5f1, raised surface #ffffff, text #1c1b19 (15.78 to 1 on page), secondary #4a4843 (8.37 to 1), muted #64615a (5.66 to 1), hairline #1c1b19 at 10%. Accent ink blue #0a65c1 (5.28 to 1 on page) for the MAML++ mark, the interval stroke, links and the selected seed. MAML marks use the muted grey. Dark: page #151513, surface #1f1e1b, text #ecebe6, secondary #bdbab2, muted #9c998f, accent #7fb0ec. Exact pairs and their ratios are in palette.json and checked by the QA runner.

## Spacing

4px grid. Steps 4, 8, 12, 16, 24, 32, 48, 64. Page edge 24 on phones and 32 above 48rem. Reading measure capped at 40rem; the first screen splits question and finding on the left from the chart on the right above 64rem.

## Layout archetype

Marking-sheet split for the first screen: question, finding with its denominator, the MAML control and the action on the left; the paired-difference strip on the right as the one visual. Below it, two halves with their own headings: the paper at its full budget, then our study at 60 outer iterations, then the seed inspector, then disclosures for reproduction checks, methods and limits, evidence, and sources and licenses.

## Signature visualisation

The paired-difference strip (SVG, drawn from data.json): x axis in percentage points from below 0 to 4, a zero line, a dashed line at the 2.0 point margin, five seed marks, and the mean with its 95% interval. The selected seed is drawn in the accent, the rest in muted ink. Every number on it comes from claims.json display values.

## Control states

Seed buttons: rest (hairline border), hover (surface step), selected (accent border and aria-pressed true), focus (3px outline). Compare select: native select with a visible label. Download: primary button, ink fill with white text. Play: secondary button, swaps to Pause while running; hidden under reduced motion. Loading text with aria-busy, an explained error with Retry.

## Motion

Only the user-started "Step through seeds" playback: five steps, 900 ms apart, stops at seed 5, pauses on hidden tabs, never runs under reduced motion (the button is hidden and all seeds stay visible). Hover is a 120 ms colour change. No entrance animation.

## Copy tone

Plain, specific, with denominators. Headings name their setting ("at 60 outer iterations", "at 75,000 iterations") so no claim sits under a heading about another condition. No hype, no exclamation marks, no trailing periods on labels. No model-generated or scraped text is shown, so nothing needs redaction.

## References used

- Omniglot sample sheets in Lake, Salakhutdinov and Tenenbaum (Science 2015): the squared-paper ground and ink-stroke marks.
- Gardner and Altman style confidence-interval plots in clinical reporting: one interval against a zero line, which decided the chart form.
- Edward Tufte's paired dot plots (slopegraph family): the paired tick that joins each seed's two arms.
- Unslop by Damir Sokolovsky (CC BY 4.0): quiet chrome, one accent, one rich moment, the audit in UNSLOP_REVIEW.md.
- Printed exam marking sheets: the tally line "1,180 of 2,400" set in Menlo in the seed inspector.
