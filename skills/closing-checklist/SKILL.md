---
name: closing-checklist
description: "Find missing, stale or misapplied evidence for a financing closing, effectiveness or draw. Track required lender deliverables, event-specific acceptance, expired waivers, owner, dates and independently verified authority."
---

# Closing evidence checklist

1. Define the event, facility and observation date. Derive the full list of required IDs from signed documents. Resolve applicability separately for signing, effectiveness and each draw.

2. For each ID record the clause, deliverable, evidence version, owner and reviewer. Verify execution and authority for acceptance or waiver. Leave requests, unsigned drafts and conditional approvals pending until all conditions are evidenced.

3. Supply records as (ID, event, decision, evidence locator, valid from, valid through). Use ISO dates and inclusive limits. Only use accepted or waived for independently verified decisions. Resolve duplicate versions before running.

4. Report open IDs with reason, responsible party and next evidence needed. Show waivers separately with scope and expiry. Carry deferred obligations to a dated follow-up list.

## Scope

The supplied requirement list determines coverage. The checker cannot validate evidence, signatories, continuing conditions or authority to release funds.

## Local check

Use Python 3.11 or later from this package directory. The example only uses the standard library.

```python
from scripts.checklist import review
print(review("B", "2030-07-01", ["insurance", "permit"], [
    ("insurance", "A", "waived", "letter 1", "2030-01-01", "2030-12-31"),
    ("permit", "B", "submitted", "receipt 2", "2030-06-30", "2030-07-31")]))
```

## A waiver covers only one draw

Partition the register by facility and event before calling review. Preserve evidence for expired events separately. Track follow-up obligations after a waiver as new dated requirements.

**Review exercise**

A letter waives a permit for draw 1 and requires delivery before draw 2.

Draw 1 may record a verified waiver. Draw 2 needs permit evidence or its own valid exception. Flag the second event even if both draws occur during the letter’s date range.
