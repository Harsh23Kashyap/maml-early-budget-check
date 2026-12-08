"""Compare the clean rerun (results/rerun/) with the sealed evaluation runs, by PROTOCOL.md's rerun tolerance.

PROTOCOL.md: a clean rerun of one evaluation seed per arm must reproduce its test accuracy within
1.0 percentage point; bit equality is not required. Writes results/rerun.json (never overwritten).
"""
import csv
import io
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = ["maml_seed1", "mamlpp_seed1"]
TOL_PP = 1.0


def read(base, name):
    logs = os.path.join(PKG, "results", base, name, name, "logs")
    with open(os.path.join(logs, "test_summary.csv")) as f:
        row = next(csv.DictReader(io.StringIO(f.read())))
    with open(os.path.join(logs, "summary_statistics.json")) as f:
        stats = json.load(f)
    return float(row["test_accuracy_mean"]), stats["val_accuracy_mean"]


def main():
    compared, diffs, per_run = [], [], {}
    for name in RUNS:
        first, first_val = read("eval", name)
        again, again_val = read("rerun", name)
        d = 100.0 * (again - first)
        path = f"results/eval/{name}/{name}/logs/test_summary.csv:test_accuracy_mean"
        compared.append(path)
        per_run[name] = {"first": first, "rerun": again, "diff_pp": d, "bit_equal": first == again,
                         "val_accuracy_bit_equal": first_val == again_val,
                         "max_val_accuracy_diff_pp": max(abs(a - b) for a, b in zip(first_val, again_val)) * 100.0}
        if abs(d) > TOL_PP:
            diffs.append({"field": path, "first": first, "rerun": again, "diff_pp": d})
    rec = {"label": "clean rerun",
           "environment": "same locked uv environment (environment/.venv, uv.lock), no new build; python -B, "
                          "PYTHONDONTWRITEBYTECODE=1, fresh dataset index directory per run, OMP_NUM_THREADS=4, CPU",
           "commands": ["cd toolkit && python3 -m prt heavy -- <package>/environment/.venv/bin/python -B "
                        "<package>/scripts/rerun_clean.py maml_seed1 mamlpp_seed1",
                        "environment/.venv/bin/python -B validate/compare_rerun.py"],
           "scope": "one evaluation seed (seed 1) per arm, as PROTOCOL.md Rerun tolerance specifies; both the method "
                    "(MAML++) and the control (MAML). Seeds 2 to 5 were not rerun.",
           "compared": compared, "excluded_fields": ["timings", "progress bars", "checkpoint bytes"],
           "tolerances": {"test_accuracy_mean": f"{TOL_PP} percentage point absolute"},
           "matched": not diffs, "differences": diffs, "per_run": per_run}
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "per_run": per_run}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
