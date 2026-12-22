# Working capital bridge

Reconcile movements in operating receivables, inventory and payables to their cash impact. See the [workflow](SKILL.md) for the required inputs and checks.

## Synthetic example

> Receivables move from 30 to 45, inventory from 10 to 14 and payables from 20 to 28.

Working capital rises from 20 to 31. Receivables absorb 15 and stock absorbs 4. Supplier credit releases 8, giving a net cash use of 11.

## Change one assumption

> What if ending payables are 39 instead?

The 19 increase in payables funds the two operating asset increases exactly. Net cash impact is zero.

## Scope

Whole nonnegative balances on one basis. Excludes taxes, advances and noncash movements unless already removed.
