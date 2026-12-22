# Arrears aging

Find unpaid installments and count the days each is overdue.

## How much is overdue on April 10?

A borrower owed 40 on April 1 and has paid 15. Another 20 falls due on April 10.

The borrower still owes 45. Of that, **25 is nine days overdue**. The other 20 is due today.

**A further 25 arrives on April 11. Does the April 10 report change?**

Keep the April 10 figures as they stood. Include the receipt in the next report.

## Try the example

Run this in Python 3.11 or later from the package folder. The [instructions](SKILL.md) explain the inputs and how to interpret the result.

```python
from scripts.aging import age
print(age("2030-04-10", [("A", "2030-04-01", 40, 15), ("B", "2030-04-10", 20, 0)]))
```

## Limits

Calendar days and whole amounts only. No grace periods, default judgments or automatic receipt allocation.
