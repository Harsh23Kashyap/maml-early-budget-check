# Environment setup

1. Install uv (https://docs.astral.sh/uv/). Python 3.12 is fetched by uv if missing.
2. `cd environment && uv sync --python 3.12` installs the exact versions in uv.lock into environment/.venv.
3. Clone the upstream code at the pinned commit into the shared cache:
   `git clone https://github.com/AntreasAntoniou/HowToTrainYourMAMLPytorch cache/code/HowToTrainYourMAMLPytorch && git -C cache/code/HowToTrainYourMAMLPytorch checkout 86964701651c06e490271365fedb8789a72ef3f0`
   (the cache folder sits two levels above this package). Omniglot ships inside that repository.
4. Check the pinned hashes and the runner guards: `environment/.venv/bin/python -m pytest -q tests`.
5. Development run (seed 0, no seal needed): `environment/.venv/bin/python scripts/run_arm.py --arm maml --seed 0 --dev --epochs 5 --iters 12 --eval-tasks 120`.
6. Evaluation runs need the seal in results/freeze.json and use the commands in PROTOCOL.md.

CPU only. No credentials are passed to the runs; the runner gives the subprocess only PATH, HOME, DATASET_DIR, PYTHONPATH and OMP_NUM_THREADS.
