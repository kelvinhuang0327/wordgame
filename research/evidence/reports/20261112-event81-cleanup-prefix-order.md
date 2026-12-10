# Event 81 ordered relationship-cleanup prefix

Date: 2026-11-12 (Asia/Taipei)

## Finding

The pinned `person.addday` event-81 path computes the mapped job, then calls `clearenemy`, `clearrefriends`, and `clearfriends` in that order before candidate selection. Each cleanup visits its own list and mutates it as entries are processed. The prototype previously preflighted IDs across all three lists and candidate state before starting any cleanup. A missing later reference could therefore suppress earlier native cleanup effects.

`clearenemy` and `clearrefriends` also perform per-entry dictionary lookup before their live/self checks. If a later key is missing, any earlier removals in that list have already happened.

## Repair

Event 81 now executes the three cleanup passes in native order. The mapped job remains an input to the cleanup prelude; sex, tags, partner, and other candidate-selection fields are validated after cleanup. The enemy and refriends passes resolve entries progressively and retain completed removals if a later entry is unknown. The friends pass uses the existing ordered cleanup helper, which reports its known prefix. A missing key throws the locally tagged native exception only when complete same-build dictionary provenance proves absence. Any unresolved cleanup returns before event-81 selection RNG and reports the completed counts for prior passes.

## Evidence

- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt`, SHA-256 `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`: `person.addday` instructions 919, 922, and 925 call `clearenemy`, `clearrefriends`, and `clearfriends` in order; the cleanup method bodies show per-entry `Dictionary.get_Item` and direct list removal.
- `research/evidence/native-event81-113-prompt-analysis.json`, SHA-256 `d9d592aec870cb0a63822c72942312aad84c17b385ca3d21e5e752a012080f90`: event-81 entry gates and ordered pre-selector cleanup calls.
- ``.research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2.txt``, SHA-256 `9bacfa19885eb07f95bae3563fbe85623aff0b4c0bc59101209b9007535ddaeb`: same-build missing-key exception path used by the guarded typed-throw model.

## Verification and limits

- `node --test test/native-event81-producer.test.mjs`: **20 passed**.
- Focused `test/game.test.mjs` selection for event 81, event 34, and native `clearrefriends`: **16 passed**, 453 unrelated cases filtered.
- The focused cases cover cleanup before an unknown source-sex selection gate, cleanup order, partial-prefix retention for later missing enemy/friend keys, and a provenance-proven missing-key throw before selector RNG.
- `node --check src/game.mjs`, `node --check test/native-event81-producer.test.mjs`, and `git diff --check`: **PASS**.
- The full suite and controlled original-app replay were not run. The event-81 RNG prelude, dictionary order parity, and overall original-app behavior remain partial.
