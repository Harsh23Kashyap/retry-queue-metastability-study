"""Discriminating-power check on the development slice (seeds 9000 to 9019 only). Writes results/dev/power.json."""
import json
import math
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
from cohort import shock_for, run_unit  # noqa: E402

DEV_SEEDS = range(9000, 9020)


def main():
    path = os.path.join(PKG, "results", "dev", "power.json")
    if os.path.exists(path):
        sys.exit(f"refusing to overwrite {path}")
    units = [run_unit(seed, shock_for(seed)) for seed in DEV_SEEDS]
    diffs = [u["priority"]["mean_pending_post"] - u["backoff"]["mean_pending_post"] for u in units if u["fifo"]["recovered"] is False]
    sd = statistics.stdev(diffs) if len(diffs) > 1 else None
    mean = statistics.mean(diffs) if diffs else None
    # paired t approximation: n = ((z_a + z_b) * sd / mde)^2 with alpha 0.05 two-sided, power 0.9
    mde = 10.0
    n_needed = math.ceil(((1.96 + 1.2816) * sd / mde) ** 2) if sd else None
    out = {
        "dev_seeds": [DEV_SEEDS.start, DEV_SEEDS.stop - 1],
        "units": len(units),
        "fifo_unsafe": sum(u["fifo"]["recovered"] is False for u in units),
        "fifo_recovered": sum(u["fifo"]["recovered"] is True for u in units),
        "priority_recovered_among_fifo_unsafe": sum(u["priority"]["recovered"] for u in units if u["fifo"]["recovered"] is False),
        "backoff_recovered_among_fifo_unsafe": sum(u["backoff"]["recovered"] for u in units if u["fifo"]["recovered"] is False),
        "paired_diff_mean_pending_priority_minus_backoff": {"n": len(diffs), "mean": mean, "sd": sd,
                                                             "min": min(diffs) if diffs else None, "max": max(diffs) if diffs else None},
        "mde_requests": mde,
        "n_needed_paired_power_0.9": n_needed,
    }
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
