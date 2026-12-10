# Native live-person Boolean validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

Cpp2IL declares `person.nomoney` (`+0x69`), `person._onstar` (`+0x6A`), `person.born` (`+0x134`), `_live`, `ispet`, `_guest`, `_fly`, `_leave`, and `onevent` as Boolean fields. The importer converted them with JavaScript `Boolean(...)`; the eligibility flags had knownness markers, but several runtime paths read the normalized Boolean directly. Malformed values such as the string `"false"` or integer `2` could therefore become a decisive local `true`.

## Repair

The live-person import validator now accepts only Boolean values or exact numeric `0`/`1` for these fields when present. This matches the supported Boolean representations already used by the importer and prevents other truthy values from silently changing life-state, event eligibility, economy, birth, or cultivation projections. Missing fields retain the existing fallback/unknownness behavior.

## Verification and limits

- Before the repair, a focused regression failed because `nomoney = "false"` did not throw.
- The regression rejects both `"false"` and `2` for all nine fields, and confirms exact numeric `0`/`1` remain supported for the checklive flags.
- Focused checklive-flag, missing-flag, and numeric-field regressions: PASS (6 selected, 0 failed).
- `node --check` and scoped `git diff --check`: PASS.
- This covers local input validation only. Original build 1.368 save import/reload remains unavailable, so broader native compatibility is still unverified.
