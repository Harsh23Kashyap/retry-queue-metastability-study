"""Check an exported policy comparison against the site's data.json and the validated units file. Exit 1 on any mismatch."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, "..", ".."))
ARMS = {"fifo", "backoff", "backoff_uncapped", "priority"}


def data_hash(data):
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


def main(path):
    exp = json.load(open(path))
    data_path = os.path.join(HERE, "..", "dist", "data.json")
    if not os.path.exists(data_path):
        data_path = os.path.join(HERE, "..", "public", "data.json")
    data = json.load(open(data_path))
    units = {json.loads(line)["seed"]: json.loads(line) for line in open(os.path.join(PKG, "results", "extension", "units.jsonl"))}
    problems = []
    if data_hash(data) != data["data_sha256"]:
        problems.append("data.json does not match its own sha256")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 differs from data.json")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    claim_ids = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= claim_ids:
        problems.append("claim_ids missing or unknown")
    u = units.get(exp.get("seed"))
    if u is None:
        problems.append(f"seed {exp.get('seed')} is not a cohort unit")
    else:
        if exp.get("shock") != u["shock"] or exp.get("baseline_tail_pending") != u["baseline_tail_pending"]:
            problems.append("shock or no-shock reference differs from units.jsonl")
        a, b = exp.get("arm_a"), exp.get("arm_b")
        if a not in ARMS or b not in ARMS:
            problems.append("unknown arm")
        else:
            for arm in {a, b}:
                for k, v in exp["values"][arm].items():
                    if u[arm][k] != v:
                        problems.append(f"{arm}.{k} differs from units.jsonl")
                if exp["values"][arm]["recovered"] != (u[arm]["pending_tail_mean"] <= 2 * u["baseline_tail_pending"]):
                    problems.append(f"{arm} recovered flag does not follow the recovery rule")
            diff = u[a]["mean_pending_post"] - u[b]["mean_pending_post"]
            if abs(exp.get("mean_pending_post_difference", float("nan")) - diff) > 1e-9:
                problems.append("difference does not recompute")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
