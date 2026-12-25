"""The brain folder on disk and the one write path that keeps its files consistent.

Layout: <brain>/index.json and its lock, and one folder per project holding journal.jsonl (the only
source of truth), STATUS.md and history.md (rendered from it), checkpoint.json (the file states behind
the last checkpoint, used only to name what changed), lease.json (which tool session is working on it)
with lease-history.jsonl, and a lock file. Every change to a
project happens under its lock: repair an interrupted journal tail, read the user's edits from the
note, append records, then replace the rendered files.
"""

import json
import os
import re
import secrets
import stat
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from .checkpoint import fingerprint, is_link, link_target
from .edits import UserEditError, user_edits
from .index import INDEX_FILE, Project, ProjectIndexError, check_name, dump_index, find_by_name, parse_index, touch
from .locks import hold
from .name import HOME_DIR_NAME, HOME_ENV
from . import lease as leases
from . import secret_scan
from . import strict_json
from .records import USER, RecordError, from_line, parse_journal, to_line
from .render import render

REPLACE_RETRY_SECONDS = 2.0
EDIT_ROUNDS = 3


class BrainError(Exception):
    """A failure the command line reports with its exit code."""

    code = 1


class UsageError(BrainError):
    code = 2


class SecretError(BrainError):
    code = 3


class DataError(BrainError):
    code = 4


class FileError(BrainError):
    code = 5


class LeaseError(BrainError):
    code = 6


@dataclass(frozen=True)
class Brain:
    root: Path

    @property
    def index_path(self):
        return self.root / INDEX_FILE

    @property
    def index_lock(self):
        return self.root / ".index.lock"

    def project(self, name):
        files = ProjectFiles(self.root / name)
        refuse_links(files.folder, files.journal, files.torn, files.status, files.history, files.checkpoint, files.lease,
                     files.lease_history, files.lock)
        return files


def refuse_links(*paths):
    """A tool that may write only here could plant a link and have another tool change the file it leads to."""
    for path in paths:
        if is_link(path):
            raise FileError(f"{path} is a link to {link_target(path)}; nothing was read or written. The brain holds "
                            "only its own files: find out who made the link, then remove it")


@dataclass(frozen=True)
class ProjectFiles:
    folder: Path

    @property
    def journal(self):
        return self.folder / "journal.jsonl"

    @property
    def torn(self):
        return self.folder / "journal.torn"

    @property
    def status(self):
        return self.folder / "STATUS.md"

    @property
    def history(self):
        return self.folder / "history.md"

    @property
    def checkpoint(self):
        return self.folder / "checkpoint.json"

    @property
    def lease(self):
        return self.folder / "lease.json"

    @property
    def lease_history(self):
        return self.folder / "lease-history.jsonl"

    @property
    def lock(self):
        return self.folder / ".lock"


@dataclass(frozen=True)
class WriteResult:
    record: object
    duplicate: bool
    edits: int
    repaired_tail: bool
    lease: object = None  # the lease Decision, if the write took part in one


def default_brain(environ=None):
    environ = os.environ if environ is None else environ
    configured = environ.get(HOME_ENV)
    return Brain(Path(configured) if configured else Path.home() / HOME_DIR_NAME)


def local_offset():
    return datetime.now().astimezone().tzinfo


def retry_shared(action):
    """Run action, retrying while Windows reports the file busy (being replaced or held open)."""
    deadline = time.monotonic() + REPLACE_RETRY_SECONDS
    while True:
        try:
            return action()
        except PermissionError:
            if time.monotonic() >= deadline:
                raise
            time.sleep(0.02)


def read_text(path):
    """A text file's content, or None if it does not exist."""
    try:
        return retry_shared(path.read_bytes).decode("utf-8")
    except FileNotFoundError:
        return None
    except UnicodeDecodeError as error:
        raise DataError(f"{path} is not UTF-8 text ({error.reason})") from None
    except OSError as error:
        raise FileError(f"could not read {path}: {error.strerror or error}") from None


def _temporary(path):
    """A name nobody can foresee, so nothing planted in the folder can stand in its place."""
    return path.with_name(f".{path.name}.{os.getpid()}.{secrets.token_hex(8)}.tmp")


