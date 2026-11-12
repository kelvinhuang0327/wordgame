# Native `person.wedding()` family tail

Date: 2026-10-30

## Pinned inputs

- Shipped binary: `/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework`
  - SHA-256: `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`
- Raw ARM64 slice: `research/private/samples/person-wedding-ghidra-slice-20261030.bin`
  - 6,312 bytes; entry `0xb4a2b4`; SHA-256: `6489ff79040f86e50ecb4c39fbdfa5e8f363d5646b81884f84fe316f53e0fde5`
- REA dossier: `research/evidence/native-person-wedding-ghidra-slice-analysis-20261030.json`
  - Evidence ID: `ev_13f287f923b3621a882eb2a4a5e108b5f1daad09baf3f1cde62c74b9410a531f`
  - SHA-256: `d10be8844063f40cbdf9da82bb4794187db5356f56a7e438c45d44587d7c73cd`
- Cpp2IL native dumps:
  - `person.txt`: `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`
  - `root.txt`: `04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4`
  - `equip.txt`: `10a36808fc505cfc6f233fd7ad8f7ebb9ee1ceef9c21a2b0bacff30a21c81f75`
  - `dns.txt`: `d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28`
- Cpp2IL metadata stubs:
  - `person.cs`: `19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7`
  - `equip.cs`: `bd5a8ea9039f41cac74c2732e07f5df4ee3d5abdc1cb29a8fb635f6103149530`
  - `dns.cs`: `12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701`
- Face-slot mapping: `research/evidence/native-person-face-generation-analysis.json` (`63600674c515424f3a62888def1f569775f9766fa11053ee9f16a8c0a0b277ee`) and `src/native-person-appearance.mjs` (`1a4c9ca7aefa324338061ed43e65c8a1bd7cd12c728cd14dc6395f061e78bec9`)
- `root.freeequip` selection analysis: `research/evidence/native-freeequip-selection-analysis.txt` (`8dec74706d4ac4f4fa56ae5efcf0d366c190ebc2bff32d77713ae4a162187bfd`); typed `cond.cs`: `2da1bdd706a3ed26491792b244bf40a5c511ace8a742de062da61b6a041e5d05`
- Extracted localized string table `research/private/samples/resources.assets-37-af.json`: `262068affe6550f5fa885142e581f7be0fa8667bb905f298927dc7dbd5383934`

## Recovered behavior

The pinned Cpp2IL body for `person.wedding()` is `0xB4A2B4`. It returns immediately for pets. For non-pets, it scans five equipment slots and independently chooses at most one first-eligible item from each of the person's master, father, and mother. A source must be live; the source's item must be owned by that source, have `mar == false`, and differ from the person's item in that slot. Father and mother are skipped when their ID equals the master ID. The master transfer is skipped when the master is also the person's partner.

Transfers run in master, father, mother order. The native setter changes the item's owner and sets its `onchange` flag. The master path removes the person ID from `master.friends`: a successful removal writes event 151; otherwise it writes event 150. Father and mother write events 152 and 153. Each family event uses payload `[eventId, relativeId, personId, itemType, itemLevel]`, adds personal history to the relative and then the person, and finally appends sect history.

After the family equipment tail, `person.wedding()` scans `refriends` and applies the previously recovered events 157, 158, and 159. Event 157 is the living guest branch with one 0.3 roll; otherwise a self-master match writes 158, or a second 0.3 roll may write 159.

The reconstructed `root.doevent` caller order is:

| Event path | Native `wedding()` calls | Modeled local route |
|---|---|---|
| Event 35 acceptance | Candidate at `0xBD785C`, then source at shared tail `0xBD86C0` | `resolveNativeGuestRelationshipProposal()` |
| Event 78 acceptance | Source at `0xBD73C8`, then candidate at shared tail `0xBD86C0` | `resolveNativeRelationshipProposal()` |
| Event 53 decline callback | Caller at `0xBD867C`, then new person at shared tail `0xBD86C0` | `resolveNativeEvent51Proposal()` |
| Event 145 | First participant at `0xBD97AC`, then second participant at `0xBD97F0` | `resolveNativeRelationshipProposal()` callback and marriage-choice modal; direct producer is mapped, upstream eligibility gate remains incomplete |

