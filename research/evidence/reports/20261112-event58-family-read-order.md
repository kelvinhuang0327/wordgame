# Event 58 actor-family read order

Date: 2026-11-12 (Asia/Taipei)

## Finding

The event-58 handler calls `person.clearrefriends` before it reads the actor's family field. When a selected refriend passes the reciprocal and age gates, it calls `person.set_feel(-5)` before reading actor `fami` for the personal-history payload. It then writes the personal and sect histories and enters the shared `root.guestevent` tail. Known gate misses also reach that tail after their preceding list mutations.

The prototype required `person.fami` before starting cleanup. This suppressed known dead/self refriend removals when that local field was unavailable. On the effect branch, it also lacked a place to stop after the native feel write but before history and shared-tail processing.

## Repair

Event 58 now performs ordered `clearrefriends` first. It checks `fami` at the native access points: after a completed list/selection branch before the shared tail, and after applying the known feel change but before history when the unrequited-refriend branch reaches its history payload. An unresolved family field therefore retains earlier list or feel effects and does not invent histories or schedule a follow-up.

## Evidence

- `research/evidence/native-guest-event58-expiry-disassembly.txt`, SHA-256 `d1d6e672f8c6e4a97d4fa102140979588abcc9a9acc0cd62d4513e718d1f2f8b`: event-58 entry calls `clearrefriends` at `0x00B10354`; the selected target's `set_feel` call is at `0x00B1049C`; actor `fami` is read for history at `0x00B104E4`; resolved and known-gate branches reach the shared tail at `0x00B11A8C`.
- `research/evidence/native-guest-event58-expiry-analysis.json`, SHA-256 `85e595b21126fd5e36936f3cbab232f83336293dac3fee544734bdf4f3047d8e`: pins the event handler's `clearrefriends` semantics, `set_feel`, history inputs, and shared tail.
- `test/game.test.mjs`: added regressions for a known cleanup prefix before a later missing refriend key when actor family is unknown, and for the feel write before family-dependent history/tail effects.

## Verification and limits

- `node --test --test-reporter=tap --test-name-pattern='event 58' test/game.test.mjs`: **12 passed**, 461 unrelated cases filtered.
- `node --check src/game.mjs`, `node --check test/game.test.mjs`, and `git diff --check`: **PASS**.
- Controlled original-app event-58 replay remains unavailable; row 23 and overall gameplay parity remain partial.