def _remove(path):
    try:
        path.unlink()
    except OSError:
        pass


def _content(path):
    """A file's bytes, or None if it does not exist."""
    try:
        return retry_shared(path.read_bytes)
    except FileNotFoundError:
        return None


ANY = object()
_LEFTOVER = re.compile(r"[0-9]+(?:\.[0-9a-f]{16})?\.tmp")
_KEPT = re.compile(r"[0-9]+\.[0-9a-f]{16}\.old")


def write_atomic(path, text, expected=ANY):
    """Replace path with text in one step: a full temporary file, flushed, then a single replace.

    With expected (None for a missing file), every replace attempt first checks that path still
    holds it; if not, nothing is replaced and the result is False, so a change saved meanwhile is
    not overwritten. A second name keeps the old file until the replace is done, since a busy computer
    can take long enough over it for an editor to save in between; such a save is put back, or left
    under that name with an error if it cannot be. An editor that saves by renaming a new file into
    place in that same moment is not seen.
    """
    temporary = _temporary(path)
    kept, new = temporary.with_suffix(".old"), text.encode("utf-8")
    old = expected if expected is ANY or expected is None else expected.encode("utf-8")

    def replace():
        if old is not ANY and _content(path) != old:
            return False
        if old is not ANY:
            try:
                os.link(path, kept)
            except OSError:
                pass  # No file there yet, a disk without hard links, or linked by the attempt before.
        os.replace(temporary, path)
        return True

    def put_back():
        # Another save since then holds the newer version, so that one stays.
        if _content(path) == new:
            os.replace(kept, path)

    def settle():
        """Whether the replaced file held what was expected; if not, it is put back."""
        try:
            if _content(kept) in (old, None):
                return True
            retry_shared(put_back)
        except OSError as error:
            raise FileError(f"{path} was saved by another program while it was being written, and that version could not "
                            f"be put back ({error.strerror or error}); it is in {kept}") from None
        return False

    try:
        with open(temporary, "xb") as handle:
            if os.name != "nt" and os.path.exists(path):
                os.fchmod(handle.fileno(), stat.S_IMODE(os.stat(path).st_mode))
            handle.write(new)
            handle.flush()
            os.fsync(handle.fileno())
        replaced = retry_shared(replace)
    except OSError as error:
        replaced = error
    if replaced is True and old is not ANY:
        replaced = settle()
    if replaced is not True:
        _remove(temporary)
    if old is not ANY:
        _remove(kept)
    if isinstance(replaced, OSError):
        raise FileError(f"could not write {path}: {replaced.strerror or replaced}") from None
    return replaced


def append_lines(path, lines):
    data = "".join(lines).encode("utf-8")
    if os.path.islink(path):
        raise FileError(f"could not append to {path}: it is a link, and the text would land in another file")
    try:
        with open(path, "ab") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
    except OSError as error:
        raise FileError(f"could not append to {path}: {error.strerror or error}") from None


@dataclass(frozen=True)
class JournalState:
    records: list
    complete: int
    tail: bytes
    tail_is_record: bool


def load_journal(files):
    """Read the journal without changing it.

    Everything up to the last line break must parse, or DataError. What follows it is an
    interrupted write: either a whole record that only lacks its line break, or a torn line.
    """
    try:
        data = retry_shared(files.journal.read_bytes)
    except FileNotFoundError:
        return JournalState([], 0, b"", False)
    except OSError as error:
        raise FileError(f"could not read {files.journal}: {error.strerror or error}") from None
    complete = data.rfind(b"\n") + 1
    body, tail = data[:complete], data[complete:]
    try:
        records = list(parse_journal(body.decode("utf-8")).records)
    except UnicodeDecodeError as error:
        raise DataError(f"{files.journal} is not UTF-8 text ({error.reason})") from None
    except RecordError as error:
        raise DataError(f"{files.journal}: {error}") from None
    tail_is_record = False
    if tail:
        try:
            record = from_line(tail.decode("utf-8"))
            tail_is_record = all(r.id != record.id for r in records)
        except (UnicodeDecodeError, RecordError):
            pass
        if tail_is_record:
            records.append(record)
    return JournalState(records, complete, tail, tail_is_record)


