# Championship master picker: unknown-state gate

## Finding

The pinned picker path calls `setjobbts(type=1, num=0)`. Its shared row builder filters the supplied person dictionary with `checklivewithonevent`, then `_age >= 15`, and stops after 30 accepted rows. The helper checks `_fly`, `ispet`, `_live`, `_leave`, and `_guest`; the later `root.checklive` call also checks `onevent`.

The prototype previously continued to later local roster entries when an earlier row's age was unknown. That could offer a later master even though the unknown row might consume one of the native 30 displayed rows. It also treated a missing `onevent` as false in the later `checklive` gate.

## Prototype change

- Picker construction now stops at the first unknown eligibility field or age, and preserves only rows before that point.
- The later master gate now leaves an individual master unresolved when any `root.checklive` input, including `onevent`, is unknown.

The dictionary identity and enumeration order used by `setjobbts` remain unresolved. This change avoids presenting candidates beyond an unknown boundary in the prototype's current roster order; it does not claim that order matches the native dictionary.

## Evidence

- `research/evidence/native-sect-master-handover-analysis.json` pins the `setjobbts(type=1)` row gates and 30-row cap from the same-build ARM64/Cpp2IL evidence.
- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt` contains the hash-pinned `root.checklive`, `root.checklivewithonevent`, and `root.showchoosemaster` bodies.
- `research/evidence/native-championship-candidate-flow-analysis.json` records the championship `showchoosemaster` flow and its remaining dictionary-order limit.

No tests were run for this increment. Original-app picker order, row rendering, and controlled selection remain unverified.
