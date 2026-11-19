# Native live-person Int32 field validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

The installed Cpp2IL `person` class declares `_agedrug` (`+0x70`), `_job` (`+0x90`), `_fami` (`+0x94`), `_sex` (`+0x64`), `type1` (`+0x58`), `_atk` (`+0xEC`), `atkmax` (`+0x11C`), `_dan` (`+0x130`), `_feel` (`+0x138`), `_eventtime` (`+0x15C`), and `eventnum` (`+0x160`) as `System.Int32`. The native importer previously used integer-only checks for `_job`/`_sex`, finite-number checks for several other scalar fields, and the local save validator accepted any integer for projected `nativeJob`. Those paths accepted values that cannot be represented or mapped by the source fields.

## Repair

The native live-person import boundary now requires all eleven listed fields to be valid signed Int32 values; `type1` must also fall in its supported 0–8 selector range. This rejects fractional `_atk`, `_feel`, `_agedrug`, `_fami`, and `type1` values rather than silently projecting a fallback. The local save validator applies the signed Int32 bound to projected `nativeJob`, which carries source `_job`. Malformed `_age` and `_agecount` handling remains governed by their existing explicit unknown-state paths. The 0–8 `type1` bound is pinned in the recovered event-119 route, which draws `Range(0, 8.99)` and dispatches corresponding localized `stype70`–`stype78` values.

## Verification and limits

- Before the repairs, focused regressions showed `_job = 0x80000000`, `_atk = 0x80000000`, `_agedrug = 0x80000000`, unsupported `type1 = -1`, and projected `nativeJob = 0x80000000` were accepted or normalized to a fallback.
- After the repairs, `node --test test/native-save-import.test.mjs` passed 75/75; the focused projected-`nativeJob` save-boundary regression passed.
- Type-range evidence: `research/evidence/native-event119-branch-analysis.json`.
- Source syntax and scoped `git diff --check` passed.
- This validates malformed-value rejection at the local importer boundary. Build 1.368 native save import/reload remains unavailable, so broader compatibility remains unverified.
