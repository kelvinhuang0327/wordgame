# Native person `born` state and cday write repair

Date: 2026-11-14 (Asia/Taipei)

## Evidence and defects

The same-build constructor analysis pins `person.born = true` at offset `+0x134` for a newly constructed person. The mapped `person.cday/getatkmax` branch, documented in `research/evidence/person-growth-analysis.json`, copies `atkmax` into `_atk`, clears `born`, and sets `onchange` when `born` is true.

Two local paths did not preserve that state:

- Native import projected an omitted `born` field through `Boolean(undefined)`, turning it into `false` even though the missing-field deserialization result is not established.
- `advanceSeason`'s first-cday initialization copied the attack cap but did not clear `born` or set the dirty bit.

## Repair

- Imported `born` now has a certainty marker. Missing values retain a safe Boolean projection but are marked unknown; `applyNativeCdayRefresh` reports `unknown-native-born-state` and does not apply the branch's attack/dirty-bit writes when the result could differ.
- Constructor-created people mark the field as known. The verified first-cday born branch now copies the cap, clears `born`, marks the state known, and sets `onchange`.
- Archive projection does not write a born value when its provenance is explicitly unknown.

## Verification and limits

- Focused missing-born import/cday regression: PASS, 1 selected; 90 filtered.
- Focused first-cday branch regression: PASS, 1 selected; 515 filtered.
- `node --check` passed for changed modules/tests; scoped `git diff --check` passed.
- Missing-field behavior in Unity `JsonUtility` remains unverified without the original app. The repair preserves that uncertainty rather than claiming a native default. Build 1.368 reload and matrix closure remain open.
