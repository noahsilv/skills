# Workflow evaluation

Design a repeatable comparison between a workflow and a baseline on held-out tasks. See the [workflow](SKILL.md) for the required inputs and checks.

## Synthetic example

> Two variants both solve four of five tasks, but they fail different tasks.

Identify the loss and gain by task. Inspect severity and repeat uncertain cases before deciding which variant to keep.

## Change one assumption

> The new failure exposes a private value.

Treat it as a release blocker, isolate the cause and add a confidentiality regression test.

## Scope

An unblinded small sample supports debugging only. Do not claim statistical superiority from it.
