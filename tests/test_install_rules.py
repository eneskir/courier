"""install --with-rules: the index in the block, the rule files read from the checkout."""

import io
import os
import tempfile
import unittest
from pathlib import Path

from shared_brain import install
from shared_brain.cli import main
from shared_brain.name import BLOCK_START, COMMAND, HOME_ENV

INDEX_TEXT = "# Rules index\n\nRead `a.md` before acting.\n\n## Triggers\n- Code: `a.md`.\n- Text: `b.md`.\n"
RULES_BLOCK_MAX = 3100


class RulesInstallTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(os.path.realpath(folder.name))
        self.brain = self.root / "brain"
        self.env = {HOME_ENV: str(self.brain), "CLAUDE_CONFIG_DIR": str(self.root / "claude-config"),
                    "CODEX_HOME": str(self.root / "codex-home"), "USERPROFILE": str(self.root / "home"),
                    "HOME": str(self.root / "home")}
        self.files = {"claude": self.root / "claude-config" / "CLAUDE.md",
                      "codex": self.root / "codex-home" / "AGENTS.md",
                      "gemini": self.root / "home" / ".gemini" / "GEMINI.md",
                      "qwen": self.root / "home" / ".qwen" / "QWEN.md"}
        self.pack = self.root / "checkout" / "rules"
        self.pack.mkdir(parents=True)
        self.write_pack(INDEX_TEXT)
        self.addCleanup(setattr, install, "PACK", install.PACK)
        install.PACK = self.pack

    def write_pack(self, index, files=("a.md", "b.md")):
        for path in self.pack.glob("*.md"):
            path.unlink()
        (self.pack / install.INDEX).write_text(index, encoding="utf-8", newline="")
        for name in files:
            (self.pack / name).write_text(f"Rule in {name}.\n", encoding="utf-8", newline="")

    def cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        code = main(list(argv), environ=self.env, stdin=io.StringIO(""), out=out, err=err)
        return code, out.getvalue(), err.getvalue()

    def install(self, *extra, tool="claude", verb="install"):
        return self.cli(verb, "--tool", tool, *extra)

    def block(self, tool="claude"):
        text = self.files[tool].read_text(encoding="utf-8")
        return text[text.index(BLOCK_START):]

    def test_every_tool_gets_the_index_in_its_block_naming_the_checkout(self):
        for tool in install.TOOLS:
            with self.subTest(tool=tool):
                code, out, err = self.install("--with-rules", tool=tool)
                self.assertEqual(code, 0, err)
                self.assertIn(f"the tool reads the rule files from {self.pack}", out)
                self.assertIn("of them rules", out)
                block = self.block(tool)
                self.assertIn(f"## Rules (the files named below are in {self.pack.as_posix()})", block)
                self.assertIn("Read `a.md` before acting.", block)
                self.assertNotIn("# Rules index", block)

    def test_nothing_is_written_outside_the_instruction_file(self):
        before = sorted(path.name for path in self.pack.iterdir())
        self.assertEqual(self.install("--with-rules")[0], 0)
        self.assertFalse(self.brain.exists())
        self.assertEqual(sorted(path.name for path in self.pack.iterdir()), before)

    def test_installing_again_changes_nothing(self):
        self.install("--with-rules")
        before = self.files["claude"].read_bytes()
        code, out, _ = self.install("--with-rules")
        self.assertEqual(code, 0)
        self.assertIn("already installed", out)
        self.assertEqual(self.files["claude"].read_bytes(), before)

    def test_a_plain_reinstall_keeps_the_rules(self):
        self.install("--with-rules")
        before = self.files["claude"].read_bytes()
        code, out, _ = self.install()
        self.assertEqual(code, 0)
        self.assertIn("already installed", out)
        self.assertEqual(self.files["claude"].read_bytes(), before)

    def test_a_plain_install_refreshes_a_stale_rules_section(self):
        self.install("--with-rules")
        self.write_pack(INDEX_TEXT.replace("before acting", "first"))
        self.assertEqual(self.cli("check")[0], 1)
        code, out, _ = self.install()
        self.assertEqual(code, 0)
        self.assertIn("updated the block", out)
        self.assertIn("Read `a.md` first.", self.block())
        self.assertNotIn("Read `a.md` before acting.", self.block())
        self.assertEqual(self.cli("check")[:2], (0, "checked 0 projects: no problems\n"))

    def test_an_edited_rules_line_in_the_block_is_refused_with_a_diff(self):
        self.install("--with-rules")
        text = self.files["claude"].read_text(encoding="utf-8")
        edited = text.replace("Read `a.md` before acting.", "Read `a.md` never.")
        self.files["claude"].write_text(edited, encoding="utf-8", newline="")
        for verb in ("install", "uninstall"):
            code, out, err = self.install("--with-rules", verb=verb) if verb == "install" else self.install(verb=verb)
            self.assertEqual((code, out), (4, ""))
            self.assertEqual(self.files["claude"].read_text(encoding="utf-8"), edited)
        self.assertIn("was edited by hand, so it is left as it is", err)
        self.assertIn("+Read `a.md` before acting.", self.install("--with-rules")[2])

    def test_uninstall_removes_the_block_and_says_nothing_about_rules(self):
        self.install("--with-rules")
        code, out, _ = self.install(verb="uninstall")
        self.assertEqual(code, 0)
        self.assertFalse(self.files["claude"].exists())
        self.assertNotIn("rule", out)
        self.assertTrue((self.pack / install.INDEX).is_file())

    def test_check_reports_a_block_whose_rules_are_stale(self):
        self.install("--with-rules")
        self.write_pack(INDEX_TEXT.replace("before acting", "first"))
        code, out, _ = self.cli("check")
        self.assertEqual(code, 1)
        self.assertIn(f"claude block: the rules in the block in {self.files['claude']} are stale, since they differ "
                      f"from {self.pack / install.INDEX}; {COMMAND} install --tool claude refreshes them", out)

    def test_check_reports_a_rules_folder_that_is_gone(self):
        self.install("--with-rules")
        for path in self.pack.iterdir():
            path.unlink()
        self.pack.rmdir()
        code, out, _ = self.cli("check")
        self.assertEqual(code, 1)
        self.assertIn(f"claude block: {self.files['claude']} names the rules folder {self.pack}, which has no "
                      f"{install.INDEX}; that tool reads no rule file until the checkout is back where the block says",
                      out)

    def test_check_notes_rule_files_an_older_version_left_in_the_brain(self):
        self.install("--with-rules")
        left = self.brain.joinpath(*install.LEFTOVER).parent
        left.mkdir(parents=True)
        self.brain.joinpath(*install.LEFTOVER).write_text('{"files": {}}\n', encoding="utf-8", newline="")
        (left / "a.md").write_text("old copy\n", encoding="utf-8", newline="")
        code, out, _ = self.cli("check")
        self.assertIn(f"the rule files in {left} are left from an older version, which copied them into the brain; "
                      "nothing reads them now and they are yours to delete", out)
        self.assertEqual(code, 1)
        self.assertTrue((left / "a.md").is_file())
        self.assertTrue(self.brain.joinpath(*install.LEFTOVER).is_file())

    def test_an_index_line_that_would_break_the_block_is_refused(self):
        for line in ("```py", "<details>", BLOCK_START):
            with self.subTest(line=line):
                self.write_pack(f"# Rules index\n\n{line}\n")
                code, out, err = self.install("--with-rules")
                self.assertEqual((code, out), (4, ""))
                self.assertIn("a block cannot carry", err)
                self.assertFalse(self.files["claude"].exists())

    def test_without_the_flag_the_block_is_what_it_was_before_rules_existed(self):
        code, out, _ = self.install()
        self.assertEqual(code, 0)
        core = install.block_lines(install.launcher(str(self.brain)))
        self.assertEqual(self.files["claude"].read_bytes(), install.render(core, "new", "\n").encode("utf-8"))
        self.assertIn(f"the block is {self.files['claude'].stat().st_size} bytes", out)
        self.assertNotIn("rules", out)


class RealPackTest(unittest.TestCase):
    """The pack this version ships, as the block carries it."""

    def test_the_rules_section_stays_small_and_repeats_the_index(self):
        lines = install.rules_lines()
        self.assertLessEqual(install.size_of(lines), RULES_BLOCK_MAX)
        index = (install.PACK / install.INDEX).read_text(encoding="utf-8")
        self.assertEqual(lines[1:], index.splitlines()[2:])
        self.assertEqual(lines[0], f"## Rules (the files named below are in {install.PACK.as_posix()})")

    def test_the_rules_folder_sits_beside_the_launcher_the_block_names(self):
        self.assertEqual(install.PACK.parent, install.LAUNCHER.parent)
        self.assertTrue((install.PACK / install.INDEX).is_file())

    def test_a_folder_holding_a_bracket_is_read_back_from_the_block(self):
        folder = Path("C:/a)b/rules") if os.name == "nt" else Path("/a)b/rules")
        lines = install.rules_lines(folder, text=INDEX_TEXT)
        self.assertEqual(install._rules_folder(lines), folder)


if __name__ == "__main__":
    unittest.main()
