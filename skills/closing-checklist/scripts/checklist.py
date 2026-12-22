"""Check the documented coverage of one event using an explicit requirement set."""
from datetime import date


def review(event, day, required, records):
    when = date.fromisoformat(day)
    if not isinstance(event, str) or not event.strip() or not isinstance(required, list) or not required:
        raise ValueError("supply event and required IDs")
    if any(type(k) is not str or not k.strip() for k in required) or len(set(required)) != len(required):
        raise ValueError("invalid or duplicate requirement")
    states = dict.fromkeys(required, "missing")
    seen = set()
    for key, scope, decision, source, start, end in records:
        if key not in states or key in seen:
            raise ValueError("unexpected or duplicate record")
        seen.add(key)
        first, last = date.fromisoformat(start), date.fromisoformat(end)
        if first > last:
            raise ValueError("reversed validity interval")
        if scope != event:
            states[key] = "other event"
        elif not isinstance(source, str) or not source.strip():
            states[key] = "unsourced"
        elif not first <= when <= last:
            states[key] = "outside validity"
        elif decision in ("accepted", "waived"):
            states[key] = decision
        else:
            states[key] = "pending"
    return {"states": states, "open": [k for k, v in states.items() if v not in ("accepted", "waived")]}
