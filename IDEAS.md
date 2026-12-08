# Ideas

## Candidates

1. Early-budget gap: compare MAML and MAML++ test accuracy at a fixed budget of a few dozen outer iterations, paired by training seed. Tests whether the paper's ordering is already present early.
2. Per-change attribution at small budget: run MAML plus LSLR only, and MAML plus per-step batch norm only, at the same small budget, to see which change carries any early gap. Costs two more arms; does not fit the quick-depth time box.
3. Seed stability count: run many seeds of the strided MAML network and count divergent runs, extending Figure 1's 3 seeds. Needs long runs to reach the instability Figure 1 shows around later epochs; does not fit.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the source paper itself, Antoniou, Edwards and Storkey, "How to train your MAML" (https://arxiv.org/abs/1810.09502v3), whose Table 1 ablation and Figure 1 convergence curves are the nearest existing evidence. Candidate 1 is a reduced-budget check of that paper's ordering, not a claim of a new method.

## Chosen hypothesis

Candidate 1. Mechanism: MAML++ learns a separate inner learning rate per layer and per step (LSLR) and keeps per-step batch norm statistics, so its inner loop can adapt step sizes from the first outer updates, while MAML is fixed at 0.1 for all layers and steps. If this drives early gains, then at 60 outer iterations MAML++ test accuracy exceeds MAML on the same training seed, and the learned inner rates in MAML++ have moved measurably from their 0.1 initial value. Distinguishable outcomes: (a) gap positive and rates moved: supports the mechanism; (b) gap positive but rates unmoved: the gain comes from batch norm or the multi-step loss, not LSLR; (c) gap within the tie margin: no early advantage detectable at this size; (d) gap negative beyond the margin: early ordering reversed.
