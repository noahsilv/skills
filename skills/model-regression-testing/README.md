# Model regression testing

Compare selected model outputs and distinguish declared changes from unexpected movement. The comparison uses typed JSON snapshots, explicit declarations and strict coverage checks so each edit can be reviewed. An optional XLSX exporter creates new snapshots without saving the source workbook.

Read [SKILL.md](SKILL.md) for the workflow and [the example guide](examples/README.md) for schemas and a synthetic regression exercise.

## Catch a broken formula link

In the [workbook example](examples/README.md), profit and cash both fall by
10. Cash less profit stays at 170. A comparison of results alone could miss
the change in cell B5 from `=B3-B2` to `=170`.

Use `--formula-text` with a separate watch map for ordinary formulas. Each
snapshot records the sheet, cell, formula string and source digest. The example
reports one regression at B5 and one stable formula at B6. A pasted value in
either cell blocks export. This check requires no calculation engine.
Verify saved results and run the relevant calculation separately.

## Run the comparison tests

JSON comparison uses Python 3.11+ and the standard library. Install `openpyxl==3.1.5` for XLSX export, examples and the full test suite:

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -p 'test_*.py' -v
```

## Read the comparison

For each monitored item, compare the baseline with the new value and its declared change. A cached formula result requires review because neither helper recalculates it. A missing value cannot pass. The report covers the listed items and preserves the original baseline.
