# Event 34 selected-refriend checklive unknown boundary

Date: 2026-11-14 (Asia/Taipei)

## Finding

The native event-34 refriends route selects one refriend, resolves its record and reciprocal friend list, then checks `root.checklive` before the remaining partner, age, tag, and sex gates. A known ineligible selected refriend can enter the mapped `persons0` fallback; an unknown lifecycle field does not establish that the refriend failed the live gate.

## Repair

`nativeGuestEvent34CandidateFromRefriends` now uses the status-aware checklive result. A known miss retains the fallback route; an unknown field returns an unresolved refriends result and does not remove the selected source refriend, scan later candidates, enqueue a prompt, or mutate either person's event flags.

## Verification and limits

- `node --test --test-name-pattern='event 34 does not fall back to later candidates when selected refriend checklive is unknown' test/game.test.mjs`: 1 passed, 0 failed.
- The related focused event-34/event-55 selection is recorded in the validation receipt. The event-34 target branch remains subject to whole-xun Unity RNG ordering, exact dictionary behavior, controlled build-1.368 execution, and original-app prompt comparison.
