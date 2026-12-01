# Environment

Fresh machine setup (macOS or Linux, Python 3.12 or newer, uv installed):

```
cd environment
uv sync --frozen
.venv/bin/pytest -q ../tests
```

The model (`src/retry_storm.py`, `src/cohort.py`) and the scripts import only the Python standard library. pytest is the only locked dependency. `scripts/run_extension.py` also imports `prt.integrity` from the toolkit directory two levels above the package, used to check the seal and to refuse overwrites.
