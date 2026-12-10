# Event 112 and 115 personal history in native archive exports

Date: 2026-11-13 (Asia/Taipei)

## Finding

The hash-pinned event-112 and event-115 writers call `person.addhistory`. Event 112 stores the personal payload `[year, 112, ownerId, petId]` on the owner. Event 115 stores `[year, 115, petId, partnerId]` on the partner. The existing `persons_log` adapter already confirms both row tails, including the event-115 `petId = -1` sentinel. Before this change, those events passed browser-save validation but were not eligible for native `persons_log` archive projection.

## Repair

- Newly produced event-112 and event-115 personal records now receive the same local ordering token used by other archive-projectable history records.
- The native archive projector appends `[personId, ...nativeInputPayload]` only when the owner, event payload, year, record shape, and unique ordering token all match the recovered writer contract.
- Imported records carrying `nativeImportedArchiveRowIndex` remain in the source table and are not appended again.
- Unknown table format/row encoding, malformed payloads, ambiguous sequence values, or mismatched owners fail closed.

The ordering token is prototype metadata; it is not a native save field and does not establish ordering against event writers the prototype cannot export.

## Verification

- Focused native archive event-112/115 projection test passes 1/1, including sequence ordering, malformed rows, parser adaptation, and native `.sa` codec round-trip.
- Event-112 producer and event-115 producer regressions each pass 1/1 and verify the ordering token is assigned.
- `python3 -B scripts/analyze_native_event112_pet_transformation.py` passes its hash-pinned static checks.
- JavaScript syntax checks and `git diff --check` pass.
- Full suite and controlled original-app archive reload were not run.

## Limits

Rows 15 and 26 remain partial. The original app's `.sa` acceptance, end-to-end save/reload behavior, and relative order against unmapped personal-history events still need direct evidence.

## Event-112 sect formatter raw-instruction follow-up

The missing function-level cross-check was attempted against the hash-pinned build-1.368 UnityFramework at `0x00ADC698`. Ghidra did not return a dossier before the 300-second client deadline, so that result remains unavailable and the request was not repeated.

The local `llvm-objdump` disassembly and a new raw-word check in `scripts/analyze_native_event112_pet_transformation.py` independently verify that `history.re` allocates a four-element output array, stores segments at indices 0 through 3, reads the owner and pet IDs from input-list byte offsets `+0x24` and `+0x28`, and resolves `eventt1120` before storing segment 2. The disassembly was reproduced with:

```text
/Library/Developer/CommandLineTools/usr/bin/llvm-objdump --arch=arm64 --disassemble --start-address=0xADC698 --stop-address=0xADC808 /Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework
```

The source UnityFramework SHA-256 is `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`. The current analysis report is `research/evidence/native-event112-pet-transformation-analysis.json` (SHA-256 `8786f0ca0e460a252cce84f4397d522eb463a91fa7cdcfd7473c0abb03be08ed`). `scripts/analyze_native_history_text_resources.py` passes afterward.

This strengthens static segment-order evidence but does not replace a complete Ghidra dossier, controlled app rendering, or save/reload acceptance.
