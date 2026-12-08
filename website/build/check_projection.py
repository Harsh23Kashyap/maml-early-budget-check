"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import PKG, load, seeds_from_results, sha256  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in load("claims.json")["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs from claims.json")
    validation = load("results/eval-validation.json")
    analysis = load("results/eval/analysis.json")
    if data["seeds"] != seeds_from_results(validation, analysis):
        problems.append("seeds differ from results")
    s = data["summary"]
    if s["mean_diff_pp"] != analysis["primary"]["mean_diff_pp"] or s["verdict"] != analysis["primary"]["verdict"]:
        problems.append("summary mean or verdict differs from analysis.json")
    if s["ci95_pp"] != validation["recomputed"]["ci95_pp"] or s["n_seeds"] != analysis["primary"]["n_seeds"]:
        problems.append("summary interval or seed count differs from eval-validation.json")
    for key, rel in (("validation_sha256", "results/eval-validation.json"), ("analysis_sha256", "results/eval/analysis.json")):
        if data["sources"][key] != sha256(os.path.join(PKG, rel)):
            problems.append(f"{rel} hash differs")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
