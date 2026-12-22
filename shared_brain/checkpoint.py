"""Checkpoints: what a checkout looked like when a note was written, and what changed after it.

A git checkout is described by HEAD, its branch and every file that differs from HEAD (staged content
and working copy content); any other folder by a bounded listing of its files' sizes and modification
times (reading every file costs seconds per few thousand files). Files are keyed by a digest of their
path, so no file name is stored. Credential files are left out: git is told to skip them, so neither
git nor this module ever reads them. Git never looks into submodules either (their own settings could
hide changes or run filters on their files); submodules are listed by size and time here. Git is only
read: no command here may write the index or take a lock. A project may come from someone else, so
neither a program in its folder nor a command its git settings name is ever run. No filter runs at all,
not even the user's own: one such as Git LFS takes further commands from the project's settings.
"""

import fnmatch
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
from dataclasses import dataclass

from .records import Checkpoint

LISTING_MAX_FILES = 5000
CONTENT_MAX_BYTES = 4 << 20
READ_BUDGET_BYTES = 64 << 20
GIT_TIMEOUT_SECONDS = 60
NAMES_SHOWN = 5
NAME_SHOWN_MAX = 80

CREDENTIAL_GLOBS = (
    ".env", ".env.*", "*.pem", "*.key", "*.p12", "*.pfx", "*.jks", "*.keystore", "*.kdbx", "*.ppk",
    "id_rsa", "id_dsa", "id_ecdsa", "id_ed25519", "id_ecdsa_sk", "id_ed25519_sk",
    ".npmrc", ".pypirc", ".netrc", "_netrc", ".git-credentials", ".dev.vars", "key.properties",
    "credentials", "credentials.json", ".credentials", ".credentials.json",
    "*service?account*.json", "*serviceaccount*.json",
)
# Every git command that looks at files gets these pathspecs: the folder, minus credential files.
PATHSPECS = (":(literal).",) + tuple(f":(exclude,glob,icase)**/{pattern}" for pattern in CREDENTIAL_GLOBS)
_CONTROL = re.compile("[\\x00-\\x1f\\x7f\\x85\\u2028\\u2029]")
_NOT_A_REPOSITORY = "not a git repository"
_FILTERS = r"^filter\..*\.(clean|smudge|process|required)$"
_IGNORE_FILE = "core.excludesfile"
_HEAD = re.compile(r"[0-9a-f]{40,64}")
# The settings that belong to the user, not to the project folder.
_OWN_SCOPES = ("system", "global")


@dataclass(frozen=True)
class Snapshot:
    checkpoint: Checkpoint
    entries: dict  # path key -> digest of the file's state
    names: dict  # path key -> path, for display only; never stored
    reason: str = ""  # why the scope is unknown, for display
    kept_reason: str = ""  # the same without file names or git's words, for storing


@dataclass(frozen=True)
class Freshness:
    verdict: str  # "fresh", "stale" or "unknown"
    reasons: tuple
    commits: int = 0
    changed: tuple = ()  # display-safe names of changed files, at most NAMES_SHOWN
    changed_count: int = 0


class _Unknown(Exception):
    """The folder cannot be described. The message may name files; kept never does."""

    def __init__(self, message, kept=None):
        super().__init__(message)
        self.kept = kept or message


def unknown(checkout, reason, kept=None):
    return Snapshot(Checkpoint(checkout, "", "", "", "unknown"), {}, {}, reason, kept or reason)


def path_key(path):
    return hashlib.sha256(os.fsencode(path)).hexdigest()[:16]


def one_line(text):
    return _CONTROL.sub("?", text)


def shown(name):
    """A file name safe to print on one line."""
    name = one_line(name)
    return name if len(name) <= NAME_SHOWN_MAX else name[: NAME_SHOWN_MAX - 3] + "..."


def is_credential_file(path):
    name = path.rsplit("/", 1)[-1].casefold()
    return any(fnmatch.fnmatchcase(name, pattern) for pattern in CREDENTIAL_GLOBS)


def _unreadable(relative, error):
    reason = error.strerror or type(error).__name__
    return _Unknown(f"cannot read {shown(relative)} ({reason})", f"cannot read a file in the folder ({reason})")


def _is_link(entry):
    """A symbolic link, or on Windows any reparse point such as a junction, which must not be descended into."""
    if entry.is_symlink():
        return True
    attributes = getattr(entry.stat(follow_symlinks=False), "st_file_attributes", 0)
    return bool(attributes & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0))


def is_link(path):
    """A symbolic link, or on Windows a junction."""
    try:
        info = os.lstat(path)
    except OSError:
        return False
    return stat.S_ISLNK(info.st_mode) or \
        (os.name == "nt" and info.st_reparse_tag == stat.IO_REPARSE_TAG_MOUNT_POINT)


