"""Score three fixed patches on a synthetic transaction ledger."""


def original(kind, magnitude):
    return magnitude


def blanket(kind, magnitude):
    return -magnitude


def selective(kind, magnitude):
    if kind not in ("sale", "refund") or magnitude < 0:
        raise ValueError("expected a known kind and nonnegative amount")
    return -magnitude if kind == "refund" else magnitude


CASES = [
    ("reported defect", "refund", 12, -12),
    ("preserved sale", "sale", 12, 12),
    ("zero refund", "refund", 0, 0),
    ("unknown type", "other", 4, "reject"),
    ("negative magnitude", "refund", -4, "reject"),
]


def score(candidate):
    failures = []
    for name, kind, amount, expected in CASES:
        try:
            observed = candidate(kind, amount)
        except ValueError:
            observed = "reject"
        if observed != expected:
            failures.append(name)
    return failures


if __name__ == "__main__":
    for function in (original, blanket, selective):
        print(function.__name__, score(function))
    if score(selective):
        raise SystemExit(1)
