# Championship picker follows supported native Dictionary order

Date: 2026-11-13 (Asia/Taipei)

## Static evidence

- `root.showchoosejob1` loads a person dictionary from the static field slot at
  `+0x30` (`root.txt`, `0x00B9DD4C–0x00B9DD50`) and passes it to the same-build
  `Dictionary<TKey,TValue>(IDictionary<TKey,TValue>)` constructor at
  `0x00B9DD68`. The generated `dns.cs` layout identifies `dns.persons` at
  `+0x30` and `dns.persons0` at `+0x38`.
- The same-build constructor has a same-type Dictionary fast path that scans
  the source entry array by index, skips inactive slots, and inserts active
  entries in that order; its general IDictionary path enumerates and copies
  pairs. The picker then calls
  `root.setjobbts(type=1, num=0)`. Its `show10job` row builder applies the
  recovered live/age gates and stops after 30 accepted rows.
- The same-build Dictionary enumerator scans active backing `Entry[]` slots in
  ascending index order. `root.qsavegame` writes live people in dictionary
  traversal order and `root.loadgame` reconstructs the live dictionary from
  those rows. The existing order provenance additionally models the supported
  sparse-load repair and tracked post-load creator insertions.
- `root.ctoday` rebuilds `dns.persons0` by filtering `dns.persons` during that
  same traversal, so the existing `persons0OrderProvenance` is the supported
  live-person insertion-order proof used to reconstruct the underlying
  `dns.persons` order for the validated import paths.

## Prototype change

- `getNativeChampionshipMasterEligibility` now uses the reconstructed
  Dictionary slot order when the existing import/repair/creation provenance
  validates it. The native 30-row cap is applied to that order.
- Without order proof, known candidates remain available only when the known
  and unresolved rows cannot make the cap select a different set. If the cap
  could change which people appear, the prototype withholds the guessed set.
  Local-array fallback results are marked partial and the picker explains the
  unproven order.

## Verification

- Focused championship eligibility, candidate, and callback tests pass.
- A new regression reverses physical roster commit order relative to tracked
  insertion chronology and confirms that the cap selects the first 30 native
  Dictionary slots. It also confirms that an unproven order with 31 eligible
  rows yields no guessed candidate set.
- A focused UI regression confirms that unproven local-order results are
  labeled partial in the picker.
- `node --check` passes for `src/game.mjs` and `src/main.mjs`.
- The existing hash-pinned `native-event70-candidate-iteration-analysis.json`
  verifies Dictionary slot scanning and supported import-order reconstruction.
- A supplementary REA function dossier for the copy constructor exceeded the
  300-second client deadline and returned no dossier. The constructor reading
  above uses the local hash-pinned Cpp2IL ISIL/assembly dump and generated type
  layout; it is not an independent Ghidra function analysis.

## Remaining limits

This closes the supported static order path, not every `dns.persons` history.
Arbitrary native remove/reinsert operations, non-live or otherwise rejected
imports, original picker row rendering and input order, and controlled build
1.368 runtime comparison remain unverified. Matrix row 18 remains
`PARTIAL_MODELED`.

## Source hashes

- UnityFramework: `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`
- global-metadata.dat: `378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e`
- root ISIL: `04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4`
- dns.cs: `12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701`
- Dictionary ISIL: `9bacfa19885eb07f95bae3563fbe85623aff0b4c0bc59101209b9007535ddaeb`
- Dictionary.cs: `e85902dfde5902ad5ad1ddf314d93f3bae3763d0cd326831f800cf7d6384eca7`
- event-70 Dictionary-order analysis: `7764de0c0809559dbcb5caec7c62700209fcd7e592fc6e11df924e569e58ddb8`