For event 145, `root.doevent` reads two person IDs from the callback payload, assigns reciprocal partners with `person.setpartner`, adds 10 feel to each participant, clears their `onevent` flags, writes sect and personal event-145 histories, then invokes `wedding()` on both. The pinned string table identifies event 145 as a marriage proposal and its accepted result; event 146 is the rejection branch, which subtracts 5 feel and writes event-146 histories without calling `wedding()`. The callback, save validation, and local choice modal are now implemented. A separate hash-pinned producer inventory identifies `person.addday` loading the `event145` key at `0xB224C8` and calling `root.addevent` at `0xB22528`; the queued payload is `[event145, X20.id, X19.id]` after setting both participants' `onevent` flags. The eligibility and pair-selection logic leading to this block is not yet completely mapped, so the local simulation still does not schedule the prompt naturally.

The local save validator now accepts the recovered personal and sect history payload shapes for events 145/146, 150–153, and 157–159. Focused tests confirm an event-145 wedding can transfer an eligible master item, remove the newly-wedded disciple from `master.friends`, write event 151 histories, and remain a valid save; a deterministic guest-refriend roll also writes event 157 with payload `[157, fami, guestId, weddingPersonId]` and passes save validation.

## Coverage limits

- The REA Ghidra dossier treats the raw slice entry as `entry`; it reports a non-contiguous body of 5,960 bytes across `[0xb4a2b4..0xb4ae2b]` and `[0xb4af74..0xb4bb43]`, 330 blocks, and 166 unresolved calls. It does not recover the 352-byte gap. Cpp2IL remains the companion evidence for the complete method body.
- All six recovered `person.wedding()` call instruction addresses are assigned as above. The event145 callback is modeled; a hash-pinned partial trigger path is now documented below, while auxiliary candidate checks and the alternate branch remain unresolved.
- `equip.set_owner()` also calls `root.flashequipbt(type, id)`. The replica updates owner and `onchange`; the follow-up flash/UI behavior is not represented here.
- Missing relationship, equipment-slot, owner, or item-history fields yield a partial result rather than guessed mutations. Focused event145/146 game and UI tests passed; no native-app runtime acceptance check was run.

## Event145 producer gate: partial static recovery (2026-10-31)

The source is the hash-pinned Cpp2IL `person.addday()` ISIL dump (`e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`) plus direct constant bytes read from the same pinned UnityFramework (`4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`). The `__TEXT` segment has VM address/file offset zero, so the table addresses below are direct file offsets. It narrows, but does not yet fully define, natural scheduling:

- At `0xB1EF20..0xB1EF24`, `Random.value` is compared with `D11`; draws below `D11` enter a preceding equipment/friendship branch, while draws at or above it branch to `0xB1F1C0`. `D11` is loaded at `0xB0DDE8` from data address `0x1A9A528`, whose direct bytes are `17 6c c1 16 6c c1 66 3f`, or float64 `1/360`. This is not the event145 outer gate. The 2026-11-01 event148 threshold audit confirms that this is a local load value, not a route-complete reaching-definition proof for the compare; the `D11` value at `0xB1EF20` remains path-specific/unresolved. The earlier `1/36000` attribution to this compare is unsupported: `0xB0DDE0` loads `D10=1/3600`, and the `1/36000` literal at `0x1A9A530` is not directly loaded into `D11` at the inspected block.
- The event145/143/144 route begins at `0xB1F1C0` with a `Random.value < D10` comparison. `D10` is loaded at `0xB0DDE0` from `0x1A9A520`; its direct bytes `df bc 9a 78 56 34 32 3f` are float64 `1/3600`, as also recorded in [the relationship trigger analysis](native-partner-history-analysis.json). A passing gate performs its own partner/friend and face checks at `0xB1F1D4..0xB1F39C`, tests `X20.friends.Contains(X19.id)`, and then converges on the 143/144 alternate and event145 queue tests. This `1/3600` gate is the event145 route's outer roll.
- `X19` is the `adday()` receiver. Its `partner` (`+0xA4`) must not equal `-1`, and its `friends` list (`+0x140`) must contain at least one item. The observed block reads only `friends[0]` (`List<T>.get_Item(0)` at `0xB1F298`) to resolve `X20`; `X21` is resolved from `X19.partner`.
- The block rejects when `X21` has any of `ispet` (`+0x78`), `_live` (`+0x60`), `_fly` (`+0x68`), or `_leave` (`+0x136`) set, or when `X20.id == X21.id`. It resolves both people through `dns.persons`, then looks up their `dns.personsface` arrays (the typed static declaration is hash-pinned in `dns.cs`). Both arrays must have length above five, and integer element `[5]` must match. The hash-pinned `dns.randomface` analysis maps output index 5 to `c_eyen`, so this gate requires the candidate and the source's current partner to share the same generated eye-style index; it does not require their complete face vectors to match.
- On the preceding `D11` branch, `root.checklive(X20.id)` must return true. The hash-pinned helper at `0xB727B0` returns false unless the ID resolves to a person with `_live == true`, `_leave == false`, `onevent == false`, and `_guest == false`; when `_fly == true`, it first calls `person.set_live(false)` and then returns false. `person.adday()` calls `root.freeequip(X19.id, X21.id)`, retries with `root.freeequip(X19.id, X20.id)` if that returns null, and calls `set_owner(X20.id)` on a returned item. A float32 draw at `0xB1F154..0xB1F16C` branches to `0xB217EC` when it is `>= 0.1`. For `<0.1`, if `X20.friends.Count == 0` and `X20.partner == -1`, or if `X20` has tag 13, the method calls `X20.setfriends(X19.id)` (`0xB402EC`) and branches to `0xB21818`; otherwise it branches to `0xB217EC`. This is a separate equipment/friendship route, not the event145 trigger.
- On the `D10` event145 route, `root.checklive(X20.id)` must return true and `X20.friends.Contains(X19.id)` must pass before the float32 draw at `0xB1F3A0..0xB1F3B8`. A draw `<0.1` branches to the event-143/144 route at `0xB21B48`. If it is `>=0.1`, `X21.master` (`+0x98`) must also be non-`-1`; `-1` branches to the same event-143/144 route. Only after that check does `X20.partner` (`+0xA4`) get tested: `-1` queues event145, while other values continue to later `adday()` logic.

