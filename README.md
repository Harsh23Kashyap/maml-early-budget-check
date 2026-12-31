# MAML++ against MAML after 60 outer iterations

[Open the interactive study](https://harsh23kashyap.github.io/maml-early-budget-check/)

A small check, sealed before the runs, of one comparison from "How to train your MAML" (Antoniou, Edwards and Storkey, ICLR 2019, arXiv 1810.09502v3), run on a CPU with the authors' released code.

## Question

At 60 outer iterations on Omniglot 20-way 1-shot, does MAML++ already beat MAML on test accuracy? The paper reports the gap at 75,000 iterations (Table 1: 97.65% against 91.27%). 60 iterations is 0.08% of that budget.

## Finding

- Over 5 paired training seeds, MAML++ minus MAML averaged +1.55 percentage points, 95% t interval -0.14 to +3.24 points.
- The sealed target was an interval above 0. The interval crosses 0, so the verdict is inconclusive.
- MAML++ was ahead on 5 of 5 seeds. Totals: MAML 5,827 of 12,000 test predictions correct (48.56%), MAML++ 6,013 of 12,000 (50.11%).
- Control: MAML from the same code, seeds, test tasks and budget. The arms differ in three flags: learned per-layer per-step inner rates, per-step batch norm statistics and the multi-step loss.
- Main limit: the sealed plan estimated that 5 seeds resolve a gap above about 1.8 points, and the observed gap is 1.55.

Full write-up: FINDINGS.md. Every sentence on the site maps to a claim in CLAIMS.md and claims.json.

## What was reproduced, extended and measured

- Reproduced: the MAML and MAML++ arms from the released configs, unchanged code at commit 86964701651c06e490271365fedb8789a72ef3f0, budget cut to 5 epochs of 12 iterations. The development seed kept the paper's ordering (MAML 47.29%, MAML++ 49.83%).
- Extended and measured: a 5-seed paired cohort with held-out test task seeds, a plan sealed in results/freeze.json before the runs, and a check that the learned inner rates moved (5 of 5 seeds).
- Checked: an independent validator (142 of 142 checks, 6 of 6 planted corruptions rejected) and a clean rerun of seed 1 for both arms (bit equal).
- The site (website/) shows the paired difference per seed, a seed inspector with compare and step-through, and a seed-record export that tools/check_export.py verifies.

## Install and run

From this folder. The upstream code goes in a shared `cache/` two levels up (see environment/README.md).

```
cd environment && uv sync --python 3.12 && cd ..
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
environment/.venv/bin/python -B validate/validate_eval.py --out "$(mktemp -d)/eval-validation.json"
```

The evaluation runs (about 38 minutes on a laptop CPU) and the clean rerun use the commands in PROTOCOL.md and scripts/README.md.

Site:

```
cd website && npm ci && npm run build && npm run check && npm run preview
```

`SITE_BASE` sets the base path (default `./`).

## Evidence labels

Each claim carries one label: actual local execution, separately implemented local validation, clean rerun, locally frozen or unrun. They are listed in CLAIMS.md.

## Limits

- 60 outer iterations, CPU only, one task (Omniglot 20-way 1-shot). Accuracies of about 46% to 53% are not comparable to Table 1.
- The three MAML++ changes are switched together, so the run cannot say which one causes the gap.
- Task batch 8 as in the released config (the paper text says 16). The test ensemble uses the top 5 validation epochs, the upstream default (the paper text says top 3).
- Unrun: clean reruns of seeds 2 to 5, more seeds, one-change ablations, a literature search.

## Licenses and credits

Our code: MIT (LICENSE). Upstream code: MIT, Antreas Antoniou. Omniglot: MIT, Brenden Lake. Details in THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

## Assistance and affiliation

Built with AI coding assistance. Every number comes from the saved run outputs in results/. This project is independent: it is not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
