"""The command line: parse arguments, call the store, print the result, exit with a meaningful code.

Exit codes: 0 done, 1 check found something to look at, 2 usage, 3 secret, 4 corrupt data, 5 file error,
6 another tool session holds the project's lease.
"""

import argparse
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import checkpoint, install, lease, status
from .locks import LockTimeout
from .name import COMMAND
from .records import USER, RecordError, check_writer, new_record
from .secret_scan import redact
from .store import (Brain, BrainError, LeaseError, UsageError, check_secrets, checkout_for, default_brain, local_offset, read_lease,
                    read_records, record_touch, register, select_project, update_lease, write)

TOOL_SESSIONS = (("claude", "CLAUDE_CODE_SESSION_ID"), ("codex", "CODEX_THREAD_ID"), ("hermes", "HERMES_SESSION_ID"))
# Tools that mark their shell but give it no session id.
TOOL_MARKERS = (("gemini", "GEMINI_CLI"), ("qwen", "QWEN_CODE"))
NOTHING_LEFT = "nothing left"
KIND_FLAGS = (("next", "next"), ("dead_end", "dead_end"), ("question", "question"),
              ("correction", "correction"), ("external", "external"))
_QUESTION_ID = re.compile(r"(?:\[q:)?([0-9a-f]{6,12})\]?")


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise UsageError(message)


def _parser():
    parser = _Parser(prog=COMMAND, description="Shared project notes for AI coding tools.")
    parser.add_argument("--home", help="the brain folder, instead of the environment's or the default")
    commands = parser.add_subparsers(dest="command", required=True, parser_class=_Parser)

    init = commands.add_parser("init", help="register a folder as a project")
    init.add_argument("path", nargs="?", default=".")
    init.add_argument("--name")

    note = commands.add_parser("note", help="add an entry to the project's status note")
    note.add_argument("text", nargs="*", help="the entry; read from standard input when absent")
    kinds = note.add_mutually_exclusive_group()
    kinds.add_argument("--next", action="store_true", help="each text argument or input line is a next step")
    kinds.add_argument("--dead-end", action="store_true", help="an approach that did not work")
    kinds.add_argument("--question", action="store_true", help="an open question for the user")
    kinds.add_argument("--answer", metavar="QUESTION", help="answers the question with this [q:...] id")
    kinds.add_argument("--correction", action="store_true", help="corrects an earlier entry")
    kinds.add_argument("--external", action="store_true", help="something done outside the project files")
    _writer_arguments(note)

    wrap = commands.add_parser("wrap", help="what 'wrap up' runs: note where things stand, then release the lease")
    wrap.add_argument("text", nargs="*", help="where things stand; read from standard input when absent")
    _writer_arguments(wrap)
    wrap.set_defaults(next=False, answer=None)

    start = commands.add_parser("start", help="what 'continue' runs: take the project's lease, then print its status")
    _project_argument(start)
    start.add_argument("--brief", action="store_true", help="at most five lines")
    start.add_argument("--take", action="store_true", help="take the lease over from another session, with --from")
    start.add_argument("--from", dest="take_from", metavar="GENERATION",
                       help="the generation being taken over, as the refusal printed it")
    start.add_argument("--by", help="the tool, when it cannot be detected")
    start.add_argument("--session", help="the tool's session id, with --by")

    show = commands.add_parser("status", help="print the note and whether it still matches the checkout")
    _project_argument(show)
    show.add_argument("--brief", action="store_true", help="at most five lines")

    check = commands.add_parser("check", help="test every project's notes, or the one named; exit code says what was found")
    _project_argument(check)

    for verb, text in (("install", "add the block that tells a tool how to use the notes to its instruction file"),
                       ("uninstall", "remove that block, leaving the rest of the file as it was")):
        sub = commands.add_parser(verb, help=text)
        sub.add_argument("--tool", required=True, choices=install.TOOLS + (install.OTHER,),
                         help=f"{install.OTHER}: any tool that reads an instruction file, named with --file")
        sub.add_argument("--file", help="the instruction file, when it is not the tool's usual one")
        if verb == "install":
            sub.add_argument("--with-rules", action="store_true",
                             help="also install the rule files and put their index in the block")
    return parser


def _writer_arguments(parser):
    parser.add_argument("--project")
    parser.add_argument("--by", help="the tool writing, when it cannot be detected")
    parser.add_argument("--session", help="the tool's session id, with --by")
    parser.add_argument("--op", help="operation id; the same id is never noted twice")
    parser.add_argument("--evidence", action="append", default=[], metavar="REF",
                        help="proof of the entry: a commit, a link or a file path; repeatable, up to 5")


def _project_argument(parser):
    """The project, as an argument or as --project like note takes it."""
    parser.add_argument("project", nargs="?")
    parser.add_argument("--project", dest="project_option", metavar="PROJECT")


