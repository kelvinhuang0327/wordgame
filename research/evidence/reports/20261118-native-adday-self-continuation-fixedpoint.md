# Native `person.adday` self-candidate fixed-point continuation

## Finding

The local ARM64 `UnityFramework` matches the recorded build 1.368.4 SHA-256
`4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`. Its
`__TEXT` segment has VM address zero, and the `il2cpp` section's file offset
matches its VM address, so instruction address `0x00B1625C` is also file offset
`0x00B1625C`. The raw word there is `0x1E42FD01`.

Clang's ARM64 assembler emitted that same word for `scvtf d1, w8, #1`, and
`otool` decoded it as `scvtf d1, w8, #0x1`. This fixed-point conversion scales
the signed 32-bit integer by one half. At `0x00B13AA8–0x00B13AB0`, the method
loads `0xE10` (3600) and stores it to `[sp + 0x0C]`. All five direct branches
into `0x00B16244` occur later in this method, and the method has no other write
to that stack slot.

Consequently, each of the first two probability gates computes
`1 / (int32(level_l * 3600 + 3600) / 2)`, preserving the native 32-bit MADD
wrap and signed conversion. A miss at `0x00B16270` reaches the next
`Random.value` at `0x00B163D4`; a miss at `0x00B163F8` reaches the next value at
`0x00B166E0`. The third and fourth gates compare float32 `Random.value` with
the float32 constant `0x3991A2B4` (`1/3600`); their miss branches reach
`0x00B178C8` and `0x00B17A44`, respectively. The fifth gate at
`0x00B17A48` compares against float32 `0x363A69DC` (`1/360000`), then misses
to `0x00B181F0`.

The self-candidate model now resolves these five gates when `nativeLevelL` is
known. It records each sample, threshold and branch destination, then stops at
the first hit's continuation or at `0x00B181F0` after five misses. If
`nativeLevelL` is absent, invalid, or explicitly marked unknown, it still
consumes the first native random sample, then stops before comparing the
unresolved divisor. No later adday effects are inferred.

## Evidence

- `.research-cache/unityframework-analysis-input` SHA-256:
  `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`.
- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt` SHA-256:
  `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`.
- `person.txt` lines at `0x00B13AA8–0x00B13AB8` pin the stack-local store and
  first denominator; `0x00B14128`, `0x00B14138`, `0x00B1429C`, `0x00B1618C`,
  and `0x00B16194` are the five direct branches into `0x00B16244`.
- `person.txt` at `0x00B16244–0x00B16270` and
  `0x00B163CC–0x00B163F8` shows the repeated level-scaled gates;
  `0x00B166DC–0x00B166F8`, `0x00B178C8–0x00B178E0`, and
  `0x00B17A44–0x00B17A5C` show the three subsequent float32 gates and miss
  destinations.
- The binary's `0x1E42FD01` word matches Clang's encoding of
  `scvtf d1, w8, #1`; `otool` decodes that assembled instruction as
  `scvtf d1, w8, #0x1`.

## Verification and limits

- The focused self-candidate regression covers unknown level, a level-0 first
  gate hit (`1/1800`), and five level-1 misses (two level-scaled `1/3600`
  gates, two float32 `1/3600` gates, and one float32 `1/360000` gate).
- `node --check src/game.mjs`, `node --check test/game.test.mjs`, and scoped
  `git diff --check` pass.
- The full suite and controlled original-app replay were not run. Gate-hit
  continuation effects, behavior after `0x00B181F0`, other `person.adday`
  routes, whole-tick Unity RNG parity, and original-app equivalence remain
  unresolved. Row 13 and the 27-row objective remain partial.
