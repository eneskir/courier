"""Leases: which tool session is working on a project, so a second session sees it before changing anything.

A lease is advisory: it never blocks reading. It lives in lease.json in the project folder and changes
only under the project lock, in the same step as the note that renews or releases it. It expires
EXPIRY after its last renewal but stays on disk, so the next session learns who held it.
"""

import json
import re
import secrets
from dataclasses import dataclass, replace
from datetime import timedelta

from . import strict_json
from .name import COMMAND
from .records import RecordError, check_writer, format_time, parse_time

EXPIRY = timedelta(minutes=30)
CLOCK_SLACK = timedelta(minutes=5)
LEASE_VERSION = 1
_GENERATION = re.compile(r"[0-9a-f]{12}")
_FIELDS = {"v", "tool", "session", "generation", "acquired", "renewed", "released"}
UNSET = object()


class LeaseFileError(ValueError):
    """lease.json cannot be read as a lease."""


@dataclass(frozen=True)
class Lease:
    tool: str
    session: str
    generation: str
    acquired: object  # datetime, UTC
    renewed: object  # datetime, UTC
    released: bool = False

    def state(self, now):
        """released, future (renewed after now: a clock is wrong), expired or active."""
        if self.released:
            return "released"
        if self.renewed - now > CLOCK_SLACK:
            return "future"
        return "expired" if now - self.renewed >= EXPIRY else "active"

    def owned_by(self, tool, session):
        return (self.tool, self.session) == (tool, session)


@dataclass(frozen=True)
class Decision:
    lease: Lease
    event: str  # "", "take", "take-released", "take-expired", "takeover" or "release"
    notice: str = ""  # one line for the user, if any


class Conflict(Exception):
    """Another session holds the lease; the message is the one line to print."""


def parse(text):
    try:
        data = strict_json.loads(text)
    except strict_json.JsonError as error:
        raise LeaseFileError(str(error)) from None
    if not isinstance(data, dict) or set(data) != _FIELDS or data["v"] != LEASE_VERSION:
        raise LeaseFileError("wrong fields or version")
    if not all(isinstance(data[name], str) for name in ("tool", "session", "generation")) or \
            not isinstance(data["released"], bool) or not _GENERATION.fullmatch(data["generation"]):
        raise LeaseFileError("wrong field types or generation")
    try:
        check_writer(data["tool"], data["session"])
        if not data["session"]:
            raise RecordError("empty session id")
        acquired, renewed = parse_time(data["acquired"]), parse_time(data["renewed"])
    except RecordError as error:
        raise LeaseFileError(str(error)) from None
    return Lease(data["tool"], data["session"], data["generation"], acquired, renewed, data["released"])


def dump(lease):
    data = {"v": LEASE_VERSION, "tool": lease.tool, "session": lease.session, "generation": lease.generation,
            "acquired": format_time(lease.acquired), "renewed": format_time(lease.renewed), "released": lease.released}
    return json.dumps(data, sort_keys=True) + "\n"


def log_line(event, lease, now, previous=None):
    data = {"at": format_time(now), "event": event, "tool": lease.tool, "session": lease.session,
            "generation": lease.generation}
    if previous is not None:
        data["from"] = {"tool": previous.tool, "session": previous.session, "generation": previous.generation}
    return json.dumps(data, sort_keys=True) + "\n"


def minutes_ago(moment, now):
    seconds = (now - moment).total_seconds()
    if -CLOCK_SLACK.total_seconds() < seconds < 0:
        seconds = 0
    minutes = int(seconds / 60)
    return f"{minutes} min ago" if minutes >= 0 else f"{-minutes} min in the future"


def _new(tool, session, now):
    return Lease(tool, session, secrets.token_hex(6), now, now)


def _renewal(current, now):
    """The owner's lease renewed now; a clock that went back never shortens it."""
    if now >= current.renewed:
        return Decision(replace(current, renewed=now), "")
    notice = ""
    if current.renewed - now > CLOCK_SLACK:
        notice = (f"this lease was last renewed {minutes_ago(current.renewed, now)}; a clock is wrong, so it is kept "
                  "until then")
    return Decision(current, "", notice)


def generation(lease):
    return lease.generation if lease is not None else None


