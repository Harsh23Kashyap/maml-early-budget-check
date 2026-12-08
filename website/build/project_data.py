"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
N_PER_RUN = 2400


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    return json.load(open(os.path.join(PKG, rel)))


def count_str(n):
    return f"{n:,}"


def seeds_from_results(validation, analysis):
    """Per-seed rows as display strings. Every string must already be a display value of the claim that shows it."""
    counts = validation["recomputed"]["correct_counts"]
    rows = []
    for rec in analysis["per_seed"]:
        s = rec["seed"]
        maml, mamlpp = counts[f"maml_seed{s}"], counts[f"mamlpp_seed{s}"]
        rows.append({
            "seed": s,
            "maml_correct": maml,
            "mamlpp_correct": mamlpp,
            "n": N_PER_RUN,
            "maml_correct_text": count_str(maml),
            "mamlpp_correct_text": count_str(mamlpp),
            "maml_pct_text": f"{100 * maml / N_PER_RUN:.2f}",
            "mamlpp_pct_text": f"{100 * mamlpp / N_PER_RUN:.2f}",
            "diff_pp": rec["diff_pp"],
            "diff_text": f"{rec['diff_pp']:+.2f}",
            "rates_moved": rec["mechanism"]["moved"],
        })
    return rows


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = load("claims.json")["claims"]
    by_id = {c["id"]: c for c in claims}
    validation = load("results/eval-validation.json")
    analysis = load("results/eval/analysis.json")
    assert validation["recomputed"]["verdict"] == analysis["primary"]["verdict"]
    seeds = seeds_from_results(validation, analysis)
    for row in seeds:
        assert row["diff_text"] in by_id["C3"]["display_values"], row
        for key in ("maml_correct_text", "mamlpp_correct_text", "maml_pct_text", "mamlpp_pct_text"):
            assert row[key] in by_id["C5"]["display_values"], (key, row)
        assert row["rates_moved"] is True or row["rates_moved"] is False
    primary = analysis["primary"]
    lo, hi = validation["recomputed"]["ci95_pp"]
    summary = {
        "n_seeds": primary["n_seeds"],
        "mean_diff_pp": primary["mean_diff_pp"],
        "mean_text": f"{primary['mean_diff_pp']:+.2f}",
        "ci95_pp": [lo, hi],
        "ci_text": [f"{lo:+.2f}", f"{hi:+.2f}"],
        "verdict": primary["verdict"],
        "margin_pp": 2.0,
    }
    assert summary["mean_text"] in by_id["C1"]["display_values"]
    assert all(t in by_id["C1"]["display_values"] for t in summary["ci_text"])
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
        "seeds": seeds,
        "summary": summary,
        "sources": {"analysis": "results/eval/analysis.json", "validation": "results/eval-validation.json",
                    "validation_sha256": sha256(os.path.join(PKG, "results/eval-validation.json")),
                    "analysis_sha256": sha256(os.path.join(PKG, "results/eval/analysis.json"))},
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
