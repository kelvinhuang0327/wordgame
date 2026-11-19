# Native lifecycle flag known-prefix handling

Date: 2026-11-14 (Asia/Taipei)

## Finding

Build 1.368 declares `_live`, `ispet`, `_guest`, `_fly`, `_leave`, and `onevent` as Boolean fields. The importer preserves missing-field uncertainty in knownness markers while keeping Boolean-shaped local projections. The checklive prefix previously inspected only those projections, so a missing `_fly` default of `false` could be treated as an observed value. The lifecycle route also read the immutable imported snapshot after runtime state changes, which could leave its decision stale.

## Repair

- The importer now stores independent knownness for pet, guest, flying, and leave flags alongside the existing live/onevent markers; a missing field no longer contaminates known neighboring flags.
- `nativePersonLifecycleFlag` uses source presence/type to establish knownness and reads the current projected value after a mapped state transition. Mapped lifecycle setters promote the flag they write and restore aggregate overview knownness only when all required inputs are known.
- `nativeCheckLiveWithKnownPrefix` evaluates native fields in order and returns an explicit unknown result at the first missing field. A known flying flag still applies the native live-clear side effect before later fields are read.
- Boolean-only `nativeCheckLive` and `nativeCheckLiveWithOnevent` consumers fail closed when the required source flag is unknown; they do not apply an unsupported flying/death side effect.
- The annual patrol/deadfly regression fixture now advances to its year boundary, so its unknown-apprentice case actually executes the behavior it asserts.

## Verification and limits

- A six-case event-62 regression removes each lifecycle input in turn and verifies the matching unknown field, zero RNG draws, and no live-state mutation.
- Focused checklive, cday, deadfly, and snapshot-refresh regressions: PASS (12 selected, 0 failed).
- Native importer Boolean/missing-field regressions: PASS (4 selected, 0 failed).
- Source syntax and scoped `git diff --check` pass.
- This closes the local missing-input handling gap only. It does not establish original-App runtime parity; matrix rows 3, 11, and 15 remain partial.
