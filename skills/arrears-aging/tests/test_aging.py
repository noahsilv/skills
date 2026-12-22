import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from aging import age


class Cases(unittest.TestCase):
    def test_partial(self):
        self.assertEqual(age("2030-04-10", [("a", "2030-04-01", 40, 15)])["overdue"], 25)

    def test_today(self):
        self.assertEqual(age("2030-04-10", [("a", "2030-04-10", 40, 0)])["overdue"], 0)

    def test_leap(self):
        self.assertEqual(age("2032-03-01", [("a", "2032-02-28", 2, 0)])["installments"]["a"]["days_past_due"], 2)

    def test_settled(self):
        self.assertEqual(age("2030-04-10", [("a", "2030-04-01", 40, 40)])["installments"]["a"]["status"], "settled")

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            age("2030-04-10", [("a", "2030-04-10", 1, 0)] * 2)

    def test_overpayment(self):
        with self.assertRaises(ValueError):
            age("2030-04-10", [("a", "2030-04-10", 1, 2)])
