# Native person rate projection scope

## Finding

The hash-pinned constructor analysis establishes `_lvupsrate = 100.0` at offset `0x110` and `_lvupdrate = 0.0` at offset `0x114`. Its detailed no-writer scan for `_lvupdrate` is explicitly scoped to the sparse-load repair route before `person.cday()`. The analysis also warns that constructor defaults do not establish final fields after every creator route's downstream helpers.

## Repair

Do not mark both rate defaults known in the shared constructor projection. The sparse-load repair route already sets both knownness markers for its mapped `root.creatperson(3,1)` state. The mapped `person.adday` event-91 writer and `person.cday` high-realm forced-level-up writer each store `_lvupsrate = 100`; the local model now sets `nativeLvupsrateKnown = true` at those exact branches. The normal cday refresh continues to derive the rate and update its marker from input completeness.

The shared constructor keeps the value defaults for local state, but does not claim archive-projection certainty for every route. This preserves the known write paths and leaves unexpanded creator/helper mutations unresolved.

## Evidence

- `research/evidence/native-person-constructor-defaults-analysis.json`: pins constructor `_lvupsrate = 100.0`, `_lvupdrate = 0.0`, and scopes the latter's helper-access scan to sparse repair.
- `research/evidence/native-person-adday-second-lvup-analysis.json`: pins the event-91 `_lvupsrate` store at `0x00B217B8`.
- `research/evidence/native-cday-high-realm-lvup-analysis.json`: pins the cday forced-level-up rate store at `0x00B42148`.
- `src/game.mjs`: route-specific knownness is now set at the event-91 and cday special writes; ordinary cday refresh updates it from the mapped calculation.
- `src/native-archive-view.mjs`: the writer emits `_lvupsrate` and `_lvupdrate` only when their route-specific knownness markers are true.

## Remaining limits

This is a static projection correction. Other creator/helper final rates, Unity RNG parity, controlled build 1.368 save acceptance, and original-app behavior remain unresolved.
