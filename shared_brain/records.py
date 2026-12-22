"""Journal records, the only source of truth for a project's state.

A project's journal is an append-only file with one JSON record per line. The status note and the
history file are rendered from it, so they can always be rebuilt.
"""

import hashlib
import json
import re
import secrets
from dataclasses import dataclass
from datetime import datetime, timezone

from . import strict_json

SCHEMA_VERSION = 2
# Schema 2 adds evidence; records without it are still written as schema 1, so older versions read them.
EVIDENCE_VERSION = 2
MAX_TEXT_BYTES = 300
MAX_USER_LINE_BYTES = 65536
MAX_NEXT_ITEMS = 5
MAX_EVIDENCE = 5
MAX_EVIDENCE_BYTES = 200

AI_KINDS = frozenset({"step", "next", "dead_end", "question", "answer", "correction", "external", "wrap"})
USER_KINDS = frozenset({"user_line", "dismiss"})
KINDS = AI_KINDS | USER_KINDS
REF_KINDS = frozenset({"answer", "dismiss"})
# What was done can point at its proof: a commit, a link or a file the next session can check.
EVIDENCE_KINDS = frozenset({"step", "correction", "external", "wrap", "answer", "dead_end"})
USER = "user"

_ID = re.compile(r"[0-9a-f]{12}")
_OP = re.compile(r"[A-Za-z0-9._-]{1,64}")
_TOOL = re.compile(r"[a-z0-9][a-z0-9-]{0,31}")
_SESSION = re.compile(r"[\x21-\x7e]{0,128}")
_TIME_FORMAT = "%Y-%m-%dT%H:%M:%S.%fZ"
_CONTROL = re.compile("[\x00-\x08\x0a-\x1f\x7f\x85\u2028\u2029]")
_FIELDS = {"v", "id", "op", "at", "by", "session", "kind", "text", "items", "ref", "cp", "ev"}
_CHECKPOINT_FIELDS = {"checkout", "head", "branch", "fingerprint", "scope"}
CHECKPOINT_SCOPES = frozenset({"git", "listing", "unknown"})


class RecordError(ValueError):
    """A record or journal line that violates the schema."""


@dataclass(frozen=True)
class Checkpoint:
    checkout: str
    head: str
    branch: str
    fingerprint: str
    scope: str


@dataclass(frozen=True)
class Record:
    id: str
    op: str
    at: datetime
    by: str
    session: str
    kind: str
    text: str = ""
    items: tuple = ()
    ref: str = ""
    checkpoint: Checkpoint | None = None
    evidence: tuple = ()


def check_text(text, limit=MAX_TEXT_BYTES, user=False):
    """Return text if it is one clean line within the byte limit, else raise RecordError.

    A user's line may be indented and may contain tabs; trailing whitespace is never kept.
    """
    if not isinstance(text, str) or not text.strip():
        raise RecordError("text is empty")
    if text != (text.rstrip() if user else text.strip()):
        raise RecordError("text has leading or trailing whitespace")
    bad = _CONTROL.search(text if user else text.replace("\t", "\x01"))
    if bad:
        raise RecordError("text contains a line break or control character")
    try:
        size = len(text.encode("utf-8"))
    except UnicodeEncodeError:
        raise RecordError("text is not valid Unicode") from None
    if size > limit:
        raise RecordError(f"text is {size} bytes; the limit is {limit}")
    return text


EMPTY_JOURNAL_ID = "0" * 12
MIN_YEAR = 1970
MAX_YEAR = 9998


def format_time(moment):
    return moment.astimezone(timezone.utc).strftime(_TIME_FORMAT)


def parse_time(value):
    if not isinstance(value, str):
        raise RecordError("time is not a string")
    try:
        moment = datetime.strptime(value, _TIME_FORMAT).replace(tzinfo=timezone.utc)
    except ValueError:
        raise RecordError(f"time is not UTC in the form {_TIME_FORMAT}: {value!r}") from None
    if not MIN_YEAR <= moment.year <= MAX_YEAR:
        raise RecordError(f"time {value!r} is outside the years {MIN_YEAR} to {MAX_YEAR}")
    return moment


