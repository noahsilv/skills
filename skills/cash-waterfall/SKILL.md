---
name: cash-waterfall
description: Apply operating, debt and reserve priorities before estimating distributable cash.
---

# Project cash waterfall

## Establish the inputs

Confirm the payment order from the agreement. Establish opening unrestricted cash and actual receipts. Remove restricted balances and avoid counting opening cash twice.

## Perform the review

Pay each tier up to available funds. Report unpaid amounts by tier. For reserves enter the required top-up after deducting existing eligible balances.

## Deliver the result

Reconcile all allocations and residual cash to available funds. Check distribution lockups and other conditions separately before suggesting payment.

## Limits

One period in whole units. No arrears carry, reserve releases, tax calculation or distribution authorization.

## Run the example

Pass available cash, operating costs, debt service and the required reserve top-up in order. Use Python 3.11 or later from the package directory.

```python
from scripts.waterfall import allocate
print(allocate(90, 25, 55, 15))
```
