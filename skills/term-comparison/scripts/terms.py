"""Exact comparison of two human-normalized term registers."""


def index(rows):
    result = {}
    for row in rows:
        if not isinstance(row, (tuple, list)) or len(row) != 3:
            raise ValueError("expected a three-field row")
        key, value, locator = row
        if not all(type(x) is str and x.strip() == x and x for x in (key, value, locator)):
            raise ValueError("each row needs a clean ID, value and source")
        if key in result:
            raise ValueError("duplicate ID")
        result[key] = {"value": value, "source": locator}
    return result


def compare(agreed, draft):
    left, right = index(agreed), index(draft)
    if not left:
        raise ValueError("missing baseline")
    for key in sorted(left.keys() | right.keys()):
        if key not in left:
            status = "added"
        elif key not in right:
            status = "missing"
        elif left[key]["value"] == right[key]["value"]:
            status = "same"
        else:
            status = "changed"
        yield {"id": key, "status": status, "agreed": left.get(key), "draft": right.get(key)}
