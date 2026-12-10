# Native event 56 personal-history export

Date: 2026-11-13 (Asia/Taipei)

## Finding

Hash-pinned `person.adday()` evidence now closes the personal writer path for event 56. The selected victim ID is looked up through `root` and the returned person object is retained as the event target (`person.txt` `0x00B0FC70–0x00B0FCAC`: lookup key X20, result X21). The sect row is written first through `root.addhistorya` (`0x00B12D68–0x00B12D70`, target `0x00B72B70`); the personal row then calls `person.addhistory` on X21 (`0x00B12DC8–0x00B12DD0`, target `0x00B452A4`). Its payload fields are victim ID X20, attacker family `X19+0x94`, and attacker ID `X19+0x28`.

The pinned event-56 formatter independently confirms the input `[year, 56, victimPersonId, attackerFamilyCode, attackerPersonId]`. The shared `person.addhistory` year-prefix behavior is pinned in `native-person-history-year-analysis.json`.

## Repair

- New local event-56 personal records receive a unique writer sequence.
- Archive projection emits `[victimId, year, 56, victimId, attackerFamilyCode, attackerId]` only when the record is attached to the victim, IDs and family code are valid, the year and sequence are known, and the existing appendable `persons_log` format is confirmed.
- Existing event-56 decoder, save validation, and renderer are reused. Invalid owner, missing/duplicate ordering token, malformed family code, or self-attacker rows fail closed.

## Evidence

- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt` SHA-256: `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`.
- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt` SHA-256: `04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4`.
- `research/evidence/native-event56-personal-history-analysis.json` SHA-256: `802208406f8a0d1b26ca1c264b8fb036ecc031e0aa3722394fd85c3d23b8287a`; it pins the event-56 formatter layout and resource reads.
- `research/evidence/native-guest-event56-expiry-analysis.json` confirms target selection and event-56 history payload roles; `research/evidence/native-person-history-year-analysis.json` confirms year prefix and archive row construction.

## Verification and limits

- Focused event-56 producer and archive projection checks: PASS, 2/2 (event-56 checks in a combined event-55/56 run pass 4/4).
- `test/native-archive-view.test.mjs`: PASS, 84/84 on the current tree.
- Source/test syntax checks and `git diff --check`: PASS.
- Current-tree event-55/56 filtered game and archive regressions pass 34/34 (542 unrelated tests skipped).
- The complete test suite and controlled build 1.368 replay were not run. Unity RNG seed/cross-system call order, original-app save acceptance, rendered output, and overall gameplay parity remain open; the matrix row stays partial.
