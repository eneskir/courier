import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from shared_brain import store
from shared_brain.cli import main
from shared_brain.index import parse_index
from shared_brain.name import COMMAND, HOME_ENV
from shared_brain.records import CHECKPOINT_SCOPES, Checkpoint, new_record
from shared_brain.store import SecretError, write

ROOT = Path(__file__).resolve().parent.parent


class CliTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.site = self.root / "site"
        self.site.mkdir()
        self.brain = store.Brain(self.root / "brain")
        self.env = {HOME_ENV: str(self.brain.root), "CLAUDE_CODE_SESSION_ID": "s1"}
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.site)

    def run_cli(self, *argv, env=None, stdin=""):
        out, err = io.StringIO(), io.StringIO()
        code = main(list(argv), environ=self.env if env is None else env, stdin=io.StringIO(stdin), out=out, err=err)
        return code, out.getvalue(), err.getvalue()

    def status(self):
        return self.brain.project("site").status.read_text(encoding="utf-8")

    def test_note_prints_one_line_and_lands_in_now(self):
        self.run_cli("init")
        code, out, err = self.run_cli("note", "Header", "fixed")
        self.assertEqual((code, err, out.count("\n")), (0, "", 1))
        self.assertRegex(self.status(), r"## Now\n- \d{4}-\d\d-\d\d \d\d:\d\d claude: Header fixed\n")

    def test_codex_is_detected(self):
        self.run_cli("init")
        self.run_cli("note", "Done", env={HOME_ENV: str(self.brain.root), "CODEX_THREAD_ID": "t1"})
        self.assertIn(" codex: Done\n", self.status())

    def test_hermes_is_detected_and_tools_without_a_session_id_are_told_what_to_pass(self):
        self.run_cli("init")
        home = {HOME_ENV: str(self.brain.root)}
        for tool, variable in (("gemini", "GEMINI_CLI"), ("qwen", "QWEN_CODE")):
            with self.subTest(tool=tool):
                code, out, err = self.run_cli("note", "x", env={**home, variable: "1"})
                self.assertEqual((code, out), (2, ""))
                self.assertIn(f"{tool} gives no session id; pass --by {tool} --session ID", err)
        self.assertEqual(self.run_cli("note", "Done", env={**home, "HERMES_SESSION_ID": "h1"})[0], 0)
        self.assertIn(" hermes: Done\n", self.status())
        self.assertEqual(self.run_cli("wrap", "Hermes stops", env={**home, "HERMES_SESSION_ID": "h1"})[0], 0)
        code, _, err = self.run_cli("note", "Gemini goes on", "--by", "gemini", "--session", "s9",
                                    env={**home, "GEMINI_CLI": "1"})
        self.assertEqual(code, 0, err)
        self.assertIn(" gemini: Gemini goes on\n", self.status())

    def test_writer_is_never_guessed(self):
        self.run_cli("init")
        home = {HOME_ENV: str(self.brain.root)}
        cases = {
            "no tool": (home, ()),
            "both tools": ({**self.env, "CODEX_THREAD_ID": "t1"}, ()),
            "empty --by": (home, ("--by", "", "--session", "s")),
            "--by alone": (home, ("--by", "claude")),
            "--session alone": (home, ("--session", "s")),
            "the user as a tool": (home, ("--by", "user", "--session", "s")),
            "bad tool name": (home, ("--by", "Claude Code", "--session", "s")),
        }
        for name, (env, extra) in cases.items():
            with self.subTest(case=name):
                code, out, err = self.run_cli("note", "x", *extra, env=env)
                self.assertEqual((code, out), (2, ""))
                self.assertNotIn("Traceback", err)
        self.assertNotIn(": x\n", self.status())

    def test_usage_errors_exit_2_without_traceback(self):
        self.run_cli("init")
        for argv in [(), ("note", "--answer"), ("note", "--answer", "", "oops"), ("note", "--next", "--question", "x"), ("nope",), ("note",)]:
            with self.subTest(argv=argv):
                code, out, err = self.run_cli(*argv)
                self.assertEqual(code, 2)
                self.assertTrue(err.startswith(f"{COMMAND}: "))
                self.assertNotIn("Traceback", err)

    def test_explicit_writer(self):
        self.run_cli("init")
        code, _, _ = self.run_cli("note", "Done", "--by", "gemini", "--session", "g1", env={HOME_ENV: str(self.brain.root)})
        self.assertEqual(code, 0)
        self.assertIn(" gemini: Done\n", self.status())

    def test_standard_input(self):
        self.run_cli("init")
        self.run_cli("note", "--dead-end", stdin="Tried caching\nit broke the header\n")
        self.run_cli("note", "--next", stdin="Write tests\n\nShip\n")
        self.assertIn(" claude (dead end): Tried caching it broke the header\n", self.status())
        self.assertRegex(self.status(), r"## Next \(.*\)\n- Write tests\n- Ship\n")

    def test_answer_by_question_id(self):
        self.run_cli("init")
        self.run_cli("note", "--question", "Which font?")
        short = next(line for line in self.status().splitlines() if "[q:" in line).split("[q:")[1][:6]
        code, _, _ = self.run_cli("note", "--answer", f"[q:{short}]", "Inter")
        self.assertEqual(code, 0)
        self.assertNotIn("Which font?", self.status().split("## Questions")[1].split("##")[0])
        self.assertEqual(self.run_cli("note", "--answer", "[q:ffffff]", "x")[0], 2)

    def test_folder_outside_any_project(self):
        code, _, err = self.run_cli("note", "x")
        self.assertEqual(code, 2)
        self.assertIn("init", err)

    def test_init_again_keeps_edits_and_identity(self):
        self.run_cli("init")
        self.run_cli("note", "Header fixed")
        status = self.brain.project("site").status
        status.write_text(self.status().replace("<!-- rev", "- my own line\n<!-- rev"), encoding="utf-8")
        first = parse_index(self.brain.index_path.read_text(encoding="utf-8"))
        for _ in range(2):
            code, out, _ = self.run_cli("init")
            self.assertEqual(code, 0)
            self.assertIn("already registered", out)
        self.assertEqual(parse_index(self.brain.index_path.read_text(encoding="utf-8")).keys(), first.keys())
        self.assertEqual(self.status().count("- my own line\n"), 1)
        self.assertIn("Header fixed", self.status())

    def test_heading_added_to_a_fresh_note_is_kept(self):
        self.run_cli("init")
        status = self.brain.project("site").status
        status.write_text(self.status() + "# KEEP THIS HEADING\nKEEP BODY\n", encoding="utf-8")
        self.run_cli("note", "hello")
        self.assertIn("# KEEP THIS HEADING\nKEEP BODY\n", self.status())
        self.assertEqual(self.status().count("# site\n"), 1)

    def test_repeated_heading_added_to_a_fresh_note_is_kept(self):
        self.run_cli("init")
        status = self.brain.project("site").status
        status.write_text(self.status().replace("<!-- rev", "## Next\nKEEP BODY\n<!-- rev"), encoding="utf-8")
        self.run_cli("note", "hello")
        self.assertIn("## Next\nKEEP BODY\n", self.status().split("## From the user")[1])

    def test_corrupt_journal_exits_4_and_changes_nothing(self):
        self.run_cli("init")
        self.run_cli("note", "one")
        files = self.brain.project("site")
        files.journal.write_bytes(b"{broken\n" + files.journal.read_bytes())
        before = {p.name: p.read_bytes() for p in files.folder.iterdir()}
        code, _, err = self.run_cli("note", "two")
        self.assertEqual(code, 4)
        self.assertIn("journal line 1", err)
        self.assertEqual({p.name: p.read_bytes() for p in files.folder.iterdir()}, before)

    def test_corrupt_index_exits_4_before_writing_anything(self):
        self.run_cli("init")
        self.run_cli("note", "one")
        files = self.brain.project("site")
        index = self.brain.index_path.read_text(encoding="utf-8")
        self.brain.index_path.write_text(index.replace('"paths": [', '"paths": ["\\ud800", '), encoding="utf-8")
        before = {p.name: p.read_bytes() for p in files.folder.iterdir()}
        code, _, err = self.run_cli("note", "--project", "site", "after")
        self.assertEqual(code, 4)
        self.assertNotIn("Traceback", err)
        self.assertEqual({p.name: p.read_bytes() for p in files.folder.iterdir()}, before)

    def test_time_outside_the_supported_years_exits_4_before_writing(self):
        self.run_cli("init")
        self.run_cli("note", "first")
        files = self.brain.project("site")
        journal = files.journal.read_text(encoding="utf-8")
        at = journal.split('"at":"')[1].split('"')[0]
        files.journal.write_text(journal.replace(at, "9999-12-31T23:59:59.000000Z"), encoding="utf-8")
        files.status.write_text("", encoding="utf-8")
        before = {p.name: p.read_bytes() for p in files.folder.iterdir()}
        code, _, err = self.run_cli("note", "another")
        self.assertEqual(code, 4)
        self.assertNotIn("Traceback", err)
        self.assertEqual({p.name: p.read_bytes() for p in files.folder.iterdir()}, before)

    def test_relative_checkout_path_in_the_index_exits_4(self):
        self.run_cli("init")
        index = self.brain.index_path.read_text(encoding="utf-8")
        start = index.index('"paths": [') + len('"paths": [')
        end = index.index("]", start)
        self.brain.index_path.write_text(index[:start] + '"."' + index[end:], encoding="utf-8")
        (self.root / "other").mkdir()
        os.chdir(self.root / "other")
        code, _, err = self.run_cli("note", "unrelated")
        self.assertEqual(code, 4)
        self.assertNotIn("Traceback", err)
        self.assertFalse(self.brain.project("site").journal.exists())

    def brain_snapshot(self):
        return {str(p.relative_to(self.brain.root)): p.read_bytes()
                for p in sorted(self.brain.root.rglob("*")) if p.is_file()}

    def assert_refused_as_secret(self, fake, *argv, stdin=""):
        before = self.brain_snapshot()
        code, out, err = self.run_cli(*argv, stdin=stdin)
        self.assertEqual((code, out), (3, ""))
        self.assertIn("****", err)
        self.assertNotIn(fake[4:] if len(fake) >= 16 else fake, err)
        self.assertEqual(self.brain_snapshot(), before)

    def test_secret_in_a_note_is_refused_and_nothing_changes(self):
        self.run_cli("init")
        self.run_cli("note", "first")
        fake = "gh" + "p_" + "A1b2C3d4" * 5
        self.assert_refused_as_secret(fake, "note", f"pushed with {fake}")
        self.assert_refused_as_secret(fake, "note", "--next", "ship", f"rotate {fake}")
        self.assert_refused_as_secret(fake, "note", "--dead-end", stdin=f"tried {fake}\n")

    def test_secret_typed_into_the_status_note_is_refused_and_nothing_changes(self):
        self.run_cli("init")
        self.run_cli("note", "first")
        fake = "AK" + "IA" + "ABCDEFGH12345678"
        status = self.brain.project("site").status
        status.write_text(self.status().replace("<!-- rev", f"key {fake}\n<!-- rev"), encoding="utf-8")
        self.assert_refused_as_secret(fake, "note", "second")
        self.assertIn("STATUS.md", self.run_cli("note", "second")[2])

    def test_secret_in_a_project_name_is_refused(self):
        fake = "sk" + "-proj-" + "Zx9Yw8Vu7Ts6Rq5Po4Nm3Lk2"
        (self.root / "other").mkdir()
        self.assert_refused_as_secret(fake, "init", str(self.root / "other"), "--name", fake)
        self.assertFalse(self.brain.index_path.exists())

    def test_secret_wins_over_a_length_error(self):
        self.run_cli("init")
        fake = "gh" + "p_" + "A1b2C3d4" * 5
        self.assert_refused_as_secret(fake, "note", "x" * 300 + " " + fake)
        self.assert_refused_as_secret(fake, "note", stdin="x" * 300 + " " + fake + "\n")
        status = self.brain.project("site").status
        status.write_text(self.status().replace("<!-- rev", fake + " " + "x" * 70000 + "\n<!-- rev"),
                          encoding="utf-8")
        self.assert_refused_as_secret(fake, "note", "second")

    def test_secret_in_any_argument_is_refused_before_parsing(self):
        self.run_cli("init")
        self.run_cli("note", "--op", "op1", "first")
        fake = "gh" + "p_" + "A1b2C3d4" * 5
        for argv in [("note", "--op", fake, "safe"), ("note", "--by", fake, "--session", "abc", "safe"),
                     ("note", "--by", "codex", "--session", fake, "safe"), ("note", "--project", fake, "safe"),
                     ("note", "--answer", fake, "safe"), ("note", f"--unknown={fake}"),
                     ("init", str(self.root / ("missing" + fake))), ("note", "--op", "op1", fake)]:
            with self.subTest(argv=argv[:2]):
                self.assert_refused_as_secret(fake, *argv)

    def test_refused_registration_leaves_the_index_unchanged(self):
        self.run_cli("init")
        fake = "gh" + "p_" + "A1b2C3d4" * 5
        status = self.brain.project("site").status
        status.write_text(self.status().replace("<!-- rev", f"key {fake}\n<!-- rev"), encoding="utf-8")
        (self.root / "second").mkdir()
        self.assert_refused_as_secret(fake, "init", str(self.root / "second"), "--name", "site")

    def test_success_line_masks_a_secret_in_the_notes_path(self):
        fake = "gh" + "p_" + "A1b2C3d4" * 5
        env = {**self.env, HOME_ENV: str(self.root / fake)}
        code, out, _ = self.run_cli("init", str(self.site), env=env)
        self.assertEqual(code, 0)
        self.assertNotIn(fake[4:], out)

    def test_assignment_inside_an_unknown_option_is_refused(self):
        self.run_cli("init")
        self.assert_refused_as_secret("Ab3!", "note", "--unknown=PASS" + "WORD=Ab3!")

    def test_template_followed_by_a_password_is_refused_everywhere(self):
        self.run_cli("init")
        self.run_cli("note", "--next", "ship")
        value = "ab" + "482910375612"
        line = "PASS" + "WORD=${USER}." + value
        self.assert_refused_as_secret(value, "note", line)
        self.assert_refused_as_secret(value, "note", "--next", line)
        self.assert_refused_as_secret(value, "note", "--dead-end", line)
        self.assert_refused_as_secret(value, "note", f"--unknown={line}")
        status = self.brain.project("site").status
        status.write_text(self.status().replace("- ship", "- " + line), encoding="utf-8")
        self.assert_refused_as_secret(value, "note", "safe")

    def test_quoted_closing_character_belongs_to_the_password(self):
        self.run_cli("init")
        self.run_cli("note", "--next", "ship")
        value = "ab7)"
        line = "PASS" + 'WORD="' + value + '"'
        for size in (300, 301):
            with self.subTest(size=size):
                self.assert_refused_as_secret(value, "note", "x" * (size - len(line) - 1) + " " + line)
        self.assert_refused_as_secret(value, "note", stdin=line + "\n")
        self.assert_refused_as_secret(value, "note", "--next", line)
        self.assert_refused_as_secret(value, "note", "--dead-end", line)
        self.assert_refused_as_secret(value, "note", f"--unknown={line}")
        status = self.brain.project("site").status
        status.write_text(self.status().replace("- ship", "- " + line), encoding="utf-8")
        self.assert_refused_as_secret(value, "note", "safe")

    def test_password_line_followed_by_another_line_is_refused(self):
        self.run_cli("init")
        value = "ab" + "731"
        self.assert_refused_as_secret(value, "note", stdin="password: " + value + "\nrestart service\n")

    def test_password_in_a_link_is_refused_and_masked(self):
        self.run_cli("init")
        value = "ab" + "731904826351"
        link = "https://abcde:" + value + "@example.com"
        self.assert_refused_as_secret(value, "note", stdin=link + "\n")
        self.assert_refused_as_secret(value, "note", f"--unknown={link}")

    def test_json_password_after_another_field_is_refused_and_masked(self):
        self.run_cli("init")
        value = "73190482"
        line = '{"token": null, "pass' + 'word": ' + value + ', "active": true}'
        self.assert_refused_as_secret(value, "note", line)
        self.assert_refused_as_secret(value, "init", f"--unknown={line}")
        code, _, err = self.run_cli("note", '{"pass' + 'word":null,"active":false}')
        self.assertEqual((code, err), (0, ""))

    def test_long_link_password_is_refused_and_masked(self):
        self.run_cli("init")
        value = "qwertyuiop" * 26
        link = "https://user:" + value + "@example.org"
        self.assert_refused_as_secret(value, "note", stdin=link + "\n")
        self.assert_refused_as_secret(value, "note", f"--unknown={link}")
        code, _, err = self.run_cli("note", '{"pass' + 'word":"disabled","retries":3}')
        self.assertEqual((code, err), (0, ""))

    def test_shell_default_password_is_refused_and_masked(self):
        self.run_cli("init")
        value = "qk493016278514"
        key = "PASS" + "WORD"
        self.assert_refused_as_secret(value, "note", "pass" + "word: ${DB_VALUE:-" + value + "}")
        self.assert_refused_as_secret(value, "note", key + "=${OTHER:-" + value + "}")
        self.assert_refused_as_secret(value, "note", "--unknown=" + key + "=${OTHER:-" + value + "}")
        for joined in ["${OTHER:-}", "${OTHER:-disabled}"]:
            self.assert_refused_as_secret(value, "note", key + "=" + joined + value)
            self.assert_refused_as_secret(value, "note", "--unknown=" + key + "=" + joined + value)

    def test_tagged_quoted_yaml_password_is_refused_and_masked(self):
        self.run_cli("init")
        value = "qk 49301"
        line = "pass" + 'word: !!str "' + value + '"'
        self.assert_refused_as_secret(value, "note", line)
        self.assert_refused_as_secret(value, "note", "--unknown=" + line)

    def test_escaped_or_joined_yaml_password_is_refused_and_masked(self):
        self.run_cli("init")
        key = "pass" + "word"
        for joined in ["ab" + chr(92) + " 49301", "ab" + chr(34) + " 49301" + chr(34), "ab" + chr(92) + "&mode=49301",
                       "ab" + chr(34) + ";mode=49301" + chr(34)]:
            for tag in ["", "!!str "]:
                with self.subTest(value=joined, tag=tag):
                    line = key + ": " + tag + joined
                    self.assert_refused_as_secret("49301", "note", line)
                    self.assert_refused_as_secret("49301", "note", "--unknown=" + line)

    def test_anchored_yaml_password_is_refused_and_masked(self):
        self.run_cli("init")
        value = "qk493016278514zx"
        for props in ["&anchor ", "!!str &anchor "]:
            line = "pass" + "word: " + props + '"' + value + '"'
            self.assert_refused_as_secret(value, "note", line)
            self.assert_refused_as_secret(value, "note", "--unknown=" + line)

    def test_ordinary_configuration_forms_are_saved(self):
        self.run_cli("init")
        key = "pass" + "word"
        for line in [key + ": ${PASSWORD:-disabled}", key + ": #TODO set in CI", key + ": !vault |", key + ": !vault #TODO",
                     "PASS" + 'WORD="${OTHER:-disabled}"', key + ': "${DB_VALUE:-disabled}"', key + ": ${OTHER:- }",
                     "PASS" + "WORD=${OTHER:-${FALLBACK:-disabled}}", key + ": !!str <your key>",
                     key + ": disabled in OpenJDK17u", key + ": disabled for 2FA-enabled accounts",
                     key + ": disabled in commit 3f9a0c1e", key + ": encoded with Base64URL",
                     key + ": redacted by Log4j2Filter", key + ": disabled for X509v3Certificate authentication",
                     key + ": OAuth2 enabled", key + ": UTF-8 encoding required", "private_key=/etc/ssl/private/server.key",
                     "private_key: /etc/ssl/private/server.key", "private_key: ~/.ssh/id_ed25519",
                     "private_key: /home/you/çağrı/anahtar.pem", 'private_key="/home/you/my keys/server.pem"',
                     "private_key: /home/you/開発/鍵.pem", "private_key: /home/you/テスト/server.pem",
                     "private_key: C:/ProgramData/OpenVPN/config/client.key", "private_key: /Users/you/OpenVPN/client.key",
                     "private_key: /Users/you/1Password/keys/client.pem", "private_key: /etc/ssl/private/oauth2proxy.key",
                     "private_key: /etc/ssl/private/localhost+2-key.pem", "private_key: /etc/nginx/ssl/*.example.com.key",
                     "private_key: $HOME/.ssh/id_ed25519", "private_key: /etc/ssl/private/k8s.key",
                     "private_key: ." + chr(92) + "certs" + chr(92) + "server.key", "private_key: .." + chr(92) + "certs" + chr(92) + "server.key",
                     "private_key: /etc/ssl/private/IPv6.key", "private_key: /etc/ssl/private/[::1].key"]:
            with self.subTest(line=line):
                code, _, err = self.run_cli("note", line)
                self.assertEqual((code, err), (0, ""))
                journal = self.brain.project("site").journal.read_text(encoding="utf-8").splitlines()
                self.assertEqual(json.loads(journal[-1])["text"], line)

    def test_letters_only_key_in_an_argument_is_refused(self):
        self.run_cli("init")
        fake = "sk-" + "qwertyuiopasdfghjklzxc"
        self.assert_refused_as_secret(fake, "note", "--by", fake, "--session", "abc", "safe")
        self.assert_refused_as_secret(fake, "note", f"--unknown={fake}")

    def test_secret_in_tool_name_or_operation_id_is_refused_by_the_store(self):
        self.run_cli("init")
        fake = "sk" + "-" + "zx9yw8vu7ts6rq5po4nm3lk2"
        record = new_record(fake, "abc", "step", text="safe")
        with self.assertRaises(SecretError):
            write(self.brain, "site", record)
        with self.assertRaises(SecretError):
            write(self.brain, "site", new_record("codex", "abc", "step", text="safe", op=fake))

    def test_secret_in_any_checkpoint_field_is_refused_by_the_store(self):
        self.run_cli("init")
        fake = "gh" + "p_" + "Zx9Yw8Vu7Ts6Rq5Po4Nm3Lk2Jh1Gf0Ed9Cb"
        fields = {"checkout": "/home/you/site", "head": "0" * 40, "branch": "main", "fingerprint": "f" * 16,
                  "scope": sorted(CHECKPOINT_SCOPES)[0]}
        # scope takes one of a few fixed words, so its own check refuses anything else.
        for name in ["checkout", "head", "branch", "fingerprint"]:
            with self.subTest(field=name):
                before = self.brain_snapshot()
                checkpoint = Checkpoint(**{**fields, name: f"feature/{fake}"})
                with self.assertRaises(SecretError) as caught:
                    write(self.brain, "site", new_record("codex", "abc", "step", text="safe", checkpoint=checkpoint))
                self.assertNotIn(fake[4:], str(caught.exception))
                self.assertEqual(self.brain_snapshot(), before)

    def test_corrupt_data_error_masks_what_it_quotes(self):
        self.run_cli("init")
        self.run_cli("note", "first")
        fake = "gh" + "p_" + "A1b2C3d4" * 5
        journal = self.brain.project("site").journal
        journal.write_text(journal.read_text(encoding="utf-8").replace('"kind":"step"', f'"kind":"{fake}"'),
                           encoding="utf-8")
        code, _, err = self.run_cli("note", "second")
        self.assertEqual(code, 4)
        self.assertNotIn(fake[4:], err)

    def test_torn_line_is_reported(self):
        self.run_cli("init")
        self.run_cli("note", "one")
        with open(self.brain.project("site").journal, "ab") as handle:
            handle.write(b'{"v":1')
        code, _, err = self.run_cli("note", "two")
        self.assertEqual(code, 0)
        self.assertIn("journal.torn", err)

    def test_retry_is_reported_as_already_noted(self):
        self.run_cli("init")
        self.run_cli("note", "same", "--op", "op-7")
        code, out, _ = self.run_cli("note", "same", "--op", "op-7")
        self.assertEqual(code, 0)
        self.assertIn("already noted", out)
        self.assertEqual(self.run_cli("note", "other", "--op", "op-7")[0], 2)
        self.assertEqual(self.run_cli("note", "first", "--op", "")[0], 2)


