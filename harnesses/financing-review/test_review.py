"""Exercise the review on controlled edits to independent temporary files."""
import json
import subprocess
import sys
from pathlib import Path
import tempfile
import unittest

import run


def replace(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.original = self.root / "original"
        run.setup(self.original)
        run.prepare_review(self.original)

    def test_real_breach_and_pending_review(self):
        report = run.inspect(self.original)
        self.assertEqual(report["debt"]["counts"], {"PASS": 21})
        self.assertEqual(report["debt"]["breaches"], ["Y3"])
        self.assertEqual(report["debt"]["workbook_recalculation"], "not_run")
        self.assertEqual(report["terms"]["conflicts"], [])
        self.assertEqual(len(report["followup"]), 4)
        self.assertEqual(report["status"], "PENDING_INDEPENDENT_REVIEW")
        self.assertEqual(report["review"]["status"], "PENDING")
        self.assertEqual(report["review"]["counts"]["expected_pairs"], 8)

    def test_replacement_offer_does_not_update_decision(self):
        changed = self.root / "revised"
        run.setup(changed, revised=True)
        run.prepare_review(changed)
        old = run.inspect(self.original)
        new = run.inspect(changed)
        self.assertEqual(new["status"], "BLOCKED")
        self.assertEqual(old["terms"]["accepted_decision"], new["terms"]["accepted_decision"])
        self.assertEqual(new["brief_findings"], ["proposed-terms"])
        self.assertEqual([c["field"] for c in new["terms"]["conflicts"]],
                         ["currency", "effective", "period", "status", "approval_support"])
        impact = run.impacts(old["sources"], new["sources"])
        self.assertEqual(list(impact["changed_sources"]), ["offer"])
        self.assertEqual(impact["reusable"], ["debt-checks", "diligence-list"])
        self.assertIn("review", impact["stale"])

    def test_mismatch_with_same_currency_has_two_locators(self):
        offer = run.read(self.original, "offer")
        offer["amount"] = "100001"
        replace(self.original / "offer.txt", offer)
        result = run.inspect(self.original)
        issue, = result["terms"]["conflicts"]
        self.assertEqual(issue["field"], "amount")
        self.assertEqual(issue["source"]["locator"], "amount")
        self.assertEqual(issue["model"]["locator"], "initial_debt")
        self.assertEqual(result["review"]["status"], "STALE")

    def test_changed_scale_is_not_a_rounding_difference(self):
        offer = run.read(self.original, "offer")
        offer["unit"] = "millions"
        replace(self.original / "offer.txt", offer)
        self.assertEqual(run.inspect(self.original)["terms"]["conflicts"][0]["field"], "amount")
        offer["unit"] = "bags"
        replace(self.original / "offer.txt", offer)
        with self.assertRaisesRegex(ValueError, "monetary unit"):
            run.inspect(self.original)

    def test_wrong_covenant_label_and_opening_debt(self):
        broken = self.root / "broken"
        run.setup(broken, errors=True)
        run.prepare_review(broken)
        result = run.inspect(broken)
        self.assertEqual(result["brief_findings"], ["coverage"])
        self.assertEqual(result["debt"]["counts"], {"FAIL": 5, "PASS": 16})
        kinds = {i["check"] for i in result["debt"]["findings"]}
        self.assertEqual(kinds, {"opening_debt", "closing_debt", "debt_service", "dscr", "covenant"})

    def test_changed_diligence_evidence_invalidates_saved_report(self):
        (self.original / "rounds/evidence/register.txt").write_bytes(b"Changed after review.")
        with self.assertRaisesRegex(ValueError, "digest changed"):
            run.inspect(self.original)

    def test_changed_review_scope_cannot_shrink_the_checklist(self):
        path = self.original / "inventory.json"
        manifest = run.coverage.load_json(path)
        manifest["checks"].pop()
        replace(path, manifest)
        self.assertEqual(run.inspect(self.original)["review"]["status"], "STALE")

    def simulated_review(self, reviewer="Example second reader"):
        path = self.original / "review.json"
        packet = run.coverage.load_json(path)
        packet["records"] = []
        inventory = run.coverage.load_json(self.original / "inventory.json")
        citations = {"ACCEPTED": '"id": "D-7"', "OFFER": '"amount": "100000"',
                     "MEMO": '"status": "proposed"', "RISK": '"period": "Y1"',
                     "MODEL": '"initial_debt": "100"', "FOLLOWUP": '"part_id": "permit"'}
        for unit in inventory["units"]:
            for check in run.CHECKS:
                references = sorted(run.REQUIRED_SUPPORT[unit["id"]])
                packet["records"].append({
                    "unit_id": unit["id"], "check": check, "reviewer": reviewer,
                    "quote": unit["text"].strip(), "comment": "Simulated check for the test fixture.",
                    "status": "closed", "resolution": "Fixture only.", "verdict": "no-change",
                    "support": [{"source_id": key, "quote": citations[key]} for key in references]})
        replace(path, packet)
        return packet

    def test_complete_records_do_not_establish_independence(self):
        self.simulated_review()
        result = run.inspect(self.original)
        self.assertEqual(result["review"]["counts"]["valid_unique_pairs"], 8)
        self.assertEqual(result["review"]["status"], "RECORDS_CHECKED")
        self.assertEqual(result["review"]["independent_signoff"], "not_verified")
        self.assertEqual(result["status"], "PENDING_INDEPENDENT_REVIEW")

    def test_self_review_or_missing_citation_is_insufficient(self):
        self.simulated_review(reviewer=run.AUTHOR.upper())
        self.assertEqual(run.review_state(self.original)["status"], "NEEDS_REVIEWER_OR_EVIDENCE")
        packet = self.simulated_review()
        packet["records"][0]["support"] = []
        replace(self.original / "review.json", packet)
        self.assertEqual(run.review_state(self.original)["status"], "NEEDS_REVIEWER_OR_EVIDENCE")

    def test_incomplete_review_and_unsupported_quote(self):
        packet = self.simulated_review()
        packet["records"].pop()
        packet["records"][0]["support"][0]["quote"] = "Unrelated approval"
        replace(self.original / "review.json", packet)
        self.assertEqual(run.review_state(self.original)["status"], "INCOMPLETE")

    def test_edited_note_invalidates_the_prior_review(self):
        self.simulated_review()
        path = self.original / "decision.md"
        path.write_bytes(path.read_bytes().replace(b"90 million", b"95 million"))
        result = run.inspect(self.original)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["brief_findings"], ["prior-decision"])
        self.assertEqual(result["review"]["status"], "STALE")
        self.assertEqual(result["review"]["counts"]["valid_unique_pairs"], 0)

    def test_relative_output_matches_the_documented_example(self):
        work = self.root / "checkout"
        work.mkdir()
        process = subprocess.run([sys.executable, str(run.HERE / "run.py"), "--out", "../financing-example"],
                                 cwd=work, capture_output=True)
        self.assertEqual(process.returncode, 0, process.stderr)
        summary = json.loads(process.stdout)
        self.assertEqual(summary["original"], "PENDING_INDEPENDENT_REVIEW")
        self.assertEqual(summary, run.coverage.load_json(self.root / "financing-example/summary.json"))

    def test_refuses_existing_output(self):
        with self.assertRaises(FileExistsError):
            run.demo(self.original)


if __name__ == "__main__":
    unittest.main()
