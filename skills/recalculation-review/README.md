# Workbook recalculation review

Check that recalculated values survive a save and reopen.

## Did the workbook save the new result?

A formula doubles its input. The input is 30, but the saved result is 50.

Expect 60. In a copy, change the input to 31 and check for 62 after saving and reopening. Restore 30 and repeat the check for 60.

**The screen updates, but the reopened file still shows 50.**

Record the failed save check. Verify which copy was saved and inspect the calculation settings.

## Limits

Requires a suitable calculation engine. A file parser can inspect stored values but cannot establish calculation freshness alone.

[Step-by-step instructions](SKILL.md)
