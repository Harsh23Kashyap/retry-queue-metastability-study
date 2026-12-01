"""Shock draws and per-unit measurement shared by the development check and the sealed runner."""
import random
import statistics

from retry_storm import simulate, FIFO, PRIORITY, FIXED, BACKOFF

R, S, T, STEPS = 35, 40, 4, 300
SHOCK_START = 20
ARMS = {"fifo": (FIFO, FIXED, None), "backoff": (FIFO, BACKOFF, 64), "backoff_uncapped": (FIFO, BACKOFF, 10**9),
        "priority": (PRIORITY, FIXED, None)}


def draw_shock(rng):
    """One unit's shock: extra client load Δ in 10..40 per step for 8..24 steps, starting at step 20."""
    extra = rng.randint(10, 40)
    duration = rng.randint(8, 24)
    return (SHOCK_START, SHOCK_START + duration, extra)


def shock_for(seed):
    """Shock draws use their own generator so they do not share a stream with the arrivals."""
    return draw_shock(random.Random(f"shock-{seed}"))


def summarize(out, shock_end, baseline_tail):
    pending = out["pending"]
    tail = statistics.mean(pending[-20:])
    shares = [x for x in out["original_share"][shock_end:shock_end + 50] if x is not None]
    return {
        "mean_pending_post": statistics.mean(pending[shock_end:]),
        "pending_tail_mean": tail,
        "recovered": tail <= 2 * baseline_tail,
        "useful_acks_post_mean": statistics.mean(out["useful_acks"][shock_end:]),
        "original_share_50_after_shock": statistics.mean(shares) if shares else None,
    }


def run_unit(seed, shock):
    """Same seed, so the same Poisson arrival stream, for the no-shock reference and all three arms."""
    ref = simulate(R, S, T, STEPS, seed=seed)
    baseline_tail = statistics.mean(ref["pending"][-20:])
    row = {"seed": seed, "shock": list(shock), "baseline_tail_pending": baseline_tail}
    for name, (queue, retry, cap) in ARMS.items():
        kw = {"backoff_cap": cap} if cap else {}
        out = simulate(R, S, T, STEPS, shock=shock, queue=queue, retry=retry, seed=seed, **kw)
        row[name] = summarize(out, shock[1], baseline_tail)
    return row
