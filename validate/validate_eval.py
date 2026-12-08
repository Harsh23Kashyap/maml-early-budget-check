"""Independent validator for the evaluation cohort (MAML vs MAML++, Omniglot 20-way 1-shot).

Written from the raw run outputs, PROTOCOL.md and the paper's metric (test accuracy over target
images of sampled test tasks). It recomputes every per-seed accuracy, the counts behind it, the
primary endpoint, the verdict and the inner-rate mechanism check, then compares them with the
reported results/eval/analysis.json. It imports no producer module.

Usage: environment/.venv/bin/python -B validate/validate_eval.py [--out results/eval-validation.json]
"""
import argparse
import copy
import csv
import gzip
import hashlib
import io
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEEDS = [1, 2, 3, 4, 5]
DEV_SEED, DEV_TASK_SEED = 0, 0
ARMS = ("maml", "mamlpp")
TASKS, TARGETS = 120, 20            # PROTOCOL.md: 120 test tasks x 20 target images
N_PRED = TASKS * TARGETS
FLAGS = {"learnable_per_layer_per_step_inner_loop_learning_rate", "per_step_bn_statistics",
         "use_multi_step_loss_optimization"}
T975_DF4 = 2.7764451051977987      # Student t 0.975 quantile, 4 degrees of freedom
SAME_SIGN_FLOOR, MARGIN, MOVED = 4, 2.0, 0.005
INIT_RATE, N_RATES = 0.1, 60


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def rel(p):
    return os.path.relpath(p, PKG)


def run_paths(arm, seed):
    d = os.path.join(PKG, "results", "eval", f"{arm}_seed{seed}")
    name = f"{arm}_seed{seed}"
    return {"dir": d, "config": os.path.join(d, "config.json"), "summary": os.path.join(d, "summary.json"),
            "receipt": os.path.join(d, "receipt.json.gz"),
            "test_csv": os.path.join(d, name, "logs", "test_summary.csv"),
            "stats": os.path.join(d, name, "logs", "summary_statistics.json"),
            "ckpt": os.path.join(d, name, "saved_models", "train_model_latest")}


def inner_rates(path):
    import numpy as np
    import torch
    allow = [np.core.multiarray.scalar, np.dtype] + [type(np.dtype(t)) for t in ("float64", "float32", "int64")]
    with torch.serialization.safe_globals(allow):
        state = torch.load(path, map_location="cpu", weights_only=True)
    net = state["network"]
    vals = []
    for k in sorted(net):
        if k.startswith("inner_loop_optimizer.names_learning_rates_dict."):
            vals += [float(x) for x in net[k].reshape(-1).tolist()]
    return vals


def load():
    """Read every raw input once; the checks then run on this in-memory copy (so corruptions can be planted)."""
    data, inputs = {"runs": {}}, {}
    for seed in SEEDS:
        for arm in ARMS:
            p = run_paths(arm, seed)
            with open(p["test_csv"]) as f:
                csv_text = f.read()
            with open(p["config"]) as f:
                cfg = json.load(f)
            with open(p["summary"]) as f:
                summ = json.load(f)
            with gzip.open(p["receipt"]) as f:
                receipt = json.load(f)
            with open(p["stats"]) as f:
                stats = json.load(f)
            rates = inner_rates(p["ckpt"]) if arm == "mamlpp" else None
            data["runs"][(arm, seed)] = {"csv": csv_text, "config": cfg, "summary": summ, "stats": stats,
                                         "receipt_cfg_sha": list(receipt.get("input_sha256", {}).values()),
                                         "receipt_rc": receipt.get("returncode"), "config_sha": sha256(p["config"]),
                                         "rates": rates}
            for k in ("test_csv", "config", "summary", "receipt", "stats", "ckpt"):
                if k != "ckpt" or arm == "mamlpp":
                    inputs[rel(p[k])] = sha256(p[k])
    ap = os.path.join(PKG, "results", "eval", "analysis.json")
    with open(ap) as f:
        data["reported"] = json.load(f)
    inputs[rel(ap)] = sha256(ap)
    return data, inputs


def parse_csv(text):
    rows = list(csv.DictReader(io.StringIO(text)))
    if len(rows) != 1:
        raise ValueError(f"{len(rows)} rows")
    return float(rows[0]["test_accuracy_mean"]), float(rows[0]["test_accuracy_std"])


