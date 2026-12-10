# Native fresh-founder death-rate cache projection

## Finding

The clean new-game founder's `_lvupdrate = 0.0` cache is known at the initial `root.startgame` snapshot before the first xun `person.cday` refresh. The constructor also sets `_lvupsrate = 100.0`, but the prototype leaves that cache gated because the full expression/UI refresh route is not traced.

## Static basis

- `native-starting-roster-analysis.json` pins the clean `root.newgame` and `root.startgame9` routes through `root.startgame`, the founder constructor at `0x00B5716C`, and the founder's insertion as `dns.persons[0]`. It identifies `root.startgame2` as later xun processing outside the initial registry state.
- `native-person-constructor-defaults-analysis.json` pins the constructor write `_lvupsrate = 100.0` at `0x00B4CD60` and `_lvupdrate = 0.0` from fresh-object zero initialization at offset `0x114`.
- The pinned `root.startgame` call inventory shows the founder constructor and its setup setters; it contains no direct `person.cday` call. The direct `_lvupdrate` stores in the pinned `person.txt` occur in `person.cday`.
- The direct `person.getlvupsrate` callers in the 161-file Assembly-CSharp ISIL inventory include `person.cday`, `root.usedan0`, and `root.doexpr`. The path that can trigger `root.doexpr` during startup UI rendering is not resolved, so `_lvupsrate` remains gated despite its constructor default.

The inspected files are pinned by SHA-256: `root.txt` (`04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4`), `person.txt` (`e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`), `native-starting-roster-analysis.json` (`2b824a95dd8527e6ae4dee00b03c1bc928be4799545fecc8acba96e6bcca2eac`), and `native-person-constructor-defaults-analysis.json` (`c506bb32bd30bf83831d846f7bee8a4fd5f9639e237d068d3930a7a2997dfda4`).

## Repair

`createGame(..., { initialTraits })` now marks only `nativeLvupdrateKnown` immediately after applying constructor defaults to the fresh founder. `_lvupsrate` remains omitted from archive projection until a mapped refresh establishes it. Other generated/imported person routes remain governed by their own knownness evidence; this does not generalize the constructor defaults to all creators.

## Remaining limits

This closes only the initial clean-founder death-rate cache projection. It does not establish the startup expression/UI route that could refresh `_lvupsrate`, all creator/helper outputs, Unity RNG parity, a controlled build 1.368 save/reload, or original-app display behavior.
