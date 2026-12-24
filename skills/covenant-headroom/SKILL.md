---
name: covenant-headroom
description: Recalculate a financial ratio and distinguish threshold compliance from a reporting discrepancy.
---

# Covenant headroom

1. Establish the test date, controlling clause, trigger, measurement window, consolidation scope and effective limit. Pause for missing terms or an uncertain trigger.

2. Rebuild both components from cited financial lines. Show a signed bridge for adjustments and exclusions. Align currency and scale before comparing with the certificate.

3. Pass decimal strings in the same ratio basis to check. It returns exact fractions. Positive headroom means spare capacity. At zero headroom inspect the strictness of the operator. Difference equals calculated less reported.

4. Return the calculation, threshold result, certificate difference and unresolved evidence. Check contractual rounding, waiver dates and cure provisions separately.

## Scope

Supports a single unrounded ratio with a positive denominator. Inputs allow up to 24 integer and 16 fractional digits. A numerical miss alone cannot establish default.

## Local check

Use Python 3.11 or later from this package directory. The example only uses the standard library.

```python
from scripts.headroom import check
print(check("105", "35", "<", "3", "2.9"))
```

## Thresholds step down

Build a dated table of effective terms. Check each observation against its own threshold and decompose changes in room between operating performance and changes in terms.

**Review exercise**

Leverage improves from 3.2× to 3.0×. The inclusive ceiling moves from 3.5× to 3.1×.

Room shrinks from 0.3× to 0.1×. A 0.2× improvement offsets only half the 0.4× tightening. Both observations pass.

For two comparable observations, pass the same operator and two triples of numerator, denominator and effective limit. Results use exact fractions. A positive contribution adds room. Use separate checks for each period if the operator or definitions change.

```python
from scripts.headroom import movement
print(movement("<=", ("32", "10", "3.5"), ("30", "10", "3.1")))
```

## Show a decision close to the limit

When two decimal places hide the difference, show the exact position and
the outcome together. Retain the fractions from `check` for the audit trail.
The `display` helper rounds the label only, with ties away from zero.

```python
from scripts.headroom import display
for cash in ("876", "877", "877.1"):
    print(display(cash, "500", ">=", "1.754", "1.75"))
```

All three labels read 1.75x. The first misses, the second meets the limit
exactly and the third has room. With a strict floor the middle one misses.
If the contract rounds before comparison, stop and apply that rule separately.
