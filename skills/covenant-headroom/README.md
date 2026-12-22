# Covenant headroom

Recalculate a financial ratio and distinguish threshold compliance from a reporting discrepancy. See the [instructions](SKILL.md) for the review procedure and Python example.

## Worked example

> Debt is 120, eligible cash is 15 and earnings are 35. Test net leverage below 3× against a reported 2.9×.

Net debt is 105. Leverage equals 3×, missing the strict limit with zero headroom. The certificate understates the calculation by 0.1×. Obtain the adjustment bridge before drawing a legal conclusion.

## Limits

Supports a single unrounded ratio with a positive denominator. Inputs allow up to 24 integer and 16 fractional digits. A numerical miss alone cannot establish default.
