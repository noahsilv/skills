# Arrears aging

Calculate unpaid balances and days past due from a dated installment register. See the [workflow](SKILL.md) for the required inputs and checks.

## Synthetic example

> As of April 10, 40 due April 1 has receipts of 15. Another 20 is due April 10.

The overdue amount is 25 at nine days past due. Another 20 is due today. Total open is 45.

## Change one assumption

> A further 25 was paid April 11. Restate April 10?

Keep the April 10 snapshot unchanged. Reflect the receipt in the next dated run.

## Scope

Calendar days and whole amounts only. No grace periods, default judgments or automatic receipt allocation.
