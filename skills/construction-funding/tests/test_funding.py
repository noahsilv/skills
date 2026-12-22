import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from funding import fund


class Cases(unittest.TestCase):
    def test_invoice(self):
        self.assertEqual(fund([40, 80], 30, 75)[1]["gap"], 15)

    def test_shock(self):
        self.assertEqual(fund([45, 80], 30, 75)[1]["gap"], 20)

    def test_no_draw(self):
        self.assertEqual(fund([5], 5, 10)[0]["undrawn"], 10)

    def test_empty(self):
        with self.assertRaises(ValueError):
            fund([], 0, 1)

    def test_negative(self):
        with self.assertRaises(ValueError):
            fund([1, -1], 0, 1)
