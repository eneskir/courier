import hashlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from shared_brain import install
from shared_brain.cli import main
from shared_brain.name import BLOCK_END, BLOCK_START, COMMAND, HOME_DIR_NAME, HOME_ENV

ROOT = Path(__file__).resolve().parent.parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


class InstallTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(os.path.realpath(folder.name))
        self.brain = self.root / "brain"
        self.tools = {"CLAUDE_CONFIG_DIR": str(self.root / "claude-config"), "CODEX_HOME": str(self.root / "codex-home"),
                      "USERPROFILE": str(self.root / "home"), "HOME": str(self.root / "home")}
        self.env = {HOME_ENV: str(self.brain), **self.tools}
        self.file = self.root / "rules" / "CLAUDE.md"

    def cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        code = main(list(argv), environ=self.env, stdin=io.StringIO(""), out=out, err=err)
        return code, out.getvalue(), err.getvalue()

    def install(self, *extra, verb="install", tool="claude"):
        return self.cli(verb, "--tool", tool, "--file", str(self.file), *extra)

    def test_install_reinstall_uninstall_leave_the_rest_byte_for_byte(self):
        cases = {"missing": None, "empty": b"", "lf": b"my rules\nline two\n", "no final newline": b"my rules",
                 "crlf": b"my rules\r\nline two", "blank line at end": b"my rules\n\n", "bom": b"\xef\xbb\xbfrules\n",
                 "only a newline": b"\n", "unicode": "kurallar: çay ğ\n".encode()}
        for name, content in cases.items():
            with self.subTest(name=name):
                self.file.parent.mkdir(exist_ok=True)
                if content is None:
                    self.file.unlink(missing_ok=True)
                else:
                    self.file.write_bytes(content)
                before = digest(self.file)
                self.assertEqual(self.install()[0], 0)
                text = self.file.read_bytes().decode("utf-8")
                self.assertEqual((text.count(BLOCK_START), text.count(BLOCK_END)), (1, 1))
                if content:
                    self.assertTrue(self.file.read_bytes().startswith(content))
                    if b"\r\n" in content:
                        self.assertNotIn("\n", text.replace("\r\n", ""))
                installed = digest(self.file)
                code, out, _ = self.install()
                self.assertEqual((code, digest(self.file)), (0, installed))
                self.assertIn("already installed", out)
                self.assertEqual(self.install(verb="uninstall")[0], 0)
                self.assertEqual(digest(self.file), before)

    def test_text_added_after_the_block_survives_uninstall(self):
        self.file.parent.mkdir()
        self.file.write_bytes(b"top\n")
        self.install()
        with open(self.file, "ab") as handle:
            handle.write(b"added later\n")
        self.install(verb="uninstall")
        self.assertEqual(self.file.read_bytes(), b"top\nadded later\n")

    def test_text_added_after_a_block_on_a_file_without_a_final_newline_stays_on_its_own_line(self):
        self.file.parent.mkdir()
        for start, added, after in ((b"Rule A", b"Rule B\n", b"Rule A\nRule B\n"),
                                    (b"Rule A\r\nline", b"Rule B\r\n", b"Rule A\r\nline\r\nRule B\r\n")):
            with self.subTest(start=start):
                self.file.write_bytes(start)
                self.install()
                with open(self.file, "ab") as handle:
                    handle.write(added)
                self.assertEqual(self.install(verb="uninstall")[0], 0)
                self.assertEqual(self.file.read_bytes(), after)

    def test_a_file_changed_while_installing_is_not_overwritten(self):
        self.file.parent.mkdir()
        real = install.read_text
        self.addCleanup(setattr, install, "read_text", real)

        def edited_meanwhile(path):
            text = real(path)
            path.write_bytes(b"mine\nsaved meanwhile\n")
            install.read_text = real
            return text

        for verb in ("install", "uninstall"):
            with self.subTest(verb=verb):
                self.file.write_bytes(b"mine\n")
                if verb == "uninstall":
                    self.assertEqual(self.install()[0], 0)
                install.read_text = edited_meanwhile
                code, _, err = self.install(verb=verb)
                self.assertNotEqual(code, 0)
                self.assertIn("changed while", err)
                self.assertEqual(self.file.read_bytes(), b"mine\nsaved meanwhile\n")

    def test_a_new_brain_path_updates_only_the_block(self):
        self.file.parent.mkdir()
        self.file.write_bytes(b"top\n")
        self.install()
        old = self.file.read_bytes()
        code, out, _ = self.cli("--home", str(self.root / "other"), "install", "--tool", "claude", "--file",
                                str(self.file))
        self.assertEqual(code, 0)
        self.assertIn("updated the block", out)
        self.assertIn((self.root / "other").as_posix(), self.file.read_text(encoding="utf-8"))
        self.assertNotEqual(self.file.read_bytes(), old)
        self.install(verb="uninstall")
        self.assertEqual(self.file.read_bytes(), b"top\n")

    def test_an_edited_or_broken_block_is_left_alone(self):
        self.file.parent.mkdir()
        self.file.write_bytes(b"top\n")
        self.install()
        good = self.file.read_text(encoding="utf-8")
        edited = good.replace("relay it", "relay it in French")
        block = good[good.index(BLOCK_START):]
        broken = {"edited": edited, "no end": good.replace(BLOCK_END + "\n", ""),
                  "two blocks": good + block, "end first": BLOCK_END + "\n" + BLOCK_START + "\n",
                  "no sum line": "\n".join(line for line in good.split("\n") if ":sum " not in line),
                  "indented markers": good.replace(BLOCK_START, "  " + BLOCK_START).replace(BLOCK_END, "  " + BLOCK_END),
                  "trailing spaces": good.replace(BLOCK_START, BLOCK_START + " ").replace(BLOCK_END, BLOCK_END + "  "),
                  "an extra start inside": good.replace(BLOCK_END, BLOCK_START + "\n" + BLOCK_END),
                  "in a tilde fence": "top\n~~~\n" + block + "~~~\n",
                  "in a backtick fence": "top\n```md\n" + block + "```\n",
                  "a shorter fence inside a longer one": "top\n~~~~\n~~~\n" + block + "~~~~\n",
                  "a fence after a bom": "\ufeff```\n" + block + "```\n",
                  "only the sum line edited": good.replace("join=1", "join=0"),
                  "in a fence between list fences": "- ~~~py\n  x\n  ~~~\n\n~~~\n" + block + "~~~\n\n- ~~~py\n  x\n  ~~~\n",
                  "in a quoted fence": "> ```\n" + block + "> ```\n",
                  "a quoted closer inside a fence": "~~~\n> ~~~\n" + block + "~~~\n> ~~~\n",
                  "a list closer inside a fence": "~~~\n- ~~~\n" + block + "~~~\n- ~~~\n",
                  "an indented closer inside a fence": "```\n    ```\n" + block + "```\n    ```\n",
                  "a quoted fence left without its quote": "> ~~~\nx\n> ~~~\n" + block,
                  "a list fence left unindented": "- ~~~\nx\n  ~~~\n" + block,
                  "a fence line put in the block": good.replace("relay it", "relay it\n~~~"),
                  "an indented example before a fence": "    ~~~\n~~~\n" + block + "    ~~~\n~~~\n",
                  "a no-break space after a closer": "~~~\n~~~\u00a0\n" + block + "~~~\n~~~\u00a0\n",
                  "a vertical tab after a closer": "~~~\n~~~\v\n" + block + "~~~\n~~~\v\n",
                  "a fence in an html block": "<details>\n```\n</details>\n\n```\n" + block + "```\n"}
        for name, text in broken.items():
            with self.subTest(name=name):
                self.file.write_text(text, encoding="utf-8", newline="")
                for verb in ("install", "uninstall"):
                    code, out, err = self.install(verb=verb)
                    self.assertEqual((code, out), (4, ""), err)
                    self.assertEqual(self.file.read_text(encoding="utf-8"), text)
                if name == "edited":
                    self.assertIn("was edited by hand, so it is left as it is", err)
                    code, _, err = self.install()
                    self.assertIn("+- \"where are we?\"", err)
                    self.assertIn("relay it in French", err)
                elif name == "a fence line put in the block":
                    self.assertIn("-~~~", self.install()[2])
                elif name == "only the sum line edited":
                    self.assertIn("+" + install.BLOCK_SUM, self.install()[2])
                elif name != "no sum line":
                    self.assertIn("line ", self.install()[2])

    def test_crlf_added_to_an_lf_file_still_lets_uninstall_restore_it(self):
        for reinstall in (False, True):
            with self.subTest(reinstall=reinstall):
                self.file.parent.mkdir(exist_ok=True)
                self.file.write_bytes(b"A")
                self.install()
                with open(self.file, "ab") as handle:
                    handle.write(b"Z\r\n")
                if reinstall:
                    self.assertEqual(self.install()[0], 0)
                self.assertEqual(self.install(verb="uninstall")[0], 0)
                self.assertEqual(self.file.read_bytes(), b"A\nZ\r\n")

    def test_an_unclosed_fence_after_the_block_is_refused(self):
        self.file.parent.mkdir()
        self.install()
        with open(self.file, "ab") as handle:
            handle.write(b"~~~md\n")
        text = self.file.read_bytes()
        for verb in ("install", "uninstall"):
            code, _, err = self.install(verb=verb)
            self.assertEqual(code, 4)
            self.assertIn("ends inside a code fence", err)
            self.assertEqual(self.file.read_bytes(), text)

    def test_a_file_ending_inside_a_code_fence_is_refused(self):
        self.file.parent.mkdir()
        for content in (b"~~~md\n", b"top\n```\ncode\n", b"- ~~~py\n  x\n  ~~~\n\n~~~\n"):
            with self.subTest(content=content):
                self.file.write_bytes(content)
                code, _, err = self.install()
                self.assertEqual(code, 4)
                self.assertIn("ends inside a code fence", err)
                self.assertEqual(self.file.read_bytes(), content)

    def test_a_fence_whose_end_is_unclear_is_refused(self):
        self.file.parent.mkdir()
        for content in (b"~~~\n> ~~~\n", b"> ```\n\n> ```\n", b"- ```\nx\n```\n", b"````\n```\n",
                        b"    ~~~\n~~~\n", "~~~\n~~~\u00a0\n".encode(), b"~~~\n> ```\n- ```\n~~~\n",
                        b"> ```\n> > ~~~\n> ```\n", b"  ```\nx\n  ```\n", b"<!-- x -->\n```\nx\n```\n",
                        b"paragraph\n2. ~~~\n   ~~~\n", b"paragraph\n2. text\n3. ~~~\n   ~~~\n", "\ufeff<!--\n~~~\n-->\n~~~\n".encode()):
            with self.subTest(content=content):
                self.file.write_bytes(content)
                for verb in ("install", "uninstall"):
                    code, _, err = self.install(verb=verb)
                    self.assertEqual(code, 4)
                    self.assertIn("where one ends is unclear", err)
                    self.assertEqual(self.file.read_bytes(), content)

    def test_line_breaks_changed_in_the_block_are_not_an_edit(self):
        self.file.parent.mkdir()
        self.file.write_bytes(b"")
        self.install()
        data = self.file.read_bytes()
        for changed in (data.replace(b"\n", b"\r\n", 1), data[:-1], data.replace(b"\n", b"\r\n")):
            with self.subTest(changed=changed[:20]):
                self.file.write_bytes(changed)
                self.assertEqual(self.install()[0], 0)
                self.assertIn(self.file.read_bytes(), (data, data.replace(b"\n", b"\r\n")))
                self.file.write_bytes(changed)
                self.assertEqual(self.install(verb="uninstall")[0], 0)
                self.assertFalse(self.file.exists() and self.file.read_bytes().strip())

    def test_a_lone_carriage_return_is_refused(self):
        self.file.parent.mkdir()
        for content in (b"top\r~~~\r\n", b"a\rb"):
            with self.subTest(content=content):
                self.file.write_bytes(content)
                for verb in ("install", "uninstall"):
                    code, _, err = self.install(verb=verb)
                    self.assertEqual(code, 4)
                    self.assertIn("carriage return without a line feed", err)
                    self.assertEqual(self.file.read_bytes(), content)

    def test_a_block_after_a_closed_fence_is_found(self):
        for content in (b"top\n```\ncode\n```\n", b"- ~~~py\n  x\n  ~~~\n", b"1. ```\n   x\n   ```\n",
                        b"> ~~~\n> x\n> ~~~\n", b"> - ```\n>   x\n>   ```\n", b"-   ```\n    x\n\n    ```\n",
                        b"1. step\n\n    ```sh\n    x\n    ```\n", b"<!-- x -->\ntext\n",
                        b"1. ~~~\n   x\n   ~~~\n", b"text\n\n2. ~~~\n   ~~~\n", b"a\r\n```\r\nb\r\n```\r\n"):
            with self.subTest(content=content):
                self.file.parent.mkdir(exist_ok=True)
                self.file.write_bytes(content)
                self.assertEqual(self.install()[0], 0)
                self.assertEqual(self.install()[0], 0)
                self.assertEqual(self.install(verb="uninstall")[0], 0)
                self.assertEqual(self.file.read_bytes(), content)

    def test_text_put_right_before_the_block_keeps_its_line_breaks(self):
        for content, inserted, expected in ((b"A", "P\n\n", b"A\n\nP\n\n"), (b"A\n", "P\n", b"A\n\nP\n"),
                                            (b"A\n\n", "P\n", b"A\n\nP\n")):
            with self.subTest(content=content):
                self.file.parent.mkdir(exist_ok=True)
                self.file.write_bytes(content)
                self.install()
                text = self.file.read_text(encoding="utf-8")
                at = text.index(BLOCK_START)
                self.file.write_text(text[:at] + inserted + text[at:], encoding="utf-8", newline="")
                self.assertEqual(self.install(verb="uninstall")[0], 0)
                self.assertEqual(self.file.read_bytes(), expected)

    def test_the_usual_files_and_the_codex_override(self):
        claude, codex = self.root / "claude-config", self.root / "codex-home"
        self.env.update({"CLAUDE_CONFIG_DIR": str(claude), "CODEX_HOME": str(codex)})
        self.assertEqual(self.cli("install", "--tool", "claude")[0], 0)
        self.assertEqual(self.cli("install", "--tool", "codex")[0], 0)
        self.assertIn(BLOCK_START, (claude / "CLAUDE.md").read_text(encoding="utf-8"))
        self.assertIn(BLOCK_START, (codex / "AGENTS.md").read_text(encoding="utf-8"))
        (codex / "AGENTS.override.md").write_text("override\n", encoding="utf-8")
        code, _, err = self.cli("install", "--tool", "codex")
        self.assertEqual(code, 2)
        self.assertIn("Codex reads", err)
        self.assertEqual(self.cli("install", "--tool", "codex", "--file", str(codex / "AGENTS.override.md"))[0], 0)
        for tool in ("claude",):
            self.assertEqual(self.cli("uninstall", "--tool", tool)[0], 0)
        self.assertFalse((claude / "CLAUDE.md").exists())
        self.assertEqual(self.cli("uninstall", "--tool", "codex", "--file", str(codex / "AGENTS.override.md"))[0], 0)
        self.assertEqual((codex / "AGENTS.override.md").read_text(encoding="utf-8"), "override\n")
        code, out, _ = self.cli("uninstall", "--tool", "claude")
        self.assertEqual(code, 0)
        self.assertIn("not installed", out)

    def test_the_block_names_a_command_that_runs_from_anywhere(self):
        self.install()
        line = next(l for l in self.file.read_text(encoding="utf-8").splitlines() if "` = " in l)
        command = line.split(" = ", 1)[1].split(" ")
        self.assertEqual(command[1:3], ["-I", (ROOT / "run.py").as_posix()])
        result = subprocess.run(command + ["check"], cwd=self.root, capture_output=True, text=True, timeout=60,
                                env={**{k: v for k, v in os.environ.items() if not k.startswith(("PYTHON", HOME_ENV))},
                                     **self.tools})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("checked 0 projects", result.stdout)

    def test_paths_with_spaces_are_quoted(self):
        lines = install.block_lines(install.launcher(self.root / "my brain", python="C:/Program Files/py/python.exe"))
        text = "\n".join(lines)
        self.assertIn('"C:/Program Files/py/python.exe" -I', text)
        self.assertIn('--home "', text)
        self.assertIn("In PowerShell, put `&` before it.", text)

    def test_paths_with_shell_characters_are_quoted_or_refused(self):
        text = "\n".join(install.block_lines(install.launcher(self.root / "A&B")))
        self.assertIn(f'--home "{(self.root / "A&B").as_posix()}"', text)
        for name in ("a$b", "a`b", 'a"b', "a“b", "a”b", "a„b"):
            with self.subTest(name=name), self.assertRaises(install.UsageError):
                install.launcher(self.root / name)

    def test_a_linked_file_is_named_and_left_alone(self):
        self.file.parent.mkdir()
        self.file.write_text("rules\n", encoding="utf-8")
        before = digest(self.file)
        for verb in ("install", "uninstall"):
            with self.subTest(verb=verb), mock.patch.object(install.os.path, "islink", return_value=True):
                code, _, err = self.install(verb=verb)
                self.assertEqual((code, digest(self.file)), (2, before))
                self.assertIn("is a link to", err)

    def test_a_path_with_a_line_break_is_refused(self):
        with self.assertRaises(install.UsageError):
            install.launcher("C:/notes\nnew line")

    def test_the_block_stays_small_and_its_size_is_reported(self):
        command = install.launcher(Path.home() / HOME_DIR_NAME)
        lines = install.block_lines(command)
        size = len(install.render(lines, "new", "\n").encode("utf-8"))
        self.assertLessEqual(size - len(command.encode("utf-8")), 569)  # The paths depend on the machine.
        self.assertIn("skip where a command says the folder is not in a project", lines[0])
        code, out, _ = self.install()
        self.assertEqual(code, 0)
        self.assertIn(f"the block is {self.file.stat().st_size} bytes", out)


