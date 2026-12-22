"""Runs the command from this checkout, for tools that call it by absolute path: python -I run.py ARGS."""

import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
runpy.run_module("shared_brain", run_name="__main__", alter_sys=True)
