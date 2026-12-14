"""Check the routing measurements and fixture contract separately from the CLI."""
import copy
import unittest

import run


class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = run.router.load_json(run.CASES)
        cls.catalog = run.router.load_json(run.CATALOG)
        cls.owners = {c["id"] for c in cls.catalog["skills"]}

    def test_fixture_contract(self):
        run.check_cases(self.rows, self.owners)
        self.assertEqual(105, sum(not c.get("reserved") for c in self.rows))
        self.assertFalse(any(c.get("reserved") and c.get("exclude") for c in self.rows))

    def test_duplicate_request_normalizes_whitespace_and_case(self):
        rows = copy.deepcopy(self.rows)
        rows[1]["query"] = " " + rows[0]["query"].upper().replace(" ", "  ")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            run.check_cases(rows, self.owners)

    def test_rejects_malformed_exclusions_and_unbalanced_split(self):
        for change in ({"exclude": self.rows[0]["owner"]}, {"reserved": True},
                       {"reserved": 1}, {"exclude": "unknown"}, {"answer": "injected"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                run.check_cases([dict(self.rows[0], **change)] + self.rows[1:], self.owners)

    def test_stability_is_separate_from_accuracy(self):
        case = {"query": "Use skill-router.", "owner": "workbook-tieout"}
        counts = run.counts(run.measure(self.catalog, 3, [(1, case)]))
        self.assertEqual(counts["first"], 0)
        self.assertEqual(counts["mode_first"], [0] * len(run.PREFIXES))
        self.assertEqual(counts["stable"], [1] * len(run.PREFIXES))
        self.assertIsNone(counts["unrecognized"])

    def test_explicit_exclusion_is_checked_at_the_result_limit(self):
        case = {"query": "Use debt-schedule. Skip workbook-tieout.",
                "owner": "debt-schedule", "exclude": "workbook-tieout"}
        before, after = (run.counts(run.measure(self.catalog, v, [(1, case)])) for v in (1, 3))
        self.assertEqual(before["violations"], 1)
        self.assertEqual(after["violations"], 0)
        self.assertEqual(after["unrecognized"], 0)
        self.assertEqual(after["mode_violations"], [0] * len(run.PREFIXES))


if __name__ == "__main__":
    unittest.main()
