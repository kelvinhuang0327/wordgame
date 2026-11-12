# Native children-list knownness and writes

Date: 2026-11-11 (Asia/Taipei)

## Scope

This increment touches replica matrix rows 3 (growth and breakthrough), 4
(person creation), 13 (social relations), 15 (save compatibility), and 18
(sect championship). It establishes field-level completeness for native
`children`, `apprentices`, and `friends` lists and prevents partial import
projections from being used as if they were complete.

## Native evidence

- The matching 1.368/build 4 `person.cs` declares `children` as `List<Int32>`
  at offset `+0xA8`; the existing relationship-list evidence records its
  serialized `children` field and the `setfather`/`setmother` write behavior.
- In `person.txt`, `setfather` and `setmother` resolve the related person,
  check/add the current person's ID in the related person's list at `+0xA8`,
  and set both records' `onchange` flags after the update.
- The championship flow analyzer pins `root.dischampion`'s direct append of a
  candidate ID to the selected master's `apprentices` list at `+0xB0`. Its
  matching source hashes are in
  `research/evidence/native-championship-candidate-flow-analysis.json`.

## Prototype changes

- Import now sets `nativeChildrenKnown` only when the raw `children` field is an
  array of nonnegative Int32 IDs. A missing or filtered list remains available
  as a bounded playable array, but it is not treated as complete.
- The adday partner-child route checks both parents' independently known child
  lists before using list length or appending the newborn ID. Unknown input
  stops before parent/list mutation or newborn creation.
- Championship selection/confirmation checks knownness of the selected
  master's apprentice list before allowing the raw append. If it becomes
  unknown after selection, confirmation remains pending and writes do not run.
- Death-fly heir assignment and legacy inheritance now check the apprentice
  list's own completeness. The no-partner event-121 gate checks its apprentice
  and friend lists independently, so an unrelated unknown relationship field
  no longer suppresses a route whose required lists are known.
- Master-probability branches in death, expulsion, and guest-capture relation
  effects now use the master's apprentice-list completeness directly. A master
  with a known apprentice list can contribute the verified list index even if
  unrelated master relationship fields are missing.
- Archive projection now writes `children` and `apprentices` independently when
  their own completeness markers are true, even if other relationship fields
  are unknown. Unknown or malformed lists remain untouched.
- Save validation type-checks the new marker. This is partial field coverage,
  not a change to the matrix's overall completion status.

## Verification

- `node --check` passed for the three changed source modules and five related
  test modules.
- `test/native-save-import.test.mjs` passed (60 tests), including complete,
  omitted, and malformed children-list marker cases.
- `test/native-adday-partner-child.test.mjs` passed (8 tests), including both
  parent roles with unknown imported child-list completeness.
- `test/native-archive-view.test.mjs` passed (59 tests), including independent
  child/apprentice projection, source immutability, and directory-codec
  round-trip.
- The focused championship callback selection in `test/game.test.mjs` passed,
  including the selected-master completeness regression.
- `test/native-adday-no-partner-event121.test.mjs` passed (4 tests), including
  event 121 with independently known apprentice/friend lists and otherwise
  unknown relationships.
- The focused high-realm/death-fly regression in `test/game.test.mjs` passed,
  including death-fly use of a known apprentice list while other relations are
  unknown.
- Focused `test/game.test.mjs` regressions passed for known and unknown master
  lists in expulsion, death and event-68/guest-capture probability branches.

## Limits

These are prototype and serialization regressions. Other death relationship
effects still require a complete relation set because they read several
serialized fields and lists in sequence. No controlled original-app
replay was run. Native save acceptance/reload, complete callback side effects,
whole-season Unity RNG parity, and full gameplay equivalence remain open; rows
4, 13, 15, and 18 remain partial.
