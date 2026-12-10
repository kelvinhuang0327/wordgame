# Native import age knownness

## Change

Native save import now sets `nativeAgeKnown` only when the source `_age` is a nonnegative Int32. The local `age` field retains its existing display-safe clamp, so a source `_age: -1` imports as `age: 0` with `nativeAgeKnown: false` rather than becoming a known zero-year-old person.

Age-gated consumers use `getNativeKnownAge`; the malformed source age therefore remains unresolved for age-based recovery. The importer does not mutate the decoded archive row.

The same import path now sets `nativeAgeCounterKnown` only for a nonnegative Int32 `_agecount`. A malformed counter may keep the local fallback value 36 for schema compatibility, but `advanceNativeAgeForXun` will not decrement it or use it to increment age.

## Verification

- `node --test --test-name-pattern='native import (keeps a clamped negative age explicitly unknown|does not advance a malformed age counter through its local default)' test/native-save-import.test.mjs`: 2 passed, 69 skipped by name filter.
- The regressions confirm the negative-age display value remains 0, the known-age accessor and age-gated recovery return `null`, the source `_age` remains -1, and valid ages/counters remain marked known.
- For a fractional `_agecount`, the local 36-tick fallback remains unchanged across a tick, the imported age does not advance, and the decoded source row remains unchanged.
- The same counter marker survives the prototype's `saveGame`/`loadSavedGame` round-trip and continues to block age progression afterward.
- Existing age/recovery engine regressions: 3 passed, 500 skipped by name filter.
- JavaScript syntax checks and `git diff --check` passed.

## Remaining gap

This verifies local import and age-counter/recovery gates only. It does not establish how build 1.368 handles malformed `_age` or `_agecount` values, nor controlled original-app age progression, recovery, display, or save/reload parity. Row 6 remains `PARTIAL_MODELED`.
