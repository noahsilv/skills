# Resume a multi-step task

Recover an interrupted task while protecting user edits and invalidating stale results. See the [instructions](SKILL.md) for the review procedure.

## Worked example

> Input A changed after creating B from A and C from B. D used only E, which is unchanged. A previous upload timed out. Resume.

Rebuild B and then C. Verify D against its saved hash and E before reuse. Check the destination for the attempted upload and its version before considering another write.

## Limits

A checkpoint cannot create authorization. An ambiguous external action stays pending until its outcome is established.
