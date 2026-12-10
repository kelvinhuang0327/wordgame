# 2026-11-14 native par0 checklive knownness

## Finding

The pinned `person.adday` call path in `research/evidence/native-defense-incident-callpaths.txt` calls `root.checklive(par0)` before looking up the paired person and calling `fallin` in both directions. The prototype previously used boolean-only `nativeCheckLive`, so an unknown lifecycle field looked like a known false result and returned `0` without reporting that the reciprocal relationship route was unresolved.

## Repair

`processNativePar0RelationshipsForDisciple` now requires a known source `par0` field and uses `nativeCheckLiveWithKnownPrefix` for its candidate. Known ineligibility still returns `0`; an unknown source relationship field or candidate lifecycle field returns an `unknown-inputs` result before any `fallin` effects. Unresolved `fallin` results include the known draw prefix and mark the remaining RNG order unknown.

`advanceSeason` now invokes this helper at the recovered adday position `0x00B0F120`, after the earlier equipment-soul block and before event 59 at `0x00B0F460`. Known friendship additions are returned in `nativeAddayPar0RelationshipUpdates`. If a consumed field or RNG result is unknown, the season records `nativeAddayPar0RelationshipUnknowns` and stops the shared adday stream before the later event-59 and recruitment routes.

## Verification and limits

- Focused command: `node --test --test-reporter=spec --test-name-pattern='native par0 processing|native fallin|advanceSeason stops the adday tail when par0' test/game.test.mjs` — 8 passed, 0 failed, 577 unrelated tests skipped.
- Regressions confirm unknown source `par0` and unknown candidate guest fields remain unresolved, preserve both friend lists, and do not fabricate a no-partner result. The seasonal test confirms an unknown candidate checklive stops the shared RNG before the next roster entry.
- `node --check src/game.mjs`, `node --check test/game.test.mjs`, and `git diff --check` passed.
- This wires the statically mapped par0 pair path into the local season model, but does not establish complete social-event reachability, native dictionary ordering, full Unity RNG parity, original-app behavior, or overall row-13 acceptance. Replica-matrix row 13 remains `PARTIAL_MODELED`.
