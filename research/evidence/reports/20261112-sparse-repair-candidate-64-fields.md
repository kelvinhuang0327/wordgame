# Sparse-repair candidate field coverage

Date: 2026-11-12 (Asia/Taipei)

## Finding

The mapped sparse-repair import fixture now projects all 64 keys in the observed same-build live-person row schema. The focused regression checks the candidate produced by `convertNativeSaveToGame` → `applyNativeLoadRepairs` → `projectNativeDeadPersonArchive`; it also checks constructor-backed values and the queued empty `persons_face` lookup rows. The archive-view regression separately checks the exact 64-key field order and a local native-directory codec round-trip.

This verifies the local candidate shape for the tested `root.creatperson(3,1)` repair path and known inputs. It does not prove every creator/helper side effect across RNG outcomes, native `JsonUtility` output, the runtime face-cache writer, or original-app `.sa` acceptance/reload.

## Verification

- `node --test --test-name-pattern='sparse native load repair recreates missing people' test/native-save-import.test.mjs`: **1 passed, 63 filtered**.
- `node --test --test-name-pattern='sparse native load repair recreates missing people|native archive exports a partial candidate row' test/native-save-import.test.mjs test/native-archive-view.test.mjs`: **2 passed, 127 filtered**.
- With `DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer`, Xcode 27.2 listed the connected iPhone and two simulator runtimes; no simulator was booted. `devicectl device info apps --bundle-id com.hydrozoa.bac` could not inspect the app because the phone has Developer Mode disabled. No app was opened, no device setting was changed, and no save was read or written.
- Original-app acceptance was not run. The installed original bundle is an iOS-device build, so the separate simulator shell is not an acceptance target.

Row 15 remains `PARTIAL_MODELED`.
