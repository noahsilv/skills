"""Review a declared price basis and independently reconcile named cash cases."""

import argparse
import json
import sys
from fractions import Fraction

import scenario_analysis as engine


def review_basis(data, basis):
    """Compare declarations only. Never infer permission from matching economics."""
    engine.keys(basis, ("analysis_id", "target", "source", "rights"), "basis")
    target, source, rights = (basis[k] for k in ("target", "source", "rights"))
    engine.keys(target, ("series", "market", "volume_unit", "status"), "target")
    engine.keys(source, ("version", "series", "market", "currency", "scale", "per", "observations"), "source")
    engine.keys(rights, ("benchmark", "redistribute"), "rights")
    for permission in rights.values():
        if permission not in ("allowed", "denied", "unknown"):
            raise ValueError("use allowed, denied or unknown for each permission")
    for key in ("market", "series"):
        engine.identifier(target[key], key)
        engine.identifier(source[key], key)
    engine.identifier(source["version"], "version")
    engine.identifier(target["volume_unit"], "volume_unit")
    engine.identifier(source["per"], "per")
    engine.integer(source["scale"], 1, 1_000_000_000, "scale")
    issues = []
    for key, expected, supplied in (
        ("analysis_id", data["analysis_id"], basis["analysis_id"]),
        ("series", target["series"], source["series"]),
        ("market", target["market"], source["market"]),
        ("currency", data["currency"], source["currency"]),
        ("scale", 1, source["scale"]),
        ("price denominator", target["volume_unit"], source["per"]),
    ):
        if supplied != expected:
            issues.append(key)
    n = len(data["periods"])
    states, quotes = target["status"], source["observations"]
    if any(type(items) is not list or len(items) != n for items in (states, quotes)):
        raise ValueError("one target status and one source price required per period")
    for i, (period, status, row) in enumerate(zip(data["periods"], states, quotes)):
        engine.keys(row, ("start_date", "end_date", "status", "price"), "observation")
        if any(s not in ("actual", "forecast") for s in (row["status"], status)):
            raise ValueError("expected actual or forecast")
        for field in ("start_date", "end_date"):
            if row[field] != period[field]:
                issues.append(f"{period['id']}.{field}")
        if row["status"] != status:
            issues.append(f"{period['id']}.status")
        if engine.decimal(row["price"], "price") != Fraction(data["base_assumptions"]["unit_price"][i]):
            issues.append(f"{period['id']}.price")
    return issues


def reconcile(data, report):
    """Derive each period from raw assumptions without calling the model equations."""
    summaries = []
    for raw, observed in zip(data["cases"], report["cases"], strict=True):
        volume = revenue = Fraction(0)
        for i, period in enumerate(data["periods"]):
            a = {key: Fraction(values[i]) for key, values in data["base_assumptions"].items()}
            for key, change in raw["overrides"].items():
                value = Fraction(change["values"][i])
                if change["operation"] == "add":
                    value += a[key]
                elif change["operation"] == "multiply":
                    value *= a[key]
                a[key] = value
            label = f"{raw['id']}.{period['id']}"
            for key, value in a.items():
                if observed["applied_assumptions"][key][i] != engine.exact(value):
                    raise ValueError(f"{label}.{key} differs from the registered case")
            units = a["volume"]
            sales = units * a["unit_price"]
            volume += units
            revenue += sales
            operating = units * (a["unit_price"] - a["unit_variable_cost"]) - a["fixed_cost"]
            available = operating - sum(a[k] for k in ("maintenance_capex", "working_capital_increase", "cash_taxes"))
            service = a["debt_service"]
            metrics = observed["periods"][i]["exact_metrics"]
            for key, value in (("revenue", sales), ("ebitda", operating), ("cfads", available),
                               ("cash_after_debt_service", available - service),
                               ("dscr", available / service if service else None)):
                if metrics[key] != engine.exact(value):
                    raise ValueError(f"{label}.{key} fails independent calculation")
        if observed["exact_summary"]["revenue"] != engine.exact(revenue):
            raise ValueError(f"{raw['id']} revenue total differs")
        summaries.append({"case": raw["id"], "revenue": engine.exact(revenue),
                          "capture_price": engine.exact(revenue / volume) if volume else None,
                          "capture_price_display": engine.fixed(revenue / volume, 2) if volume else None})
    return summaries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("basis")
    parser.add_argument("--report", help="also replay and reconcile this saved JSON report")
    args = parser.parse_args()
    try:
        data, digest = engine.read_input(args.input)
        engine.validate(data)
        basis, basis_hash = engine.read_input(args.basis)
        issues = review_basis(data, basis)
        result = {"input_sha256": digest, "basis_sha256": basis_hash,
                  "mismatches": issues, "declared_rights": basis["rights"]}
        if issues or basis["rights"]["benchmark"] != "allowed":
            print(json.dumps(dict(result, status="BLOCKED"), indent=2))
            return 1
        if args.report is None:
            print(json.dumps(dict(result, status="BASIS_MATCH"), indent=2))
            return 0
        report, report_hash = engine.read_input(args.report)
        expected = engine.calculate(data)
        expected["input_sha256"] = digest
        if json.dumps(expected, sort_keys=True) != json.dumps(report, sort_keys=True):
            raise ValueError("saved report differs from a fresh run for this input")
        rows = reconcile(data, report)
        print(json.dumps(dict(result, status="RECONCILED", report_sha256=report_hash,
                              currency=data["currency"], per=basis["target"]["volume_unit"],
                              named_cases=rows), indent=2))
        return 0
    except (ValueError, OSError, RecursionError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
