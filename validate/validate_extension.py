"""Independent validator for results/extension (stages 10 and 11).

Built from PROTOCOL.md and the raw outputs only; it imports nothing from src/ or scripts/.
Usage: python3 validate/validate_extension.py [run_dir] [out_json]
"""
import copy
import hashlib
import json
import math
import os
import random
import statistics
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R, S = 35, 40
STEPS = 300
SHOCK_START = 20
COHORT = list(range(1, 49))
DEV = set(range(9000, 9020))
ARMS = ("fifo", "backoff", "backoff_uncapped", "priority")
FLOOR = 35
MIN_DISCORDANT = 10
TOL = 1e-9


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def wilson_lower(k, n, z=1.96):
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return centre - half


def sign_p(a, b):
    n = a + b
    k = min(a, b)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def close(a, b):
    if a is None or b is None:
        return a is b
    return abs(a - b) <= TOL * max(1.0, abs(a), abs(b))


def recompute(units):
    """Primary endpoint and every count in analysis.json, from units.jsonl and PROTOCOL.md."""
    unsafe = [u for u in units if not u["fifo"]["recovered"]]
    n = len(unsafe)
    out = {"units": len(units), "fifo_unsafe": n}
    for arm in ("priority", "backoff", "backoff_uncapped"):
        k = sum(1 for u in unsafe if u[arm]["recovered"])
        out[f"{arm}_recovered"] = k
        out[f"{arm}_wilson_lower"] = wilson_lower(k, n) if n else None
    d = [u["priority"]["mean_pending_post"] - u["backoff_uncapped"]["mean_pending_post"] for u in unsafe]
    lower = sum(1 for x in d if x < 0)
    higher = sum(1 for x in d if x > 0)
    out["latency"] = {"median": statistics.median(d), "mean": statistics.mean(d), "priority_lower": lower,
                      "priority_higher": higher, "ties": n - lower - higher, "sign_test_p": sign_p(lower, higher)}
    share = statistics.median(u["priority"]["original_share_50_after_shock"] for u in unsafe)
    acks = statistics.median(u["priority"]["useful_acks_post_mean"] for u in unsafe)
    out["mechanism"] = {"original_share_median": share, "useful_acks_post_median": acks,
                        "passes": share >= 0.9 * R / S and acks >= 0.9 * R}
    lat = out["latency"]
    met_recovery = n >= FLOOR and out["priority_wilson_lower"] >= 0.90
    met_latency = (lower + higher) >= MIN_DISCORDANT and lat["sign_test_p"] < 0.05 and lower > higher
    out["supported"] = met_recovery and met_latency
    return out


def unit_checks(units):
    """Identities each row must satisfy, from PROTOCOL.md definitions."""
    bad = []
    seeds = [u["seed"] for u in units]
    if seeds != COHORT:
        bad.append(f"seeds are not 1..48 in order: {seeds[:5]}...")
    if DEV & set(seeds):
        bad.append("development seeds in the cohort")
    for u in units:
        s = u["seed"]
        g = random.Random(f"shock-{s}")
        delta = g.randint(10, 40)
        dur = g.randint(8, 24)
        if u["shock"] != [SHOCK_START, SHOCK_START + dur, delta]:
            bad.append(f"seed {s}: shock {u['shock']} not [20, 20+duration, delta] = {[SHOCK_START, SHOCK_START + dur, delta]}")
        post_steps = STEPS - u["shock"][1]
        for arm in ARMS:
            a = u[arm]
            if a["recovered"] != (a["pending_tail_mean"] <= 2 * u["baseline_tail_pending"]):
                bad.append(f"seed {s} {arm}: recovered flag disagrees with tail <= 2 x reference")
            for key, steps in (("pending_tail_mean", 20), ("baseline", 20)):
                val = u["baseline_tail_pending"] if key == "baseline" else a[key]
                if abs(val * steps - round(val * steps)) > 1e-6:
                    bad.append(f"seed {s} {arm}: {key} x {steps} is not a whole count")
            for key in ("mean_pending_post", "useful_acks_post_mean"):
                total = a[key] * post_steps
                if abs(total - round(total)) > 1e-6:
                    bad.append(f"seed {s} {arm}: {key} x {post_steps} post-shock steps is not a whole count")
            sh = a["original_share_50_after_shock"]
            if sh is not None and not 0 <= sh <= 1:
                bad.append(f"seed {s} {arm}: original share {sh} outside [0, 1]")
    return bad


