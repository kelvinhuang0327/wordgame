# Native age knownness across selector and event gates

Date: 2026-11-11 (Asia/Taipei)

## Change

Added `getNativeKnownAge(person)` as the shared prototype rule for an age used
by an age-gated path: the value must be a non-negative safe integer and the
record must not explicitly carry `nativeAgeKnown: false`.

Applied the rule to combat roster selection and auto-formation, the ordinary
sect-master handover panel and transaction, the death replacement list, and
the championship candidate/master eligibility checks, and three adday
branches for rare awakening, breakthrough history, and automatic legacy
creation. The adday guest-creation source-age gate also uses known age.
Missing or explicitly unknown ages no longer pass those local thresholds or
consume RNG in age-gated adday branches. The combat roster marks an otherwise
available person as “年齡未解析”. The overview and disciple detail show “未知”
instead of displaying a default age of 18.

The event-78 friend-candidate gate now treats explicitly unknown age as
incomplete candidate state and stops before event flags, proposal queueing, or
candidate-specific follow-up rolls.

The same known-age rule now covers adday's no-partner age branch, event 81's
source and scan-candidate gates, event 113's source and pet-preselector gates,
event 118/119 apprentice and source gates, event 58's selected-refriend gate,
event 67's first-friend gate, and the event-34 guest candidate selectors.
Unknown values return each route's existing unresolved result; numeric
placeholders marked `nativeAgeKnown: false` cannot pass an age threshold.
Event-35 and event-78 acceptance callbacks also omit age-bearing personal
history payloads when the participant age is explicitly unknown and report the
history age as unresolved.

The social-lineage helper also returns its existing unknown-input result when
a direct ancestor's age is marked unknown, rather than guessing whether to
expand that ancestor's parent list.

Championship confirmation rechecks known age after master selection. If the
candidate becomes explicitly unknown before confirmation, the decision stays
pending and does not append history, settle the prize, or queue a face save.

The annual age counter still advances when its counter is known, but a missing
or explicitly unknown age is not replaced with 18 when that counter reaches
the year boundary. Low-attack recovery also returns unresolved when it needs an
unknown age to evaluate the lifespan cap; `advanceSeason` records the specific
unknown-age reason.

The confirmed native combat-force preview still includes saved role -1
members without an age-15 check. This change keeps that separately recovered
preview rule intact.

Native sources for the affected thresholds include the hash-pinned
`show10fightteam` and `show10job` analyses. `nativeAgeKnown` is prototype import
provenance; it is not claimed as a native save field.

Relevant source evidence includes
`native-combat-team-selection-analysis.json`,
`native-sect-master-death-analysis.json`,
`native-championship-candidate-flow-analysis.json`,
`native-daily-recovery-disassembly.txt`, and
`rea-native-age-field-metadata.json`, plus
`native-relationship-autoselect-routes-analysis.json` and the event-78/79
analysis report, `native-event81-113-prompt-analysis.json`,
`native-event119-branch-analysis.json`, and the event-58 / event-67 analyses.

## Verification

- Fourteen focused game tests passed for combat auto/manual formation,
  championship master eligibility, death replacement candidates,
  sect-master handover, rare awakening, breakthrough history, and automatic
  legacy creation, age progression, age-gated recovery, event-78 candidate
  screening, and adday guest creation.
- Focused UI tests passed for the battle roster, ordinary handover, replacement
  picker, unknown-age revival handling, and age display.
- `node --check` passed for `src/game.mjs`, `src/main.mjs`, `test/game.test.mjs`,
  and `test/ui.test.mjs`.
- Follow-up focused game run passed 13/13 selected tests for age behavior,
  event 58, event 81/113 entry gates, and event 118/119 unknown-age stops
  (435 unrelated tests skipped).
- Follow-up `node --check` passed for `src/game.mjs` and `test/game.test.mjs`.

## Remaining limits

The affected selector behavior has not been replayed against a controlled
original-app save. Complete native import provenance for every age value,
original UI rendering parity, and full application equivalence remain
unverified. The 27-feature matrix therefore remains partial.
