import tempfile
import unittest
from pathlib import Path

import tracebench as tb

REPORT = '{"results": {"summary": {"tests": 3}}}'
EMPTY = '{"results": {"summary": {"tests": 0}}}'


class RunnerTests(unittest.TestCase):
    def test_reward(self):
        for text, is_json, want in [
            ("1\n", False, "pass"), ("0", False, "fail"), ("0.9", False, "fail"),
            ("", False, "error"), ("nan?", False, "error"),
            ('{"reward": 1}', True, "pass"), ('{"a": 1, "b": 0}', True, "fail"),
            ("{}", True, "error"), ("{", True, "error"), ("null", True, "error"),
        ]:
            with self.subTest(text=text):
                self.assertEqual(tb.parse_reward(text, is_json), want)

    def test_broken_grader_is_not_a_rejection(self):
        self.assertEqual(tb.grade("fail", REPORT, True), "fail")
        for report in (None, "", EMPTY, "{}"):
            self.assertEqual(tb.grade("fail", report, True), "error")
        self.assertEqual(tb.grade("fail", None, False), "fail")

    def test_verdicts(self):
        good, bad = tb.Case("accept-x", "accept"), tb.Case("reject-x", "reject")
        self.assertEqual(tb.judge(good, ["pass"], None), "agrees")
        self.assertEqual(tb.judge(good, ["fail"], "accept"), "false rejection")
        self.assertEqual(tb.judge(bad, ["pass"], "reject"), "false acceptance")
        self.assertEqual(tb.judge(bad, ["pass", "fail"], None), "unstable grade")
        self.assertEqual(tb.judge(bad, ["pass", "error"], None), "inconclusive")
        self.assertEqual(tb.judge(good, ["fail"], "reject"), "label disputed")
        self.assertEqual(tb.judge(tb.Case("reference", "accept"), ["pass"], "reject"),
                         "reference breaks instruction")

    def test_variant_must_quote_the_instruction(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "reject-x.sh"
            path.write_text("# quote: at most  two\n# why: it uses three\n")
            self.assertEqual(tb.read_variant(path, "Use at most\ntwo files.").expect, "reject")
            with self.assertRaises(tb.AuditError):
                tb.read_variant(path, "Use any number of files.")
            path.write_text("# quote: at most two\n# why:\n")
            with self.assertRaises(tb.AuditError):
                tb.read_variant(path, "at most two")

    def test_shipped_variants_have_a_quote_and_reason(self):
        for path in Path("audits").glob("*/*-*.sh"):
            with self.subTest(path=path):
                self.assertTrue(tb.read_variant(path, path.read_text()).why)

    def test_saved_results_match_their_grades(self):
        """Every saved verdict follows from its own grades and witness label."""
        import json
        for path in Path("audits").glob("**/result.json"):
            for row in json.loads(path.read_text())["cases"]:
                with self.subTest(path=path, case=row["case"]):
                    case = tb.Case(row["case"], row["expect"])
                    self.assertEqual(tb.judge(case, row["grades"], row["witness"]), row["verdict"])

    def test_file_digest(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "Dockerfile"
            self.assertIsNone(tb.file_digest(path))
            path.write_text("FROM scratch\n")
            self.assertEqual(len(tb.file_digest(path)), 64)


if __name__ == "__main__":
    unittest.main()
