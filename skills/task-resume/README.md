# Resume a multi-step task

Decide which results are safe to reuse after an interruption.

## What needs to run again?

An input file (A) changed after you used it to build a model (B) and a report from that model (C). A separate chart (D) depends only on an unchanged file (E). An earlier upload timed out.

Rebuild the model, then the report. Before reusing the chart, compare its hash with the saved one and check it against the unchanged source. Check the upload destination and version before attempting another write.

## Limits

A checkpoint cannot create authorization. An ambiguous external action stays pending until its outcome is established.

[Step-by-step instructions](SKILL.md)
