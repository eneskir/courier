"""Read the user's edits to a status note back as journal records.

Lines the user writes or deletes in the status note become records on the next write, so nothing is
lost and every line keeps an author. The note is diffed against the exact render named by its
revision line, line by line in order, so every deleted line is traced to the record that produced it.
"""

from collections import Counter, deque
from datetime import timedelta, timezone
from difflib import SequenceMatcher

from .records import EMPTY_JOURNAL_ID, MAX_NEXT_ITEMS, USER, USER_KINDS, RecordError, check_text, new_record, op_from
from .secret_scan import redact, refuse
from .render import (
    HEADINGS,
    HIDDEN_NOTE,
    NEXT_HEADING,
    NEXT_ITEM,
    NEXT_STAMPED,
    RENDERED_KINDS,
    REVISION,
    STAMP,
    entry_line,
    render,
)


class UserEditError(RecordError):
    """A line the user added to the status note that cannot be kept as written."""


def _read_note(text):
    """The note's non-blank lines without trailing whitespace, and its revision and offset.

    The revision counts only if there is exactly one revision line and its offset is valid.
    """
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = []
    revisions = []
    for line in text.split("\n"):
        line = line.rstrip()
        marker = REVISION.fullmatch(line)
        if marker:
            revisions.append(marker)
        elif line.strip():
            lines.append(line)
    if len(revisions) != 1:
        return lines, None, None
    marker = revisions[0]
    hours, minutes = int(marker.group(3)), int(marker.group(4))
    if hours > 23 or minutes > 59:
        return lines, None, None
    total = hours * 60 + minutes
    tz = timezone(timedelta(minutes=-total if marker.group(2) == "-" else total))
    return lines, marker.group(1), tz


def _base(records, revision):
    """The journal prefix the note was rendered from, or None if the note does not name one."""
    if revision == EMPTY_JOURNAL_ID:
        return []
    for position, record in enumerate(records):
        if record.id == revision:
            return list(records[: position + 1])
    return None


def _unstamped(line):
    return STAMP.sub(lambda m: f"- {m.group(1) or ''}<t> ", line)


def _check_items(items):
    for item in items:
        try:
            check_text(item)
        except RecordError as error:
            refuse([("a Next item in STATUS.md", item)])
            raise UserEditError(f"a Next item cannot be kept ({error}): {redact(item)[:60]!r}") from None


def _category(owner, kinds):
    if owner in (NEXT_HEADING, None):
        return "structure"
    if owner == NEXT_ITEM:
        return "item"
    return "user" if kinds[owner] == "user_line" else "entry"


def _align(want, have, owners):
    """Map note lines to rendered rows: an order-aware diff, then moved lines paired back by text.

    Next items are not paired as moves: a Next item that left the Next section is the user's line.
    Returns {note index: row index}, unmatched row indexes and unmatched note indexes.
    """
    matched = {}
    deleted = []
    inserted = []
    for tag, i1, i2, j1, j2 in SequenceMatcher(None, want, have, autojunk=False).get_opcodes():
        if tag == "equal":
            matched.update(zip(range(j1, j2), range(i1, i2)))
        else:
            deleted += range(i1, i2)
            inserted += range(j1, j2)
    by_text = {}
    for i in deleted:
        if owners[i] != NEXT_ITEM:
            by_text.setdefault(want[i], deque()).append(i)
    still_inserted = []
    for j in inserted:
        rows = by_text.get(have[j])
        if rows:
            matched[j] = rows.popleft()
        else:
            still_inserted.append(j)
    paired = set(matched.values())
    return matched, [i for i in deleted if i not in paired], still_inserted


