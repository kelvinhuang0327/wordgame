# Native breakthrough branch and history correction

## Scope

This corrects the accepted-versus-rejected control-flow mapping for `person.lvup` and records the current prototype behavior for replica-matrix row 3, “Growth and breakthrough.” Row 3 remains `PARTIAL_MODELED`.

## Pinned control flow

- The probability roll is sampled at `0x00B42344` and compared with `_lvupsrate` at `0x00B4235C`. An accepted roll continues through the success prefix; `0x00B423C8` branches directly to `0x00B437BC`.
- A rejected roll branches to `0x00B43728`, then reaches the second `Random.value` at `0x00B43768` before the `_lvupdrate` death comparison at `0x00B4380C`.
- Therefore, the accepted high-realm path does not consume that rejection-only sample and skips the ordinary death comparison. The prior high-realm analysis incorrectly assigned the `0x00B43768` sample to the accepted path.
- The pinned personal-history schema records native level, stage, and year for events 21 (failed breakthrough) and 22 (successful breakthrough).

## Prototype behavior

`attemptBreakthrough` now applies the death-rate draw only after a rejected native rate roll. An accepted native roll does not require a failure-only death-rate input or consume the extra rejection-path sample. The successful ordinary path appends event 22 only when the native level/stage projection and year are known; otherwise it withholds the record rather than serializing stale payload. The modeled failure tail appends event 21 when its native inputs are known. The tag-12 survival path preserves the mapped event ordering.

## Focused verification

- Game regressions: 10 passed, 0 failed; 444 unrelated tests skipped by the name filter.
- Personal-history adapter regression: 1 passed, 0 failed; 62 unrelated tests skipped by the name filter.
- The full test suite was not run for this correction.

## Remaining gaps

Controlled original-app input/output replay, complete Unity RNG state/call-order parity, full ordered death/history/relationship/combat side effects, and `.sa` reload acceptance remain unverified. Focused prototype tests do not establish original-app behavioral equivalence.
