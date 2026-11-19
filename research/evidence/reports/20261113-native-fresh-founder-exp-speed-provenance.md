# Fresh founder experience-rate provenance

## Finding

After the first processed xun, a fresh `root.startgame` founder had the statically derived no-partner rate `0.8399999737739563`, but `nativeExpSpeedProjectionKnown` became false. The formula output was exact for this founder; the provenance helper incorrectly required `nativeImportedRecord`, which fresh-game construction does not have. The overview consequently labeled the value as an estimate.

## Static basis

- `research/evidence/native-experience-growth-analysis.json` maps `person.cday` to `_expspeed` and pins the float32 formula. It records the fresh founder inputs and expected first-xun rate of 0.84.
- `research/evidence/native-starting-roster-analysis.json` and `research/evidence/native-person-constructor-defaults-analysis.json` establish founder ID 0, linggen 6, constructor defaults, partner sentinel, zero effect vectors, and the fresh root maps.
- SHA-256: Cpp2IL `person.txt` `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`; `native-experience-growth-analysis.json` `c739acc6099815697f09c99ca02dfd4ddc69f76f7129bad45af3c255ef9229cb`; `native-starting-roster-analysis.json` `2b824a95dd8527e6ae4dee00b03c1bc928be4799545fecc8acba96e6bcca2eac`; `native-person-constructor-defaults-analysis.json` `c506bb32bd30bf83831d846f7bee8a4fd5f9639e237d068d3930a7a2997dfda4`.

## Change

The fresh native founder receives the internal provenance marker `native-root-startgame-founder`. The exactness gate accepts that source only for person ID 0 with both fresh native maps present; all current formula-input knownness gates still apply. Imported records continue through their existing source-row checks. Generated/demo people and incomplete inputs remain estimated or unknown.

## Verification

- Focused `test/game.test.mjs` selection for first-xun fresh-founder rate, mapped rate arithmetic, and unresolved partner gates — pass (3 selected, 499 skipped).
- Focused `test/native-save-import.test.mjs` selection for sparse creator provenance and missing/malformed `_expspeed` imports — pass (2 selected, 69 skipped).
- Focused `test/ui.test.mjs` overview-rate disclosure regression — pass (1 selected, 133 skipped).
- `node --check src/game.mjs` and `node --check test/game.test.mjs` — pass.
- `git diff --check` — pass.

## Remaining gap

This proves the local marker follows the pinned source and formula; the native build 1.368 app was not available for controlled output comparison. Other creator routes, incomplete imported inputs, and full gameplay/RNG parity remain open. Matrix row 3 remains `PARTIAL_MODELED`.
