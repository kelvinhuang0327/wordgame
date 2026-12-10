# Native death and legacy inheritance personal-history export

Date: 2026-11-13 (Asia/Taipei)

## Finding

The pinned build 1.368 evidence confirms the death and legacy personal-history formats and order:

- The type-1 checkprot death path records personal event 2 on the deceased person before `person.deadfly` side effects. The formatter input is `[year, 2]`.
- Successful inheritance writes personal event 17 on the deceased person, then personal event 7 on the heir; the sect event 17 writer follows both.
- No eligible heir writes personal event 18 on the deceased person, then the sect event 18 writer.
- The personal payload tails are event 17 `[heirPersonId, legacyId]`, event 7 `[sourcePersonId, legacyId]`, and event 18 `[legacyId]`. The shared `person.addhistory` writer prefixes the captured native year.

The local archive decoder and display path already supported events 2, 7, 17, and 18. Local death handling created personal records but omitted the year-prefixed native input and shared ordering sequence, and the archive projection did not include these event IDs.

## Repair

- Local event 2 death history now captures the year-prefixed input and shared order sequence before the later deadfly-side-effect histories.
- Local successful inheritance now records year-prefixed personal inputs and sequence tokens in native writer order: event 17 on the deceased, then event 7 on the heir.
- The no-heir route now records the year-prefixed event 18 input and its sequence token.
- The archive projection accepts events 7, 17, and 18 only when owner metadata, payload tail, captured year, sequence, and archive encoding validate. Ambiguous records remain unprojected.
- Sect history rows retain their existing separate table path. This change does not extend projection to the separately modeled death events 19/20.

## Evidence

- `research/evidence/native-person-history-formatter-analysis.json` pins event 2/7/17/18 formatter inputs and shapes.
- `research/evidence/native-person-death-analysis.json` records the writer receiver and call sites: deceased event 17 at `0xb464f0`, heir event 7 at `0xb4658c`, and deceased event 18 at `0xb4666c`, all targeting personal `person.addhistory` at `0xb452a4`. It also records the following sect writer calls.
- `research/evidence/native-person-history-year-analysis.json` pins the shared year prefix and `persons_log` row structure.

## Verification and limits

- Type-1 checkprot death, inheritance, and no-heir producer regressions: PASS, 3 focused tests.
- Archive projection regression: PASS, 1 focused test; verifies event 2→17→7→18 order, owner metadata rejection, raw row decoding, and native-directory codec round-trip.
- Full `test/native-archive-view.test.mjs`: PASS, 92/92 before the separate event-59 regression was added; the event-59 archive regression then passed on its own.
- JavaScript syntax checks and `git diff --check`: PASS.
- Full suite and controlled build 1.368 save/reload were not run. Native `.sa` acceptance, original-app rendering, and broader death trigger/RNG parity remain unverified; matrix row 15 stays partial.