The existing hash-pinned `root.freeequip` selection analysis resolves those calls: p0 is the source and p1 the recipient; it scans equipment categories 0 through 4, selecting the first item whose owner is the source, `mar` is false, whose ID is not already equipped by the source in that category, and whose `cond` passes `recipient.ccond`. The first call therefore tests source gear against the old partner; only if it returns null does the retry test source gear against the friend. A returned item is then assigned to the friend. Category priority is known, but dictionary enumeration order within a category and full `cond.c0..c4` semantics remain uncertain. This behavior is documented in [the free-equipment selection analysis](native-freeequip-selection-analysis.txt); the event145 producer still does not apply it in the prototype.
- The producer then sets both participants' `onevent` flags (`+0x13C`) and queues `[event145, X20.id, X19.id]` at `0xB224C8..0xB22528`, matching the previously recovered event payload.

The `<0.1` branch at `0xB21B48` is a separate relationship outcome, not a no-op: it calls `X20.defriends(X19.id)` and adds `X19.id` to `X20.enemy`, then selects event 143 when `X19.get_sex() == 3` or event 144 otherwise. The localized history text is pinned in `resources.assets-37-af.json`: event 143 names a “亡妻的替身” grievance and event 144 the corresponding “亡夫的替身” grievance. Both branches write personal and sect histories for the pair. The event-143 branch additionally calls `X19.addtag(15)`, sets `X19.fami=7`, `guest=true`, `leave=true`, calls `leavec0()` and `root.guestevent(X19)`, then sets `X20.live=false`, `leave=true`, calls `root.leaveevent(0, X20)`, assigns `X20.partner0=X19.id`, writes event-83 histories, and calls `X20.leavec(-1)`. The event-144 branch returns after its event-144 history writes. These are recovered calls and field writes; the nested guest/leave helpers and all side effects they invoke are not fully modeled.

Interpretation: the producer requires the old partner record `X21` to fail the native live flag gate while the first friend shares that partner's eye-style index; the event-143/144 text describes a deceased wife/husband replacement. Together, this suggests the matching eye slot is used as a lookalike condition for the replacement-spouse story. Only the shared `c_eyen` index is proven; this path does not compare the full face vector.

The observed trigger's receiver, first-friend choice, shared eye-style gate, the separate `1/360` equipment/friendship branch, the event145 `1/3600` gate, its float32 split, local gates, and queue payload are now tied to instruction addresses. Candidate paths outside this block, complete Unity RNG phase/order, nested guest/leave callbacks, and native-runtime prompt acceptance remain unresolved. The prototype now schedules the documented event142 gift and event145 proposal gates when their required state is known; event143/144 alternate effects remain unresolved.

## Event142 personal-history formatter (2026-10-31)

