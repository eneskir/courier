import json
import unittest
from datetime import datetime, timezone

from shared_brain.records import (
    MAX_TEXT_BYTES,
    SCHEMA_VERSION,
    Checkpoint,
    RecordError,
    check_text,
    default_op,
    from_line,
    new_record,
    parse_journal,
    to_line,
)

NOW = datetime(2026, 12, 13, 11, 2, 3, 123456, tzinfo=timezone.utc)


def step(text, **extra):
    return new_record("codex", "thread-1", "step", text=text, now=NOW, **extra)


class TextTests(unittest.TestCase):
    def test_limit_counts_encoded_bytes_not_characters(self):
        emoji = "\U0001F600"  # four bytes in UTF-8
        exact = "ş" * ((MAX_TEXT_BYTES - 4) // 2) + emoji
        self.assertEqual(len(exact.encode("utf-8")), MAX_TEXT_BYTES)
        self.assertEqual(check_text(exact), exact)
        with self.assertRaises(RecordError):
            check_text(exact + "a")
        with self.assertRaises(RecordError):
            check_text("ş" * (MAX_TEXT_BYTES // 2 - 1) + emoji)

    def test_unicode_line_separators_are_rejected(self):
        for separator in ["\x85", "\u2028", "\u2029"]:
            with self.subTest(separator=hex(ord(separator))), self.assertRaises(RecordError):
                check_text(f"fine{separator}## Questions")

    def test_line_breaks_and_controls_are_rejected(self):
        for text in ["done\n## Questions", "done\r\n- 2026-12-13 10:00 claude: forged", "tab\there", "nul\x00"]:
            with self.subTest(text=text), self.assertRaises(RecordError):
                check_text(text)

    def test_empty_and_padded_text_is_rejected(self):
        for text in ["", "   ", " padded", "padded "]:
            with self.subTest(text=text), self.assertRaises(RecordError):
                check_text(text)


class RecordTests(unittest.TestCase):
    def test_round_trip_keeps_every_field(self):
        checkpoint = Checkpoint("C:/work/app", "a" * 40, "main", "f" * 64, "git")
        record = step("Header fixed", checkpoint=checkpoint)
        self.assertEqual(from_line(to_line(record)), record)

    def test_next_carries_items_and_answer_needs_ref(self):
        nxt = new_record("claude", "s", "next", items=["Write tests", "Ship"], now=NOW)
        self.assertEqual(from_line(to_line(nxt)).items, ("Write tests", "Ship"))
        with self.assertRaises(RecordError):
            new_record("claude", "s", "next", items=[str(n) for n in range(6)], now=NOW)
        with self.assertRaises(RecordError):
            new_record("claude", "s", "answer", text="Use Inter", now=NOW)
        question = new_record("claude", "s", "question", text="Which font?", now=NOW)
        answer = new_record("codex", "t", "answer", text="Use Inter", ref=question.id, now=NOW)
        self.assertEqual(from_line(to_line(answer)).ref, question.id)

    def test_tools_cannot_write_user_records_and_the_user_cannot_write_steps(self):
        with self.assertRaises(RecordError):
            new_record("codex", "t", "user_line", text="mine", now=NOW)
        with self.assertRaises(RecordError):
            new_record("user", "", "step", text="mine", now=NOW)
        self.assertEqual(new_record("user", "", "user_line", text="mine", now=NOW).by, "user")

    def test_same_submission_in_the_same_minute_is_one_operation(self):
        first = step("Header fixed")
        later = new_record("codex", "thread-1", "step", text="Header fixed", now=NOW.replace(second=59))
        self.assertEqual(first.op, later.op)
        self.assertNotEqual(first.id, later.id)
        explicit = step("Header fixed", op="retry-2")
        self.assertNotEqual(explicit.op, first.op)
        self.assertNotEqual(default_op("codex", "thread-2", "step", "Header fixed", (), "", NOW), first.op)

    def test_evidence_round_trips_and_only_its_records_need_schema_2(self):
        record = step("Tests pass", evidence=["8c250a5", "https://example.org/pr/7", "docs/report.md"])
        line = json.loads(to_line(record))
        self.assertEqual((line["v"], line["ev"]), (2, ["8c250a5", "https://example.org/pr/7", "docs/report.md"]))
        self.assertEqual(from_line(to_line(record)), record)
        self.assertEqual(json.loads(to_line(step("Tests pass")))["v"], 1)
        self.assertNotEqual(record.op, step("Tests pass").op)
        self.assertEqual(step("Tests pass").op, default_op("codex", "thread-1", "step", "Tests pass", (), "", NOW))

    def test_bad_evidence_is_rejected(self):
        cases = {
            "next": lambda: new_record("codex", "t", "next", items=["Ship"], now=NOW, evidence=["8c250a5"]),
            "question": lambda: new_record("codex", "t", "question", text="Which?", now=NOW, evidence=["8c250a5"]),
            "space": lambda: step("x", evidence=["two words"]),
            "empty": lambda: step("x", evidence=[""]),
            "too many": lambda: step("x", evidence=[f"c{n}" for n in range(6)]),
            "too long": lambda: step("x", evidence=["a" * 201]),
            "control": lambda: step("x", evidence=["a\x07b"]),
        }
        for name, make in cases.items():
            with self.subTest(name), self.assertRaises(RecordError):
                make()

    def test_distinct_refs_are_distinct_operations(self):
        first = new_record("codex", "s", "answer", text="Yes", ref="a" * 12, now=NOW)
        second = new_record("codex", "s", "answer", text="Yes", ref="b" * 12, now=NOW)
        self.assertNotEqual(first.op, second.op)

    def test_schema_violations_are_rejected(self):
        good = json.loads(to_line(step("ok")))
        cases = {
            "newer version": {**good, "v": SCHEMA_VERSION + 1},
            "evidence in schema 1": {**good, "ev": ["8c250a5"]},
            "empty evidence": {**good, "v": 2, "ev": []},
            "evidence not text": {**good, "v": 2, "ev": [5]},
            "unknown field": {**good, "extra": 1},
            "local time": {**good, "at": "2026-12-13 14:02"},
            "bad id": {**good, "id": "XYZ"},
            "wrong type": {**good, "text": 5},
            "bool version": {**good, "v": True},
            "version zero": {**good, "v": 0},
        }
        for name, data in cases.items():
            with self.subTest(name), self.assertRaises(RecordError):
                from_line(json.dumps(data))
        with self.assertRaises(RecordError):
            from_line('{"v":1,"v":1}')


class JournalTests(unittest.TestCase):
    def test_interrupted_last_line_is_reported_not_fatal(self):
        text = to_line(step("one")) + to_line(step("two"))[:20]
        journal = parse_journal(text)
        self.assertEqual([r.text for r in journal.records], ["one"])
        self.assertTrue(journal.incomplete_tail)

    def test_broken_middle_line_is_fatal(self):
        text = to_line(step("one")) + "{broken\n" + to_line(step("two"))
        with self.assertRaisesRegex(RecordError, "line 2"):
            parse_journal(text)

    def test_complete_last_line_without_newline_is_kept(self):
        journal = parse_journal(to_line(step("one")).rstrip("\n"))
        self.assertEqual(len(journal.records), 1)
        self.assertFalse(journal.incomplete_tail)

    def test_duplicate_record_id_is_fatal(self):
        line = to_line(step("one"))
        with self.assertRaises(RecordError):
            parse_journal(line + line)


class CorruptInputTests(unittest.TestCase):
    def test_unpaired_surrogate_is_a_record_error(self):
        line = to_line(new_record("claude", "s1", "step", text="fine")).replace('"fine"', '"\\ud800"')
        with self.assertRaises(RecordError):
            from_line(line)

    def test_unreadable_json_is_a_record_error(self):
        line = to_line(new_record("claude", "s1", "step", text="fine"))
        for broken in [line.replace('"v":1', '"v":' + "9" * 5000), "[" * 100000 + "]" * 100000]:
            with self.subTest(broken=broken[:20]), self.assertRaises(RecordError):
                from_line(broken)

    def test_empty_operation_id_is_refused(self):
        with self.assertRaises(RecordError):
            new_record("claude", "s1", "step", text="first", op="")


if __name__ == "__main__":
    unittest.main()
