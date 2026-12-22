import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from interaction import decompose


class Interaction(unittest.TestCase):
    def test_price_volume(self):
        self.assertEqual(decompose(100, 90, 90, 81),
                         dict(first=-10, second=-10, interaction=1, total_change=-19))

    def test_additive(self):
        self.assertEqual(decompose(-10, 0, -20, -10)["interaction"], 0)

    def test_opposite_shocks(self):
        self.assertEqual(decompose(100, 120, 90, 108)["interaction"], -2)

    def test_invalid_units(self):
        with self.assertRaises(ValueError):
            decompose(0, 0.5, 0, 1)
