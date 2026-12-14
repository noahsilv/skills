"""Create a synthetic two-round case in a fresh local directory."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import followup
import tracker as t


def create(directory):
    folder = Path(directory).resolve()
    folder.mkdir(parents=True, exist_ok=False)
    evidence = folder / "evidence"
    evidence.mkdir()
    scope_map = {
        "Q10": {"accounts": "Annual accounts", "notes": "Supporting notes", "tax": "Tax certificate"},
        "Q20": {"permit": "Operating permit", "plan": "Site plan"},
        "Q30": {"cover": "Renewed insurance certificate"},
    }
    requests = [{"request_id": rid, "category": "Synthetic example", "request": "Supply " + ", ".join(parts.values()),
                 "due_date": "2030-04-15", "response": "", "evidence_reference": "",
                 "status": "open", "private_note": "Internal example only"} for rid, parts in scope_map.items()]
    state = t.initialize("sample", requests)
    initial = t.encode(state)
    _, manifest = t.export(state, initial, "round-1")
    first = t.csv_bytes([dict(row, response="Draft only. Final documents to follow.") for row in manifest["rows"]])
    t.archive_return(first, folder / "archive")
    prior = t.reconcile(state, initial, manifest, first)
    review = {"review_id": "review-1", "actor": "Sample analyst", "date": "2030-04-03",
              "reference": "First return review", "proposal_sha256": t.digest(t.encode(prior)),
              "decisions": [{"request_id": rid, "accept_response": True, "close": False} for rid in scope_map]}
    base = t.apply_review(state, initial, prior, t.encode(prior), review, first)
    base_raw = t.encode(base)
    _, manifest = t.export(base, base_raw, "round-2")
    scope = {"schema_version": 1, "base_sha256": t.digest(base_raw), "round_id": "round-2",
             "items": [{"request_id": rid, "parts": [{"part_id": pid, "question": label}
                        for pid, label in parts.items()]} for rid, parts in scope_map.items()]}
    replies = {"Q10": "Accounts attached. We will send the notes on 2030-04-18.",
               "Q20": "The permit has been issued. We can share the plan if the owner consents.",
               "Q30": ""}
    returned = t.csv_bytes([dict(row, response=replies[row["request_id"]]) for row in reversed(manifest["rows"])])
    t.archive_return(returned, folder / "archive")
    proposal = t.reconcile(base, base_raw, manifest, returned)
    files = {"annual.txt": "Annual accounts, year ended 2029. Closing cash USD 35 million.",
             "exception.txt": "Q10/tax | Review panel | 2030-04-05 | 2030-04-30 | waived",
             "register.txt": "Operating permit still pending on 2030-04-10."}
    refs = {}
    for name, quote in files.items():
        raw = (quote + "\n").encode("utf-8")
        t.write_new(evidence / name, raw)
        refs[name] = {"file": name, "sha256": t.digest(raw), "line": 1, "quote": quote}
    findings = [
        {"request_id": "Q10", "part_id": "accounts", "kind": "delivered", "evidence": refs["annual.txt"],
         "reason": "Checked the supplied annual extract."},
        {"request_id": "Q10", "part_id": "notes", "kind": "promised", "due": "2030-04-18",
         "reply_quote": "We will send the notes on 2030-04-18.", "reason": "No notes supplied yet."},
        {"request_id": "Q10", "part_id": "tax", "kind": "waived", "authority": "Review panel",
         "granted_on": "2030-04-05", "expires": "2030-04-30", "evidence": refs["exception.txt"],
         "reason": "Panel exception for this certificate only."},
        {"request_id": "Q20", "part_id": "permit", "kind": "conflict",
         "reply_quote": "The permit has been issued.", "evidence": refs["register.txt"],
         "reason": "The dated register still shows a pending permit."},
        {"request_id": "Q20", "part_id": "plan", "kind": "offered",
         "reply_quote": "We can share the plan if the owner consents.", "condition": "if the owner consents",
         "reason": "Consent is outstanding."},
    ]
    assessment = {"schema_version": 1, "proposal_sha256": t.digest(t.encode(proposal)),
                  "scope_sha256": t.digest(t.encode(scope)), "reviewer": "Sample analyst",
                  "as_of": "2030-04-10", "items": findings}
    for name, data in (("initial", state), ("first-proposal", prior), ("tracker", base),
                       ("proposal", proposal), ("scope", scope), ("assessment", assessment)):
        t.write_new(folder / (name + ".json"), t.encode(data))
    t.write_new(folder / "returned.csv", returned)
    return base_raw, t.encode(proposal), returned, t.encode(scope), t.encode(assessment), evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    report = followup.assess(*create(args.directory))
    t.write_new(args.directory / "report.json", t.encode(report))
    print(json.dumps({"counts": report["counts"], "outstanding": report["outstanding"]}, indent=2))


if __name__ == "__main__":
    main()
