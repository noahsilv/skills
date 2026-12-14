# Resume after an input changes

## Synthetic request

Improve this prompt for a tool-using agent in persistent mode. Resume work on
the forecast workbook after the debt schedule changes. Keep approved assumptions
and unrelated formulas. Recalculate, save one revised copy and leave it unsent.
Return only the rewritten prompt.

## Response

Resume the forecast update from the latest verified workbook and debt schedule.
Check the previous progress record and any existing output before writing.
Compare source versions, identify the cells and reports that depend on the
revised schedule, and refresh those items. Preserve the approved assumptions,
unrelated formulas and original workbook. Flag any conflict between the new
schedule and a decision already approved.

Reconcile opening balances, principal, interest and closing debt. Compare
unrelated formulas against the original. Recalculate with an available
spreadsheet engine, reopen the saved copy and check the results. If the
engine is unavailable, mark recalculation pending and state what remains
unverified. Save only one revised copy and leave it unsent.

Record the sources used, the saved path, checks actually run, unresolved
differences and the next safe step if interrupted. Return that evidence
with the workbook.
