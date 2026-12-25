"""Writes killed part way, run end to end through real processes.

A child process stops itself with os._exit, which skips every finally block and cleanup just as a kill
does, at the moment it is about to replace a chosen file. Everything after that is ordinary commands.
"""

import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

from shared_brain.name import HOME_ENV

ROOT = Path(__file__).resolve().parent.parent
KILLED = 137

# Runs the command line, but dies the moment it would replace the file named by STOP_BEFORE.
STOPPING_RUNNER = textwrap.dedent("""
    import os, sys
    sys.path.insert(0, sys.argv.pop(1))
    from shared_brain import store
    from shared_brain.cli import main
    real, stop = store.write_atomic, os.environ["STOP_BEFORE"]

    def write_atomic(path, text, expected=store.ANY):
        if path.name == stop:
            os._exit(%d)
        return real(path, text, expected)

    store.write_atomic = write_atomic
    sys.exit(main())
""" % KILLED)


class InterruptedTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.site = self.root / "site"
        self.site.mkdir()
        (self.site / "page.txt").write_text("one\n", encoding="utf-8")
        self.brain = self.root / "brain"
        self.runner = self.root / "stopping_runner.py"
        self.runner.write_text(STOPPING_RUNNER, encoding="utf-8")
        self.env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CODE_SESSION_ID", "CODEX_THREAD_ID")}
        self.env.update({HOME_ENV: str(self.brain), "PYTHONPATH": str(ROOT), "PYTHONIOENCODING": "utf-8",
                         "CLAUDE_CONFIG_DIR": str(self.root / "claude"), "CODEX_HOME": str(self.root / "codex"),
                         "USERPROFILE": str(self.root / "home"), "HOME": str(self.root / "home")})
        self.assertEqual(self.cli("init").returncode, 0)

    def cli(self, *argv, stop_before=None):
        if stop_before is None:
            command = [sys.executable, "-B", "-m", "shared_brain", *argv]
            env = self.env
        else:
            command = [sys.executable, "-B", str(self.runner), str(ROOT), *argv]
            env = {**self.env, "STOP_BEFORE": stop_before}
        return subprocess.run(command, cwd=self.site, env=env, capture_output=True, text=True, encoding="utf-8",
                              timeout=120)

    def as_tool(self, tool, session):
        return ("--by", tool, "--session", session)

    def project_file(self, name):
        return self.brain / "site" / name

    def journal_lines(self):
        return self.project_file("journal.jsonl").read_text(encoding="utf-8").splitlines()

    def test_the_next_tool_sees_the_plan_of_a_write_that_was_cut_off(self):
        me = ("--by", "claude", "--session", "s1")
        self.assertEqual(self.cli("note", *me, "--next", "Send the old draft").returncode, 0)
        self.assertEqual(self.cli("note", *me, "--next", "Send nothing", stop_before="STATUS.md").returncode, KILLED)
        shown = self.cli("start", *me).stdout
        self.assertIn("Send nothing", shown)
        self.assertNotIn("old draft", shown)
        next(self.brain.rglob("STATUS.md")).unlink()
        self.assertIn("Send nothing", self.cli("start", *me).stdout)

    def test_a_status_note_with_only_its_revision_line_deletes_nothing(self):
        me = ("--by", "claude", "--session", "s1")
        self.cli("note", *me, "Built the page")
        status = next(self.brain.rglob("STATUS.md"))
        marker = [line for line in status.read_text(encoding="utf-8").splitlines() if line.startswith("<!--")]
        status.write_text(marker[0] + "\n", encoding="utf-8")
        self.assertEqual(self.cli("note", *me, "Checked the page").returncode, 0)
        self.assertIn("Built the page", status.read_text(encoding="utf-8"))

    def test_the_status_note_of_another_project_is_refused(self):
        me = ("--by", "claude", "--session", "s1")
        self.cli("note", *me, "Built the page")
        status = next(self.brain.rglob("STATUS.md"))
        for marker in ("", "<!-- rev 000000000000 +00:00 -->\n"):
            status.write_text(f"# shop\n{marker}\n- a line of the shop\n", encoding="utf-8")
            result = self.cli("note", *me, "Checked the page")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("another project", result.stderr)
        self.assertNotIn("a line of the shop", (status.parent / "journal.jsonl").read_text(encoding="utf-8"))

    def test_a_project_whose_parent_folder_was_renamed(self):
        old, new = self.root / "work", self.root / "archive"
        (old / "shop").mkdir(parents=True)
        self.site = old / "shop"
        self.assertEqual(self.cli("init").returncode, 0)
        old.rename(new)
        self.site = new / "shop"
        self.assertEqual(self.cli("init", "--name", "shop").returncode, 0)
        (old / "shop").mkdir(parents=True)
        self.site = old / "shop"
        self.assertEqual(self.cli("init", "--name", "other").returncode, 0)

    def test_a_new_project_in_the_old_place_of_a_moved_one(self):
        me = ("--by", "claude", "--session", "s1")
        self.cli("note", *me, "Built the page")
        moved = self.root / "moved"
        self.site.rename(moved)
        self.site.mkdir()
        self.assertNotEqual(self.cli("init", "--name", "other").returncode, 0)  # still known as the place of site
        self.site.rmdir()
        place, self.site = self.site, moved
        self.assertEqual(self.cli("init", "--name", "site").returncode, 0)
        self.site = place
        self.site.mkdir()
        self.assertEqual(self.cli("init", "--name", "other").returncode, 0)
        self.cli("note", *me, "Step of the other project")
        self.assertNotIn("other project", (self.brain / "site" / "STATUS.md").read_text(encoding="utf-8"))

    def test_a_note_killed_before_the_status_note_is_replaced(self):
        claude = self.as_tool("claude", "s1")
        self.assertEqual(self.cli("note", "first step", *claude).returncode, 0)
        before = self.project_file("STATUS.md").read_text(encoding="utf-8")

        killed = self.cli("note", "Header fixed", "--op", "op-1", *claude, stop_before="STATUS.md")
        self.assertEqual(killed.returncode, KILLED)
        self.assertEqual(killed.stdout, "")
        # The journal holds the note whole; STATUS.md is the one from before, never half written.
        self.assertEqual(len(self.journal_lines()), 2)
        self.assertIn("Header fixed", self.journal_lines()[-1])
        self.assertEqual(self.project_file("STATUS.md").read_text(encoding="utf-8"), before)
        self.assertEqual(list(self.project_file("STATUS.md").parent.glob(".*.tmp")), [])

        brief = self.cli("status", "--brief")
        self.assertEqual(brief.returncode, 0, brief.stderr)
        self.assertIn("last: Header fixed (claude,", brief.stdout)
        check = self.cli("check", "site")
        self.assertEqual(check.returncode, 1, check.stdout)
        self.assertIn("checkpoint.json belongs to another note", check.stdout)

        retried = self.cli("note", "Header fixed", "--op", "op-1", *claude)
        self.assertEqual(retried.returncode, 0, retried.stderr)
        self.assertIn("already noted earlier", retried.stdout)
        self.assertEqual(len(self.journal_lines()), 2)
        status = self.project_file("STATUS.md").read_text(encoding="utf-8")
        self.assertEqual(status.count("Header fixed"), 1)
        self.assertIn("\nfresh: nothing changed after the last checkpoint", self.cli("status").stdout)

        other = self.cli("note", "Footer fixed", "--op", "op-1", *claude)
        self.assertEqual(other.returncode, 2)
        self.assertIn("already used for a different note", other.stderr)
        self.assertEqual(len(self.journal_lines()), 2)
        self.assertNotIn("Footer fixed", self.project_file("STATUS.md").read_text(encoding="utf-8"))

        check = self.cli("check", "site")
        self.assertEqual(check.returncode, 0, check.stdout)

    def test_a_wrap_up_killed_before_releasing_keeps_the_lease(self):
        claude, codex = self.as_tool("claude", "s1"), self.as_tool("codex", "t1")
        self.assertEqual(self.cli("start", *claude).returncode, 0)

        killed = self.cli("wrap", "Header done, footer next", *claude, stop_before="lease.json")
        self.assertEqual(killed.returncode, KILLED)
        self.assertIn("Header done, footer next", self.journal_lines()[-1])

        refused = self.cli("start", *codex)
        self.assertEqual(refused.returncode, 6, refused.stderr)
        self.assertIn("claude is active on site", refused.stderr)
        generation = refused.stderr.rsplit("--from ", 1)[1].split()[0]

        taken = self.cli("start", "--take", "--from", generation, *codex)
        self.assertEqual(taken.returncode, 0, taken.stderr)
        self.assertIn("took over site from claude", taken.stdout)
        self.assertIn("Header done, footer next", taken.stdout)
        late = self.cli("note", "still here", *claude)
        self.assertEqual(late.returncode, 6, late.stderr)
        self.assertIn("codex is active on site", late.stderr)

    def test_a_checkpoint_is_stale_for_the_other_tool_after_files_change(self):
        self.assertEqual(self.cli("wrap", "Page drafted", *self.as_tool("codex", "t1")).returncode, 0)
        fresh = self.cli("status")
        self.assertIn("\nfresh: nothing changed after the last checkpoint", fresh.stdout)

        (self.site / "page.txt").write_text("two\n", encoding="utf-8")
        started = self.cli("start", *self.as_tool("claude", "s2"))
        self.assertEqual(started.returncode, 0, started.stderr)
        self.assertRegex(started.stdout, r"\nstale: [^\n]*page\.txt[^\n]*; verify before trusting the note\n")
        self.assertIn("note --correction", started.stdout)
        self.assertEqual(self.cli("check", "site").returncode, 1)


if __name__ == "__main__":
    unittest.main()
