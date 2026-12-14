"""Prepare a read-only, part-by-part follow-up from a reconciled diligence round."""
from __future__ import annotations

import argparse
import json
import os
from collections import Counter, defaultdict
from pathlib import Path
import re
import stat
import sys

import tracker as t

FIELDS = {
    "open": "",
    "delivered": "evidence",
    "promised": "reply_quote due",
    "offered": "reply_quote condition",
    "waived": "evidence authority granted_on expires",
    "conflict": "reply_quote evidence",
}
RESOLVED = {"delivered", "waived"}
MAX_EVIDENCE_BYTES = 32 * 1024 * 1024
MAX_FILES = 128


def check_list(obj, required, name):
    t.keys(obj, "schema_version " + required, name)
    t.require(type(obj["schema_version"]) is int and obj["schema_version"] == 1, f"invalid {name} version")
    t.require(type(obj["items"]) is list, f"{name} items must be a list")


def scope_parts(scope, proposal):
    check_list(scope, "base_sha256 round_id items", "scope")
    manifest = proposal["export_manifest"]
    t.require(scope["base_sha256"] == proposal["base_sha256"] and scope["round_id"] == manifest["round_id"],
              "scope belongs to another snapshot or round")
    parts = {}
    for row in scope["items"]:
        t.keys(row, "request_id parts", "scope row")
        rid = row["request_id"]
        t.identifier(rid, "request_id")
        t.require(rid not in parts, "duplicate scope request")
        t.require(type(row["parts"]) is list and row["parts"], "each request needs at least one part")
        parts[rid] = {}
        for part in row["parts"]:
            t.keys(part, "part_id question", "scope part")
            key = part["part_id"]
            t.identifier(key, "part_id")
            t.text(part["question"], "part question")
            t.require(key not in parts[rid], "duplicate scope part")
            parts[rid][key] = part["question"]
    t.require(set(parts) == {r["request_id"] for r in manifest["rows"]}, "scope differs from exported IDs")
    return parts


def is_link(path):
    # Junctions are not always reported as symlinks by Python on Windows.
    return path.is_symlink() or (os.name == "nt" and
                                 path.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)


class Evidence:
    """Only read reviewer-selected plain text within one trusted local directory."""

    def __init__(self, root):
        supplied = Path(root).absolute()
        t.require(supplied.is_dir() and not any(is_link(p) for p in (supplied, *supplied.parents)),
                  "use a real evidence directory without links")
        # A Windows temporary path may use an 8.3 alias. Compare directory
        # identity after checking the caller's path, then use the resolved name.
        self.root = supplied.resolve(strict=True)
        t.require(self.root.samefile(Path(os.path.abspath(supplied))), "evidence directory changed")
        self.files = {}
        self.size = 0

    def verify(self, ref):
        t.keys(ref, "file sha256 line quote", "evidence")
        name = ref["file"]
        t.require(isinstance(name, str) and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,95}\.txt", name),
                  "evidence must be a simple .txt filename")
        t.require(name.split(".")[0].upper() not in {"CON", "PRN", "AUX", "NUL"} and
                  not re.fullmatch(r"(?:COM|LPT)[0-9]\.txt", name, re.I), "reserved filename")
        line = ref["line"]
        t.require(type(line) is int and line > 0, "invalid evidence line")
        t.text(ref["quote"], "evidence quote")
        if name not in self.files:
            t.require(len(self.files) < MAX_FILES, "too many evidence files")
            path = self.root / name
            t.require(path.is_file() and not is_link(path) and path.stat().st_nlink == 1 and
                      path.resolve(strict=True).parent.samefile(self.root), "missing or linked evidence file")
            raw = t.read_bytes(path)
            self.size += len(raw)
            t.require(self.size <= MAX_EVIDENCE_BYTES and b"\0" not in raw, "invalid or oversized evidence")
            text = raw.decode("utf-8").replace("\r\n", "\n")
            t.require("\r" not in text and text.count("\n") <= 100_000, "unsupported evidence lines")
            self.files[name] = (t.digest(raw), text.split("\n"))
        digest, lines = self.files[name]
        t.require(ref["sha256"] == digest, "evidence digest changed")
        t.require(line <= len(lines) and ref["quote"] == lines[line - 1], "evidence quotation differs")
        return ref["quote"]


def classify(item, reply, as_of, evidence):
    key = item.get("kind") if isinstance(item, dict) else None
    t.require(isinstance(key, str) and key in FIELDS, "unknown finding kind")
    t.keys(item, "request_id part_id kind reason " + FIELDS[key], "finding")
    t.text(item["reason"], "review reason")
    if "reply_quote" in item:
        t.text(item["reply_quote"], "reply quotation")
        t.require(item["reply_quote"] in reply, "quotation missing from this request's returned response")
    if "evidence" in item:
        quote = evidence.verify(item["evidence"])
    if key == "promised":
        t.date(item["due"], "due")
        t.require(item["due"] in item["reply_quote"], "deadline must be quoted from the response")
        if item["due"] < as_of:
            return "overdue"
    if key == "offered":
        t.text(item["condition"], "condition")
        t.require(item["condition"] in item["reply_quote"], "condition must be quoted from the response")
    if key == "waived":
        t.text(item["authority"], "waiver authority")
        t.date(item["granted_on"], "grant date")
        # A structured first field prevents a grant for part A from matching part AB.
        prefix = f'{item["request_id"]}/{item["part_id"]} | {item["authority"]} | {item["granted_on"]} | '
        if item["expires"] is not None:
            t.date(item["expires"], "expiry")
            t.require(item["expires"] >= item["granted_on"], "waiver dates reversed")
        expiry = item["expires"] or "no expiry"
        t.require("|" not in item["authority"] and quote == prefix + expiry + " | waived",
                  "waiver record does not match the request, part, authority and dates")
        if as_of < item["granted_on"]:
            return "future_waiver"
        if item["expires"] and item["expires"] < as_of:
            return "expired_waiver"
    return key


