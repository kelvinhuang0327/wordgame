# 2026-11-12 expulsion confirmation countdown route

## Finding

The expulsion confirmation uses the localized `askexile` prompt through `root.showask`. The hash-pinned full `root.showask` method body configures the shared confirmation panel and its Yes/No listeners; it contains no `root.autoselect` call and does not start a coroutine. The prototype therefore correctly shows no countdown for expulsion, even when the saved auto-select setting is set to countdown mode.

The separate `root.showaskwhitname` path calls `root.autoselect` and starts that coroutine. The same-build auto-select analysis pins its 60-second countdown and immediate-decline modes. The prior visual sample with 34 seconds remaining came from a different relationship prompt and is not evidence of an exile countdown.

## Verification

- `uv run --with UnityPy==1.25.0 -- python -B scripts/analyze_native_exile_button_binding.py`: PASS; verifies the exile callback route and the `showask` versus `showaskwhitname` auto-select distinction against the installed build-4 binary, scene, metadata, and hash-pinned IL2CPP listing.
- `node --test --test-reporter=spec --test-name-pattern='matches the prototype primary tabs' test/ui.test.mjs`: PASS, 1 matched test; the exile Yes/No prompt has no countdown in countdown mode, and opening/declining it leaves the person in the sect.
- `node --test --test-reporter=tap --test-name-pattern='expulsion' test/game.test.mjs`: PASS, 17 passed, 439 skipped.

## Remaining gaps

This closes the exile-specific countdown question at the static call-path level. It does not establish live original-app click behavior, pixel-level prompt parity, timer behavior in other `showaskwhitname` prompts, sect-history year-at-render behavior, or history persistence.

## Pinned source hashes

| File | SHA-256 |
| --- | --- |
| `scripts/analyze_native_exile_button_binding.py` | `22b70994c385e0b82d245be266420b02a50cf0336244c47aac93f195b0e5c547` |
| `test/ui.test.mjs` | `da59d49c4d22801a0b4156c654f61fe1efb8e2ac9f18fa16736ed23a0219f55b` |
| `research/evidence/native-exile-button-binding-analysis.json` | `dc6a793f363e65cc291dd71b221476d2e51e6b9bde9581d4dc541de60606166f` |
| `research/evidence/native-autoselect-analysis.json` | `bc9760964aac796dfdb31eb0de249991ae6d1ace0d2bf2553bffd339d381c34f` |
| `research/evidence/native-relationship-autoselect-routes-analysis.json` | `82342ef0635ee1fa0d9ecb316fc519b80e52e80b8ccc655b1c8c8e93693c2c5b` |
| `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt` | `04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4` |
