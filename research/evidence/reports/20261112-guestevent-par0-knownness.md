# Guard guest-event follow-ups on native par0 evidence

Date: 2026-11-12 (Asia/Taipei)

## Finding

The non-family `root.guestevent` path checks `flags.Contains(30)`, then calls `root.checklive(par0)` before drawing the event-179 gate or entering the ordinary selector. The prototype previously collapsed an absent or unknown `par0` into `checklive == false`, which could consume a selector roll and overwrite the existing event despite missing input evidence.

The pinned `root.checklive` first handles `-1` as false, then checks the persons dictionary and reads the target. A missing dictionary key returns false only when absence is established. For a present target, flying state can call `person.set_live(false)` before the remaining live, pet, leave, onevent, and guest gates.

## Repair

`scheduleNativeAddayGuestFollowup` now requires a known Int32 `par0` whenever flag 30 is present. The `-1` sentinel remains a known false result. A present target goes through the existing ordered `checklive` prefix model; unknown target state leaves scheduling unresolved. A missing target is known absent in a local-only roster, or in a native-import roster only when the pinned persons Dictionary order proves it absent. Partial native imports no longer infer false from an incomplete local projection.

The guard applies to the shared scheduler used by native guest-event follow-up routes, including events 55–58, 61–62, 65–67, event 179, and mapped adday creation paths. Test fixtures that exercise known scheduling now provide the source's native `fly` and `par0` knownness explicitly.

## Evidence

- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt`, SHA-256 `04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4`: `root.guestevent` and `root.checklive` control flow. `checklive` entry is `0x00B727B0`; it returns false for `-1`, uses Dictionary `ContainsKey`/`TryGetValue`, calls `person.set_live(false)` for a flying target, and evaluates the known live-state fields before returning true.
- Native imports set `nativePar0Known` only when the source `par0` is a valid signed Int32; see `src/native-save-import.mjs`.
- `test/native-event67-expiry.test.mjs` covers unknown par0, missing target under unproven native Dictionary completeness, and the known `-1` sentinel.

## Verification and limits

- `node --test --test-reporter=spec test/native-event67-expiry.test.mjs`: **8 passed**.
- `node --test --test-reporter=spec --test-name-pattern='event 56|event 57|event 58|event 61|event 62|event 65|event 66|event 67|guestevent|guest event' test/game.test.mjs`: **53 passed, 430 filtered**.
- `node --check src/game.mjs`, JavaScript syntax checks for both affected test files, and `git diff --check`: **PASS**.
- The native App is unavailable. No controlled runtime replay, Unity RNG comparison, original `.sa` acceptance, or visual parity is established; affected matrix rows remain partial.
