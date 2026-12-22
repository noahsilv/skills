"""Allocate a single period of unrestricted project cash."""


def allocate(cash, operations, service, reserve):
    if any(type(x) is not int or x < 0 for x in (cash, operations, service, reserve)):
        raise ValueError("use nonnegative integers in one unit")
    result = {}
    for name, due in (("operations", operations), ("debt", service), ("reserve", reserve)):
        paid = min(cash, due)
        result[name] = {"paid": paid, "shortfall": due - paid}
        cash -= paid
    result["residual"] = cash
    return result