def repair_tail(files, state):
    """Finish an interrupted last line. Returns True if a torn line was moved to journal.torn.

    A whole record gets its line break; anything else is appended to journal.torn and cut from the
    journal, so a new record never joins a broken one.
    """
    if not state.tail:
        return False
    if state.tail_is_record:
        append_lines(files.journal, ["\n"])
        return False
    append_lines(files.torn, [state.tail.decode("utf-8", "backslashreplace") + "\n"])
    try:
        os.truncate(files.journal, state.complete)
    except OSError as error:
        raise FileError(f"could not repair {files.journal}: {error.strerror or error}") from None
    return True


def read_records(files):
    return load_journal(files).records


def remove_kept(files, name, records, tz, now):
    """Remove the old versions of STATUS.md a killed write left, except one holding an edit nobody imported."""
    for kept in files.folder.glob(f".{files.status.name}.*.old"):
        if _KEPT.fullmatch(kept.name[len(files.status.name) + 2 :]) and not is_link(kept):
            try:
                unsaved = user_edits(name, records, read_text(kept), tz, now=now)
            except (BrainError, UserEditError, secret_scan.SecretFound):
                continue
            if not unsaved:
                _remove(kept)


def remove_leftovers(*paths):
    """Remove the temporary files a killed write of these paths left. Called under their lock."""
    for path in paths:
        for leftover in path.parent.glob(f".{path.name}.*.tmp"):
            if _LEFTOVER.fullmatch(leftover.name[len(path.name) + 2 :]):
                try:
                    leftover.unlink()
                except OSError:
                    pass


def check_secrets(values):
    """Refuse secret-like text in (field, value) pairs before anything is written; the message is masked."""
    try:
        secret_scan.refuse(values)
    except secret_scan.SecretFound as error:
        raise SecretError(str(error)) from None


def record_values(record):
    """The stored text of a record as (field, value) pairs, for the secret check."""
    field = "a line added to STATUS.md" if record.by == USER else f"note {record.kind.replace('_', ' ')}"
    values = [(field, record.text), ("tool name", record.by), ("session id", record.session),
              ("operation id", record.op)]
    values += [("Next item", item) for item in record.items]
    values += [("evidence", piece) for piece in record.evidence]
    if record.checkpoint is not None:
        values += [(f"checkpoint {name}", value) for name, value in vars(record.checkpoint).items()
                   if isinstance(value, str)]
    return values


def _same_submission(a, b):
    return (a.by, a.session, a.kind, a.text, a.items, a.ref, a.evidence) == \
        (b.by, b.session, b.kind, b.text, b.items, b.ref, b.evidence)


def _checkpoint_text(record, snapshot):
    data = {"v": 1, "record": record.id, "reason": snapshot.kept_reason, "entries": dict(sorted(snapshot.entries.items()))}
    return json.dumps(data, separators=(",", ":")) + chr(10)


def load_checkpoint_entries(files, record):
    """(entries, reason, problem) kept for record's checkpoint, checked against its fingerprint.

    entries is None when they cannot be used; problem is then (exit code, sentence) for check.
    """
    rewrite = "the next note rewrites it"
    try:
        text = read_text(files.checkpoint)
    except BrainError as error:
        return None, "", (4 if isinstance(error, DataError) else 1, f"checkpoint.json cannot be read ({error}); {rewrite}")
    if text is None:
        return None, "", (1, f"checkpoint.json is missing; {rewrite}")
    try:
        data = strict_json.loads(text)
    except strict_json.JsonError as error:
        return None, "", (4, f"checkpoint.json is not valid ({error}); {rewrite}")
    entries = data.get("entries") if isinstance(data, dict) else None
    reason = data.get("reason", "") if isinstance(data, dict) else None
    if not isinstance(entries, dict) or not all(isinstance(v, str) for v in entries.values()) or \
            not isinstance(reason, str):
        return None, "", (4, f"checkpoint.json is not valid (wrong fields); {rewrite}")
    if data.get("record") != record.id:
        return None, "", (1, f"checkpoint.json belongs to another note; {rewrite}")
    known = record.checkpoint
    if known.scope != "unknown" and fingerprint(known.scope, known.head, known.branch, entries) != known.fingerprint:
        return None, "", (1, f"checkpoint.json does not match the last checkpoint in the journal; {rewrite}")
    return entries, reason, None


