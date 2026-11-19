# Native longevity-pill relationship knownness

Date: 2026-11-14 (Asia/Taipei)

## Scope

Replica matrix item 9, Pills and healing. This increment addresses uncertainty in the mapped relationship follow-up after a successful longevity-pill use.

## Evidence

- `research/evidence/native-lifespan-pill-analysis.json` is hash-pinned to build 1.368/4. It records `root.useitem2` calling `person.setfriends0` for a partner, then walking the pill user's `refriends` list and calling `person.setfriends` for resolvable people.
- The same analysis records that `setfriends0` replaces the partner's first friend and synchronizes the old friend's reciprocal `refriends` entry when present. These operations consume the source friend list, relationship gate fields, and the old friend's refriends list.
- The importer can normalize unavailable fields into empty arrays. Such arrays are not proof that the native serialized list was empty; per-list markers retain whether imported refriends and friends were actually established.

## Repair

- The relationship follow-up now requires exact provenance for the pill user's `refriends` list before iterating it.
- The pill user's partner ID must be known before choosing the partner/no-partner branch.
- Partner replacement now uses the shared `setfriends0` input validator, including exact provenance for the partner's friend list and the replaced friend's reciprocal refriends list.
- After the verified `setfriends0` prefix, the partner's own partner ID must be known before choosing the reciprocal/nonreciprocal event-147 branch. If it is unknown, the prefix is kept and the ambiguous history/partner-field writes are skipped.
- Each refriends callback now requires exact provenance for the fields and lists consumed by `setfriends`.
- When a required relationship input is unknown, the pill's established item effects and event 93 remain applied, while the unresolved follow-up is reported as partial and its uncertain relation/history writes are skipped.

## Verification

- Focused `test/game.test.mjs` selection for longevity-pill and sect-master revival: 11 passed, 558 unrelated cases skipped; this includes the five new knownness regressions.
- Regressions cover unknown pill-user partner identity, old-friend refriends, partner friend list, pill-user refriends, callback candidate friend inputs, and partner reciprocity while preserving the verified `setfriends0` prefix.

## Remaining scope

The change does not establish original-App interaction or rendering parity, Unity RNG state/order, backend item acquisition, or full behavior when serialized relationship sources are incomplete. Matrix item 9 remains `PARTIAL_MODELED`.
