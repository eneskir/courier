"""The commands in the sample project's README work as written and show what it says."""

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class ExampleTest(unittest.TestCase):
    def test_the_sample_project_hands_over_as_its_readme_says(self):
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder)
            shutil.copy(ROOT / "run.py", copy)
            shutil.copytree(ROOT / "shared_brain", copy / "shared_brain", ignore=shutil.ignore_patterns("__pycache__"))
            project = Path(shutil.copytree(ROOT / "examples" / "try-it", copy / "examples" / "try-it"))
            text = (project / "README.md").read_text(encoding="utf-8")
            first, second, third = ([line.split(" ", 1)[1] for line in block.splitlines()]
                                    for block in re.findall(r"```\n(.*?)\n```", text, re.S))

            def run(line):
                result = subprocess.run(f'"{sys.executable}" -B {line}', shell=True, cwd=project, capture_output=True,
                                        text=True, encoding="utf-8")
                self.assertEqual(result.returncode, 0, f"{line}\n{result.stderr}")
                return result.stdout

            for line in first:
                run(line)
            out = run(second[0])
            self.assertIn("Heading done, opening hours are next", out)
            self.assertIn("- Add the opening hours", out)
            self.assertIn("\nfresh: ", out)
            with open(project / "index.html", "a", encoding="utf-8") as page:
                page.write("<p>Open 8 to 5</p>\n")
            out = run(third[0])
            self.assertIn("\nstale: ", out)
            self.assertIn("index.html", out)


if __name__ == "__main__":
    unittest.main()