Inputs are pinned to the same UnityFramework (`4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`), metadata (`378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e`), and history ISIL dump (`a6b2dca6c581d1bd2e6dc3f5b6a2672a0b2fbd7db6e9d6ad26837ea941d26cdc`) used by the history-resource inventory. For `infohistory.re(Int32[])`, the second jump table is based at `0x1A9A452`; event142 uses zero-based slot `142 - 0x4E = 64`, halfword `0x1B45`, and target `0xAFF6F8`. Directly reading the pinned file confirms bytes `45 1b` at offset `0x1A9A4D2` and target arithmetic `0xAF89E4 + 4 * 0x1B45 = 0xAFF6F8`.

The branch allocates six output strings and reads the input's year, source ID, recipient ID, equipment category, and equipment ID. Its ordered output is:

1. `event0 + year + event1`;
2. `name{sourcePersonId}`;
3. `eventt1420` (`對`);
4. `name{recipientPersonId}`;
5. `eventt1421` (`體貼入微關懷備至，贈送了法寶`);
6. `equip{category}_{equipmentId}`.

The two event strings are literal keys decoded from pinned metadata handles: `eventt1420` is loaded at `0xAFF814` from slot `0x1E6B250` (handle `0xA0004BF1`, StringLiteral index 9720), and `eventt1421` at `0xAFF884` from slot `0x1E6B258` (handle `0xA0004BF3`, index 9721). The matching Traditional Chinese values are in the pinned `resources.assets-40-af.json` export: `對` and `體貼入微關懷備至，贈送了法寶`. `ieventt142` is not read by this formatter branch.

The equipment token is resolved by `root.showtextwithbt`: it parses category and ID, selects the corresponding root equipment dictionary, and calls `equip.get_name()`. The event formatter builds it with `String.Concat("equip", list[4], "_", list[5])` at `0xAFF8E4..0xAFF914`; the renderer's category dictionary lookup is at `0xB78D24..0xB78D54` and its `equip.get_name()` call is at `0xB78D1C` in the shared name path. `equip.get_name()` may lazily initialize an empty saved `_name`; exact lazy-name parity is not claimed here. The prototype should display the segment only when it has a uniquely matched item and an observed nonempty native name.

The event142 personal-history payload tail is `[sourcePersonId, recipientPersonId, categoryId, equipmentId]`; with formatter year and event code prepended, the full formatter input is `[year, 142, sourcePersonId, recipientPersonId, categoryId, equipmentId]`. `root.showtextwithbt`'s exact visual layout and `equip.initname()` parity for empty names remain unresolved.

## Event142 natural `person.adday()` producer (2026-10-31)

The hash-pinned `person.adday()` block starts its preceding equipment/friendship route with `Random.value < 1/360` at `0xB1EF14..0xB1EF24`. On a hit it requires a non-`-1` source partner and at least one source friend, reads `friends[0]`, rejects an old partner whose `ispet`, `_live`, `_fly`, or `_leave` flag is set, requires the selected friend to differ from that partner, and compares their `personsface[5]` values (the `c_eyen` index). It then calls `root.checklive(friend.id)`, finds gear with `root.freeequip(source.id, oldPartner.id)` and retries against the friend only when the first call returns null, and transfers a returned item to the friend.

After transfer, a float32 `<0.1` roll calls `friend.setfriends(source.id)` when the friend has no friends and no partner, or has tag 13. Other paths reach a second float32 `<0.01` friendship roll at `0xB217EC`. Both personal rows and the sect row receive `[142, sourceId, friendId, equipmentCategoryId, equipmentId]`; event142 history formatting is pinned above. If the gift gate misses, any participant check fails, or both `freeequip` calls return null, control falls through to the independent event145 `1/3600` gate at `0xB1F1C0`.

### Partner-field audit (2026-11-01)

The event142/145 eligibility reads in this block use `person.partner` at `+0xA4`, projected locally as `partnerId`; they do not use `_partner0` at `+0x164`. `0xB1EF28` reads the source's `+0xA4` and skips the event142 path for `-1`; `0xB1EF68` reads it again to find the old partner. `0xB1F180` reads the selected friend's `+0xA4` for the no-partner friendship branch, and `0xB2157C` reads the event145 candidate's `+0xA4` for its unpartnered gate. The prototype now uses `nativePartnerKnown`/`partnerId` at these reads, preserving `_partner0` as an independent field for routes that actually access it. The `person.txt` source dump is hash-pinned as `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be` in `scripts/analyze_native_adday_companion_history.py`.

