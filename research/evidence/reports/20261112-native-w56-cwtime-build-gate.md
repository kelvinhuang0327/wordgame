# Native W5/W6 `cwtime` build gate

## Finding

The 1.368 build 4 `root.cwtime(type)` reads `mydicbool["work" + type + "build"]` before it reads the target-slot count. A false or missing key returns before the per-slot recipe cost, progress update, and completion output paths. Thus types 5 and 6 require `work5build` and `work6build`, respectively.

The generated key uses the hash-pinned string literals `work` and `build` recorded in `native-work-resource-keys.json`. At the beginning of the Ghidra listing for `root.cwtime` (`0x00BDAE18`), the lookup calls `mydicbool.get_Item` at `0x00B3B8FC`; the listing branches to return when that result is zero. The same-build `mydicbool.get_Item` implementation calls `Dictionary.ContainsKey`, returns false for an absent key, and otherwise returns the stored Boolean.

The separate `cw5speed` and `cw6speed` fixed workforce-ledger methods run before their `cwtime` call. This change gates only the later per-target `dancost`/`equipcost`, progress, and completion paths; it does not suppress those distinct fixed ledger flows.

## Prototype change

`applyNativeCwtime` now requires a known Boolean flag map and returns without per-slot settlement when `work5build` or `work6build` is absent or false. Existing fixtures that exercise an active imported W5/W6 workshop now include the corresponding true flag.

## Evidence

- Target binary: `/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework`, SHA-256 `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`.
- `research/evidence/native-work-system-ghidra-disassembly.txt`, SHA-256 `de7f47c88756f99d47437ff3099ed327f6eb9f577aa6e004d2c1f3bc1beda441`.
- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicbool.txt`, SHA-256 `2f4d7a5c78b03307dae5d5a27e06548f6568fada87d44fad42bd4bf31258b55b`.
- `research/evidence/native-work-resource-keys.json` maps the `work` and `build` literals and the per-slot progress keys.

No tests were run for this increment. Controlled original-app replay, live flag timing, and native save/reload acceptance remain unverified.
