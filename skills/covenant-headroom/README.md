# Covenant headroom

Recalculate a ratio and explain how much room remains under the limit.

## Why exactly 3× can miss the limit

The loan requires net leverage **below 3×**. The certificate shows 2.9×. Debt is 120, eligible cash is 15 and earnings are 35.

Subtract 15 from 120 to get net debt of 105. Dividing 105 by 35 gives exactly 3×. That leaves zero headroom and misses the strict limit. Ask the borrower to explain the 0.1× difference before drawing a legal conclusion.

## Try the example

Run this in Python 3.11 or later from the package folder. The [instructions](SKILL.md) explain the inputs and how to interpret the result.

```python
from scripts.headroom import check
print(check("105", "35", "<", "3", "2.9"))
```

## Limits

Each check uses one unrounded ratio with a positive denominator. The separate movement calculation compares two periods. Inputs allow up to 24 integer and 16 fractional digits. A numerical miss alone cannot establish default.
