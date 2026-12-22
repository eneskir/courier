import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from shared_brain import checkpoint, status, store
from shared_brain.name import COMMAND, HOME_ENV
from shared_brain.status import HEADER
from tests.test_status import Base

VARIABLES = {"claude": "CLAUDE_CODE_SESSION_ID", "codex": "CODEX_THREAD_ID"}
T = datetime.now(timezone.utc).replace(microsecond=0)


def at(minutes=0, seconds=0):
    return T + timedelta(minutes=minutes, seconds=seconds)


class LeaseTest(Base):
    def setUp(self):
        super().setUp()
        self.write("a.txt", "a\n")
        self.cli("init")
        self.files = self.brain.project("site")

    def run_as(self, tool, session, *argv, now=None):
        self.env = {HOME_ENV: str(self.brain.root)}
        if tool is not None:
            self.env[VARIABLES[tool]] = session
        return self.cli(*argv, now=now)

    def lease(self):
        return json.loads(self.files.lease.read_text(encoding="utf-8"))

    def journal_lines(self):
        return store.read_text(self.files.journal).splitlines() if self.files.journal.exists() else []

    def test_after_wrap_up_the_other_tool_continues_at_once(self):
        self.assertEqual(self.run_as("codex", "c1", "start", now=at())[0], 0)
        self.assertEqual(self.run_as("codex", "c1", "note", "Built the form", now=at(4))[0], 0)
        code, out, err = self.run_as("claude", "s1", "start", now=at(8))
        self.assertEqual((code, out), (6, ""))
        self.assertEqual(err, f"{COMMAND}: codex is active on site (last active 4 min ago); ask the user, unless they already said to take over. To take over: "
                              f"{COMMAND} start --take --from {self.lease()['generation']}\n")
        code, out, err = self.run_as("codex", "c1", "wrap", "Form done; tests pass", now=at(9))
        self.assertEqual((code, err), (0, ""))
        self.assertTrue(out.startswith("wrapped up site ("), out)
        self.assertTrue(self.lease()["released"])
        code, out, err = self.run_as("claude", "s1", "start", now=at(9, 30))
        self.assertEqual((code, err), (0, ""), out)
        self.assertTrue(out.startswith(HEADER), out)
        self.assertIn("Form done; tests pass", out)
        self.assertNotIn("lease", out)
        self.assertEqual(self.lease()["session"], "s1")

    def test_one_tool_working_alone_sees_no_lease_output(self):
        start = self.run_as("claude", "s1", "start", now=at())
        status = self.run_as("claude", "s1", "status", now=at())
        self.assertEqual(start, status)
        self.assertEqual(self.run_as("claude", "s1", "start", "--brief", now=at())[1],
                         self.run_as("claude", "s1", "status", "--brief", now=at())[1])
        for minute, argv in enumerate((("note", "One"), ("note", "Two", "--next"), ("wrap", "Stopping"),
                                       ("note", "Back again"))):
            code, out, err = self.run_as("claude", "s1", *argv, now=at(minute + 1))
            self.assertEqual((code, err, len(out.splitlines())), (0, "", 1), out)
            self.assertNotIn("lease:", out)
        code, out, err = self.run_as("claude", "s1", "start", now=at(10))
        self.assertEqual((code, err), (0, ""))
        self.assertNotIn("lease", out)

    def test_two_sessions_starting_at_once_get_one_lease(self):
        def run(number):
            return subprocess.run([sys.executable, "-B", "-m", "shared_brain", "start", "--brief", "--by", "claude",
                                   "--session", f"s{number}"], cwd=self.site,
                                  env={**os.environ, HOME_ENV: str(self.brain.root),
                                       "PYTHONPATH": str(Path(__file__).resolve().parents[1])}, capture_output=True,
                                  text=True, timeout=120)

        with ThreadPoolExecutor(12) as pool:
            results = list(pool.map(run, range(12)))
        codes = sorted(r.returncode for r in results)
        self.assertEqual(codes, [0] + [6] * 11, [r.stderr for r in results])
        winner = next(n for n, r in enumerate(results) if r.returncode == 0)
        self.assertEqual(self.lease()["session"], f"s{winner}")
        self.assertEqual(self.journal_lines(), [])

    def test_a_tool_name_alone_is_not_ownership(self):
        self.run_as("claude", "s1", "start", now=at())
        code, _, err = self.run_as("claude", "s2", "note", "Mine too?", now=at(1))
        self.assertEqual(code, 6)
        self.assertIn("claude is active on site", err)
        before = self.files.lease.read_bytes()
        code, out, err = self.run_as(None, None, "start", now=at(2))
        self.assertEqual((code, err), (0, ""))
        self.assertIn("warning: no tool session is detected, so no lease was taken; pass --by and --session", out)
        self.assertEqual(self.files.lease.read_bytes(), before)
        self.assertEqual(self.run_as(None, None, "note", "Anonymous", now=at(2))[0], 2)
        self.assertEqual(self.run_as(None, None, "start", "--by", "claude", now=at(2))[0], 2)
        for bad in (("Claude Code", "s9"), ("claude", "two words")):
            code, _, err = self.run_as(None, None, "start", "--by", bad[0], "--session", bad[1], now=at(2))
            self.assertEqual(code, 2, err)
        self.assertEqual(self.files.lease.read_bytes(), before)
        self.assertEqual(self.run_as(None, None, "wrap", "Done", now=at(2))[0], 2)

    def test_the_lease_expires_thirty_minutes_after_its_last_use(self):
        base = at()
        for offset, expected in ((timedelta(minutes=29, seconds=59), 6), (timedelta(minutes=30), 0),
                                 (timedelta(minutes=30, seconds=1), 0)):
            with self.subTest(offset=offset):
                self.assertEqual(self.run_as("codex", "c1", "wrap", "Pause", now=base)[0], 0)
                self.assertEqual(self.run_as("claude", "s1", "start", now=base + timedelta(seconds=1))[0], 0)
                code, out, err = self.run_as("codex", "c1", "start", now=base + timedelta(seconds=1) + offset)
                self.assertEqual(code, expected, err)
                if expected:
                    self.assertIn("(last active 29 min ago)", err)
                else:
                    self.assertIn("warning: the lease of claude expired (last active 30 min ago); it may still be "
                                  "working", out)
                    self.assertEqual(self.lease()["session"], "c1")
                base += timedelta(hours=2)

    def test_noting_keeps_a_long_task_leased_and_an_expired_one_must_ask(self):
        self.run_as("claude", "s1", "start", now=at())
        self.assertEqual(self.run_as("claude", "s1", "note", "Half way", now=at(20))[0], 0)
        self.assertEqual(self.run_as("codex", "c1", "start", now=at(31))[0], 6)
        self.assertEqual(self.run_as("codex", "c1", "start", now=at(50))[0], 0)
        lines = len(self.journal_lines())
        code, _, err = self.run_as("claude", "s1", "note", "Done", now=at(52))
        self.assertEqual(code, 6)
        self.assertIn("codex is active on site (last active 2 min ago)", err)
        self.assertEqual(len(self.journal_lines()), lines)
        out = self.run_as("claude", "s1", "status", now=at(52))[1]
        self.assertIn("warning: lease: codex session c1 is active (last active 2 min ago); it was taken 2 min ago "
                      "and nothing was noted since", out)

    def test_a_wrong_clock_never_grants_the_lease(self):
        self.run_as("claude", "s1", "start", now=at(10))
        code, _, err = self.run_as("codex", "c1", "start", now=at())
        self.assertEqual(code, 6)
        self.assertIn("claude is active on site (last active 10 min in the future, so a clock is wrong)", err)
        self.assertEqual(self.run_as("codex", "c1", "wrap", "Done", now=at())[0], 6)
        out = self.run_as("codex", "c1", "status", now=at())[1]
        self.assertIn("warning: lease: claude session s1 was renewed 10 min in the future; a clock is wrong", out)
        self.assertEqual(self.run_as("claude", "s1", "note", "Clock went back", now=at())[0], 0)
        self.assertEqual(self.run_as("codex", "c1", "start", now=at(1))[0], 6)

    def test_a_broken_lease_file_is_corrupt_data_and_kept(self):
        self.run_as("claude", "s1", "start", now=at())
        good = self.lease()
        for broken in (self.files.lease.read_bytes()[:20], json.dumps({**good, "generation": "abc"}).encode(),
                       json.dumps({**good, "generation": 123}).encode(), b"\xff",
                       json.dumps({**good, "tool": "a\nb"}).encode(), json.dumps({**good, "session": ""}).encode()):
            with self.subTest(broken=broken):
                self.files.lease.write_bytes(broken)
                for argv in (("start",), ("note", "x"), ("wrap", "x")):
                    code, _, err = self.run_as("codex", "c1", *argv, now=at(1))
                    self.assertEqual(code, 4, err)
                self.assertEqual(self.files.lease.read_bytes(), broken)
                out = self.run_as("codex", "c1", "status", now=at(1))[1]
                self.assertIn("lease.json", out)
                self.assertEqual(self.run_as("codex", "c1", "check", now=at(1))[0], 4)
        os.rename(self.files.lease, self.files.folder / "lease.aside")
        self.assertEqual(self.run_as("codex", "c1", "start", now=at(2))[0], 0)

    def test_an_interrupted_start_shows_who_holds_the_lease(self):
        self.run_as("claude", "s1", "note", "First", now=at())
        self.run_as("claude", "s1", "wrap", "Stopping", now=at(1))
        kept = self.files.checkpoint.read_bytes()
        self.assertEqual(self.run_as("codex", "c1", "start", now=at(2))[0], 0)
        self.assertEqual(self.files.checkpoint.read_bytes(), kept)
        out = self.run_as("claude", "s1", "status", now=at(6))[1]
        self.assertIn("warning: lease: codex session c1 is active (last active 4 min ago); it was taken 4 min ago and "
                      "nothing was noted since", out)
        brief = self.run_as("claude", "s1", "status", "--brief", now=at(6))[1].splitlines()
        self.assertLessEqual(len(brief), 5)
        self.assertIn("lease: codex session c1 is active", brief[-1])
        out = self.run_as("claude", "s1", "status", now=at(40))[1]
        self.assertIn("warning: lease: codex session c1 expired (last active 38 min ago); it may still be working; it "
                      "was taken 38 min ago and nothing was noted since", out)

    def test_a_failed_wrap_up_keeps_the_lease(self):
        self.run_as("claude", "s1", "start", now=at())
        real = store.write_atomic

        def failing(path, text, **kwargs):
            if path == self.files.status:
                raise store.FileError(f"could not write {path}: disk full")
            return real(path, text, **kwargs)

        with mock.patch.object(store, "write_atomic", failing):
            code, _, err = self.run_as("claude", "s1", "wrap", "Done", now=at(1))
        self.assertEqual(code, 5)
        self.assertIn("disk full", err)
        self.assertFalse(self.lease()["released"])
        self.assertEqual(self.run_as("codex", "c1", "start", now=at(2))[0], 6)
        self.assertEqual(self.run_as("claude", "s1", "wrap", "Done", now=at(3))[0], 0)
        self.assertEqual(self.run_as("codex", "c1", "start", now=at(4))[0], 0)

    def test_a_takeover_needs_the_generation_that_holds_now(self):
        self.run_as("claude", "s1", "start", now=at())
        first = self.lease()["generation"]
        code, out, _ = self.run_as("claude", "s2", "start", "--take", "--from", first, now=at(1))
        self.assertEqual(code, 0)
        self.assertIn("warning: took over site from claude (last active 1 min ago)", out)
        second = self.lease()["generation"]
        code, _, err = self.run_as("codex", "c1", "start", "--take", "--from", first, now=at(2))
        self.assertEqual(code, 6)
        self.assertIn(f"the lease of site changed (now generation {second} by claude); nothing was taken", err)
        self.assertEqual(self.lease()["session"], "s2")
        self.assertEqual(self.run_as("codex", "c1", "start", "--take", "--from", second, now=at(3))[0], 0)
        self.assertEqual(self.run_as("claude", "s1", "note", "Still mine?", now=at(4))[0], 6)
        events = [json.loads(line) for line in self.files.lease_history.read_text(encoding="utf-8").splitlines()]
        self.assertEqual([e["event"] for e in events], ["take", "takeover", "takeover"])
        self.assertEqual(events[2]["from"], {"tool": "claude", "session": "s2", "generation": second})
        for argv in (("--take",), ("--from", second)):
            self.assertEqual(self.run_as("codex", "c1", "start", *argv, now=at(5))[0], 2)

    def test_a_write_stops_when_another_session_takes_the_lease_meanwhile(self):
        self.run_as("claude", "s1", "start", now=at())
        lines = len(self.journal_lines())
        real = checkpoint.take

        def taken_meanwhile(*args):
            store.update_lease(self.brain, "site", lambda current: store.leases.acquire(
                current, "codex", "c1", "site", at(1), take_from=current.generation), at(1))
            return real(*args)

        with mock.patch.object(checkpoint, "take", taken_meanwhile):
            code, _, err = self.run_as("claude", "s1", "note", "Late", now=at(1))
        self.assertEqual(code, 6)
        self.assertIn("the lease of site changed while this command ran (codex took it); nothing was written", err)
        self.assertEqual(len(self.journal_lines()), lines)

    def test_a_session_is_told_its_own_lease_expired_not_that_it_may_be_working(self):
        self.run_as("claude", "s1", "start", now=at())
        out = self.run_as("claude", "s1", "status", now=at(40))[1]
        self.assertIn("warning: lease: yours expired (last active 40 min ago); the next note renews it unless another "
                      "session takes it first", out)
        self.assertNotIn("may still be working", out)
        code, out, _ = self.run_as("claude", "s1", "start", now=at(40))
        self.assertEqual(code, 0)
        self.assertNotIn("lease", out)

    def test_a_lease_a_few_seconds_ahead_reads_as_now(self):
        self.run_as("claude", "s1", "start", now=at(0, 30))
        code, _, err = self.run_as("codex", "c1", "start", now=at())
        self.assertEqual(code, 6)
        self.assertIn("(last active 0 min ago)", err)

    def test_a_start_that_loses_the_lease_while_it_runs_fails(self):
        real = status.block

        def taken_meanwhile(*args, **kwargs):
            store.update_lease(self.brain, "site", lambda current: store.leases.acquire(
                current, "codex", "c1", "site", at(), take_from=current.generation), at())
            return real(*args, **kwargs)

        with mock.patch.object(status, "block", taken_meanwhile):
            code, out, err = self.run_as("claude", "s1", "start", now=at())
        self.assertEqual((code, out), (6, ""))
        self.assertIn("the lease of site changed while this command ran", err)

    def test_a_repeated_wrap_up_after_later_notes_keeps_the_lease(self):
        for argv in (("start",), ("wrap", "done"), ("start",), ("note", "second")):
            self.assertEqual(self.run_as("claude", "s1", *argv, now=at())[0], 0)
        code, _, err = self.run_as("claude", "s1", "wrap", "done", now=at())
        self.assertEqual(code, 2, err)
        self.assertIn("which later notes followed; the lease is kept", err)
        self.assertFalse(self.lease()["released"])
        self.assertEqual(self.run_as("codex", "c1", "start", now=at(1))[0], 6)

    def test_a_wrap_up_whose_checkpoint_failed_keeps_the_lease(self):
        self.run_as("claude", "s1", "start", now=at())
        real = store.write_atomic

        def failing(path, text, **kwargs):
            if path == self.files.checkpoint:
                raise store.FileError(f"could not write {path}: disk full")
            return real(path, text, **kwargs)

        with mock.patch.object(store, "write_atomic", failing):
            self.assertEqual(self.run_as("claude", "s1", "wrap", "done", "--op", "w1", now=at(1))[0], 5)
            code, _, err = self.run_as("claude", "s1", "wrap", "done", "--op", "w1", now=at(1))
        self.assertEqual(code, 5, err)
        self.assertFalse(self.lease()["released"])

    def test_a_wrap_up_retried_after_its_checkpoint_failed_releases_once_saved(self):
        self.test_a_wrap_up_whose_checkpoint_failed_keeps_the_lease()
        self.assertEqual(self.run_as("claude", "s1", "wrap", "done", "--op", "w1", now=at(1))[0], 0)
        self.assertTrue(self.lease()["released"])
        self.assertEqual(self.run_as("claude", "s1", "check", now=at(2))[0], 0)

    def test_a_wrap_up_retried_after_the_folder_changed_needs_a_new_one(self):
        self.test_a_wrap_up_whose_checkpoint_failed_keeps_the_lease()
        self.write("a.txt", "changed\n")
        code, _, err = self.run_as("claude", "s1", "wrap", "done", "--op", "w1", now=at(1))
        self.assertEqual(code, 2, err)
        self.assertIn("but the folder changed since; the lease is kept", err)
        self.assertFalse(self.lease()["released"])
        self.assertEqual(self.run_as("claude", "s1", "wrap", "done, after the change", now=at(2))[0], 0)
        self.assertTrue(self.lease()["released"])
        self.assertEqual(self.run_as("claude", "s1", "check", now=at(3))[0], 0)

    def test_a_repeated_wrap_up_after_the_folder_changed_keeps_the_lease(self):
        for argv in (("start",), ("wrap", "done"), ("start",)):
            self.assertEqual(self.run_as("claude", "s1", *argv, now=at())[0], 0)
        self.write("a.txt", "changed\n")
        code, _, err = self.run_as("claude", "s1", "wrap", "done", now=at())
        self.assertEqual(code, 2, err)
        self.assertFalse(self.lease()["released"])
        self.assertEqual(self.run_as("codex", "c1", "start", now=at(1))[0], 6)

    def test_a_start_stops_when_the_lease_changed_before_it_took_it(self):
        self.run_as("claude", "s1", "start", now=at())
        real = store.update_lease

        def taken_and_wrapped(brain, name, step, now):
            real(brain, name, lambda current: store.leases.acquire(
                current, "codex", "c1", name, now, take_from=current.generation), now)
            real(brain, name, lambda current: store.leases.release(current, "codex", "c1", name, now), now)
            return real(brain, name, step, now)

        with mock.patch("shared_brain.cli.update_lease", taken_and_wrapped):
            code, out, err = self.run_as("claude", "s1", "start", now=at(1))
        self.assertEqual((code, out), (6, ""))
        self.assertIn("the lease of site changed while this command ran (codex took it)", err)

    def test_a_clock_going_back_never_shortens_the_owners_lease(self):
        self.run_as("claude", "s1", "start", now=at())
        code, out, _ = self.run_as("claude", "s1", "start", now=at(-30, -1))
        self.assertEqual(code, 0)
        self.assertIn("warning: lease: yours was renewed 30 min in the future; a clock is wrong, so it is kept", out)
        self.assertEqual(out.count("a clock is wrong"), 1, out)
        code, out, _ = self.run_as("claude", "s1", "note", "Back in time", now=at(-30, -1))
        self.assertEqual(code, 0)
        self.assertIn("lease: this lease was last renewed", out)
        self.assertEqual(self.run_as("codex", "c1", "start", now=at())[0], 6)
        self.assertEqual(self.run_as("codex", "c1", "start", now=at(30))[0], 0)

    def test_a_repeated_wrap_up_restores_a_damaged_checkpoint_before_releasing(self):
        for argv in (("start",), ("wrap", "done"), ("start",)):
            self.assertEqual(self.run_as("claude", "s1", *argv, now=at())[0], 0)
        data = json.loads(self.files.checkpoint.read_text(encoding="utf-8"))
        self.files.checkpoint.write_text(json.dumps({**data, "entries": {}}), encoding="utf-8")
        self.assertEqual(self.run_as("claude", "s1", "check", now=at())[0], 1)
        self.assertEqual(self.run_as("claude", "s1", "wrap", "done", now=at())[0], 0)
        self.assertTrue(self.lease()["released"])
        self.assertEqual(self.run_as("claude", "s1", "check", now=at())[0], 0)

    def test_a_lease_change_that_cannot_be_logged_is_not_made(self):
        self.run_as("claude", "s1", "start", now=at())
        before = self.files.lease.read_bytes()
        os.rename(self.files.lease_history, self.files.folder / "history.aside")
        self.files.lease_history.mkdir()
        self.assertEqual(self.run_as("claude", "s1", "wrap", "done", now=at(1))[0], 5)
        self.assertEqual(self.files.lease.read_bytes(), before)
        generation = self.lease()["generation"]
        self.assertEqual(self.run_as("codex", "c1", "start", "--take", "--from", generation, now=at(2))[0], 5)
        self.assertEqual(self.files.lease.read_bytes(), before)
        self.assertEqual(self.run_as("claude", "s1", "note", "Still mine", now=at(3))[0], 0)

    def test_a_command_stops_when_the_lease_was_taken_and_released_after_it_began(self):
        for argv in (("start",), ("note", "Late"), ("wrap", "Late")):
            with self.subTest(argv=argv):
                self.run_as("claude", "s1", "start", now=at())
                lines = len(self.journal_lines())
                real = store.read_lease
                calls = []

                def taken_and_released(files):
                    if not calls:
                        calls.append(1)
                        store.update_lease(self.brain, "site", lambda current: store.leases.acquire(
                            current, "codex", "c1", "site", at(2), take_from=current.generation), at(2))
                        store.update_lease(self.brain, "site", lambda current: store.leases.release(
                            current, "codex", "c1", "site", at(3)), at(3))
                    return real(files)

                with mock.patch("shared_brain.cli.read_lease", taken_and_released):
                    code, out, err = self.run_as("claude", "s1", *argv, now=at(1))
                self.assertEqual((code, out), (6, ""))
                self.assertIn("was taken by codex after this command began", err)
                self.assertEqual(len(self.journal_lines()), lines)
                self.assertEqual(self.lease()["session"], "c1")
                self.run_as("codex", "c1", "wrap", "Handing back", now=at(4))

    def test_taking_over_a_released_lease_is_a_normal_start(self):
        self.run_as("claude", "s1", "start", now=at())
        self.run_as("claude", "s1", "wrap", "Done", now=at(1))
        code, out, _ = self.run_as("codex", "c1", "start", "--take", "--from", self.lease()["generation"], now=at(2))
        self.assertEqual(code, 0)
        self.assertNotIn("took over", out)

    def test_a_wrap_up_over_an_expired_lease_says_so(self):
        self.run_as("claude", "s1", "start", now=at())
        code, out, _ = self.run_as("codex", "c1", "wrap", "Tidied up", now=at(40))
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines()[1], "lease: the lease of claude had expired (last active 40 min ago); it may "
                                              "still be working")

    def test_a_takeover_begun_earlier_but_made_after_a_command_read_the_lease_stops_it(self):
        for argv in (("start",), ("note", "Late"), ("wrap", "Late")):
            with self.subTest(argv=argv):
                self.run_as("claude", "s1", "start")
                generation = self.lease()["generation"]
                began = datetime.now(timezone.utc)
                lines = len(self.journal_lines())
                real = store.read_lease

                def then_taken(files):
                    found = real(files)
                    store.update_lease(self.brain, "site", lambda current: store.leases.acquire(
                        current, "codex", "c1", "site", began, take_from=generation), began)
                    store.update_lease(self.brain, "site", lambda current: store.leases.release(
                        current, "codex", "c1", "site", datetime.now(timezone.utc)), datetime.now(timezone.utc))
                    return found

                with mock.patch("shared_brain.cli.read_lease", then_taken):
                    code, out, err = self.run_as("claude", "s1", *argv)
                self.assertEqual((code, out), (6, ""))
                self.assertIn("the lease of site changed while this command ran (codex took it)", err)
                self.assertEqual(len(self.journal_lines()), lines)

    def test_a_note_whose_index_update_fails_still_stands(self):
        self.run_as("claude", "s1", "start", now=at())
        self.brain.index_lock.unlink(missing_ok=True)
        self.brain.index_lock.mkdir()
        code, out, err = self.run_as("claude", "s1", "wrap", "Done", now=at(1))
        self.assertEqual((code, err), (0, ""))
        self.assertIn("warning: the note is saved but index.json could not be updated", out)
        self.assertTrue(self.lease()["released"])

    def test_check_reports_a_lease_renewed_in_the_future(self):
        self.run_as("claude", "s1", "note", "Now", now=at())
        self.run_as("claude", "s1", "start", now=at(10))
        code, out, _ = self.run_as("claude", "s1", "check", now=at())
        self.assertEqual(code, 1, out)
        self.assertIn("a clock is wrong", out)

    def test_a_note_after_another_tool_wrapped_up_says_so(self):
        self.run_as("claude", "s1", "note", "Mine", now=at())
        self.run_as("codex", "c1", "start", now=at(40))
        self.run_as("codex", "c1", "wrap", "Theirs", now=at(45))
        code, out, err = self.run_as("claude", "s1", "note", "Mine again", now=at(50))
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(out.splitlines()[1], f"lease: codex worked on site and wrapped up 5 min ago; read "
                                              f"{COMMAND} status before continuing")
