# Nine cases you can run

Each case comes with fictional data and a small program, called a harness, that runs the checks. You can read the results in the case guide without installing anything.

For a first run, try the late payment case. From the repository root with Python 3.11 or later, run the command below.

```sh
python scripts/test_harnesses.py --case collections
```

This runs the example and its tests. To see the numbers behind the result, run `python harnesses/collections-stress/run.py`.

## Choose a case

| Name for `--case` | Case guide | What to look for |
| --- | --- | --- |
| `collections` | [Trace a late customer payment](collections-stress/README.md) | The borrower collects 25 less than expected. Follow the cash to see why 6 remains overdue. |
| `closing` | [Check a loan before drawdown](closing-review/README.md) | Compare a signed limit with a draft, recalculate leverage and test waiver dates. |
| `repair` | [Review a proposed code fix](repair-trial/README.md) | Compare three implementations against the same sales and refunds. |
| `actuals` | [Review an annual model update](actuals-review/README.md) | One check finds a cost discrepancy. Another catches a change in next year’s growth assumption. |
| `liquidity` | [Size a cash reserve for debt payments](debt-liquidity/README.md) | The period ledger shows how much of the first surplus the project must retain to cover later shortfalls. |
| `credit` | [Resume a credit review after an assumption changes](credit-review/README.md) | The saved inputs and calculation records show which steps were reused and which were rerun. |
| `trace` | [Trace a correction to reported borrowings](financial-evidence/README.md) | Source lines, units and formulas explain which financing figures change after reclassification. |
| `workbook` | [Check saved spreadsheet results](excel-recalculation/README.md) | The portable tests catch missing or incorrect values. With LibreOffice Calc, the runner compares 44 saved results with an independent financing calculation. |
| `diligence` | [Review proposed financing terms and a returned request](../docs/case-studies/diligence-workflow.md) | Separate the sponsor’s request from the lender’s conditional response, then see which questions remain open. |

The liquidity case uses a [debt and operating scenario example](../skills/scenario-analysis/examples/README.md#executed-debt-handoff) to map contractual payments to operating cash by date.

## Run all nine cases

From the repository root, install the dependencies and run all nine cases with Python 3.11 or newer.

```sh
python -m pip install -r requirements-dev.txt
python scripts/test_harnesses.py
```

To run selected cases, use the names in the table. This command returns a JSON report for the credit review and source trace.

```sh
python scripts/test_harnesses.py --case credit --case trace --json
```

Each case reports its own outcome. A failed check gives the command a nonzero exit code.

## Environment requirements

- **Workbook calculation.** With LibreOffice Calc installed, add `--with-calc` to the full run to recalculate and verify both workbooks.
- **Diligence ledger.** The temporary directory must support hard links for atomic writes. If a write is blocked, the runner reports the case and its diagnostic.
