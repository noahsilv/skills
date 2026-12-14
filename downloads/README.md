# Download an individual skill

Each `.skill` file is a ZIP archive with one package directory. Open the guide
to review its purpose and limits, or choose the archive and use GitHub's
download control. Use is subject to the [license](../LICENSE).

| Package guide | What to try | Download |
|---|---|---|
| [Financial statement analysis](../skills/financial-statement-analysis/README.md) | Reconcile six accounting identities | [financial-statement-analysis.skill](financial-statement-analysis.skill) |
| [Actuals update planner](../skills/actuals-update-planner/README.md) | Map reported data to forecast inputs | [actuals-update-planner.skill](actuals-update-planner.skill) |
| [Financing pro forma](../skills/financing-pro-forma/README.md) | Compare refinancing with capital spending | [financing-pro-forma.skill](financing-pro-forma.skill) |
| [Debt schedule](../skills/debt-schedule/README.md) | Trace principal and dated cash interest | [debt-schedule.skill](debt-schedule.skill) |
| [Scenario analysis](../skills/scenario-analysis/README.md) | Stress operating cash using explicit assumptions | [scenario-analysis.skill](scenario-analysis.skill) |
| [Workbook tieout](../skills/workbook-tieout/README.md) | Compare mapped Excel cells and units | [workbook-tieout.skill](workbook-tieout.skill) |
| [Independent model audit](../skills/independent-model-audit/README.md) | Recompute debt service and coverage | [independent-model-audit.skill](independent-model-audit.skill) |
| [Model regression testing](../skills/model-regression-testing/README.md) | Detect changed formulas and unexpected output movement | [model-regression-testing.skill](model-regression-testing.skill) |
| [Evidence ledger](../skills/evidence-ledger/README.md) | Preserve accepted figures and proposed revisions | [evidence-ledger.skill](evidence-ledger.skill) |
| [Diligence request tracker](../skills/diligence-request-tracker/README.md) | Check returned requests and scoped waivers | [diligence-request-tracker.skill](diligence-request-tracker.skill) |
| [Evidence brief](../skills/evidence-brief/README.md) | Write a decision update from supplied evidence | [evidence-brief.skill](evidence-brief.skill) |
| [Document review coverage](../skills/document-review-coverage/README.md) | Match reviewer records to the saved draft | [document-review-coverage.skill](document-review-coverage.skill) |
| [Native Word footnotes](../skills/docx-footnotes/README.md) | Insert citations while preserving existing notes | [docx-footnotes.skill](docx-footnotes.skill) |
| [Office package audit](../skills/office-package-audit/README.md) | Inspect file structure and review hidden content | [office-package-audit.skill](office-package-audit.skill) |
| [Skill router](../skills/skill-router/README.md) | Find a workflow and check exclusions | [skill-router.skill](skill-router.skill) |
| [Artifact quality gate](../skills/artifact-quality-gate/README.md) | Identify stale or missing checks | [artifact-quality-gate.skill](artifact-quality-gate.skill) |
| [Prompt optimizer](../skills/prompt-optimizer/README.md) | Write a verifiable prompt or handoff | [prompt-optimizer.skill](prompt-optimizer.skill) |
| [Bloomberg workbooks](../skills/bloomberg-workbooks/README.md) | Build an offline BDP formula matrix | [bloomberg-workbooks.skill](bloomberg-workbooks.skill) |
| [Capital IQ workbooks](../skills/capiq-workbooks/README.md) | Preserve supplied formulas and output areas | [capiq-workbooks.skill](capiq-workbooks.skill) |
| [Financial data retrieval](../skills/financial-data-retrieval/README.md) | Retrieve a series with recorded data gaps | [financial-data-retrieval.skill](financial-data-retrieval.skill) |
| [MCP API integration](../skills/mcp-api-integration/README.md) | Test a local adapter on synthetic data | [mcp-api-integration.skill](mcp-api-integration.skill) |

## Inspect a package

Each download contains `SKILL.md`, a README, its license and the referenced
examples. Nineteen also contain code and tests. The evidence brief and prompt
optimizer are instruction-only. Their worked responses illustrate judgment
calls. Source-only review prompts stay in each package's `evals` directory
in the repository.

Extract one package to a new directory. Follow its README for dependencies,
commands and limitations. The operating scenario runs on its own. To feed
it contractual debt payments, also download the debt schedule. Multi-package
[walkthroughs](../harnesses/README.md) run from a repository checkout.

## Verify the files

The [manifest](../release-manifest.json) records the SHA-256 digest and size
of every download. From a checkout with the development requirements installed,
run the following commands.

```sh
python scripts/build_downloads.py --check
python scripts/validate.py --manifest
python scripts/test_downloads.py
```

The build uses fixed member order, timestamps, permissions and uncompressed
ZIP entries. The checks compare each member to its public source and the
entire archive to a fresh build. The last command extracts verified archives
separately, runs executable suites and checks instruction-only resources.
See the [validation record](../docs/VALIDATION.md) for results and exceptions.
Downloading or building a file leaves installation to the chosen host.