class ConcurrencyTest(unittest.TestCase):
    """Separate processes writing at once: every note lands exactly once, every index update survives."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.brain = store.Brain(self.root / "brain")
        self.env = {**os.environ, HOME_ENV: str(self.brain.root), "PYTHONPATH": str(ROOT)}
        self.env.pop("CLAUDE_CODE_SESSION_ID", None)
        self.env.pop("CODEX_THREAD_ID", None)

    def notes_at_once(self, jobs):
        def run(job):
            project, number = job
            return subprocess.run(
                [sys.executable, "-B", "-m", "shared_brain", "note", f"entry {number}", "--project", project,
                 "--by", "claude", "--session", f"s-{project}"],
                env=self.env, capture_output=True, text=True, timeout=120)

        with ThreadPoolExecutor(len(jobs)) as pool:
            results = list(pool.map(run, jobs))
        self.assertEqual([(r.returncode, r.stderr) for r in results if r.returncode], [])

    def register(self, name):
        (self.root / name).mkdir()
        store.register(self.brain, self.root / name)

    def test_non_ascii_output_through_a_pipe(self):
        (self.root / "demo").mkdir()
        env = {k: v for k, v in self.env.items() if k not in ("PYTHONIOENCODING", "PYTHONUTF8")}
        name = "demo" + chr(0x4E2D)
        for argv in [["init", str(self.root / "demo"), "--name", name],
                     ["note", "repeat", "--project", name, "--by", "claude", "--session", "s1"]]:
            result = subprocess.run([sys.executable, "-B", "-m", "shared_brain", *argv], env=env,
                                    capture_output=True, timeout=60)
            self.assertEqual((result.returncode, result.stderr), (0, b""))
            self.assertIn(name, result.stdout.decode("utf-8"))

    def test_utf8_standard_input(self):
        (self.root / "demo").mkdir()
        store.register(self.brain, self.root / "demo")
        env = {k: v for k, v in self.env.items() if k not in ("PYTHONIOENCODING", "PYTHONUTF8")}
        command = [sys.executable, "-B", "-m", "shared_brain", "note", "--project", "demo",
                   "--by", "claude", "--session", "s1"]
        text = chr(0x4E2D) + " " + chr(0x141)
        ok = subprocess.run(command, env=env, input=text.encode("utf-8"), capture_output=True, timeout=60)
        self.assertEqual((ok.returncode, ok.stderr), (0, b""))
        self.assertEqual([r.text for r in store.read_records(self.brain.project("demo"))], [text])
        bad = subprocess.run(command, env=env, input=b"\xff\xfe broken", capture_output=True, timeout=60)
        self.assertEqual(bad.returncode, 2)
        self.assertNotIn(b"Traceback", bad.stderr)

    def test_twenty_writers_on_one_project(self):
        self.register("p0")
        self.notes_at_once([("p0", n) for n in range(20)])
        records = store.read_records(self.brain.project("p0"))
        self.assertEqual(Counter(r.text for r in records), Counter(f"entry {n}" for n in range(20)))

    def test_twenty_writers_on_ten_projects(self):
        for p in range(10):
            self.register(f"p{p}")
        self.notes_at_once([(f"p{n % 10}", n) for n in range(20)])
        projects = store.load_index(self.brain)
        self.assertEqual(len(projects), 10)
        for project in projects.values():
            records = store.read_records(self.brain.project(project.name))
            number = int(project.name[1:])
            self.assertEqual(sorted(r.text for r in records), sorted([f"entry {number}", f"entry {number + 10}"]))
            self.assertEqual(project.last, max(r.at for r in records))


if __name__ == "__main__":
    unittest.main()
