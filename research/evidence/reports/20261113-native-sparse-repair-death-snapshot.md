# Sparse load-repair death snapshots in native archive projection

Date: 2026-11-13 (Asia/Taipei)

## Finding

The pinned `root.qsavegame` path deduplicates `dns.deadperson` IDs, checks each against `dns.persons`, serializes the current person object, and appends the JSON row. The local archive projector already emitted queued snapshots when a matching imported live row supplied the native-field template. It skipped the narrower `root.loadgame` sparse-repair creator route even when that route's constructor and creator fields were independently known.

## Repair

Queued sparse-repair persons now use the existing provenance-gated partial person-row builder when their `nativeCreationCoverage` is `partial-root-loadgame-creatperson-repair` and the builder's known-field checks pass. The row carries the person's current `_live` state, setter dirty bit, and only mapped fields. The shared equipment projection still requires known slot values and matching equipment rows.

Other local creator routes without an imported row remain skipped because their complete serialized person state is not established. This change does not claim complete native JSON or installed-app acceptance.

## Evidence and verification

- `research/evidence/native-person-death-analysis.json` pins `root.qsavegame` queue deduplication, `dns.persons` membership checks, JSON serialization, append, and queue clear.
- `research/evidence/native-save-import-analysis.json` and its regression coverage identify the narrowly mapped `root.loadgame` sparse-repair person and its constructor-known fields.
- Regression `native archive exports partial sparse-repair rows for live and queued dead persons` covers the live row, queued death row, directory codec round-trip, and fail-closed behavior for another partial creator route.
- Focused regression: `node --test --test-name-pattern='native archive exports partial sparse-repair rows for live and queued dead persons' test/native-archive-view.test.mjs` passes 1/1.
- Full archive projection suite: `node --test --test-reporter=spec test/native-archive-view.test.mjs` passes 67/67; ZIP/archive UI suite passes 11/11.
- `python3 -B scripts/analyze_native_person_death.py`, JavaScript syntax checks, and `git diff --check` pass.

The row remains `PARTIAL_MODELED`: exact native serialization of all person fields, other creator paths, and controlled original-app save/reload behavior remain unverified.
