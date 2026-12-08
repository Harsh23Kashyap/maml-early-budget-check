# Protocol

## Status at registration

UNRUN; locally frozen on 2026-12-05 by results/freeze.json. Only the development slice (training seed 0, task seed 0) has been run; see results/exposure-ledger.md.

## Question

At a budget of 60 outer iterations on Omniglot 20-way 1-shot, does MAML++ (Antoniou, Edwards and Storkey, ICLR 2019) already beat MAML on test accuracy, as it does at the paper's full 75,000-iteration budget (Table 1: 97.65% vs 91.27%)?

## Hypothesis

MAML++ test accuracy exceeds MAML on the same training seed and the same test tasks at 60 outer iterations, and the MAML++ learned per-layer per-step inner learning rates have moved from their 0.1 initial value. Mechanism: the learned inner rates and per-step batch norm let the inner loop adapt step sizes from the first outer updates, while MAML keeps one fixed rate of 0.1.

## Data

Omniglot as shipped in the upstream repository at commit 86964701651c06e490271365fedb8789a72ef3f0 (32,460 images, 1623 classes), with the upstream class split from the released config (train_val_test_split 0.709, 0.031, 0.261) and rotation augmentation. 28x28 grayscale.

## Evaluation cohort

Training seeds 1, 2, 3, 4 and 5. For training seed s, validation and test tasks are drawn with task seed 100 + s, identical for both arms (paired). 120 test tasks per run, each with 20 target images (2,400 predictions per run). Seed 0 and task seed 0 are the development slice, already seen, and excluded. The cohort is fixed now and is not extended after results are seen.

## Methods

Upstream code, unmodified, run through scripts/run_arm.py and scripts/launch_upstream.py (fork start method only). Released seed-0 20-way 1-shot configs for each arm, with these overrides: train_seed s, val_seed 100 + s, total_epochs 5, total_iter_per_epoch 12, num_evaluation_tasks 120, num_dataprovider_workers 0, total_epochs_before_pause 6. Task batch 8, 5 second-order inner steps, Adam 0.001 with cosine annealing, 64 filters, 4 stages, max pooling. Test accuracy is the upstream ensemble of the top 5 validation epochs (all 5 epochs at this budget). CPU, OMP_NUM_THREADS=4.

Commands, one heavy job at a time, from the toolkit folder:

`python3 -m prt heavy -- bash -c 'P=<package>; for s in 1 2 3 4 5; do for a in maml mamlpp; do $P/environment/.venv/bin/python $P/scripts/run_arm.py --arm $a --seed $s --epochs 5 --iters 12 --eval-tasks 120 || exit 1; done; done'`

then `environment/.venv/bin/python scripts/analyze.py --split eval --out results/eval/analysis.json`.

## Control

MAML from the same code and the released MAML config, differing from MAML++ in exactly three flags (learnable per-layer per-step inner rates, per-step batch norm statistics, multi-step loss; checked by a test), same seed, same tasks, same budget. This is the paper's own control and the strongest equally informed one available at this budget.

## Primary endpoint

Mean over the 5 evaluation seeds of MAML++ test accuracy minus MAML test accuracy, in percentage points, with a 95% t interval (4 degrees of freedom). Numerical target: the interval lies above 0. The development seed showed +2.54 points.

## Analysis plan

- Independent unit: the training seed (5 paired differences). Test tasks are clustered within a seed and are not treated as independent units.
- Minimum detectable effect: with the per-seed standard error of 1.44 points measured on the development seed, the 95% interval half-width at 5 seeds is 1.79 points if the seed-to-seed spread is no larger than that; a gap above about 1.8 points is resolvable. Larger spread widens it, and the realised interval is what is reported.
- Discordant-pair floor: at least 4 of 5 seeds must show the same sign as the mean for a directional claim.
- Equivalence margin for a tie: 2.0 percentage points; a tie needs the whole interval inside (-2.0, +2.0).
- Verdicts (scripts/analyze.py): interval above 0 and the discordant floor met: MAML++ ahead; interval below 0 and the floor met: MAML ahead; inside the margin: tie; anything else: inconclusive.
- Mechanism check: mean absolute shift of the MAML++ learned inner rates from 0.1 in the final checkpoint, read with torch.load(weights_only=True) and a numpy-only allow-list; "moved" if at least 0.005 on every evaluation seed.

## Secondary measures

- Per-epoch validation accuracy curves for both arms (convergence speed, the Figure 1 claim).
- Per-seed wall clock per arm (cost of MAML++ vs MAML on CPU; not compared with Table 3).
- Range of the learned inner rates per seed.

## Costs

Development runs took 209.5 s (MAML) and 243.4 s (MAML++). Expected about 38 minutes of CPU for 10 runs, under 100 MB of checkpoints and logs.

## Rerun tolerance

A clean rerun of one evaluation seed per arm must reproduce its test accuracy within 1.0 percentage point; CPU thread scheduling can change floating point order, so bit equality is not required.

## Failure handling

A run that exits non-zero or writes no test_summary.csv is kept with its receipt, renamed failed-<n>-<name>, and repeated once in a new directory; the cause goes into AMENDMENT-<n>.md. If a seed fails twice, it is reported as missing and the analysis uses the remaining seeds with the reduced count stated. The seal is never edited; any change to a sealed file needs an amendment and a new seal label.

## Validation scope

This tests the ordering at 0.08% of the paper's training budget, on one task (20-way 1-shot Omniglot), on CPU. It says nothing about the paper's final accuracies, Mini-ImageNet, the 5-shot settings, or which of the three changes carries the effect (the arms differ in all three at once).

## Unrun

- All evaluation runs (seeds 1 to 5, both arms) and the analysis: command in Methods.
- Clean rerun of one seed per arm for the rerun tolerance.
- Per-change ablation arms (LSLR only, per-step batch norm only): not planned at quick depth.
- Literature search for later work on early-budget MAML++ behaviour: not run at quick depth.
