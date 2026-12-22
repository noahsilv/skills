# Loan term comparison

Identify changed, missing and added terms between two sourced financing records. See the [instructions](SKILL.md) for the review procedure and Python example.

## Worked example

> Signed §2 sets a 150 bp margin and §5 requires quarterly reports. Draft §7 sets 175 bp and is silent on reporting. Compare.

Margin rises 25 bp (§2 to §7), adding 25,000 a year on a constant 10 million drawn balance. Reporting (§5) is missing from the supplied draft. Confirm whether a schedule carries it forward and seek authority for the price change.

## Limits

The checker compares literal normalized text. It cannot interpret cross-references or determine legal effect.
