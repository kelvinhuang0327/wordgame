# Event 113 pet lookup and source identity boundaries

Date: 2026-11-14 (Asia/Taipei)

## Finding

The pinned `person.adday` preselector at `0x00B1C3B8` draws first, then when
the preselector hits, `_pet != -1`, and `flags` lacks 1, it loads
`dns.persons` and calls `0x00CC027C` to fetch the pet before reading its age.
The same-build `Dictionary<Int32, person>.get_Item` implementation throws
`KeyNotFoundException` for an absent key. This lookup is distinct from the
later event-dispatch path, which checks whether the proposal payload's person
key exists before deciding whether to enqueue the prompt.

## Repair

- The isolated event-113 producer now throws the locally tagged native
  `KeyNotFoundException` only when build-1.368 import metadata proves the
  current person dictionary complete and the `_pet` key is absent. With
  incomplete provenance, it still stops as an unresolved missing record.
- The event-113 producer and its C258 predecessor now require exactly one
  matching source person in the local roster before consuming RNG. Duplicate
  local IDs stop with `unknown-event113-source-record` at zero draws.

## Evidence and verification

- `research/evidence/native-event81-113-prompt-analysis.json` (SHA-256
  `d9d592aec870cb0a63822c72942312aad84c17b385ca3d21e5e752a012080f90`) pins
  the preselector branch, `_pet` load, and `0x00CC027C` lookup.
- ``.research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2.txt``
  (SHA-256
  `9bacfa19885eb07f95bae3563fbe85623aff0b4c0bc59101209b9007535ddaeb`)
  maps `0x00CC027C` to `get_Item` and its missing-key exception path; the same
  call target and exception handling are independently documented in
  `research/evidence/reports/20261112-event56-missing-target-dictionary-lookup.md`.
- `node --test test/native-event113-scheduler.test.mjs`: 24/24 passed. Cases
  cover duplicate source IDs, the zero-draw boundary, unresolved missing keys
  without complete provenance, and the typed throw with complete provenance.
- `npm test`: 1,299/1,299 passed.
- Original-app replay and the wider event113 shared-RNG schedule remain
  unresolved. Matrix row 19 stays `PARTIAL_MODELED`.
