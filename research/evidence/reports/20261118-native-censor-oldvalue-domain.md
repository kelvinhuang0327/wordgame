# Row 17: Native Censor Search-Term Domain

## Finding

The pinned `root.censor(System.String)` path calls
`System.String.Replace(oldValue, newValue)` with entries from its fixed native
term list. The `String.Replace` body checks `oldValue` for null and branches on
its length: the zero-length path at `0x00E02A80` reaches the
`ArgumentException` construction path at `0x00E02D28`.

The reconstructed native list contains 326 string values and 303 unique
values. Every value is a non-empty string, so the empty-`oldValue` exception
path cannot occur through this pinned list. The replaced string returned by
`String.Replace` is still discarded by `root.censor`; normal output remains
the original input.

## Change and verification

Added a regression assertion to `test/native-censor.test.mjs` that every
recovered term is a non-empty string, alongside the existing count,
uniqueness, replacement-token, and no-op return assertions.

- `node --test --test-reporter=spec test/native-censor.test.mjs` — **3 passed, 0 failed**.
- `node --check test/native-censor.test.mjs` — passed.
- `git diff --check -- test/native-censor.test.mjs` — passed.

This closes only the empty-`oldValue` helper exception for the pinned term
list. It does not establish behavior for other callers, null receiver inputs,
original-app rendering, or overall Row 17 equivalence; Row 17 remains
`PARTIAL_MODELED`.