def check(data):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    runs, rep = data["runs"], data["reported"]
    keys = sorted(runs)
    add("cohort membership", sorted({s for _, s in keys}) == SEEDS and len(keys) == 2 * len(SEEDS)
        and all(a in ARMS for a, _ in keys), f"{len(keys)} runs, seeds {sorted({s for _, s in keys})}")

    acc = {}
    for (arm, seed) in keys:
        r = runs[(arm, seed)]
        cfg, tag = r["config"], f"{arm} seed {seed}"
        add(f"{tag}: exit code", r["receipt_rc"] == 0 and r["summary"].get("returncode") == 0)
        add(f"{tag}: config hash matches receipt", r["receipt_cfg_sha"] == [r["config_sha"]])
        add(f"{tag}: identity", r["summary"].get("arm") == arm and r["summary"].get("seed") == seed
            and cfg.get("experiment_name") == f"{arm}_seed{seed}" and r["summary"].get("dev") is False)
        want_flag = arm == "mamlpp"
        add(f"{tag}: arm flags", all(cfg.get(f) is want_flag for f in FLAGS),
            str({f: cfg.get(f) for f in sorted(FLAGS)}))
        split_ok = (cfg.get("train_seed") == seed and cfg.get("val_seed") == 100 + seed
                    and seed != DEV_SEED and cfg.get("val_seed") != DEV_TASK_SEED)
        add(f"{tag}: train and task seeds", split_ok, f"train {cfg.get('train_seed')} task {cfg.get('val_seed')}")
        budget = (cfg.get("total_epochs") == 5 and cfg.get("total_iter_per_epoch") == 12
                  and cfg.get("num_evaluation_tasks") == TASKS and cfg.get("batch_size") == 8
                  and cfg.get("num_target_samples") == 1 and cfg.get("num_classes_per_set") == 20
                  and cfg.get("num_samples_per_class") == 1)
        add(f"{tag}: protocol budget", budget)
        add(f"{tag}: 5 epochs logged", len(r["stats"].get("val_accuracy_mean", [])) == 5)
        add(f"{tag}: summary copy equals test_summary.csv", r["summary"].get("test_summary.csv") == r["csv"])
        try:
            mean, std = parse_csv(r["csv"])
        except (ValueError, KeyError) as e:
            add(f"{tag}: test_summary.csv parses", False, str(e))
            continue
        k = mean * N_PRED
        add(f"{tag}: correct count is an integer of {N_PRED}", abs(k - round(k)) < 1e-6, f"{k:.6f}")
        add(f"{tag}: std identity sqrt(p(1-p))", abs(std - math.sqrt(mean * (1 - mean))) < 1e-9,
            f"{std} vs {math.sqrt(mean * (1 - mean))}")
        acc[(arm, seed)] = (mean, std, int(round(k)))

    # paired configs differ only in the three MAML++ flags and the run name
    for seed in SEEDS:
        a, b = runs.get(("maml", seed)), runs.get(("mamlpp", seed))
        if a and b:
            diff = {k for k in set(a["config"]) | set(b["config"]) if a["config"].get(k) != b["config"].get(k)}
            add(f"seed {seed}: paired config differs only in the 3 flags", diff == FLAGS | {"experiment_name"},
                str(sorted(diff)))

    # per-seed comparison with the reported analysis, in order
    rows = rep.get("per_seed", [])
    add("reported per-seed order and membership", [r.get("seed") for r in rows] == SEEDS,
        str([r.get("seed") for r in rows]))
    diffs = []
    for row in rows:
        s = row.get("seed")
        for arm in ARMS:
            got = acc.get((arm, s))
            ok = got is not None and abs(row[arm]["test_accuracy_mean"] - got[0]) < 1e-12 \
                and abs(row[arm]["test_accuracy_std"] - got[1]) < 1e-12
            add(f"seed {s} {arm}: reported accuracy equals raw", ok)
    for s in SEEDS:
        if ("maml", s) in acc and ("mamlpp", s) in acc:
            diffs.append(100.0 * (acc[("mamlpp", s)][0] - acc[("maml", s)][0]))
    for row, d in zip(rows, diffs):
        add(f"seed {row.get('seed')}: reported paired difference", abs(row.get("diff_pp", 1e9) - d) < 1e-9,
            f"{d:.4f} pp")

    # primary endpoint, recomputed
    out = {}
    if len(diffs) == len(SEEDS):
        n = len(diffs)
        m = sum(diffs) / n
        sd = math.sqrt(sum((d - m) ** 2 for d in diffs) / (n - 1))
        half = T975_DF4 * sd / math.sqrt(n)
        lo, hi = m - half, m + half
        same = sum(1 for d in diffs if (d > 0) == (m > 0) and d != 0)
        if lo > 0 and same >= SAME_SIGN_FLOOR:
            verdict = "MAML++ ahead"
        elif hi < 0 and same >= SAME_SIGN_FLOOR:
            verdict = "MAML ahead"
        elif lo > -MARGIN and hi < MARGIN:
            verdict = "tie"
        else:
            verdict = "inconclusive"
        out = {"n_seeds": n, "mean_diff_pp": m, "sd_pp": sd, "ci95_pp": [lo, hi], "same_sign": same,
               "verdict": verdict, "per_seed_diff_pp": diffs,
               "correct_counts": {f"{a}_seed{s}": acc[(a, s)][2] for (a, s) in sorted(acc)}}
        p = rep.get("primary", {})
        add("primary: n seeds", p.get("n_seeds") == n)
        add("primary: mean difference", abs(p.get("mean_diff_pp", 1e9) - m) < 1e-9, f"{m:.4f} pp")
        add("primary: sd", abs(p.get("sd_pp", 1e9) - sd) < 1e-9, f"{sd:.4f} pp")
        ci = p.get("ci95_pp", [1e9, 1e9])
        # reported to two decimals; tolerance 0.005 pp. The exact gap is recorded under discrepancies.
        add("primary: 95% t interval", abs(ci[0] - lo) < 0.005 and abs(ci[1] - hi) < 0.005,
            f"recomputed {lo:.5f} to {hi:.5f}, reported {ci[0]:.5f} to {ci[1]:.5f}")
        implied_t = (ci[1] - p.get("mean_diff_pp", 0)) * math.sqrt(n) / sd if sd else None
        out["discrepancies"] = [] if abs(ci[1] - hi) < 1e-9 else [{
            "field": "primary.ci95_pp", "reported": ci, "recomputed": [lo, hi],
            "detail": f"reported interval implies t = {implied_t:.6f}; exact t(0.975, 4) = {T975_DF4}; "
                      f"each end differs by {abs(ci[1] - hi):.5f} pp; verdict and two-decimal values unchanged"}]
        add("primary: verdict", p.get("verdict") == verdict, verdict)
    else:
        add("primary: all seeds present", False, f"{len(diffs)} of {len(SEEDS)}")

    # mechanism: learned inner rates moved from 0.1
    shifts = {}
    for row in rows:
        s = row.get("seed")
        r = runs.get(("mamlpp", s))
        rates = r["rates"] if r else None
        if not rates:
            add(f"seed {s}: mechanism rates present", False)
            continue
        # rates are float32 in the checkpoint; summation order changes the mean by about 1e-9, tolerance 1e-7
        shift = sum(abs(x - INIT_RATE) for x in rates) / len(rates)
        shifts[s] = shift
        mech = row.get("mechanism", {})
        add(f"seed {s}: {N_RATES} learned inner rates", len(rates) == N_RATES == mech.get("n_rates"), str(len(rates)))
        add(f"seed {s}: reported mean shift", abs(mech.get("mean_abs_shift", 1e9) - shift) < 1e-7, f"{shift:.5f}")
        add(f"seed {s}: moved flag", mech.get("moved") is (shift >= MOVED))
    out["mechanism_mean_abs_shift"] = shifts
    out["mechanism_moved_seeds"] = sum(1 for v in shifts.values() if v >= MOVED)
    return checks, out


