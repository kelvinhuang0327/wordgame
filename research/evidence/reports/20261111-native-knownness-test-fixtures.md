# Native knownness test fixture corrections

Date: 2026-11-11 (Asia/Taipei)

## Scope

Restore accurate test preconditions for native apprentice-list knownness and
separate native cday experience behavior from the local prototype fixture.

## Change

- Championship and deadfly unknown-roster cases now set
  `nativeApprenticesKnown: false`, matching the list-specific certainty gate
  used by the implementation. Clearing only the broader relationship marker
  does not make a separately confirmed apprentice list unknown.
- The prior xun-experience case used the local sample game but asserted a
  native cday cache. It now checks the local estimate and absence of a claimed
  native speed. Native float32 advancement remains covered by the native
  founder and native partner cday tests.
- No product source behavior changed for these three corrections.

## Verification

- `node --test --test-reporter=spec test/game.test.mjs`: 443 passed, 0 failed.
- Native event-93 archive adapter tests: 63 passed.
- Native personal-history display tests: 88 passed.
- `npm run analyze:native-event93-personal-history`: PASS.

## Limits

These corrections align test fixtures with the existing per-field knownness
model. They do not close the person-creation, age/recovery, championship, or
growth/breakthrough matrix items, and they do not establish original-app
behavioral equivalence.
