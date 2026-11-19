# Current game-model suite revalidation

Date: 2026-11-14 (Asia/Taipei)

## Result

The current `test/game.test.mjs` file passes **557/557** tests with
`node --test --test-reporter=spec test/game.test.mjs`.

Earlier matrix notes recorded an interim result of 509/526 with 17 failures in
secret-realm and guest/event routes. The current test file has 557 cases and
passes without failures. The earlier note is therefore stale as a statement
about the current tree. The available report does not enumerate those 17
individual failures, so this revalidation does not attribute their resolution
to any particular code change.

## Scope and limits

This is current local regression evidence only. No product code changed in this
revalidation. Passing prototype tests do not establish build-1.368 runtime,
visual, RNG-stream, or save/reload equivalence. Rows 7, 11, and 15 remain
`PARTIAL_MODELED`.
