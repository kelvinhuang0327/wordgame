# Native experience disclosure across adday early returns

Date: 2026-11-12 (Asia/Taipei)

## Finding

`root.ctoday` runs each eligible person's `cday` before that person's `adday`. If cday experience inputs are incomplete in a native-map save, the xun result must preserve the existing `exp` and report that person's unresolved native rate even when a later adday route returns early. The xun result previously recorded the unknown only at the end of adday, so early-return routes could hide it.

The same early return had also suppressed the approximate progression for a local-only prototype game. A follow-up moved experience and the per-person adday core before later event routes, so those later returns no longer suppress either the native unknown disclosure or the local-only estimate. The local estimate remains separate from imported native saves and never fills an unknown native value.

## Change

- Record an unknown native experience rate at cday time, deduplicated by person ID, before later adday branches can return.
- Keep imported native `exp` unchanged when the rate is unknown.
- In the follow-up, apply the local-only estimate before later adday event paths can return early; do not use it for native-map saves.
- Retain the existing user-facing xun disclosure for native records with unknown experience inputs.

## Verification

- Three focused game cases passed: unknown native experience plus the two event-18 inheritance/save-compatibility regressions.
- Two selected UI cases passed: native unknown-experience disclosure and shared-RNG stop notice.
- Event81, auto-recruitment, and fallback suites: 43/43 passed after the shared-RNG boundary update.
- `node --check` passed for the changed source and test files. The full UI suite was not rerun for this increment.
- The broader `test/game.test.mjs` run passed 406/456 cases and failed 50 across event 59, lvup, death/recovery, longevity, combat, relationship, and guest-event cases. This checkout has no clean pre-change baseline to determine whether those failures predate the current changes; they remain unresolved, and the full game suite is not green.
- The follow-up also moves automatic breakthrough, annual age progression, and low-force recovery before later adday routes; see `20261112-native-adday-core-before-events.md`.
- Controlled original-app replay remains unverified. Replica-matrix rows 3 and 6 remain `PARTIAL_MODELED`.

## Current source hashes

- `src/game.mjs`: `e51e38413af9136fc3a672a150ee29bf93101bb7d09a2df9738e0f8c6ce064f7`
- `src/main.mjs`: `d51ca703b84911fc458490a0b66ca9b6aad5b93a14ed24149501e718aacaf0ac`
- `test/game.test.mjs`: `8943b62412248d7108dec90f3f2a921d8566ce5256a24de1f256ee0402e502f6`
- `test/ui.test.mjs`: `b208aeada565ab097d74f15a5a37ea02c04c653a9a7a1a4de508147cbe02a9aa`
- `test/native-event81-producer.test.mjs`: `b33c6a85baafab7c38a92d5a41f93939a4e6b4e1fce7d35b94e4fdc4a113dba4`
- `test/native-autorecruitment.test.mjs`: `58e3a0cedc5b61d5b17164844c910d058e0886af410f64d61eceb191b59ab3d0`
- `test/native-adday-fallback.test.mjs`: `e8b28d0292dae3c520398cd705af7b008bc166f092c5787b9253ac5a90f8f358`
