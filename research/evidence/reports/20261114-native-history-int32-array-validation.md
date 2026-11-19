# Native history Int32 array validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

The native writers accept `System.Int32[]`: `person.addhistory(Int32[] list)` stores personal history, and `root.addhistorya(Int32[] list)` stores sect history. Some save validators checked only `Number.isInteger`, so an event-145 personal row whose payload and native input agreed on an out-of-range person ID, and an event-145 sect payload with an out-of-range ID, both passed validation.

## Repair

- Personal and sect history validators now reject signed-Int32 overflow in any array-valued `payload` or `nativeInputPayload` before event-specific checks.
- Existing event schemas and any missing legacy arrays remain handled by their existing validators.

## Evidence

- `.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs` declares `person.addhistory(Int32[] list)`.
- `.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs` declares `root.addhistorya(Int32[] list)`.
- `research/evidence/native-person-history-year-analysis.json` maps the personal writer's `Int32[]` payload into serialized numeric history rows.
- The event-145 regression checks matching overflow values across the personal `payload` and `nativeInputPayload`, plus an overflow in the sect payload.

## Verification and limits

- The regression failed before the change for both personal and sect overflow cases.
- Focused event-145 acceptance/array-bound and event-146 refusal checks: PASS (3 selected).
- Focused event-164 accept/decline, payload-bound, and unknown-age tests: PASS (4 selected).
- Source syntax and scoped diff checks: PASS.
- Native build 1.368 save import/reload is unavailable and remains unverified. Matrix rows 13 and 15 remain partial.
