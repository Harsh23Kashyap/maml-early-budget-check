"""Clean rerun of evaluation runs into results/rerun/, reusing each sealed run's config.json unchanged.

Same locked environment (environment/.venv), bytecode writing off (-B, PYTHONDONTWRITEBYTECODE=1) and a
fresh dataset index directory per run, so no cached path index from the first run is reused.
Usage: rerun_clean.py <arm>_seed<s> [...]
"""
import os
import shutil
import subprocess
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(os.path.join(PKG, "..", ".."))
UPSTREAM = os.path.join(ROOT, "cache", "code", "HowToTrainYourMAMLPytorch")
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")


def rerun(name):
    src = os.path.join(PKG, "results", "eval", name, "config.json")
    run_dir = os.path.join(PKG, "results", "rerun", name)
    os.makedirs(run_dir, exist_ok=False)
    shutil.copyfile(src, os.path.join(run_dir, "config.json"))
    data_dir = os.path.join(run_dir, "data_index")
    os.makedirs(data_dir)
    os.symlink(os.path.join(UPSTREAM, "datasets", "omniglot_dataset"), os.path.join(data_dir, "omniglot_dataset"))
    env = {"PATH": os.environ.get("PATH", ""), "HOME": os.environ.get("HOME", ""), "DATASET_DIR": data_dir,
           "PYTHONPATH": UPSTREAM, "OMP_NUM_THREADS": "4", "PYTHONDONTWRITEBYTECODE": "1"}
    cmd = [PY, "-B", os.path.join(PKG, "scripts", "launch_upstream.py"), os.path.join(UPSTREAM, "train_maml_system.py"),
           "--name_of_args_json_file", os.path.join(run_dir, "config.json")]
    t0 = time.time()
    with open(os.path.join(run_dir, "stdout.log"), "x") as out:
        rc = subprocess.run(cmd, cwd=run_dir, env=env, stdout=out, stderr=subprocess.STDOUT, timeout=1800).returncode
    print(f"{name} rc={rc} seconds={time.time() - t0:.1f}", flush=True)
    return rc


if __name__ == "__main__":
    sys.exit(max(rerun(n) for n in sys.argv[1:]))
