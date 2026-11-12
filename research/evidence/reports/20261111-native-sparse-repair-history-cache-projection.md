# Sparse-repair `_history` cache projection

Date: 2026-11-11 (Asia/Taipei)

## Change

The partial archive candidate for the exact sparse-load repair route includes `_history: []` only when constructor-list provenance is known and the repaired person has no tracked personal events. It does not emit runtime `history`: the later same-build schema audit found that key absent from all 3,486 observed live-person rows. If event state is non-empty or unavailable, `_history` is omitted. The candidate still does not model later cache population.

## Evidence

The same-build `person.cs` declaration identifies `_history` as a public `List<String>` at `+0x48`. The hash-pinned constructor report records its allocation, parameterless `List<T>` construction, and field store. The pinned generic list constructor leaves its fresh `Count` at zero. Its receiver-aware scan reports no direct access to `_history` in the mapped `root.creatperson`, `root.creatname`, `person.set_linggen`, `person.addtag`, `person.addbookeff`, or `person.addabookeff` bodies.

This supports the constructor-empty value for the mapped creation slice. It does not establish later cache population, all indirect writers, complete `JsonUtility` row shape/order, or what the original app accepts after save/reload.

## Verification

- `python3 -B scripts/analyze_native_person_constructor_defaults.py`: PASS; the existing hash-pinned constructor/list evidence was revalidated.
- Sparse-repair import integration test: PASS, 1/1; 60 unrelated tests skipped.
- Sparse-repair candidate projection and local codec round-trip: PASS, 1/1; 62 unrelated tests skipped. It verifies `_history: []`, omission for non-empty event state, omission for unknown constructor provenance, and no runtime `history` key.
- `node --check` for both changed source modules and both focused test files: PASS.
- Full test suite: NOT RUN. Generated `.sa` acceptance and controlled original-app reload: UNVERIFIED.

This is a bounded row-15 projection increment. Row 15 remains `PARTIAL_MODELED`.
