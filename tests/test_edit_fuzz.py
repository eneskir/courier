import random
import re
import unittest
from collections import Counter
from datetime import datetime, timedelta, timezone

from shared_brain.edits import UserEditError, user_edits
from shared_brain.records import new_record
from shared_brain.render import render

UTC = timezone.utc
T0 = datetime(2026, 12, 13, 11, 0, 0, tzinfo=UTC)
WORDS = ["logo", "font", "grid", "ship", "fix", "call", "#", "-", "Next", "## Now", "a b"]
STRUCTURE = re.compile(r"(## Next( \(.*\))?|## From the user|## Now|## Questions|## Dead ends"
                       r"|- \d+ (older|more open|more) in history\.md|<!-- rev .*|# P)")


def random_journal(rng):
    records = []
    moment = T0
    for _ in range(rng.randrange(1, 25)):
        moment += timedelta(minutes=rng.choice([0, 1, 7, 60]), seconds=1)
        kind = rng.choice(["step", "step", "next", "question", "dead_end", "user_line"])
        text = " ".join(rng.choice(WORDS) for _ in range(rng.randrange(1, 4)))
        if kind == "next":
            items = [" ".join(rng.choice(WORDS) for _ in range(2)) for _ in range(rng.randrange(1, 6))]
            records.append(new_record("codex", "s", "next", items=items, now=moment))
        elif kind == "user_line":
            records.append(new_record("user", "", "user_line", text=text, now=moment))
        else:
            records.append(new_record(rng.choice(["codex", "claude"]), "s", kind, text=text, now=moment))
    return records


def random_edit(rng, status):
    lines = status.split("\n")
    body = lines[:-2]
    tail = lines[-2:]
    added = []
    for _ in range(rng.randrange(1, 5)):
        action = rng.choice(["insert", "insert", "delete", "move", "duplicate"])
        if action == "insert" or not body:
            line = rng.choice(["mine ", "- mine ", "  - indented "]) + str(rng.randrange(1000))
            added.append(line)
            body.insert(rng.randrange(len(body) + 1), line)
        elif action == "delete":
            del body[rng.randrange(len(body))]
        elif action == "move":
            start = rng.randrange(len(body))
            block = body[start:start + rng.randrange(1, 4)]
            del body[start:start + len(block)]
            position = rng.randrange(len(body) + 1)
            body[position:position] = block
        else:
            body.insert(rng.randrange(len(body) + 1), rng.choice(body))
    return "\n".join(body + tail), added


def content_lines(text):
    return Counter(line.rstrip() for line in text.split("\n") if line.strip() and not STRUCTURE.fullmatch(line.rstrip()))


def cross_section_edit(rng, status):
    lines = status.split("\n")
    body, tail = lines[:-2], lines[-2:]
    for _ in range(rng.randrange(1, 4)):
        action = rng.choice(["insert", "delete", "move", "move_out", "move_in", "drop_heading"])
        heading = next((k for k, line in enumerate(body) if line.startswith("## Next")), None)
        if action == "insert" or not body:
            body.insert(rng.randrange(len(body) + 1), rng.choice(["mine ", "- mine "]) + str(rng.randrange(99)))
        elif action == "delete":
            del body[rng.randrange(len(body))]
        elif action == "move":
            start = rng.randrange(len(body))
            block = body[start:start + rng.randrange(1, 6)]
            del body[start:start + len(block)]
            position = rng.randrange(len(body) + 1)
            body[position:position] = block
        elif action == "move_out" and heading is not None:
            items = []
            for k in range(heading + 1, len(body)):
                if not body[k].startswith("- "):
                    break
                items.append(k)
            if items:
                body.append(body.pop(rng.choice(items)))
        elif action == "move_in" and heading is not None:
            body.insert(heading + 1, "- moved " + str(rng.randrange(99)))
        elif action == "drop_heading":
            headings = [k for k, line in enumerate(body) if line.startswith("## ")]
            if headings:
                del body[rng.choice(headings)]
    return "\n".join(body + tail)


class EditFuzzTests(unittest.TestCase):
    def test_invariants_hold_over_random_journals_and_edits(self):
        rng = random.Random(20261213)
        for case in range(400):
            records = random_journal(rng)
            status = render("P", records, UTC).status
            with self.subTest(case=case, check="unchanged"):
                self.assertEqual(user_edits("P", records, status, UTC), [])
                self.assertEqual(user_edits("P", records, status, timezone(timedelta(hours=5))), [])
            edited, added = random_edit(rng, status)
            try:
                edits = user_edits("P", records, edited, UTC, now=T0 + timedelta(days=1))
            except UserEditError:
                continue
            after = records + edits
            with self.subTest(case=case, check="retry"):
                self.assertEqual(user_edits("P", after, edited, UTC, now=T0 + timedelta(days=2)), [])
            cut = rng.randrange(len(edits) + 1)
            with self.subTest(case=case, check="partial retry"):
                rest = user_edits("P", records + edits[:cut], edited, UTC, now=T0 + timedelta(days=3))
                self.assertEqual([e.op for e in rest], [e.op for e in edits[cut:]])
            rendered = render("P", after, UTC)
            with self.subTest(case=case, check="no loss"):
                for line in added:
                    if line in edited:
                        self.assertIn(line, rendered.status + rendered.history)
            with self.subTest(case=case, check="stable"):
                self.assertEqual(user_edits("P", after, rendered.status, UTC), [])


    def test_regenerated_note_keeps_exactly_the_edited_content(self):
        rng = random.Random(1000)
        for case in range(400):
            records = random_journal(rng)
            before = render("P", records, UTC)
            edited = cross_section_edit(rng, before.status)
            edits = user_edits("P", records, edited, UTC, now=T0 + timedelta(days=1))
            after = render("P", records + edits, UTC)
            have, new = content_lines(edited), content_lines(after.status)
            hidden_after = Counter(after.history.split("\n"))
            hidden_before = Counter(before.history.split("\n"))
            with self.subTest(case=case, check="nothing lost"):
                self.assertEqual((have - new) - hidden_after, Counter())
            with self.subTest(case=case, check="nothing deleted comes back"):
                self.assertEqual((new - have) - hidden_before, Counter())


if __name__ == "__main__":
    unittest.main()
