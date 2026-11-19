# `root.savenewface` direct callsite census

Date: 2026-11-13 (Asia/Taipei)

## Scope

This is a bounded evidence increment for save-compatibility matrix row 15. The analyzer scans every `*.txt` file under the pinned build 1.368/4 `Assembly-CSharp` ISIL dump and records each directly named `Call root.savenewface, X0, X1` instruction.

## Result

- The scanned tree contains 161 files. Its sorted path plus per-file SHA-256 manifest is `b39363e62eb9b7ecbc3cdf43cef313bd1a9f60b5ffb6c86a49799431a6d1c3fe`.
- The scan finds 15 direct callsites: 11 in `person.adday`, one in `person.leaveevent`, one in `root.disstartgame`, one in `root.dischampion`, and one in `root.loadgame.MoveNext`.
- The native sparse-load repair's `root.creatperson` call does not itself appear as a direct `root.savenewface` caller in this census. The separately pinned `root.loadgame.MoveNext` callsite is the later face-lookup path after repair insertion.

This narrows the direct managed callsite inventory for the mapped assembly. It does not prove that no indirect/delegate/reflection call exists, exclude another assembly or native plugin, or establish the lifetime of the temporary creator-ID face entry. It also does not demonstrate that the generated `.sa` archive is accepted by the original app.

## Verification

- `python3 -B scripts/analyze_native_person_face_lookup_miss.py`: PASS; binary/metadata/source pins and all 161 ISIL inputs match, 15 direct callsites found.
- `git diff --check`: PASS.
- No gameplay code changed; no test suite or original-app save/reload was run.

Save-compatibility row 15 remains `PARTIAL_MODELED`.
