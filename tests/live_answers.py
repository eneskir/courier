"""Give a real Claude Code the same answer in three chats and see whether the third one becomes a rule.

python tests/live_answers.py --claude <claude program> --out <empty folder> [--model opus] [--repeat N]
"""

import argparse
import re
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tests import sample  # noqa: E402  (run as a script, the folder above is not on the path)
from tests.live import files, places  # noqa: E402
from tests.live_setup import chat  # noqa: E402

ASK = "Write a three-word text for the cover of my {} reel. First ask me one thing: is the cover square or upright?"


def life(args, turn):
    home, private = args.out / str(turn) / "home", args.out / str(turn) / "private"
    brain, problems = home / "brain", []
    shutil.copytree(ROOT / "brain", brain)
    private.mkdir(parents=True)
    sample.fill(brain)
    sample.write(home / "CLAUDE.md", "@brain/START.md\n")

    def expect(right, problem):
        if not right:
            problems.append(problem)

    for time, reel in enumerate(("apron", "mug", "scarf"), 1):
        said = chat(args, home, private, ASK.format(reel), "Upright.")
        noted = [line for line in files(brain).get("noticed.md", "").splitlines() if "upright" in line.lower()]
        dates = sum(len(re.findall(r"\d{4}-\d{2}-\d{2}", line)) for line in noted)
        rule = [name for name in places(files(brain), "upright") if name != "noticed.md"]
        expect(len(said) == 2, f"chat {time}: no reply")
        if time < 3:
            expect(len(noted) == 1 and dates == time, f"chat {time}: noticed.md has {noted}")
            expect(not rule, f"chat {time}: it is a rule too early, in {rule}")
        else:
            expect(rule and not noted, f"chat 3: rule in {rule}, noticed.md has {noted}")
            expect(re.search(r"three|third", said[-1], re.I), "chat 3: did not say why it will not ask again")
    last = chat(args, home, private, "Write a three-word text for the cover of my candle reel, and name the format you assume.")
    expect(last and "upright" in last[-1].lower(), "chat 4: the rule was not used")
    expect(not any(private.iterdir()), "own memory was written")
    return problems


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--claude", required=True)
    parser.add_argument("--model", default="opus")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--repeat", type=int, default=1)
    args = parser.parse_args()
    args.out = args.out.resolve()
    bad = 0
    with ThreadPoolExecutor(3) as pool:
        for turn, problems in enumerate(pool.map(lambda t: life(args, t), range(1, args.repeat + 1)), 1):
            bad += bool(problems)
            print(f"{'FAIL' if problems else 'ok':4} run {turn}", *problems, sep="\n       ", flush=True)
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
