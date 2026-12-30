# Public routing ablation checks

Baseline: 6f5fb52, December 24, 2026. All 60 public skills have one authored natural-query probe in [routing-probes.json](routing-probes.json), plus 14 additional probes for seven weak families. These synthetic prompts were authored for this audit, not a blinded, independent semantic benchmark. They exercise the existing lexical router and are not model task-quality measurements.

| Retrieval check | Baseline | Candidate |
| --- | ---: | ---: |
| 60 natural paraphrases, first | 52 | 57 |
| 60 natural paraphrases, top three | 58 | 58 |
| 14 follow-up probes, first | 3 | 9 |
| 14 follow-up probes, top three | 5 | 11 |
| Exact 60 IDs + 60 aliases | 120 | 120 |

No first-ranked primary probe regressed. Removing aliases in the baseline produced 34/60 first-position alias hits versus 60/60. Removing descriptions from the baseline natural probes reduced first-position matches to 21/60. Leaving one entry out lost all 60 exact-ID matches and produced 46 alternative candidates. A different candidate on a weak query is not proof of semantic certainty. All 26 executable-package named matches declare missing required capabilities when none are supplied. Do not interpret the probe results as license to delete a unique package or bypass a check.

The six descriptions changed only to name capabilities already documented by their existing workflow: closing-checklist, formula-lineage, meeting-actions, period-rollforward, recalculation-review and review-resolution. All unmodified instructions, examples, tests and calculators remain. The repository is an independently documented educational/portfolio collection, not an instruction to load 60 packages for every task. Retain each public package on explicit/relevant intent and distinguish written guides from executable tools. Test native-host behavior separately with fresh sessions, held-out cases and observed acceptance/usage.

Run `python scripts/test_routing_probes.py`. The test checks real catalog files against the actual ranker, exact names/aliases/capability gaps and the observed candidate floor. Known misses remain visible in the probe JSON; do not turn them into unsupported successful cases.
