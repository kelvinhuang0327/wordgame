# Unity RNG fallback seed transform

Date: 2026-11-14 (Asia/Taipei)

## Finding

The installed UnityFramework is pinned by SHA-256 `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`. Its fallback seed path was previously known to call helper `0x0059E540`, but the helper and final input layout had not been identified.

## Static reconstruction

- `0x0059E540` is the Unity SpookyHash V2 `Hash128` path. The shipped instructions route inputs shorter than 192 bytes to `0x0059E200`; the long path processes 96-byte blocks and uses `0xDEADBEEFDEADBEEF`. These instruction anchors are checked by `scripts/analyze_native_unity_rng_initialization.py` against the pinned binary. The classification is consistent with [Unity's SpookyHash reference](https://github.com/Unity-Technologies/UnityCsReference/blob/master/Runtime/Export/Hashing/SpookyHash.cs) and [Bob Jenkins's SpookyHash V2 description](https://burtleburtle.net/bob/hash/spooky.html).
- Two C-string inputs are independently hashed with both 64-bit seed words set to zero. Their 128-bit outputs are each folded to one 64-bit value by helper `0x00213628`, which XORs the two words.
- The final zero-seeded `Hash128` input is 48 bytes, in order: the `0x00208174` time result; `0x00812510` clock result; first folded string hash; sign-extended `OSAtomicAdd32Barrier` result; sign-extended `getpid` result; second folded string hash.
- The final 16 bytes are copied into the RNG bootstrap state at `0x0017AE00` as four little-endian `uint32` words.

## Verification and limits

- `python3 -B scripts/analyze_native_unity_rng_initialization.py`: PASS. It checked the full UnityFramework SHA-256, fallback call targets, SpookyHash path boundary and block stride, string and counter global slots, zero seed initialization, 48-byte final length, and 16-byte state write. Canonical report SHA-256: `bcedd8301f72b10342f59c4e68cfa246a1db8d0539ab1c8b0e791a68e74b84f3`.
- Assembly spellings were independently inspected with Apple `otool`. REA accepted the target in Ghidra 12.1.4, but both function analysis and procedure-info requests exceeded the Codex client 300-second deadline and yielded no Ghidra Evidence; no Ghidra output supports this finding.
- This maps the deterministic transform, not the concrete seed. The two runtime string values, time and clock values, atomic counter, PID, and whether the fallback executes are unobserved. No native app was launched, no user save was read, and the prototype RNG was not changed. Row 1 remains incomplete for process seed and global draw-stream parity.
