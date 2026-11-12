# Current-tree regression follow-up

Date: 2026-11-05

## Bounded fixes verified

- Native-created people whose constructor-zero attack fields are still `attack = 0` and `maxAttack = 0` are marked as not yet combat-stat initialized. This lets a valid newly created person remain save-valid until the first `cday` initializes the cap.
- Loading a save seeds event 178 only when no native sect-history rows exist. Existing native history is preserved across reload instead of being replaced by a synthetic welcome row.
- The primary navigation UI test now reloads a fixed fixture and restores the previous save, so it does not depend on test execution order.

These changes cover bounded constructor/save and history-reload paths. They do not close the broader person-creation, save-compatibility, UI, RNG, or original-app parity gaps in the matrix.

## Verification

- Focused primary-tabs test: 1 passed.
- Full UI test file: 121 passed, 0 failed.
- Full Node test suite: 919 passed, 0 failed, cancelled, or skipped.
- Runtime: Node v20.19.5.

## File hashes at verification

| File | SHA-256 |
|---|---|
| `src/game.mjs` | `846000fe284664cfee8064e1c34b46d8d321d0cf95ac42bf538d0781ce6dfe84` |
| `src/main.mjs` | `551ee3f116fddda182e4940c2695ed7dfdcc3283bd985efd94c67c674b724a51` |
| `test/game.test.mjs` | `bae0dba9ead6f7aadcdcd5e056cfa392c7ec078f30df3957d7f96e9a8e074670` |
| `test/ui.test.mjs` | `b54b830963e97473016b5e98fc02e4b82c1184490f95c40d0f56c63310ac9457` |
