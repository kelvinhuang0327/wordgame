# Event 62 checklive flying-death prefix

Date: 2026-11-12 (Asia/Taipei)

## Finding

The installed 1.368 switch maps event 62 to `0x00B0EA40`. In the candidate scan, after reading the candidate's native job discriminator, the handler calls `root.checklive(candidateId)` at `0x00B0EB3C` before later level, relationship, tag, and random gates. The hash-pinned `root.checklive` body first reads the fly flag at `person + 0x68` and calls `person.set_live(false)` when it is true; it then evaluates pet, live, leave, onevent, and guest flags.

The previous event-62 model required all six live-state flags to be known before calling its checklive model. A candidate with a known `fly=true` and an unknown later flag therefore skipped the earlier native death write. The model also returned immediately when the normalized job discriminator was unknown, even though the native job value gate follows `root.checklive`, the level comparison, and the source relationship-list checks.

## Repair

Event 62 now evaluates the checklive prefix in native order. It applies the known `set_live(false)` transition for a flying candidate and records it in `candidateLiveEffects`. That setter makes the live gate false, so the scan advances. A later unknown candidate input remains unresolved while the earlier death prefix stays applied. For non-flying candidates, an unknown checklive flag stops at its actual gate. An unknown job discriminator is now reported only at the native job gate, after checklive, level, and relationship checks have run.

## Evidence

- `research/evidence/native-legacy-creation-analysis.json`, SHA-256 `a26d63e1dd350d36e75b62f501d9b19f13d8ae72b6d5f342b6ebadc253f7c19b`: pins event 62's switch entry to `0x00B0EA40`.
- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt`, SHA-256 `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`: event 62 calls `0x00B727B0` (`root.checklive`) at `0x00B0EB3C` during candidate enumeration.
- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt`, SHA-256 `04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4`, and `research/evidence/native-combat-eligibility-disassembly.txt`, SHA-256 `dbbb5a3871a700b87bead3ded5a9d899ab982a9797361b879b55d869377d6ebb`: pin the `root.checklive` fly setter before its later live gates.
- `test/game.test.mjs`: a regression verifies the flying-candidate death write survives a later unknown candidate job and that no event-62 history is fabricated.

## Verification and limits

- Focused event-61/62 game tests: **4 passed**, 479 unrelated tests filtered in the current test file.
- `node --check src/game.mjs`, `node --check test/game.test.mjs`, and `git diff --check`: **PASS**.
- The native app was unavailable. Full event-62 candidate/order parity, whole-xun Unity RNG state, and controlled runtime comparison remain unresolved; replica-matrix row 4 remains partial.
