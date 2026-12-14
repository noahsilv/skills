# Review outstanding parts across rounds

Run the [two-round example](../examples/followup_demo.py) from this package.
Use a new folder for the example and a new output file for each subsequent check.

```sh
python examples/followup_demo.py /tmp/round-two
D=/tmp/round-two
python scripts/followup.py --tracker "$D/tracker.json" --proposal "$D/proposal.json" \
  --returned "$D/returned.csv" --scope "$D/scope.json" --review "$D/assessment.json" \
  --evidence "$D/evidence" --out "$D/rechecked.json"
```

The returned CSV must be byte-identical to the archived return. For an actual
round, pass the file under `archive/` named in the proposal. The check reconstructs
the proposal against its base tracker and export manifest. An anomalous return,
stale basis or changed quote stops the check with exit 2. Exit 0 means a report
was written. Inspect `outstanding`, the history and `response_cleared` before
considering any response or closure decision under the [roundtrip contract](roundtrip-contract.md).

## Define scope before reviewing the response

`scope.json` contains `schema_version` 1, `round_id`, `base_sha256` and `items`.
Use each exported `request_id` once. Its nonempty `parts` list assigns a stable
`part_id` and a `question` to every separate deliverable. Review completeness
against the original request. A missing assessment leaves a declared part open.
The software cannot detect a deliverable that the reviewer forgot to declare.

`assessment.json` contains `schema_version` 1, `reviewer`, `as_of`,
`proposal_sha256`, `scope_sha256` and `items`. Hash the exact file bytes with
SHA-256. Use ISO calendar dates. Each finding needs `request_id`, `part_id`,
`kind` and `reason` plus the fields below.

| Kind | Additional fields | Treatment |
|---|---|---|
| `open` | None | Follow up |
| `delivered` | `evidence` | Check cited text against the reviewed file |
| `promised` | `reply_quote` and a quoted `due` date | Follow up, overdue after that date |
| `offered` | `reply_quote` and a quoted `condition` | Keep conditional |
| `waived` | `evidence`, `authority`, `granted_on` and `expires` | Apply to this part only within the date window |
| `conflict` | `reply_quote` and contrary `evidence` | Retain both for resolution |

A response quotation must appear verbatim in this request's returned response.
Different kinds for the same part force a conflict. Repeating a kind is invalid.
Classifications come from review. No keyword matching infers a delivery or waiver.

## Check the evidence

Supply a trusted local directory of reviewer-selected UTF-8 text exhibits.
Each `evidence` object names a simple `file` such as `annual.txt`, the exact
`sha256`, a one-based `line` and the whole `quote` without its line ending.
Use letters, numbers, underscores and hyphens with an alphanumeric first
character. Paths, symlinks, hard links, spreadsheet files and network links
are unsupported. Use stable copies with no concurrent writers. Each input
has an 8 MiB limit. Evidence is limited to 128 files and 32 MiB total.

For a waiver, use a reviewed register with one grant per line, for example
`Q10/tax | Review panel | 2030-04-05 | 2030-04-30 | waived`. Use `no expiry`
with `expires` set to JSON null for an indefinite grant. Both boundary dates
are inclusive. Check the authority, date and scope against the original
authorization before recording it.

A match proves the cited text was present in the specified bytes. It cannot
establish authenticity, legal authority, completeness or adequacy. Retain
the underlying evidence, versions and judgments. The report is internal.
The separate `tracker.py apply` command still needs its own explicit review.
It does not consume or enforce this advisory report.
