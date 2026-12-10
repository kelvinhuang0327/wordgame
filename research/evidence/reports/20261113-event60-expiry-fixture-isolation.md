# Event 60 expiry fixture isolation

## Finding

The focused event-60 xun tests used fixed RNG prefixes that assumed earlier roster callbacks consumed a small, stable number of draws. On the current tree, incomplete relationship state in earlier live people can stop the shared adday RNG stream before the event-60 guest is reached; supplying complete state instead makes those unrelated callbacks consume many more draws than the old fixture assumed. The resulting failures were test setup/order failures, not evidence of an event-60 handler defect.

The six event-60 xun fixtures now move the target guest to the front of the test roster. This exercises the xun dispatcher and event-60 callback with only the selector and delay samples relevant to each route, without claiming the native dictionary order or cross-system RNG prefix is known.

## Verification

- Event-60 game, import, archive-view, and history-display selection: PASS 6/6 selected tests; 751 unrelated cases filtered.
- Product event-60 behavior was not changed for this fixture correction.
- Original build 1.368 was unavailable; roster-order parity and full native replay remain unverified, so matrix row 25 remains partial.
