"""Clean rerun driver: copies the sealed files into results/rerun-1/pkg, then runs the sealed runner there.

The runner's seal check runs against the copies, and its outputs land in results/rerun-1/pkg/results/extension/.
Run with python -B and PYTHONDONTWRITEBYTECODE=1 so no bytecode cache is read or written.
"""
import json
import os
import runpy
import shutil
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
SHADOW = os.path.join(PKG, "results", "rerun-1", "pkg")

os.makedirs(SHADOW)  # fails if the rerun directory exists; outputs are never overwritten
with open(os.path.join(PKG, "results", "freeze.json")) as f:
    seal = json.load(f)
for rel in list(seal["files"]) + ["results/freeze.json"]:
    dst = os.path.join(SHADOW, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(os.path.join(PKG, rel), dst)
os.makedirs(os.path.join(SHADOW, "results", "extension"))
sys.path.insert(0, TOOLKIT)
sys.argv = [os.path.join(SHADOW, "scripts", "run_extension.py")]
runpy.run_path(sys.argv[0], run_name="__main__")