def assess(base_raw, proposal_raw, returned_raw, scope_raw, review_raw, directory):
    """Recreate the original proposals before checking any reviewer classifications."""
    limits = (base_raw, proposal_raw, returned_raw, scope_raw, review_raw)
    t.require(all(isinstance(raw, bytes) and len(raw) <= t.LIMIT for raw in limits), "invalid input size")
    state, proposal, scope, review = map(t.decode, (base_raw, proposal_raw, scope_raw, review_raw))
    t.require(isinstance(proposal, dict) and "export_manifest" in proposal, "expected a tracker proposal")
    rebuilt = t.reconcile(state, base_raw, proposal["export_manifest"], returned_raw)
    t.require(t.encode(rebuilt) == t.encode(proposal), "proposal or archived return changed")
    t.require(rebuilt["ready_for_review"], "resolve return anomalies first")
    parts = scope_parts(scope, proposal)
    check_list(review, "proposal_sha256 scope_sha256 reviewer as_of items", "review")
    t.require(review["proposal_sha256"] == t.digest(proposal_raw) and review["scope_sha256"] == t.digest(scope_raw),
              "review does not match these proposal and scope bytes")
    t.date(review["as_of"], "as_of")
    t.text(review["reviewer"], "reviewer")
    evidence = Evidence(directory)
    changes = {p["request_id"]: p["after"] for p in rebuilt["proposals"]}
    base = {r["request_id"]: r for r in state["requests"]}
    replies = {rid: changes.get(rid, {k: base[rid][k] for k in ("response", "evidence_reference")})
               for rid in parts}
    findings = defaultdict(dict)
    for item in review["items"]:
        t.require(isinstance(item, dict), "expected a finding")
        rid, pid = item.get("request_id"), item.get("part_id")
        t.identifier(rid, "request_id")
        t.identifier(pid, "part_id")
        t.require(rid in parts and pid in parts[rid], "unknown request or part in findings")
        status = classify(item, replies[rid]["response"], review["as_of"], evidence)
        group = findings[rid, pid]
        t.require(item["kind"] not in group, "duplicate finding kind for one part")
        group[item["kind"]] = {"status": status, "finding": item}
    history = defaultdict(list)
    for event in state["history"]:
        if event["kind"] == "response_review":
            for change in event["changes"]:
                history[change["request_id"]].append({"review_id": event["review"]["review_id"],
                    "return_sha256": event["return_sha256"], "before": change["before"], "after": change["after"]})
    items, outstanding, counts = [], [], Counter()
    for row in proposal["export_manifest"]["rows"]:
        rid = row["request_id"]
        results = []
        for pid, question in parts[rid].items():
            records = list(findings[rid, pid].values())
            status = "conflict" if len(records) > 1 else records[0]["status"] if records else "open"
            counts[status] += 1
            if status not in RESOLVED:
                outstanding.append({"request_id": rid, "part_id": pid, "status": status})
            results.append({"part_id": pid, "question": question, "status": status, "records": records})
        previous = {k: base[rid][k] for k in ("status", "response", "evidence_reference")}
        items.append({"request_id": rid, "request": row["request"], "history": history[rid],
                      "previous": previous, "returned": replies[rid], "parts": results,
                      "response_cleared": bool(previous["response"].strip() and not replies[rid]["response"].strip())})
    return {"schema_version": 1, "tracker_id": state["tracker_id"], "round_id": scope["round_id"],
            "reviewer": review["reviewer"], "as_of": review["as_of"], "items": items, "counts": dict(counts),
            "outstanding": outstanding, "base_sha256": t.digest(base_raw), "return_sha256": t.digest(returned_raw),
            "proposal_sha256": t.digest(proposal_raw), "scope_sha256": t.digest(scope_raw),
            "review_sha256": t.digest(review_raw), "tracker_changed": False,
            "assurance": "Quotations and bytes checked. Scope, classification, authority and adequacy are reviewer judgments."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("tracker", "proposal", "returned", "scope", "review", "evidence", "out"):
        parser.add_argument("--" + flag, type=Path, required=True)
    args = parser.parse_args()
    try:
        inputs = [t.read_bytes(p) for p in (args.tracker, args.proposal, args.returned, args.scope, args.review)]
        report = assess(*inputs, args.evidence)
        t.write_new(args.out, t.encode(report))
        print(json.dumps({"counts": report["counts"], "open_parts": len(report["outstanding"]),
                            "tracker_changed": False}))
        return 0
    except (OSError, ValueError, RecursionError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
