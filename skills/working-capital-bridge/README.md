# Working capital bridge

Explain how receivables, inventory and payables affected cash.

## Where did the cash go?

Receivables rose from 30 to 45 and inventory from 10 to 14. Over the same period, payables rose from 20 to 28.

Customers owe 15 more and the business holds 4 more in stock. The extra 8 owed to suppliers offsets part of that 19. Working capital rose from 20 to 31, **using 11 in cash**.

**What if payables ended at 39?**

The increase of 19 in supplier credit would cover both asset increases. The net cash effect would be zero.

## Try the example

Run this in Python 3.11 or later from the package folder. The [instructions](SKILL.md) explain the inputs and how to interpret the result.

```python
from scripts.bridge import bridge
print(bridge([30, 10, 20], [45, 14, 28]))
```

## Limits

Use nonnegative whole numbers in the same units for both dates. Remove taxes, advances and noncash movements before entering the balances.
