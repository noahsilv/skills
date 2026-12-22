"""Age installment balances at a fixed reporting date."""
from datetime import date


def age(cutoff, rows):
    day = date.fromisoformat(cutoff)
    if not isinstance(rows, list) or not rows:
        raise ValueError("supply installments")
    balances = {}
    overdue = 0
    for key, due, billed, received in rows:
        if type(key) is not str or not key or key != key.strip() or key in balances:
            raise ValueError("use unique installment IDs")
        if type(billed) is not int or type(received) is not int or not 0 <= received <= billed:
            raise ValueError("invalid billed or received amount")
        delta = (day - date.fromisoformat(due)).days
        outstanding = billed - received
        status = "settled" if not outstanding else (
            "overdue" if delta > 0 else "today" if delta == 0 else "future")
        if status == "overdue":
            overdue += outstanding
        balances[key] = dict(due=due, status=status, unpaid=outstanding,
                             days_past_due=max(0, delta) if outstanding else 0)
    return {"installments": balances, "overdue": overdue}
