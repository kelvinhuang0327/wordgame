# Native event 57 expiry: generic root.guestevent follow-up

Date: 2026-11-12 (Asia/Taipei)

## Finding

The hash-pinned event-57 expiry path resolves the current person by ID and calls `root.guestevent` at `0x00B85B28` through the shared tail. The prior prototype treated every known non-seven family as a no-op. That omitted the non-seven branch in `root.guestevent`: it checks `flags.Contains(30)` and `root.checklive(person.par0)`, schedules event 179 on strict `Random.value < 0.5` with a `[360, 3600)` delay, and otherwise falls through to the ordinary non-seven selector.

## Repair

`advanceNativeGuestEvent57Expiry` now re-enters the same family-aware scheduler used by the other `root.guestevent` call paths. Family seven uses its dedicated selector. Non-seven families use the flag-30/par0 event-179 gate or the selector fallback; unknown required inputs remain unresolved.

The event-66 no-candidate tail was corrected in the same increment to use this full scheduler too. Its focused regression covers the non-seven event-179 gate and delay. The event-57 regression covers the non-seven selector fallback after the event-179 eligibility check is known to fail; the existing event-57 family-seven regression remains in place.

## Evidence

- `research/evidence/native-guest-event57-expiry-disassembly.txt`, SHA-256 `00cdca59998fcb946d21cfeaa73b73491110b61e29edd73dd84004eef7dde290`: event 57 branches to the shared expiry tail, which resolves the person ID and calls `root.guestevent`.
- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt`, SHA-256 `04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4`: `root.guestevent` family split, non-seven flag-30/par0 checks, strict `.5` gate, event-179 timer, and selector fallback.
- `research/evidence/native-legacy-creation-analysis.json`, SHA-256 `a26d63e1dd350d36e75b62f501d9b19f13d8ae72b6d5f342b6ebadc253f7c19b`: structured anchors and thresholds for the same method.

## Verification and limits

- Focused event-57/61/62/66 game tests: **8 passed**, 475 unrelated tests filtered from `test/game.test.mjs`.
- `node --check src/game.mjs`, `node --check test/game.test.mjs`, `git diff --check`, and 27-row matrix parsing: **PASS**.
- The native app is unavailable. Unity global RNG parity, controlled original-app behavior, exact rendered output, and full gameplay equivalence remain unverified; replica-matrix row 24 remains `PARTIAL_MODELED`.
