# Combat settlement trace follow-up — 2026-10-23

## Target and pinned inputs

The target remains `com.hydrozoa.bac` version 1.368 build 4. Its ARM64 `UnityFramework` SHA-256 is `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`.

The local Cpp2IL artifacts used in this inspection have these hashes:

- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt`: `04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4`
- `.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs`: `99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15`
- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt`: `d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28`
- `.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs`: `12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701`

## Findings

The hash-pinned `root.gofight` trace still establishes only `fightbar` initialization and its `RectTransform.sizeDelta` update. The `showfightatk` path is the displayed force preview. The recovered target-page methods include `showfighttar`, `showfightatk`, team selection, and `autofightteam`; these are selection and preview paths.

A target-page UnityEvent is wired to `root.<showfighttar>b__134_0`. Its Cpp2IL body reads `dns.fightreward` and calls `root.rereward` and `root.showtip` while handling target-page state. The existing hash-pinned `decode_native_reward_resource_ids.py` analysis classifies this `rereward` call as preview formatting and states that the callback contains no reward-ledger write. That inventory explicitly does not prove that no separate settlement path exists elsewhere.

No observed path in this follow-up establishes native victory/defeat, damage, death, party cap, reward credit, or the progress-completion trigger. The prototype therefore remains an estimate for those behaviors; no combat formula or state transition was changed.

## Tool limit and safe continuation

REA's Ghidra `search_procedures` request returned `provider_timeout`: Ghidra did not finish importing/analyzing the 1.368 `UnityFramework` within its 330,000 ms startup deadline. The error recommends starting REA with a longer `REA_GHIDRA_STARTUP_TIMEOUT_MS` or disabling expensive analyzers via `REA_GHIDRA_DISABLED_ANALYZERS`, then reopening the target. Those REA process settings cannot be changed through this task's available controls. A separate `procedure_callees` request was cancelled after waiting without a result and contributes no evidence.

The safe next probe is to reopen the pinned target with a larger startup budget or reduced Ghidra analyzers, then trace the `fightbar` update/completion path and its direct/indirect callers. Until then, preserve the current estimate label and do not credit rewards or apply damage from an inferred outcome.
