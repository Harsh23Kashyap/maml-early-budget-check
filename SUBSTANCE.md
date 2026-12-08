# Substance

## What an expert learns

At 60 outer iterations on Omniglot 20-way 1-shot, MAML++ led MAML on 5 of 5 paired seeds by a mean of +1.55 points, but the 95% interval (-0.14 to +3.24) crosses 0, so the early-budget advantage is not resolved at this cohort size, even though the learned inner rates already move on every seed.

## Strongest objection

Five seeds were too few for a gap this small. The sealed plan said 5 seeds resolve about 1.8 points, and the observed gap is 1.55, so an inconclusive verdict was likely before the runs. Also, the arms differ in three changes at once, so the observed movement of the inner rates cannot be credited with the accuracy gap. And 60 iterations on CPU is far from the regime the paper evaluates, so nothing here bears on the paper's Table 1.

## Auditor verdict

Accept. The claims trace to validated outputs, the result is reported as inconclusive with its interval, and the objection above is stated on the site and in FINDINGS.md. It is small but not thin: the plan, seeds and test tasks were sealed first, and an independent validator and a clean rerun confirm the numbers.
