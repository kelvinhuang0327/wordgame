# Event 112 exact history resource key

Date: 2026-11-12 (Asia/Taipei)

## Finding

The event-112 localized text key was previously identified as the sole event-112 candidate in the same-build TextAsset. That was indirect evidence. The personal and sect formatter branches now have direct raw-binary StringLiteral bindings.

For `history.re`, ARM64 instructions at `0x00ADC7A4` / `0x00ADC7A8` / `0x00ADC7AC` resolve to the string-usage slot at Mach-O VA `0x1E6B038`; the metadata StringLiteral handle is `0xA0004B6B` (kind 5, index 9653), which decodes to `eventt1120`. The lookup call at `0x00ADC7B8` targets `0x00CC027C`.

For `infohistory.re`, instructions at `0x00AFEC40` / `0x00AFEC44` / `0x00AFEC48` resolve to that same slot and handle; its lookup call at `0x00AFEC54` also targets `0x00CC027C`. The hash-pinned `resources.assets` TextAsset maps `eventt1120` to `的靈寵成功化形為`.

The analyzer now checks both instruction paths, the shared literal address, StringLiteral kind/index/key, and the localized TextAsset value. It no longer relies on candidate uniqueness to select the event-112 key.

## Verification

- `python3 -B scripts/analyze_native_event112_pet_transformation.py`: PASS; both formatter lookups resolve to the same metadata StringLiteral index 9653 and exact key `eventt1120`.
- Original-app rendered line wrapping, year refresh timing, and controlled event playback remain unverified. Sect segment order still uses the pinned ISIL branch plus shared formatter evidence; a complete REA/Ghidra dossier remains unavailable.
- Matrix row 26 remains `PARTIAL_MODELED`; this key binding does not close the remaining event, RNG, or original-app behavior gaps.
