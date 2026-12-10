# Native adday flag-30/par0 gift prefix

Date: 2026-11-17 (Asia/Taipei)

## Finding

The previously unmodeled ordinary `person.adday` fall-through now evaluates
the recovered flag-30 and `par0`/`root.checklive` gates, consumes the event-179
`Random.value` sample at the float32 1/3600 threshold, and resolves a unique
`root.freeequip` candidate when the saved equipment, ownership, damage,
condition, and source-slot data are complete.

Known gate misses reach `0x00B14110` with the correct number of draws, then
continue through the newly mapped rare-refriend gate when the preceding state
is known. A successful gift roll and unique candidate now transfers
ownership to `par0`, sets the equipment change flag, runs both known `fallin`
calls in native order, and writes the root plus two personal event-179 rows
before entering that rare-refriend prefix. An unresolved `fallin` still stops
the shared stream before the continuation. The native
`person.setfriends` dirty flags are also applied to both people when its
family/enemy gates pass.

The two `fallin` calls use the existing known-input model and consume their RNG
in order. When a call's relationship inputs are unknown, the owner transfer
and unconditional histories are retained, but the remaining relationship/RNG
tail is reported unknown and later shared-stream outcomes are not simulated.
The `root.flashequipbt` callback updates presentation; it is recorded as a
save-neutral, unrendered callback rather than treated as persisted game state.
When native history year, sequence, and archive row encoding are known, the
recipient/source records also project into `persons_log` in writer order and
survive the local save-directory codec round trip. The event-179 text
formatter is now mapped to five ordered output segments and implemented for
known people and equipment: date, source name, `eventt1790`, recipient name,
and equipment name. Any later `person.adday` branches remain unresolved.

## Evidence

- Target: build 1.368.4 UnityFramework, SHA-256
  `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`.
- `research/evidence/native-social-gift-disassembly.txt` pins
  `flags.Contains(30)`, `root.checklive(par0)`, the 0x3991A2B4 event roll,
  `root.freeequip(current.id, current.par0)`, and the setter call at
  `0x00B13F34`.
- `research/evidence/native-freeequip-selection-analysis.txt` maps the
  category 0–4 scan, owner and `mar` filters, source equipped-item exclusion,
  `person.ccond`, and the unresolved within-category tie order.
- Hash-pinned `person.setfriends` code marks both people `onchange=true` after
  its relationship gates pass; the model now carries that dirty state through
  either successful `fallin` call.
- Imported `nativeEquipmentType` preserves `equip.type` for event 179. The
  candidate-selection helper refuses incomplete source equipment slots,
  ambiguous candidates, and unresolved condition/owner fields.
- Hash-pinned `infohistory.re` dispatch target `0x00B01E60` reads year,
  source ID, recipient ID, equipment type, and equipment ID at the recovered
  indices, then writes five output slots in formatter order. The native
  Traditional Chinese resource is `eventt1790` (“贈送了恩人”).
- The archive decoder now accepts event-179 `persons_log` rows only for one of
  the two participants and a valid equipment type/ID; the display uses the
  same unique native equipment lookup as event 142.

## Verification

- New focused regressions cover flag-30 and live-par0
  gate misses, the event-roll miss plus rare-refriend gate with four total
  draws, owner transfer, both
  directional `fallin` effects and their RNG order, history writer order and
  payloads, both relationship dirty flags, save validation, known
  checklive/checkguestlive predicates, and the unresolved bodies reached
  through `0x00B16190` and `0x00B16244`.
- `test/native-adday-fallback.test.mjs`: 7 passed, 0 failed.
- The follow-up rare-refriend integration regressions pass with the high-rate
  `List.Remove` correction: 2 selected, 0 failed. See
  `20261117-native-adday-rare-refriend-prefix.md`.
- The selected `test/game.test.mjs` par0-gift, high-rate-refriends, `fallin`,
  and guest event-179 regressions pass.
- The focused `test/native-archive-view.test.mjs` event-179 projection test
  passes, including recipient/source row order and save-directory codec round
  trip.
- Focused event-179 history display and adjacent event-142 display regressions
  pass, covering raw archive decoding, resource-token order, participant and
  equipment validation, and unresolved local equipment names.
- `scripts/analyze_native_infohistory_high_dispatch.py` and the history text
  resource generator pass with event-179 formatter inputs, stores, and
  `eventt1790` recorded in their generated evidence.
- `test/native-adday-partner-breakthrough.test.mjs`: 14 passed, 0 failed.
  The two prior season-integration expectations asserted event 91/92 before
  the unresolved continuation reached through `0x00B16244`. The fixtures now
  declare constructor-known empty `flags`, and those tests verify the model
  stops at that boundary rather than jumping over unmodeled adday code.
- Source/test syntax checks and scoped `git diff --check` pass.

## Limits

Social-relations Row 13 remains `PARTIAL_MODELED`; the ordinary event-179 gift
and immediate rare-refriend prefix now have modeled state-changing behavior.
Known checklive/checkguestlive inputs are evaluated: either true result stops
at the unresolved `0x00B16190` body, while both false reach the unresolved
later body through `0x00B16244`. Other adday routes and free-equipment
within-category tie order remain open. The history text segments are modeled,
while original UI wrapping and native-runtime comparison remain unverified.
This increment does not complete Row 13 or the 27-row objective. The native App
was unavailable, and no controlled build 1.368 replay or full-suite run was
made.
