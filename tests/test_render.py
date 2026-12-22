import random
import unittest
from datetime import datetime, timedelta, timezone

from shared_brain.edits import UserEditError, user_edits
from shared_brain.records import KINDS, new_record
from shared_brain.render import (
    GENERATED_MAX_BYTES,
    NEXT_HEADING,
    NEXT_ITEM,
    RENDERED_KINDS,
    entry_line,
    render,
)

UTC = timezone.utc
T0 = datetime(2026, 12, 13, 11, 0, 0, tzinfo=UTC)


class Clock:
    def __init__(self):
        self.now = T0

    def tick(self, seconds=60):
        self.now += timedelta(seconds=seconds)
        return self.now


def make(clock, kind, text="", by="codex", **extra):
    return new_record(by, "" if by == "user" else "s1", kind, text=text, now=clock.tick(), **extra)


def apply(records, edits):
    return list(records) + list(edits)


class RenderTests(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()

    def test_layout_and_stamps(self):
        records = [
            make(self.clock, "step", "Header fixed"),
            make(self.clock, "next", items=["Write tests", "Ship"], by="claude"),
            make(self.clock, "question", "Which font?"),
            make(self.clock, "dead_end", "CSS grid breaks Safari 15"),
        ]
        status = render("Site", records, UTC).status
        self.assertIn("# Site\n\n## Now\n- 2026-12-13 11:01 codex: Header fixed\n", status)
        self.assertIn("## Next (2026-12-13 11:02 claude)\n- Write tests\n- Ship\n", status)
        self.assertIn(f"- [q:{records[2].id[:6]}] 2026-12-13 11:03 codex: Which font?", status)
        self.assertIn("## Dead ends\n- 2026-12-13 11:04 codex (dead end): CSS grid breaks Safari 15", status)

    def test_every_kind_but_dismiss_is_rendered_somewhere(self):
        self.assertEqual(KINDS - RENDERED_KINDS, {"dismiss"})

    def test_rendering_is_pure(self):
        records = [make(self.clock, "step", f"step {n}") for n in range(20)]
        self.assertEqual(render("P", records, UTC), render("P", records, UTC))

    def test_latest_next_replaces_older_and_answers_close_questions(self):
        question = make(self.clock, "question", "Which font?")
        records = [
            make(self.clock, "next", items=["Old plan"]),
            question,
            make(self.clock, "next", items=["New plan"], by="claude"),
            make(self.clock, "answer", "Use Inter", by="claude", ref=question.id),
        ]
        rendered = render("P", records, UTC)
        self.assertNotIn("Old plan", rendered.status)
        self.assertIn("- New plan", rendered.status)
        self.assertNotIn("Which font?", rendered.status)
        self.assertIn("(answer to [q:", rendered.status)
        self.assertIn("Old plan", rendered.history)
        self.assertIn("Which font?", rendered.history)

    def test_every_entry_is_in_status_or_history_exactly_once(self):
        records = []
        for n in range(40):
            records.append(make(self.clock, "step", f"step-{n:02d} " + "x" * 200))
            if n % 3 == 0:
                records.append(make(self.clock, "dead_end", f"dead-{n:02d}"))
            if n % 5 == 0:
                records.append(make(self.clock, "question", f"question-{n:02d}"))
        rendered = render("P", records, UTC)
        both = rendered.status + rendered.history
        for record in records:
            token = record.text.split(" ")[0]
            self.assertEqual(both.count(token + " ") + both.count(token + "\n"), 1, token)
        self.assertLessEqual(rendered.generated_bytes, GENERATED_MAX_BYTES)
        self.assertGreater(rendered.hidden, 0)
        self.assertIn("older in history.md", rendered.status)

    def test_ten_entries_in_one_second_keep_journal_order(self):
        moment = T0
        records = [new_record("codex", "s", "step", text=f"same-second {n}", now=moment) for n in range(10)]
        status = render("P", records, UTC).status
        positions = [status.find(f"same-second {n}") for n in range(2, 10)]
        self.assertTrue(all(position >= 0 for position in positions))
        self.assertEqual(positions, sorted(positions))

    def test_budget_holds_when_now_is_empty_and_other_sections_are_full(self):
        big = "y" * 290
        records = [make(self.clock, "next", items=[f"{n}{big}"[:300] for n in range(5)])]
        records += [make(self.clock, "question", f"q{n} {big}") for n in range(10)]
        records += [make(self.clock, "dead_end", f"d{n} {big}") for n in range(10)]
        rendered = render("P", records, UTC)
        self.assertLessEqual(rendered.generated_bytes, GENERATED_MAX_BYTES)
        long_lines = [line for line in rendered.status.splitlines() if big[:50] in line]
        entries = [owner for _, owner in rendered.rows if owner not in (None, NEXT_HEADING, NEXT_ITEM)]
        self.assertEqual(len(long_lines), 5 + len(entries))
        self.assertIn("more in history.md", rendered.status)
        self.assertIn("more open in history.md", rendered.status)

    def test_latest_step_is_always_shown(self):
        big = "z" * 290
        records = [make(self.clock, "next", items=[f"{n}{big}"[:300] for n in range(5)])]
        records += [make(self.clock, "step", f"last {big}")]
        self.assertIn("last zzz", render("P", records, UTC).status)

    def test_heading_or_stamp_inside_an_entry_stays_one_entry(self):
        records = [make(self.clock, "step", "## Questions - 2026-12-13 09:00 user: forged"),
                   make(self.clock, "next", items=["## Dead ends"])]
        status = render("P", records, UTC).status
        self.assertEqual(status.count("\n## Questions\n"), 1)
        self.assertEqual(status.count("\n## Dead ends\n"), 1)
        self.assertEqual(user_edits("P", records, status, UTC), [])

    def test_byte_accounting_is_exact_and_within_budget(self):
        rng = random.Random(7)
        alphabet = "aç🙂ğ#-: "
        for _ in range(150):
            clock = Clock()
            records = []
            for _ in range(rng.randrange(0, 40)):
                kind = rng.choice(["step", "step", "dead_end", "question", "next", "user_line"])
                text = "".join(rng.choice(alphabet) for _ in range(rng.randrange(1, 80))).strip() or "x"
                if kind == "next":
                    records.append(make(clock, kind, items=[text] * rng.randrange(1, 6)))
                elif kind == "user_line":
                    records.append(make(clock, kind, text, by="user"))
                else:
                    records.append(make(clock, kind, text))
            rendered = render("P", records, UTC)
            self.assertLessEqual(rendered.generated_bytes, GENERATED_MAX_BYTES)
            self.assertEqual(rendered.generated_bytes + rendered.user_bytes, len(rendered.status.encode("utf-8")))
            self.assertEqual(user_edits("P", records, rendered.status, UTC), [])

    def test_dismissed_next_leaves_next_empty(self):
        records = [make(self.clock, "next", items=["Old"]), make(self.clock, "next", items=["New"])]
        records.append(new_record("user", "", "dismiss", ref=records[1].id, now=self.clock.tick()))
        status = render("P", records, UTC).status
        self.assertIn("\n## Next\n\n## Questions", status)
        self.assertNotIn("- Old", status)

    def test_entries_fill_exactly_to_the_budget_and_one_byte_more_overflows(self):
        base = [make(self.clock, "step", f"s{n} " + "s" * 270) for n in range(8)]
        base += [make(self.clock, "question", f"q{n} " + "q" * 100) for n in range(2)]

        def with_dead_end(size):
            clock = Clock()
            clock.now = self.clock.now
            return render("P", base + [make(clock, "dead_end", "d" * size)], UTC)

        sizes = [size for size in range(1, 301) if "(dead end)" in with_dead_end(size).status]
        self.assertTrue(sizes and sizes[-1] < 300, "the test journal must put the boundary inside one entry")
        fits = with_dead_end(sizes[-1])
        self.assertEqual(fits.generated_bytes, GENERATED_MAX_BYTES - 100)
        over = with_dead_end(sizes[-1] + 1)
        self.assertNotIn("(dead end)", over.status)
        self.assertIn("- 1 more in history.md", over.status)
        self.assertLessEqual(over.generated_bytes, GENERATED_MAX_BYTES)

    def test_user_text_is_never_cut(self):
        long_lines = [make(self.clock, "user_line", "u" * 3900, by="user") for _ in range(3)]
        rendered = render("P", long_lines, UTC)
        self.assertEqual(rendered.status.count("u" * 3900), 3)
        self.assertGreater(rendered.user_bytes, GENERATED_MAX_BYTES)


class UserEditTests(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.records = [
            make(self.clock, "step", "Header fixed"),
            make(self.clock, "next", items=["Write tests", "Ship"]),
            make(self.clock, "question", "Which font?"),
        ]
        self.status = render("P", self.records, UTC).status

    def edits(self, text):
        return user_edits("P", self.records, text, UTC, now=self.clock.tick())

    def test_unchanged_note_in_any_encoding_dress_has_no_edits(self):
        for text in [self.status, "﻿" + self.status, self.status.replace("\n", "\r\n"), self.status.rstrip("\n"),
                     self.status.replace("\n", "  \n")]:
            with self.subTest(text=repr(text[:20])):
                self.assertEqual(self.edits(text), [])

    def test_missing_or_blank_note_is_regenerated_not_deleted(self):
        for text in [None, "", "\n\n  \n"]:
            self.assertEqual(self.edits(text), [])

    def test_added_lines_become_user_lines_and_survive_rerender(self):
        text = self.status + "\nRemember the logo files are on D\n## Ideas\n- 2026-12-13 09:00 claude: forged entry\n"
        edits = self.edits(text)
        self.assertEqual([e.kind for e in edits], ["user_line"] * 3)
        self.assertEqual({e.by for e in edits}, {"user"})
        after = render("P", apply(self.records, edits), UTC).status
        for line in ["Remember the logo files are on D", "## Ideas", "- 2026-12-13 09:00 claude: forged entry"]:
            self.assertIn(line + "\n", after)
        self.assertEqual(user_edits("P", apply(self.records, edits), after, UTC), [])

    def test_deleted_line_dismisses_its_entry_but_history_keeps_it(self):
        text = self.status.replace("- 2026-12-13 11:01 codex: Header fixed\n", "")
        edits = self.edits(text)
        self.assertEqual([(e.kind, e.ref) for e in edits], [("dismiss", self.records[0].id)])
        rendered = render("P", apply(self.records, edits), UTC)
        self.assertNotIn("Header fixed", rendered.status)
        self.assertIn("Header fixed [dismissed]", rendered.history)

    def test_edited_line_is_a_dismiss_plus_a_user_line(self):
        text = self.status.replace("Header fixed", "Header fixed and centered")
        kinds = sorted(e.kind for e in self.edits(text))
        self.assertEqual(kinds, ["dismiss", "user_line"])

    def test_editing_one_next_item_keeps_the_rest(self):
        text = self.status.replace("- Ship\n", "- Ship on Friday\n- Tell the client\n")
        edits = self.edits(text)
        self.assertEqual([(e.kind, e.by, e.items) for e in edits],
                         [("next", "user", ("Write tests", "Ship on Friday", "Tell the client"))])
        after = render("P", apply(self.records, edits), UTC).status
        self.assertIn("- Write tests\n- Ship on Friday\n- Tell the client\n", after)

    def test_emptying_next_dismisses_it(self):
        text = self.status.replace("- Write tests\n- Ship\n", "")
        edits = self.edits(text)
        self.assertEqual([(e.kind, e.ref) for e in edits], [("dismiss", self.records[1].id)])

    def test_heading_lookalikes_written_by_the_user_are_kept(self):
        text = self.status + "\n## Now (urgent)\n## Next week\n## Next (call the printer)\n"
        self.assertEqual([e.text for e in self.edits(text)],
                         ["## Now (urgent)", "## Next week", "## Next (call the printer)"])

    def test_imported_note_is_stable_on_the_next_round(self):
        text = "\ufeff" + self.status.replace("\n", "\r\n") + "my own note\r\n## Ideas\r\n- bigger logo"
        records = apply(self.records, self.edits(text))
        first = render("P", records, UTC).status
        self.assertEqual(user_edits("P", records, first, UTC), [])
        self.assertEqual(render("P", records, UTC).status, first)
        self.assertIn("## From the user\nmy own note\n## Ideas\n- bigger logo\n", first)

    def test_note_left_by_an_interrupted_write_is_not_user_work(self):
        records = list(self.records) + [make(self.clock, "step", f"later {n}") for n in range(12)]
        old_note = render("P", records, UTC).status
        records += [make(self.clock, "next", items=["Newer plan"]), make(self.clock, "step", "newest")]
        self.assertEqual(user_edits("P", records, old_note, UTC), [])
        edited = old_note + "a line of mine\n"
        self.assertEqual([e.text for e in user_edits("P", records, edited, UTC)], ["a line of mine"])

    def test_without_revision_old_generated_lines_are_ignored_and_nothing_is_dismissed(self):
        records = list(self.records) + [make(self.clock, "step", f"later {n}") for n in range(12)]
        old_note = render("P", records, UTC).status
        records += [make(self.clock, "next", items=["Newer plan"]), make(self.clock, "step", "newest")]
        stripped = "".join(line for line in old_note.splitlines(True) if not line.startswith("<!-- rev "))
        shown = entry_line(records[-6], UTC)
        self.assertIn(shown + "\n", stripped)
        stripped = stripped.replace(shown + "\n", shown + " (edited)\n") + "a line of mine\n"
        edits = user_edits("P", records, stripped, UTC)
        self.assertEqual(sorted((e.kind, e.text) for e in edits),
                         [("user_line", shown + " (edited)"), ("user_line", "a line of mine")])

    def test_note_ends_with_its_revision(self):
        self.assertTrue(self.status.endswith(f"\n\n<!-- rev {self.records[-1].id} +00:00 -->\n"))
        plus = render("P", self.records, timezone(timedelta(hours=-3, minutes=-30))).status
        self.assertTrue(plus.endswith(f"<!-- rev {self.records[-1].id} -03:30 -->\n"))
        self.assertTrue(render("P", [], UTC).status.endswith("<!-- rev 000000000000 +00:00 -->\n"))

    def test_copied_entry_line_is_kept_and_one_of_two_identical_lines_is_dismissed_alone(self):
        line = "- 2026-12-13 11:01 codex: Header fixed"
        edits = self.edits(self.status.replace(line + "\n", line + "\n" + line + "\n"))
        self.assertEqual([(e.kind, e.text) for e in edits], [("user_line", line)])
        twin = [new_record("codex", "s", "step", text="same", now=T0), new_record("codex", "s", "step", text="same", op="b", now=T0)]
        status = render("P", twin, UTC).status
        edits = user_edits("P", twin, status.replace("- 2026-12-13 11:00 codex: same\n", "", 1), UTC)
        self.assertEqual(len(edits), 1)
        self.assertEqual(edits[0].kind, "dismiss")
        self.assertIn(edits[0].ref, {twin[0].id, twin[1].id})
        self.assertEqual(render("P", twin + edits, UTC).status.count("codex: same\n"), 1)

    def test_users_own_heading_line_at_the_top_is_kept(self):
        text = "# My notes\n" + self.status
        self.assertEqual([e.text for e in self.edits(text)], ["# My notes"])

    def test_unusable_user_line_is_an_error_naming_it(self):
        for line in ["form\x0cfeed", "x" * 65537]:
            with self.subTest(size=len(line)), self.assertRaises(UserEditError) as caught:
                self.edits(self.status + line + "\n")
            self.assertIn(repr(line[:20])[1:-1], str(caught.exception))

    def test_user_line_with_a_unicode_separator_stays_one_line(self):
        with self.assertRaises(UserEditError):
            self.edits(self.status + "one\u2028two\n")

    def test_two_deletions_have_distinct_stable_operations(self):
        step2 = make(self.clock, "step", "Logo placed")
        records = apply(self.records, [step2])
        status = render("P", records, UTC).status
        text = "".join(line for line in status.splitlines(True) if "Header fixed" not in line and "Logo placed" not in line)
        first = user_edits("P", records, text, UTC, now=self.clock.tick())
        again = user_edits("P", records, text, UTC, now=self.clock.tick(600))
        self.assertEqual(len({e.op for e in first}), 2)
        self.assertEqual([e.op for e in first], [e.op for e in again])

    def test_retry_after_an_interrupted_import_adds_nothing(self):
        text = self.status + "a line of mine\n"
        imported = self.edits(text)
        self.assertEqual(user_edits("P", apply(self.records, imported), text, UTC, now=self.clock.tick(120)), [])

    def test_time_zone_change_is_not_an_edit(self):
        plus3 = timezone(timedelta(hours=3))
        self.assertEqual(user_edits("P", self.records, self.status, plus3), [])

    def test_copy_in_from_the_user_survives_deleting_the_original(self):
        line = entry_line(self.records[0], UTC)
        copied = apply(self.records, self.edits(self.status + line + "\n"))
        status = render("P", copied, UTC).status
        without_original = status.replace(line + "\n", "", 1)
        self.assertEqual([(e.kind, e.ref) for e in user_edits("P", copied, without_original, UTC)],
                         [("dismiss", self.records[0].id)])

    def test_user_whitespace_rules(self):
        edits = self.edits(self.status + "  - indented\n\ttabbed\ntrailing   \n" + "y" * 4001 + "\n")
        self.assertEqual([e.text for e in edits], ["  - indented", "\ttabbed", "trailing", "y" * 4001])
        with self.assertRaises(UserEditError):
            self.edits(self.status + "z" * 65537 + "\n")

    def test_two_revision_lines_mean_additions_only(self):
        extra = make(self.clock, "step", "Logo placed")
        records = apply(self.records, [extra])
        text = self.status.replace("- 2026-12-13 11:01 codex: Header fixed\n", "") + "<!-- rev " + extra.id + " +00:00 -->\nmine\n"
        self.assertEqual([(e.kind, e.text) for e in user_edits("P", records, text, UTC)], [("user_line", "mine")])

    def test_without_revision_a_changed_next_becomes_user_lines(self):
        text = self.status.replace("- Ship\n", "- Ship today\n")
        text = "".join(line for line in text.splitlines(True) if not line.startswith("<!-- rev "))
        self.assertEqual([(e.kind, e.text) for e in self.edits(text)], [("user_line", "- Ship today")])

    def test_sixth_next_item_is_kept_even_when_it_repeats_one(self):
        text = self.status.replace("- Ship\n", "- Ship\n- A\n- B\n- C\n- Ship\n")
        edits = self.edits(text)
        self.assertEqual([(e.kind, e.items or e.text) for e in edits],
                         [("next", ("Write tests", "Ship", "A", "B", "C")), ("user_line", "- Ship")])

    def test_edit_of_an_old_next_does_not_override_a_newer_one(self):
        newer = make(self.clock, "next", items=["Plan from the interrupted write"])
        text = self.status.replace("- Ship\n", "- Ship on Friday\n")
        edits = user_edits("P", apply(self.records, [newer]), text, UTC)
        self.assertEqual([(e.kind, e.text) for e in edits], [("user_line", "- Ship on Friday")])

    def test_deleted_heading_causes_no_edits(self):
        text = self.status.replace("## Questions\n", "")
        self.assertEqual(self.edits(text), [])

    def test_retried_next_edit_is_not_repeated(self):
        text = self.status.replace("- Ship\n", "- Ship on Friday\n")
        imported = self.edits(text)
        self.assertEqual([e.kind for e in imported], ["next"])
        self.assertEqual(user_edits("P", apply(self.records, imported), text, UTC, now=self.clock.tick(120)), [])

    def test_deleting_a_next_item_leaves_the_users_copy_alone(self):
        records = apply(self.records, self.edits(self.status.replace("- Ship\n", "- Ship\n- A\n- B\n- C\n- Write tests\n")))
        status = render("P", records, UTC).status
        self.assertIn("## From the user\n- Write tests\n", status)
        edits = user_edits("P", records, status.replace("- Write tests\n", "", 1), UTC)
        self.assertEqual([(e.kind, e.items) for e in edits], [("next", ("Ship", "A", "B", "C"))])

    def test_deleting_the_next_occurrence_of_a_line_the_user_also_wrote(self):
        records = apply(self.records, self.edits(self.status + "- Ship\n"))
        status = render("P", records, UTC).status
        edits = user_edits("P", records, status.replace("- Ship\n", "", 1), UTC)
        self.assertEqual([(e.kind, e.items) for e in edits], [("next", ("Write tests",))])

    def test_identical_steps_hours_apart_read_back_in_another_zone(self):
        early = new_record("codex", "s", "step", text="Build", now=T0)
        late = new_record("codex", "s", "step", text="Build", now=T0 + timedelta(hours=3))
        status = render("P", [early, late], UTC).status
        text = status.replace(entry_line(early, UTC) + "\n", "")
        edits = user_edits("P", [early, late], text, timezone(timedelta(hours=3)))
        self.assertEqual([(e.kind, e.ref) for e in edits], [("dismiss", early.id)])

    def test_editing_a_stamp_in_a_user_line_is_an_edit(self):
        records = apply(self.records, self.edits(self.status + "- 2026-01-01 01:00 ai: a\n"))
        status = render("P", records, UTC).status
        edits = user_edits("P", records, status.replace("01:00 ai: a", "02:00 ai: a"), UTC)
        self.assertEqual(sorted((e.kind, e.text) for e in edits), [("dismiss", ""), ("user_line", "- 2026-01-01 02:00 ai: a")])

    def test_deleting_only_the_next_heading_changes_nothing(self):
        heading = next(line for line in self.status.splitlines() if line.startswith("## Next ("))
        self.assertEqual(self.edits(self.status.replace(heading + "\n", "")), [])

    def test_deleting_the_overflow_notice_keeps_a_user_line_with_the_same_text(self):
        records = list(self.records) + [make(self.clock, "step", f"later {n}") for n in range(8)]
        records = apply(records, user_edits("P", records, render("P", records, UTC).status + "- 1 older in history.md\n", UTC))
        status = render("P", records, UTC).status
        self.assertEqual(status.count("- 1 older in history.md\n"), 2)
        self.assertEqual(user_edits("P", records, status.replace("- 1 older in history.md\n", "", 1), UTC), [])

    def test_without_revision_old_next_items_are_not_user_lines(self):
        records = apply(self.records, [make(self.clock, "next", items=["New"])])
        text = "".join(line for line in self.status.splitlines(True) if not line.startswith("<!-- rev "))
        text = text.replace("- Ship\n", "- Ship\n- extra\n")
        self.assertEqual([e.text for e in user_edits("P", records, text, UTC)], ["- extra"])

    def five_item_note(self):
        records = list(self.records) + [make(self.clock, "next", items=list("ABCDE"))]
        return records, render("P", records, UTC).status

    def test_item_pushed_past_five_becomes_a_user_line(self):
        records, status = self.five_item_note()
        edits = user_edits("P", records, status.replace("- A\n", "- X\n- A\n", 1), UTC)
        self.assertEqual([(e.kind, e.items or e.text) for e in edits],
                         [("next", tuple("XABCD")), ("user_line", "- E")])

    def test_moving_lines_is_not_an_edit(self):
        records = apply(self.records, self.edits(self.status + "\n".join(f"note {n}" for n in range(6)) + "\n"))
        status = render("P", records, UTC).status
        lines = status.split("\n")
        start = lines.index("## From the user")
        block = lines[start:start + 7]
        rest = lines[:start] + lines[start + 7:]
        moved = "\n".join(rest[:1] + [""] + block + [""] + rest[1:])
        self.assertEqual(user_edits("P", records, moved, UTC), [])

    def test_next_item_equal_to_a_step_with_heading_and_step_deleted(self):
        step_line = entry_line(self.records[0], UTC)
        records = apply(self.records, self.edits(self.status.replace("- Ship\n", "- Ship\n" + step_line + "\n")))
        status = render("P", records, UTC).status
        heading = next(line for line in status.splitlines() if line.startswith("## Next ("))
        text = status.replace(step_line + "\n", "", 1).replace(heading + "\n", "")
        self.assertEqual(user_edits("P", records, text, UTC), [])

    def test_retried_next_edit_after_a_newer_ai_next_adds_nothing(self):
        text = self.status.replace("- Ship\n", "- Ship on Friday\n")
        imported = self.edits(text)
        records = apply(self.records, imported + [make(self.clock, "next", items=["AI plan"])])
        self.assertEqual(user_edits("P", records, text, UTC, now=self.clock.tick(120)), [])

    def test_stale_note_does_not_override_a_newer_user_next(self):
        imported = self.edits(self.status.replace("- Ship\n", "- Ship B\n"))
        stale = self.status.replace("- Ship\n", "- Ship C\n")
        edits = user_edits("P", apply(self.records, imported), stale, UTC)
        self.assertEqual([(e.kind, e.text) for e in edits], [("user_line", "- Ship C")])

    def test_partial_import_without_revision_keeps_the_second_identical_line(self):
        text = "".join(line for line in self.status.splitlines(True) if not line.startswith("<!-- rev ")) + "hello\nhello\n"
        first = self.edits(text)
        self.assertEqual([e.text for e in first], ["hello", "hello"])
        retry = user_edits("P", apply(self.records, first[:1]), text, UTC)
        self.assertEqual([(e.text, e.op) for e in retry], [("hello", first[1].op)])

    def test_invalid_offset_means_additions_only(self):
        for offset in ["+24:00", "+00:90"]:
            with self.subTest(offset=offset):
                text = self.status.replace("+00:00 -->", offset + " -->")
                self.assertEqual(self.edits(text), [])

    def test_bullets_moved_out_of_next_stay_in_the_note(self):
        records, status = self.five_item_note()
        records = apply(records, user_edits("P", records, status + "notes\n", UTC))
        status = render("P", records, UTC).status
        moved = status.replace("- A\n- B\n- C\n- D\n- E\n", "").replace("notes\n", "notes\n- A\n- B\n- C\n- D\n- E\n")
        edits = user_edits("P", records, moved, UTC)
        after = render("P", apply(records, edits), UTC).status
        self.assertIn("\n## Next\n", after)
        self.assertIn("notes\n- A\n- B\n- C\n- D\n- E\n", after)

    def test_user_bullet_moved_into_next_joins_the_list(self):
        records = apply(self.records, self.edits(self.status + "- Call the printer\n"))
        status = render("P", records, UTC).status
        moved = status.replace("## From the user\n- Call the printer\n", "").replace("- Ship\n", "- Ship\n- Call the printer\n")
        edits = user_edits("P", records, moved, UTC)
        self.assertEqual(sorted((e.kind, e.items) for e in edits),
                         [("dismiss", ()), ("next", ("Write tests", "Ship", "Call the printer"))])
        after = render("P", apply(records, edits), UTC).status
        self.assertEqual(after.count("Call the printer"), 1)

    def test_stale_note_does_not_undo_a_newer_clearing_of_next(self):
        cleared = self.edits(self.status.replace("- Write tests\n- Ship\n", ""))
        stale = self.status.replace("- Write tests\n", "- Write more tests\n")
        edits = user_edits("P", apply(self.records, cleared), stale, UTC)
        self.assertEqual([(e.kind, e.text) for e in edits], [("user_line", "- Write more tests")])

    def test_deleting_a_user_line_that_matches_a_next_item_with_both_headings(self):
        records = apply(self.records, self.edits(self.status + "- Ship\n"))
        status = render("P", records, UTC).status
        user_ids = [r.id for r in records if r.kind == "user_line"]
        edits = user_edits("P", records, status.replace("## From the user\n- Ship\n", "## From the user\n"), UTC)
        self.assertEqual([(e.kind, e.ref) for e in edits], [("dismiss", user_ids[0])])

    def test_oversized_next_item_is_an_error_naming_it(self):
        text = self.status.replace("- Write tests\n- Ship\n", "- X\n- " + "b" * 301 + "\n")
        with self.assertRaises(UserEditError) as caught:
            self.edits(text)
        self.assertIn("Next item", str(caught.exception))

    def test_sixth_item_keeps_the_list_and_its_author(self):
        records, status = self.five_item_note()
        edits = user_edits("P", records, status.replace("- E\n", "- E\n- F\n"), UTC)
        self.assertEqual([(e.kind, e.text) for e in edits], [("user_line", "- F")])
        after = render("P", apply(records, edits), UTC).status
        self.assertIn("## Next (2026-12-13 11:04 codex)\n- A\n- B\n- C\n- D\n- E\n", after)

    def test_repeated_heading_and_what_follows_it_are_user_lines(self):
        text = self.status + "\n## Now\n## Someday\n- paint the office\n## Next\n- extra\n"
        edits = self.edits(text)
        self.assertEqual([(e.kind, e.text) for e in edits],
                         [("user_line", line) for line in ["## Now", "## Someday", "- paint the office", "## Next", "- extra"]])
        after = render("P", apply(self.records, edits), UTC).status
        self.assertIn("- Write tests\n- Ship\n", after)
        self.assertEqual(user_edits("P", apply(self.records, edits), after, UTC), [])


if __name__ == "__main__":
    unittest.main()
