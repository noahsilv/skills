# Financial modeling and credit analysis with AI

A customer pays late. Can the borrower still make the next loan payment?

In [this example](harnesses/collections-stress/README.md), the borrower expects to pay the lender 55, put 15 into reserves and have 4 left over. Then collections fall short by 25. Even after skipping the reserve deposit, the borrower can pay only 49. **Nine days later, 6 is still overdue.**

This collection by [Noah Silverman](https://github.com/noahsilv) shows how to check financial models, investigate discrepancies and write up decisions. The examples use fictional transactions and disclosures. You can follow the numbers in the tables or run the calculations yourself.

## Where to start

- **To follow a complete example**, choose one of [nine case studies](harnesses/README.md). Each shows the inputs, the result and how to check it.
- **To work on a specific task**, [browse 60 skills](skills/README.md). Each skill includes instructions for an AI assistant and a worked example. Of these, 26 also include Python tools and tests. The other 34 are written guides.
- **To get a single package**, [choose a download](downloads/README.md). The [license](LICENSE) explains the terms of use.

## Try the late payment example

From the repository root, run this command with Python 3.11 or later. It uses only the standard library.

```sh
python harnesses/collections-stress/run.py
```

Compare `base` and `delay` in the output. Look at `cash` first, then follow the payments to `aging.overdue`. The [cash table](harnesses/collections-stress/README.md) shows the two cases side by side in whole currency units. The tests check 145 possible receivables balances.

## More questions to explore

| Question | What the review finds |
| --- | --- |
| [Can a loan pass its leverage test and still have open items before a draw?](harnesses/closing-review/README.md) | The certificate understates leverage, a draft changes the limit and a waiver expires one day early. |
| [How can a project with a cash surplus miss a payment?](harnesses/debt-liquidity/README.md) | Under the combined stress, the project needs to retain $62,708.23 to cover three later shortfalls. See the [payment ledger](harnesses/debt-liquidity/README.md#read-the-combined-stress). |
| [Did the reported results make it into the forecast?](harnesses/actuals-review/README.md) | The review finds an $18 million cost discrepancy and an unexplained change to next year’s growth assumption. |
| [Why does net debt differ when closing cash is identical?](skills/financing-pro-forma/README.md) | In both cases the borrower raises $120 million and finishes with $168 million in cash. Net debt is $302 million after refinancing and $402 million after capital spending. |
| [Which refinancing terms did the parties agree to?](docs/case-studies/diligence-workflow.md) | The parties agreed to continue diligence. The lender’s interest was conditional. |

All dollar amounts are in USD.

## Run all nine cases

```sh
python -m pip install -r requirements-dev.txt
python scripts/test_harnesses.py
```

The [test results and limitations](docs/VALIDATION.md) explain what ran locally and in continuous integration. The examples do not establish live data access, native Office recalculation or business impact.

## Follow the work

- **Financial models** · [Update a forecast](docs/case-studies/financial-workflow.md), [check the data](docs/case-studies/data-and-model-review.md) or [trace a correction](harnesses/financial-evidence/README.md).
- **Credit analysis** · See [why two shocks interact](skills/scenario-analysis/SKILL.md#a-combined-case-is-nonlinear) or [why headroom shrinks as leverage improves](skills/covenant-headroom/SKILL.md#thresholds-step-down).
- **Software checks** · [Resume an interrupted review](harnesses/credit-review/README.md), [catch a refund fix that breaks sales](harnesses/repair-trial/README.md) or [see how an assistant selects a skill](docs/case-studies/engineering-controls.md).

The [portfolio guide](docs/PORTFOLIO_GUIDE.md) connects the cases. The [JSON catalog](catalog/skills.json) lists tool requirements. The [Model Context Protocol server guide](docs/MCP_SERVERS.md) covers economic data, development finance and model calls.

These public examples draw on a larger personal library. AI assisted with development and review.

Copyright Noah Silverman. All rights reserved. See the [license](LICENSE) and [contribution terms](CONTRIBUTING.md).
