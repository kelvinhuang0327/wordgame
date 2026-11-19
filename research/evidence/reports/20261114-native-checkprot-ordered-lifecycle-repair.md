# 2026-11-14 checkprot and event-63 ordered lifecycle repair

## Finding

The pinned `root.checkprot` type-1 evidence shows an ordered `dns.persons` dictionary enumeration. At `0x00BD54DC` the native loop calls `MoveNext`; for each current pair it extracts the person value and dictionary key, calls `root.checklive(key)` at `0x00BD5660`, gates `_job` to `-1` or `1`, and immediately applies the attack reduction. A zero attack then enters the live reset, event-2 history, and `person.dead(-1)` path before the loop advances.

The previous prototype first scanned the full roster through the boolean-only `nativeCheckLive` helper, treating an unknown lifecycle field like a rejected candidate, then applied all injuries afterward. That could silently pass an unknown person and process later members. It also evaluated checklive before verifying that the native float snapshot required for the damage fraction was available.

## Repair

`applyNativeCheckprotPatrolInjuries` now verifies the native float snapshot before inspecting roster lifecycle state, then walks the roster in order with `nativeCheckLiveWithKnownPrefix`. It applies each known eligible person's injury and death effects at that point. An unknown lifecycle or non-integer native job stops the simulated traversal and returns an explicit partial result with the unresolved person/field and the already-known prefix effects. The result lists only eligible people whose gates were resolved.

The same event-63 call path selects only `friends[0]`, then requires `root.checklive` to succeed and the candidate's native job not to equal 1 before making the two attack-range draws. `resolveNativeGuestPartnerEvent` now reports an unknown selected-candidate lifecycle or job gate instead of treating it as a known miss. `advanceSeason` marks the shared adday RNG order unknown after any unresolved event-63 expiry, since the uncertain gate determines whether the attack draws occur.

When the type-1 patrol pass itself is unresolved, a possible zero-attack `person.dead(-1)` may have consumed relationship RNG before event 64 resumes. The capture's known live/leave/partner fields, event-64 history, gear ownership, and job cleanup are retained; event-71 scheduling and capture relationship effects are left unresolved, and the caller stops later adday RNG reuse.

## Evidence and verification

- Static authority: `research/evidence/native-checkprot-analysis.json` and `research/evidence/native-checkprot-type1-disassembly.txt`; `python3 scripts/decode_native_checkprot.py` passed and verified the type-1 formula and roster/job gates.
- Focused command: `node --test --test-reporter=spec --test-name-pattern='event 63|event 64 preserves capture|type-1 checkprot|type-0 checkprot|root.adday type-0 gate|native par0 processing|native fallin' test/game.test.mjs` — 22 passed, 0 failed, 561 unrelated tests skipped. These checks preserve deterministic capture effects while withholding leave-event and relationship RNG after an unknown patrol-death prefix.
- `node --check src/game.mjs`, `node --check test/game.test.mjs`, and `git diff --check -- src/game.mjs test/game.test.mjs` passed.

## Remaining limits

This fixes local knownness and ordered-effect boundaries only. Native dictionary enumeration order versus the prototype roster order, remaining `person.dead(-1)` effects, full seasonal RNG parity, and controlled original-app output are not established. Replica-matrix row 11 remains `PARTIAL_MODELED`; the full suite was not run.
