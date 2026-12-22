import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from bridge import bridge


class Cases(unittest.TestCase):
    def test_growth(self):
        self.assertEqual(bridge([30, 10, 20], [45, 14, 28])["cash_effect"], -11)

    def test_offset(self):
        self.assertEqual(bridge([30, 10, 20], [45, 14, 39])["cash_effect"], 0)

    def test_collection(self):
        self.assertEqual(bridge([3, 0, 0], [1, 0, 0])["cash_effect"], 2)

    def test_length(self):
        with self.assertRaises(ValueError):
            bridge([], [1, 2, 3])

    def test_float(self):
        with self.assertRaises(ValueError):
            bridge([1.0, 2, 3], [1, 2, 3])
