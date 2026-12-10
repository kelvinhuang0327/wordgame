# Native event-34 setfriends0 knownness

Date: 2026-11-14 (Asia/Taipei)

## Scope

Replica matrix item 13, Social relations. The same pair validator also feeds the generated-guest event-34 route recorded under item 19.

## Evidence

- `research/evidence/native-event81-113-prompt-analysis.json` records the event-81 proposal append order: both `setfriends0` calls run before either person's `onevent` flag and before prompt enqueue.
- `research/evidence/native-autorecruitment-analysis.json` maps the event-81 generated-guest route into the native event-34 prompt queue.
- `research/evidence/native-lifespan-pill-analysis.json` pins `person.setfriends0` list behavior: it may remove the receiver's first friend and that old friend's reciprocal `refriends` entry.
- The native importer preserves per-list relationship provenance. A raw array can exist locally while its serialized source remains explicitly unknown.

## Repair

The event-34 proposal preflight now validates both directional `setfriends0` calls using their exact consumed fields and lists. This checks each first friend's reciprocal `refriends` list before any prompt flags or queue entries are written. The shared event-55 initial friendship path now checks only its own `setfriends` inputs; its conditional `setfriends0` replacement is validated at the later callsite, preserving the already-known RNG and gift/history tail when replacement input is unknown.

## Verification

- Focused `test/game.test.mjs` selection matching `event 34|event 55`: 33 passed, 538 unrelated cases skipped.
- The event-34 regression verifies an unknown old-friend reciprocal list prevents the relationship proposal write. The event-55 regression verifies an unknown old-friend list prevents replacement while mapped equipment and event-55 history effects continue.

## Remaining scope

This validates prototype guards for the mapped relationship writes. It does not establish Unity global RNG parity, prompt rendering/click parity, controlled original-App behavior, or full social-system equivalence. Matrix items 13 and 19 remain `PARTIAL_MODELED`.
