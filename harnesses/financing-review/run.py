"""Reconcile one synthetic decision note to public inputs and a versioned review."""
from __future__ import annotations

import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
SKILLS = HERE.parents[1] / "skills"
for package, subdir in (("independent-model-audit", "scripts"), ("document-review-coverage", "scripts"),
                        ("diligence-request-tracker", "examples")):
    sys.path.insert(0, str(SKILLS / package / subdir))

import audit_model
import followup_demo
import followup
import review_coverage as coverage

CHECKS = ["source-support", "decision-scope"]
AUTHOR = "Example preparer"
REQUIRED_SUPPORT = {"U0001": {"ACCEPTED"}, "U0002": {"MODEL", "MEMO", "OFFER", "RISK"},
                    "U0003": {"MODEL"}, "U0004": {"FOLLOWUP"}}
SOURCES = ("accepted", "memo", "offer", "risk", "model", "followup")
SCALE = {"thousands": 1000, "millions": 1_000_000}
# Topological order. A new offer changes proposed terms, not historical arithmetic.
DEPENDENCIES = {
    "opening-assumption": {"offer", "model"},
    "terms-comparison": {"opening-assumption", "memo", "risk"},
    "debt-checks": {"model"},
    "diligence-list": {"followup"},
    "decision-note": {"terms-comparison", "accepted", "debt-checks", "diligence-list"},
    "review": {"decision-note"},
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def save(path, data):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(folder, name):
    return coverage.load_json(folder / (name + ".txt"))


def setup(folder, *, revised=False, errors=False):
    """Materialize new synthetic exhibits. No existing file is edited."""
    folder.mkdir(parents=True, exist_ok=False)
    terms = coverage.load_json(HERE / "terms.json")
    for key in ("accepted", "memo", "offer", "risk"):
        name = "replacement_offer" if key == "offer" and revised else key
        save(folder / (key + ".txt"), terms[name])
    sample = "planted-errors.json" if errors else "clean.json"
    model = audit_model.load((SKILLS / "independent-model-audit" / "examples" / sample).read_bytes())
    # Bind the exercise to the actual normalized snapshot saved here.
    model.pop("model_sha256")
    save(folder / "model.txt", model)
    report = followup.assess(*followup_demo.create(folder / "rounds"))
    save(folder / "followup.txt", report)
    with (folder / "decision.md").open("xb") as out:
        out.write((HERE / "decision.md").read_bytes())


def model_check(folder):
    path = folder / "model.txt"
    raw = path.read_bytes()
    model = audit_model.load(raw)
    model["model_sha256"] = sha256(raw).hexdigest()
    report = audit_model.audit(model)
    first = model["periods"][0]
    terms = {"amount": model["initial_debt"], "currency": model["currency"], "unit": model["amount_unit"],
             "period": first["id"], "effective": first["start"], "status": "proposed"}
    return terms, {"snapshot_sha256": model["model_sha256"], "workbook_recalculation": "not_run",
                   "status": report["status"], "counts": report["counts"],
                   "breaches": report["covenant_breach_periods"], "threshold": report["covenant"],
                   "ratios": {r["period"]: r["expected"] for r in report["checks"] if r["check"] == "dscr"},
                   "findings": [r for r in report["checks"] if r["status"] != "PASS"]}


def compare_terms(folder, model):
    """Compare only the terms of the proposed facility. Keep prior authority separate."""
    sources = {key: read(folder, key) for key in ("memo", "offer", "risk")}
    sources["model"] = model
    conflicts = []
    model_keys = {"amount": "initial_debt", "unit": "amount_unit", "effective": "periods/0/start",
                  "period": "periods/0/id", "status": "scenario assumption", "currency": "currency"}

    def loc(name, field):
        key = model_keys[field] if name == "model" else field
        return {"source": name + ".txt", "locator": key, "value": sources[name][field]}

    def amount(row):
        require(row["unit"] in SCALE, "unsupported monetary unit")
        return Fraction(row["amount"]) * SCALE[row["unit"]]

    for name, row in sources.items():
        if name == "model":
            continue
        for field in ("currency", "effective", "period", "status", "amount"):
            if field == "amount":
                # A currency mismatch precludes a monetary comparison without an FX basis.
                if row["currency"] != model["currency"]:
                    continue
                differs = amount(row) != amount(model)
            else:
                differs = row[field] != model[field]
            if differs:
                conflicts.append({"field": field, "source": loc(name, field), "model": loc("model", field)})
    prior = read(folder, "accepted")
    for name, row in sources.items():
        if row["status"] == "approved":
            conflicts.append({"field": "approval_support", "source": loc(name, "status"),
                              "prior": {"source": "accepted.txt", "locator": "id", "value": prior["id"]},
                              "reason": "The recorded decision covers the existing limit only."})
    return {"accepted_decision": prior, "compared": sources, "conflicts": conflicts}


def impacts(old, current):
    changes = {key: {"before": old[key], "after": current[key]} for key in SOURCES if old[key] != current[key]}
    affected = set(changes)
    stale = {}
    for step, inputs in DEPENDENCIES.items():
        if affected & inputs:
            stale[step] = sorted(affected & inputs)
            affected.add(step)
    return {"changed_sources": changes, "stale": stale,
            "reusable": [step for step in DEPENDENCIES if step not in stale]}


def source_digests(folder):
    return {name: digest(folder / (name + ".txt")) for name in SOURCES}


def prepare_review(folder):
    inventory = coverage.inventory(folder / "decision.md", CHECKS)
    save(folder / "inventory.json", inventory)
    sources = source_digests(folder)
    packet = {"schema_version": 1, "source_sha256": inventory["source"]["sha256"],
              "inventory_sha256": digest(folder / "inventory.json"), "records": [],
              "evidence": [{"id": name.upper(), "path": name + ".txt", "sha256": value}
                           for name, value in sources.items()]}
    save(folder / "review.json", packet)


def review_state(folder):
    ledger = coverage.load_json(folder / "review.json")
    declared = ledger.get("evidence", [])
    expected = [{"id": name.upper(), "path": name + ".txt", "sha256": value}
                for name, value in source_digests(folder).items()]
    report = coverage.reconcile(folder / "decision.md", folder / "inventory.json", folder / "review.json")
    records = report["records"]
    if report["source_binding"] != "CURRENT" or report["checks"] != CHECKS or declared != expected:
        status = "STALE"
    elif not records:
        status = "PENDING"
    elif report["coverage_status"] != "COMPLETE" or report["manual_review_record_numbers"]:
        status = "INCOMPLETE"
    elif any(record["reviewer"].casefold().strip() == AUTHOR.casefold() or
             not REQUIRED_SUPPORT.get(record["unit_id"], set()) or
             not REQUIRED_SUPPORT[record["unit_id"]] <= {cite["source_id"] for cite in record.get("support", [])}
             for record in records):
        status = "NEEDS_REVIEWER_OR_EVIDENCE"
    else:
        status = "RECORDS_CHECKED"
    return {"status": status, "artifact_sha256": report["source"]["sha256"],
            "criteria": report["checks"], "counts": report["counts"],
            "diagnostics": [d["code"] for d in report["diagnostics"]],
            "independent_signoff": "not_verified"}


def brief_checks(folder, terms, debt, followup):
    """Check the four explicit assertions of this fixed example against their sources."""
    accepted, proposed = terms["accepted_decision"], terms["compared"]["model"]
    fragments = (folder / "decision.md").read_text(encoding="utf-8").strip().split("\n\n")
    threshold = debt["threshold"]
    open_parts = {(i["request_id"], i["part_id"], i["status"]) for i in followup["outstanding"]}
    # The evidence must support each factual clause, including the exact status and date.
    checks = [
        ("prior-decision", accepted["scope"] == "existing limit" and accepted["status"] == "approved" and
         accepted["unit"] == "millions" and
         f'The existing approved limit is {accepted["currency"]} {accepted["amount"]} million under {accepted["id"]}.'),
        ("proposed-terms", not terms["conflicts"] and proposed["unit"] == "millions" and
         f'The proposed {proposed["currency"]} {proposed["amount"]} million limit for {proposed["period"]} '
         f'would take effect on {proposed["effective"]}. No increase is approved.'),
        ("coverage", debt["status"] == "CHECKS_PASSED" and "Y3" in debt["breaches"] and
         debt["ratios"].get("Y3") == "1" and threshold == {"operator": "gte", "threshold": "1.2"} and
         "Y3 debt service coverage is 1.00x, below the minimum of 1.20x."),
        ("diligence", len(open_parts) == 4 and ("Q20", "permit", "conflict") in open_parts and
         "Four diligence items remain open. The permit response conflicts with the register."),
    ]
    findings = [label for i, (label, supported) in enumerate(checks)
                if i >= len(fragments) or fragments[i] != supported]
    if len(fragments) != len(checks):
        findings.append("scope")
    return findings


def check_followup(folder):
    rounds = folder / "rounds"
    saved = read(folder, "followup")
    returned = Path("archive") / (digest(rounds / "returned.csv") + ".csv")
    inputs = [(rounds / name).read_bytes() for name in
              ("tracker.json", "proposal.json", returned, "scope.json", "assessment.json")]
    rebuilt = followup.assess(*inputs, rounds / "evidence")
    require(rebuilt == saved, "saved diligence findings differ from current exhibits")
    return rebuilt


def inspect(folder):
    model, debt = model_check(folder)
    terms = compare_terms(folder, model)
    assessed = check_followup(folder)
    review = review_state(folder)
    findings = brief_checks(folder, terms, debt, assessed)
    blocked = findings or review["status"] not in ("PENDING", "RECORDS_CHECKED")
    return {"status": "BLOCKED" if blocked else "PENDING_INDEPENDENT_REVIEW",
            "sources": source_digests(folder), "terms": terms, "debt": debt,
            "followup": assessed["outstanding"], "brief_findings": findings, "review": review}


def demo(output):
    output.mkdir(parents=True, exist_ok=False)
    current, changed, broken = (output / n for n in ("original", "revised", "model-errors"))
    results = {}
    for folder in (current, changed, broken):
        setup(folder, revised=folder == changed, errors=folder == broken)
        prepare_review(folder)
        result = inspect(folder)
        save(folder / "report.json", result)
        results[folder.name] = result
    initial, revised, mistakes = (results[d.name] for d in (current, changed, broken))
    impact = impacts(initial["sources"], revised["sources"])
    require(initial["status"] == "PENDING_INDEPENDENT_REVIEW", "original note differs from the evidence")
    require(revised["status"] == "BLOCKED" and mistakes["status"] == "BLOCKED", "missed an edited input")
    require(list(impact["changed_sources"]) == ["offer"], "unexpected changed evidence")
    require(initial["terms"]["accepted_decision"] == revised["terms"]["accepted_decision"], "decision overwritten")
    summary = {"original": initial["status"], "debt_checks": initial["debt"]["counts"],
               "breach": initial["debt"]["breaches"], "open_parts": len(initial["followup"]),
               "revised_offer": revised["status"], "issues": [c["field"] for c in revised["terms"]["conflicts"]],
               "broken_model": mistakes["debt"]["counts"], "impact": impact}
    save(output / "summary.json", summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="New directory for all exhibits, notes and reports")
    args = parser.parse_args()
    with TemporaryDirectory() as temp:
        print(json.dumps(demo(args.out or Path(temp) / "sample"), indent=2))


if __name__ == "__main__":
    main()
