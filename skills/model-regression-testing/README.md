# Model regression testing

You corrected one cost in a model. What else changed? Compare two JSON snapshots with a list of expected changes. The tool checks the types and coverage of the selected outputs and flags surprises. An optional XLSX exporter creates snapshots without saving the original workbook.

Read [SKILL.md](SKILL.md) for the workflow and [the example guide](examples/README.md) for schemas and a synthetic regression exercise.

## Run the comparison tests

JSON comparison uses Python 3.11+ and the standard library. Install `openpyxl==3.1.5` for XLSX export, examples and the full test suite:

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -p 'test_*.py' -v
```

## Read the comparison

For each monitored item, compare the baseline with the new value and its declared change. A cached formula result requires review because neither helper recalculates it. A missing value cannot pass. The report covers the listed items and preserves the original baseline.
