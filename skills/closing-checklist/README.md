# Closing evidence checklist

A borrower may have every document on file and still need a new waiver for the next draw.

## Does the waiver cover this draw?

Draw B on July 1 requires insurance and a permit. The insurance waiver names Draw A. The borrower has submitted the permit.

**Both items remain open for Draw B.** Ask for proof of insurance or a waiver that covers Draw B. Confirm that the reviewer has accepted the permit.

## Try the example

Run this in Python 3.11 or later from the package folder. The [instructions](SKILL.md) explain the inputs and how to interpret the result.

```python
from scripts.checklist import review
print(review("B", "2030-07-01", ["insurance", "permit"], [
    ("insurance", "A", "waived", "letter 1", "2030-01-01", "2030-12-31"),
    ("permit", "B", "submitted", "receipt 2", "2030-06-30", "2030-07-31")]))
```

## Limits

The supplied requirement list determines coverage. The checker cannot validate evidence, signatories, continuing conditions or authority to release funds.
