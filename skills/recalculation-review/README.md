# Workbook recalculation review

Establish whether a saved workbook contains current calculated results. See the [workflow](SKILL.md) for the required inputs and checks.

## Synthetic example

> A saved cell shows 50 for a formula doubling an input of 30.

Expected output is 60. Test input 31 for a saved result of 62, then restore 30 and verify 60 after reopening.

## Change one assumption

> The live view changes but the reopened file still shows 50.

Record a persistence failure and investigate the save destination and calculation settings.

## Scope

Requires a suitable calculation engine. A file parser can inspect stored values but cannot establish calculation freshness alone.