def op_from(*parts):
    payload = json.dumps(parts, ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def default_op(by, session, kind, text, items, ref, moment, evidence=()):
    """Operation id for retries: the same submission within the same UTC minute is one operation."""
    minute = moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M")
    parts = (by, session, kind, text, list(items), ref, minute) + ((list(evidence),) if evidence else ())
    return op_from(*parts)


def check_writer(by, session):
    """RecordError unless by is a tool name and session a session id."""
    if not _TOOL.fullmatch(by):
        raise RecordError(f"bad tool name {by!r}")
    if not _SESSION.fullmatch(session):
        raise RecordError("bad session id")


def new_record(by, session, kind, text="", items=(), ref="", checkpoint=None, op=None, now=None, evidence=()):
    moment = now or datetime.now(timezone.utc)
    record_id = secrets.token_hex(6)
    while record_id == EMPTY_JOURNAL_ID:
        record_id = secrets.token_hex(6)
    record = Record(
        id=record_id,
        op=default_op(by, session, kind, text, items, ref, moment, evidence) if op is None else op,
        at=moment.astimezone(timezone.utc),
        by=by,
        session=session,
        kind=kind,
        text=text,
        items=tuple(items),
        ref=ref,
        checkpoint=checkpoint,
        evidence=tuple(evidence),
    )
    validate(record)
    return record


def validate(record):
    if not _ID.fullmatch(record.id) or record.id == EMPTY_JOURNAL_ID:
        raise RecordError(f"bad record id {record.id!r}")
    if not _OP.fullmatch(record.op):
        raise RecordError(f"bad operation id {record.op!r}")
    if record.kind not in KINDS:
        raise RecordError(f"unknown kind {record.kind!r}")
    if record.by == USER:
        if record.kind not in USER_KINDS | {"next"} or record.session:
            raise RecordError(f"the user cannot write {record.kind} records")
    elif record.kind in USER_KINDS:
        raise RecordError(f"{record.kind} records belong to the user")
    elif not _TOOL.fullmatch(record.by):
        raise RecordError(f"bad tool name {record.by!r}")
    if not _SESSION.fullmatch(record.session):
        raise RecordError("bad session id")
    if record.kind == "next":
        if record.text:
            raise RecordError("a next record carries items, not text")
        if not 1 <= len(record.items) <= MAX_NEXT_ITEMS:
            raise RecordError(f"a next record needs 1 to {MAX_NEXT_ITEMS} items")
        for item in record.items:
            check_text(item)
    elif record.items:
        raise RecordError("only next records carry items")
    elif record.kind == "dismiss":
        if record.text:
            raise RecordError("a dismiss record carries no text")
    elif record.kind == "user_line":
        check_text(record.text, MAX_USER_LINE_BYTES, user=True)
    else:
        check_text(record.text)
    if (record.kind in REF_KINDS) != bool(record.ref):
        raise RecordError(f"{record.kind} records {'need' if record.kind in REF_KINDS else 'take no'} ref")
    if record.ref and not _ID.fullmatch(record.ref):
        raise RecordError(f"bad ref {record.ref!r}")
    if record.evidence:
        if record.kind not in EVIDENCE_KINDS:
            raise RecordError(f"{record.kind.replace('_', ' ')} records take no evidence")
        if len(record.evidence) > MAX_EVIDENCE:
            raise RecordError(f"at most {MAX_EVIDENCE} pieces of evidence")
        for piece in record.evidence:
            check_text(piece, MAX_EVIDENCE_BYTES)
            if not piece or any(c.isspace() for c in piece):
                raise RecordError(f"evidence is one word, a commit, a link or a path: {piece!r}")
    if record.checkpoint is not None and record.checkpoint.scope not in CHECKPOINT_SCOPES:
        raise RecordError(f"bad checkpoint scope {record.checkpoint.scope!r}")


def to_line(record):
    data = {
        "v": EVIDENCE_VERSION if record.evidence else 1,
        "id": record.id,
        "op": record.op,
        "at": format_time(record.at),
        "by": record.by,
        "session": record.session,
        "kind": record.kind,
    }
    if record.text:
        data["text"] = record.text
    if record.items:
        data["items"] = list(record.items)
    if record.ref:
        data["ref"] = record.ref
    if record.evidence:
        data["ev"] = list(record.evidence)
    if record.checkpoint is not None:
        data["cp"] = {name: getattr(record.checkpoint, name) for name in sorted(_CHECKPOINT_FIELDS)}
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"


def _string(data, name, default=None):
    value = data.get(name, default)
    if not isinstance(value, str):
        raise RecordError(f"field {name!r} is not a string")
    return value


def from_line(line):
    try:
        data = strict_json.loads(line)
    except strict_json.JsonError as error:
        raise RecordError(str(error)) from None
    if not isinstance(data, dict):
        raise RecordError("record is not an object")
    version = data.get("v")
    if not isinstance(version, int) or isinstance(version, bool):
        raise RecordError("record has no schema version")
    if version < 1:
        raise RecordError(f"record has an invalid schema version {version}")
    if version > SCHEMA_VERSION:
        raise RecordError(f"record was written by a newer version (schema {version})")
    unknown = set(data) - _FIELDS
    if unknown:
        raise RecordError(f"unknown fields {sorted(unknown)}")
    items = data.get("items", [])
    if not isinstance(items, list) or not all(isinstance(item, str) for item in items):
        raise RecordError("field 'items' is not a list of strings")
    checkpoint = None
    if "cp" in data:
        raw = data["cp"]
        if not isinstance(raw, dict) or set(raw) != _CHECKPOINT_FIELDS:
            raise RecordError("field 'cp' is not a checkpoint")
        checkpoint = Checkpoint(**{name: _string(raw, name) for name in _CHECKPOINT_FIELDS})
    evidence = data.get("ev", [])
    if not isinstance(evidence, list) or not all(isinstance(piece, str) for piece in evidence) or \
            ("ev" in data and not evidence):
        raise RecordError("field 'ev' is not a list of strings")
    if evidence and version < EVIDENCE_VERSION:
        raise RecordError(f"field 'ev' needs schema {EVIDENCE_VERSION}")
    record = Record(
        id=_string(data, "id"),
        op=_string(data, "op"),
        at=parse_time(data.get("at")),
        by=_string(data, "by"),
        session=_string(data, "session"),
        kind=_string(data, "kind"),
        text=_string(data, "text", ""),
        items=tuple(items),
        ref=_string(data, "ref", ""),
        checkpoint=checkpoint,
        evidence=tuple(evidence),
    )
    validate(record)
    return record


@dataclass(frozen=True)
class Journal:
    records: tuple
    incomplete_tail: bool


def parse_journal(text):
    """Parse a whole journal. A broken last line without a line break is an interrupted write."""
    records = []
    lines = text.split("\n")
    tail = lines.pop()
    for number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            records.append(from_line(line))
        except RecordError as error:
            raise RecordError(f"journal line {number}: {error}") from None
    incomplete = False
    if tail.strip():
        try:
            records.append(from_line(tail))
        except RecordError:
            incomplete = True
    ids = [record.id for record in records]
    if len(ids) != len(set(ids)):
        raise RecordError("journal has a duplicate record id")
    return Journal(tuple(records), incomplete)
