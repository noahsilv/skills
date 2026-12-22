---
name: repair-review
description: Evaluate a proposed repair against a reproduced failure, preserved behavior and an explicit edit boundary.
---

# Regression repair review

1. Record the baseline revision, existing changes, permitted files and expected behavior. Reproduce the defect on a minimal synthetic input.

2. Define a neighboring case that already passes and a boundary case. Write down expected results independently of the proposed change.

3. Use one writer. Compare the final diff with the allowed scope and test the frozen revision against all cases. If a reviewer is available, record the revision reviewed and any subsequent edits.

4. Report before and after results, scope violations, skipped checks and residual risk. Recheck any changed candidate.

## Scope

A small fixture covers specific behaviors only. Self-review cannot substitute for a requested independent review.
