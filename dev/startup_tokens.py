"""Measure the start-up context load of Claude Code and Codex from their local session logs.

Development tool, not part of the product. It reads session logs only and writes nothing.

Claude Code: the first main-thread API call of each session (input + cache write + cache read tokens).
Codex: the first token_count event of each rollout (input tokens of the first model call),
plus the exact size of the injected AGENTS.md message.

The first call also contains the user's first message, so only sessions whose first message is
short are counted; sessions whose first message cannot be read are excluded and counted separately. Usage: python dev/startup_tokens.py [--days N] [--max-first-chars N]
"""

import argparse
import json
import statistics
import time
from pathlib import Path

HOME = Path.home()
CLAUDE_LOGS = HOME / ".claude" / "projects"
CODEX_LOGS = HOME / ".codex" / "sessions"
MAX_LOG_BYTES = 300_000_000


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(part.get("text", "") for part in content if isinstance(part, dict))
    return ""


def records(path):
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def claude_first_call(path):
    first_user = None
    for record in records(path):
        if record.get("isSidechain"):
            continue
        message = record.get("message") or {}
        if record.get("type") == "user" and first_user is None:
            first_user = text_of(message.get("content"))
        usage = message.get("usage")
        if record.get("type") == "assistant" and usage:
            tokens = (
                usage.get("input_tokens", 0)
                + usage.get("cache_creation_input_tokens", 0)
                + usage.get("cache_read_input_tokens", 0)
            )
            return {"tokens": tokens, "first_chars": None if first_user is None else len(first_user), "group": path.parent.name}
    return None


def codex_first_call(path):
    first_user = None
    agents_chars = 0
    for record in records(path):
        payload = record.get("payload") or {}
        kind = payload.get("type")
        if record.get("type") == "response_item" and kind == "message" and payload.get("role") == "user":
            text = text_of(payload.get("content"))
            if text.startswith("# AGENTS.md instructions"):
                agents_chars = len(text)
            elif not text.startswith("<") and first_user is None:
                first_user = text
        if record.get("type") == "event_msg" and kind == "token_count" and payload.get("info"):
            tokens = payload["info"]["last_token_usage"]["input_tokens"]
            return {"tokens": tokens, "first_chars": None if first_user is None else len(first_user), "group": "codex", "agents_chars": agents_chars}
    return None


def collect(root, reader, since):
    rows = []
    for path in root.glob("**/*.jsonl"):
        if "subagents" in path.parts:
            continue
        stat = path.stat()
        if stat.st_mtime < since or stat.st_size > MAX_LOG_BYTES:
            continue
        row = reader(path)
        if row and row["tokens"] > 0:
            rows.append(row)
    return rows


def describe(values):
    return f"n={len(values)} median={statistics.median(values):.0f} min={min(values)} max={max(values)}"


def report(name, rows, max_first_chars):
    unknown = sum(1 for row in rows if row["first_chars"] is None)
    short = [row for row in rows if row["first_chars"] is not None and row["first_chars"] <= max_first_chars]
    print(f"{name}: {len(rows)} sessions, {len(short)} with a first message of at most {max_first_chars} characters, {unknown} with no readable first message (excluded)")
    if not short:
        return
    print(f"  first-call input tokens: {describe([row['tokens'] for row in short])}")
    groups = {}
    for row in short:
        groups.setdefault(row["group"], []).append(row["tokens"])
    if len(groups) > 1:
        for group, values in sorted(groups.items()):
            print(f"  {group}: {describe(values)}")
    agents = [row["agents_chars"] for row in short if row.get("agents_chars")]
    if agents:
        print(f"  injected AGENTS.md message characters: {describe(agents)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--days", type=float, default=7)
    parser.add_argument("--max-first-chars", type=int, default=400)
    args = parser.parse_args()
    since = time.time() - args.days * 86400
    report("Claude Code", collect(CLAUDE_LOGS, claude_first_call, since), args.max_first_chars)
    report("Codex", collect(CODEX_LOGS, codex_first_call, since), args.max_first_chars)


if __name__ == "__main__":
    main()
