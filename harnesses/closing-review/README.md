# The ratio passes. Can the file move forward?

Leverage comes in at 2.85×, below the signed limit of 3.0×. Before the June 1 draw, the reviewer still has to resolve a change in the draft, a discrepancy in the certificate and an expired waiver.

Run `python harnesses/closing-review/run.py` from the repository root with Python 3.11 or later. The [fictional case](run.py) lists the items to review. Only the authorized decision maker can clear the draw.

| Review | Evidence | Result |
| --- | --- | --- |
| [Compare terms](../../skills/term-comparison/README.md) | Signed maximum leverage of 3.0× and a draft showing 3.5× | Ask who authorized the change. Keep the signed limit in the calculation. |
| [Check headroom](../../skills/covenant-headroom/README.md) | Debt of 285 and earnings of 100 in the same units, with a certificate showing 2.80× | At 2.85× the borrower has 0.15× of room. Reconcile the 0.05× difference. |
| [Review closing evidence](../../skills/closing-checklist/README.md) | Permit accepted. The waiver for the opinion lapses May 31. | Obtain the opinion or a valid exception for the June 1 draw. |

The calculator prints exact fractions, so 0.15 appears as 3/20. In [the tests](test_run.py), increasing debt to 325 shows how using the draft would hide a miss. Matching the terms and certificate and extending the waiver through June 1 clears the synthetic queue. The example assumes the supplied definitions, dates, authority and evidence have been checked by a person.