def _known_plan(base, pending, rows, have):
    """Edits as (kind, text, items, ref), read by diffing the note against its own render.

    Bullets under the Next heading are the new Next list, including user lines moved there; a Next
    item moved out of the section becomes a user line. When the heading itself is gone, the items
    that survive are the list.
    """
    want = [line for line, _ in rows]
    owners = [owner for _, owner in rows]
    kinds = {r.id: r.kind for r in base}
    matched, deleted, inserted = _align(want, have, owners)

    def category(j):
        return _category(owners[matched[j]], kinds) if j in matched else None

    shown_items = [line[2:] for line, owner in rows if owner == NEXT_ITEM]
    heading_at = next((j for j, i in matched.items() if owners[i] == NEXT_HEADING), None)
    region = []
    if heading_at is not None:
        for j in range(heading_at + 1, len(have)):
            if have[j] in HEADINGS or NEXT_STAMPED.fullmatch(have[j]):
                break
            if have[j].startswith("- ") and category(j) in (None, "item", "user"):
                region.append(j)
        items = [have[j][2:].strip() for j in region]
        moved_out = [j for j in matched if category(j) == "item" and j not in region]
        ambiguous = set()
    else:
        surviving = {(want[i], _category(owners[i], kinds)) for i in matched.values()}
        ambiguous = {i for i in deleted if any(
            t == want[i] and c != _category(owners[i], kinds) and "item" in (c, _category(owners[i], kinds))
            for t, c in surviving)}
        kept_rows = sorted(set(matched.values()) | ambiguous)
        items = [want[i][2:] for i in kept_rows if owners[i] == NEXT_ITEM]
        moved_out = []

    plan = []
    user_indexes = [j for j in inserted if j not in region] + moved_out
    dismissed_rows = [i for i in deleted if _category(owners[i], kinds) in ("entry", "user") and i not in ambiguous]
    filled = [j for j in region if have[j][2:].strip()]
    listed, overflow = filled[:MAX_NEXT_ITEMS], filled[MAX_NEXT_ITEMS:]

    def take_list():
        user_indexes.extend(j for j in overflow if category(j) != "user")
        dismissed_rows.extend(matched[j] for j in listed if category(j) == "user")

    if items != shown_items:
        kept = [item for item in items if item]
        next_ids = {r.id for r in list(base) + list(pending) if r.kind == "next"}
        changed_later = any(r.kind == "next" or (r.kind == "dismiss" and r.ref in next_ids) for r in pending)
        retried = any(r.kind == "next" and r.by == USER and r.items == tuple(kept[:MAX_NEXT_ITEMS]) for r in pending)
        if not kept:
            latest = next(r for r in reversed(base) if r.kind == "next")
            plan.append(("dismiss", "", (), latest.id))
        elif retried or kept[:MAX_NEXT_ITEMS] == shown_items:
            take_list()
        elif changed_later:
            user_indexes.extend(j for j in region if j not in matched)
        else:
            _check_items(kept[:MAX_NEXT_ITEMS])
            plan.append(("next", "", tuple(kept[:MAX_NEXT_ITEMS]), ""))
            take_list()
    plan += [("user_line", have[j], (), "") for j in sorted(set(user_indexes))]
    plan += [("dismiss", "", (), owners[i]) for i in dict.fromkeys(dismissed_rows)]
    return plan


def _additions_plan(project, records, tz, have):
    """Without a known revision the note may be an old render: keep only lines no render produced.

    Lines equal to live user lines are matched one for one, so a second identical line is still new.
    """
    generated = {_unstamped(entry_line(r, tz)) for r in records if r.kind in RENDERED_KINDS - USER_KINDS - {"next"}}
    generated |= {f"- {item}" for r in records if r.kind == "next" for item in r.items}
    dismissed = {r.ref for r in records if r.kind == "dismiss"}
    shown_user = Counter(r.text for r in records if r.kind == "user_line" and r.id not in dismissed)
    plan = []
    for line in have:
        if shown_user[line]:
            shown_user[line] -= 1
            continue
        structure = line in HEADINGS or NEXT_STAMPED.fullmatch(line) or HIDDEN_NOTE.fullmatch(line) or line == f"# {project}"
        if not structure and line not in generated and _unstamped(line) not in generated:
            plan.append(("user_line", line, (), ""))
    return plan


def user_edits(project, records, actual, tz, now=None):
    """Records for the user's changes to the status note: added lines, deleted lines, a new Next list.

    A missing or blank note, also one with nothing but its revision line, is regenerated, never read
    as "the user deleted everything". Without a single valid revision line naming a journal record, only additions are taken. Edits already in
    the journal after the note's revision (an interrupted write being retried) are not repeated, and
    a Next list written after the revision is never overridden. Where a Next item and another line
    share their text and it is unclear which one was deleted, neither changes.
    """
    if actual is None or not actual.strip():
        return []
    have, revision, note_tz = _read_note(actual)
    if not have:
        return []
    base = _base(records, revision) if revision else None
    if base is None and have[0].startswith("# ") and have[0] not in (f"# {project}", *HEADINGS):
        raise UserEditError(f"this looks like the note of another project, its first line is {redact(have[0])!r}; put the "
                            f"right file back, or write '# {project}' there to keep its lines")
    if base is None:
        plan = _additions_plan(project, records, tz, have)
        pending = []
        occurrences = Counter((r.kind, r.text, r.items, r.ref) for r in records if r.by == USER)
        revision = ""
    else:
        pending = records[len(base):]
        plan = _known_plan(base, pending, render(project, base, note_tz).rows, have)
        occurrences = Counter()

    done = Counter((r.kind, r.text, r.items, r.ref) for r in pending if r.by == USER)
    edits = []
    for kind, text, items, ref in plan:
        key = (kind, text, items, ref)
        occurrences[key] += 1
        if done[key]:
            done[key] -= 1
            continue
        op = op_from(revision, kind, text, list(items), ref, occurrences[key])
        try:
            edits.append(new_record(USER, "", kind, text=text, items=items, ref=ref, op=op, now=now))
        except RecordError as error:
            refuse([("a line added to STATUS.md", text)])
            raise UserEditError(f"a line added to the status note cannot be kept ({error}): {redact(text)[:60]!r}") from None
    return edits
