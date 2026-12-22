import errno
import os
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from shared_brain import store
from shared_brain.locks import LockTimeout, hold
from shared_brain.records import new_record
from shared_brain.render import render

UTC = timezone.utc
NOW = datetime(2026, 12, 13, 10, 0, tzinfo=UTC)
ROOT = Path(__file__).resolve().parent.parent


class Crash(BaseException):
    """Stands in for the process dying: nothing after it runs, no except clause catches it."""


def note(text, kind="step"):
    return new_record("claude", "s1", kind, text=text, now=NOW)


class StoreTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.brain = store.Brain(Path(folder.name))
        self.files = self.brain.project("P")

    def write(self, record=None):
        return store.write(self.brain, "P", record, now=NOW, tz=UTC)

    def assert_consistent(self, expected_ops):
        records = store.read_records(self.files)
        self.assertEqual(sorted(r.op for r in records if r.by != "user"), sorted(expected_ops))
        self.assertEqual(self.files.status.read_text(encoding="utf-8"), render("P", records, UTC).status)
        self.assertEqual(self.files.history.read_text(encoding="utf-8"), render("P", records, UTC).history)
        self.assertEqual(list(self.files.folder.glob(".*.tmp")), [])
        with hold(self.files.lock, timeout=1):
            pass

    def test_note_appears_in_the_status_note(self):
        self.write(note("Header fixed"))
        self.assertIn("- 2026-12-13 10:00 claude: Header fixed\n", self.files.status.read_text(encoding="utf-8"))

    def test_retry_returns_the_existing_record(self):
        first = self.write(note("Header fixed"))
        again = self.write(note("Header fixed"))
        self.assertTrue(again.duplicate)
        self.assertEqual(again.record.id, first.record.id)
        self.assert_consistent([first.record.op])

    def test_same_operation_with_other_content_is_refused(self):
        self.write(new_record("claude", "s1", "step", text="one", op="op-1", now=NOW))
        with self.assertRaises(store.UsageError):
            self.write(new_record("claude", "s1", "step", text="two", op="op-1", now=NOW))

    def test_crash_at_every_step_then_retry_keeps_one_record(self):
        record = note("Header fixed")
        steps = ["append", "append-half", "history", "history-before-replace", "status"]
        for step in steps:
            with self.subTest(step=step):
                self.setUp()
                self.write(note("earlier"))
                with self.crash_at(step), self.assertRaises(Crash):
                    self.write(record)
                result = self.write(record)
                self.assertEqual(result.repaired_tail, step == "append-half")
                self.assert_consistent([note("earlier").op, record.op])

    def crash_at(self, step):
        real_append, real_atomic = store.append_lines, store.write_atomic

        def append(path, lines):
            if path == self.files.journal and step.startswith("append"):
                if step == "append-half":
                    data = "".join(lines).encode("utf-8")
                    with open(path, "ab") as handle:
                        handle.write(data[: len(data) // 2])
                    raise Crash
                real_append(path, lines)
                raise Crash
            real_append(path, lines)

        def atomic(path, text, expected=None):
            if path == self.files.history and step == "history-before-replace":
                with mock.patch.object(store.os, "replace", side_effect=Crash), \
                        mock.patch.object(store.os, "getpid", return_value=os.getpid() + 1):
                    real_atomic(path, text)
            replaced = real_atomic(path, text, expected)
            if (path == self.files.history and step == "history") or (path == self.files.status and step == "status"):
                raise Crash
            return replaced

        return mock.patch.multiple(store, append_lines=append, write_atomic=atomic)

    def test_torn_tail_is_set_aside_and_reported(self):
        self.write(note("earlier"))
        with open(self.files.journal, "ab") as handle:
            handle.write(b'{"v":1,"id":"ab')
        result = self.write(note("after"))
        self.assertTrue(result.repaired_tail)
        self.assertEqual(self.files.torn.read_bytes(), b'{"v":1,"id":"ab\n')
        self.assert_consistent([note("earlier").op, note("after").op])

    def test_torn_multibyte_character_is_set_aside(self):
        self.write(note("earlier"))
        with open(self.files.journal, "ab") as handle:
            handle.write("{\"text\":\"ğ".encode("utf-8")[:-1])
        self.assertTrue(self.write(note("after")).repaired_tail)
        self.assert_consistent([note("earlier").op, note("after").op])

    def test_whole_record_missing_its_line_break_is_kept(self):
        self.write(note("earlier"))
        data = self.files.journal.read_bytes()
        self.files.journal.write_bytes(data[:-1])
        result = self.write(note("after"))
        self.assertFalse(result.repaired_tail)
        self.assertFalse(self.files.torn.exists())
        self.assert_consistent([note("earlier").op, note("after").op])

    def test_broken_middle_line_changes_nothing(self):
        self.write(note("one"))
        self.write(note("two"))
        lines = self.files.journal.read_bytes().split(b"\n")
        lines[0] = b"{broken"
        self.files.journal.write_bytes(b"\n".join(lines) + b'{"v":1,"id":"torn')
        before = {p.name: p.read_bytes() for p in self.files.folder.iterdir()}
        with self.assertRaises(store.DataError) as caught:
            self.write(note("three"))
        self.assertEqual(caught.exception.code, 4)
        self.assertEqual({p.name: p.read_bytes() for p in self.files.folder.iterdir()}, before)

    def test_edit_saved_while_rendering_is_kept(self):
        self.write(note("earlier"))
        real_render = store.render
        calls = []

        def render_while_user_saves(*args, **kwargs):
            if not calls:
                text = self.files.status.read_text(encoding="utf-8")
                self.files.status.write_text(text.replace("<!-- rev", "- typed meanwhile\n<!-- rev"), encoding="utf-8")
            calls.append(1)
            return real_render(*args, **kwargs)

        with mock.patch.object(store, "render", render_while_user_saves):
            result = self.write(note("now"))
        self.assertEqual(result.edits, 1)
        self.assertIn("- typed meanwhile\n", self.files.status.read_text(encoding="utf-8"))
        self.assert_consistent([note("earlier").op, note("now").op])

    def test_note_that_keeps_changing_is_left_as_the_user_wrote_it(self):
        self.write(note("earlier"))
        real_render = store.render
        count = []

        def render_while_user_keeps_saving(*args, **kwargs):
            count.append(1)
            text = self.files.status.read_text(encoding="utf-8")
            self.files.status.write_text(text.replace("<!-- rev", f"- edit {len(count)}\n<!-- rev"), encoding="utf-8")
            return real_render(*args, **kwargs)

        with mock.patch.object(store, "render", render_while_user_keeps_saving):
            with self.assertRaises(store.FileError) as caught:
                self.write(note("now"))
        self.assertEqual(caught.exception.code, 5)
        self.assertIn(f"- edit {store.EDIT_ROUNDS}\n", self.files.status.read_text(encoding="utf-8"))
        self.write()
        self.assert_consistent([note("earlier").op, note("now").op])

    def test_edit_saved_while_the_replace_is_retried_is_kept(self):
        self.write(note("earlier"))
        real_replace = os.replace
        attempts = []

        def busy_once_then_user_saves(source, target):
            if Path(target) == self.files.status and not attempts:
                attempts.append(1)
                text = self.files.status.read_text(encoding="utf-8")
                self.files.status.write_text(text.replace("<!-- rev", "- KEEP THIS\n<!-- rev"), encoding="utf-8")
                raise PermissionError(13, "busy")
            real_replace(source, target)

        with mock.patch.object(store.os, "replace", busy_once_then_user_saves):
            self.write(note("now"))
        self.assertIn("- KEEP THIS\n", self.files.status.read_text(encoding="utf-8"))
        self.assert_consistent([note("earlier").op, note("now").op])
        self.assertIn("- KEEP THIS", [r.text for r in store.read_records(self.files)])

    def test_edit_saved_between_the_check_and_the_replace_is_kept(self):
        self.write(note("earlier"))
        real_replace, saves = os.replace, []

        def user_saves_just_before(source, target):
            if Path(target) == self.files.status and not saves:
                saves.append(1)
                text = self.files.status.read_text(encoding="utf-8")
                self.files.status.write_text(text.replace("<!-- rev", "- KEEP THIS\n<!-- rev"), encoding="utf-8")
            real_replace(source, target)

        with mock.patch.object(store.os, "replace", user_saves_just_before):
            self.write(note("now"))
        self.assertIn("- KEEP THIS\n", self.files.status.read_text(encoding="utf-8"))
        self.assertIn("- KEEP THIS", [r.text for r in store.read_records(self.files)])
        self.assertEqual([p.name for p in self.files.folder.iterdir() if p.suffix in (".tmp", ".old")], [])

    def test_a_disk_without_hard_links_still_works(self):
        with mock.patch.object(store.os, "link", side_effect=OSError(errno.EPERM, "not supported")):
            self.write(note("earlier"))
            self.write(note("now"))
        self.assert_consistent([note("earlier").op, note("now").op])

    @unittest.skipUnless(os.name == "nt", "sharing violations are a Windows behavior")
    def test_edit_saved_while_another_program_holds_the_note_is_kept(self):
        self.write(note("earlier"))
        holder = open(self.files.status, "rb")
        self.addCleanup(holder.close)
        writer = threading.Thread(target=self.write, args=(note("now"),))
        writer.start()
        deadline = time.monotonic() + 5
        while not list(self.files.folder.glob(".STATUS.md.*.tmp")) and time.monotonic() < deadline:
            time.sleep(0.005)
        text = self.files.status.read_text(encoding="utf-8")
        self.files.status.write_text(text.replace("<!-- rev", "- KEEP THIS\n<!-- rev"), encoding="utf-8")
        time.sleep(0.2)
        holder.close()
        writer.join()
        self.assertIn("- KEEP THIS\n", self.files.status.read_text(encoding="utf-8"))
        self.assert_consistent([note("earlier").op, note("now").op])

    def test_note_restored_while_history_is_busy_is_kept(self):
        self.write(note("earlier"))
        aside = self.files.folder / "aside.md"
        self.files.status.replace(aside)
        real_replace = os.replace
        attempts = []

        def history_busy_once_while_user_restores(source, target):
            if Path(target) == self.files.history and not attempts:
                attempts.append(1)
                text = aside.read_text(encoding="utf-8")
                self.files.status.write_text(text.replace("<!-- rev", "- KEEP1\n<!-- rev"), encoding="utf-8")
                raise PermissionError(13, "busy")
            real_replace(source, target)

        with mock.patch.object(store.os, "replace", history_busy_once_while_user_restores):
            self.write(note("now"))
        self.assertIn("- KEEP1\n", self.files.status.read_text(encoding="utf-8"))
        self.assert_consistent([note("earlier").op, note("now").op])

    def test_line_restored_while_the_replace_is_retried_stays(self):
        self.write(note("earlier"))
        original = self.files.status.read_text(encoding="utf-8")
        self.files.status.write_text(original.replace("<!-- rev", "- IMPORTANT\n<!-- rev"), encoding="utf-8")
        self.write(note("second"))
        with_line = self.files.status.read_text(encoding="utf-8")
        self.files.status.write_text(with_line.replace("- IMPORTANT\n", ""), encoding="utf-8")
        real_replace = os.replace
        attempts = []

        def busy_once_while_user_restores(source, target):
            if Path(target) == self.files.status and not attempts:
                attempts.append(1)
                self.files.status.write_text(with_line, encoding="utf-8")
                raise PermissionError(13, "busy")
            real_replace(source, target)

        with mock.patch.object(store.os, "replace", busy_once_while_user_restores):
            self.write(note("third"))
        self.assertEqual(self.files.status.read_text(encoding="utf-8").count("- IMPORTANT\n"), 1)
        self.assert_consistent([note(t).op for t in ["earlier", "second", "third"]])

    def user_saves_during_a_busy_replace(self, saved_text):
        real_replace = os.replace
        attempts = []

        def busy_once_while_user_saves(source, target):
            if Path(target) == self.files.status and not attempts:
                attempts.append(1)
                self.files.status.write_text(saved_text, encoding="utf-8")
                raise PermissionError(13, "busy")
            real_replace(source, target)

        return mock.patch.object(store.os, "replace", busy_once_while_user_saves)

    def test_value_replaced_in_a_fresh_note_during_a_busy_replace_is_not_doubled(self):
        self.write()
        fresh = self.files.status.read_text(encoding="utf-8")
        self.files.status.write_text(fresh + "OLDVALUE\n", encoding="utf-8")
        with self.user_saves_during_a_busy_replace(fresh + "NEWVALUE\n"):
            self.write(note("race"))
        status = self.files.status.read_text(encoding="utf-8")
        self.assertIn("NEWVALUE\n", status)
        self.assertNotIn("OLDVALUE", status + self.files.history.read_text(encoding="utf-8"))
        self.assert_consistent([note("race").op])

    def test_question_restored_during_a_busy_replace_stays_a_question(self):
        asked = self.write(note("Which font?", kind="question")).record
        original = self.files.status.read_text(encoding="utf-8")
        question_line = next(line for line in original.splitlines() if "Which font?" in line)
        self.files.status.write_text(original.replace(question_line + "\n", ""), encoding="utf-8")
        with self.user_saves_during_a_busy_replace(original):
            self.write(note("race"))
        records = store.read_records(self.files)
        self.assertEqual([r for r in records if r.kind == "dismiss"], [])
        self.assertIn(question_line + "\n", self.files.status.read_text(encoding="utf-8").split("## Questions")[1])
        self.write(new_record("claude", "s1", "answer", text="Inter", ref=asked.id, now=NOW))
        self.assertNotIn("Which font?", self.files.status.read_text(encoding="utf-8").split("## Questions")[1])

    def test_only_our_own_leftovers_are_removed(self):
        self.write(note("earlier"))
        mine = [self.files.folder / ".STATUS.md.4242.tmp", self.files.folder / f".STATUS.md.4242.{'0a' * 8}.tmp"]
        theirs = [self.files.folder / ".draft.tmp", self.files.folder / ".STATUS.md.backup.tmp"]
        for path in [*mine, *theirs]:
            path.write_text("x", encoding="utf-8")
        self.write(note("now"))
        self.assertFalse(any(path.exists() for path in mine))
        self.assertTrue(all(path.exists() for path in theirs))

    def test_a_replaced_file_never_goes_through_a_foreseeable_name(self):
        path, names = self.brain.root / "file.txt", []
        real = store._temporary
        with mock.patch.object(store, "_temporary", lambda p: names.append(real(p)) or names[-1]):
            store.write_atomic(path, "one")
            store.write_atomic(path, "two")
        self.assertEqual(len(set(names)), len(names))
        planted = self.brain.root / "planted.tmp"
        planted.write_text("theirs", encoding="utf-8")
        with mock.patch.object(store, "_temporary", return_value=planted), self.assertRaises(store.FileError):
            store.write_atomic(path, "three")
        self.assertEqual(path.read_text(encoding="utf-8"), "two")

    @unittest.skipIf(os.name == "nt", "Windows keeps no file mode")
    def test_a_replaced_file_keeps_its_mode(self):
        path = self.brain.root / "file.txt"
        path.write_text("one", encoding="utf-8")
        path.chmod(0o600)
        store.write_atomic(path, "two")
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)

    def test_a_link_in_the_brain_is_refused_and_its_target_left_alone(self):
        self.write(note("earlier"))
        for path in (self.files.folder, self.files.journal, self.files.status, self.files.history, self.files.checkpoint,
                     self.files.lease, self.files.lock):
            with self.subTest(path=path.name), mock.patch.object(store, "is_link", lambda one: one == path):
                before = {p.name: p.read_bytes() for p in self.files.folder.iterdir() if p.name != ".lock"}
                with self.assertRaises(store.FileError) as caught:
                    self.write(note("now"))
                self.assertIn("is a link to", str(caught.exception))
                after = {p.name: p.read_bytes() for p in self.files.folder.iterdir() if p.name != ".lock"}
                self.assertEqual(before, after)
        with mock.patch.object(store, "is_link", lambda one: one == self.brain.index_path):
            with self.assertRaises(store.FileError):
                store.load_index(self.brain)

    def test_a_linked_folder_and_journal_change_nothing_outside(self):
        outside = self.brain.root / "outside"
        outside.mkdir()
        (outside / "history.md").write_text("theirs", encoding="utf-8")
        folder = self.brain.root / "Linked"
        if os.name == "nt":
            subprocess.run(["cmd", "/c", "mklink", "/J", str(folder), str(outside)], check=True, capture_output=True)
        else:
            folder.symlink_to(outside)
        with self.assertRaises(store.FileError):
            store.write(self.brain, "Linked", note("now"), now=NOW, tz=UTC)
        self.assertEqual([p.name for p in outside.iterdir()], ["history.md"])
        self.assertEqual((outside / "history.md").read_text(encoding="utf-8"), "theirs")
        target = self.brain.root / "one-line.json"
        target.write_text("{}", encoding="utf-8")
        self.files.folder.mkdir()
        try:
            self.files.journal.symlink_to(target)
        except OSError:
            self.skipTest("this account may not create symbolic links")
        with self.assertRaises(store.FileError):
            self.write(note("now"))
        self.assertEqual(target.read_text(encoding="utf-8"), "{}")
        self.assertFalse(self.files.torn.exists())

    def save_during_the_replace(self, data, busy=lambda source: False):
        """A stand-in for os.replace: the user saves data in place just before the first replace of STATUS.md."""
        real_replace, saves = os.replace, []

        def replace(source, target):
            if Path(target) == self.files.status:
                if not saves:
                    saves.append(1)
                    self.files.status.write_bytes(data)
                elif busy(Path(source)):
                    raise PermissionError(13, "busy")
            real_replace(source, target)

        return mock.patch.object(store.os, "replace", replace)

    def test_an_edit_that_cannot_be_put_back_is_kept_and_named(self):
        self.write(note("earlier"))
        edited = self.files.status.read_bytes().replace(b"<!-- rev", b"- KEEP THIS\n<!-- rev")
        with self.save_during_the_replace(edited, busy=lambda source: source.suffix == ".old"), \
                mock.patch.object(store, "REPLACE_RETRY_SECONDS", 0.05):
            with self.assertRaises(store.FileError) as caught:
                self.write(note("now"))
        kept, = self.files.folder.glob(".*.old")
        self.assertIn(str(kept), str(caught.exception))
        self.assertEqual(kept.read_bytes(), edited)
        self.write(note("later"))
        self.assertEqual(kept.read_bytes(), edited)

    def test_a_save_that_is_not_utf8_is_put_back(self):
        self.write(note("earlier"))
        with self.save_during_the_replace(b"\xff\xfe half a save"):
            with self.assertRaises(store.DataError) as caught:
                self.write(note("now"))
        self.assertIn("STATUS.md is not UTF-8", str(caught.exception))
        self.assertEqual(self.files.status.read_bytes(), b"\xff\xfe half a save")

    def test_a_newer_save_is_not_replaced_by_an_older_one(self):
        path = self.brain.root / "file.txt"
        path.write_bytes(b"old")
        real_content, reads = store._content, []

        def content(one):
            if one.suffix == ".old" and not reads:
                reads.append(1)
                path.write_bytes(b"second save")
                return b"first save"
            return real_content(one)

        with mock.patch.object(store, "_content", content):
            self.assertFalse(store.write_atomic(path, "new", expected="old"))
        self.assertEqual(path.read_bytes(), b"second save")
        self.assertEqual([p.name for p in self.brain.root.iterdir() if p.name.startswith(".file")], [])

    def test_an_old_version_without_new_edits_is_cleaned_up(self):
        self.write(note("earlier"))
        kept = self.files.folder / f".STATUS.md.4242.{'0a' * 8}.old"
        kept.write_bytes(self.files.status.read_bytes())
        self.write(note("now"))
        self.assertFalse(kept.exists())

    def test_disk_full_reports_and_recovers(self):
        self.write(note("earlier"))
        full = OSError(errno.ENOSPC, "No space left on device")
        with mock.patch.object(store.os, "fsync", side_effect=full):
            with self.assertRaises(store.FileError) as caught:
                self.write(note("now"))
        self.assertEqual(caught.exception.code, 5)
        self.assertIn("No space left on device", str(caught.exception))
        self.write(note("now"))
        self.assert_consistent([note("earlier").op, note("now").op])

    def test_unwritable_note_reports_and_keeps_the_previous_note(self):
        self.write(note("earlier"))
        before = self.files.status.read_bytes()
        target = self.files.status if os.name == "nt" else self.files.folder
        original = target.stat().st_mode
        target.chmod(stat.S_IREAD | (stat.S_IEXEC if target.is_dir() else 0))
        self.addCleanup(target.chmod, original)
        with mock.patch.object(store, "REPLACE_RETRY_SECONDS", 0.1), self.assertRaises(store.FileError):
            self.write(note("now"))
        target.chmod(original)
        self.assertEqual(self.files.status.read_bytes(), before)
        self.write(note("now"))
        self.assert_consistent([note("earlier").op, note("now").op])

    @unittest.skipUnless(os.name == "nt", "sharing violations are a Windows behavior")
    def test_note_open_in_another_program_is_retried_then_reported(self):
        self.write(note("earlier"))
        with open(self.files.status, "rb"):
            with mock.patch.object(store, "REPLACE_RETRY_SECONDS", 0.2), self.assertRaises(store.FileError):
                self.write(note("now"))
        self.write(note("now"))
        self.assert_consistent([note("earlier").op, note("now").op])

    def test_lock_of_a_killed_process_is_released(self):
        lock = self.files.folder / ".lock"
        self.files.folder.mkdir(parents=True)
        holder = subprocess.Popen(
            [sys.executable, "-B", "-c",
             "import sys, time\nfrom shared_brain.locks import hold\nwith hold(sys.argv[1]):\n"
             "    print('held', flush=True)\n    time.sleep(60)\n", str(lock)],
            cwd=ROOT, stdout=subprocess.PIPE, text=True)
        self.addCleanup(holder.wait)
        self.addCleanup(holder.kill)
        self.assertEqual(holder.stdout.readline().strip(), "held")
        with self.assertRaises(LockTimeout):
            with hold(lock, timeout=0.2):
                pass
        holder.kill()
        holder.wait()
        holder.stdout.close()
        with hold(lock, timeout=5):
            self.assertTrue(lock.exists())


class ProjectTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.brain = store.Brain(self.root / "brain")
        (self.root / "site" / "src").mkdir(parents=True)

    def test_register_is_idempotent(self):
        first, created = store.register(self.brain, self.root / "site")
        again, created_again = store.register(self.brain, self.root / "site")
        self.assertEqual((created, created_again, again.id), (True, False, first.id))

    def test_default_name_taken_by_another_folder_is_refused(self):
        (self.root / "other" / "site").mkdir(parents=True)
        store.register(self.brain, self.root / "site")
        with self.assertRaises(store.UsageError):
            store.register(self.brain, self.root / "other" / "site")

    def test_explicit_name_adds_another_checkout(self):
        (self.root / "copy").mkdir()
        project, _ = store.register(self.brain, self.root / "site")
        same, created = store.register(self.brain, self.root / "copy", name="site")
        self.assertEqual((same.id, created, len(same.paths)), (project.id, False, 2))

    def test_project_is_found_from_a_folder_inside_it(self):
        project, _ = store.register(self.brain, self.root / "site")
        self.assertEqual(store.select_project(self.brain, cwd=self.root / "site" / "src").id, project.id)

    def test_deepest_checkout_wins(self):
        outer, _ = store.register(self.brain, self.root / "site")
        inner, _ = store.register(self.brain, self.root / "site" / "src")
        self.assertEqual(store.select_project(self.brain, cwd=self.root / "site" / "src").id, inner.id)
        self.assertEqual(store.select_project(self.brain, cwd=self.root / "site").id, outer.id)

    def test_names_of_the_brain_s_own_files_are_refused(self):
        (self.root / "other").mkdir()
        for name in ["index.json", "INDEX.JSON", ".index.lock", ".hidden"]:
            with self.subTest(name=name), self.assertRaises(store.UsageError):
                store.register(self.brain, self.root / "other", name=name)
        self.assertEqual(store.load_index(self.brain), {})

    def test_name_taken_by_a_file_in_the_brain_is_refused_before_registering(self):
        self.brain.root.mkdir()
        (self.brain.root / "existing").write_text("x", encoding="utf-8")
        with self.assertRaises(store.UsageError):
            store.register(self.brain, self.root / "site", name="existing")
        self.assertEqual(store.load_index(self.brain), {})
        project, created = store.register(self.brain, self.root / "site", name="corrected")
        self.assertEqual((project.name, created), ("corrected", True))

    def test_folder_already_in_the_brain_is_never_taken_over(self):
        self.brain.root.mkdir()
        (self.brain.root / "site").mkdir()
        (self.brain.root / "site" / "history.md").write_text("IMPORTANT USER HISTORY", encoding="utf-8")
        with self.assertRaises(store.UsageError):
            store.register(self.brain, self.root / "site")
        self.assertEqual((self.brain.root / "site" / "history.md").read_text(encoding="utf-8"), "IMPORTANT USER HISTORY")
        self.assertEqual(store.load_index(self.brain), {})
        project, _ = store.register(self.brain, self.root / "site", name="better")
        self.assertEqual(project.name, "better")

    def test_empty_folder_left_by_an_interrupted_init_is_used(self):
        (self.brain.root / "site").mkdir(parents=True)
        project, created = store.register(self.brain, self.root / "site")
        self.assertEqual((project.name, created), ("site", True))

    def test_index_leftover_is_removed_on_the_next_index_write(self):
        store.register(self.brain, self.root / "site")
        leftover = self.brain.root / ".index.json.4242.tmp"
        leftover.write_text("x", encoding="utf-8")
        (self.root / "copy").mkdir()
        store.register(self.brain, self.root / "copy", name="site")
        self.assertFalse(leftover.exists())

    @unittest.skipUnless(os.path.normcase("A") == "a", "case-insensitive file systems only")
    def test_same_checkout_in_another_case_is_corrupt_index_data(self):
        site, _ = store.register(self.brain, self.root / "site")
        (self.root / "other").mkdir()
        other, _ = store.register(self.brain, self.root / "other")
        text = self.brain.index_path.read_text(encoding="utf-8")
        escaped = lambda path: path.replace(chr(92), chr(92) * 2)
        text = text.replace(escaped(site.paths[0]), escaped(other.paths[0].upper()))
        self.brain.index_path.write_text(text, encoding="utf-8")
        with self.assertRaises(store.DataError):
            store.select_project(self.brain, cwd=self.root / "other")

    def test_folder_claimed_twice_at_the_same_depth_is_ambiguous(self):
        one, _ = store.register(self.brain, self.root / "site")
        projects = store.load_index(self.brain)
        twin = store.Project("ba9876543210", "twin", one.paths, None, "")
        with mock.patch.object(store, "load_index", return_value={**projects, twin.id: twin}):
            with self.assertRaises(store.UsageError) as caught:
                store.select_project(self.brain, cwd=self.root / "site")
        self.assertIn("more than one project", str(caught.exception))

    def test_sibling_with_a_longer_name_is_not_inside(self):
        (self.root / "site-old").mkdir()
        store.register(self.brain, self.root / "site")
        with self.assertRaises(store.UsageError):
            store.select_project(self.brain, cwd=self.root / "site-old")


if __name__ == "__main__":
    unittest.main()