The constructor analyzer now asserts the `person._partner0` field offset `+0x164` and records that the 8-byte all-ones store starting at `+0x160` initializes both `eventnum` and `_partner0` to `-1`. Save import marks `nativePartner0Known` only when the source `_partner0` is a valid signed Int32; the replica tracks this provenance separately from complete relationship-record coverage. `clearNativeFriends` and the event34/55/71/81 paths preserve unresolved state when an unknown `_partner0` could change a cleanup or event decision; they continue when other known gates make its value irrelevant. Constructor defaults and modeled native writes establish the marker when they set the value. Tests cover imported omission, cleanup refusal without mutation, event71 remaining unresolved when its birth gate depends on `_partner0`, and event64 continuing when cleanup is independent of it.

The prototype reproduces these two ordered gates and their known mutations when all branch inputs are resolved. Since native dictionary enumeration within a gear category is unknown, it only selects a unique eligible item at the first matching category; ambiguous or missing condition inputs stop that person's downstream adday simulation and are reported as unresolved. Event143/144 alternate leave/guest callbacks, full Unity RNG-stream parity, `flashequipbt` presentation effects, lazy empty-name generation, and controlled original-app runtime comparison remain open.

## Event143/144 personal-history archive formatter (2026-10-31)

This formatter mapping is pinned to the same installed UnityFramework (`4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`), IL2CPP metadata (`378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e`), and Traditional Chinese resource export (`a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad`). The metadata-only REA record `ev_98dc0ae100ef68758a93287c7f38b2b10066d18f19e461ee4cb7eba3e2f3e192` identifies `infohistory` type index 4148, `re` method index 31433, and the adjacent literals for `eventt1430`, `eventt1431`, and `eventt1440` (indices 9722–9724). The earlier attempted metadata-to-binary link was rejected because this Mach-O uses chained fixups; the formatter targets below are instead calculated from the raw jump table and independently disassembled from the pinned file.

The second `infohistory.re` jump table is based at `0x1A9A452`. Event143 uses slot `143 - 0x4E = 65`, whose halfword is `0x1C0E`; event144 uses slot `144 - 0x4E = 66`, whose halfword is `0x298B`. Raw file bytes at offset `0x1A9A4D2` are `45 1b 0e 1c 8b 29 a0 28`. With the table's branch base `0xAF89E4`, these select `0xAFFA1C` and `0xAFF010`, respectively. Direct LLDB disassembly of both targets shows the independent personal-history formatter branches.

The writer and formatter agree on a three-value payload `[eventId, candidatePersonId, sourcePersonId]`; the formatter input includes its native year prefix, `[year, eventId, candidatePersonId, sourcePersonId]`. `persons_log.sa` adds the owning person ID before that native year, so the personal archive row is `[historyPersonId, year, eventId, candidatePersonId, sourcePersonId]`. Both participants receive a row with the same candidate/source ordering. The archive adapter accepts either participant as the row owner and rejects a third ID or a self-pair.

The exact ordered personal-history output is:

1. `event0 + year + event1`;
2. `name{candidatePersonId}` (input `list[2]`);
3. `eventt1430` (`被`);
4. `name{sourcePersonId}` (input `list[3]`);
5. `eventt1431` for event143 or `eventt1440` for event144.

The resource values are pinned in `resources.assets-40-af.json`: `eventt1431` contains the “亡妻的替身” grievance and `eventt1440` contains the corresponding “亡夫的替身” grievance. The prototype's native archive adapter and renderer now preserve the owner-independent payload, captured year, five output segments, native names, and exact branch-specific tail resource.

This closes only the personal-history archive/display path. It does not model the natural event143/144 trigger, full Unity RNG consumption, event143's nested guest/leave callbacks and their side effects, event144 gameplay transition, or controlled original-app visual comparison. Static disassembly does not establish runtime behavior for those remaining paths.

## Event143 natural alternate outcome: verified effects and open tail (2026-10-31)

The pinned `person.adday()` evidence at `0xB21B48` establishes the shared relationship transition and the event143 branch. Event143 is selected when `X19.get_sex() == 3`; before either branch-specific continuation, `X20.defriends(X19.id)` removes one candidate-side `friends` entry and one source-side `refriends` entry, the source ID is appended to `X20.enemy`, and the pair receives the event143 personal and sect records. The personal payload/formatter is covered above.

