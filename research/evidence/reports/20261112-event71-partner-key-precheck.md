# Event 71 partner-key precheck

Date: 2026-11-12 (Asia/Taipei)

## Finding

The suspected “create the child, then discover a missing partner” defect is not present on the mapped event-71 route. In `person.leaveevent`, the source's `partner0` is passed to `dns.persons.ContainsKey` at `0x00B471F8`; a false result branches to the common exit at `0x00B4858C`. Only after that check succeeds does the handler draw the child's sex at `0x00B47204` and call `root.creatperson(1, sex)` at `0x00B47248`. It then reads the partner through `dns.persons.get_Item` at `0x00B4727C`.

The dictionary receiver is the same `dns.persons` field in both paths. The intervening `root.creatperson` allocation selects the first free key and adds that new person; it does not remove the already-checked partner entry. Thus a key absent at the precheck exits before random draws or person creation, and the later indexer is not a reachable missing-key path under the mapped synchronous flow.

## Local regression

Added a focused regression for a known dangling `partner0`: the prototype exits before the sex draw, leaves the roster unchanged, and queues no birth prompt. The existing implementation already had this order, so this increment changes the regression and evidence record, not gameplay code.

## Evidence

- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt`, SHA-256 `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`: `leaveevent` loads `partner0`, calls `ContainsKey` at `0x00B471F8`, branches on false at `0x00B471FC`, and reaches `Random.value`, `root.creatperson`, and the later `get_Item` only after that branch.
- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt`, SHA-256 `04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4`: `root.creatperson` chooses a free person ID and inserts the new person with `Dictionary.Add`; it has no removal of an existing person entry on this route.
- `research/evidence/native-legacy-creation-analysis.json`, SHA-256 `a26d63e1dd350d36e75b62f501d9b19f13d8ae72b6d5f342b6ebadc253f7c19b`: identifies the dictionary `ContainsKey` and `Add` call targets and the event-71 creator callsite.

## Verification and limits

- `node --test --test-reporter=tap test/game-event71.test.mjs`: **26 passed**.
- The original App was unavailable, so this is a local prototype regression against pinned static instructions. Malformed dictionary values and controlled original-App output remain unverified; row 20 remains partial.
