# Claims

Every sentence and number intended for the site or the email, with its evidence label and pointer. Values come from results/eval/analysis.json and results/eval-validation.json.

## C1

Over 5 paired training seeds at 60 outer iterations, MAML++ minus MAML test accuracy on Omniglot 20-way 1-shot averaged +1.55 percentage points, with a 95% t interval of -0.14 to +3.24 points.

- Label: actual local execution
- Evidence: results/eval/analysis.json#/primary/mean_diff_pp, results/eval/analysis.json#/primary/ci95_pp, results/eval-validation.json#/recomputed/ci95_pp

## C2

The sealed target was an interval entirely above 0; the interval crosses 0, so the verdict is inconclusive, and it is not a tie because the interval runs past the 2.0 point margin.

- Label: actual local execution
- Evidence: results/eval/analysis.json#/primary/verdict, PROTOCOL.md

## C3

MAML++ was ahead on 5 of 5 seeds: +3.63, +0.83, +1.12, +2.08 and +0.08 points.

- Label: actual local execution
- Evidence: results/eval/analysis.json#/per_seed, results/eval-validation.json#/recomputed/per_seed_diff_pp

## C4

Each run scored 120 test tasks with 20 target images each, 2,400 predictions per run and 12,000 per arm: MAML 5,827 of 12,000 correct (48.56%), MAML++ 6,013 of 12,000 (50.11%).

- Label: separately implemented local validation
- Evidence: results/eval-validation.json#/recomputed/correct_counts, PROTOCOL.md

## C5

Per seed, MAML / MAML++ correct of 2,400: seed 1 1,180 / 1,267 (49.17% / 52.79%), seed 2 1,153 / 1,173 (48.04% / 48.88%), seed 3 1,154 / 1,181 (48.08% / 49.21%), seed 4 1,095 / 1,145 (45.62% / 47.71%), seed 5 1,245 / 1,247 (51.88% / 51.96%).

- Label: separately implemented local validation
- Evidence: results/eval-validation.json#/recomputed/correct_counts, results/eval/analysis.json#/per_seed

## C6

The MAML++ learned inner rates moved from their 0.1 start on 5 of 5 seeds, with mean absolute shift over 60 rates per seed from 0.0066 to 0.0084 against a threshold of 0.005.

- Label: actual local execution
- Evidence: results/eval/analysis.json#/per_seed, results/eval-validation.json#/recomputed/mechanism_mean_abs_shift

## C7

As cited in the sealed protocol, the paper reports 97.65% for MAML++ and 91.27% for MAML at 75,000 iterations (Table 1 of arXiv 1810.09502v3); our 60 iterations are 0.08% of that budget.

- Label: locally frozen
- Evidence: PROTOCOL.md, results/freeze.json, BASELINE_FIDELITY.md

## C8

An independent validator recomputed the result from raw test_summary.csv files, passed 142 of 142 checks and rejected 6 of 6 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/eval-validation.json#/n_checks_ok, results/eval-validation.json#/corruption_tests

## C9

The analysis script used t = 2.776 instead of 2.7764; each interval end moves by 0.00027 points and neither the two-decimal values nor the verdict changes.

- Label: separately implemented local validation
- Evidence: results/eval-validation.json#/recomputed/discrepancies

## C10

A clean rerun of seed 1 for both arms reproduced test and per-epoch validation accuracy bit equal, against a 1.0 point tolerance.

- Label: clean rerun
- Evidence: results/rerun.json#/per_run, results/rerun.json#/matched

## C11

The sealed plan estimated that 5 seeds resolve a gap above about 1.8 points; the observed 1.55 points sits under that floor.

- Label: locally frozen
- Evidence: PROTOCOL.md, results/freeze.json

## C12

Clean reruns of seeds 2 to 5, more seeds, one-change ablation arms and a literature search are unrun.

- Label: unrun
- Evidence: CONTINUATION.md, PROTOCOL.md
