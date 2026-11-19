# Native event 55 personal-history export

Date: 2026-11-13 (Asia/Taipei)

## Finding

The hash-pinned `person.adday()` instruction stream includes event-55 sect and personal writers. It builds the sect event-55 row at `0x00B11E60` and calls `root.addhistorya` at `0x00B11EC0` (target `0x00B72B70`). It then builds the personal input at `0x00B11EE4`, with source family and ID from X19, recipient ID in W21, and equipment category/ID from X22; `person.addhistory` is called on X20 at `0x00B11F40` (target `0x00B452A4`). The native write order is sect row first, recipient personal row second.

The hash-pinned event-55 formatter analysis confirms the personal input shape `[year, 55, familyCodeOrMinusOne, infoPersonId, namePersonId, equipmentCategoryId, equipmentId]`. Shared `person.addhistory` evidence confirms the year prefix. The existing local expiry producer supplies this payload shape and attaches it to the recipient.

## Repair

- New local event-55 personal records receive a unique writer sequence.
- Archive projection emits `[recipientId, year, 55, familyCode, sourceId, recipientId, equipmentCategoryId, equipmentId]` only when the recipient owner, family sentinel/range, distinct source, equipment fields, captured year, sequence, and appendable archive format validate.
- Existing event-55 decoder, save validator, and renderer are reused. Unsupported or malformed rows fail closed.

## Evidence

- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt` SHA-256: `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`.
- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt` SHA-256: `04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4`.
- `research/evidence/native-event55-personal-history-analysis.json` SHA-256: `c10fe8f4f12293774273fb0110cb9a7aec07a7432179a39dff69a5412079d57b`; it pins event-55 input fields and formatter output.
- `research/evidence/native-guest-event55-expiry-analysis.json` covers the modeled expiry branch; `research/evidence/native-person-history-year-analysis.json` pins the shared year-prefix/archive row behavior.

## Verification and limits

- Focused event-55 producer and archive checks: PASS, 2/2.
- `test/native-archive-view.test.mjs`: PASS, 84/84.
- Source/test syntax checks and `git diff --check`: PASS.
- Current-tree event-55/56 filtered game and archive regressions pass 34/34 (542 unrelated tests skipped). The event-55 no-candidate test now asserts the explicit `scheduled-no-event` tail produced by the test-only integer-range adapter.
- The complete test suite and controlled build 1.368 replay were not run. Unity RNG seed/cross-system order, original-app save acceptance, rendered output, and whole event-55 gameplay parity remain open; the matrix row stays partial.
