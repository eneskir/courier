import json
import os
import unittest
from datetime import datetime, timezone

from shared_brain.index import (
    INDEX_VERSION,
    Project,
    ProjectIndexError,
    check_name,
    dump_index,
    find_by_name,
    parse_index,
    touch,
)

MOMENT = datetime(2026, 12, 13, 11, 0, tzinfo=timezone.utc)
WORK = os.path.abspath(os.sep + "work")


def sample():
    return {
        "0123456789ab": Project("0123456789ab", "Site", (os.path.join(WORK, "site"),)),
        "ba9876543210": Project("ba9876543210", "Bakery", (os.path.join(WORK, "bakery"), os.path.join(WORK, "bk-1"))),
    }


class NameTests(unittest.TestCase):
    def test_ordinary_names_pass(self):
        for name in ["Site", "Social posts", "Bakery 2", "Proje-ç", "a.b_c"]:
            self.assertEqual(check_name(name), name)

    def test_unsafe_names_fail(self):
        for name in ["", " x", "x ", ".", "..", "a/b", "a\\b", "a:b", "CON", "con.txt", "Lpt9", "COM\u00b9", "x" * 65, "tab\tname", "dot."]:
            with self.subTest(name=name), self.assertRaises(ProjectIndexError):
                check_name(name)


class IndexTests(unittest.TestCase):
    def test_a_late_older_touch_changes_nothing(self):
        projects = touch(sample(), "0123456789ab", MOMENT, "codex")
        late = touch(projects, "0123456789ab", MOMENT.replace(year=2025), "claude")
        self.assertEqual((late["0123456789ab"].last, late["0123456789ab"].by), (MOMENT, "codex"))

    def test_round_trip_is_stable(self):
        projects = touch(sample(), "0123456789ab", MOMENT, "codex")
        text = dump_index(projects)
        self.assertEqual(parse_index(text), projects)
        self.assertEqual(dump_index(parse_index(text)), text)

    def test_find_by_name_ignores_case(self):
        self.assertEqual(find_by_name(sample(), "bakERY").id, "ba9876543210")
        self.assertIsNone(find_by_name(sample(), "Nope"))

    def test_bad_indexes_are_errors_never_empty(self):
        good = json.loads(dump_index(sample()))
        project = good["projects"]["0123456789ab"]
        cases = {
            "not json": "{",
            "newer": json.dumps({**good, "version": INDEX_VERSION + 1}),
            "extra top field": json.dumps({**good, "x": 1}),
            "bad id": json.dumps({"version": 1, "projects": {"ZZ": project}}),
            "paths not list": json.dumps({"version": 1, "projects": {"0123456789ab": {**project, "paths": "C:/x"}}}),
            "bad time": json.dumps({"version": 1, "projects": {"0123456789ab": {**project, "last": "yesterday"}}}),
            "case twins": json.dumps({"version": 1, "projects": {
                "0123456789ab": project, "ba9876543210": {**project, "name": "SITE"}}}),
            "duplicate key": '{"version": 1, "version": 1, "projects": {}}',
            "huge number": '{"version": 1' + "0" * 5000 + ', "projects": {}}',
            "relative path": json.dumps({"version": 1, "projects": {"0123456789ab": {**project, "paths": ["."]}}}),
            "not normalized": json.dumps({"version": 1, "projects": {"0123456789ab": {
                **project, "paths": [os.path.join(WORK, "x", "..", "site")]}}}),
            "no drive": json.dumps({"version": 1, "projects": {"0123456789ab": {
                **project, "paths": [os.path.splitdrive(WORK)[1] if os.name == "nt" else "work"]}}}),
            "NUL in path": json.dumps({"version": 1, "projects": {"0123456789ab": {**project, "paths": [WORK + chr(0)]}}}),
            "not Unicode": json.dumps({"version": 1, "projects": {"0123456789ab": {**project, "paths": ["\ud800"]}}}),
            "deep nesting": '{"version": 1, "projects": ' + "[" * 100000 + "]" * 100000 + "}",
            "NaN": '{"version": NaN, "projects": {}}',
            "version zero": json.dumps({**good, "version": 0}),
            "shared path": json.dumps({"version": 1, "projects": {
                "0123456789ab": project, "ba9876543210": {**project, "name": "Other"}}}),
        }
        for name, text in cases.items():
            with self.subTest(name), self.assertRaises(ProjectIndexError):
                parse_index(text)


if __name__ == "__main__":
    unittest.main()
