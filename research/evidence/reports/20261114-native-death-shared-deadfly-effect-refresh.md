# Death path shared deadfly effect refresh

Date: 2026-11-14 (Asia/Taipei)

## Finding

The pinned build 1.368 `person.dead` path sets the person non-live, returns early for guests, then calls `person.deadfly` before processing relationship effects (`research/evidence/native-person-death-analysis.json`). The prototype already had a shared local deadfly bundle for the direct high-realm path; that bundle also refreshes the deceased person's equipment and legacy effect vectors after clearing equipment. The ordinary death handler duplicated gear, inheritance, and job cleanup but skipped that refresh.

`applyNativePersonDeadMethod` now calls the shared deadfly bundle before relationship processing. Its result reports an incomplete effect refresh as partial instead of marking all death side effects complete. The equipment heir selector also uses the status-aware `root.checklive` model: when an apprentice's lifecycle flag is unknown, it preserves gear ownership as unknown and does not choose a later apprentice or write event 19/20.

Legacy inheritance now respects explicit unknown `_legacy` markers on the deceased person and candidates. An unresolved earlier candidate or `root.checklive`/condition gate stops the ordered scan so a later apprentice is not incorrectly selected as the heir.

The death relationship walk now uses the status-aware `root.checklive` result for apprentice and child branches. It preserves effects already applied to earlier relatives, records the first unknown eligibility field, and stops before later relatives or their RNG draws.

## Verification

- Focused `test/game.test.mjs` selection: 11 passed, 0 failed, 563 skipped. It covers ordinary breakthrough death and effect refresh, unknown equipment-heir eligibility, unknown legacy sentinels/earlier candidates, unknown relationship eligibility with a preserved partner prefix, known inheritance/no-heir paths, high-realm deadfly, and combat death.
- `node --check src/game.mjs && node --check test/game.test.mjs`: PASS.
- `git diff --check`: PASS.
- Full suite and original-app replay were not run; the original app is unavailable.

## Remaining gap

These changes align the prototype's two callers of its mapped deadfly effects and stop ordered heir/relationship processing at unresolved source, candidate, checklive, or condition inputs. They do not establish complete `person.deadfly` output, relationship/RNG parity, saved `.sa` acceptance, or overall growth-and-breakthrough equivalence. Matrix row 3 remains `PARTIAL_MODELED`.
