# Native `lvuptime` signed Int32 import boundary

Date: 2026-11-14 (Asia/Taipei)

## Finding

Cpp2IL declares `person.lvuptime` as `System.Int32` at offset `+0x168`. Import previously retained any JavaScript integer with `integerOr`, while local save validation requires a signed Int32. An overflowing integer could therefore make a successfully converted game fail local save validation; an omitted or malformed value also had no explicit knownness marker.

## Repair

- Import preserves `lvuptime` only when it is signed Int32; otherwise the safe projection is zero and `nativeLvupTimeKnown` is false.
- Valid values, including signed-boundary values, remain exact and known.
- Native breakthrough paths that explicitly clear `lvuptime` now mark that zero known.
- The validator checks the marker type, and the decoded source row remains untouched.

## Verification and limits

- The focused import regression covers missing, malformed, fractional, and signed-boundary values, plus local save validity.
- `node --test --test-reporter=spec --test-name-pattern='malformed lvuptime' test/native-save-import.test.mjs`: PASS, 1 selected test; 82 unrelated tests skipped by the name filter.
- `node --test --test-reporter=spec --test-name-pattern='native person\.lvup stores tianti|advanceSeason applies the native cday high-realm forced lvup' test/game.test.mjs`: PASS, 2 selected tests; 512 unrelated tests skipped by the name filter. Both explicit `lvuptime=0` writes set the new knownness marker.
- Type evidence: `.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs`, `public int lvuptime; //Field offset: 0x168`.
- This closes only local counter projection and provenance. Controlled build 1.368 breakthrough/save/reload behavior remains unverified; matrix rows 3 and 15 remain partial.
