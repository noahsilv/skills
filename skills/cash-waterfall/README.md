# Project cash waterfall

Allocate available cash to operations, debt payments and reserves.

## Who gets paid first?

A project has 90 in cash. Operating bills of 25 come first, followed by debt service of 55 and a required reserve deposit of 15.

Paying the bills and the lender leaves 10 for the reserve. **The reserve is short by 5** and there’s nothing left to distribute.

**What if the project has 102 available?**

After paying 25, 55 and 15, the project has 7 left. Check the loan’s distribution restrictions before paying it out.

## Try the example

Run this in Python 3.11 or later from the package folder. The [instructions](SKILL.md) explain the inputs and how to interpret the result.

```python
from scripts.waterfall import allocate
print(allocate(90, 25, 55, 15))
```

## Limits

One period in whole units. No arrears carry, reserve releases, tax calculation or distribution authorization.
