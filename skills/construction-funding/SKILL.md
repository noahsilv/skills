---
name: construction-funding
description: Calculate equity-first construction funding under a fixed commitment and identify unfunded cost.
---

# Construction funding

## Establish the inputs

Separate eligible invoices from deferred costs and retain their dates. Verify equity already contributed and cumulative debt drawn against the funding agreement.

## Perform the review

For each invoice apply available equity first, then undrawn debt. Carry only unused capacity forward. Show any shortfall on its original date.

## Deliver the result

Return a ledger of cost, equity, debt and residual gap. Sum the columns and reconcile to total cost. Seek an explicit source for any gap.

## Limits

Uses whole units and a fixed nonrevolving commitment. Excludes interest, reimbursement and proportional funding.

## Run the example

Pass a nonempty list of eligible costs in period order, remaining equity and remaining debt capacity. Use Python 3.11 or later from the package directory.

```python
from scripts.funding import fund
print(fund([40, 80], 30, 75))
```
