import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from checklist import review

DAY = "2030-01-01"
ROW = ("x", "A", "waived", "p", DAY, DAY)


class Checks(unittest.TestCase):
    def test_missing_record(self):
        self.assertEqual(review("A", DAY, ["x"], [])["open"], ["x"])

    def test_inclusive_dates(self):
        self.assertEqual(review("A", DAY, ["x"], [ROW])["open"], [])

    def test_wrong_event(self):
        self.assertEqual(review("B", DAY, ["x"], [ROW])["open"], ["x"])

    def test_expired(self):
        self.assertEqual(review("A", "2031-01-01", ["x"], [ROW])["open"], ["x"])

    def test_missing_source(self):
        self.assertEqual(review("A", DAY, ["x"], [("x", "A", "accepted", "", DAY, DAY)])["open"], ["x"])

    def test_pending(self):
        self.assertEqual(review("A", DAY, ["x"], [("x", "A", "submitted", "p", DAY, DAY)])["open"], ["x"])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            review("A", DAY, ["x"], [ROW, ROW])

    def test_empty_requirements(self):
        with self.assertRaises(ValueError):
            review("A", DAY, [], [])
