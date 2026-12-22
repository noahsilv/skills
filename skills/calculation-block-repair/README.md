# Calculation block repair

Repair inconsistent formulas within a bounded calculation block while preserving deliberate exceptions. See the [workflow](SKILL.md) for the required inputs and checks.

## Synthetic example

> Opening debt should equal prior closing debt. Year three points to year one instead of year two.

Confirm no reset is intended, relink year three to year two and trace downstream interest and closing debt.

## Change one assumption

> Year four begins a refinancing.

Inspect its settlement and opening rules separately before extending the repair.

## Scope

Never fill across a structural break without establishing the intended formula.
