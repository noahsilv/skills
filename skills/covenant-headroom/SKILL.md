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
