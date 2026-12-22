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
