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
