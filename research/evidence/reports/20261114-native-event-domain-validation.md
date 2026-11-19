# Validate native timer and event-number domains

## Finding

The native person declaration types `_eventtime` and `eventnum` as signed Int32, but their mapped game domains are narrower. Native schedules use nonnegative countdown delays, and `person..ctor` uses `eventnum = -1` as the unscheduled sentinel while dispatched event IDs are nonnegative. The importer previously normalized unsupported values to zero or the sentinel. It now rejects negative `_eventtime` and `eventnum < -1` at the import boundary. Local save validation retains the same domains.

## Verification

- `test/native-save-import.test.mjs` rejects negative timers and event numbers below the sentinel while preserving valid `eventnum = -1` and positive countdown values.
- The `game.test.mjs` regression now checks that duplicate roster IDs stop `advanceSeason` before event-57 processing, matching the global identity preflight and asserting no state or RNG mutation.
- Current test results: native-save-import 107/107 and game 542/542.
- Source syntax checks and scoped `git diff --check` pass.

Type and constructor evidence: `research/evidence/reports/20261114-native-live-person-int32-fields.md`, `research/evidence/native-person-constructor-defaults-analysis.json`, and the pinned `person.adday` timer scheduling analyses.

This validates local input domains and preflight behavior. It does not establish how build 1.368 handles malformed negative timer/event values or duplicate-ID saves.
