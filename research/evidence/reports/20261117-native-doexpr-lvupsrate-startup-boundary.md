# Native `doexpr` breakthrough-rate cache boundary

Date: 2026-11-17 (Asia/Taipei)

## Finding

The mapped fresh-founder `root.startgame` path calls `root.showmalebt`, but
does not directly call `root.doexpr` or `person.getlvupsrate`. The local
161-file Assembly-CSharp ISIL inventory has three direct `root.doexpr`
callers: generated callbacks for `root.show10equip`, `root.showequipbt`, and
`root.flashequipbt`. `person.getlvupsrate` is directly called by
`person.cday`, `root.usedan0`, and `root.doexpr`.

This narrows the startup path, but the local evidence does not establish
whether a Unity callback or another indirect path refreshes
`person._lvupsrate` before a save. The prototype therefore continues to omit
the fresh founder's `_lvupsrate` from archive projection until a mapped cache
refresh establishes it.

## Evidence

- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt` has SHA-256
  `04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4`.
  Its `root.startgame` body calls `root.showmalebt` at ISIL instruction 1122;
  the `showmalebt` body contains no direct call to `root.doexpr`.
- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt` has SHA-256
  `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`.
  Its `person.cday` body calls `person.getlvupsrate` at instruction 967.
- The same root listing has direct `person.getlvupsrate` calls in
  `root.usedan0` and `root.doexpr`.
- The generated callback listings pin direct `root.doexpr` calls at
  `0x00BF1220` (`<show10equip>b__0`), `0x00BEB97C`
  (`<showequipbt>b__2`), and `0x00BF36F4` (`<flashequipbt>b__1`). Their
  SHA-256 values are respectively
  `a9c98a5361488f1fcf94112982a9a798f0ea98737ac96b0014ef17a36fbfca1e`,
  `fb9501bb62a62d993970fce6eb381b2d606d69cc011c1347ca7fd95b6baf6b61`, and
  `0aff8a71f2cb2e1c53db500bd60a2e99ba42db44025c3deed5673cc734d16301`.
- `native-person-constructor-defaults-analysis.json` establishes the fresh
  constructor value `_lvupsrate = 100.0`; the report
  `20261113-native-fresh-founder-rate-cache.md` documents the conservative
  archive-projection gate.

## Outcome and limits

No code change is justified by this trace: it does not prove that the cache
remains at its constructor value through every pre-save UI callback. Save
serialization and original-app callback timing remain unverified. Save
compatibility Row 15 remains `PARTIAL_MODELED`.
