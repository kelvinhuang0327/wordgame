# Native breakthrough history export for events 21 and 22

Date: 2026-11-13 (Asia/Taipei)

## Finding

The pinned build 1.368 `person.lvup()` disassembly in `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt` shows that both the failed-rate event 21 path and accepted-level event 22 path prepare the event ID, native level, and native stage before calling `person.addhistory`. The existing archive adapter decodes these rows as `[personId, year, eventId, level, stage]`, while the history display maps event 21/22 resource segments.

The local producer already records the year-prefixed payload and level/stage metadata when the branch inputs are known. However, the shared producer did not assign an ordering token to events 21/22, and the archive projection allowlist did not append them.

## Repair

- Events 21/22 now receive the shared personal-history sequence when locally produced.
- Archive projection accepts them only when event ID, level, stage, payload, captured year, unique sequence, and appendable archive encoding agree.
- Rows append in the same sequence order as other supported local personal histories. Existing imported archive rows are preserved.

## Evidence

- `person.txt`, method `person.lvup()`, pins the event 21/22 field writes and subsequent `person.addhistory` calls.
- `research/evidence/native-person-history-year-analysis.json` confirms the year-prefixed `persons_log` layout.
- `research/evidence/native-history-text-resources-analysis.json` maps the event 21/22 resource keys.
- `src/native-archive-view.mjs` already decodes event 21/22 row shapes; `src/native-history-display.mjs` already maps their display segments.

## Verification and limits

- Focused regression `native archive exports breakthrough events 21/22 in sequence and renders the saved payload`: PASS. It checks sequence-ordered local projection, saved year/payload decoding, exact local narrative text, and save-directory codec round-trip.
- Controlled build 1.368 save/reload, original-app rendered comparison, complete native event/RNG parity, and end-to-end breakthrough behavior remain unverified.