def read_lease(files):
    """The project's lease, or None; DataError if lease.json is not one, which is kept as evidence."""
    text = read_text(files.lease)
    if text is None:
        return None
    try:
        return leases.parse(text)
    except leases.LeaseFileError as error:
        raise DataError(f"{files.lease} is not a valid lease ({error}); find out which tool is working on the project, "
                        "then move the file aside") from None


def _decide_lease(files, step):
    current = read_lease(files)
    try:
        return current, step(current)
    except leases.Conflict as error:
        raise LeaseError(str(error)) from None


def _save_lease(files, current, decision, now):
    """Log the change, then make it: a failed log leaves the lease as it was."""
    if decision.event:
        append_lines(files.lease_history, [leases.log_line(decision.event, decision.lease, now, current)])
    write_atomic(files.lease, leases.dump(decision.lease))


def _checkpoint_left_unsaved(files, records, record, snapshot):
    """Whether record, retried, is the latest note with a checkpoint, the folder still matches it, and
    checkpoint.json does not hold it: a note stopped before its checkpoint was saved."""
    if snapshot is None or snapshot.checkpoint is None or record.checkpoint is None:
        return False
    if snapshot.checkpoint.fingerprint != record.checkpoint.fingerprint:
        return False
    if next((r for r in reversed(records) if r.checkpoint is not None), None) is not record:
        return False
    return load_checkpoint_entries(files, record)[2] is not None


def _final_checkpoint_saved(files, record, retry_snapshot):
    """FileError unless checkpoint.json holds record's file states; a retry, whose folder matches, restores them."""
    if record.checkpoint is None:
        return
    problem = load_checkpoint_entries(files, record)[2]
    if problem is not None and retry_snapshot is not None:
        write_atomic(files.checkpoint, _checkpoint_text(record, retry_snapshot))
        problem = load_checkpoint_entries(files, record)[2]
    if problem is not None:
        raise FileError(f"the wrap up {record.id} is noted but its checkpoint is not saved ({problem[1]}); the lease "
                        "is kept. Run wrap again with new text")


def update_lease(brain, project_name, step, now):
    """Apply step(current lease) -> Decision under the project lock and save the result; nothing else is touched."""
    files = brain.project(project_name)
    files.folder.mkdir(parents=True, exist_ok=True)
    with hold(files.lock):
        remove_leftovers(files.lease)
        current, decision = _decide_lease(files, step)
        _save_lease(files, current, decision, now)
    return decision


