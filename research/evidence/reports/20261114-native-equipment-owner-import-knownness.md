# Native equipment owner import knownness

Date: 2026-11-14 (Asia/Taipei)

## Finding

The same-build `equip` declaration stores `_owner` as an Int32 at `+0x38`. Local native paths use `-2` for removed/unowned records and `-1` for sect storage. The importer previously replaced a missing or non-integer `_owner` with `-1` and marked it known, which could make an unknown-owner item look like storage stock.

## Repair

- Import now considers `_owner` known only when it is a signed Int32 in the supported owner domain `-2` or higher. Unknown or malformed values use `nativeOwner: null`, preserve a raw Int32 only when one exists, and set `nativeOwnerKnown: false`.
- Ownership-sensitive consumers such as sale preview and championship selection already fail closed on the null/unknown owner; the imported item remains available for other data that is known.

## Focused verification

- Import regressions cover missing `_owner`, a non-integer value, and unsupported sentinel `-3`; they assert no false storage ownership, sale is blocked as `unknown-owner`, and the partial save remains valid.
- Combined equipment behavior, UI, archive, and import regressions pass; syntax and diff checks pass.
- No full suite or original build 1.368 replay was run.

## Remaining limits

Existing browser saves created by earlier import code may have already converted a missing `_owner` into `nativeOwnerRaw: -1`, indistinguishable from a real storage owner without the original raw equipment row. Those snapshots cannot be repaired from the playable save alone; reimporting the raw `.sa` is required to recover that field's presence. Replica matrix rows 7 (Equipment), 15 (Save compatibility), and 18 (Sect championship) remain partial.
