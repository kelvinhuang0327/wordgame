# Native flag addition dirty-bit projection

Date: 2026-11-11 (Asia/Taipei)

## Native evidence

The pinned `person.cs` declares `flags` as `List<Int32>` at `+0xE0` and `onchange` as `Boolean` at `+0x10`. In the matching `person.txt`, `person.addflag(Int32)` calls `List<Int32>.Add` at `0x00B401D0`, then stores `true` to `[X19 + 0x10]` at `0x00B401D8`.

The same `person.txt` shows `person.set_live(Boolean)` storing `_live` at `+0x60` and then storing `true` to `onchange` at `+0x10` (`0x00B3F108` and `0x00B3F110`). The corresponding method and source hashes are recorded in `native-person-death-analysis.json`.

This proves the dirty-bit side effect for additions through `addflag`. It does not prove that every direct flag-removal path marks the person dirty.

## Projection change

`projectNativePersonScalars` now detects multiset additions to a validated imported `flags` list and includes those additions in the native setter dirty-bit projection. It also marks `onchange=true` when a known Boolean `_live` value changes, matching `person.set_live` for live-state changes. It still projects a known changed flag list while leaving `onchange` unchanged for removal-only changes, whose native dirty behavior is not established. Malformed or unknown lists remain unprojected.

## Verification

- Added regressions that failed before their respective implementation: flag addition and `_live` revival both projected `onchange=false` instead of native `true`. Removal-only flags remain a separate boundary case.
- Focused regressions: `node --test --test-reporter=spec --test-name-pattern='native (flag (changes set the live person dirty bit|removal alone does not infer)|live-state changes set the live-person dirty bit)' test/native-archive-view.test.mjs` — 3 passed, 0 failed.
- Syntax checks passed for `src/native-archive-view.mjs` and `test/native-archive-view.test.mjs`.
- Current full suite: `npm test` — 1050 passed, 0 failed, 0 cancelled, 0 skipped (Node v20.19.5).
- Original-app `.sa` import/re-save acceptance and whole-game parity remain unverified; row 15 remains partial.
