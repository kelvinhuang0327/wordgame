# Event 60 ordered effect prefix

Date: 2026-11-12 (Asia/Taipei)

## Finding

After the native `enemy0 == -1` entry gate, event 60 calls `person.addtag(15)`, writes the event-60 sect history using the prior family and person ID, sets family to 7, then reads the native job code for vacancy cleanup. The guest-event selector runs after those effects.

The prototype previously prevalidated person ID, family, native job, tags, and RNG together before applying any event-60 effect. An unknown later field therefore erased a native prefix that had already happened.

## Repair

Event 60 now keeps the native early return for unknown/non-minus-one `enemy0`, checks the tag list when appending tag 15, checks history fields after that tag write, and checks native job after history and family=7. Missing family/ID leaves the tag prefix visible; missing job leaves tag, history, and family mutation visible. RNG is no longer required before these effects; the family-seven selector reports its own unknown RNG result afterward.

## Evidence

- `research/evidence/native-guest-event60-expiry-analysis.json`, SHA-256 `dc238b826efca1cebb97753f4b0c2a5aa1f189f01662fb462b26d9eaca1517d2`: pins the initial enemy0 gate, tag addition, prior-family history, family mutation, native-job gate, and follow-up order.
- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt`, SHA-256 `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`: event-60 handler at `0x00B101B0` reads enemy0 first; addtag, history, family, and job instructions follow in that order.
- `test/game.test.mjs`: regressions cover tag-before-unknown-history-fields and the tag/history/family prefix before an unknown native job.

## Verification and limits

- `node --test --test-reporter=tap --test-name-pattern='guest event 60' test/game.test.mjs`: **6 passed**, 473 unrelated cases filtered.
- `node --check src/game.mjs`, `node --check test/game.test.mjs`, and `git diff --check`: **PASS**.
- Controlled original-app event-60 replay remains unavailable; row 25 and overall gameplay parity remain partial.
