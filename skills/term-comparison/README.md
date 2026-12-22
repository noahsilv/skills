# Loan term comparison

Find changes in pricing, reporting duties and other loan terms.

## How much does the new margin cost?

The signed agreement sets a margin of 150 basis points in §2 and requires quarterly reports in §5. The draft raises the margin to 175 basis points in §7 and says nothing about reporting.

The extra 25 basis points cost 25,000 a year on a constant drawn balance of 10 million. Confirm who can approve the price change and check the schedules for the missing reporting requirement.

## Try the example

Run this in Python 3.11 or later from the package folder. The [instructions](SKILL.md) explain the inputs and how to interpret the result.

```python
from scripts.terms import compare
print(list(compare([("margin", "150 bp", "§2"), ("reports", "quarterly", "§5")],
                   [("margin", "175 bp", "§7")])))
```

## Limits

The checker compares literal normalized text. It cannot interpret cross-references or determine legal effect.
