import unittest
from run import run


class Collections(unittest.TestCase):
    def test_base(self):
        case = run(45)
        self.assertEqual(case["cash"], 99)
        self.assertEqual(case["payments"]["residual"], 4)
        self.assertEqual(case["aging"]["overdue"], 0)

    def test_delay(self):
        case = run(70)
        self.assertEqual(case["payments"]["debt"]["paid"], 49)
        self.assertEqual(case["aging"]["overdue"], 6)
        self.assertEqual(case["aging"]["installments"]["loan"]["days_past_due"], 9)

    def test_exact_debt_coverage(self):
        case = run(64)
        self.assertEqual(case["aging"]["overdue"], 0)
        self.assertEqual(case["payments"]["reserve"]["shortfall"], 15)

    def test_cash_identity(self):
        for balance in range(145):
            case = run(balance)
            payment = case["payments"]
            self.assertEqual(case["cash"], 144 - balance)
            self.assertEqual(sum(payment[k]["paid"] for k in ("operations", "debt", "reserve"))
                             + payment["residual"], case["cash"])
            self.assertEqual(case["aging"]["overdue"], min(55, max(0, balance - 64)))
