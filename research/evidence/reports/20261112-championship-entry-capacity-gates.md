# Championship entry capacity gates

Date: 2026-11-12 (Asia/Taipei)

## Finding

Hash-pinned `root.showcrect00()` has two layers of entry state:

- The entry is visible when `waimen >= 3` and `championtime <= 1`. Otherwise the native button is hidden and countdown text is shown.
- When visible, `freeequip >= 1` and `allneimen > neimen` set `UnityEngine.UI.Selectable.interactable` on the challenge button. Failing either condition leaves the entry visible but disables the button; countdown text stays hidden.
- Hash-pinned `root.ctoday()` recounts `freeequip` over `dns.equips[0..4]`, adding one for each item with `mar == false` (field offset `+0x40`). The counter does not filter by owner. Prize selection later uses its own owner `-1` and undamaged filters, so the counter does not guarantee that the selector has an eligible item.

The compiled help text also describes the outer-disciple, inner-vacancy, and prize conditions. This increment follows the compiled entry branches (`waimen >= 3`, `allneimen > neimen`).

## Changes

- `getNativeChallengeGateStatus()` reports entry visibility separately from interactability and includes the native free-equipment and inner-capacity conditions.
- Home and battle pages keep a visible but disabled entry when the native interactability conditions fail. Challenge acceptance rechecks all gates and preserves the cooldown when rejected.
- Complete native equipment imports now mark their five-category collection and per-item `mar` knownness. The xun update recalculates `ints.freeequip` only for complete collections; an unknown `mar` or incomplete collection preserves the saved counter.
- The hash-pinned analyzer verifies the `freeequip`, `allneimen`, and `neimen` branches, `Selectable.set_interactable`, the five-category recount, and the `equip.mar` field offset.

## Verification

- `python3 -B scripts/analyze_native_championtime_controls.py`: PASS.
- `node --check` for changed source and test files: PASS.
- Focused engine, importer, home/battle UI, and pinned-evidence checks: 6 passed, 0 failed.
- No controlled original-app input/output comparison was performed.

## Remaining championship gaps

Original-app timing/parity of the `freeequip` recount around same-xun equipment mutations and save/reload, Unity visual layout and scroll/input order, complete candidate fields and RNG parity, full `setjobbts` enumeration, post-decision roster state, prize transfer timing, tournament schedule/outcome, and original-app runtime comparison remain open. The native row callback's equipment-ID mapping is now pinned separately. Row 18 remains `PARTIAL_MODELED`.
