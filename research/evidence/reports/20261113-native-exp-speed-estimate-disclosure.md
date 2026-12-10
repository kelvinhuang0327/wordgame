# Estimated native experience-speed display

Date: 2026-11-13 (Asia/Taipei)

## Repair

The overview previously displayed every numeric `nativeExpSpeed` cache as a plain `+x.xx`, including values whose `nativeExpSpeedProjectionKnown` marker is explicitly `false`. The overview now appends `・估算` and updates its accessible label for those unverified projections. Known projections and saved native cache values without an explicit false marker keep the existing native-style display; absent values remain hidden.

The marker is written by the existing cday projection path from input knownness. This change improves disclosure; it does not make an estimated experience gain exact or establish original-app parity.

## Verification

- `node --test --test-name-pattern='overview reproduces the native leader and hunt actions' test/ui.test.mjs`: PASS, 1 selected / 132 filtered. The regression covers a missing cache, a numeric cache without an estimate marker, and a numeric cache explicitly marked unverified.
- `git diff --check`: PASS.
- No full test suite or controlled build 1.368 replay was run.

Growth/breakthrough matrix row 3 remains `PARTIAL_MODELED`; seeded local-only experience estimates and incomplete native inputs remain unresolved.
