# Native W3–W6 assignment appends by saved `lv`

## Finding

The retarspeed repair made imported `work{type}tar{target}lv` authoritative for preview iteration, but the W3–W6 assignment helper still chose its next slot from a roster count reconstructed from current `_job` codes. If saved `p{index}` entries and projected job codes disagree, assignment could overwrite an existing saved slot.

## Change

`appendNativeWorkMemberSlot` now uses the imported `lv` key (missing means zero) when an integer map exists. It rejects malformed or out-of-range bounds, assigns the next native job code at that index, and lets the existing commit path preserve prior `p` entries while writing the new person and incremented bound. Local-only games still use their projected roster count.

## Pinned evidence

- `research/evidence/native-work-role-paths.json` pins the `root.showworktar` add callbacks: they write a placeholder at the captured `lv` index, then increment and save `lv`. Its `retarspeed` trace confirms the loop visits every p slot below that bound and preserves holes.
- The evidence is for installed build 1.368/4; the root ISIL SHA-256 is `04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4`.

## Verification and scope

- Focused W3–W6 assignment, role-code, slot lifecycle, and retarspeed tests: **13 passed, 0 failed**.
- The new regression deliberately gives the imported map `lv=1, p0=<saved person>` while the projected role count is zero; assignment appends at slot 1 and preserves p0.
- `node --check src/game.mjs`, `node --check test/game.test.mjs`, and `git diff --check`: **PASS**.
- Original-app interaction and the full suite were not run. Matrix row 10 remains `PARTIAL_MODELED`; indirect roster mutations and original runtime parity remain open.
