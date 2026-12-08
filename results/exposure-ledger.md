# Exposure ledger

What has been looked at before the seal. Evaluation runs must not reuse any of it.

- 2026-12-05, smoke runs (MAML, training seed 0, task seed 0, 2 iterations per epoch): training and validation losses seen; no test numbers (one crashed, one stopped before test). Kept under results/dev/failed-1-* and failed-2-*.
- 2026-12-05, development baseline: MAML and MAML++, training seed 0, task seed 0, 5 epochs x 12 iterations, 120 validation and 120 test tasks. Seen: per-epoch train and validation statistics, test accuracy of both arms (47.29% and 49.83%), learned inner rates of MAML++.
- Not seen: any run with training seeds 1 to 5, and any task drawn from task seeds 101 to 105.
- Design choices made after seeing the development numbers: cohort size 5 (from the discriminating-power calculation in BASELINE_FIDELITY.md), task seed 100 + training seed, mechanism threshold 0.005 (set from the 0.1 initial value, 5%, below the 0.0081 seen on the development seed; recorded here because it was chosen after seeing that value).
