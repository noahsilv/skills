---
name: arrears-aging
description: Calculate unpaid balances and days past due from a dated installment register.
---

# Arrears aging

## Establish the inputs

Choose a reporting date and one currency. Verify due dates including any effective rescheduling. Allocate receipts using the applicable rules before input.

## Perform the review

Use each installment once with the amount paid by the cutoff. Separate future, due today and overdue balances. Keep settled rows for reconciliation.

## Deliver the result

Show unpaid principal or interest by installment, total overdue and the oldest open due date. Reconcile balances to the servicing ledger.

## Limits

Calendar days and whole amounts only. No grace periods, default judgments or automatic receipt allocation.

## Run the example

Pass the cutoff date and a list of tuples containing ID, due date, amount due and receipts applied through cutoff. Use ISO dates. Use Python 3.11 or later from the package directory.

```python
from scripts.aging import age
print(age("2030-04-10", [("A", "2030-04-01", 40, 15), ("B", "2030-04-10", 20, 0)]))
```
