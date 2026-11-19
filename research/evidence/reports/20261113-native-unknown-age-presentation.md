# Unknown native age presentation

Date: 2026-11-13 (Asia/Taipei)

## Finding

The recovered face renderer selects the child face branch at ages 0–14 and the adult branch from age 15. Several prototype UI paths used the stored numeric `person.age` directly, even when `nativeAgeKnown` marked that value as a placeholder. Championship eligibility already withheld unknown-age candidates from the master picker, but the candidate card still displayed the placeholder and rendered its age-specific face.

## Change

- `avatarHtml` now passes `getNativeKnownAge(person)` to the age-dependent renderer. Unknown age falls back to the existing generic portrait.
- The championship candidate card displays `年齡未知` when the marker is false.
- The palette preview explains that it cannot select the native child/adult branch while age is unresolved.
- The championship UI fixture now explicitly supplies `fly: false`, a required known picker-state input.

## Verification

- `node --test --test-reporter=dot --test-name-pattern='battle page separates the championship entry gate from demon-hunt controls' test/ui.test.mjs`: PASS, one selected test.
- The regression checks that known-age candidates retain the native portrait, unknown-age candidates show no numeric placeholder or age-dependent portrait, and the palette preview discloses the unresolved branch.
- `node --check src/main.mjs test/ui.test.mjs` and `git diff --check` passed.

## Remaining gap

This is prototype-side unknown-data disclosure. It does not establish how build 1.368 renders an age value missing or malformed in an imported archive. Rows 6 (Age and recovery) and 18 (Sect championship) remain `PARTIAL_MODELED`.
