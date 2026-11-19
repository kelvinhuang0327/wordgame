# Native event 147 raw personal-history export

Date: 2026-11-13 (Asia/Taipei)

## Finding

The event-147 branch in `root.useitem2` writes the shared payload `[147, pillUserId, partnerId]` to two personal histories. Hash-pinned instructions identify the first `person.addhistory` owner as X20 (the pill user) at `0x00B95C18`, followed by X21 (the partner) at `0x00B95C6C`. The shared `person.addhistory` year-prefix behavior is separately pinned. Local records already represented those two owners but had no shared order sequence and were omitted from the `persons_log` projection.

## Repair

- Event-147 personal records now receive sequence values in native call order: pill user, then partner.
- The archive projector writes only records with a known Int32 year, exact `[147, userId, partnerId]` input, a distinct nonnegative pair containing the owner, a valid unique sequence, and a confirmed appendable archive format.
- Rows are retained as raw native payloads. No local formatter or display behavior is claimed for event 147.

## Evidence

- `research/evidence/native-lifespan-pill-analysis.json` identifies the event-147 branch and both `person.addhistory` calls. The referenced `root.txt` and `person.txt` hashes match their pins.
- `research/evidence/native-person-history-year-analysis.json` confirms that `person.addhistory` prefixes the captured native year.
- The lifespan analysis also references a resource-analysis hash that no longer matches the current resource-analysis file; that localization source was not used to infer event-147 payload or writer order.

## Verification and limits

- `test/native-archive-view.test.mjs`: PASS, 79/79. The event-147 case checks user-then-partner order, rejects wrong-owner and unsequenced rows, preserves raw rows through codec round-trip, and confirms the formatter remains unmapped.
- Focused event-93 use, sect-master revival, and event-147 relationship tests: PASS, 3/3.
- Event-65 regression: PASS, 14/14. Syntax checks and `git diff --check`: PASS.
- The full suite and controlled build 1.368 comparison were not run. Event-147 native rendering and original-app save acceptance remain unverified; matrix rows 6 and 15 stay partial.


## Formatter binding follow-up

A further read-only check found that the local `infohistory.txt` instruction dump includes the third dispatch range at `0x00B00B9C` but does not include the table bytes needed to resolve event 147's cell. The hash-pinned event-123 analysis independently maps its seven-slot body to `0x00AFAA80` (table halfword `0x0827`) and verifies the array allocation there. `0x00AFAB60` lies inside that body; its first output write uses the array in `X20` at slot 1, without an allocation at that address. The event-147 text resources `eventt1470` and `eventt1471` are present in the same-build resource export, but the checked-in evidence does not bind them to `infohistory.re`.

Because the current workspace lacks the pinned `UnityFramework` file, the third-table cell cannot be re-read here. No event-147 display branch was added. The raw personal-history archive projection remains the only repaired event-147 behavior; formatter rendering and original-app save/display acceptance stay open.

## Superseding formatter correction and local rendering repair

The preceding follow-up was incorrect: it searched the workspace but missed the installed application artifact. The pinned framework is available at `/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework` (SHA-256 `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`), and the matching metadata is at `/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/global-metadata.dat` (SHA-256 `378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e`). `research/evidence/native-infohistory-high-dispatch-analysis.json` now records the third-table event-147 cell, its formatter target, the four-value input, five ordered output segments, and the same-build resource bindings.

The local archive adapter now decodes `[147, pillUserId, partnerId]` only when the archive owner is one of two distinct nonnegative participants. The personal-history display now emits the confirmed order: captured-year prefix, pill-user name, `eventt1470`, partner name, `eventt1471`. The existing archive regression was updated to check both participant-owned rows and those five segments. `src/game.mjs` also captures the native year for sect-history event IDs 143–146 and 148 so local records retain the formatter's year input.

Static formatter analysis passed (`PASS: event 147 resolves to its five-segment personal-history formatter`); `node --check` passed for the changed modules and existing regression file; `git diff --check` passed. The test suite and original app were not run during this repair. Original build 1.368 save/reload acceptance, history-screen layout, and rendered runtime comparison remain unverified; this repair does not close the broader save-compatibility matrix row.
