"""Compare two request contracts against the same reviewed, local skill catalog."""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "skills" / "skill-router" / "scripts"))
import route as router

CASES = HERE / "cases.json"
CATALOG = ROOT / "catalog" / "skills.json"
PREFIXES = ("Persistent mode. ", "Max mode. ", "/persistent ", "Keep going. ", "Model X, persistent mode. ")
EXPECTED_CASES = "874885523cf135b1afbbd06136b8c0aa0f6003730c2644ba9a8c4a8df3fb2e8b"


def check(ok, why):
    if not ok:
        raise ValueError(why)


def check_cases(rows, owners):
    check(type(rows) is list and len(rows) == 126, "Expected 126 cases")
    for r in rows:
        check(type(r) is dict and {"owner", "query"} <= set(r) <= {"owner", "query", "exclude", "reserved"},
              "Unexpected routing case")
        check(isinstance(r["query"], str) and r["query"].strip(), "Missing request")
        check(r["owner"] in owners and type(r.get("reserved", False)) is bool, "Invalid owner or split")
        check("exclude" not in r or r["exclude"] in owners - {r["owner"]}, "Invalid exclusion")
    check(len({" ".join(r["query"].casefold().split()) for r in rows}) == len(rows), "Duplicate request")
    check(Counter(r["owner"] for r in rows) == {k: 6 for k in owners}, "Unbalanced owner counts")
    for key in ("reserved", "exclude"):
        check(Counter(r["owner"] for r in rows if r.get(key)) == {k: 1 for k in owners}, "Unbalanced " + key)


def request(catalog, version, query):
    return router.route(catalog, {"schema_version": version, "query": query,
                                  "available_capabilities": ["python3.11"], "limit": 5}, ROOT)


def measure(catalog, version, rows):
    records = []
    for number, case in rows:
        responses = [request(catalog, version, s + case["query"]) for s in ("", *PREFIXES)]
        ranks = [[item["id"] for item in r["suggestions"]] for r in responses]
        plain = ranks[0]
        excluded = case.get("exclude")
        if version == 3:
            check(all(result["original_query"] == prefix + case["query"]
                      for result, prefix in zip(responses, ("", *PREFIXES))), "Lost original request")
        records.append({
            "case": number, "owner": case["owner"], "reserved": case.get("reserved", False),
            "top_three": plain[:3], "first": case["owner"] in plain[:1],
            "in_three": case["owner"] in plain[:3],
            "excluded": excluded, "leak": excluded in plain,
            "recognized": (all(excluded in r["excluded_skill_ids"] for r in responses)
                           if version == 3 and excluded else None),
            "mode_leaks": [excluded in rank for rank in ranks[1:]],
            "stable": [bool(plain and rank[:1] == plain[:1]) for rank in ranks[1:]],
            "mode_first": [rank[0] if rank else None for rank in ranks[1:]],
        })
    return records


def counts(rows):
    return {
        "requests": len(rows), "first": sum(r["first"] for r in rows),
        "top_three": sum(r["in_three"] for r in rows),
        "exclusions": sum(r["excluded"] is not None for r in rows),
        "violations": sum(r["leak"] for r in rows),
        "unrecognized": sum(r["recognized"] is False for r in rows) if any(
            r["recognized"] is not None for r in rows) else None,
        "stable": [sum(r["stable"][k] for r in rows) for k in range(len(PREFIXES))],
        "mode_first": [sum(r["mode_first"][k] == r["owner"] for r in rows) for k in range(len(PREFIXES))],
        "mode_violations": [sum(r["mode_leaks"][k] for r in rows) for k in range(len(PREFIXES))],
    }


def named_checks(catalog, version):
    result = {}
    for key in ("names", "aliases"):
        probes = [(r["id"], term) for r in catalog["skills"]
                  for term in ([r["id"]] if key == "names" else r["aliases"])]
        def correct(template):
            return sum([n["id"] for n in request(catalog, version, template.format(term))["suggestions"][:1]]
                       == [owner] for owner, term in probes)
        result[key] = {"count": len(probes), "alone": correct("{}"), "command": correct("Please use the {} skill.")}
    return result


def package_prompts(catalog, version):
    """Treat the source package as a topic label, including for context-dependent prompts."""
    probes = []
    for path in sorted((ROOT / "skills").glob("*/evals/evals.json")):
        owner = path.parents[1].name
        for item in router.load_json(path)["evals"]:
            result = request(catalog, version, item["prompt"])
            choices = [s["id"] for s in result["suggestions"][:3]]
            probes.append({"owner": owner, "id": item["id"], "top_three": choices})
    check(len(probes) == 39, "Revisit the package prompt sample")
    return {"requests": len(probes), "first": sum(p["owner"] in p["top_three"][:1] for p in probes),
            "top_three": sum(p["owner"] in p["top_three"] for p in probes), "details": probes}


def run(development=False, legacy_only=False, first_pass=False):
    cases = router.load_json(CASES)
    catalog = router.load_json(CATALOG)
    catalog_digest = sha256(CATALOG.read_bytes()).hexdigest()
    if first_pass:
        saved = router.load_json(HERE / "first-pass.json")
        for entry in catalog["skills"]:
            entry["description"] = saved["descriptions"].get(entry["id"], entry["description"])
        raw = (json.dumps(catalog, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        catalog_digest = sha256(raw).hexdigest()
        check(catalog_digest == saved["catalog_sha256"], "First-pass catalog could not be reconstructed")
    check(sha256(CASES.read_bytes()).hexdigest() == EXPECTED_CASES, "Routing fixtures changed")
    check_cases(cases, {entry["id"] for entry in catalog["skills"]})
    rows = [(i, c) for i, c in enumerate(cases, 1) if not development or not c.get("reserved")]
    report = {"cases_sha256": EXPECTED_CASES, "catalog_sha256": catalog_digest,
              "router_sha256": sha256(Path(router.__file__).read_bytes()).hexdigest(),
              "prefixes": list(PREFIXES), "limit": 5, "cases": {}}
    for version in ([1] if legacy_only else [1, 3]):
        data = measure(catalog, version, rows)
        key = f"v{version}"
        report["cases"][key] = data
        report[key] = {"overall": counts(data), "development": counts([r for r in data if not r["reserved"]]),
                       "reserved": counts([r for r in data if r["reserved"]]), **named_checks(catalog, version)}
        if not development:
            prompt_scores = package_prompts(catalog, version)
            report["cases"][key + "_prompts"] = prompt_scores.pop("details")
            report[key]["package_prompts"] = prompt_scores
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--development", action="store_true")
    parser.add_argument("--legacy-only", action="store_true")
    parser.add_argument("--first-pass", action="store_true", help="Reconstruct descriptions before the reserved cases were opened")
    parser.add_argument("--out", type=Path, help="New JSON file for per-request results")
    args = parser.parse_args()
    try:
        result = run(args.development, args.legacy_only, args.first_pass)
        if args.out:
            router.write_new(args.out, json.dumps(result, indent=2) + "\n")
        print(json.dumps({k: v for k, v in result.items() if k != "cases"}, indent=2))
        if not args.legacy_only:
            summary = result["v3"]["overall"]
            check(not summary["violations"] and not summary["unrecognized"] and
                  not any(summary["mode_violations"]), "A stated exclusion was missed")
            check(all(n == summary["requests"] for n in summary["stable"]), "An outer mode displaced an owner")
            if not args.first_pass:
                check(summary["first"] == summary["requests"], "Known routing case regressed")
            for key in ("names", "aliases"):
                totals = result["v3"][key]
                check(totals["alone"] == totals["command"] == totals["count"], "Name or alias regression")
        return 0
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
