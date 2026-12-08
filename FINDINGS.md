# Findings

Question: at 60 outer iterations on Omniglot 20-way 1-shot, does MAML++ already beat MAML on test accuracy? The paper reports the gap at its full budget of 75,000 iterations (Table 1 of arXiv 1810.09502v3: 97.65% vs 91.27%). Our budget is 0.08% of that.

## Primary result (actual local execution, separately implemented local validation)

- Over 5 paired training seeds, MAML++ minus MAML test accuracy averaged +1.55 percentage points, with a 95% t interval of -0.14 to +3.24 points (4 degrees of freedom).
- The sealed target was an interval entirely above 0. The interval crosses 0, so the verdict is inconclusive. It is not a tie either, because the interval runs past the 2.0 point equivalence margin.
- MAML++ was ahead on 5 of 5 seeds: +3.63, +0.83, +1.12, +2.08 and +0.08 points.
- Each run scored 120 test tasks with 20 target images each, so 2,400 predictions per run and 12,000 per arm.

## Control beside it

MAML ran from the same upstream code, seeds, test tasks and budget. It differs from MAML++ in three flags: learned per-layer per-step inner rates, per-step batch norm statistics, and the multi-step loss.

| Seed | MAML correct of 2,400 | MAML++ correct of 2,400 | Difference (points) |
|---|---|---|---|
| 1 | 1,180 (49.17%) | 1,267 (52.79%) | +3.63 |
| 2 | 1,153 (48.04%) | 1,173 (48.88%) | +0.83 |
| 3 | 1,154 (48.08%) | 1,181 (49.21%) | +1.12 |
| 4 | 1,095 (45.62%) | 1,145 (47.71%) | +2.08 |
| 5 | 1,245 (51.88%) | 1,247 (51.96%) | +0.08 |
| All | 5,827 of 12,000 (48.56%) | 6,013 of 12,000 (50.11%) | +1.55 |

## Mechanism check

The MAML++ learned inner rates moved from their 0.1 start on 5 of 5 seeds. Mean absolute shift over 60 rates per seed ranged from 0.0066 to 0.0084, against a sealed threshold of 0.005. So the learned rates did change at this budget. Whether that change caused the accuracy gap is not tested here, because the arms differ in all three flags at once.

## Checks on the numbers

- An independent validator recomputed everything from the raw test_summary.csv files and passed 142 of 142 checks. It rejected 6 of 6 planted corruptions, including a change of one correct prediction out of 2,400.
- The validator found one small discrepancy: the analysis script used t = 2.776 instead of 2.7764 for the interval. Each end moves by 0.00027 points, and neither the two-decimal values nor the verdict changes.
- Clean rerun of seed 1 for both arms in the same locked environment: test accuracy and per-epoch validation accuracy came back bit equal (tolerance 1.0 point).

## What failed

- The primary target was missed: the interval includes 0.
- Before the seal, two development smoke runs failed and were kept. A multiprocessing spawn crash on macOS was fixed with a fork launcher, and a pause setting was corrected. None of the 10 evaluation runs failed.

## Limits

- Below the precision floor. The sealed plan estimated that 5 seeds resolve a gap above about 1.8 points. The observed mean of 1.55 points sits under that, so this cohort cannot separate it from 0.
- 60 outer iterations, 0.08% of the paper's budget. Absolute accuracies (about 46% to 53%) are far below Table 1 (91% to 98%) and are not comparable to it.
- One task (Omniglot 20-way 1-shot), CPU only, task batch 8 as in the released config (the paper text says 16). The test ensemble used the top 5 validation epochs (the upstream default; the paper text says top 3).
- Our result does not contradict the paper: the direction matches, and the paper makes no claim about this budget.

## Unrun

- Clean rerun of seeds 2 to 5 (about 40 minutes): `cd toolkit && python3 -m prt heavy -- <package>/environment/.venv/bin/python -B <package>/scripts/rerun_clean.py maml_seed2 mamlpp_seed2 maml_seed3 mamlpp_seed3 maml_seed4 mamlpp_seed4 maml_seed5 mamlpp_seed5`
- More seeds to bring the interval width below the observed gap. Not planned; the cohort was fixed before the results.
- Ablation arms with one MAML++ change at a time. Not planned at quick depth.
- Literature search for later work on early-budget MAML++ behaviour. Not run at quick depth.
