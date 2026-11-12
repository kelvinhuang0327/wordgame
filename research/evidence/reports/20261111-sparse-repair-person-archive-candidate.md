# Sparse-load repaired person archive candidates

Date: 2026-11-11 (Asia/Taipei)

## Change

The decoded archive projector now emits a partial live-person candidate row for the exact `partial-root-loadgame-creatperson-repair` route when the live table's append format and per-row encodings are known. The row contains validated identity, name parts, sex, level, linggen, job, attack/experience, age, family, tags, and linggen flags. The candidate is reported separately from ordinary live-row projections, appended as a `json-string` record, and does not mutate the source archive.

The candidate remains partial. The known unresolved creator fields and `persons_face` flush behavior are not synthesized. The JSON export labels these as partial candidates; native `.sa` ZIP export stops when one is present because the original app's complete row/reload acceptance is not established.

`applyNativeLoadRepairs` now preserves certainty markers for the generated linggen flags and tags so candidate creation can require those inputs to be known.

## Evidence

- `native-person-constructor-defaults-analysis.json` pins fresh-object constructor defaults, constructor lists/arrays, and the `eventnum=-1` sentinel.
- `native-guest-event70-candidate-iteration-analysis.json` and `native-person-dictionary-insertion-chronology.md` pin the sparse repair route `root.creatperson(3,1)`, rekeying, and the distinction between roster order and Dictionary insertion order.
- The implementation deliberately treats its emitted record as a local archive candidate; it does not claim the original serializer's full record shape or external reload compatibility.

## Verification

- `node --check src/game.mjs src/native-archive-view.mjs src/main.mjs`: PASS.
- `node --test test/native-archive-view.test.mjs test/native-save-import.test.mjs`: PASS, 120/120.
- The initial focused `test/native-archive-ui.test.mjs` run had one failure in the local-death ZIP scenario because the fixture did not supply matching source rows for its active roster. The fixture correction and current result are recorded in the follow-up below.
- No original-app `.sa` load/reload was performed.

## Remaining work

This is one bounded Save compatibility increment, not closure of matrix row 15. Complete creator secondary fields, `persons_face` save-queue flush semantics, row ordering for native serialization, exact serializer output, and original-app acceptance remain unverified. The matrix status remains `PARTIAL_MODELED`.

## 2026-11-11 follow-up: ZIP success-path fixture

The earlier UI failure came from four demo people without matching archive rows and a relationship recipient whose imported-record ID did not match. The fixture now supplies matching source rows and matching `nativeImportedRecord` identities for its active roster, and gives the recipient the archived `_onstar` value. The test again exercises the ZIP request and download path while retaining the local-death, relationship-projection, and source-archive-immutability assertions.

- `node --test test/native-archive-ui.test.mjs`: pass, 9/9.
- These are minimal synthetic identity rows for a client-side UI test; the mocked response does not validate `.sa` encoding, server behavior, or original-app reload acceptance. Matrix row 15 remains `PARTIAL_MODELED`.

## 2026-11-11 follow-up: constructor-backed candidate fields

The exact sparse-repair candidate now carries additional fields whose values are supported by the same-build `person..ctor` / `root.creatperson(3,1)` analysis and the applied constructor-default projection: `type1`, `_onstar`, `dojob1`, `_pet`, `_legacy`, `born`, `lvuptime`, `_expspeed`, `partner`, `_partner0`, `_fu`, `_work`, `_lg_work`, and `books`. The projector gates these values on the exact partial sparse-repair route and their available provenance/value shape; work arrays are emitted only while they still have constructor-default zeros. The native source archive remains immutable and the candidate encoding remains aligned with appended rows.

The import integration test now checks these fields on the actual repaired person and its archive candidate. The archive projection test round-trips the appended row through the local directory codec and confirms `_work`, `_lg_work`, and `_expspeed` are omitted after their certainty markers no longer support constructor defaults. Focused checks pass: candidate projection 1/1, sparse-repair import-to-archive integration 1/1, and JavaScript syntax checks. The full suite was not run for this increment.

This remains a partial candidate. Same-build evidence for constructor defaults does not establish later helper mutations, all creator-mutated fields, `persons_face` queue flush semantics, native serializer row ordering/shape, or original-app `.sa` reload acceptance. Matrix row 15 stays `PARTIAL_MODELED`.

