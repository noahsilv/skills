# When does a late customer payment affect the lender?

The borrower expected to have 4 left over after putting 15 into reserves. When collections fall short by 25, the surplus disappears and the borrower skips the reserve deposit. That still leaves the lender 6 short.

Run `python harnesses/collections-stress/run.py` from the repository root with Python 3.11 or later. The [runner](run.py) passes each result to the next calculation in whole currency units.

| Cash bridge | Base | Delayed |
| --- | ---: | ---: |
| Cash before working capital and listed obligations | 110 | 110 |
| Receivables increase from 30 to 45 or 70 | −15 | −40 |
| Inventory increases from 10 to 14 | −4 | −4 |
| Payables increase from 20 to 28 | +8 | +8 |
| Available on April 1 | 99 | 74 |
| Operating costs paid | 25 | 25 |
| Debt paid against 55 due | 55 | 49 |
| Reserve contribution against 15 requested | 15 | 0 |
| Residual cash | 4 | 0 |
| Overdue on April 10 | 0 | 6 |

The [working capital bridge](../../skills/working-capital-bridge/README.md) measures the cash effect of changes in operating balances. The [waterfall](../../skills/cash-waterfall/README.md) pays operations, then debt, then reserves. The [aging calculation](../../skills/arrears-aging/README.md) assumes the April 1 payment was applied immediately and there were no further receipts through April 10.

With closing receivables of 64 there is exactly enough to pay operations and debt. Each additional unit increases arrears until all 55 are unpaid. The [tests](test_collections.py) check 145 possible balances from 0 through 144 where available cash stays nonnegative. No grace periods, emergency borrowing or reserve releases are modeled.