def conflict_line(lease, project, now):
    when = f"last active {minutes_ago(lease.renewed, now)}"
    if lease.state(now) == "future":
        when += ", so a clock is wrong"
    return (f"{lease.tool} is active on {project} ({when}); ask the user, unless they already said to take over. To take over: {COMMAND} start --take "
            f"--from {lease.generation}")


def _unchanged(current, expected, tool, session, project, now):
    """Conflict if another session changed the lease after this command read it as expected, or after it began.

    now is when the command began: another session's released lease taken later was taken while it ran (or a
    clock is wrong); a lease still held is refused by the caller.
    """
    if current is not None and current.owned_by(tool, session):
        return
    if current is not None and current.released and current.acquired > now:
        raise Conflict(f"the lease of {project} was taken by {current.tool} after this command began (or a clock is "
                       "wrong); nothing was written")
    if expected is UNSET or generation(current) == expected:
        return
    who = f"{current.tool} took it" if current is not None else "it was removed"
    raise Conflict(f"the lease of {project} changed while this command ran ({who}); nothing was written")


def acquire(current, tool, session, project, now, take_from=None, expected=UNSET):
    """The lease for tool and session now, or Conflict while another session holds it.

    expected: the generation this command read when it began; any other session's change since is a Conflict.
    """
    _unchanged(current, expected, tool, session, project, now)
    if take_from is not None and current is not None and current.generation == take_from and \
            current.state(now) == "released":
        take_from = None
    if take_from is not None:
        if current is None or current.generation != take_from:
            held = f"generation {current.generation} by {current.tool}" if current else "no lease"
            raise Conflict(f"the lease of {project} changed (now {held}); nothing was taken")
        if current.owned_by(tool, session) and current.state(now) != "released":
            return _renewal(current, now)
        return Decision(_new(tool, session, now), "takeover",
                        f"took over {project} from {current.tool} (last active {minutes_ago(current.renewed, now)})")
    if current is None or (current.owned_by(tool, session) and current.state(now) == "released"):
        return Decision(_new(tool, session, now), "take")
    if current.state(now) == "released":
        return Decision(_new(tool, session, now), "take-released",
                        f"{current.tool} worked on {project} and wrapped up "
                        f"{minutes_ago(current.renewed, now)}; read {COMMAND} status before continuing")
    if current.owned_by(tool, session):
        return _renewal(current, now)
    if current.state(now) == "expired":
        return Decision(_new(tool, session, now), "take-expired",
                        f"the lease of {current.tool} expired (last active {minutes_ago(current.renewed, now)}); "
                        "it may still be working")
    raise Conflict(conflict_line(current, project, now))


def release(current, tool, session, project, now, expected=UNSET):
    """The released lease, or Conflict if another session holds it."""
    _unchanged(current, expected, tool, session, project, now)
    if current is not None and not current.owned_by(tool, session) and current.state(now) in ("active", "future"):
        raise Conflict(conflict_line(current, project, now))
    notice = ""
    if current is not None and not current.owned_by(tool, session) and current.state(now) == "expired":
        notice = (f"the lease of {current.tool} had expired (last active {minutes_ago(current.renewed, now)}); it may "
                  "still be working")
    base = current if current is not None and current.owned_by(tool, session) else _new(tool, session, now)
    return Decision(replace(base, renewed=now, released=True), "release", notice)


def describe(lease, me, last_note_at, now):
    """One line about a lease for status, or "" when there is nothing to say (none, released, or the caller's own)."""
    if lease is None:
        return ""
    state = lease.state(now)
    mine = me is not None and lease.owned_by(*me)
    if state == "released" or (mine and state == "active"):
        return ""
    if mine and state == "future":
        return (f"lease: yours was renewed {minutes_ago(lease.renewed, now)}; a clock is wrong, so it is kept until "
                "then")
    if mine and state == "expired":
        return (f"lease: yours expired (last active {minutes_ago(lease.renewed, now)}); the next note renews it unless "
                "another session takes it first")
    who = f"lease: {lease.tool} session {lease.session[:12]}"
    if state == "future":
        return f"{who} was renewed {minutes_ago(lease.renewed, now)}; a clock is wrong"
    if state == "expired":
        line = f"{who} expired (last active {minutes_ago(lease.renewed, now)}); it may still be working"
    else:
        line = f"{who} is active (last active {minutes_ago(lease.renewed, now)})"
    if last_note_at is None or lease.acquired > last_note_at:
        line += f"; it was taken {minutes_ago(lease.acquired, now)} and nothing was noted since"
    return line
