# Event81 generated face queue rollback

Date: 2026-11-12 (Asia/Taipei)

## Finding

The pinned event81 route calls `root.savenewface` after `root.creatperson`, before its family, level, age, equipment, and guest-event random draws have all completed. The local model likewise enqueued the generated face before those later draws. Event51 automatic recruitment and the B14344 fallback guest also enqueue face rows before all creation draws have completed. When an injected draw was malformed, those routes could discard the candidate while leaving a durable `nativeFaceSaveQueue` row behind; event51 could also leave its already-generated equipment. A later archive projection could then contain rows for a person absent from the roster.

## Change

- A shared queue snapshot now lets event81, event51 auto-recruitment, and B14344 fallback rollback an uncommitted face row while preserving any earlier queue entries.
- Late RNG failure paths now remove the face row along with any generated equipment and equipment-ID allocation.
- Rollback preserves the original queue array identity and earlier entries; when the queue did not exist before generation, the failed attempt removes the property it created.
- Each generated-person path now returns an explicit unknown result if the bounded face queue refuses the append, rather than proceeding with a candidate whose face save was not queued.
- `advanceSeason` now stops this person's later adday gates after an unresolved event81, auto-recruitment, B14344 fallback, or partner-child prefix, because its unknown draw count would shift the shared RNG stream.
- Once an unresolved prefix has consumed draws (or its draw count is explicitly unknown), the stop covers the process-wide stream: later non-pet roster callbacks are listed as unresolved and left unchanged; pet age-only updates continue. A scheduled annual checkprot draw and a due ordinary exploration reward draw are also withheld. Zero-draw preflight gaps do not taint the later roster. The UI reports the stopped scope. This is a conservative prototype boundary; it does not claim the original app stops processing.

## Verification

- Focused event81, auto-recruitment, and B14344 fallback suites: 43 passed, 0 failed.
- Malformed event81 family/level/age cases and malformed auto-recruitment/fallback late draws assert that no queue mutation remains. Late failure tests also verify preservation of a pre-existing queue's identity and contents.
- A full bounded queue refuses the event81 candidate without adding the guest, equipment, or prompt.
- advanceSeason integration regressions inject invalid event81, auto-recruitment, B14344 fallback, and partner-child draws and verify that no later gate consumes the shifted stream.
- The event81 cross-roster regression also verifies later people remain unchanged and the annual post-ctoday RNG gate is skipped. A focused UI test verifies the user-facing stop notice; seven selected guest-expiry and RNG-stop UI tests pass, with unrelated UI cases filtered.
- `node --check` passes for `src/game.mjs` and the three focused test files.

## Remaining scope

This closes a local rollback defect across three generated-person branches, not their full native behavior. Generated-creator field parity, complete `createquip` effects, the 135-callsite preselector's dynamic draw sequence, process-wide Unity RNG state, other unresolved adday prefixes, guest-event expiry behavior, native save acceptance, and controlled original-app comparison remain unresolved. Replica-matrix row 19 remains `PARTIAL_MODELED`.
