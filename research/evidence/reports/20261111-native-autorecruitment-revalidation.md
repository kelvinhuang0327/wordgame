# Native auto-recruitment revalidation

Date: 2026-11-11 (Asia/Taipei)

## Analyzer and focused tests

- `python3 -B scripts/analyze_native_autorecruitment.py`: PASS; refreshed current source anchors and generated the hash-pinned analysis report.
- `python3 -B scripts/analyze_native_itemtohome_callers.py`: PASS; 12 direct calls and seven root event cases.
- `npm run analyze:championship-candidate-flow`: PASS after refreshing its upstream report hashes.
- `test/native-autorecruitment.test.mjs`: PASS, 17/17.
- `test/native-event81-producer.test.mjs`: PASS, 15/15.
- `test/native-event113-scheduler.test.mjs`: PASS, 20/20.
- `test/native-event113-producer.test.mjs`: PASS, 8/8.

The save-validity fixtures now mark complete relationship-knownness consistently with the schema. This fixes fixture contradictions: those tests had asserted `nativeRelationshipsKnown: true` while omitting the required sex, scalar-knownness, or complete relationship state. Product save validation was not weakened.

## Remaining scope

Event-81/event-113 upstream producer coverage is partial, and exact Unity RNG state/order, event-51 versus event-164 branch parity outside mapped routes, original-app prompt behavior, remote response behavior, and full original-app equivalence remain unverified. Rows 18 and 19 remain `PARTIAL_MODELED`.
