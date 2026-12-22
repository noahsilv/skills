# Formula lineage review

Trace a reported workbook value back to its inputs and locate breaks that a value comparison can miss. See the [instructions](SKILL.md) for the review procedure.

## Worked example

> Summary B4 contains 75. Detail C9 contains 75 and should drive B4. Both are constants. What check would expose the break?

The amounts agree but B4 has no dependency on C9. Change C9 to 76 in a test copy. B4 should rise to 76 and will remain at 75 if unchanged. Restore C9 and propose a direct link after checking scale.

## Limits

A predicted result is distinct from an observed recalculation. Dynamic links can require native spreadsheet tools.
