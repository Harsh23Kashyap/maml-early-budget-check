"""Primary endpoint and mechanism check from finished arm runs.

Primary endpoint: mean over evaluation seeds of (MAML++ test accuracy minus MAML test accuracy), in percentage
points, with a t interval over seeds. Mechanism check: mean absolute change of MAML++ learned inner learning
rates from their 0.1 initial value, read from the final checkpoint with torch.load(weights_only=True).
"""
import argparse
import glob
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262}
TIE_MARGIN_PP = 2.0
MECHANISM_SHIFT = 0.005
DISCORDANT_FLOOR = 0.8


def read_test(run_dir):
    paths = glob.glob(os.path.join(run_dir, "*", "logs", "test_summary.csv"))
    if not paths:
        return None
    with open(paths[0]) as f:
        rows = [line.strip().split(",") for line in f if line.strip()]
    header, values = rows[0], rows[-1]
    return {k: float(v) for k, v in zip(header, values)}


def paired_summary(diffs_pp):
    n = len(diffs_pp)
    mean = sum(diffs_pp) / n
    if n < 2:
        return {"n_seeds": n, "mean_diff_pp": mean, "ci95_pp": None, "verdict": "inconclusive (one seed)"}
    sd = math.sqrt(sum((d - mean) ** 2 for d in diffs_pp) / (n - 1))
    half = T975[n - 1] * sd / math.sqrt(n)
    lo, hi = mean - half, mean + half
    floor = math.ceil(DISCORDANT_FLOOR * n)
    if lo > 0 and sum(d > 0 for d in diffs_pp) >= floor:
        verdict = "MAML++ ahead"
    elif hi < 0 and sum(d < 0 for d in diffs_pp) >= floor:
        verdict = "MAML ahead"
    elif -TIE_MARGIN_PP < lo and hi < TIE_MARGIN_PP:
        verdict = "tie within margin"
    else:
        verdict = "inconclusive"
    return {"n_seeds": n, "mean_diff_pp": mean, "sd_pp": sd, "same_sign_floor": floor, "ci95_pp": [lo, hi], "verdict": verdict}


def inner_rate_shift(run_dir):
    import torch
    ckpts = sorted(glob.glob(os.path.join(run_dir, "*", "saved_models", "train_model_latest")))
    if not ckpts:
        return {"status": "unrun: no checkpoint"}
    import numpy as np
    # The checkpoint stores numpy per-epoch statistics; allow only numpy array and dtype reconstruction.
    allow = [np.core.multiarray._reconstruct, np.ndarray, np.dtype, np.core.multiarray.scalar,
             type(np.dtype("float64")), type(np.dtype("float32")), type(np.dtype("int64"))]
    try:
        with torch.serialization.safe_globals(allow):
            state = torch.load(ckpts[0], weights_only=True, map_location="cpu")
    except Exception as exc:
        return {"status": f"unrun: weights_only load refused ({type(exc).__name__})"}
    rates = [v for k, v in state["network"].items() if "names_learning_rates_dict" in k]
    if not rates:
        return {"status": "no learnable inner rates in checkpoint"}
    flat = torch.cat([r.flatten() for r in rates])
    return {"status": "ok", "n_rates": int(flat.numel()), "mean_abs_shift": float((flat - 0.1).abs().mean()),
            "min": float(flat.min()), "max": float(flat.max()),
            "moved": float((flat - 0.1).abs().mean()) >= MECHANISM_SHIFT}


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--split", choices=["dev", "eval"], required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    base = os.path.join(PKG, "results", a.split)
    seeds = sorted({int(d.rsplit("seed", 1)[1]) for d in os.listdir(base) if d.startswith(("maml_seed", "mamlpp_seed"))})
    per_seed, diffs = [], []
    for s in seeds:
        m, pp = read_test(os.path.join(base, f"maml_seed{s}")), read_test(os.path.join(base, f"mamlpp_seed{s}"))
        row = {"seed": s, "maml": m, "mamlpp": pp}
        if m and pp:
            row["diff_pp"] = 100 * (pp["test_accuracy_mean"] - m["test_accuracy_mean"])
            diffs.append(row["diff_pp"])
        row["mechanism"] = inner_rate_shift(os.path.join(base, f"mamlpp_seed{s}"))
        per_seed.append(row)
    result = {"split": a.split, "per_seed": per_seed, "primary": paired_summary(diffs) if diffs else None}
    with integrity.open_new(a.out) as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result["primary"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