## 2026-11-11 follow-up: known lifecycle flags

The partial JSON candidate now includes the current `ispet`, `_guest`, `_leave`, `onevent`, `_fly`, and `nomoney` values when each is a boolean in the repaired person state. This avoids dropping six already-modeled lifecycle fields while still omitting absent or malformed values. The integration regression checks these fields on the candidate produced by the actual sparse-repair import path; the isolated candidate test checks the emitted row.

- Focused sparse-repair import and candidate projection: 2/2 passed; 121 unrelated tests skipped by name filter.
- JavaScript syntax checks for the projector and both focused test files: passed.

This adds coverage to the local decoded JSON candidate only. It does not establish the full native serializer field set, face-cache flush behavior, `.sa` encoding acceptance, or original-app reload. Matrix row 15 remains `PARTIAL_MODELED`.

## 2026-11-11 follow-up: constructor breakthrough rate

The same-build constructor analyzer now verifies the explicit `_lvupsrate` initialization: `MOVZ W8, 0x42C80000` followed by a store at `person + 0x110`, yielding float32 `100.0`. `applyNativePersonConstructorDefaults` now retains this value for newly constructed people, and the sparse-repair JSON candidate emits `_lvupsrate` when its value is a valid float32. The import-to-candidate regression checks both states.

The row-15 focused suites initially exposed an invalid event-93 history fixture in the large-save test: it used payload `[93,1]` and native input `[0,93,1]`, while the already-mapped event-93 record is `[93]` with native input `[year,93]`. The fixture now uses the mapped shape, so the test continues to exercise IndexedDB persistence with a valid personal-history record.

- `python3 scripts/analyze_native_person_constructor_defaults.py`: PASS; six explicit constructor defaults and the `_lvupsrate` raw ARM64 words are pinned.
- `node --test --test-reporter=tap test/native-archive-view.test.mjs test/native-save-import.test.mjs`: PASS, 123/123.
- JavaScript syntax and Python analyzer compilation checks: PASS.

This closes only the known constructor-rate omission in the local candidate path. Full creator serialization, `persons_face` flush ordering, generated `.sa` acceptance, and original-app reload remain open; row 15 stays `PARTIAL_MODELED`.


## 2026-11-11 follow-up: constructor relationship sentinels

The pinned `person..ctor` instruction `MOVN X8, 0; STP X8, X8, [X19 + 0x98]` initializes `master`, `father`, `mother`, and `partner` to `-1`. The sparse-repair candidate now carries `master`, `father`, and `mother` when their separate `nativeMasterKnown`, `nativeFatherKnown`, and `nativeMotherKnown` markers are true and the values are valid Int32 sentinels. These markers describe scalar certainty only; they do not claim the relationship lists are complete.

The pinned direct `root.creatperson(3,1)` call path contains no mapped relationship setter. This supports preserving the constructor sentinel along that direct path, while unexpanded helper callees and mutations outside the direct call inventory remain unresolved. The candidate still omits any field without its own knownness evidence.

- `python3 -B scripts/analyze_native_person_constructor_defaults.py`: PASS; the 16-byte store covers all four relationship fields.
- Focused game-state checks: 8/8 passed (443 filtered); sparse-repair import integration: 1/1 passed (59 filtered); archive candidate/relationship projection: 2/2 passed (61 filtered).
- JavaScript syntax checks and analyzer compilation: PASS.
- Full suite and original-app `.sa` reload acceptance: NOT RUN.

This closes the three known constructor-sentinel omissions in the local partial candidate only. Complete creator serialization, helper-callee effects, `persons_face` queue flush order, native Dictionary serialization order, and original-app acceptance remain unresolved. Matrix row 15 remains `PARTIAL_MODELED`.


## 2026-11-11 follow-up: constructor relationship lists

The partial candidate now also emits the five relationship-list fields—`children`, `apprentices`, `friends`, `refriends`, and `enemy`—when `nativeConstructorListsKnown` and each available per-list certainty marker permit it, and every ID is a valid nonnegative Int32. The same-build `person..ctor` allocates these lists at `+0xA8`, `+0xB0`, and `+0x140/+0x148/+0x150`; their empty state is represented in the sparse-repair model. An explicit unknown marker suppresses only that list. The scalar `nativeRelationshipsKnown` flag remains separate from constructor-list certainty.

