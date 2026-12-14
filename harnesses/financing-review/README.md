# Can the financing note go to a reviewer?

An existing USD 90 million limit has approval. A draft proposes USD 100 million.
An updated offer changes the currency, start date and period, and labels the
increase approved. The analyst needs to know which evidence still supports
the [four-paragraph note](decision.md).

```sh
python scripts/test_harnesses.py --case financing
python harnesses/financing-review/run.py --out ../financing-example
```

Run from the repository root with Python 3.11 or later. The second command
creates a new directory. Omit `--out` to work in temporary storage.
Start with `summary.json`. Each case directory contains its own source
exhibits, decision note, review inventory, empty review ledger and report.

| Case | What the checks found | Disposition |
|---|---|---|
| `original` | The memo, model, offer and risk summary agree on the proposal. All 21 arithmetic checks pass. Y3 still breaches the covenant. | Pending independent review |
| `revised` | The offer conflicts on currency, effective date, period and status. The existing decision gives no authority for an increase. | Block the note |
| `model-errors` | Five incorrect reported results include an opening balance error and a missed breach. | Block the note |

## Trace the numbers

The [fixtures](terms.json) state the existing decision separately from the
proposal. USD 100,000 thousand and USD 100 million reconcile. EUR 105 million
cannot be compared on a common currency basis without a rate. The report
retains both values and points to the fields that disagree. A change in the
offer makes the proposed opening assumption, comparison, note and review stale.
The debt arithmetic on the original snapshot and the diligence list remain usable
for their original scope.

The [model audit](../../skills/independent-model-audit/README.md) independently
recomputes balances, debt service, coverage and covenant outcomes. In Y3,
44 of available cash divided by 44 of debt service gives 1.00x against a
1.20x minimum. This is a real shortfall in the example. The source hash
identifies a normalized JSON exhibit. No spreadsheet engine runs in this case.
Use the [saved workbook test](../excel-recalculation/README.md) to check
recalculation and the [formula example](../../skills/model-regression-testing/examples/README.md)
to detect a changed link even when the number agrees.

The [tracker](../../skills/diligence-request-tracker/README.md) replays a
two-round return. Four parts need follow-up. The permit register contradicts
the response. A promise, a conditional offer and a blank reply remain open.

## Inspect the review boundary

The harness compares each paragraph of this specific note against the mapped
facts. Its exact wording checks cannot interpret a differently phrased memo.
[Review coverage](../../skills/document-review-coverage/README.md) binds two
criteria to each paragraph, the saved artifact and the six named exhibits.

The criteria are source support and decision scope. A reviewer should trace
each assertion to original evidence, retain conditions and separate accepted
limits from proposed changes. `PENDING` means no review was supplied. The tests
exercise simulated records, unsupported citations, self-review and stale files.
Even complete records cannot authenticate the reviewer or establish independent
sign-off. No credit decision, external delivery or source change occurs.
