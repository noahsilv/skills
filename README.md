# Finance and AI Workflow Engineering

[Noah Silverman](https://github.com/noahsilv) builds AI-assisted workflows for financial modeling, credit analysis and diligence. The cases below use synthetic disclosures and transactions. Each links to the inputs, the calculation or review, and the evidence behind the result.

[21 skills](skills/README.md) · [8 runnable cases](harnesses/README.md) · [Individual downloads](downloads/README.md) · [Validation results](docs/VALIDATION.md)

## Start with a case study

| Finance question | What the example shows |
| --- | --- |
| [Can this financing note go to a reviewer?](harnesses/financing-review/README.md) | All 21 arithmetic checks pass. The final year still breaches the covenant. A revised offer claims approval that the recorded decision does not support. |
| [How much cash must a project retain to service debt?](harnesses/debt-liquidity/README.md) | One stressed project generates a surplus overall but falls short at three payment dates. The cash ledger shows what can be distributed and what must be retained. |
| [Did the reported results reach the forecast model?](harnesses/actuals-review/README.md) | A source check catches a USD18 million cost discrepancy. A separate comparison catches an undeclared change in next year's growth assumption. |
| [How do two uses of the same financing change net debt?](skills/financing-pro-forma/README.md) | Both cases borrow USD120 million and close with USD168 million in cash. Closing net debt is USD302 million after refinancing and USD402 million after capital spending. |
| [Which refinancing terms were actually agreed?](docs/case-studies/diligence-workflow.md) | A financing brief distinguishes the sponsor's request, conditional lender interest and the decision to continue diligence. |

## Inspect a financing decision

Read the [four-paragraph note](harnesses/financing-review/decision.md) and [terms](harnesses/financing-review/terms.json). Run the walkthrough with Python 3.11 or newer. It uses the standard library and writes to a new directory.

```sh
python harnesses/financing-review/run.py --out ../financing-example
```

Open `summary.json` to see which calculations survive a changed offer. Compare `original/report.json` with `revised/report.json`. Both retain the USD 90 million decision separately from the proposed increase. The workflow leaves independent sign-off pending.

## Run the debt and liquidity case

From the repository root, run the following command with Python 3.11 or newer. This case uses the standard library.

```sh
python harnesses/debt-liquidity/run.py
```

For the combined stress, the output gives a minimum retention cap of USD62,708.23. Use the [period ledger](harnesses/debt-liquidity/README.md#read-the-combined-stress) to check it against the three later payments.

## Run the full set of cases

Each harness runs the tools for a case and checks the results they pass to one another. Install the dependencies to run all eight from the repository root.

```sh
python -m pip install -r requirements-dev.txt
python scripts/test_harnesses.py
```

Use the [harness index](harnesses/README.md) to run a single case or inspect its evidence. The [validation record](docs/VALIDATION.md) gives the tested environments, results and limits.

## Explore the skills and integrations

The [skill index](skills/README.md) covers financial analysis, model review, diligence, documents and data retrieval. Each package has instructions, an example and a statement of scope. The [machine-readable catalog](catalog/skills.json) records which tools each skill needs.

All 21 skills have [standalone downloads](downloads/README.md) for authorized use. Nineteen include executable tests. The [prompt optimizer](skills/prompt-optimizer/README.md) and [evidence brief](skills/evidence-brief/README.md) include worked responses for human review.

The [routing audit](harnesses/routing-audit/README.md) measures first choices, alternatives and explicit exclusions. It separates the first run on reserved requests from results after correcting descriptions. A skill suggestion never starts a tool.

Noah also built Model Context Protocol (MCP) servers for economic data, development-finance activities and model calls. The [server guide](docs/MCP_SERVERS.md) describes the integrations and links to public implementations.

## Review the work

- **Finance reviewers** can inspect [financial analysis and model updates](docs/case-studies/financial-workflow.md) or [data preparation and model review](docs/case-studies/data-and-model-review.md).
- **Engineering reviewers** can follow a [resumable credit calculation](harnesses/credit-review/README.md), trace a [correction to its source](harnesses/financial-evidence/README.md), or inspect the [routing and quality controls](docs/case-studies/engineering-controls.md). The [portfolio guide](docs/PORTFOLIO_GUIDE.md) provides a walkthrough across cases.

These are public adaptations of a larger personal workflow library. Development and review are AI-assisted. The test results cover the named examples. Live provider refresh, native Office recalculation and business impact require separate evidence.

## Rights

Copyright Noah Silverman. All rights reserved. See the [license](LICENSE) and [contribution terms](CONTRIBUTING.md).
