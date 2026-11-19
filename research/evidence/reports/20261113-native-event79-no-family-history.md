# Event 79 no-family personal-history rendering

## Finding

The pinned build 1.368 `infohistory.re` branch for event 79 reads the family code at payload index 2 and compares it with `-1`. The equality branch reaches `0xB00F04`, which emits three ordered segments:

1. `event0 + list[0].ToString() + event1 + eventt780`
2. `name{list[3]}`
3. `ieventt790`

The same-build resource export resolves these to the year prefix, `和`, the partner name token, and the refusal outcome. The family prefix, family name, and `de` are absent from this fallback path. The hash-pinned analyzer is [analyze_native_infohistory_event79_personal_formatter.py](../../../scripts/analyze_native_infohistory_event79_personal_formatter.py); its machine-readable result is [native-infohistory-event79-personal-analysis.json](../native-infohistory-event79-personal-analysis.json).

## Local repair

`nativePersonHistoryDisplay` now accepts `familyCode === -1` only for event 79, skips family text in that case, and keeps the year/relationship prefix, partner name, and refusal suffix. Other negative family codes remain unresolved; event 78 still rejects the no-family sentinel. Event 79's archive resource bindings now include the dynamic family/name tokens that its ordinary family path uses.

Focused existing regressions cover the no-family output and preserve rejection of malformed negative values. No test suite was run in this repair step.

## Remaining gap

This closes the local event-79 no-family formatter gap only. A controlled export, import, reload, and rendered-history comparison in the original build 1.368 app remains unverified because no operable native runtime is available. Replica-matrix row 15 therefore remains `PARTIAL_MODELED`.
