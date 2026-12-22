# Financial model architecture

Design a transparent projection model with explicit timing and independent checks. See the [workflow](SKILL.md) for the required inputs and checks.

## Synthetic example

> Construction runs monthly for 18 months and lenders collect quarterly thereafter.

Use a dated monthly backbone with quarterly aggregation. Sum period flows and use the final monthly balance for each quarter.

## Change one assumption

> The first payment falls mid-quarter.

Preserve its actual date and use a stub period where required by the contract.

## Scope

A design alone cannot establish that a workbook calculates correctly.
