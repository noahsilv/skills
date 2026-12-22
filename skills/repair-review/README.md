# Regression repair review

Evaluate a proposed repair against a reproduced failure, preserved behavior and an explicit edit boundary. See the [instructions](SKILL.md) for the review procedure.

## Worked example

> Refunds of 12 are incorrectly shown as +12. A patch negates every amount. Sales of 12 must remain positive. Accept?

Reject the patch. The refund moves from +12 to −12 as required, but the sale changes from +12 to −12. Restrict sign reversal to refunds and add zero and unknown-type cases.

## Limits

A small fixture covers specific behaviors only. Self-review cannot substitute for a requested independent review.
