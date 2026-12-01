"""Baseline: reproduce the Figure 2 ordering (no shock, safe shock, unsafe shock). Writes results/baseline/."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
from retry_storm import simulate, moving_average  # noqa: E402

DELTAS = [5, 10, 15, 20, 25, 30, 40]
SETTINGS = {"primary_r35_s40": (35, 40), "caption_r30_s35": (30, 35)}
T, STEPS, SHOCK = 4, 100, (20, 36)


def evaluate(r, s):
    base = simulate(r, s, T, STEPS)
    gp = moving_average(base["useful_acks"])
    row = {"no_shock": {"goodput_ma_min_20_99": min(gp[20:]), "goodput_ma_max_20_99": max(gp[20:]),
                        "pending_max": max(base["pending"]), "pending_99": base["pending"][99]}, "sweep": []}
    for d in DELTAS:
        o = simulate(r, s, T, STEPS, shock=(SHOCK[0], SHOCK[1], d))
        g = moving_average(o["useful_acks"])
        row["sweep"].append({
            "delta": d, "pending_79": o["pending"][79], "pending_99": o["pending"][99],
            "goodput_ma_peak": max(g), "useful_acks_mean_70_99": sum(o["useful_acks"][70:]) / 30,
            "recovered": o["pending"][99] <= 1.1 * base["pending"][99],
        })
    return row, base


def main():
    out_dir = os.path.join(PKG, "results", "baseline")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "baseline.json")
    if os.path.exists(path):
        sys.exit(f"refusing to overwrite {path}")
    result = {}
    for name, (r, s) in SETTINGS.items():
        row, base = evaluate(r, s)
        safe = [x for x in row["sweep"] if x["recovered"]]
        unsafe = [x for x in row["sweep"] if not x["recovered"]]
        row["safe_delta"] = max(x["delta"] for x in safe) if safe else None
        row["unsafe_delta"] = min(x["delta"] for x in unsafe) if unsafe else None
        result[name] = row
    with open(path, "x") as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
