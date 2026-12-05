"""Stdlib unittest for eval.score parsing/normalization edge cases.

Run: python -m unittest   (from repo root)
"""

import unittest

from eval import score


def task(answer_type, gold, **kw):
    t = {"id": "t", "answer_type": answer_type, "gold": gold}
    t.update(kw)
    return t


class TestParseAnswer(unittest.TestCase):
    def test_last_answer_line_wins(self):
        r = score.parse_answer("ANSWER: first\nmore\nAnswer: second")
        self.assertEqual(r, "second")

    def test_case_insensitive_and_whitespace(self):
        self.assertEqual(score.parse_answer("  answer:  hello  "), "hello")

    def test_unparseable(self):
        self.assertIsNone(score.parse_answer("no answer here"))
        self.assertIsNone(score.parse_answer(""))

    def test_answer_line_not_at_start(self):
        r = score.parse_answer("reasoning blah\nANSWER: 42")
        self.assertEqual(r, "42")


class TestNormalize(unittest.TestCase):
    def test_punct_case_whitespace(self):
        self.assertEqual(score.normalize('  "Velmorra."  '), "velmorra")

    def test_markdown_bold(self):
        self.assertEqual(score.normalize("**Thrilvane**"), "thrilvane")

    def test_hyphens_collapse(self):
        self.assertEqual(score.normalize("well -  known"), "well known")
        self.assertEqual(score.normalize("a-b   c"), "a b c")

    def test_unicode_nfc(self):
        self.assertEqual(score.normalize("café"), score.normalize("café"))


class TestChoice(unittest.TestCase):
    def test_letter(self):
        t = task("choice", "Velmorra", choices=["Thandril", "Velmorra"])
        r = score.score_response("ANSWER: B", t)
        self.assertTrue(r["correct"] and r["parseable"])

    def test_option_text(self):
        t = task("choice", "Velmorra", choices=["Thandril", "Velmorra"])
        self.assertTrue(score.score_response("ANSWER: Velmorra", t)["correct"])

    def test_gold_letter(self):
        t = task("choice", "B", choices=["X", "Y"])
        self.assertTrue(score.score_response("ANSWER: (b)", t)["correct"])

    def test_wrong(self):
        t = task("choice", "Velmorra", choices=["Thandril", "Velmorra"])
        self.assertFalse(score.score_response("ANSWER: A", t)["correct"])


class TestNumber(unittest.TestCase):
    def test_exact_int(self):
        t = task("number", 240)
        self.assertTrue(score.score_response("ANSWER: 240", t)["correct"])

    def test_commas_dollar_percent(self):
        t = task("number", 240)
        self.assertTrue(score.score_response("ANSWER: $240", t)["correct"])
        t2 = task("number", 1200)
        self.assertTrue(score.score_response("ANSWER: 1,200", t2)["correct"])
        t3 = task("number", 45)
        self.assertTrue(score.score_response("ANSWER: 45%", t3)["correct"])

    def test_tolerance(self):
        t = task("number", 100, tolerance=5)
        self.assertTrue(score.score_response("ANSWER: 104", t)["correct"])
        self.assertFalse(score.score_response("ANSWER: 106", t)["correct"])

    def test_default_exact(self):
        t = task("number", 100)
        self.assertFalse(score.score_response("ANSWER: 100.5", t)["correct"])


class TestExact(unittest.TestCase):
    def test_alias_list(self):
        t = task("exact", ["thrilvane", "thrilvanes"])
        self.assertTrue(score.score_response("ANSWER: Thrilvanes", t)["correct"])

    def test_hyphen_alias(self):
        t = task("exact", "time out")
        self.assertTrue(score.score_response("ANSWER: time-out", t)["correct"])

    def test_wrong(self):
        t = task("exact", "thrilvane")
        self.assertFalse(score.score_response("ANSWER: lantern", t)["correct"])


class TestSet(unittest.TestCase):
    def test_order_and_and(self):
        t = task("set", ["red", "green", "blue"])
        self.assertTrue(score.score_response(
            "ANSWER: blue, red and green", t)["correct"])

    def test_semicolon(self):
        t = task("set", ["a", "b"])
        self.assertTrue(score.score_response("ANSWER: a; b", t)["correct"])

    def test_missing_item_wrong(self):
        t = task("set", ["a", "b"])
        self.assertFalse(score.score_response("ANSWER: a", t)["correct"])

    def test_extra_item_wrong(self):
        t = task("set", ["a"])
        self.assertFalse(score.score_response("ANSWER: a, b", t)["correct"])


class TestUnparseable(unittest.TestCase):
    def test_unparseable_flagged(self):
        t = task("exact", "x")
        r = score.score_response("I have no idea.", t)
        self.assertFalse(r["correct"])
        self.assertFalse(r["parseable"])


if __name__ == "__main__":
    unittest.main()
