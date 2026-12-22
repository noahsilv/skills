---
name: recalculation-review
description: Establish whether a saved workbook contains current calculated results.
---

# Workbook recalculation review

## Establish the inputs

Record engine, calculation mode, dependency files, external refresh policy and representative formula cells. Save the original separately.

## Perform the review

Use a compatible engine on a copy. Perform a controlled input change with a predicted dependent result. Save, close and reopen to inspect stored results.

## Deliver the result

Restore the original input and repeat. Compare formulas and baseline values, record unresolved provider dependencies and distinguish engine errors from model errors.

## Limits

Requires a suitable calculation engine. A file parser can inspect stored values but cannot establish calculation freshness alone.
