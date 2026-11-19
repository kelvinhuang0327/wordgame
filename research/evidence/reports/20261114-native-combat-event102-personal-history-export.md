# Native combat event 102 personal-history export

Date: 2026-11-14 (Asia/Taipei)

## Finding

Hash-pinned build 1.368 evidence identifies the combat tag-12 writer in `root.ccrect0` as `[0, 102]`. `person.addhistory` replaces the first input element with `root.ints['year']`, so the personal formatter receives `[year, 102]`; the saved `persons_log` row is `[personId, year, 102]`. The prototype already captured the year and `[102]` payload, but it did not assign the shared history sequence and the archive projector did not allow event 102. As a result, locally produced combat-survival history could not reach native-format exports.

## Repair

- `appendNativeCombatTag12SurvivalHistory` now assigns the shared local ordering token used by archive projection.
- The archive projector accepts event 102 only with the exact year-prefixed payload, valid captured year, and unique nonnegative sequence. The existing event-102 archive decoder and formatter are reused.
- The shared game-save validator now checks canonical event-97 and event-102 payload/year/input tuples. It continues to accept older marker-only records that have none of the payload fields, preserving saved-game compatibility.
- Regressions cover combat producer metadata, writer ordering, missing sequence, unknown year, malformed payload, duplicate sequence, rendered text, codec round-trip, and unchanged input archive.

## Static evidence

- `research/evidence/native-combat-settlement-analysis.json` SHA-256: `e78b97b9c31f38968b2d671296ecd9f0f27d93b3f1bd09261fc59b58092e8b07`.
- `research/evidence/native-person-history-formatter-analysis.json` SHA-256: `d024f287fc328a3211b7ba6a339e2493bee6757e2a8ca66881067c8191f5fd49`; it binds the writer input `[0, 102]` to the year-prefixed formatter input and `ieventt1020`.
- `research/evidence/native-person-history-year-analysis.json` SHA-256: `9cabcc57fe341e829ce2523e6e1627bedbc05a924cd3a73a79c6922807b7a029`; it binds `person.addhistory` and `qsavegame` to `persons_log.sa` rows with numeric `re` arrays.
- The pinned UnityFramework SHA-256 is `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`.

## Verification and limits

- Tag-12 producer and game-save validation regressions for events 97/102: PASS, 4 selected tests. The event-102 and event-97 malformed-record regressions both failed before their validator repairs. Tests cover canonical, unknown-year and legacy marker-only saves.
- Combat event-102 archive projection/decoder/render/codec regression: PASS, 1 selected test.
- `test/native-archive-view.test.mjs`: PASS, 98/98; `test/native-archive-ui.test.mjs`: PASS, 11/11.
- JavaScript syntax checks and `git diff --check` passed for changed source and test files.
- Full project suite and controlled original-app replay were not run. Native `.sa` import/reload acceptance, original runtime ordering against unmapped event writers, and global Unity RNG parity remain unverified.
