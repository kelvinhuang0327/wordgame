# Event 66 known no-candidate expiry path

Date: 2026-11-12 (Asia/Taipei)

## Finding

The installed 1.368 event switch maps event 66 to `0x00B0EC30`. Its candidate scan enumerates the root's `persons0` collection, calls `root.checklive(candidateId)`, requires candidate level to be at least the source level, skips source-enemy IDs, and admits normalized job values `0`, `2`, and `-1` to a strict `Random.value < float32(0.1)` gate. The handler loops after misses. If the scan ends without a selected candidate, it sets the no-candidate sentinel and reaches `root.guestevent(source)` through `0x00B12FA0`.

`root.guestevent` has distinct family branches: `fami == 7` uses its dedicated selector; other families check `flags.Contains(30)` and `root.checklive(source.par0)`, then use a strict `Random.value < 0.5` gate to schedule event 179 with a `[360, 3600)` xun delay. When that gate is not taken, the method falls through to the ordinary non-seven event selector.

The prototype previously had no event-66 expiry handler, so the known no-candidate route did not reschedule the guest event.

## Repair

`advanceNativeGuestEvent66Expiry` now models the statically mapped scan and no-candidate tail. It requires proven `persons0` enumeration order before consuming candidate RNG. It preserves known flying-candidate `checklive` effects and records each draw. A complete scan with no selection re-enters the existing family-aware `root.guestevent` model, including the non-seven event-179 gate and selector fallback. A selected candidate stops at `event66-selected-candidate-tail-unknown`, because the post-selection relation/history tail is not fully reconstructed.

The event-62 handler also now defers an unknown normalized job result until its native job gate, after `root.checklive`, level, and source relationship checks; this preserves earlier known checklive effects.

## Evidence

- `research/evidence/native-legacy-creation-analysis.json`, SHA-256 `a26d63e1dd350d36e75b62f501d9b19f13d8ae72b6d5f342b6ebadc253f7c19b`: maps event 66 to handler `0x00B0EC30`.
- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt`, SHA-256 `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`: records the candidate gates and the no-candidate sentinel path at `0x00B11340–0x00B11360`; `0x00B12FA0` calls `root.guestevent` at `0x00B12FF4`.
- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt`, SHA-256 `04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4`: identifies `0x00B85B28` as `root.guestevent(person)` and shows the non-seven flag-30/par0 checks, strict `.5` gate, event-179 assignment, and selector fallback.
- `research/evidence/native-legacy-creation-analysis.json`, SHA-256 `a26d63e1dd350d36e75b62f501d9b19f13d8ae72b6d5f342b6ebadc253f7c19b`: records the same `root.guestevent` gates, event-179 assignment, and `[360, 3600)` delay.
- `test/game.test.mjs`: verifies the strict event-66 `.1` miss, followed by the non-seven `.25` gate and event-179 delay; also verifies that advanceSeason leaves event 66 unresolved without proven `persons0` order.

## Verification and limits

- Focused event-61/62/66 tests: **6 passed**, 477 unrelated tests filtered.
- `node --check src/game.mjs`, `node --check test/game.test.mjs`, and `git diff --check`: **PASS**.
- The native app was unavailable. Event-66 selected-candidate effects, complete candidate order beyond proven imports, UI/history parity, and controlled runtime comparison remain unresolved; replica-matrix row 4 remains partial.
