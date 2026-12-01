# validate

validate_extension.py checks the sealed run from PROTOCOL.md and the raw outputs alone; it imports nothing from src/ or scripts/. Stdlib only.

Usage: `python3 -B validate/validate_extension.py <run_dir> <output.json>`. Pass an output path other than results/extension-validation.json so the first result is not overwritten. Expected: `"passed": true`, 6 of 6 checks, 8 of 8 corruptions rejected.
