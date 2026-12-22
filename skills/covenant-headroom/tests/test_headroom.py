import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from headroom import check, movement


class Checks(unittest.TestCase):
    def test_strict_limit(self):
        self.assertFalse(check("105", "35", "<", "3", "2.9")["meets"])

    def test_certificate_delta(self):
        self.assertEqual(check("105", "35", "<=", "3", "2.9")["certificate_difference"], "1/10")

    def test_repeating_fraction(self):
        self.assertTrue(check("1", "3", ">", "0.3333333333333333", "0")["meets"])

    def test_minimum_miss(self):
        self.assertEqual(check("1", "2", ">=", "1", "0")["headroom"], "-1/2")

    def test_zero_denominator(self):
        with self.assertRaises(ValueError):
            check("1", "0", "<", "1", "0")

    def test_nonfinite_input(self):
        with self.assertRaises(ValueError):
            check("NaN", "3", "<", "1", "0")

    def test_boolean_input(self):
        with self.assertRaises(ValueError):
            check(True, "1", "<", "1", "0")


class Movement(unittest.TestCase):
    def test_step_down(self):
        self.assertEqual(movement("<=", ("32", "10", "3.5"), ("30", "10", "3.1")),
                         {"performance": "1/5", "terms": "-2/5", "change_in_room": "-1/5"})

    def test_floor(self):
        self.assertEqual(movement(">", ("1", "3", "1"), ("2", "3", "1"))["change_in_room"], "1/3")

    def test_zero(self):
        with self.assertRaises(ValueError):
            movement("<", ("1", "0", "1"), ("1", "1", "1"))
