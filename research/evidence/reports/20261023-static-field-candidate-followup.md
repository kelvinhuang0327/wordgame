# Native static-field candidate integration — 2026-10-23

This follow-up records a source change made after `20261023-validation-02`. The target remains the installed `com.hydrozoa.bac` 1.368 build pinned by UnityFramework SHA-256 `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`.

`src/data.mjs` now exposes seven previously unrepresented fields through `NATIVE_STATIC_FIELD_CANDIDATES`: the `soul` and `lv_soul` Int32 arrays, plus the `infopn`, `championtime`, `lg_work6`, `shopmoney`, and `bookeffectbasem` scalars. Array entries retain their native field offsets and FieldRVA SHA-256 values. Every entry is marked `runtimeUse: 'unresolved'` and remains separate from gameplay tables so the prototype does not assign unsupported behavior to these values.

The new `unmapped native static field candidates preserve exact values and provenance` test cross-checks the arrays against both extraction artifacts (including declared type, offset, decoded values, and FieldRVA hash) and the scalars against recovered values and native offsets. `research/evidence/replica-matrix.csv` now records these additions while keeping runtime consumers in the remaining gap.

Verification after the source change:

- `node --test --test-name-pattern='unmapped native static field candidates' test/game.test.mjs`: 1 passed.
- `npm test`: 332 passed, 0 failed, 0 skipped.
- `curl http://localhost:4173/`: HTTP 200.

This closes a static-data exposure gap only. It does not establish the fields' gameplay consumers or increase the evidence basis for claiming complete recreation parity.
