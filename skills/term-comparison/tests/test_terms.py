import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from terms import compare


class Checks(unittest.TestCase):
    def test_omission(self):
        self.assertEqual(list(compare([("a", "1", "p")], []))[0]["status"], "missing")

    def test_additions_and_changes(self):
        self.assertEqual([t["status"] for t in compare([("a", "1", "p")], [("b", "3", "p"), ("a", "2", "q")])], ["changed", "added"])

    def test_equivalent_values(self):
        self.assertEqual(list(compare([("a", "1", "p")], [("a", "1", "q")]))[0]["status"], "same")

    def test_empty_baseline(self):
        with self.assertRaises(ValueError):
            list(compare([], []))

    def test_duplicate_ids(self):
        with self.assertRaises(ValueError):
            list(compare([("a", "1", "p")] * 2, []))

    def test_empty_locator(self):
        with self.assertRaises(ValueError):
            list(compare([("a", "1", "")], []))

    def test_malformed_row(self):
        with self.assertRaises(ValueError):
            list(compare(["abc"], []))
