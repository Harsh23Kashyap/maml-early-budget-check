# Feasibility

## Tools and versions

- Machine: Apple M4 Pro, 14 cores, macOS, CPU only (no CUDA). Runs use 4 torch threads (OMP_NUM_THREADS=4).
- uv 0.11.31; Python 3.12.13 (uv-managed).
- Pins (environment/pyproject.toml, resolved in environment/uv.lock): torch 2.5.1, torchvision 0.20.1, numpy 1.26.4, pillow 11.0.0, tqdm 4.67.1, scipy 1.14.1, pytest 8.3.4.
- Install command used: `cd environment && uv sync --python 3.12` (3.7 s from the shared wheel cache).
- The upstream conda install.sh was read and not used; opencv and matplotlib are not imported by the Omniglot code path (import list checked across all upstream .py files).

## Pinned inputs

- Upstream code: https://github.com/AntreasAntoniou/HowToTrainYourMAMLPytorch at commit 86964701651c06e490271365fedb8789a72ef3f0 (MIT), shallow clone in the shared cache, unmodified. sha256 of the 11 files on the run path in environment/upstream.sha256; a test checks them.
- Data: Omniglot as shipped in that clone, 32,460 PNG files (1623 classes x 20), counted. Linked into results/data_index by symlink; the upstream index json files are written there, not into the cache.
- environment/uv.lock sha256 8b42ba8bda6a67cd5cf5307b5d51db62d07e95d1a16ba67697f6eaf92bef5e7a.

## Preflight

- Smoke run 1 (MAML, 5 epochs x 2 iterations): failed, BrokenProcessPool. macOS spawn start method re-imports the unguarded upstream entry script in each image-loader worker. Kept at results/dev/failed-1-maml_seed0-spawn.
- Fix: scripts/launch_upstream.py sets the fork start method and runs the upstream script unchanged.
- Smoke run 2: exit 0 in 40.3 s, training at about 2.5 s per outer iteration (20-way 1-shot, task batch 8, 5 second-order inner steps). It stopped before the test phase because total_epochs_before_pause equalled total_epochs; the runner now sets it one higher. Kept at results/dev/failed-2-maml_seed0-paused-before-test.
- The upstream helper maybe_unzip_dataset deletes the dataset folder when the file count is not 32,460. The count matched; the folder seen by the code is a symlink, so a mismatch would not delete the cache copy.
- Tests: `environment/.venv/bin/python -m pytest -q tests`.

## Budget fit

- Full paper budget: 75,000 outer iterations per run, about 52 hours per run at 2.5 s per iteration. Not feasible.
- Fits: 60 outer iterations per run plus validation and a 5-checkpoint test ensemble, measured in the development run (BASELINE_FIDELITY.md).
- Disk: each run keeps 5 checkpoints of about 1.4 MB plus the latest (8.7 MB measured for one run).