def compare(rec, analysis):
    diffs = []
    pairs = [("units", "units"), ("fifo_unsafe", "fifo_unsafe")]
    for arm in ("priority", "backoff", "backoff_uncapped"):
        pairs += [(f"{arm}_recovered", f"{arm}_recovered"), (f"{arm}_wilson_lower", f"{arm}_wilson_lower")]
    for mine, theirs in pairs:
        if not close(rec[mine], analysis.get(theirs)):
            diffs.append(f"{theirs}: reported {analysis.get(theirs)}, recomputed {rec[mine]}")
    lat = analysis.get("latency_priority_minus_backoff_uncapped", {})
    for k, v in rec["latency"].items():
        if not close(v, lat.get(k)):
            diffs.append(f"latency.{k}: reported {lat.get(k)}, recomputed {v}")
    mech = analysis.get("mechanism", {})
    for k, v in rec["mechanism"].items():
        if (v != mech.get(k)) if isinstance(v, bool) else not close(v, mech.get(k)):
            diffs.append(f"mechanism.{k}: reported {mech.get(k)}, recomputed {v}")
    if rec["supported"] != str(analysis.get("verdict", "")).startswith("supported"):
        diffs.append(f"verdict '{analysis.get('verdict')}' disagrees with recomputed supported={rec['supported']}")
    return diffs


def validate(units, analysis):
    problems = unit_checks(units) + compare(recompute(units), analysis)
    return problems


def corruptions(units, analysis):
    tests = []

    def run(name, u2, a2=analysis):
        tests.append({"name": name, "rejected": bool(validate(u2, a2))})

    u = copy.deepcopy(units); u[0], u[1] = u[1], u[0]
    run("reorder: swap units for seeds 1 and 2", u)
    u = copy.deepcopy(units); u[5]["priority"]["mean_pending_post"] += 5000.0
    run("score change: priority mean pending of seed 6 plus 5000", u)
    u = copy.deepcopy(units); u[7]["seed"] = 9003
    run("membership change: seed 8 replaced by development seed 9003", u)
    u = copy.deepcopy(units); u.pop(10)
    run("membership change: seed 11 dropped", u)
    u = copy.deepcopy(units); u[3]["priority"]["recovered"] = not u[3]["priority"]["recovered"]
    run("label flip: priority recovered flag of seed 4", u)
    u = copy.deepcopy(units); u[12]["fifo"]["recovered"] = True
    run("label flip: FIFO control of seed 13 marked recovered", u)
    a = copy.deepcopy(analysis); a["priority_recovered"] -= 1
    run("reported count change: priority_recovered minus 1", units, a)
    a = copy.deepcopy(analysis); a["latency_priority_minus_backoff_uncapped"]["median"] += 1.0
    run("reported endpoint change: latency median plus 1", units, a)
    return tests


def main():
    run_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "extension")
    out_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(PKG, "results", "extension-validation.json")
    up, ap = os.path.join(run_dir, "units.jsonl"), os.path.join(run_dir, "analysis.json")
    with open(up) as f:
        units = [json.loads(line) for line in f if line.strip()]
    with open(ap) as f:
        analysis = json.load(f)
    checks = []
    run_rec = os.path.join(PKG, "results", "extension-run.json")
    if os.path.abspath(run_dir) == os.path.join(PKG, "results", "extension") and os.path.exists(run_rec):
        with open(run_rec) as f:
            rr = json.load(f)
        checks.append({"name": "analysis.json sha256 matches extension-run.json", "ok": sha256(ap) == rr["analysis_sha256"], "detail": sha256(ap)})
        checks.append({"name": "units.jsonl sha256 matches extension-run.json", "ok": sha256(up) == rr["units_sha256"], "detail": sha256(up)})
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        seal = json.load(f)
    changed = [p for p, d in seal["files"].items() if sha256(os.path.join(PKG, p)) != d]
    checks.append({"name": "sealed files unchanged since freeze", "ok": not changed, "detail": f"{len(seal['files'])} files, changed: {changed}"})
    ub = unit_checks(units)
    checks.append({"name": "unit identities (seeds 1..48, no dev seeds, shock from seed, recovered rule, whole-count means)",
                   "ok": not ub, "detail": f"{len(units)} units x {len(ARMS)} arms; problems: {ub[:5]}"})
    rec = recompute(units)
    cd = compare(rec, analysis)
    checks.append({"name": "every reported count and statistic recomputed", "ok": not cd, "detail": f"differences: {cd}"})
    checks.append({"name": "floor of 35 FIFO-unsafe units met", "ok": rec["fifo_unsafe"] >= FLOOR, "detail": f"{rec['fifo_unsafe']} of {rec['units']}"})
    tests = corruptions(units, analysis)
    out = {"validator": "validate/validate_extension.py",
           "inputs": {os.path.relpath(up, PKG): sha256(up), os.path.relpath(ap, PKG): sha256(ap)},
           "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
           "checks": checks, "corruption_tests": tests,
           "recomputed": {"primary_endpoint": {"priority_recovered": rec["priority_recovered"], "fifo_unsafe": rec["fifo_unsafe"],
                                               "priority_wilson_lower": rec["priority_wilson_lower"], **rec["latency"]},
                          "secondary": {k: rec[k] for k in ("backoff_recovered", "backoff_wilson_lower",
                                                            "backoff_uncapped_recovered", "backoff_uncapped_wilson_lower")},
                          "mechanism": rec["mechanism"], "supported": rec["supported"]}}
    with open(out_path, "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"passed": out["passed"], "checks": [(c["name"], c["ok"]) for c in checks],
                      "corruptions_rejected": sum(t["rejected"] for t in tests), "of": len(tests)}, indent=1))
    return 0 if out["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
