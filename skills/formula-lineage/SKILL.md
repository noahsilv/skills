---
name: formula-lineage
description: "Trace a displayed spreadsheet cell through formulas, cross-sheet links, named ranges and intermediate references to its underlying inputs. Identify circular paths, broken links and scope mismatches; perturb a copy and verify calculated results."
---

# Formula lineage review

1. Fix the workbook version, target cells, periods and units. Work on a copy. Capture formulas and saved values separately.

2. Trace each dependency to an input or documented assumption. Expand names, cross-sheet links and range boundaries. Flag circular paths, missing external files and unresolved dynamic references.

3. Compare repeated values with their intended source. In a disposable copy perturb one input at a time, predict the change and recalculate. Restore and verify the original result.

4. Deliver the dependency path, exceptions, predicted and observed changes and the exact limits of coverage.

## Scope

A predicted result is distinct from an observed recalculation. Dynamic links can require native spreadsheet tools.

## A named range moves

Resolve workbook and sheet names in the context of the consuming cell. Record the resolved address and test which input changes the result on a copy.

**Review exercise**

A workbook rate is 5% and a local name with the same spelling points to 6%.

Trace the formula’s scope. Perturb the local rate in isolation and verify the expected sensitivity. Preserve both original definitions until the intended scope is confirmed.
