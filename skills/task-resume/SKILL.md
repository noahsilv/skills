---
name: task-resume
description: Recover an interrupted task while protecting user edits and invalidating stale results.
---

# Resume a multi-step task

1. Read the latest request, accepted decisions and work record. Separate completed, attempted and pending steps. Identify side effects whose completion is uncertain.

2. Compare each saved input and output with its recorded version or hash. Map each result to the versions it actually used. Preserve unexpected edits.

3. Invalidate dependent results transitively. Recheck independent outputs before reuse. For an interrupted write, inspect the destination and reconcile partial state before retrying.

4. Record the goal, versions, verified checks, unresolved issues and next safe action. Mark completion only after testing the final state.

## Scope

A checkpoint cannot create authorization. An ambiguous external action stays pending until its outcome is established.

## An input changes during a run

Compare the input identities at start and finish. Quarantine outputs made across a version change until their actual dependencies are known.

**Review exercise**

The forecast was refreshed midway through generating a report and its charts.

Compare the report figures and chart source versions. Rebuild both from one frozen forecast if either version is uncertain. Preserve any later editorial changes.
