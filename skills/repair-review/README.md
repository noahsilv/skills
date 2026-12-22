# Regression repair review

Check that a proposed fix preserves behavior that already worked.

## A refund fix that breaks sales

A refund of 12 appears as +12. A proposed fix reverses the sign of every transaction.

Reject the change. It corrects the refund to −12 but also turns a sale of +12 into −12. Reverse the sign only for refunds and test zero amounts and unknown transaction types.

## Limits

A small fixture covers specific behaviors only. Self-review cannot substitute for a requested independent review.

[Step-by-step instructions](SKILL.md)
