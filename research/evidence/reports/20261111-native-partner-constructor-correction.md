# Native `person.partner` constructor correction

Date: 2026-11-11

## Finding

The hash-pinned ARM64 body of `person..ctor()` executes:

```text
0x00B4CC08  MOVN X8, 0x0
0x00B4CC0C  STP X8, X8, [X19 + 0x98]
```

The first instruction sets `X8` to all ones. The 16-byte pair store covers `master` at `+0x98`, `father` at `+0x9C`, `mother` at `+0xA0`, and `partner` at `+0xA4`; each Int32 field therefore receives `-1`.

The previous analyzer looked only for a store whose starting offset exactly matched a field offset. It missed `partner` because the pair store begins at `+0x98`, so it incorrectly inferred zero initialization at `+0xA4`. The corrected analyzer checks store byte ranges and pins both instruction words against the same-build UnityFramework hash.

The pinned `root.startgame()` body has no direct store to `partner` and no call to `person.setpartner`. Its mapped fresh-founder projection therefore retains `partner=-1`; `root.checklive(-1)` is false, so the fresh founder receives no living-partner cday bonus. With `lg_exp[6] = 70`, no XP-modifying trait, zero effects, and no no-money penalty, the corrected float32 first-xun rate is `0.8399999737739563` (displayed as 0.84).

## Changes

- `src/game.mjs` now applies `partnerId=-1` for fresh native constructors, accepts it in complete relationship data, and treats it as no partner during longevity-pill reconciliation.
- Sparse-load repair and native archive candidate expectations preserve `partner=-1`.
- The constructor analyzer now models the STP byte range and reports all four covered relationship IDs.
- The fresh-founder experience evidence and growth matrix now use the corrected no-partner rate.

## Focused verification

- `python3 -B scripts/analyze_native_person_constructor_defaults.py` — pass; the raw words, store coverage, and report agree.
- `node --test --test-reporter=spec --test-name-pattern='fresh games apply only|native -1 partner sentinel|native longevity pill' test/game.test.mjs` — 6 passed.
- `node --test --test-reporter=spec --test-name-pattern='sparse native load repair recreates missing people' test/native-save-import.test.mjs` — 1 passed.
- `node --test --test-reporter=spec --test-name-pattern='native archive exports a partial candidate row' test/native-archive-view.test.mjs` — 1 passed.
- JavaScript syntax checks and Python analyzer compilation — pass.

The full test suite was not run. Unexpanded helper callees could still mutate fields, and controlled original-app new-game output has not been compared. This correction does not establish overall gameplay equivalence or close all 27 matrix rows.
