# scripts

- `run_arm.py`: runs one arm (`--arm maml` or `--arm mamlpp`) for one seed through the unchanged upstream code, writes a receipt, and refuses to start if the seal check fails or the run folder already exists. `--dev` runs the development seed without the seal.
- `launch_upstream.py`: starts the upstream entry point with the fork start method so its image loader works on macOS.
- `analyze.py`: reads the run outputs and writes the paired analysis (`--split eval --out results/eval/analysis.json`).
- `rerun_clean.py`: reruns named runs into `results/rerun/` with a fresh dataset index and no bytecode cache.

Evaluation cohort and rerun commands are in PROTOCOL.md (Methods). Run them through `python3 -m prt heavy` from the toolkit.
