"""The repository's own leak scan flags each kind it names and stays quiet on placeholders."""

import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("leak_scan", ROOT / "dev" / "leak_scan.py")
leak_scan = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(leak_scan)

SLASH = chr(92)


class LeakScanTest(unittest.TestCase):
    def test_each_kind_is_flagged(self):
        samples = {
            "private key": "-----BEGIN RSA " + "PRIVATE KEY-----",
            "GitHub token": "ghp_" + "a1" * 18,
            "AWS key": "AKIA" + "Z" * 16,
            "Google key": "AIza" + "b" * 35,
            "Slack token": "xoxb-" + "1" * 12,
            "API key": "sk-" + "c" * 24,
            "email address": "someone" + "@mail.test",
            "local user path": f"C:{SLASH}Users{SLASH}someone{SLASH}notes",
        }
        self.assertEqual(set(samples), set(leak_scan.PATTERNS))
        for kind, text in samples.items():
            with self.subTest(kind=kind):
                self.assertEqual(leak_scan.scan_text(f"clean\nx = {text}\n"), [(2, kind)])

    def test_a_path_with_forward_slashes_is_flagged(self):
        for text in ("D:/Us" + "ers/someone/x", "/ho" + "me/someone/x", "/Us" + "ers/someone/x"):
            with self.subTest(text=text):
                self.assertEqual(leak_scan.scan_text(text), [(1, "local user path")])

    def test_placeholders_pass(self):
        for text in ("name@example.com", "1+a@users." + "noreply.github.com", "C:/Users/you/.notes", "/Users/you/x"):
            with self.subTest(text=text):
                self.assertEqual(leak_scan.scan_text(text), [])

    def test_credential_and_unreadable_files_are_flagged_unread(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "a.txt").write_bytes(b"\xff\xfe")
            self.assertEqual(leak_scan.scan(root, [".env", "keys/a.pem", "a.txt"]),
                             [(".env", 0, "credential file"), ("keys/a.pem", 0, "credential file"),
                              ("a.txt", 0, "not UTF-8")])


if __name__ == "__main__":
    unittest.main()