def write(brain, project_name, record=None, now=None, tz=None, snapshot=None, lease_step=None, lease_now=None):
    """Bring a project's files up to date and append record, if given, exactly once.

    The user's edits to STATUS.md are imported first. A record whose operation id is already in the
    journal returns the existing record if it is the same submission and is refused otherwise. If
    the note changes before it is replaced, the round's append is cut from the journal again (this
    write still holds the lock, so nothing else was written after it) and the round starts over from
    the note as it is now; the last round's append stays. snapshot: the file states behind record's
    checkpoint, kept in checkpoint.json. lease_step: as in update_lease, decided before anything is written
    and saved only after everything else was, so a failed write keeps the lease as it was.
    """
    files = brain.project(project_name)
    tz = tz or local_offset()
    if record is not None:
        check_secrets(record_values(record))
    files.folder.mkdir(parents=True, exist_ok=True)
    with hold(files.lock):
        state = load_journal(files)
        remove_leftovers(files.status, files.history, files.checkpoint, files.lease)
        current, decision = _decide_lease(files, lease_step) if lease_step is not None else (None, None)
        repaired = repair_tail(files, state)
        records = state.records
        remove_kept(files, project_name, records, tz, now)
        result, duplicate, imported = record, False, 0
        if record is not None:
            existing = next((r for r in records if r.op == record.op), None)
            if existing is not None:
                if not _same_submission(existing, record):
                    raise UsageError(f"operation {record.op} was already used for a different note")
                result, duplicate, record = existing, True, None
        releasing = decision is not None and decision.lease.released
        if duplicate and next((r.id for r in reversed(records) if r.by != USER), None) != result.id:
            what = "wrap up" if releasing else "note"
            kept = "; the lease is kept" if releasing else ""
            raise UsageError(f"this {what} repeats {result.id}, which later notes followed{kept}. Reword it or pass a "
                             "new --op")
        if releasing and duplicate and snapshot is not None and snapshot.checkpoint is not None and \
                result.checkpoint is not None and snapshot.checkpoint.fingerprint != result.checkpoint.fingerprint:
            raise UsageError(f"this wrap up repeats {result.id}, but the folder changed since; the lease is kept. Reword "
                             "it or pass a new --op")
        for round_number in range(1, EDIT_ROUNDS + 1):
            before = read_text(files.status)
            try:
                edits = user_edits(project_name, records, before, tz, now=now)
            except UserEditError as error:
                raise DataError(f"{files.status}: {error}") from None
            except secret_scan.SecretFound as error:
                raise SecretError(f"{files.status}: {error}") from None
            check_secrets(value for edit in edits for value in record_values(edit))
            new = edits + ([record] if record is not None else [])
            rendered = render(project_name, records + new, tz)
            size = files.journal.stat().st_size if files.journal.exists() else 0
            if new:
                append_lines(files.journal, [to_line(r) for r in new])
            write_atomic(files.history, rendered.history)
            if write_atomic(files.status, rendered.status, expected=before):
                imported = len(edits)
                break
            if round_number == EDIT_ROUNDS:
                raise FileError(f"{files.status} kept changing while it was being written; everything is saved in "
                                "the journal and the note is brought up to date by the next write")
            if new:
                try:
                    os.truncate(files.journal, size)
                except OSError as error:
                    raise FileError(f"could not write {files.journal}: {error.strerror or error}") from None
        if record is not None and snapshot is not None and record.checkpoint is not None:
            write_atomic(files.checkpoint, _checkpoint_text(record, snapshot))
        elif duplicate and not releasing and _checkpoint_left_unsaved(files, records, result, snapshot):
            write_atomic(files.checkpoint, _checkpoint_text(result, snapshot))
        if releasing:
            _final_checkpoint_saved(files, result, snapshot if duplicate else None)
        if decision is not None:
            _save_lease(files, current, decision, lease_now)
    return WriteResult(result, duplicate, imported, repaired, decision)


def load_index(brain):
    refuse_links(brain.index_path, brain.index_lock)
    text = read_text(brain.index_path)
    if text is None:
        return {}
    try:
        return parse_index(text)
    except ProjectIndexError as error:
        raise DataError(f"{brain.index_path}: {error}") from None


def save_index(brain, projects):
    """Replace the index. Called under the index lock."""
    remove_leftovers(brain.index_path)
    write_atomic(brain.index_path, dump_index(projects))


def record_touch(brain, project_id, moment, by):
    refuse_links(brain.index_lock)
    with hold(brain.index_lock):
        projects = load_index(brain)
        if project_id in projects:
            save_index(brain, touch(projects, project_id, moment, by))


def canonical(path):
    """A path in the form used to compare checkouts: absolute, links resolved, case folded where the OS ignores case."""
    return os.path.normcase(os.path.realpath(path))


def _contains(folder, path):
    folder, path = canonical(folder), canonical(path)
    return path == folder or path.startswith(folder.rstrip(os.sep) + os.sep)


def _claim_folder(folder, name):
    """Create a new project's folder; an existing one is used only if it is an empty folder."""
    try:
        folder.mkdir()
        return
    except FileExistsError:
        if folder.is_dir() and not any(folder.iterdir()):
            return
        problem = "a file or folder with that name is already in the brain folder"
    except OSError as error:
        problem = error.strerror or str(error)
    raise UsageError(f"cannot use {name!r} as a project name ({problem}); pass another --name")


