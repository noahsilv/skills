"""Decompose a two-factor change in a single outcome in common integer units."""


def decompose(base, first_only, second_only, combined):
    if any(type(x) is not int for x in (base, first_only, second_only, combined)):
        raise ValueError("use exact integers in a shared unit such as cents")
    first = first_only - base
    second = second_only - base
    total = combined - base
    return {"first": first, "second": second, "interaction": total - first - second,
            "total_change": total}
