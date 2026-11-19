# Native save compatibility: local regression checkpoint

Date: 2026-11-14 (Asia/Taipei)

## Scope

This checkpoint covers the local build-1.368 import projection, native archive view/export formats, and browser archive UI storage path tracked by replica-matrix row 15. The current checkout already contains the field-domain, knownness, sparse-repair, and archive-projection changes recorded in the linked reports; this checkpoint did not change the save implementation.

## Verification

The focused local save-compatibility command passed:

```text
node --test test/native-save-import.test.mjs test/native-archive-view.test.mjs test/native-save-format.test.mjs test/native-archive-ui.test.mjs
239 passed, 0 failed, 0 skipped
```

The current validation receipt also confirms the 27×7 replica matrix has no missing evidence references and all JSON files under `research/evidence` parse. This is local regression evidence only.

## Remaining boundary

No build-1.368 native app or live save was available for load/reload comparison. This checkpoint does not prove that the generated `.sa` archive is accepted by the original app, and row 15 remains `PARTIAL_MODELED`.
