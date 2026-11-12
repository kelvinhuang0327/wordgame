# Native apprentice-list completeness and projection

Date: 2026-11-11 (Asia/Taipei)

## Scope

Replica-matrix rows 13 (relationships), 15 (save projection), 19 (event 51/164
recruitment), and 20 (event 71 birth choice). This closes a field-level gap
where a usable `apprentices` list was treated as unknown with unrelated
relationship data, while a filtered partial list could be accepted as complete
by callback guards.

## Native evidence

The pinned build 1.368/build 4 `person.cs` declares `apprentices` as
`List<Int32>` at `+0xB0`. The hash-pinned person setter analysis maps
`person.setmaster` to append to the master's apprentice list and mark changed
records. Event 51's installed-build callback analysis maps its acceptance path
to `person.setmaster` at `0x00BD7BCC -> 0x00B4BEC8`.

Supporting evidence:

- `research/evidence/reports/20261111-native-save-relationship-list-projection.md`
- `research/evidence/native-event51-callback-analysis.json`

## Change

- Import records `nativeApprenticesKnown` from the exact serialized
  `apprentices` field, independently of the broader relationship completeness
  marker.
- Native list checks validate nonnegative Int32 IDs and honor an explicit
  unknown marker or malformed imported source list.
- Event 51/164 and event 71 acceptance now stop before queue removal or state
  mutation if the receiving master's apprentice list is unknown.
- Automatic-recruitment capacity uses the known apprentice list directly, so a
  missing unrelated relationship scalar does not block that gate.
- Native archive projection writes a known apprentice list even when unrelated
  relationship fields are incomplete, and preserves the mapped setter dirty
  flag. Unknown or malformed lists remain untouched.
- The UI explains why an event remains pending when the master list is unknown.

## Verification

- `node --test --test-reporter=spec test/native-save-import.test.mjs`: 60 passed.
- `node --test --test-reporter=spec test/native-archive-view.test.mjs`: 59 passed, including the known-list projection and archive codec cases.
- `node --test --test-reporter=spec --test-name-pattern='event51|event164' test/native-autorecruitment.test.mjs`: 7 passed; a follow-up run including the capacity-gate test passes 8 selected tests.
- `node --test --test-reporter=spec test/game-event71.test.mjs`: 25 passed.
- `node --test --test-reporter=spec --test-name-pattern='event51 explains that decline remains pending when imported tags are incomplete' test/ui.test.mjs`: 1 passed, including the unknown-master-list notice.
- Syntax checks pass for all four changed source modules and their focused test files.

## Limits

These checks establish prototype behavior for known and unknown apprentice
lists. They do not establish original-app `.sa` acceptance, all relationship
setter semantics, native UI parity, or overall game equivalence. Rows 13, 15,
19, and 20 remain partial.