def link_target(path):
    """Where a link says it leads, without going there: it may name a network share."""
    try:
        return os.path.normpath(os.path.join(os.path.dirname(path), os.readlink(path)))
    except OSError:
        return "another place"


def _link_state(path):
    return "l:" + hashlib.sha256(os.fsencode(os.readlink(path))).hexdigest()[:32]


def stays_inside(root, relative):
    """Whether relative names something in root without passing through a symbolic link on the way."""
    parts = relative.replace(os.sep, "/").rstrip("/").split("/")
    if any(part in ("", ".", "..") or (os.name == "nt" and ":" in part) for part in parts):
        return False
    folder = root
    for part in parts[:-1]:
        folder = os.path.join(folder, part)
        if os.path.islink(folder):
            return False
    return True


class _Walker:
    """Lists files under folders by size and time, counting every file against LISTING_MAX_FILES."""

    def __init__(self, skip):
        self.skip, self.count = skip, 0

    def counted(self, too_many):
        """Count one more file; raise with too_many past the limit."""
        self.count += 1
        if self.count > LISTING_MAX_FILES:
            raise _Unknown(too_many)

    def files(self, root, label):
        """(path relative to root, state) for every file under root; links are not followed."""
        prefix, folders = len(os.path.join(root, "")), [root]
        while folders:
            folder = folders.pop()
            try:
                with os.scandir(folder) as found:
                    children = sorted(found, key=lambda entry: entry.name)
            except OSError as error:
                raise _unreadable(label + folder[prefix:].replace(os.sep, "/"), error) from None
            for child in children:
                relative = child.path[prefix:].replace(os.sep, "/")
                try:
                    if child.is_dir(follow_symlinks=False) and not _is_link(child):
                        if not self.skip(child.path):
                            folders.append(child.path)
                        continue
                    self.counted(f"the folder has more than {LISTING_MAX_FILES} files, too many to check")
                    info = child.stat(follow_symlinks=False)
                    state = _link_state(child.path) if _is_link(child) else f"s:{info.st_size}:{info.st_mtime_ns}"
                except OSError as error:
                    raise _unreadable(label + relative, error) from None
                yield relative, state


class _Reader:
    """Digests the state of files git reports, reading at most READ_BUDGET_BYTES of content in all."""

    def __init__(self, walker):
        self.walker, self.budget = walker, READ_BUDGET_BYTES

    def state(self, full, relative):
        try:
            info = os.lstat(full)
        except FileNotFoundError:
            return "-"
        except OSError as error:
            raise _unreadable(relative, error) from None
        if stat.S_ISLNK(info.st_mode):
            return _link_state(full)
        if stat.S_ISDIR(info.st_mode):
            # An untracked folder git does not look into (a nested repository) or a submodule.
            listing = sorted(self.walker.files(full, relative.rstrip("/") + "/"))
            return "d:" + hashlib.sha256(json.dumps(listing).encode("utf-8", "surrogateescape")).hexdigest()[:32]
        if not stat.S_ISREG(info.st_mode):
            return f"o:{stat.S_IFMT(info.st_mode)}"  # Opening a pipe would wait for its writer.
        if is_credential_file(relative) or info.st_size > min(CONTENT_MAX_BYTES, self.budget):
            return f"s:{info.st_size}:{info.st_mtime_ns}"
        try:
            with open(full, "rb") as handle:
                data = handle.read(CONTENT_MAX_BYTES + 1)
        except OSError as error:
            raise _unreadable(relative, error) from None
        self.budget -= len(data)
        return "c:" + hashlib.sha256(data).hexdigest()[:32]


