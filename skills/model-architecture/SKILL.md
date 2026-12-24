---
name: model-architecture
description: Design a transparent projection model with explicit timing and independent checks.
---

# Financial model architecture

## Establish the inputs

Define outputs, horizon, periodicity, currency and scenarios. Build the dependency order from inputs through operating schedules, financing and statements.

## Perform the review

Separate assumptions from calculations. Define opening and closing timing, sign conventions and units for each block. Isolate genuine circularities for an explicit solution.

## Deliver the result

Specify reconciliation rows and test cases for startup, steady operations and maturity. Deliver a sheet map and a build order that exposes missing inputs early.

## Limits

A design alone cannot establish that a workbook calculates correctly.

## Build one operating block before filling the timeline

For a FAST-style projection, agree on the financial question first. A useful
first slice is the period immediately before sales start, the first sale and
the first cash receipt. Preserve an inherited layout unless a redesign is in
scope. This exercise makes no claim of formal standards compliance.

1. Give each driver a short ID. Record the source version, unit, scale, dates,
   actual or forecast status and the reason for choosing it. Trace its users.
   Leave disputed inputs open or model a named alternative with a stated basis.
2. Give each column a start and exclusive end. Keep posted periods fixed.
   Show the applicable contract and the activity flag on separate rows.
   Split a period that crosses a material change unless a proration rule exists.
3. Keep the selected case separate from the calculations. Link its inputs to
   local rows with units. Put each result directly below its drivers. Trace
   sales through invoicing, collections, receivables and cash after debt service.
   Use the prior closing balance as the next opening. Explain any exception.
4. Rebuild a boundary period by hand from the original quantities and terms.
   Compare by period before summing. Check a deliberately wrong result on a
   copy. If it passes, repair the check before saving a regression baseline.
5. Run base, one changed driver, then base again. Record input versions,
   recalculation evidence, changed rows and unchanged controls. Compare all
   three runs at full precision. Identify the first divergence before editing.

### Worked example

A fictional skate workshop bills 12 repairs at EUR 8 each in May and collects
one month later. April has no activity, June has no new sales and opening
receivables are zero. The only payment is EUR 40 of debt service in May.

| EUR unless stated | April | May | June |
|---|---:|---:|---:|
| Completed repairs (count) | 0 | 12 | 0 |
| Invoices | 0 | 96 | 0 |
| Cash collected | 0 | 0 | 96 |
| Closing receivables | 0 | 96 | 0 |
| Cash flow after debt service | 0 | −40 | 96 |

Moving the receipt into May leaves total cash flow at EUR 56 and conceals the
May gap. Check the receipt against the previous invoice independently of the
receivables roll-forward. A price-only stress to EUR 7 reduces May invoices
and June collections by EUR 12 each. May cash flow stays at −40. Restore
EUR 8 and require the entire table to return to base.