- Sparse-repair import integration: 1/1 passed.
- Partial-candidate archive projection, including unknown-list and per-list gating and directory codec round-trip: 1/1 passed.
- JavaScript syntax checks: PASS.
- Full suite and original-app `.sa` reload acceptance: NOT RUN.

This adds five known list fields to the local candidate. Other serializable fields, including creator-mutated effect vectors and appearance/history fields, are still not completely reconstructed. Exact full row serialization, `persons_face` flush behavior, Dictionary ordering in arbitrary sessions, and original-app acceptance remain open; matrix row 15 stays `PARTIAL_MODELED`.

## 2026-11-11 follow-up: constructor relationship scalar sentinels

The same-build constructor analyzer now pins `enemy0` at `+0x40` and `par0` at `+0x5C`: `MOVN W27, 0` feeds stores at `0x00B4CB7C` and `0x00B4CBD0`, giving both fields `-1`. The analyzer also verifies those stores and confirms the direct `root.creatperson` body has no direct overwrite for either field; writes inside its helper callees remain outside the scan.

The sparse-repair candidate now emits `par0` and `enemy0` only when their independent knownness markers and Int32 sentinel values are valid. Import derives those markers from the actual saved fields, and current-version save migration backfills them only from an earlier complete-relationship claim; explicit contradictions downgrade that aggregate claim. Creator paths that later set a source or revenge target keep the corresponding marker known. An explicitly unknown scalar is omitted while the other constructor-known scalar remains projectable.

- `python3 -B scripts/analyze_native_person_constructor_defaults.py`: PASS, including field offsets, raw instruction words, constructor stores, and direct creator-store scan.
- `node --test --test-reporter=spec --test-name-pattern='sparse native load repair recreates missing people|native relationship completeness requires every serialized scalar and relation list' test/native-save-import.test.mjs`: 2 passed, 58 skipped.
- `node --test --test-reporter=spec --test-name-pattern='native archive exports a partial candidate row for a mapped sparse-load repair person' test/native-archive-view.test.mjs`: 1 passed, 62 skipped.
- JavaScript syntax checks: PASS. Full test suite and original-app `.sa` reload: NOT RUN.

This closes two additional constructor-backed fields in the local partial candidate only. Exact full row shape/order, helper side effects, face/history/effect fields, Dictionary serialization order, generated `.sa` acceptance, and original-app reload remain unresolved; matrix row 15 remains `PARTIAL_MODELED`.

## 2026-11-11 follow-up: legacy relationship-marker compatibility

A focused existing archive-projection regression found that older in-memory saves and direct callers may have `nativeRelationshipsKnown=true` without the newer per-scalar markers. Projection now uses that aggregate only when the individual marker is absent; an explicit `false` still suppresses that scalar. Current-version load migration also backfills the markers from valid values under the prior complete claim and downgrades contradictory claims.

The combined import/migration/archive regression now passes 6/6 (117 name-filtered cases skipped), including prior-version marker backfill, explicit contradiction downgrade, old-call-site projection, per-scalar unknown suppression, candidate serialization, and codec round-trip. The initial compatibility regression failed before the fallback was added. The full suite and original-app `.sa` reload remain unrun.

## 2026-11-11 follow-up: constructor book-writing progress

The constructor analyzer now includes `_writenum` at `+0xF0` in its field-offset census and confirms no direct store to it in `person..ctor` or the direct `root.creatperson` body. Fresh-object initialization therefore provides progress `0` at the sparse-repair point; helper-callee side effects remain outside the direct scan. The JSON candidate emits `_writenum` only for an Int32 progress value in the supported `0..359` range.

The analyzer reports six zero-initialized fields. Focused sparse-repair import and candidate tests check `_writenum: 0`, and the candidate still round-trips through the local directory codec. This extends the local partial row only; full serializer shape/order, `.sa` acceptance, and original-app reload remain unverified.

## 2026-11-11 follow-up: constructor flags list

The hash-pinned `person..ctor` path allocates a `List<Int32>` at `flags +0xE0`, invokes its parameterless constructor, and stores it on the person. The pinned `List<T>` constructor installs the shared empty-items array and does not write its count, so the fresh-object zero count makes the list empty. A bounded scan of `root.creatperson` and its identified `creatname`, `set_linggen`, `addtag`, `addbookeff`, and `addabookeff` bodies finds no `person.addflag` call or direct flags-list store. The direct `addtag` call targets the separate `tags +0xC0` list.

