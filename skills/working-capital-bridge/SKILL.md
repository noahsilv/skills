---
name: working-capital-bridge
description: Reconcile movements in operating receivables, inventory and payables to their cash impact.
---

# Working capital bridge

## Establish the inputs

Map like-for-like opening and closing operating balances. Separate debt-like payables, acquired balances and currency effects before calculating.

## Perform the review

Compute receivables plus inventory less payables at both dates. Reverse the change to express its effect on cash. Identify the largest use and offset.

## Deliver the result

Report each signed driver and reconcile the sum to the movement. Compare with the cash flow statement and isolate any residual for follow-up.

## Limits

Whole nonnegative balances on one basis. Excludes taxes, advances and noncash movements unless already removed.

## Run the example

Pass opening and closing triples in the order receivables, inventory, payables. Positive effects release cash. Use Python 3.11 or later from the package directory.

```python
from scripts.bridge import bridge
print(bridge([30, 10, 20], [45, 14, 28]))
```
