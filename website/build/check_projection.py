"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    raw = [json.loads(line) for line in open(os.path.join(PKG, "results", "extension", "units.jsonl"))]
    if len(raw) != len(data["units"]):
        problems.append(f"units: {len(data['units'])} projected, {len(raw)} in units.jsonl")
    for src, u in zip(raw, data["units"]):
        if src["seed"] != u["seed"] or src["shock"] != u["shock"] or src["baseline_tail_pending"] != u["baseline_tail_pending"]:
            problems.append(f"unit seed {u['seed']} identity differs")
        for arm, vals in u["arms"].items():
            for k, v in vals.items():
                if src[arm][k] != v:
                    problems.append(f"unit seed {u['seed']} {arm}.{k} differs")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
