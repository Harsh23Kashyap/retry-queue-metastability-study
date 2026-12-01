"""Lock-step reimplementation of the retrier and server in Figure 1 of arXiv 2606.00942v2.

Written from the paper's listing and text; no code from the authors was available.
Choices the paper leaves open are fixed here and listed in BASELINE_FIDELITY.md:
messages sent in step t are received in step t+1, a retry and its ack carry the
original request id, and goodput counts only acks that remove a pending request.
"""
from collections import deque
import math
import random

FIFO, PRIORITY = "fifo", "priority"
FIXED, BACKOFF = "fixed", "backoff"


def poisson(rng, lam):
    if lam <= 0:
        return 0
    limit, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= rng.random()
        if p <= limit:
            return k
        k += 1


def simulate(r, s, T, steps, shock=None, queue=FIFO, retry=FIXED, seed=None, backoff_cap=64):
    """Run one execution and return per-step series.

    shock: (start, end, extra) adds `extra` client requests per step for start <= t < end.
    seed: None gives exactly r arrivals per step; an int draws Poisson(r) arrivals.
    """
    rng = random.Random(seed) if seed is not None else None
    pending = {}
    next_id = 0
    to_server, to_retrier = [], []
    originals, retries = deque(), deque()
    out = {"pending": [], "useful_acks": [], "all_acks": [], "server_queue": [], "original_share": []}
    for t in range(steps):
        rate = r + (shock[2] if shock and shock[0] <= t < shock[1] else 0)
        arrivals = poisson(rng, rate) if rng else rate

        useful = 0
        for rid in to_retrier:
            if pending.pop(rid, None) is not None:
                useful += 1
        acks_in = len(to_retrier)
        sent = []
        for _ in range(arrivals):
            sent.append((next_id, "client"))
            pending[next_id] = [0, T]
            next_id += 1
        for rid, timer in pending.items():
            timer[0] += 1
            if timer[0] >= timer[1]:
                sent.append((rid, "retry"))
                timer[0] = 0
                if retry == BACKOFF:
                    timer[1] = min(timer[1] * 2, backoff_cap)

        for rid, kind in to_server:
            (retries if queue == PRIORITY and kind == "retry" else originals).append((rid, kind))
        acks, served_originals = [], 0
        for _ in range(s):
            if originals:
                rid, kind = originals.popleft()
            elif retries:
                rid, kind = retries.popleft()
            else:
                break
            served_originals += kind == "client"
            acks.append(rid)

        out["pending"].append(len(pending))
        out["useful_acks"].append(useful)
        out["all_acks"].append(acks_in)
        out["server_queue"].append(len(originals) + len(retries))
        out["original_share"].append(served_originals / len(acks) if acks else None)
        to_server, to_retrier = sent, acks
    return out


def moving_average(xs, w=10):
    return [sum(xs[max(0, i - w + 1):i + 1]) / (i + 1 - max(0, i - w + 1)) for i in range(len(xs))]
