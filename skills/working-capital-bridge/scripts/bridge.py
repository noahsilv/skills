"""Translate movements in three operating balances to signed cash effects."""


def bridge(opening, closing):
    for row in (opening, closing):
        if not isinstance(row, (list, tuple)) or len(row) != 3:
            raise ValueError("supply receivables, inventory and payables in order")
        if any(type(x) is not int or x < 0 for x in row):
            raise ValueError("use nonnegative integers in one unit")
    effects = {"receivables": opening[0] - closing[0], "inventory": opening[1] - closing[1],
               "payables": closing[2] - opening[2]}
    return {"drivers": effects, "cash_effect": sum(effects.values())}
