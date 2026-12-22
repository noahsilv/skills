"""Fund a sequence of eligible invoices in chronological order."""


def fund(costs, equity, debt):
    if not isinstance(costs, list) or not costs:
        raise ValueError("supply at least one period")
    if any(type(x) is not int or x < 0 for x in [equity, debt, *costs]):
        raise ValueError("use nonnegative integers in one unit")
    rows = []
    for period, cost in enumerate(costs, 1):
        contribution = min(cost, equity)
        draw = min(cost - contribution, debt)
        equity -= contribution
        debt -= draw
        rows.append(dict(period=period, cost=cost, equity=contribution, debt=draw,
                         gap=cost - contribution - draw, undrawn=debt))
    return rows
