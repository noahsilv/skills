---
name: term-comparison
description: Identify changed, missing and added terms between two sourced financing records.
---

# Loan term comparison

1. Identify the controlling version, amendments, parties and facility. Record disputed authority before selecting a baseline.

2. Assign a stable ID to each obligation. Capture the value, units, dates, exceptions and clause on both sides. Split combined provisions and normalize only demonstrably equivalent units.

3. Pass two lists of (ID, normalized text, locator) triples to compare. Inspect every difference against both originals, including schedules and defined terms. Check changes to related provisions such as a fee calculated on undrawn amounts.

4. Return a table with old and new text, locators, economic effect and a question for the decision maker. Retain a row for every missing item.

## Scope

The checker compares literal normalized text. It cannot interpret cross-references or determine legal effect.

## Local check

Use Python 3.11 or later from this package directory. The example only uses the standard library.

```python
from scripts.terms import compare
print(list(compare([("margin", "150 bp", "§2"), ("reports", "quarterly", "§5")],
                   [("margin", "175 bp", "§7")])))
```

## The rate stays fixed but its base changes

Compare rate, base, timing and exclusions as separate IDs. Calculate the effect using the same utilization assumption on both sides.

**Review exercise**

A 1% fee moves from undrawn commitments to total commitments. The line is 100 with 60 drawn.

Annual fees move from 0.4 to 1.0 at constant usage. Flag the base change and the 0.6 increase even though the quoted rate matches.
