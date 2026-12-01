"""Sealed extension runner: evaluation cohort seeds 1 to 48, four arms per unit. Writes results/extension/."""
import json
import math
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, TOOLKIT)
from prt import integrity  # noqa: E402
from cohort import R, S, shock_for, run_unit  # noqa: E402

COHORT_SEEDS = range(1, 49)
MIN_UNSAFE = 35
WILSON_Z = 1.96
MIN_DISCORDANT = 10
TIE_MARGIN = 131


def wilson_lower(k, n, z=WILSON_Z):
    if n == 0:
        return None
    p = k / n
    centre = p + z * z / (2 * n)
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (centre - margin) / (1 + z * z / n)


def sign_test_two_sided(pos, neg):
    n = pos + neg
    if n == 0:
        return None
    k = min(pos, neg)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def analyse(units):
    unsafe = [u for u in units if u["fifo"]["recovered"] is False]
    n = len(unsafe)
    out = {"units": len(units), "fifo_unsafe": n}
    if n < MIN_UNSAFE:
        out["verdict"] = f"inconclusive: {n} FIFO-unsafe units, fewer than {MIN_UNSAFE}"
        return out
    for arm in ("priority", "backoff", "backoff_uncapped"):
        k = sum(u[arm]["recovered"] for u in unsafe)
        out[f"{arm}_recovered"] = k
        out[f"{arm}_wilson_lower"] = wilson_lower(k, n)
    diffs = [u["priority"]["mean_pending_post"] - u["backoff_uncapped"]["mean_pending_post"] for u in unsafe]
    pos, neg = sum(d > 0 for d in diffs), sum(d < 0 for d in diffs)
    out["latency_priority_minus_backoff_uncapped"] = {
        "median": statistics.median(diffs), "mean": statistics.mean(diffs),
        "priority_lower": neg, "priority_higher": pos, "ties": n - pos - neg,
        "sign_test_p": sign_test_two_sided(pos, neg),
    }
    shares = [u["priority"]["original_share_50_after_shock"] for u in unsafe if u["priority"]["original_share_50_after_shock"] is not None]
    acks = [u["priority"]["useful_acks_post_mean"] for u in unsafe]
    out["mechanism"] = {"original_share_median": statistics.median(shares) if shares else None,
                        "useful_acks_post_median": statistics.median(acks),
                        "passes": bool(shares) and statistics.median(shares) >= 0.9 * R / S and statistics.median(acks) >= 0.9 * R}
    lower = out["priority_wilson_lower"]
    lat = out["latency_priority_minus_backoff_uncapped"]
    discordant = lat["priority_lower"] + lat["priority_higher"]
    significant = discordant >= MIN_DISCORDANT and lat["sign_test_p"] < 0.05
    if lower < 0.90 and out["priority_recovered"] < n:
        out["verdict"] = "not supported: priority fails to recover on some FIFO-unsafe shocks"
    elif discordant < MIN_DISCORDANT:
        out["verdict"] = f"inconclusive: {discordant} discordant pairs, fewer than {MIN_DISCORDANT}"
    elif significant and lat["priority_lower"] > lat["priority_higher"]:
        out["verdict"] = "supported: priority recovers and has lower post-shock pending than uncapped backoff"
    elif significant:
        out["verdict"] = "partly supported: priority recovers, but its post-shock pending is higher than uncapped backoff"
    elif out["backoff_uncapped_wilson_lower"] >= 0.90 and abs(lat["median"]) <= TIE_MARGIN:
        out["verdict"] = "tie: both recover and the paired pending difference does not separate"
    else:
        out["verdict"] = "inconclusive: latency comparison does not separate the arms"
    return out


def main():
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit("seal check failed: " + "; ".join(problems))
    out_dir = os.path.join(PKG, "results", "extension")
    progress = os.path.join(out_dir, "progress.jsonl")
    with integrity.open_new(os.path.join(out_dir, "units.jsonl")) as units_file:
        units = []
        for seed in COHORT_SEEDS:
            row = run_unit(seed, shock_for(seed))
            units.append(row)
            units_file.write(json.dumps(row) + "\n")
            integrity.append_progress(progress, {"seed": seed, "t": time.time()})
    with integrity.open_new(os.path.join(out_dir, "analysis.json")) as f:
        json.dump(analyse(units), f, indent=1)


if __name__ == "__main__":
    main()