The prototype now applies the direct event143 writes in native call order: `X19.addtag(15)` (append semantics, including duplicates), `fami=7`, `guest=true`, `leave=true`, and `leavec0()` equipment-owner release to `-2`; it then uses the existing family-7 `root.guestevent` selector. It marks `X20.live=false` and `leave=true`, applies the existing `root.leaveevent(0, X20)` event 69/70/71 scheduler when random-call order is known, assigns `X20.partner0=X19.id`, and applies the mapped `leavec(-1)` relationship traversal. That traversal preserves partner/master/parent/child/apprentice/refriend order, duplicate suppression, event68 records, and the master-probability gate. The event145 alternate-result helper returns a partial-unknown status so `advanceSeason` stops processing this source after the recovered branch effects.

The alternate-route tests cover both event143 entry conditions and verify the guest/leave flags, tag append, gear owner, relationship cleanup, event143 rows, and the event68 relative penalty. The focused event143/144 tests pass 2/2 and the full suite passes 668/668.

## Event83 personal-history writer and formatter (2026-10-31)

The hash-pinned event83 analysis maps `person.adday()`'s three writer calls: a candidate-owned personal row, a sect row, and a source-owned personal row, each carrying `[83, sourcePersonId, W22-low32]`. The personal formatter emits seven ordered segments: year prefix/unit, `name{sourcePersonId}`, `eventt830`, `name{W22-low32}`, `eventt831`, the repeated W22 name token, and `eventt832`. The localized strings and metadata literal handles are verified against the installed resources.

The raw ARM64 instructions place the W22 source at preferred image slot `0x1E34008`; the Cpp2IL `ADRP` rendering was inaccurate. Its runtime low word remains unknown because of ASLR and the lack of a controlled original-app event replay. The prototype therefore marks this field as unknown and uses `INT32_MIN` only as a non-matching display surrogate; this is not a byte-exact save reconstruction. Imported archive rows preserve their observed Int32 value. Event83's separate sect-chronicle formatter was later mapped and implemented in the event83 follow-up below; its W22 runtime value and original-app display parity remain unverified.

The raw `history.re` dispatch independently maps event83 through the table at `0x1A99FC6` to branch `0xADE400`; Cpp2IL's `ADRP` label for this table was inaccurate, so the verifier derives it from the shipped ARM64 words. This sect formatter emits the same seven slots and literal handles as the personal formatter: date, `name{sourcePersonId}`, `eventt830`, `name{W22}`, `eventt831`, the repeated W22 name, and `eventt832`. `root.addhistorya()` is hash-pinned to forward the row into `history.re`.

The prototype now writes both personal rows and the sect row in the recovered order. Its archive adapter/display reconstructs personal history, and the chronicle page now renders the seven sect-history segments with the native empty-name fallback. The event83 analyzer and 100-candidate/47-event resource inventory pass; the full `npm test` suite passes 671/671, and the evidence matrix passes with 1,148 references across 266 JSON files. The runtime W22 low word remains unknown, so the prototype still marks its empty-name surrogate rather than claiming byte-exact history values. Original-app event83 playback, exact chronicle layout, Unity's full global RNG state/order, and overall original-app behavioral parity remain unverified.

## Sect event143/144 chronicle formatters and prototype (2026-10-31)

Hash-pinned raw ARM64 maps the `history.re` high-event table at `0x1A9A050` to formatter branches `0xAE5500` for event143 and `0xAE6C10` for event144. `person.adday()` writes both sect rows in `[eventId, candidatePersonId, sourcePersonId]` order, and `root.addhistorya()` forwards them into `history.re` at `0xB72D1C`. Both formatters emit five segments: `event0 + year.ToString() + event1`, candidate name (`name{list[1]}`), `eventt1430` (`被`), source name (`name{list[2]}`), then `eventt1431` for the 亡妻替身 outcome or `eventt1440` for 亡夫替身. The localized resource strings and literal handles are pinned by `native-sect-history-events143-144-analysis.json`.

The local chronicle prototype now renders those five native-ordered segments and exposes candidate/source person references. The analyzer pins the writer fields, dispatch targets, segment stores, literal handles, and resource text; the shared resource inventory consumes this analysis. Focused personal-history, sect-history, and chronicle UI tests pass 3/3. Exact original-app wrapping and typography, event-year refresh timing, missing-reference fallback, natural trigger/RNG parity, and controlled original-app display comparison remain unverified.
