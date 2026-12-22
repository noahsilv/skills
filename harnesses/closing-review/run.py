"""Walk through a fictional loan review with an amended draft and a stale waiver."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "skills"
for package in ("term-comparison", "closing-checklist", "covenant-headroom"):
    sys.path.insert(0, str(ROOT / package / "scripts"))
from checklist import review
from headroom import check
from terms import compare


def run(draft_limit="3.5", waiver_end="2030-05-31", debt="285", reported="2.8"):
    agreed = [("leverage", "3", "signed schedule 2"), ("currency", "USD", "schedule 1")]
    draft = [("currency", "USD", "draft 1"), ("leverage", draft_limit, "draft 4")]
    terms = list(compare(agreed, draft))
    limit = next(t["agreed"]["value"] for t in terms if t["id"] == "leverage")
    ratio = check(debt, "100", "<=", limit, reported)
    register = review("draw 1", "2030-06-01", ["permit", "opinion"], [
        ("permit", "draw 1", "accepted", "receipt A", "2030-01-01", "2030-12-31"),
        ("opinion", "draw 1", "waived", "letter B", "2030-05-01", waiver_end)])
    issues = ["term/" + t["id"] for t in terms if t["status"] != "same"]
    if not ratio["meets"]:
        issues.append("ratio")
    if ratio["certificate_difference"] != "0":
        issues.append("certificate")
    issues.extend("evidence/" + k for k in register["open"])
    return {"terms": terms, "ratio": ratio, "checklist": register, "review_items": issues}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
