"""The brain folder stays small enough to load in every session, and its files agree with each other."""

import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "dev"))
import brain_proof  # noqa: E402  (dev/ is not a package)

BRAIN = ROOT / "brain"
NEW_BRAIN, USED_BRAIN = 1_300, 2_000  # the sizes that docs/brain.md promises


class BrainFolderTest(unittest.TestCase):
    def setUp(self):
        self.start = (BRAIN / "START.md").read_text(encoding="utf-8")
        self.save = (BRAIN / "SAVE.md").read_text(encoding="utf-8")
        self.pointer = brain_proof.POINTER.format(start="C:/Users/you/brain/START.md")

    def test_what_every_session_loads_fits_the_budget(self):
        self.assertLessEqual(len(self.start) + len(self.pointer), NEW_BRAIN)

    def test_a_brain_with_fifty_rules_still_fits(self):
        self.assertEqual(sum(len(rules) - 1 for rules in brain_proof.RULES.values()), 50)
        with tempfile.TemporaryDirectory() as folder:
            brain = Path(folder) / "brain"
            shutil.copytree(BRAIN, brain)
            brain_proof.fill(brain)
            start = (brain / "START.md").read_text(encoding="utf-8")
        self.assertIn("rules/travel.md", start)
        self.assertLessEqual(len(start) + len(self.pointer), USED_BRAIN)

    def test_the_topic_line_example_follows_its_own_limit(self):
        limit = int(re.search(r"At most (\d+) characters", self.save)[1])
        example = re.search(r"Topic line in START\.md: `(.*?)`", self.save)[1]
        self.assertLessEqual(len(example), limit)

    def test_every_file_named_without_a_placeholder_exists(self):
        named = set(re.findall(r"\b[A-Za-z]+\.md\b", re.sub(r"\S*[/<]\S*", "", self.start + self.save)))
        self.assertIn("SAVE.md", named)
        self.assertEqual([name for name in named if not (BRAIN / name).is_file()], [])

    def test_setup_gives_the_sentence_that_was_tried(self):
        pointer = brain_proof.POINTER.format(start="BRAIN/START.md")
        self.assertIn(f"```text\n{pointer}```", (BRAIN / "SETUP.md").read_text(encoding="utf-8"))

    def test_setup_ends_with_the_line_that_it_changes(self):
        setup = (BRAIN / "SETUP.md").read_text(encoding="utf-8")
        self.assertEqual(setup.splitlines()[-1], "Taste round: not done yet")


if __name__ == "__main__":
    unittest.main()
