"""Measure Codex's exact start-up input tokens with `codex exec`.

Development tool. Runs `codex exec --ephemeral --json -s read-only` in a given folder with a fixed
one-word prompt and prints the input tokens of the turn, once per run, then median and range.
Codex reads the folder's instruction files, so measure only folders you trust.
Usage: python dev/codex_probe.py <folder> [--runs N] [--codex PATH]
"""

import argparse
import json
import os
import statistics
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from shared_brain.checkpoint import program

PROMPT = "Reply with the single word OK."
POWERSHELL = "System32/WindowsPowerShell/v1.0/powershell.exe"


def find_codex():
    try:
        return program("codex")
    except FileNotFoundError:
        pass
    if sys.platform == "win32":
        query = "(Get-AppxPackage -Name 'OpenAI.Codex').InstallLocation"
        location = subprocess.run(
            [os.path.join(os.environ["SystemRoot"], POWERSHELL), "-NoProfile", "-Command", query], capture_output=True, text=True
        ).stdout.strip()
        candidate = Path(location) / "app" / "resources" / "codex.exe"
        if location and candidate.exists():
            return str(candidate)
    sys.exit("codex not found: pass --codex PATH")


def input_tokens(codex, folder):
    if codex.lower().endswith((".cmd", ".bat")) and set(str(folder)) & set('&|<>^%!"'):
        sys.exit("the folder's name holds a character a .cmd launcher would act on: pass codex.exe with --codex")
    result = subprocess.run(
        [codex, "exec", "--ephemeral", "--json", "-s", "read-only", "--skip-git-repo-check", "-C", str(folder), PROMPT],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300,
    )
    for line in result.stdout.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        usage = event.get("usage")
        if event.get("type") == "turn.completed" and usage:
            return usage.get("input_tokens", 0)
    sys.exit(f"no usage in codex output (exit {result.returncode}): {result.stderr[-400:]}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--codex")
    args = parser.parse_args()
    codex = args.codex or find_codex()
    values = []
    for run in range(args.runs):
        values.append(input_tokens(codex, args.folder))
        print(f"run {run + 1}: {values[-1]} input tokens", flush=True)
    print(f"median={statistics.median(values):.0f} min={min(values)} max={max(values)} n={len(values)}")


if __name__ == "__main__":
    main()
