"""Reconcile a reported ratio using exact arithmetic on decimal strings."""
import re
from fractions import Fraction


def amount(value):
    if type(value) is not str or not re.fullmatch(r"-?[0-9]{1,24}(?:\.[0-9]{1,16})?", value):
        raise ValueError("expected a plain decimal string")
    return Fraction(value)


def check(numerator, denominator, operator, limit, reported):
    top, bottom, bound, stated = map(amount, (numerator, denominator, limit, reported))
    if bottom <= 0 or operator not in ("<", "<=", ">", ">="):
        raise ValueError("positive denominator and directional comparison required")
    actual = top / bottom
    margin = (bound - actual) if operator.startswith("<") else (actual - bound)
    return {"ratio": str(actual), "headroom": str(margin),
            "meets": margin > 0 or (margin == 0 and "=" in operator),
            "certificate_difference": str(actual - stated)}


def movement(operator, previous, current):
    """Attribute the change in room to performance and a change in the limit."""
    if operator not in ("<", "<=", ">", ">="):
        raise ValueError("use the same comparison in both periods")
    margins = []
    limits = []
    for row in (previous, current):
        if not isinstance(row, (list, tuple)) or len(row) != 3:
            raise ValueError("expected numerator, denominator and limit")
        top, bottom, bound = map(amount, row)
        if bottom <= 0:
            raise ValueError("use positive denominators")
        limits.append(bound)
        margins.append(top / bottom)
    direction = 1 if operator.startswith("<") else -1
    performance = direction * (margins[0] - margins[1])
    terms = direction * (limits[1] - limits[0])
    return {"performance": str(performance), "terms": str(terms),
            "change_in_room": str(performance + terms)}


def display(numerator, denominator, operator, limit, reported):
    """Keep the exact position and decision visible beside a two-place ratio."""
    result = check(numerator, denominator, operator, limit, reported)
    ratio = Fraction(result["ratio"])
    bound = amount(limit)
    position = "below" if ratio < bound else "above" if ratio > bound else "at"
    decision = "meets" if result["meets"] else "misses"
    cents, remainder = divmod(abs(ratio.numerator) * 100, ratio.denominator)
    cents += 2 * remainder >= ratio.denominator
    sign = "-" if ratio < 0 and cents else ""
    label = f"{sign}{cents // 100}.{cents % 100:02d}x"
    return f"{label} | {position} limit | {decision} {operator} {limit}x"
