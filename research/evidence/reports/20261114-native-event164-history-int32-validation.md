# Native event 164 callback history Int32 validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

The pinned build 1.368 event-164 callback evidence gives event-165/166 payloads `[eventId,newPersonId,callerId]` and event-167 payload `[167,age,revengeTargetId,callerId]`. These values are native Int32 fields. Save validation checked integer shape and nonnegative IDs but accepted values above `Int32.MaxValue` in both personal and sect histories.

## Repair

- Personal event 165/166 IDs and event-167 age/person IDs now require nonnegative signed Int32 values.
- Sect event 165/166 records validate their caller ID and new-person ID as native Int32 values; event 167 validates its age and both person IDs.
- Callback payload field order and existing event164 accept/decline behavior are unchanged.

## Evidence

- `research/evidence/native-autorecruitment-analysis.json` pins event164 callback payloads and the personal/global history fields written by `root.doevent`.
- `research/evidence/replica-unknowns.md` records the corresponding hash-pinned ARM64 and Cpp2IL route, including the event167 age/target/caller payload.
- `scripts/analyze_native_autorecruitment.py` verifies the installed build and resource anchors.

## Verification and limits

- Regression was run before the code change and failed because an event-165 ID above Int32.MaxValue passed save validation.
- Focused event164 acceptance, decline, and personal/sect Int32-bound tests: PASS.
- Original-app callback and save/reload behavior remain unverified. Matrix rows 4, 15, and 19 remain partial.
