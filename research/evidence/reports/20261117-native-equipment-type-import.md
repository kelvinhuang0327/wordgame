# Native equipment type import and family history payload

Date: 2026-11-17 (Asia/Taipei)

## Finding

The same-build `equip` declaration stores `type` at `+0x2C` and `type1` at
`+0x30`. The importer retained `type1` but discarded `type`. The family
equipment transfer path then substituted the local category ID into history
payloads when it could not find `item.type`, which could change the value
written by the native `person.addhistory` calls.

## Evidence

- Target: build 1.368.4 UnityFramework, SHA-256
  `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`.
- Cpp2IL declaration: `.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/equip.cs`,
  SHA-256 `bd5a8ea9039f41cac74c2732e07f5df4ee3d5abdc1cb29a8fb635f6103149530`.
- The declaration maps `type` to `+0x2C`, `type1` to `+0x30`, and `_owner`
  to `+0x38`. The same-build social-gift disassembly passes `equip.type` and
  `equip.id` as the last two values of the event-179 history payload.
- `native-gold-equipment-identity-analysis.json` independently maps its
  `dns.etypes` values into `equip.type` at `+0x2C`.

## Prototype change

- Native import now retains raw `type` as `nativeEquipmentType` with an
  explicit `nativeEquipmentTypeKnown` marker. Values outside signed Int32 are
  not promoted to known data.
- Family equipment history uses the imported raw type and stops that transfer
  when the field is unknown. It no longer substitutes `categoryId`.
- Older imported local saves without the new certainty marker migrate it to
  unknown. The fifth-slot condition helper now documents `+0x30` as the
  declared `type1` field; its product-level meaning remains unresolved.

## Verification and limits

- Five focused import, migration, family-history and unresolved-damage tests
  passed; 698 unrelated tests were filtered by name.
- `node --check` passed for the two changed source files and two changed test
  files. Scoped `git diff --check` passed.
- No native App was available for controlled input/output replay. This closes
  only a local field-preservation defect; social-relations row 13 remains
  `PARTIAL_MODELED`, and original-App behavior equivalence is unverified.