`applyNativePersonConstructorDefaults` now carries `nativeFlags: []` for native-created people; creator-specific later writes still override or mutate that state. The exact sparse-load repair archive candidate emits `flags: []` when that list is present and Int32-valid. Ordinary imports with an omitted flags field remain unknown, and candidates without constructor provenance continue to omit the field.

- Constructor analyzer: PASS; pins the `flags` field declaration/offset, list allocation and constructor, List count semantics, creator/helper `addflag` call scan, and direct list-store scan.
- Sparse-repair import integration: 1/1 passed (59 unrelated tests skipped by name filter).
- Sparse-repair candidate projection, including unknown-flags omission: 1/1 passed (62 unrelated tests skipped by name filter).
- JavaScript syntax checks and Python analyzer compilation: PASS.
- Full suite and original-app `.sa` reload acceptance: NOT RUN.

This adds one constructor-backed list to the local partial candidate only. Later gameplay flag mutations, complete native row shape/order, `persons_face` flush behavior, generated `.sa` acceptance, and original-app reload remain unverified; row 15 stays `PARTIAL_MODELED`.

## 2026-11-11 follow-up: constructor effect vectors

The hash-pinned `person..ctor` allocates three `Single[11]` arrays: `_effect0` at `+0xF8`, `_effect1` at `+0x100`, and `_effect2` at `+0x108`. New arrays are zero-initialized. The pinned `root.creatperson` path calls `person.addbookeff` at `0x00B562CC`; the scanned `addbookeff` path updates `_effect0`. The pinned creator and identified `creatname`, `set_linggen`, `addtag`, `addbookeff`, and `addabookeff` bodies have no direct access to `_effect1` or `_effect2`.

The sparse-repair candidate now projects `_effect0` only when the modeled global-book refresh reports `applied`; it projects `_effect1` and `_effect2` only while their constructor provenance is known, each vector remains a valid 11-slot zero vector, and no later effect refresh has been marked incomplete. An ordinary import without this constructor provenance does not gain guessed arrays.

- Import repair test: 1 passed, 59 unrelated tests skipped by name filter.
- Candidate projection test: 1 passed, 62 unrelated tests skipped by name filter.
- Hash-pinned constructor/effect analyzer: PASS; JavaScript syntax checks and Python analyzer compilation: PASS.
- Full test suite and original-app generated `.sa` load/resave: NOT RUN / UNVERIFIED.

This closes only the locally modeled sparse-repair candidate projection for these three vectors. Later or unexpanded effect writers, complete row shape/order, face/history serialization, generated `.sa` acceptance, and original-app reload remain unresolved; matrix row 15 remains `PARTIAL_MODELED`.

## 2026-11-11 follow-up: repaired target face archive round-trip

A new integration regression connects the existing sparse-load repair and face-save projection evidence. It imports sparse live-person IDs, restores a valid 22-slot `persons_face` vector for the missing target ID, runs the pinned partial `root.creatperson` repair, projects the queued face into the decoded archive, and round-trips the local save directory. The test confirms the target-ID vector is appended after imported face rows, source rows remain immutable, and the decoded table retains JSON-string row encoding.

- Sparse repair plus face integration tests: 2 passed, 59 unrelated tests skipped by name filter.
- Sparse-repair candidate projection regression: 1 passed, 62 unrelated tests skipped.
- JavaScript syntax checks: PASS.
- Full suite and original-app generated `.sa` load/resave: NOT RUN / UNVERIFIED.

This verifies the local import→repair→archive-projection→codec path only. Native runtime queue flushing and original-app acceptance/reload remain unverified; matrix row 15 remains `PARTIAL_MODELED`.


## 2026-11-11 follow-up: constructor breakthrough-rate caches

The hash-pinned constructor analysis confirms fresh `person._lvupsrate` is set to float32 `100.0` at `+0x110`; `_lvupdrate` is fresh-object zero at `+0x114`. The exact sparse-repair route has not called `person.cday`, so it records both constructor values as known. Later cday refresh now updates separate certainty markers: a non-estimated success/death-rate cache can remain projectable, while an estimated result is kept usable by local gameplay but is omitted from the sparse-repair archive candidate. This prevents estimated cday output from being serialized as a confirmed native row value.

