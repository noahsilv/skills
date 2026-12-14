"""Regression tests for a local, non-mutating follow-up report."""
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))
from followup_demo import create, followup, t


class FollowupTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name).resolve() / "case"
        self.base, self.proposal, self.raw, self.scope, review, self.evidence = create(self.folder)
        self.review = t.decode(review)
        self.findings = self.review["items"]

    def report(self):
        return followup.assess(self.base, self.proposal, self.raw, self.scope, t.encode(self.review), self.evidence)

    def test_six_parts_four_outstanding_and_two_rounds(self):
        report = self.report()
        self.assertEqual(report["counts"], dict.fromkeys(
            ["delivered", "promised", "waived", "offered", "conflict", "open"], 1))
        self.assertEqual([r["part_id"] for r in report["outstanding"]], ["notes", "permit", "plan", "cover"])
        self.assertEqual([r["request_id"] for r in report["items"]], ["Q10", "Q20", "Q30"])
        last = report["items"][-1]
        self.assertTrue(last["response_cleared"])
        self.assertEqual(last["previous"], last["history"][0]["after"])
        self.assertIn("Draft only", last["previous"]["response"])
        self.assertEqual(last["returned"]["response"], "")
        self.assertFalse(report["tracker_changed"])
        self.assertNotIn(b"Internal example only", t.encode(report))
        self.assertEqual(self.base, (self.folder / "tracker.json").read_bytes())

    def test_no_finding_means_open_even_with_a_response(self):
        self.review["items"] = []
        self.assertEqual(self.report()["counts"], {"open": 6})

    def test_multiple_dispositions_force_conflict(self):
        self.findings.append({"request_id": "Q10", "part_id": "accounts", "kind": "open",
                              "reason": "Missing page."})
        report = self.report()
        self.assertEqual(report["counts"]["conflict"], 2)
        self.assertEqual(len(report["items"][0]["parts"][0]["records"]), 2)
        self.assertNotIn("delivered", report["counts"])

    def test_part_cannot_be_waived_by_another_parts_record(self):
        self.findings[2]["part_id"] = "accounts"
        with self.assertRaisesRegex(t.Invalid, "waiver record"):
            self.report()

    def test_waiver_window_and_promised_deadline(self):
        self.review["as_of"] = "2030-04-04"
        self.assertIn("future_waiver", self.report()["counts"])
        self.review["as_of"] = "2030-04-30"
        self.assertIn("waived", self.report()["counts"])
        self.review["as_of"] = "2030-05-01"
        report = self.report()
        self.assertEqual(len(report["outstanding"]), 5)
        self.assertIn("expired_waiver", report["counts"])
        self.assertIn("overdue", report["counts"])

    def test_exact_deadline_condition_and_reply_required(self):
        for index, key, value in [(1, "due", "2030-04-20"), (4, "condition", "unconditional"),
                                  (3, "reply_quote", "permit issued"), (2, "authority", "Another group")]:
            before = self.findings[index][key]
            self.findings[index][key] = value
            with self.subTest(key=key), self.assertRaises(t.Invalid):
                self.report()
            self.findings[index][key] = before

    def test_changed_or_missing_file_blocks_report(self):
        path = self.evidence / "annual.txt"
        path.write_bytes(b"Another year.")
        with self.assertRaisesRegex(t.Invalid, "digest"):
            self.report()
        path.unlink()
        with self.assertRaisesRegex(t.Invalid, "missing"):
            self.report()

    def test_forbidden_filenames_and_inexact_lines(self):
        ref = self.findings[0]["evidence"]
        for key, value in (("file", "../annual.txt"), ("file", "AUX.txt"), ("file", "a.txt:annual.txt"),
                           ("file", "https://example.invalid/annual.txt"), ("line", True), ("line", 20),
                           ("quote", "Annual accounts")):
            old = ref[key]
            ref[key] = value
            with self.subTest(value=value), self.assertRaises(t.Invalid):
                self.report()
            ref[key] = old

    def test_hard_link_rejected(self):
        os.link(self.evidence / "annual.txt", self.folder / "second.txt")
        with self.assertRaisesRegex(t.Invalid, "linked"):
            self.report()

    def test_caller_can_use_relative_parent_to_select_evidence_directory(self):
        self.evidence = self.evidence / ".." / "evidence"
        self.assertEqual(self.report()["counts"]["delivered"], 1)

    def test_another_spelling_of_the_same_evidence_directory(self):
        # Simulate a host that expands a short directory name during resolution.
        alternate = self.evidence / ".." / "evidence"
        self.assertNotEqual(alternate, self.evidence)
        with patch.object(Path, "resolve", return_value=alternate):
            store = followup.Evidence(self.evidence)
        store.verify(self.findings[0]["evidence"])
        with patch.object(Path, "resolve", return_value=self.folder):
            with self.assertRaisesRegex(t.Invalid, "directory changed"):
                followup.Evidence(self.evidence)

    def test_linked_evidence_directory_is_rejected(self):
        alias = self.folder / "alias"
        try:
            alias.symlink_to(self.evidence, target_is_directory=True)
        except OSError as exc:
            self.skipTest(str(exc))
        with self.assertRaisesRegex(t.Invalid, "without links"):
            followup.Evidence(alias)

    def test_symbolic_link_rejected(self):
        alias = self.evidence / "alias.txt"
        try:
            alias.symlink_to(self.evidence / "annual.txt")
        except OSError as exc:
            self.skipTest(str(exc))
        self.findings[0]["evidence"]["file"] = "alias.txt"
        with self.assertRaisesRegex(t.Invalid, "linked"):
            self.report()

    def test_scope_cannot_lose_a_request_or_duplicate_a_part(self):
        for change in ("missing", "duplicate", "different"):
            scope = t.decode((self.folder / "scope.json").read_bytes())
            if change == "missing":
                scope["items"].pop()
            elif change == "duplicate":
                parts = scope["items"][0]["parts"]
                parts.append(copy.deepcopy(parts[0]))
            else:
                scope["round_id"] = "unrelated"
            self.scope = t.encode(scope)
            self.review["scope_sha256"] = t.digest(self.scope)
            with self.subTest(change=change), self.assertRaises(t.Invalid):
                self.report()

    def test_stale_basis_and_duplicate_findings(self):
        for key in ("base", "proposal", "raw", "scope"):
            original = getattr(self, key)
            setattr(self, key, original + b" ")
            with self.subTest(key=key), self.assertRaises(t.Invalid):
                self.report()
            setattr(self, key, original)
        self.findings.append(self.findings[0])
        with self.assertRaisesRegex(t.Invalid, "duplicate finding"):
            self.report()

    def test_rebuilt_anomalous_return_blocks_review(self):
        self.raw = b"not the returned headers\n"
        self.proposal = t.encode(t.reconcile(t.decode(self.base), self.base,
                                 t.decode(self.proposal)["export_manifest"], self.raw))
        self.review["proposal_sha256"] = t.digest(self.proposal)
        with self.assertRaisesRegex(t.Invalid, "anomalies"):
            self.report()

    def test_cli_never_overwrites_output(self):
        args = [sys.executable, str(ROOT / "scripts" / "followup.py"), "--tracker", "tracker.json",
                "--proposal", "proposal.json", "--returned", "returned.csv", "--scope", "scope.json",
                "--review", "assessment.json", "--evidence", "evidence", "--out", "report.json"]
        result = subprocess.run(args, cwd=self.folder, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["open_parts"], 4)
        again = subprocess.run(args, cwd=self.folder, capture_output=True)
        self.assertEqual(again.returncode, 2)
        self.assertEqual(self.report(), t.decode((self.folder / "report.json").read_bytes()))


if __name__ == "__main__":
    unittest.main()
