# Event 81 generated-guest sex projection certainty

Date: 2026-11-14 (Asia/Taipei)

## Finding

The hash-pinned event-81 creator analysis identifies the generated-person
factory argument as the opposite sex selected from `person.get_sex()`:
source code 3 maps to 4; otherwise it maps to 3. The local event-81 route
requires a supported source sex of 3 or 4 before creation, so its generated
sex code is deterministic and does not depend on the unresolved Unity RNG
preselector stream.

## Repair

Generated event-81 guests now persist `nativeSexCode` and
`nativeSexKnown: true` alongside `sexCode`. The local save validator requires
the supported projection to agree with its source code. This records only the
deterministic sex field; creator appearance, name, family, level, age,
equipment, event scheduling, and global RNG parity remain partial.

## Evidence and verification

- `research/evidence/native-autorecruitment-analysis.json` records the event-81
  factory argument mapping and creator callsite.
- `src/game.mjs` requires source sex 3/4 before the generated-person creator
  and stores the opposite supported code.
- `node --test test/native-event81-producer.test.mjs test/native-save-import.test.mjs`:
  130/130 passed; `npm test`: 1,297/1,297 passed on the current tree.
- This does not establish original-app save/reload acceptance or overall
  auto-recruitment equivalence. Matrix row 19 remains `PARTIAL_MODELED`.
