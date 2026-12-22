# Construction funding

Determine when equity and committed debt run out.

## When does the project run out of funding?

A project has 30 in equity and a loan commitment of 75. It needs to pay invoices of 40 and 80, in that order. The agreement requires it to use equity first.

The first invoice takes all 30 of equity and 10 of debt. Only 65 remains available under the loan, so the project falls **15 short** on the second invoice.

**What if the first invoice costs 5 more?**

The first draw rises to 15. That leaves 60 for the second invoice and increases the shortfall to 20.

## Try the example

Run this in Python 3.11 or later from the package folder. The [instructions](SKILL.md) explain the inputs and how to interpret the result.

```python
from scripts.funding import fund
print(fund([40, 80], 30, 75))
```

## Limits

Uses whole units and a fixed nonrevolving commitment. Excludes interest, reimbursement and proportional funding.
