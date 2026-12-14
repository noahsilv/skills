# Which skill should take this request?

A query can name two tools and explicitly exclude one of them. This walkthrough
measures whether the router suggests the right owner and respects the exclusion.
Run from the repository root with Python 3.11 or later.

```sh
python scripts/test_harnesses.py --case routing
python harnesses/routing-audit/run.py --out ../routing-results.json
python harnesses/routing-audit/run.py --first-pass
```

Use a new file outside the checkout for saved results when preparing a release.
The first command checks all 126 known requests, exact labels and five mode
prefixes. The second prints totals and saves ranks by request. The third
reconstructs the catalog used before inspecting the 21 reserved results.
`--development` skips those requests and the package prompts.

## What changed on December 14, 2026

[Each synthetic request](cases.json) names one intended owner for scoring.
Each skill has five development requests and one reserved request. The 21
explicit exclusions are all in the development split. A violation means an
excluded skill appeared anywhere in the five returned candidates.

| Measurement | First | In first three | Exclusion violations |
|---|---:|---:|---:|
| Original catalog and v1, 126 requests | 87 | 111 | 21 of 21 |
| First v3 pass, 126 requests | 117 | 125 | 0 of 21 |
| Original v1, 21 reserved requests only | 15 | 19 | No exclusions |
| First v3 pass, 21 reserved requests only | 12 | 20 | No exclusions |
| Current descriptions and v1, 126 requests | 100 | 123 | 21 of 21 |
| Current descriptions and v3, 126 requests | 126 | 126 | 0 of 21 |

The first pass ranked every development request first. Its weaker first-place
result on reserved requests exposed missing vocabulary and ties between related
skills. For example, an Office repair question ranked a diligence tracker first.
The descriptions now name supported applications and distinguish artifact checks
from document coverage. All 126 cases became regression tests after that review.
The last row measures known examples. It cannot estimate performance on new work.

Under v3, all 126 first choices stayed fixed for each prefix. The original v1
kept all first choices for four prefixes and 114 for the combined model and
mode prefix. Both versions matched all 21 IDs and 21 aliases alone and in
a command. The harness checks the original query separately from the lookup.

### A second sample

The second sample uses 39 existing review
prompts from 13 packages. These ran after freezing the revised descriptions. The source directory is a rough topic label.
Some refer to local example files or earlier steps without naming the subject.

| Sample | First of 39 | In first three of 39 |
|---|---:|---:|
| Original v1 | 25 | 34 |
| First v3 pass | 31 | 35 |
| Current v3 | 30 | 33 |

This sample had more first choices and one fewer top-three match than the
original. Read the candidates and check that the suggested skill fits.
No model was called and the router never ran the selected skill.

## Reproduce the evidence

[Results and missed cases](results.json) include the baseline revision, catalog,
matcher and fixture hashes. Case numbers are one-based. A null package rank
means the expected package fell outside the first three. The [first pass](first-pass.json)
stores only the changed descriptions needed to recover that catalog. Later
parser fixes for lists, model labels and line breaks left every recorded
case and package-prompt rank unchanged on replay with both catalogs.
To reproduce the original scores, export the baseline revision into a separate
folder, copy this harness there and run `python harnesses/routing-audit/run.py
--legacy-only`. Running v1 on today's catalog answers a different question.

See the [router contract](../../skills/skill-router/README.md) for the English
parser's limits, ambiguous wording, required checks and capability gaps.