- `python3 -B scripts/analyze_native_person_constructor_defaults.py`: PASS; seven explicit defaults and seven zero-initialized fields verified, including `_lvupsrate` and `_lvupdrate`.
- Focused sparse-repair import-to-candidate test: 1/1 passed.
- Focused partial-candidate projection/codec test, including omission of both estimated rate caches after cday: 1/1 passed.
- Focused championship/cday cache test: 1/1 passed; its partial result is explicitly estimated and is not labeled archive-known.
- JavaScript syntax checks for the changed source and test files: PASS.
- Full test suite: NOT RUN. Original app bundle `/Applications/建立門派.app` is unavailable; generated `.sa` load/reload acceptance remains UNVERIFIED.

This closes only the two constructor-backed rate fields for the local sparse-repair candidate path. Complete person-row serializer shape/order, helper mutations outside the scanned direct call path, `persons_face` runtime flush behavior, native Dictionary ordering, generated `.sa` acceptance, and original-app reload remain unresolved. Matrix row 15 remains `PARTIAL_MODELED`.


The normal `advanceSeason` per-person cday call now applies the same certainty gates to both breakthrough-rate caches and refreshes the experience-rate cache before the corresponding adday pass. The later adday projection reuses that cday result rather than recalculating it out of order. Estimated success/death cache results remain excluded from the sparse-repair candidate row. This normal-xun path was covered by the row-17 cday ordering regression; generated `.sa` acceptance and original-app reload remain unverified.

## 2026-11-12 follow-up: face queue writer closure

The same-build `root.qsavegame` evidence pins the queue flush: it appends the serialized `dns.saveface.re` rows to `persons_face.sa`, then calls `List<String>.Clear` after the stream write. The writer preserves queue order and does not deduplicate IDs. The hash-pinned `dns..cctor` constructs the `dns.saveface` wrapper and its inner `List<String>`, closing the missing static-initialization evidence gap. Runtime queue replacement/mutation outside that pinned append/clear path and original-app output acceptance remain unresolved.

- `python3 scripts/analyze_native_event81_113_prompts.py`: PASS; queue append, file path, and clear-after-write callsites are hash-pinned.
- Local queue projection still preserves ordered entries and repeated IDs; original-app generated `.sa` acceptance and load/save/restart remain unverified.
- Matrix row 15 remains `PARTIAL_MODELED`.

## 2026-11-12 follow-up: fail closed on skipped face queue items

Native `.sa` ZIP export now stops when the projection skips any queued person-face item. Previously it could still submit and download an archive while omitting a pending appearance change because the source table encoding or vector was not projectable. The guard reports how many face items were skipped and leaves the source archive and game state intact.

- `node --test test/native-archive-ui.test.mjs`: PASS, 10/10. The regression reloads a pending queue, supplies an unknown `persons_face` row encoding, and verifies that neither the export endpoint nor download runs.
- This prevents a known local omission; generated `.sa` acceptance and controlled original-app load/save/restart remain unverified. Matrix row 15 remains `PARTIAL_MODELED`.

## 2026-11-12 follow-up: fail closed on all tracked skipped save projections

Native `.sa` ZIP export now stops if any tracked local mutation cannot be projected. The guard covers live/dead person rows, live/dead equipment slots, equipment ownership, generated equipment rows, equipment and person appearances, death-relation fields, and personal-history rows. Previously, several of those skips were only reported after the ZIP had already been downloaded.

- `node --test test/native-archive-ui.test.mjs`: PASS, 11/11. The UI regression confirms an archive missing native rows for known equipment slots is rejected; the existing person-face regression still confirms an unknown face-table encoding is rejected. The positive native ZIP projection case also continues to pass.
- `node --check src/main.mjs` and `node --check test/native-archive-ui.test.mjs`: PASS.
- The full suite and original-app generated `.sa` load/save/restart remain unverified. Matrix row 15 remains `PARTIAL_MODELED`.

## 2026-11-12 follow-up: align repair disclosure with pinned queue evidence

The repaired-person `nativeCreationUnknowns` disclosure no longer labels queue initialization and the `qsavegame` append/clear path as unknown. It now states that those static paths are pinned and keeps the remaining uncertainty specific: original-app acceptance and the on-disk treatment of any orphan creator-ID appearance.

