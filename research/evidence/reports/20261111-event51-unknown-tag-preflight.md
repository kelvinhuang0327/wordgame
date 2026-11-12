# Event 51 decline with incomplete native tags

Date: 2026-11-11 (Asia/Taipei)

## Scope

Replica-matrix row 19 (native auto-recruitment event 51). Event 53 can append
tag 15 to the new guest on either live branch. Imported malformed tag lists are
preserved as unknown, so a local tag append would otherwise leave the archive
row unchanged during projection.

## Native evidence

`research/evidence/native-event51-callback-analysis.json` is hash-pinned to the
installed build and maps the event-53 `person.addtag` call at `0x00BD89A4`.
The event-53 outcome roll precedes the two live guest branches, so the prototype
cannot know whether tag 15 is needed until after consuming RNG.

## Change

`resolveNativeEvent51Proposal(..., 'decline')` now checks tag-list completeness
before it removes the pending prompt, changes either person, or draws RNG. If
the imported tag list is unknown, it returns
`{ ok: false, status: 'event-person-tags-unknown' }` and leaves state untouched.
Known-list branches now use the shared native tag-add helper.

## Verification

- `node --check src/game.mjs` and `node --check test/native-autorecruitment.test.mjs` pass.
- `node --test --test-reporter=spec --test-name-pattern='event51' test/native-autorecruitment.test.mjs` passes 4 selected tests; 12 unrelated tests are filtered.
- `node --test --test-reporter=spec --test-name-pattern='event51 explains that decline remains pending when imported tags are incomplete' test/ui.test.mjs` passes 1 selected UI test; 128 unrelated tests are filtered.
- The new regression asserts zero RNG draws, retained prompt, unchanged people, and unchanged history when tags are unknown.
- The UI regression confirms the user sees why the decision stays pending and that the saved event and malformed source tags remain intact.

## Limits

This verifies the prototype's fail-closed behavior only. Known-list event-53
outcome parity still depends on the separate RNG, creator-field, save/reload,
and original-app comparison gaps. Matrix row 19 remains `PARTIAL_MODELED`.
