import subprocess
import unittest
from pathlib import Path

from shared_brain import name

ROOT = Path(__file__).resolve().parent.parent
ALLOWED = {"shared_brain/name.py", "README.md"}
ALLOWED_PREFIXES = ("docs/",)


class NameTests(unittest.TestCase):
    def test_derived_names_follow_the_product_name(self):
        self.assertEqual(name.COMMAND, name.PRODUCT)
        self.assertEqual(name.HOME_DIR_NAME, "." + name.PRODUCT)
        self.assertIn(name.PRODUCT, name.BLOCK_START)
        self.assertIn(name.PRODUCT, name.BLOCK_END)

    def test_a_new_product_name_carries_through(self):
        source = (ROOT / "shared_brain" / "name.py").read_text(encoding="utf-8")
        renamed = source.replace(f'PRODUCT = "{name.PRODUCT}"', 'PRODUCT = "parcel"')
        self.assertNotEqual(renamed, source)
        values = {}
        exec(renamed, values)
        self.assertEqual((values["COMMAND"], values["HOME_DIR_NAME"], values["HOME_ENV"]), ("parcel", ".parcel", "PARCEL_HOME"))
        self.assertEqual((values["BLOCK_START"], values["BLOCK_END"]), ("<!-- parcel:start -->", "<!-- parcel:end -->"))

    def test_product_name_appears_only_in_its_constant_and_the_docs(self):
        files = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "--cached", "--others", "--exclude-standard"],
            capture_output=True, text=True, check=True,
        ).stdout.split()
        self.assertTrue(files, "git listed no files")
        offenders = []
        for relative in files:
            if relative in ALLOWED or relative.startswith(ALLOWED_PREFIXES):
                continue
            path = ROOT / relative
            if path.is_file() and name.PRODUCT in path.read_bytes().decode("utf-8", "replace").casefold():
                offenders.append(relative)
        self.assertEqual(offenders, [])


if __name__ == "__main__":
    unittest.main()