- Focused sparse-repair import regression: PASS, 1/1; the generated disclosure includes the corrected known/unknown boundary.
- `node --check src/game.mjs` and `node --check test/native-save-import.test.mjs`: PASS.
- Row 15 remains `PARTIAL_MODELED`; original-app save acceptance and broader creator parity remain open.

## 2026-11-12 follow-up: original-app acceptance environment preflight

The installed `/Applications/建立門派.app` wrapper contains bundle `com.hydrozoa.bac`, version `1.368`. Its executable's Mach-O `LC_BUILD_VERSION` reports iOS device platform (`platform 2`, minimum OS `15.6`), rather than iOS Simulator (`platform 7`). Xcode simulator runtimes exist, but this device-target App Store binary cannot be installed into them for isolated `.sa` acceptance. `xcode-select` currently selects Command Line Tools, so bare `xcrun simctl` is also unavailable; invoking Xcode's bundled `simctl` can list simulator devices but does not change the app's target platform.

- Read-only preflight: `mdls`/`plutil` identify bundle ID and version; `otool -l` identifies the device platform; Xcode's absolute-path `simctl list devices available` succeeds.
- No simulator was created or booted, the installed app was not launched, and no native save was written. Generated `.sa` load/save/restart acceptance remains NOT RUN; matrix row 15 remains `PARTIAL_MODELED`.

## 2026-11-12 current-tree revalidation and simulator-target check

- Focused current-tree repair/import and partial-candidate tests: **2 passed, 0 failed, 125 skipped by name filter** across `test/native-archive-view.test.mjs` and `test/native-save-import.test.mjs`.
- The existing simulator-installed `InnovativeNovels-single-diagnostic-Simulator.app` is a separate iOS Simulator Capacitor/Cordova shell (`com.innovativenovels.app`, version `1.0`) with no `UnityFramework`. It is not the installed native Unity App and cannot establish original `.sa` acceptance.
- No simulator was booted, no App was launched, and no save was changed. The native App remains an iOS device build; original-App generated `.sa` load/save/restart acceptance is still NOT RUN. Matrix row 15 remains `PARTIAL_MODELED`.

## 2026-11-12 follow-up: creator face cache versus save queue

The pinned `root.creatperson` instructions now document the precise face path: `dns.randomface` returns a vector, and `Dictionary<Int32, Int32[]>.set_Item` inserts it into `dns.personsface` under the temporary creator ID. This is separate from `dns.saveface.re`; the pinned `qsavegame` writer for `/persons_face.sa` appends that explicit string queue and clears it after the write. The repaired-person disclosure now states this known separation and keeps alternate-writer persistence and original-App archive acceptance unresolved.

- `python3 scripts/analyze_native_event81_113_prompts.py`: PASS; the hash-pinned report records the `personsface` field load at `0x00B55C00` and `Dictionary.set_Item` call at `0x00B55C34`, alongside the separate queue writer.
- Focused sparse-repair import/disclosure regression: PASS 1/1 (62 skipped by name filter); source/test syntax checks PASS.
- No native App was launched and no `.sa` file was changed. Whether another writer persists the temporary creator-ID dictionary entry remains unknown; row 15 stays `PARTIAL_MODELED`.

## 2026-11-12 follow-up: sparse-repair face lookup miss

The pinned `root.loadgame` repair inserts each rekeyed person before its later face lookup/save pass. At `0x00C0762C`, the loader calls `personsface.TryGetValue`; it does not test the returned bool before passing the out-vector to `savenewface` at `0x00C07640`. On a missing target-ID key, the pinned `JsonUtility.ToJson(null)` result is `""`, and `savenewface` appends that value to `dns.saveface.re`.

`applyNativeLoadRepairs` now appends the same ordered empty-string queue entry for every repaired target with no valid saved target-face row. A valid target vector still takes the existing vector-save path; the generated creator-ID cache remains separate and is not rebound to the target ID.

- Sparse-repair plus saved-face / missing-face import and projection regressions: **5 passed, 0 failed, 58 skipped by name filter**.
- `python3 -B scripts/analyze_native_person_face_lookup_miss.py`: PASS; pinned loadgame lookup, null serialization, and queue append evidence.
- `node --check src/game.mjs` and `node --check test/native-save-import.test.mjs`: PASS.
- Full suite and original-App generated `.sa` load/save/restart acceptance remain unrun. Row 15 remains `PARTIAL_MODELED`.
