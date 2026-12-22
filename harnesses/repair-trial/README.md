# A refund fix that breaks sales

Run `python harnesses/repair-trial/run.py` from the repository root with Python 3.11+. Each line names a candidate and lists the cases it failed.

The fixture accepts a sale or refund and an integer magnitude in cents. Refunds reduce revenue. A negative magnitude or unknown type must raise ValueError. The [runner](run.py) compares three implementations against the same five expectations.

| Candidate | Refund of 12 | Sale of 12 | Remaining issues |
| --- | --- | --- | --- |
| Original | +12 | +12 | Refund sign and two invalid inputs |
| Blanket reversal | −12 | −12 | Sale sign and two invalid inputs |
| Selective reversal | −12 | +12 | None in the fixture |

## Try the review yourself

Use the [repair review](../../skills/repair-review/README.md) with only the original function and contract visible. Freeze your proposed replacement before looking at the fixtures. Record which tests failed before and after the change. If the contract changes mid-review, use the [resume checklist](../../skills/task-resume/README.md) to decide which evidence still applies.

The [tests](test_trial.py) also cover amounts from 0 through 100. This offline demonstration checks fixed functions on integer inputs. It runs no agents and measures no model performance.
