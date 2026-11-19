# `person.adday` high-rate refriends prefix

Date: 2026-11-17 (Asia/Taipei)

## Finding

The `person.adday` branch selected when the tag-0/tag-9 threshold succeeds and
the current person's age is at least 15 reads the current `refriends` list at
`+0x148`. It calls `UnityEngine.Random.Range(float, float)` with lower bound
zero and upper bound `refriends.Count + 1.0f - 0.01f`, truncates the result to
an integer, and checks that index against the list count. An index outside the
list continues at `0x00B153A4`.

For an in-range index, the method reads that candidate ID, resolves the person,
and checks whether the candidate's `friends` list contains the current person
ID. When it does not, the method calls `List<int>.Remove(item)` at
`0x00B16000`, passing the selected **index value** still held in `W21`.
Therefore it removes the first refriends entry whose person ID equals that
index, if one exists; it does not necessarily remove the selected entry. The
return value is ignored, and execution reaches the `0x00B0D37C` epilogue. A
reciprocal friend takes the separate branch at
`0x00B14BD4`; that route remains unresolved.

## Evidence

- Target: build 1.368 UnityFramework, SHA-256
  `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`.
- Cpp2IL `person.adday` ISIL SHA-256
  `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`.
- Cpp2IL declares `person.refriends` as `List<Int32>` at `+0x148` and
  `person.friends` at `+0x140` in
  `.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs`.
- ISIL `0x00B14AF4–0x00B14B50` reads `refriends.Count`, forms the float range,
  calls `0x16E6724`, truncates with `FCVTZS`, and branches to `0x00B153A4`
  when the selected index is greater than or equal to the count.
- ISIL `0x00B14B54–0x00B14BD0` reads the selected list item, resolves its
  person, then calls `List<int>.Contains(current.id)` on the candidate's
  friends list. A miss branches to `0x00B16000`.
- ISIL `0x00B16000–0x00B16020` passes `W21` as the item to
  `List<int>.Remove(item)` on the current refriends list, then branches to
  `0x00B0D37C`. The generic method map in
  `native-person-tag-generation-analysis.json` identifies `0xD04348` as
  `List<T>.Remove(T item)`; `RemoveAt(int)` is the distinct `0xD04938` method.
  The list removal return value is ignored.

## Prototype change

`advanceNativeAddayPartnerBreakthroughFromAdday` now models this exact
non-reciprocal path when the refriends list, selected person record, and
candidate friends list are known. It passes the selected index to native
`List.Remove` and removes only the first equal list value, if present. It
preserves an explicit unknown result for empty/extra indices, absent or
duplicate person records, unknown candidate friends, and reciprocal-friend
continuations. The broader `person.adday` RNG chronology remains unresolved.

## Verification and limits

- The corrected focused regression passes: `node --test
  --test-name-pattern='adday high-rate refriends' --test-reporter=dot
  test/game.test.mjs` exits 0 with the matching case selected. It covers both
  no-match `List.Remove(index)` behavior and removal of the first list value
  equal to the selected index, plus the unresolved reciprocal branch.
- `node --check src/game.mjs` and `node --check test/game.test.mjs` pass.
- Scoped `git diff --check` passes.
- The full suite was not run for this correction.
- No build 1.368 native app was available for controlled input/output replay.
  Row 13 remains `PARTIAL_MODELED`.
