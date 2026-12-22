# Workflow evaluation

Compare a workflow with a baseline using the same tasks.

## Same score, different failures

Two workflows each solve four of five tasks. They fail on different tasks.

Identify which task improved and which got worse. Compare the consequences of the errors and repeat uncertain cases before choosing a workflow.

**The new failure reveals a private value.**

Stop the release, investigate the cause and add a test that would catch the disclosure in future versions.

## Limits

An unblinded small sample supports debugging only. Do not claim statistical superiority from it.

[Step-by-step instructions](SKILL.md)
