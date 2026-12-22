"""Render a project's status note and history from its journal.

The status note is the only file an AI reads at the start, so its generated part has a byte budget.
Entries that do not fit stay in the history file, each exactly once. The note ends with a revision
line naming the last journal record it was rendered from and the UTC offset its times are shown in.
"""

import re
from dataclasses import dataclass

from .records import EMPTY_JOURNAL_ID

GENERATED_MAX_BYTES = 3000
NOW_MAX = 8
DEAD_END_MAX = 6
QUESTION_MAX = 4
NOTE_RESERVE = 100
NOW_KINDS = frozenset({"step", "correction", "external", "wrap", "answer"})
RENDERED_KINDS = NOW_KINDS | {"next", "dead_end", "question", "user_line"}

NOW = "## Now"
NEXT = "## Next"
DEAD_ENDS = "## Dead ends"
QUESTIONS = "## Questions"
FROM_USER = "## From the user"
HEADINGS = frozenset({NOW, NEXT, DEAD_ENDS, QUESTIONS, FROM_USER})
NEXT_HEADING = "next-heading"
NEXT_ITEM = "next-item"
NEXT_STAMPED = re.compile(r"## Next \(\d{4}-\d{2}-\d{2} \d{2}:\d{2} [a-z0-9][a-z0-9-]{0,31}\)")
REVISION = re.compile(r"<!-- rev ([0-9a-f]{12}) ([+-])(\d{2}):(\d{2}) -->")
HIDDEN_NOTE = re.compile(r"- \d+ (older|more open|more) in history\.md")
STAMP = re.compile(r"^- (\[q:[0-9a-f]{6}\] )?\d{4}-\d{2}-\d{2} \d{2}:\d{2} ")


@dataclass(frozen=True)
class Rendered:
    """A rendered note. rows pairs every non-blank line before the revision with its owner:
    a record id, NEXT_HEADING, NEXT_ITEM, or None for structure."""

    status: str
    history: str
    rows: tuple
    generated_bytes: int
    user_bytes: int
    hidden: int


def _offset(tz):
    offset = tz.utcoffset(None)
    if offset is None:
        raise ValueError("render needs a fixed UTC offset, such as datetime.now().astimezone().tzinfo")
    return offset


def revision_line(record_id, tz):
    minutes = int(_offset(tz).total_seconds()) // 60
    sign = "-" if minutes < 0 else "+"
    return f"<!-- rev {record_id} {sign}{abs(minutes) // 60:02d}:{abs(minutes) % 60:02d} -->"


def _stamp(record, tz):
    return record.at.astimezone(tz).strftime("%Y-%m-%d %H:%M")


def question_tag(record):
    return f"[q:{record.id[:6]}]"


def entry_line(record, tz):
    line = _entry_text(record, tz)
    return line + f" [evidence: {', '.join(record.evidence)}]" if record.evidence else line


def _entry_text(record, tz):
    stamp = f"{_stamp(record, tz)} {record.by}"
    if record.kind == "step":
        return f"- {stamp}: {record.text}"
    if record.kind == "question":
        return f"- {question_tag(record)} {stamp}: {record.text}"
    if record.kind == "answer":
        return f"- {stamp} (answer to [q:{record.ref[:6]}]): {record.text}"
    if record.kind == "user_line":
        return record.text
    label = record.kind.replace("_", " ")
    return f"- {stamp} ({label}): {record.text}"


def _history_line(record, tz, dismissed):
    if record.kind == "next":
        line = f"- {_stamp(record, tz)} {record.by} (next): " + " | ".join(record.items)
    elif record.kind == "user_line":
        line = f"- {_stamp(record, tz)} user: {record.text}"
    else:
        line = entry_line(record, tz)
    return line + (" [dismissed]" if record.id in dismissed else "")


def _join(blocks):
    return "\n\n".join("\n".join(line for line, _ in block) for block in blocks if block) + "\n"


def _bytes(text):
    return len(text.encode("utf-8"))


def render(project, records, tz):
    """Render the status note and the history file. Pure: same journal and offset, same bytes.

    Space goes first to the latest Next list, then to Now (the latest step always shows), then to
    open questions, then to dead ends; each section shows its newest entries. A dismissed Next list
    leaves Next empty; older lists stay in history.
    """
    dismissed = {r.ref for r in records if r.kind == "dismiss"}
    answered = {r.ref for r in records if r.kind == "answer"}
    live = [r for r in records if r.id not in dismissed]
    steps = [r for r in live if r.kind in NOW_KINDS]
    dead_ends = [r for r in live if r.kind == "dead_end"]
    questions = [r for r in live if r.kind == "question" and r.id not in answered]
    user_lines = [r for r in live if r.kind == "user_line"]
    nexts = [r for r in records if r.kind == "next"]
    latest_next = nexts[-1] if nexts and nexts[-1].id not in dismissed else None

    shown = set()
    title = [(f"# {project}", None)]
    heading = NEXT if latest_next is None else f"{NEXT} ({_stamp(latest_next, tz)} {latest_next.by})"
    next_block = [(heading, NEXT_HEADING)]
    if latest_next is not None:
        next_block += [(f"- {item}", NEXT_ITEM) for item in latest_next.items]
        shown.add(latest_next.id)
    revision = [(revision_line(records[-1].id if records else EMPTY_JOURNAL_ID, tz), None)]
    empty = _join([title, [(NOW, None)], next_block, [(QUESTIONS, None)], [(DEAD_ENDS, None)], revision])
    budget = GENERATED_MAX_BYTES - NOTE_RESERVE - _bytes(empty)

    def take(candidates, limit, protect=0):
        nonlocal budget
        chosen = []
        for record in reversed(candidates):
            if len(chosen) >= limit:
                break
            cost = _bytes(entry_line(record, tz)) + 1
            if cost > budget and len(chosen) >= protect:
                break
            budget -= cost
            chosen.append(record)
        return list(reversed(chosen))

    def section(name, candidates, limit, note, protect=0):
        group = take(candidates, limit, protect)
        shown.update(r.id for r in group)
        block = [(name, None)] + [(entry_line(r, tz), r.id) for r in group]
        if len(candidates) > len(group):
            block.append((f"- {len(candidates) - len(group)} {note} in history.md", None))
        return block, len(candidates) - len(group)

    now_block, hidden_now = section(NOW, steps, NOW_MAX, "older", protect=1)
    questions_block, hidden_questions = section(QUESTIONS, questions, QUESTION_MAX, "more open")
    dead_block, hidden_dead = section(DEAD_ENDS, dead_ends, DEAD_END_MAX, "more")
    generated = [title, now_block, next_block, questions_block, dead_block]
    user_block = []
    if user_lines:
        user_block = [(FROM_USER, None)] + [(r.text, r.id) for r in user_lines]
        shown.update(r.id for r in user_lines)
    status = _join(generated + [user_block, revision])
    generated_bytes = _bytes(_join(generated + [revision]))

    history = [f"# {project} history", ""]
    history += [_history_line(r, tz, dismissed) for r in records if r.kind in RENDERED_KINDS and r.id not in shown]
    return Rendered(
        status=status,
        history="\n".join(history) + "\n",
        rows=tuple(row for block in generated + [user_block] for row in block),
        generated_bytes=generated_bytes,
        user_bytes=_bytes(status) - generated_bytes,
        hidden=hidden_now + hidden_questions + hidden_dead,
    )
