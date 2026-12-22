import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from waterfall import allocate


class Cases(unittest.TestCase):
    def test_reserve(self):
        self.assertEqual(allocate(90, 25, 55, 15)["reserve"], {"paid": 10, "shortfall": 5})

    def test_surplus(self):
        self.assertEqual(allocate(102, 25, 55, 15)["residual"], 7)

    def test_priority(self):
        self.assertEqual(allocate(10, 12, 10, 1)["debt"]["paid"], 0)

    def test_boolean(self):
        with self.assertRaises(ValueError):
            allocate(True, 1, 1, 1)

    def test_negative(self):
        with self.assertRaises(ValueError):
            allocate(2, 1, 1, -1)
