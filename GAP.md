# Gap

## Demonstrated

- On Omniglot 20-way 1-shot, the authors' MAML++ (five changes to MAML plus cosine annealing) reaches 97.65 +/- 0.05% test accuracy against 91.27 +/- 1.07% for their own MAML replication (Table 1, 3 runs each, 150 epochs of 500 outer iterations, top-3 validation-epoch ensemble on 600 test tasks).
- Single-change ablations on the same task: learnable per-layer per-step inner rates (LSLR) alone gives 95.77 +/- 0.38%, per-step batch norm (BNWB+BNRS) 95.35 +/- 0.23%, multi-step loss (MSL) 91.53 +/- 0.69% (Table 1).
- Figure 1: with a strided network, 2 of 3 MAML seeds become unstable while all 3 MAML++ seeds converge.
- Assumptions: full GPU training budget, Adam at 0.001, second-order gradients, the 1150/50/423 class split with rotation augmentation.

## Reproducible here

- The released configs for 20-way 1-shot, seed 0, run unchanged on a CPU at a reduced budget (about 2.5 s per outer iteration measured on this laptop in a 10-iteration smoke run). The full 75,000-iteration budget (about 52 hours at that rate per run) does not fit.
- What fits: tens of outer iterations per run, a few training seeds per arm, 120 to 200 test tasks per run.

## Weakness

- All evidence is at the end of a long training budget. The paper does not report how the MAML vs MAML++ gap behaves at small outer-iteration budgets, which is the regime where the stability argument (Section 3.1) predicts MAML++ should help most.
- The stability claim rests on 3 seeds of one strided architecture (Figure 1), with no count over more seeds and no variance figure for the max-pooling network used in Table 1.
- Two internal mismatches: task batch 16 in the text vs 8 in the released configs; 97.76% in Section 4.3 vs 97.65% in Table 1.

## Prior work

- The paper itself contains the per-change ablation at full budget (Table 1). It does not test a short budget.
- No later-work search was run at quick depth. Whether a later paper measures the early-training gap is not known here.

## Outcomes

- Useful: at a fixed small budget, the MAML++ minus MAML test accuracy gap, paired by training seed, is positive and resolved, and the mechanism check (learned inner learning rates moving away from 0.1) is visible.
- Tie: the gap lies inside the equivalence margin set in PROTOCOL.md, meaning the early-budget advantage is not detectable at this cohort size.
- Failure: MAML is ahead by more than the margin, or runs do not finish.
