from contextlib import redirect_stderr
import copy
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import verify_cases as verifier


class PriceReview(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.data = json.loads((ROOT / "examples/cases.json").read_text())
        self.basis = json.loads((ROOT / "examples/price-basis.json").read_text())
        self.input = self.folder / "cases.json"
        self.record = self.folder / "prices.json"
        self.report = self.folder / "run/report.json"

    def run_engine(self):
        self.input.write_text(json.dumps(self.data))
        subprocess.run([sys.executable, "scripts/scenario_analysis.py", self.input, "--out",
                        self.report.parent], cwd=ROOT, capture_output=True, check=True)

    def review(self, code=0, report=True):
        self.input.write_text(json.dumps(self.data))
        self.record.write_text(json.dumps(self.basis))
        args = [sys.executable, "scripts/verify_cases.py", self.input, self.record]
        if report:
            args.extend(["--report", self.report])
        result = subprocess.run(args, cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return json.loads(result.stdout) if code != 2 else result.stderr

    def test_different_series_market_unit_and_period_status(self):
        source = self.basis["source"]
        source.update(series="diesel", market="Inland", currency="GBP", scale=1000, per="litre")
        source["observations"][1].update(start_date="2028-02-01", status="actual", price="45")
        result = self.review(1, report=False)
        self.assertEqual(result["mismatches"], ["series", "market", "currency", "scale", "price denominator",
                                                "Year_2.start_date", "Year_2.status", "Year_2.price"])
        self.assertEqual(result["declared_rights"]["benchmark"], "allowed")

    def test_rights_are_independent_of_fit_and_each_other(self):
        for decision in ("unknown", "denied"):
            self.basis["rights"] = {"benchmark": decision, "redistribute": "allowed"}
            result = self.review(1)
            self.assertEqual(result["mismatches"], [])
            self.assertEqual(result["status"], "BLOCKED")
            self.assertNotIn("named_cases", result)
        self.basis["rights"] = {"benchmark": "allowed", "redistribute": "denied"}
        self.assertEqual(self.review(report=False)["status"], "BASIS_MATCH")
        self.run_engine()
        self.assertEqual(self.review()["declared_rights"]["redistribute"], "denied")

    def test_capture_price_uses_effective_volume_by_case(self):
        self.data["cases"].extend([
            {"id": "late", "overrides": {"volume": {"operation": "replace", "values": ["0", "0", "7"]}}},
            {"id": "idle", "overrides": {"volume": {"operation": "multiply", "values": ["0"] * 3}}}])
        self.run_engine()
        result = self.review()
        self.assertEqual(result["status"], "RECONCILED")
        rows = result["named_cases"]
        self.assertEqual(rows[0]["capture_price"], "1520/33")
        self.assertEqual(rows[0]["capture_price_display"], "46.06")
        self.assertEqual(rows[-2]["capture_price"], "47/1")
        self.assertIsNone(rows[-1]["capture_price"])

    def test_stale_input_and_modified_summary(self):
        self.run_engine()
        self.data["base_assumptions"]["fixed_cost"][0] = "80001"
        self.assertIn("fresh run", self.review(2))
        self.data["base_assumptions"]["fixed_cost"][0] = "80000"
        report = json.loads(self.report.read_text())
        report["case_summary_rows"][0]["revenue"] = "0"
        self.report.write_text(json.dumps(report))
        self.assertIn("fresh run", self.review(2))

    def test_independent_check_catches_same_error_in_replay_and_report(self):
        self.run_engine()
        report = json.loads(self.report.read_text())
        rows = report["cases"][2]["periods"]
        a, b = (r["exact_metrics"] for r in rows[:2])
        a["cfads"], b["cfads"] = b["cfads"], a["cfads"]
        self.report.write_text(json.dumps(report))
        with patch.object(verifier.engine, "calculate", return_value=copy.deepcopy(report)), \
             patch.object(sys, "argv", ["verify_cases.py", str(self.input), str(self.record),
                                       "--report", str(self.report)]), \
             redirect_stderr(io.StringIO()) as errors:
            self.record.write_text(json.dumps(self.basis))
            self.assertEqual(verifier.main(), 2)
            self.assertIn("fixed_cost_up.Year_1.cfads", errors.getvalue())

    def test_missing_observation_or_ambiguous_permission(self):
        self.basis["rights"]["benchmark"] = True
        self.assertIn("permission", self.review(2, report=False))
        self.basis["rights"]["benchmark"] = "allowed"
        self.basis["source"]["observations"].pop()
        self.assertIn("per period", self.review(2, report=False))