def fingerprint(scope, head, branch, entries):
    payload = json.dumps([scope, head, branch, sorted(entries.items())], separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _snapshot(checkout, scope, head, branch, entries, names):
    checkpoint = Checkpoint(checkout, head, branch, fingerprint(scope, head, branch, entries), scope)
    return Snapshot(checkpoint, entries, names)


def _git_environment():
    environment = {name: value for name, value in os.environ.items() if not name.upper().startswith("GIT_")}
    # The last two keep a repository with missing objects from fetching them through a command it names.
    return {**environment, "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C", "LANGUAGE": "C",
            "GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": ""}


def program(name):
    """The full path of the program on PATH. On Windows a plain name would find one in the current folder first."""
    for folder in os.environ.get("PATH", "").split(os.pathsep):
        folder = folder.strip('"')
        if os.path.isabs(folder):
            found = shutil.which(os.path.join(folder, f"{name}.exe" if os.name == "nt" else name))
            if found:
                return found
    raise FileNotFoundError(name)


def git(folder, *args, settings=()):
    """Run a read-only git command in folder; returns (exit code, stdout bytes, first stderr line)."""
    command = [program("git"), "--no-optional-locks", "-c", "core.quotePath=false", "-c", "diff.autoRefreshIndex=false",
               "-c", "core.fsmonitor=false", "-c", "core.untrackedCache=false", "-c", "safe.bareRepository=explicit",
               "-c", "core.attributesFile=", "-c", "status.showStash=false", "-c", f"core.hooksPath={os.devnull}",
               "-c", "credential.helper=", "-c", "core.askPass=", "-c", "fetch.bundleURI=",
               *(part for setting in settings for part in ("-c", setting)), "-C", folder, *args]
    try:
        result = subprocess.run(command, capture_output=True, stdin=subprocess.DEVNULL, env=_git_environment(),
                                timeout=GIT_TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        raise _Unknown(f"git did not answer within {GIT_TIMEOUT_SECONDS} seconds") from None
    lines = result.stderr.decode("utf-8", "replace").strip().splitlines()
    return result.returncode, result.stdout, lines[0] if lines else ""


def has_commit(folder, commit):
    """Whether the git checkout at folder holds commit; None when git cannot tell."""
    try:
        code = git(folder, "rev-parse", "--verify", "--quiet", f"{commit}^{{commit}}")[0]
        return {0: True, 1: False}.get(code)
    except (OSError, _Unknown):
        return None


def _git_ok(folder, *args, settings=()):
    code, out, error = git(folder, *args, settings=settings)
    if code != 0:
        raise _Unknown(f"git {args[0]} failed: {shown(error) or f'exit {code}'}", f"git {args[0]} failed")
    return out


def _safe_settings(checkout):
    """Settings that switch off every filter and put the user's own ignore file in place of one the project names."""
    code, out, error = git(checkout, "config", "--includes", "--show-scope", "-z", "--get-regexp",
                           f"{_FILTERS}|^{_IGNORE_FILE}$")
    if code not in (0, 1):
        raise _Unknown(f"git config failed: {shown(error) or f'exit {code}'}", "git config failed")
    settings = {}
    parts = out.split(b"\0")
    for scope, setting in zip(parts[::2], parts[1::2]):
        name, _, value = setting.partition(b"\n")
        try:
            name = name.decode("utf-8")  # Windows would hand git another name for one that is not UTF-8.
        except UnicodeDecodeError:
            name = "="
        if "=" in name:
            raise _Unknown("its git settings hold a filter name that cannot be switched off")
        if name == _IGNORE_FILE:
            if _decode(scope) in _OWN_SCOPES:
                settings[name] = _decode(value)
            else:
                settings.setdefault(name, "")
        else:
            settings[name] = "false" if name.endswith(".required") else ""
    return [f"{name}={value}" for name, value in sorted(settings.items())]


def _decode(raw):
    return raw.decode("utf-8", "surrogateescape")


def _has_git_marker(folder):
    folder = os.path.abspath(folder)
    while True:
        if os.path.lexists(os.path.join(folder, ".git")):
            return True
        parent = os.path.dirname(folder)
        if parent == folder:
            return False
        folder = parent


def _status_entries(raw):
    """(path, digest prefix) pairs from git status --porcelain=v2 -z output."""
    for record in raw.split(b"\0"):
        if not record:
            continue
        kind = record[:1]
        if kind == b"1":
            fields = record.split(b" ", 8)
            yield _decode(fields[8]), ":".join(_decode(fields[i]) for i in (2, 4, 5, 7))
        elif kind == b"u":
            fields = record.split(b" ", 10)
            yield _decode(fields[10]), "u:" + ":".join(_decode(f) for f in fields[3:10])
        elif kind == b"?":
            yield _decode(record[2:]), "?"
        else:
            raise _Unknown(f"git status gave an entry this version does not read ({shown(_decode(record[:12]))})",
                           "git status gave an entry this version does not read")


def _submodules(raw):
    """(path, digest prefix) for every submodule in git ls-files --stage -z output: its recorded commit."""
    for record in raw.split(b"\0"):
        if record.startswith(b"160000 "):
            meta, path = record.split(b"\t", 1)
            yield _decode(path), "m:" + _decode(meta.split(b" ")[1])


def _git_snapshot(checkout, walker, settings):
    top = os.path.normpath(_decode(_git_ok(checkout, "rev-parse", "--show-toplevel").rstrip(b"\r\n")))
    here, above = (os.path.join(os.path.normcase(os.path.realpath(path)), "") for path in (checkout, top))
    if not here.startswith(above):
        raise _Unknown("its git settings name another folder as the project")
    code, out, error = git(checkout, "rev-parse", "--verify", "-q", "HEAD^{commit}")
    if code not in (0, 1):
        raise _Unknown(f"git rev-parse failed: {shown(error) or f'exit {code}'}", "git rev-parse failed")
    head = _decode(out.strip()) if code == 0 else ""
    code, out, error = git(checkout, "symbolic-ref", "-q", "HEAD")
    if code not in (0, 1):
        raise _Unknown(f"git symbolic-ref failed: {shown(error) or f'exit {code}'}", "git symbolic-ref failed")
    branch = _decode(out.strip()).removeprefix("refs/heads/") if code == 0 else ""
    raw = _git_ok(checkout, "status", "--porcelain=v2", "-z", "--untracked-files=all", "--no-renames",
                  "--ignore-submodules=all", "--", *PATHSPECS, settings=settings)
    staged = _git_ok(checkout, "ls-files", "-z", "--stage", "--full-name", "--", *PATHSPECS)
    reader, entries, names = _Reader(walker), {}, {}
    for path, prefix in [*_status_entries(raw), *_submodules(staged)]:
        full = os.path.join(top, path)
        if walker.skip(full):
            continue
        walker.counted(f"more than {LISTING_MAX_FILES} files differ from the last commit, too many to check")
        key = path_key(path)
        names[key] = path
        entries[key] = prefix + ":" + (reader.state(full, path) if stays_inside(top, path) else "x")
    return _snapshot(checkout, "git", head, branch, entries, names)


def _listing_snapshot(checkout, walker):
    entries, names = {}, {}
    for relative, state in walker.files(checkout, ""):
        key = path_key(relative)
        names[key] = relative
        entries[key] = state
    return _snapshot(checkout, "listing", "", "", entries, names)


def take(checkout, brain_root):
    """Describe checkout now. Never raises for the folder's state: an unknown scope says why."""
    if not os.path.isdir(checkout):
        return unknown(checkout, f"the checkout {checkout} is missing (moved or deleted?)")
    brains = [os.path.join(os.path.normcase(form(brain_root)), "") for form in (os.path.abspath, os.path.realpath)]

    def skip(path):
        """True for the brain folder and anything in it."""
        path = os.path.join(os.path.normcase(os.path.abspath(path)), "")
        return any(path.startswith(brain) for brain in brains)

    if skip(checkout):
        return unknown(checkout, "the checkout is the notes folder or inside it")
    walker = _Walker(skip)
    try:
        try:
            code, _, error = git(checkout, "rev-parse", "--show-toplevel")
        except FileNotFoundError:
            if _has_git_marker(checkout):
                raise _Unknown("the folder is in a git repository but git is not installed") from None
            code, error = 128, _NOT_A_REPOSITORY
        if code == 0:
            settings = _safe_settings(checkout)
            # A folder git ignores is invisible to git status, so it is listed like any other folder.
            if git(checkout, "check-ignore", "-q", "--", ".", settings=settings)[0] != 0:
                return _git_snapshot(checkout, walker, settings)
            return _listing_snapshot(checkout, walker)
        if _NOT_A_REPOSITORY not in error:
            raise _Unknown(f"git cannot read the repository: {shown(error) or f'exit {code}'}",
                           "git cannot read the repository")
        return _listing_snapshot(checkout, walker)
    except _Unknown as problem:
        return unknown(checkout, str(problem), problem.kept)
    except OSError as error:
        return unknown(checkout, f"cannot read the checkout ({error.strerror or type(error).__name__})")


def _plural(count, word):
    return f"{count} {word}{'' if count == 1 else 's'}"


def _files_reason(names, count):
    listed = sorted(shown(name) for name in names)[:NAMES_SHOWN]
    more = count - len(listed)
    inside = ", ".join(listed) + (f", +{more} more" if more and listed else "")
    return f"{_plural(count, 'file')} changed after the last checkpoint" + (f" ({inside})" if inside else ""), listed


def _changed_keys(old, new):
    return {key for key in old.keys() | new.keys() if old.get(key) != new.get(key)}


def _compare_listing(now, old_entries):
    if old_entries is None:
        return Freshness("stale", ("files changed after the last checkpoint (which ones was not recorded)",))
    changed = _changed_keys(old_entries, now.entries)
    names = [now.names[key] for key in changed if key in now.names]
    reason, listed = _files_reason(names, len(changed))
    gone = len(changed) - len(names)
    if gone:
        reason += f", {gone} of them deleted"
    return Freshness("stale", (reason,), changed=tuple(listed), changed_count=len(changed))


def _commits_after(checkout, old_head, new_head):
    """(commit count, changed paths) for commits after old_head up to new_head in this folder."""
    if old_head:
        count = _git_ok(checkout, "rev-list", "--count", f"{old_head}..{new_head}", "--", *PATHSPECS)
    else:
        count = _git_ok(checkout, "rev-list", "--count", new_head, "--", *PATHSPECS)
        old_head = _decode(_git_ok(checkout, "hash-object", "-t", "tree", "--stdin").strip())  # the empty tree
    paths = _git_ok(checkout, "diff", "--name-only", "--no-ext-diff", "-z", "--no-renames", old_head, new_head, "--", *PATHSPECS)
    return int(count.strip() or 0), {_decode(path) for path in paths.split(b"\0") if path}


def _compare_git(checkpoint, now, old_entries):
    checkout, reasons = checkpoint.checkout, []
    if checkpoint.branch != now.checkpoint.branch:
        was, new = (f"on branch {b}" if b else "on a detached HEAD" for b in (checkpoint.branch, now.checkpoint.branch))
        reasons.append(f"the checkpoint was {was}, the checkout is now {new}")
    commits, names, unnamed = 0, set(), 0
    old_head, new_head = checkpoint.head, now.checkpoint.head
    if old_head != new_head:
        if not new_head:
            reasons.append("the branch has no commit now")
        else:
            if old_head and git(checkout, "cat-file", "-e", f"{old_head}^{{commit}}")[0] != 0:
                return Freshness("unknown", (f"the checkpoint's commit {old_head[:12]} is no longer in the repository",))
            if old_head and git(checkout, "merge-base", "--is-ancestor", old_head, new_head)[0] != 0:
                reasons.append(f"HEAD no longer follows the checkpoint's commit {old_head[:12]} (reset, rebase or "
                               "another branch)")
            commits, committed = _commits_after(checkout, old_head, new_head)
            names |= committed
            if commits:
                reasons.append(f"{_plural(commits, 'commit')} after the last checkpoint")
    if old_entries is None:
        if old_head == new_head and checkpoint.branch == now.checkpoint.branch:
            reasons.append("uncommitted changes differ from the last checkpoint (which files was not recorded)")
        elif not reasons:
            return Freshness("unknown", ("the checkpoint's list of uncommitted files was not recorded",))
    else:
        missing = set()
        for key in _changed_keys(old_entries, now.entries):
            if key in now.names:
                names.add(now.names[key])
            else:
                missing.add(key)
        if missing:
            tracked = _git_ok(checkout, "ls-files", "-z", "--full-name", "--", *PATHSPECS)
            known = {path_key(path): path for path in map(_decode, tracked.split(b"\0")) if path}
            names |= {known[key] for key in missing if key in known}
            unnamed = sum(key not in known for key in missing)
    listed = ()
    if names or unnamed:
        reason, listed = _files_reason(names, len(names) + unnamed)
        reasons.append(reason)
    if not reasons:
        return Freshness("fresh", ())
    return Freshness("stale", tuple(reasons), commits, tuple(listed), len(names) + unnamed)


def compare(checkpoint, old_entries, old_reason, brain_root):
    """How the checkout named by checkpoint differs now.

    old_entries: the file states kept with the checkpoint, or None; the caller checked them against its
    fingerprint.
    """
    if checkpoint is None:
        return Freshness("unknown", ("the last note has no checkpoint",))
    if checkpoint.scope == "unknown":
        return Freshness("unknown", (one_line(old_reason) or "the last checkpoint could not describe the folder",))
    if checkpoint.head and not _HEAD.fullmatch(checkpoint.head):
        return Freshness("unknown", ("the last checkpoint does not name a commit",))
    now = take(checkpoint.checkout, brain_root)
    if now.checkpoint.scope == "unknown":
        return Freshness("unknown", (now.reason,))
    if now.checkpoint.scope != checkpoint.scope:
        state = "is" if now.checkpoint.scope == "git" else "is no longer"
        return Freshness("unknown", (f"the folder {state} a git repository since the last checkpoint",))
    if now.checkpoint.fingerprint == checkpoint.fingerprint:
        return Freshness("fresh", ())
    try:
        if checkpoint.scope == "listing":
            return _compare_listing(now, old_entries)
        return _compare_git(checkpoint, now, old_entries)
    except _Unknown as problem:
        return Freshness("unknown", (str(problem),))
    except OSError as error:
        return Freshness("unknown", (f"cannot read the checkout ({error.strerror or type(error).__name__})",))
