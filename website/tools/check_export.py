"""Check a seed record downloaded from the site against the bundled data.json.

Usage: python3 website/tools/check_export.py <export.json> [data.json]
Exit 0 when the record's provenance, counts, percentages and difference all match the data it names.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]
REQUIRED_CLAIMS = {"C3", "C5", "C6"}


def fail(msg):
    print("FAIL", msg)
    sys.exit(1)


def main():
    if len(sys.argv) < 2:
        fail("usage: check_export.py <export.json> [data.json]")
    rec = json.load(open(sys.argv[1]))
    data_path = sys.argv[2] if len(sys.argv) > 2 else next((p for p in DEFAULT_DATA if os.path.exists(p)), None)
    if not data_path:
        fail("no data.json found")
    data = json.load(open(data_path))
    if rec.get("schema") != 1 or rec.get("kind") != "seed-record":
        fail("not a seed record")
    if rec.get("data_sha256") != data["data_sha256"] or rec.get("package_version") != data["package_version"]:
        fail("provenance does not match the data")
    known = {c["id"] for c in data["claims"]}
    ids = set(rec.get("claim_ids", []))
    if not REQUIRED_CLAIMS <= ids or not ids <= known:
        fail(f"claim ids {sorted(ids)} must include {sorted(REQUIRED_CLAIMS)} and exist in the data")
    rows = {r["seed"]: r for r in data["seeds"]}
    seeds = rec.get("seeds", [])
    if not seeds:
        fail("record holds no seeds")
    for s in seeds:
        row = rows.get(s.get("seed"))
        if row is None:
            fail(f"seed {s.get('seed')} is not in the data")
        for key in ("maml_correct", "mamlpp_correct", "n", "rates_moved", "diff_text"):
            if s.get(key) != row[key]:
                fail(f"seed {row['seed']}: {key} {s.get(key)!r} differs from {row[key]!r}")
        diff = 100 * (s["mamlpp_correct"] - s["maml_correct"]) / s["n"]
        if abs(diff - row["diff_pp"]) > 1e-9:
            fail(f"seed {row['seed']}: difference recomputed from counts is {diff:.4f}, the data says {row['diff_pp']:.4f}")
    if rec.get("verdict") != data["summary"]["verdict"]:
        fail("verdict differs from the data")
    print(f"PASS seed record: {len(seeds)} seed(s), data {data['data_sha256'][:12]}, claims {sorted(ids)}")


if __name__ == "__main__":
    main()