def _project(args):
    if args.project is not None and args.project_option is not None:
        raise UsageError("give the project once, as an argument or with --project")
    return args.project if args.project is not None else args.project_option


def writer(args, environ):
    """The tool and session writing: from --by and --session, else from the tool's environment."""
    if args.by is not None or args.session is not None:
        if not (args.by and args.session):
            raise UsageError("--by and --session go together and cannot be empty")
        if args.by == USER:
            raise UsageError(f"{USER!r} is not a tool; the user writes by editing STATUS.md")
        found = args.by, args.session
    else:
        found = detected(environ)
        if found is None:
            marked = next((tool for tool, variable in TOOL_MARKERS if environ.get(variable)), None)
            if marked:
                raise UsageError(f"{marked} gives no session id; pass --by {marked} --session ID")
            raise UsageError("no supported tool is detected; pass --by and --session")
    try:
        check_writer(*found)
    except RecordError as error:
        raise UsageError(str(error)) from None
    return found


def detected(environ):
    """The (tool, session) the environment names, None if none; UsageError if it names more than one."""
    found = [(tool, environ[variable]) for tool, variable in TOOL_SESSIONS if environ.get(variable)]
    if len(found) > 1:
        raise UsageError(f"{' and '.join(tool for tool, _ in found)} are detected; pass --by and --session")
    return found[0] if found else None


def _texts(args, stdin):
    if args.text:
        return args.text
    if stdin is None or stdin.isatty():
        raise UsageError("give the entry as an argument or on standard input")
    try:
        lines = stdin.read().splitlines()
    except UnicodeDecodeError:
        raise UsageError("standard input is not UTF-8 text") from None
    lines = [line.strip() for line in lines if line.strip()]
    # Each line on its own first: joined, "password: x" followed by another line would read as a sentence.
    check_secrets(("note text", line) for line in lines)
    return lines if args.next else [" ".join(lines)]


def _question_id(brain, project, reference):
    match = _QUESTION_ID.fullmatch(reference.strip())
    if not match:
        raise UsageError(f"{reference!r} is not a question id such as [q:1a2b3c]")
    found = [r.id for r in read_records(brain.project(project.name))
             if r.kind == "question" and r.id.startswith(match.group(1))]
    if len(found) != 1:
        raise UsageError(f"{'no' if not found else 'more than one'} question matches {reference!r}")
    return found[0]


def _note(args, brain, environ, stdin, clock, wrapping=False):
    by, session = writer(args, environ)
    project = select_project(brain, args.project)
    # The command begins here: a session that takes the lease from now on stops this write, and the note is
    # dated from this moment, so it never precedes a lease change it did not see.
    expected = lease.generation(read_lease(brain.project(project.name)))
    now = clock()
    texts = _texts(args, stdin)
    check_secrets([("note text", " ".join(texts))])
    folder = checkout_for(project, os.getcwd())
    snapshot = checkpoint.take(folder, brain.root) if folder else \
        checkpoint.unknown("", "the note was written outside the project's folders")
    answering = args.answer is not None
    if wrapping:
        kind = "wrap"
    else:
        kind = next((kind for flag, kind in KIND_FLAGS if getattr(args, flag)), "answer" if answering else "step")
    clearing = kind == "next" and [t.strip().casefold() for t in texts] == ["none"]
    if clearing:
        texts = [NOTHING_LEFT]
    try:
        if kind == "next":
            record = new_record(by, session, kind, items=texts, checkpoint=snapshot.checkpoint, op=args.op, now=now,
                                evidence=args.evidence)
        else:
            ref = _question_id(brain, project, args.answer) if answering else ""
            record = new_record(by, session, kind, text=" ".join(texts), ref=ref, checkpoint=snapshot.checkpoint,
                                op=args.op, now=now, evidence=args.evidence)
    except RecordError as error:
        raise UsageError(str(error)) from None

    def step(current):
        if wrapping:
            return lease.release(current, by, session, project.name, now, expected=expected)
        return lease.acquire(current, by, session, project.name, now, expected=expected)

    result = write(brain, project.name, record, snapshot=snapshot, lease_step=step, lease_now=now)
    warnings = []
    try:
        record_touch(brain, project.id, result.record.at, by)
    except (BrainError, LockTimeout, OSError) as error:
        warnings.append(f"warning: the note is saved but index.json could not be updated ({error}); {COMMAND} check "
                        "reports it until the next note")
    if wrapping:
        line = f"wrapped up {project.name} ({result.record.id})"
    elif clearing:
        line = f"noted that nothing is left in {project.name} ({result.record.id})"
    else:
        line = f"noted {kind.replace('_', ' ')} in {project.name} ({result.record.id})"
    if result.duplicate:
        line += ", already noted earlier"
    if result.edits:
        line += f"; kept {result.edits} edit{'s' if result.edits != 1 else ''} from STATUS.md"
    lines = [line] + ([f"lease: {result.lease.notice}"] if result.lease.notice else []) + warnings
    return lines, result.repaired_tail


