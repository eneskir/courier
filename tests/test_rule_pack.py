import importlib.util
import re
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("rule_pack_stats", ROOT / "dev" / "rule_pack_stats.py")
stats = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(stats)

INDEX_LIMIT = 2944


class RulePackTests(unittest.TestCase):
    def kinds(self, findings, kind):
        return [f for f in findings if f[2].startswith(kind)]

    def test_index_stays_small(self):
        files, index, total = stats.sizes()
        self.assertIn(stats.INDEX, files)
        self.assertLessEqual(index, INDEX_LIMIT)
        self.assertLess(index, total)

    def test_index_names_every_rule_file_and_only_existing_ones(self):
        index = (stats.RULES / stats.INDEX).read_text(encoding="utf-8")
        named = set(re.findall(r"`([\w-]+\.md)`", index))
        bodies = {path.name for path in stats.rule_files()} - {stats.INDEX}
        self.assertEqual(named, bodies)

    def test_rules_have_no_em_dash_nul_or_turkish_letters(self):
        findings = stats.scan()
        for kind in ("em dash", "NUL", "Turkish letter"):
            self.assertEqual(self.kinds(findings, kind), [], kind)

    def test_rules_have_no_personal_words(self):
        hashes = stats.read_hashes()
        if hashes is None:
            self.skipTest("no personal hash list")
        self.assertEqual(self.kinds(stats.scan(hashes=hashes), "personal word"), [])

    def test_scan_catches_each_kind(self):
        with tempfile.TemporaryDirectory() as folder:
            rules = Path(folder)
            (rules / "a.md").write_bytes("Ask zebra \u2014 now \u015fey\n\x00".encode("utf-8"))
            findings = stats.scan(rules, {stats.word_hash("Zebra")})
        for kind in ("em dash", "NUL", "Turkish letter", "personal word"):
            self.assertEqual(len(self.kinds(findings, kind)), 1, kind)


if __name__ == "__main__":
    unittest.main()