class CheckInstallTest(unittest.TestCase):
    """check reads both tools' blocks and changes nothing."""

    cli = InstallTest.cli

    def setUp(self):
        InstallTest.setUp(self)
        self.files = {"claude": self.root / "claude-config" / "CLAUDE.md",
                      "codex": self.root / "codex-home" / "AGENTS.md"}

    def install_all(self):
        for tool in install.TOOLS:
            self.assertEqual(self.cli("install", "--tool", tool)[0], 0)

    def check(self):
        before = {tool: digest(path) for tool, path in self.files.items()}
        code, out, err = self.cli("check")
        self.assertEqual({tool: digest(path) for tool, path in self.files.items()}, before)
        return code, out, err

    def put(self, tool, lines):
        """A block install wrote, with these lines, as an older version or another interpreter would have."""
        self.files[tool].unlink(missing_ok=True)
        install.install(self.files[tool], lines)

    def test_a_clean_install_passes(self):
        self.install_all()
        self.assertEqual(self.check()[:2], (0, "checked 0 projects: no problems\n"))

    def test_nothing_installed_reads_as_not_installed(self):
        code, out, err = self.check()
        self.assertEqual((code, err), (0, ""))
        self.assertIn("not installed for any of claude, codex, gemini, qwen", out)

    def test_a_tool_present_without_the_block_is_a_note(self):
        self.assertEqual(self.cli("install", "--tool", "claude")[0], 0)
        (self.root / "home" / ".gemini").mkdir(parents=True)
        code, out, _ = self.check()
        self.assertEqual(code, 0, out)
        gemini = self.root / "home" / ".gemini" / "GEMINI.md"
        self.assertIn(f"gemini block: not installed in {gemini}; {COMMAND} install --tool gemini adds it", out)
        self.assertNotIn("qwen block", out)
        self.assertNotIn("claude block", out)

    def test_gemini_and_qwen_get_their_documented_files_and_other_tools_name_theirs(self):
        home = self.root / "home"
        for tool, path in (("gemini", home / ".gemini" / "GEMINI.md"), ("qwen", home / ".qwen" / "QWEN.md")):
            with self.subTest(tool=tool):
                code, out, _ = self.cli("install", "--tool", tool)
                self.assertEqual(code, 0)
                self.assertIn(str(path), out)
                self.assertIn(BLOCK_START, path.read_text(encoding="utf-8"))
        code, _, err = self.cli("install", "--tool", "other")
        self.assertEqual(code, 2)
        self.assertIn("--tool other needs --file", err)
        grok = self.root / "grok" / "AGENTS.md"
        self.assertEqual(self.cli("install", "--tool", "other", "--file", str(grok))[0], 0)
        self.assertIn(BLOCK_START, grok.read_text(encoding="utf-8"))

    def test_a_stale_block_is_flagged(self):
        self.install_all()
        lines = install.block_lines(install.launcher(os.path.abspath(self.brain)))
        self.put("codex", lines[:-1])
        code, out, _ = self.check()
        self.assertEqual(code, 1)
        self.assertIn(f"codex block: the block in {self.files['codex']} differs from what this version installs", out)
        self.assertNotIn("claude block", out)

    def test_a_missing_interpreter_or_launcher_is_flagged(self):
        self.install_all()
        gone = self.root / "gone" / "python.exe"
        self.put("claude", install.block_lines(install.launcher(os.path.abspath(self.brain), python=gone)))
        code, out, _ = self.check()
        self.assertEqual(code, 1)
        self.assertIn(f"claude block: the interpreter {gone.as_posix()} named in {self.files['claude']} does not exist",
                      out)
        self.assertEqual(out.count("does not exist"), 1)
        lines = install.block_lines(install.launcher(os.path.abspath(self.brain)))
        lines[1] = lines[1].replace(install.LAUNCHER.as_posix(), (self.root / "run.py").as_posix())
        self.put("claude", lines)
        self.assertIn("the launcher", self.check()[1])

    def test_a_block_for_another_brain_is_flagged(self):
        self.install_all()
        self.assertEqual(self.cli("--home", str(self.root / "other"), "install", "--tool", "codex")[0], 0)
        code, out, _ = self.check()
        self.assertEqual(code, 1)
        self.assertIn(f"codex block: the block in {self.files['codex']} names the brain {(self.root / 'other').as_posix()}",
                      out)

    def test_a_repeated_or_edited_block_is_flagged_without_a_crash(self):
        self.install_all()
        text = self.files["claude"].read_text(encoding="utf-8")
        self.files["claude"].write_text(text + "\n" + text, encoding="utf-8")
        self.files["codex"].write_text(self.files["codex"].read_text(encoding="utf-8").replace("wrap up", "finish"),
                                       encoding="utf-8")
        code, out, _ = self.check()
        self.assertEqual(code, 1)
        self.assertIn(f"claude block: the {COMMAND} block markers in", out)
        self.assertIn("repeated", out)
        self.assertIn(f"codex block: the {COMMAND} block in", out)
        self.assertIn("edited by hand", out)

    def test_codex_is_checked_in_the_override_it_reads(self):
        self.install_all()
        override = self.files["codex"].with_name("AGENTS.override.md")
        override.write_text("override\n", encoding="utf-8")
        code, out, _ = self.check()
        self.assertEqual(code, 1)
        self.assertIn(f"codex block: not installed in {override}, which Codex reads instead", out)


if __name__ == "__main__":
    unittest.main()
