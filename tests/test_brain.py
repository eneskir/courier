"""The brain stays small enough to load in every chat, and its files agree with each other."""

import re
import shutil
import tempfile
import unittest
from pathlib import Path

from tests import live, sample

ROOT = Path(__file__).resolve().parent.parent
BRAIN = ROOT / "brain"
NEW, USED, YEAR = 2_500, 2_950, 4_300  # characters loaded in every chat; docs/evidence.md says so too


class BrainTest(unittest.TestCase):
    def setUp(self):
        self.start, self.me, self.save, self.setup = (
            (BRAIN / name).read_text(encoding="utf-8") for name in ("START.md", "me.md", "SAVE.md", "SETUP.md"))

    def loaded(self, **use):
        """The size of everything a tool reads at the start of a chat, with the sentence that points to it."""
        with tempfile.TemporaryDirectory() as folder:
            brain = Path(folder) / "brain"
            shutil.copytree(BRAIN, brain)
            if use:
                sample.fill(brain, **use)
            return sum(len((brain / name).read_text(encoding="utf-8")) for name in ("START.md", "me.md")) + len(
                live.POINTER.format(brain="C:/Users/you/brain"))

    def test_what_every_chat_loads_fits_the_budget(self):
        self.assertLessEqual(self.loaded(), NEW)
        self.assertLessEqual(self.loaded(year=False), USED)
        self.assertLessEqual(self.loaded(year=True), YEAR)

    def test_the_topic_line_example_follows_its_own_limit(self):
        limit = int(re.search(r"At most (\d+) characters", self.save)[1])
        self.assertLessEqual(len(re.search(r"Topic line in me\.md: `(.*?)`", self.save)[1]), limit)

    def test_every_file_named_without_a_placeholder_exists(self):
        named = {"noticed.md"} ^ set(re.findall(r"\b[A-Za-z]+\.md\b", re.sub(r"\S*[/<]\S*", "", self.start + self.me + self.save))) - {"CLAUDE.md", "AGENTS.md"}
        self.assertTrue({"SAVE.md", "SETUP.md", "me.md"} <= named)
        self.assertEqual([name for name in named if not (BRAIN / name).is_file()], [])

    def test_the_users_file_is_loaded_with_ours(self):
        self.assertIn("@me.md", self.start.splitlines())

    def test_setup_gives_the_sentence_that_was_tried(self):
        self.assertIn(f"```text\n{live.POINTER.format(brain='BRAIN')}```", self.setup)

    def test_everything_start_sends_to_setup_is_there(self):
        for task in ("Connect", "Update", "Move", "Disconnect"):
            self.assertIn(f"\n## {task}\n", self.setup)

    def test_links_inside_the_repository_lead_somewhere(self):
        for page in (ROOT / "README.md", *(ROOT / "docs").glob("*.md"), *(ROOT / ".github").glob("*.md")):
            for target in re.findall(r"\]\((?!http|(?:\.\./)+issues)([^)#]+)", page.read_text(encoding="utf-8")):
                self.assertTrue((page.parent / target).exists(), f"{page.name}: {target}")


if __name__ == "__main__":
    unittest.main()
