# FEASIBILITY

## Tools

- Python 3.13.14 (uv-managed CPython, environment/.venv), uv 0.11.31 (Homebrew), macOS on Apple silicon, CPU only.
- Model and runners use the standard library only. pytest 8.4.2 is the one pinned dependency (dev group), locked in `environment/uv.lock` (sha256 a600bd057b262eb30913e9cc91239729541da77646bebe085d4034396d3bf8fa).

## Install commands actually used

```
cd environment
uv lock
uv sync
```

## Pinned inputs

- Paper: arXiv 2606.00942v2, PDF sha256 d1294d91b436c664391d38509c8975b395564bf6239604cfa5bc9866e6ea6712 (private/scout/src/). No code or data inputs exist.
- Model source at baseline time: `src/retry_storm.py` sha256 d5f6577a945dc3959d1e8479cffe09a6377a8ad925ed13f214bbadd3834af596.

## Preflight results

- `environment/.venv/bin/pytest -q tests`: 9 passed in 2.74 s (actual local execution, 2026-12-01).
- Baseline (2 settings x 8 runs of 100 steps): 0.794 s wall time, receipt `results/baseline/receipt-baseline.json.gz`.
- Development power check (20 units x 4 simulations of 300 steps, three arms at that time): 7.857 s, receipt `results/dev/receipt-dev-power.json.gz`.
- Estimated extension cost: 48 units x 5 simulations of 300 steps, about 25 s of CPU (scaled from the development check; not run).
