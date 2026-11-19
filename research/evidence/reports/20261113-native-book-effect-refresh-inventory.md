# Native book-effect refresh inventory for build 1.368.4

Date: 2026-11-13 (Asia/Taipei)

## Finding

The hash-pinned `person.addbookeff` caller scan covers all 161 Assembly-CSharp ISIL text files and finds exactly nine direct calls. The three calls inside `person.addday` are at `0x00B0E098`, `0x00B0E47C`, and `0x00B0E764`; the same-build branch analysis maps them to rare-awakening events 99, 100, and 98. The prototype runs the corresponding book, equipment, and legacy refresh after changing the person's linggen state. No additional direct `person.addday -> person.addbookeff` call exists in the scanned files.

The modeled breakthrough, heal, and longevity pill actions do not change the known book-condition inputs (sex, linggen flags, linggen ID, native level, and fifth-slot selector). The wash-root pill changes linggen conditions and already refreshes the effect vectors. Unmodeled native callbacks and indirect callers are not ruled out by this direct-call scan.

## Change

No product behavior changed. The analyzer and replica matrix now distinguish the mapped event 98–100 refresh calls from still-unknown indirect callers, external book-collection changes, and cold `dns` initialization. This removes the stale claim that other direct `person.addday` refresh branches remain unimplemented. Growth and breakthrough row 3 remains `PARTIAL_MODELED`.

## Verification

- `python3 -B scripts/analyze_native_person_book_effects.py`: PASS; the analyzer pins all nine ARM64 calls and scans 161 ISIL files for additional direct callers.
- Focused `test/game.test.mjs` selection for rare-awakening gates, effect-vector refresh, and `advanceSeason` integration: PASS, 3/3; 487 unrelated tests filtered.
- `python3 -m py_compile scripts/analyze_native_person_book_effects.py`: PASS.
- `git diff --check`: PASS.
- No controlled original-app interaction was possible; runtime behavior outside the mapped direct calls remains unverified.

## Remaining scope

Standalone cold `dns` initialization, indirect callers outside the scan, changes to the global book collection and when existing people refresh from it, unresolved fifth-slot condition meaning, and controlled original-app behavior remain open.
