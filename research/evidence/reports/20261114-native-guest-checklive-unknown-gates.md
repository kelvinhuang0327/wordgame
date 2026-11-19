# Native guest event checklive unknown gates

Date: 2026-11-14 (Asia/Taipei)

## Finding

The pinned event-55 handler uses `root.checklive` for the selected first friend before the relationship and equipment tail; its control flow is recorded in `research/evidence/native-guest-event55-expiry-analysis.json`. Event 61 samples its source-enemy gate before `root.checklive`, then scans `persons0` and applies the candidate selector only after the live check. The existing event-61 analysis records the enemy-pass draw order in `research/evidence/reports/20261112-event61-enemy-pass-prefix.md`. The shared same-build checklive field order and flying-person `set_live(false)` prefix are pinned by the event-55/root analysis.

## Repair

- Event 55 now distinguishes a known ineligible first friend from an unresolved lifecycle field. Unknown checklive provenance stops before relationship writes, reward creation, and follow-up RNG.
- Event 61 now uses the status-aware checklive result in the source-enemy pass, the candidate scan, and the final selected-candidate gate. It preserves earlier draws and known flying-person effects, then stops on the first unknown field before later candidate draws or follow-up scheduling.
- Event 67 now reports an unresolved first-friend checklive field instead of treating it as a no-candidate result and scheduling a follow-up.

## Verification and limits

- `node --test --test-name-pattern='event 55' test/game.test.mjs`: 18 passed, 0 failed.
- `node --test --test-name-pattern='guest event 61' test/game.test.mjs`: 4 passed, 0 failed.
- `node --test --test-name-pattern='event 67 keeps a first friend with unknown checklive provenance' test/native-event67-expiry.test.mjs`: 1 passed, 0 failed.
- Candidate dictionary ordering, whole-xun Unity RNG parity, controlled build-1.368 execution, and original-app output remain unverified. These changes do not establish completion of the corresponding matrix rows.
