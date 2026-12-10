# Native event 67 personal-history export

Date: 2026-11-13 (Asia/Taipei)

## Finding

The hash-pinned `person.addday()` listing contains an event-67 personal writer: the branch constructs an `Int32[]` of length 2, stores event ID 67 at element 1, and calls `person.addhistory` on X21. The same branch then constructs the sect payload `[67, candidateId]` and calls `root.addhistorya`. The local event-67 expiry model already stores personal payload `[67]` on the candidate.

The shared `person.addhistory` method writes `root.ints['year']` into payload element 0 before appending the history row. Together with the established `persons_log` owner/year/event layout, the local personal row is `[receiverId, nativeYear, 67]`.

## Repair

- Event 67 now receives a shared `nativeHistorySequence` when appended through the direct-personal-history helper.
- The native archive projection emits the exact raw `[person.id, nativeYear, 67]` row only when the year-prefixed payload and unique sequence are valid.
- No event-67 personal formatter is inferred. `nativeArchivePersonalHistoryRecord` continues to return `null` for this unsupported formatter; the raw archive row is retained and codec-round-tripped without interpretation.

## Evidence

- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt`, SHA-256 `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`: `person.addday()` event-67 branch stores 67 in the personal input array and calls `person.addhistory` on X21 before storing the sect row.
- The same listing's `person.addhistory(System.Int32[] list)` method at `0x00B452A4` writes `root.ints['year']` into payload element 0 before the row is appended.
- `research/evidence/native-event67-sect-history-analysis.json` pins the sect formatter payload `[67, missingPersonId]` and localized `eventt670` segment. It does not establish a personal formatter.

## Verification and limits

- The event-67 expiry regression confirms the generated personal row receives a sequence token.
- The archive regression confirms exact raw row output, malformed/missing-sequence rejection, uninterpreted decoding, and native save codec round-trip.
- Combined focused archive/game/display/event-67 tests pass 8/8 (672 unrelated tests skipped); syntax checks and `git diff --check` pass.
- Controlled build-1.368 export acceptance and any personal event-67 rendered output remain unverified.

## Superseding personal-formatter mapping and local repair

The prior statement that no personal event-67 formatter was mapped is superseded. A hash-pinned read of the installed `UnityFramework`, matching metadata, `infohistory.txt`, `System/String.txt`, and the same-build TextAsset now resolves the event-67 dispatch cell to formatter `0x00AF60A0`. The branch reads `list[0]` as the year, resolves `event0`, `event1`, and `eventt670`, calls the four-string `System.String.Concat` overload, and stores one output string. The native personal input is `[year, 67]`; the exact localized segment is `event0 + year + event1 + eventt670`.

`research/evidence/native-infohistory-event67-personal-analysis.json` records the table cell, resource StringLiteral bindings, output length/store, and source hashes. The archive decoder and personal-history display now map that row and render the single segment. The existing event-67 archive regression was updated to cover decoded year/payload and the localized text.

Static formatter analysis passed; `node --check` passed for the changed JavaScript modules and existing regression file; `git diff --check` passed. Tests and original-App replay were not run for this repair. Build-1.368 save/reload acceptance and rendered layout remain unverified.