def passed(checks):
    return all(c["ok"] for c in checks)


def corruptions(data):
    """Each planted corruption must make the validator fail."""
    tests = []

    def plant(name, fn):
        d = copy.deepcopy(data)
        fn(d)
        c, _ = check(d)
        tests.append({"name": name, "rejected": not passed(c),
                      "failed_checks": [x["name"] for x in c if not x["ok"]][:5]})

    def reorder(d):
        d["reported"]["per_seed"][0], d["reported"]["per_seed"][1] = d["reported"]["per_seed"][1], d["reported"]["per_seed"][0]

    def score_change(d):
        r = d["runs"][("mamlpp", 3)]
        mean, std = parse_csv(r["csv"])
        new = mean + 1.0 / N_PRED
        r["csv"] = f"test_accuracy_mean,test_accuracy_std\n{new!r},{math.sqrt(new * (1 - new))!r}\n"
        r["summary"]["test_summary.csv"] = r["csv"]

    def membership(d):
        r = d["runs"].pop(("maml", 5))
        r["config"]["train_seed"] = 0
        r["config"]["val_seed"] = 0
        d["runs"][("maml", 0)] = r

    def label_flip(d):
        a, b = d["runs"][("maml", 2)], d["runs"][("mamlpp", 2)]
        d["runs"][("maml", 2)], d["runs"][("mamlpp", 2)] = b, a

    def hash_tamper(d):
        d["runs"][("maml", 4)]["config_sha"] = "0" * 64

    def rate_change(d):
        d["runs"][("mamlpp", 1)]["rates"][0] += 0.05

    for name, fn in [("reorder reported seeds 1 and 2", reorder), ("score change +1 correct of 2400 (mamlpp seed 3)", score_change),
                     ("membership change: seed 5 replaced by dev seed 0", membership),
                     ("label flip: arms swapped on seed 2", label_flip),
                     ("hash tamper: config hash differs from receipt", hash_tamper),
                     ("inner rate changed by 0.05 (seed 1)", rate_change)]:
        plant(name, fn)
    return tests


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/eval-validation.json")
    a = ap.parse_args()
    data, inputs = load()
    checks, recomputed = check(data)
    tests = corruptions(data)
    rec = {"label": "separately implemented local validation", "validator": "validate/validate_eval.py",
           "inputs": inputs, "passed": passed(checks) and all(t["rejected"] for t in tests),
           "n_checks": len(checks), "n_checks_ok": sum(c["ok"] for c in checks),
           "checks": checks, "corruption_tests": tests,
           "recomputed": {"primary_endpoint": recomputed.get("mean_diff_pp"), **recomputed}}
    out = os.path.join(PKG, a.out)
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(f"passed={rec['passed']} checks {rec['n_checks_ok']}/{rec['n_checks']} "
          f"corruptions rejected {sum(t['rejected'] for t in tests)}/{len(tests)}")
    return 0 if rec["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
