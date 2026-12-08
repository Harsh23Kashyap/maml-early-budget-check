# Baseline fidelity

Written before the development baseline ran. Results are appended under Verdict.

## Reported

- Table 1 of the paper (arXiv 1810.09502v3, page 8): Omniglot 20-way 1-shot test accuracy, MAML (authors' local replication) 91.27 +/- 1.07% and MAML++ 97.65 +/- 0.05%, after 150 epochs of 500 iterations, 3 runs each, top-3 validation-epoch ensemble on 600 test tasks.
- Figure 1 and Section 4.3: MAML++ converges faster and more stably than MAML across 3 seeds of a strided network.
- The authors release code and configs but no trained checkpoints, logs or prediction files at commit 86964701651c06e490271365fedb8789a72ef3f0 (repository tree checked: experiment_config, experiment_scripts, datasets, no saved_models or logs). So the baseline cannot be a released-output replay; it is a short local training run.

## Ours

- Same upstream code, unmodified, at the commit above; same seed-0 20-way 1-shot configs for both arms (they differ in three flags: per-layer per-step learnable inner rates, per-step batch norm statistics, multi-step loss).
- Budget overrides only: 5 epochs of 12 outer iterations (60 outer iterations, 0.08% of the paper's 75,000), 120 validation tasks per epoch, 120 test tasks, the upstream test ensemble over the top 5 epochs (upstream code default in run_experiment; the paper text says top 3), task batch 8 as in the config (paper text says 16), CPU with 4 threads, data loader workers 0.
- Launcher sets the multiprocessing start method to fork so the upstream image loader runs on macOS; no change to computation.
- Development slice: training seed 0 only, validation and test task seed 0. These seeds are excluded from the evaluation cohort.

## Tolerance

- The paper's absolute accuracies cannot be reached at 60 iterations and are not a target.
- The fidelity target is the reported ordering: MAML++ test accuracy at least as high as MAML on the development seed. Pass if MAML++ minus MAML is at least 0 percentage points on 120 test tasks. A gap below 0 by more than 2 standard errors of the per-task difference counts as an ordering failure; within 2 standard errors below 0 counts as unresolved at this budget.
- Both arms must run to completion with exit code 0 and write test_summary.csv.

## Verdict

Development run, actual local execution, 2026-12-05, training seed 0, task seed 0 (results/dev/maml_seed0 and results/dev/mamlpp_seed0, receipts and logs kept; summary in results/dev/analysis-dev-2.json):

- MAML: test accuracy 47.29% (2,400 target predictions: 120 tasks x 20), validation accuracy by epoch 37.96, 39.75, 43.25, 43.79, 44.75%. Wall clock 209.5 s.
- MAML++: test accuracy 49.83% (2,400 predictions), validation by epoch 37.21, 42.50, 46.00, 48.50, 49.25%. Wall clock 243.4 s.
- Difference MAML++ minus MAML: +2.54 percentage points. Binomial standard error of the difference, unpaired and ignoring clustering by task: 1.44 points, so the gap is 1.76 standard errors.
- Mechanism check on MAML++: the 60 learned inner learning rates (10 parameter tensors x 6 step slots) moved a mean absolute 0.0081 from 0.1, range 0.0727 to 0.1362.

Within tolerance: the ordering matches the paper (MAML++ ahead, difference at least 0) and both runs exited 0 with a test summary. One seed does not resolve the gap; that is the job of the evaluation cohort. The absolute accuracies (47 to 50%) are far below Table 1 (91 to 98%) as expected at 60 of 75,000 iterations.

Discriminating power (one calculation on the development numbers): with a per-seed standard error of 1.44 points, the 95% t interval half-width over k paired seeds is 3.58 points at k=3, 2.29 at k=4, 1.79 at k=5 and 1.51 at k=6, assuming seed-to-seed spread no larger than the binomial error. k=4 resolves a gap the size of the development gap (2.54 > 2.29); k=5 is the smallest cohort whose half-width is under the 2.0 point tie margin. The design was changed before the seal in one way: evaluation runs draw validation and test tasks from seed 100 + training seed, because the upstream code draws test tasks from the validation seed and the development run had already seen the seed-0 tasks.
