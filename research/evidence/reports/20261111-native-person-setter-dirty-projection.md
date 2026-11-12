# Native person setter dirty-bit projection

Date: 2026-11-11 (Asia/Taipei)

## Native evidence

The target is the installed app bundle `com.hydrozoa.bac`, version `1.368 build 4`, whose `UnityFramework` SHA-256 is `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`. The pinned `Assembly-CSharp/person.txt` SHA-256 is `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`; `person.onchange` is the Boolean at `+0x10`.

The raw ARM64 listing shows `person.setequip` stores the selected equipment ID into `person.equip[type]` and then writes `true` to `onchange` at `0x00B3F4DC`. The same setter-side dirty store is present for `set_dan` (`0x00B4026C`), `set_legacy` (`0x00B40128`), `set_partner0` (`0x00B402E4`), and `addtag` (`0x00B3F494`, after its list append). It is also present for the directly projected fields `_live`, `_fly`, `_age`, `_agedrug`, `_agecount`, `_fu`, `_linggen`, `_job`, `_fami`, `_exp`, `_level_l`, `_pet`, `_level_s`, `_atk`, `_writenum`, `_leave`, `_feel`, `_guest`, and `_eventtime`.

`person.cday` sets `onchange=true` at `0x00B410D8` before processing its per-xun fields. The mapped `_lg_work` and `_lvupsrate` projections are cday-derived. The existing pinned equipment analysis also confirms the five-element `person.equip` array at `+0xC8` and the `setequip` index/store behavior in `native-equipment-slots-analysis.json`.

The pinned `person.setpartner(Int32)` body writes the source `partner` field, looks up the requested ID in the root persons dictionary, and returns without dirty-bit writes when the lookup fails. When the target resolves, it writes the reciprocal partner ID and sets `onchange=true` on both source and target (`0x00B4C0CC` and `0x00B4C0D0`).

## Projection change

The live-person archive projection now sets `onchange=true` when a valid, known value changes through one of the proven dirty-marking setters above, or when the proven cday caches change. It projects `_dan` directly, and projects `_legacy` / `_partner0` only when their native-knownness markers are true. A valid `tags` list is copied; only list additions infer `addtag`'s dirty side effect. Known equipment-slot changes now set the dirty bit when the source row contains a Boolean `onchange` field.

For a changed, known `partner` value, the projection now infers `setpartner` dirty behavior only when the requested nonnegative target ID resolves in the current native-person ID projection. It projects the reciprocal target field and dirty bit even when the local target relationship marker is unknown, provided a target archive row is available. If multiple changed sources point to one target and the setter order cannot be recovered, it keeps that target's partner value unresolved while retaining the known dirty-bit effect. An unresolved target still receives the confirmed source partner-field write without a dirty-bit inference; a `-1` clear does not use `setpartner`'s dirty path. Missing or malformed fields remain unprojected. The projection does not infer dirty behavior from flag/tag removal or same-value setter calls, and an absent/non-Boolean source `onchange` field is not synthesized for a live row.

## Verification

- Added a regression for live equipment-slot projection; it failed before the implementation because `onchange` remained `false` after `equip[]` changed.
- Added a regression for `_dan`, known `_legacy`, known `_partner0`, tag additions, removal-only tags, and unknown legacy/partner0 values.
- Added a regression covering the directly projected scalar setter fields and cday `_lg_work` / `_lvupsrate` cache changes. The new dirty-bit assertion failed before the scalar-setter update.
- Added a regression proving that one changed source `setpartner` projection writes the reciprocal target field and marks both rows dirty only when the target resolves; the unresolved-target branch keeps the dirty bit unchanged.
- `node --test --test-reporter=spec test/native-archive-view.test.mjs`: 57 passed, 0 failed.
- `node --check src/native-archive-view.mjs` and `node --check test/native-archive-view.test.mjs`: passed.
- `npm test`: 1053 passed, 0 failed, 0 cancelled, 0 skipped (Node v20.19.5).

This verifies prototype projection and regressions only. Generated native `.sa` load/re-save acceptance and overall original-app equivalence remain unverified; replica-matrix row 15 remains partial.
