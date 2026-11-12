# 2026-11-11 event-64 checkprot validation

## Finding

The same-build `root.checkprot` evidence distinguishes two breach branches: `person.adday` calls type 1, which damages checklive-eligible `dns.persons` entries whose native `_job` is -1 or 1; `root.addday` calls type 0, which separately samples positive grass/rock ledgers and applies resource losses. The type-1 branch uses `root.floats["atk"]` to derive its damage fraction. If that native float snapshot is absent, the prototype retains an explicit unknown injury result rather than applying an estimate.

The type-1 injury and zero-attack death path is already implemented through `applyNativeCheckprotPatrolInjuries`; this increment repaired an invalid test fixture that claimed complete relationships while omitting required per-field knownness markers. No production behavior changed in this increment.

## Verification

- `python3 scripts/decode_native_checkprot.py`: PASS; type-1 formula and recipient roster/job gates verified, and type-0 resource-loss formula separately verified.
- Focused Node cases for type-1 injury/death and event-64 relationship penalties: 4 passed, 447 unrelated tests skipped.
- JavaScript syntax checks: PASS.
- Full suite and original-app event-64 replay: NOT RUN / UNVERIFIED.

This removes the stale matrix claim that event-64's mapped injury/resource route is wholly missing. It does not close row 14: unknown relationship effects, native float state when absent, other event branches, original-app timing/rendering, and overall runtime parity remain open.
