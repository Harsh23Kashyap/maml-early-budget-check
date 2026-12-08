"""Run one MAML or MAML++ arm of the upstream Omniglot 20-way 1-shot config at a reduced budget.

The upstream code is used unmodified from the shared cache clone at UPSTREAM_COMMIT. This script writes a
config with the budget overrides, runs train_maml_system.py in a fresh run directory and keeps a receipt.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(PKG, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "toolkit"))
from prt import integrity  # noqa: E402

UPSTREAM = os.path.join(ROOT, "cache", "code", "HowToTrainYourMAMLPytorch")
UPSTREAM_COMMIT = "86964701651c06e490271365fedb8789a72ef3f0"
CONFIGS = {
    "maml": "omniglot_maml-omniglot_1_8_0.1_64_20_0.json",
    "mamlpp": "omniglot_maml++-omniglot_1_8_0.1_64_20_0.json",
}
DEV_SEEDS = {0}


def task_seed(seed):
    """Validation and test tasks: seed 0 for the development slice, a disjoint seed per evaluation run."""
    return 0 if seed in DEV_SEEDS else 100 + seed


def build_config(arm, seed, epochs, iters, eval_tasks):
    with open(os.path.join(UPSTREAM, "experiment_config", CONFIGS[arm])) as f:
        cfg = json.load(f)
    cfg.update({
        "train_seed": seed, "val_seed": task_seed(seed), "seed": seed,
        "total_epochs": epochs, "total_iter_per_epoch": iters, "total_epochs_before_pause": epochs + 1,
        "num_evaluation_tasks": eval_tasks, "num_dataprovider_workers": 0,
        "experiment_name": f"{arm}_seed{seed}", "continue_from_epoch": -2, "gpu_to_use": None,
    })
    return cfg


def check_mode(dev, seed, pkg=PKG):
    """Development runs use seed 0 only and need no seal; evaluation runs need an intact seal and seed >= 1."""
    if dev:
        if seed not in DEV_SEEDS:
            raise SystemExit(f"seed {seed} is not a development seed")
        return []
    if seed in DEV_SEEDS:
        raise SystemExit("seed 0 is the development slice and is not part of the evaluation cohort")
    seal = os.path.join(pkg, "results", "freeze.json")
    if not os.path.exists(seal):
        raise SystemExit("no seal at results/freeze.json; refusing an evaluation run")
    problems = integrity.check_seal(pkg)
    if problems:
        raise SystemExit("seal check failed: " + "; ".join(problems))
    return problems


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--arm", choices=sorted(CONFIGS), required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--epochs", type=int, default=5)
    p.add_argument("--iters", type=int, default=20)
    p.add_argument("--eval-tasks", type=int, default=200)
    p.add_argument("--dev", action="store_true")
    p.add_argument("--timeout", type=int, default=1800)
    a = p.parse_args(argv)
    check_mode(a.dev, a.seed)

    run_dir = os.path.join(PKG, "results", "dev" if a.dev else "eval", f"{a.arm}_seed{a.seed}")
    os.makedirs(run_dir, exist_ok=False)
    data_dir = os.path.join(PKG, "results", "data_index")
    os.makedirs(data_dir, exist_ok=True)
    link = os.path.join(data_dir, "omniglot_dataset")
    if not os.path.islink(link):
        os.symlink(os.path.join(UPSTREAM, "datasets", "omniglot_dataset"), link)

    cfg = build_config(a.arm, a.seed, a.epochs, a.iters, a.eval_tasks)
    cfg_path = os.path.join(run_dir, "config.json")
    with integrity.open_new(cfg_path) as f:
        json.dump(cfg, f, indent=1)

    env = {"PATH": os.environ.get("PATH", ""), "HOME": os.environ.get("HOME", ""), "DATASET_DIR": data_dir,
           "PYTHONPATH": UPSTREAM, "OMP_NUM_THREADS": os.environ.get("OMP_NUM_THREADS", "4")}
    cmd = [sys.executable, os.path.join(HERE, "launch_upstream.py"), os.path.join(UPSTREAM, "train_maml_system.py"), "--name_of_args_json_file", cfg_path]
    receipt = integrity.run_with_receipt(cmd, os.path.join(run_dir, "receipt.json.gz"), cwd=run_dir,
                                         timeout=a.timeout, env=env, inputs=[cfg_path])
    summary = {"arm": a.arm, "seed": a.seed, "dev": a.dev, "returncode": receipt["returncode"],
               "seconds": receipt["seconds"], "upstream_commit": UPSTREAM_COMMIT}
    logs = os.path.join(run_dir, cfg["experiment_name"], "logs")
    for name in ("summary_statistics.json", "test_summary.csv"):
        path = os.path.join(logs, name)
        if os.path.exists(path):
            with open(path) as f:
                summary[name] = json.load(f) if name.endswith(".json") else f.read()
    with integrity.open_new(os.path.join(run_dir, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    integrity.append_progress(os.path.join(PKG, "results", "progress.jsonl"),
                              {k: summary[k] for k in ("arm", "seed", "dev", "returncode", "seconds")})
    return 0 if receipt["returncode"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