def _init(args, brain):
    project, created = register(brain, args.path, args.name, check=lambda name: write(brain, name))
    result = write(brain, project.name)
    state = "registered" if created else "already registered"
    return f"{project.name} {state}; notes in {brain.project(project.name).folder}", result.repaired_tail


def _report(err, message):
    """Print an error; any text it quotes from a file or argument is masked first."""
    print(f"{COMMAND}: {redact(message)}", file=err)


def _status(args, brain, environ, now):
    tz, cwd = local_offset(), os.getcwd()
    project, how = status.choose_project(brain, _project(args), cwd, now, tz)
    try:
        me = detected(environ)
    except UsageError:
        me = None
    return status.block(brain, project, how, cwd, now, tz, brief=args.brief, me=me)


def _start(args, brain, environ, clock):
    if args.take != (args.take_from is not None):
        raise UsageError("--take and --from go together")
    tz, cwd = local_offset(), os.getcwd()
    try:
        me = writer(args, environ)
    except UsageError:
        if args.by is not None or args.session is not None or detected(environ) is not None:
            raise
        me = None
    project, how = status.choose_project(brain, _project(args), cwd, clock(), tz, outside=(
        f"this folder is not in a project, so {COMMAND} did nothing; work here as usual "
        f"({COMMAND} start --project NAME continues a project by name)"))
    if me is not None:
        check_secrets([("tool", me[0]), ("session", me[1])])
    # As in _note: the command begins at its first lease read.
    expected = lease.generation(read_lease(brain.project(project.name)))
    now = clock()
    extra = []
    if me is None:
        if args.take:
            raise UsageError("taking over needs the tool's session; pass --by and --session")
        extra.append("no tool session is detected, so no lease was taken; pass --by and --session")
    else:
        decision = update_lease(brain, project.name, lambda current: lease.acquire(
            current, *me, project.name, now, take_from=args.take_from, expected=expected), now)
        # The status below shows the note after a wrap up, and the owner's own lease; anything else is worth a line.
        if decision.notice and decision.event not in ("take-released", ""):
            extra.append(decision.notice)
    lines = status.block(brain, project, how, cwd, now, tz, brief=args.brief, me=me, extra=extra)
    if me is not None and lease.generation(read_lease(brain.project(project.name))) != decision.lease.generation:
        raise LeaseError(f"the lease of {project.name} changed while this command ran; another session took it")
    return lines


def _install(args, brain, environ):
    path = install.target(args.tool, environ, args.file)
    if args.command == "uninstall":
        return [install.uninstall(path)]
    core = install.block_lines(install.launcher(os.path.abspath(brain.root)))
    message, size, rules = install.install(path, core, args.with_rules)
    if not rules:
        return [f"{message}; the block is {size} bytes"]
    return [f"{message}; the block is {size} bytes, {rules} of them rules",
            f"the tool reads the rule files from {install.PACK}"]


def main(argv=None, environ=None, stdin=None, out=None, err=None, now=None):
    environ = os.environ if environ is None else environ
    stdin = sys.stdin if stdin is None else stdin
    out, err = out or sys.stdout, err or sys.stderr
    argv = sys.argv[1:] if argv is None else argv
    try:
        # Every argument is checked before parsing, so no error message or length check sees a secret first.
        check_secrets(("a command-line argument", argument) for argument in argv)
        args = _parser().parse_args(argv)
        brain = Brain(Path(args.home)) if args.home else default_brain(environ)
        clock = (lambda: now) if now is not None else (lambda: datetime.now(timezone.utc))
        code, repaired = 0, False
        if args.command == "init":
            line, repaired = _init(args, brain)
            lines = [line]
        elif args.command in ("note", "wrap"):
            lines, repaired = _note(args, brain, environ, stdin, clock, wrapping=args.command == "wrap")
        elif args.command == "start":
            lines = _start(args, brain, environ, clock)
        elif args.command == "status":
            lines = _status(args, brain, environ, clock())
        elif args.command in ("install", "uninstall"):
            lines = _install(args, brain, environ)
        else:
            lines, code = status.check(brain, _project(args), clock(), local_offset(),
                                       install.check(environ, os.path.abspath(brain.root)))
    except BrainError as error:
        _report(err, str(error))
        for line in getattr(error, "diff", ()):
            print(redact(line), file=err)
        return error.code
    except LockTimeout as error:
        _report(err, f"{error}; another write is still running")
        return 5
    except OSError as error:
        _report(err, f"{error.strerror or error}: {error.filename or ''}".rstrip(": "))
        return 5
    if repaired:
        print(f"{COMMAND}: an interrupted journal line was set aside in journal.torn", file=err)
    # Paths, notes and file names may hold anything.
    for line in lines:
        print(redact(line), file=out)
    return code