def _disk_is_there(path):
    """Whether the disk of a missing folder is connected; one that can be taken out may only be away."""
    if os.name == "nt":
        return os.path.isdir(os.path.splitdrive(path)[0] + os.sep)
    return not path.startswith(("/Volumes/", "/media/", "/mnt/", "/run/media/"))


def register(brain, path, name=None, check=None):
    """Add a checkout to the index and return (project, created).

    A path already registered returns its project. An explicit name of an existing project adds the
    path to it (another checkout of the same work); a default name taken by another project is refused.
    check(project name), when given, runs under the index lock before an existing project's entry
    changes, so a refusal there leaves the index as it was.
    """
    path = os.path.realpath(path)
    if not os.path.isdir(path):
        raise UsageError(f"{path} is not a folder")
    if _contains(brain.root, path):
        raise UsageError(f"{path} is the notes folder or inside it; a project folder must be outside {brain.root}")
    try:
        chosen = check_name(name if name is not None else os.path.basename(path.rstrip(os.sep)) or path)
    except ProjectIndexError as error:
        raise UsageError(f"{error}; pass --name") from None
    check_secrets([("project name", chosen), ("checkout path", path)])
    brain.root.mkdir(mode=0o700, parents=True, exist_ok=True)
    refuse_links(brain.index_lock)
    with hold(brain.index_lock):
        projects = load_index(brain)
        for project in projects.values():
            if any(canonical(known) == canonical(path) for known in project.paths):
                if name is not None and find_by_name({project.id: project}, chosen) is None:
                    raise UsageError(f"this folder already belongs to the project {project.name!r}")
                return project, False
        existing = find_by_name(projects, chosen)
        if existing is not None and name is None:
            raise UsageError(f"a project named {existing.name!r} already exists; pass --name to add this "
                             f"folder to it or to choose another name")
        if existing is not None:
            if check is not None:
                check(existing.name)
            # A project that moved leaves its old place, or a new project there would write into these notes.
            stay = tuple(known for known in existing.paths if on_network(known) or os.path.isdir(known) or not _disk_is_there(known))
            project = Project(existing.id, existing.name, stay + (path,), existing.last, existing.by)
        else:
            project = Project(secrets.token_hex(6), chosen, (path,))
            _claim_folder(brain.project(chosen).folder, chosen)
        projects = {**projects, project.id: project}
        save_index(brain, projects)
        return project, existing is None


def on_network(path):
    return path.replace("\\", "/").startswith("//")


def project_for_folder(projects, cwd):
    """(project, checkout) whose checkout holds cwd, the deepest match, or (None, None)."""
    # A folder on this computer is in no network share, so none is contacted to find out.
    local = not on_network(canonical(cwd))
    matches = [(len(canonical(path)), project, path) for project in projects.values()
               for path in project.paths if not (local and on_network(path)) and _contains(path, cwd)]
    if not matches:
        return None, None
    deepest = max(length for length, _, _ in matches)
    found = {project.id: (project, path) for length, project, path in matches if length == deepest}
    if len(found) > 1:
        names = ", ".join(sorted(project.name for project, _ in found.values()))
        raise UsageError(f"this folder belongs to more than one project ({names}); pass --project")
    return next(iter(found.values()))


def held_checkout(project, cwd):
    """The checkout of project holding cwd (the deepest), or None."""
    held = [path for path in project.paths if _contains(path, cwd)]
    return max(held, key=lambda path: len(canonical(path))) if held else None


def checkout_for(project, cwd):
    """The checkout of project holding cwd, else its only checkout, else None."""
    held = held_checkout(project, cwd)
    if held is not None:
        return held
    return project.paths[0] if len(project.paths) == 1 else None


def select_project(brain, name=None, cwd=None):
    """The project named, else the one whose checkout holds cwd (the deepest match)."""
    projects = load_index(brain)
    if name is not None:
        project = find_by_name(projects, name)
        if project is None:
            raise UsageError(f"no project named {name!r}")
        return project
    project, _ = project_for_folder(projects, cwd or os.getcwd())
    if project is None:
        raise UsageError("this folder is not part of a project; run init here or pass --project")
    return project
