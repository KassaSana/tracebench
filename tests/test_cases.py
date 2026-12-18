import json
import unittest
import audit_cases as ac
from docs.order_check import check_order


class GradingTests(unittest.TestCase):
    def test_replay_panels(self):
        saved = json.loads(ac.REPORT.read_text())["tasks"]
        for n, (good, alt, samples) in ac.panels().items():
            record = saved[f"HumanEval/{n}"]
            for label, fn in (("control", good), ("alternative", alt)):
                self.assertEqual(record["probes"][label], ac.score(fn, samples))
                self.assertEqual(record["original"][label]["failures"], [])
            self.assertEqual(record["probes"]["control"]["passed"], len(samples))
            self.assertEqual(len(record["probes"]["alternative"]["failures"]),
                             {0: 12, 26: 26, 99: 8}[n])

    def test_equality(self):
        self.assertFalse(ac.strict([0, 1], 1))
        self.assertTrue(ac.inclusive([0, 1], 1))
        self.assertTrue(ac.strict([1, 1], 1))

    def test_order(self):
        self.assertEqual(ac.stable([2, 1, 0, 1]), [2, 0])
        self.assertEqual(ac.sorted_survivors([2, 1, 0, 1]), [0, 2])

    def test_downloadable_check(self):
        check_order(ac.stable)
        check_order(lambda xs: [x for x in xs if xs.count(x) == 1])
        for values in ([2, 0], [2, 1, 0, 1]):
            with self.subTest(values=values), self.assertRaises(AssertionError):
                check_order(lambda xs: ac.sorted_survivors(xs) if xs == values else ac.stable(xs))

    def test_precision(self):
        self.assertEqual(ac.decimal_round("-1.5"), -2)
        self.assertEqual(ac.decimal_round("1.49999999999999999"), 1)
        self.assertEqual(ac.float_round("1.49999999999999999"), 2)

    def test_pair_policy(self):
        xs = [0, 1, 2]
        for pair in [(0, 1), (1, 2)]:
            self.assertTrue(ac.valid_pair(xs, pair))
        for pair in [(0, 2), (0, 0), (1, 0), (2, 3), (1,)]:
            self.assertFalse(ac.valid_pair(xs, pair))
        self.assertTrue(ac.valid_pair([0, 0, 1], (0, 0)))
        ties = json.loads(ac.REPORT.read_text())["tasks"]["HumanEval/20"]["hypothetical_tie_checks"]
        self.assertEqual(len(ties), 6)
        for row in ties:
            self.assertTrue(row["property_accepts_right"])
            self.assertFalse(row["exact_accepts_right"])
            self.assertTrue(ac.valid_pair(row["xs"], tuple(row["right"])))

    def test_reject_changed_archive(self):
        with self.assertRaises(ValueError):
            ac.read_tasks(b"edited")

    def test_unsupported_test_is_not_skipped(self):
        with self.assertRaises(ValueError):
            list(ac.cases({"task_id": "example", "test": "def check(candidate): pass"}))
