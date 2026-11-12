# 2026-11-11 unknown-master RNG calls in expulsion and event-64 capture

## Finding

Two pinned instruction slices establish the same rule. `person.exile()` performs the master apprentice-list `IndexOf`, computes the probability, then calls `UnityEngine.Random.value` at `0x00B49C78`. Event 64's `person.leavec(-1)` calls `IndexOf` and then `Random.value` at `0x00B4942C`. Both calls occur after their duplicate-master gates and before later relationship traversal. The list contents determine whether a master penalty is applied, but do not determine whether the random draw occurs.

The prototype previously skipped the draw whenever the resolved master's apprentice list was not known. That shifted the later event, family, and guest-event draws on expulsion, and the later relationship path on event 64. Both routes now consume one valid sample at the native call site while keeping the master penalty unresolved. An invalid injected sample returns `partial-unknown-rng` at `master-relationship` and stops before later random branches.

The private `ac` cache adds another uncertainty edge. Native appends the master ID only when the sampled probability branch passes. If list membership is unknown, a later parent/family path may therefore encounter either an already-visited ID or an unvisited one. The prototype marks that ID uncertain and withholds the later relation effect instead of choosing either cache state. Focused regressions set the same person as both master and father for expulsion and event 64, confirming that neither event 125 nor event 68 is fabricated.

The focused test fixtures now mark complete relationship snapshots explicitly. The post-expulsion work-slot case no longer supplies an empty native float map, which had caused unrelated ledger hydration to replace its visible herb balance with the map's default estimate.

## Verification

- `python3 scripts/decode_native_exile_history.py`: PASS; checks 57 instruction words and 19 call targets in the hash-pinned `person.exile()` relationship/history analysis.
- `python3 scripts/decode_native_guest_departure.py`: PASS; checks 42 instruction words, 11 call targets, and one branch target in the hash-pinned event-64/`person.leavec(-1)` analysis.
- Focused expulsion tests: PASS, 16 selected cases. They cover the unknown-list draw, invalid-draw stop, known-list strict boundary, zero-denominator edge, relation traversal and deduplication, equipment/job cleanup, and save validity.
- Focused event-64 tests: PASS, 4 selected cases. They cover the unknown-list draw without an inferred penalty, known-list threshold, invalid-draw stop, and unknown relationship inputs.
- Unknown master plus repeated father ID: covered by the focused unknown-list expulsion and event-64 tests; both keep the relationship unresolved and emit no inferred alternate relation penalty.
- `node --check src/game.mjs` and `node --check test/game.test.mjs`: PASS.
- The complete Node suite was not run. The original app is absent at `/Applications/建立門派.app`, so controlled replay remains unverified.

## Boundary

This closes only the known random-call omission for a resolved master whose apprentice-list contents are unavailable on `person.exile()` and event-64 `person.leavec(-1)`. It does not infer the list index or master feel penalty, establish global Unity RNG state or complete call-order parity, or close matrix row 14. Other expulsion branches, relationship completeness, UI behavior, and original-app comparison remain open.
