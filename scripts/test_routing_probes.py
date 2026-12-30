#!/usr/bin/env python3
"""Authored retrieval regression probes, not independent model task acceptance."""
from pathlib import Path
import importlib.util
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("public_router", ROOT / "skills/skill-router/scripts/route.py")
router = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(router)
CATALOG = json.loads((ROOT / "catalog/skills.json").read_text(encoding="utf-8"))
DOC = json.loads((ROOT / "docs/evaluations/routing-probes.json").read_text(encoding="utf-8"))
CAPS = sorted({c for s in CATALOG["skills"] for c in s["required_capabilities"]})


class RoutingRegression(unittest.TestCase):
    def suggest(self, query, capabilities=CAPS, limit=3):
        request = {"schema_version": 1, "query": query,
                   "available_capabilities": capabilities, "limit": limit}
        return router.route(CATALOG, request, ROOT)["suggestions"]

    def test_every_declared_workflow_has_one_probe(self):
        self.assertEqual(sorted(p["expected_id"] for p in DOC["probes"]),
                         sorted(s["id"] for s in CATALOG["skills"]))

    def test_exact_names_aliases_and_capability_gaps(self):
        for skill in CATALOG["skills"]:
            for named in [skill["id"], *skill["aliases"]]:
                with self.subTest(query=named):
                    first = self.suggest(named, [], 1)[0]
                    self.assertEqual(first["id"], skill["id"])
                    self.assertEqual(first["match_kind"], "named")
                    self.assertEqual(first["missing_capabilities"], sorted(skill["required_capabilities"]))

    def test_candidate_probe_floor(self):
        for group in ("probes", "followup_probes"):
            for probe in DOC[group]:
                expected = probe["expected_id"]
                with self.subTest(group=group, expected=expected, query=probe["query"]):
                    ids = [s["id"] for s in self.suggest(probe["query"])]
                    if probe["candidate_rank"] == 1:
                        self.assertEqual(ids[0], expected)
                    if probe["candidate_rank"] in (1, 2, 3):
                        self.assertIn(expected, ids)
        # Known misses remain visible in the data; this floor is not a declaration
        # of semantic certainty or evidence that the other skills are redundant.

if __name__ == "__main__":
    unittest.main()
