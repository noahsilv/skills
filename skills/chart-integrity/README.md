# Financial chart integrity

Check that a financial chart accurately represents its supporting table. See the [workflow](SKILL.md) for the required inputs and checks.

## Synthetic example

> The chart labels 2028–2030 but values reference 2027–2029.

All three points are displaced. Realign the value range and verify endpoints against 2028 and 2030.

## Change one assumption

> The two end values are identical.

Check the interior point and actual range references. Equal endpoint values can conceal the offset.

## Scope

Requires access to source values. A screenshot alone cannot establish range correctness.
