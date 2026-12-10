# Native event 97 personal-history export

Date: 2026-11-13 (Asia/Taipei)

## Finding

The pinned build 1.368 `person.lvup()` evidence shows that the tag-12 survival branch writes personal event 97 on the person at `0xb43a78`, targeting shared `person.addhistory` at `0xb452a4`. The branch writes the event ID and no extra payload fields, so the personal formatter input is `[year, 97]`. The event-97 formatter resource and local archive adapter are already mapped.

The local branch previously recorded only an event marker plus captured year, with no canonical payload or sequence, and the native archive projection did not include event 97.

## Repair

- The local personal event now stores payload `[97]`, its year-prefixed input, and a shared history sequence.
- The archive projection accepts only the exact one-value payload `[97]`, a valid captured year and unique sequence, and an appendable archive encoding.
- This applies to the personal `persons_log` row only. The sect history row `[97, person.id]` remains in its separate modeled history feed; this repair does not claim a sect archive destination.

## Evidence

- `research/evidence/native-person-death-analysis.json` pins the personal event-97 writer, branch payload, call site, and separate sect event call.
- `research/evidence/native-person-history-formatter-analysis.json` pins the event-97 formatter branch and resource lookup.
- `research/evidence/native-person-history-year-analysis.json` binds the shared writer to year-prefixed `persons_log` rows.
- `research/evidence/native-history-text-resources-analysis.json` maps the event-97 formatter resource and output path.

## Verification and limits

- Static review, JavaScript syntax checks, and `git diff --check`: PASS.
- No test suite was run for this increment. Original-app save/reload acceptance, event-time year refresh parity, sect archive persistence, and rendered comparison remain unverified.
