"""Time note and status on large checkouts: a plain folder at the listing limit and a git repository
with many uncommitted files. Prints the median and range of five runs for each.

    python -B dev/status_timing.py
"""

import io
import os
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from shared_brain.checkpoint import LISTING_MAX_FILES
from shared_brain.cli import main
from shared_brain.name import HOME_ENV

RUNS = 5
GIT = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "core.autocrlf=false"]


def fill(folder, count, size):
    for n in range(count):
        path = folder / f"d{n % 50}" / f"file{n}.txt"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(os.urandom(size // 2).hex().encode())


def timed(argv, env):
    out, err = io.StringIO(), io.StringIO()
    start = time.perf_counter()
    code = main(argv, environ=env, out=out, err=err)
    elapsed = time.perf_counter() - start
    if code != 0:
        raise SystemExit(f"{argv} failed: {err.getvalue()}")
    return elapsed


def measure(name, folder, env, change):
    os.chdir(folder)
    timed(["init"], env)
    notes, statuses = [], []
    for run in range(RUNS):
        notes.append(timed(["note", f"Run {run}"], env))
        change(run)
        statuses.append(timed(["status"], env))
    for label, values in (("note", notes), ("status", statuses)):
        print(f"{name} {label}: median {statistics.median(values):.2f} s, range {min(values):.2f}-{max(values):.2f} s")


def run():
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        env = {HOME_ENV: str(root / "brain"), "CLAUDE_CODE_SESSION_ID": "timing"}
        plain = root / "plain"
        fill(plain, LISTING_MAX_FILES, 2048)
        measure(f"plain folder, {LISTING_MAX_FILES} files of 2 KB", plain, env,
                lambda run: (plain / "d0" / "file0.txt").write_text(f"changed {run}"))
        repo = root / "repo"
        fill(repo, 20000, 2048)
        subprocess.run(GIT + ["init", "-q"], cwd=repo, check=True)
        subprocess.run(GIT + ["add", "."], cwd=repo, check=True)
        subprocess.run(GIT + ["commit", "-qm", "init"], cwd=repo, check=True)
        for n in range(1000):
            (repo / "d1" / f"file{n * 50 + 1}.txt").write_text(f"dirty {n}")
        measure("git repository, 20000 files, 1000 uncommitted", repo, env,
                lambda run: (repo / "d2" / "file2.txt").write_text(f"changed {run}"))
        os.chdir(root.parent)


if __name__ == "__main__":
    run()
