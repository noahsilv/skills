import unittest
from run import original, blanket, selective, score


class Patches(unittest.TestCase):
    def test_reproduce(self):
        self.assertEqual(score(original), ["reported defect", "unknown type", "negative magnitude"])

    def test_regression(self):
        self.assertEqual(score(blanket), ["preserved sale", "unknown type", "negative magnitude"])

    def test_repair(self):
        self.assertEqual(score(selective), [])

    def test_range(self):
        for amount in range(101):
            self.assertEqual(selective("sale", amount), amount)
            self.assertEqual(selective("refund", amount), -amount)
