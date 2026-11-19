# Deterministic cday fee after a par0 RNG stop

Date: 2026-11-17 (Asia/Taipei)

## Finding

The pinned `root.ctoday` loop calls a person's `cday` before that same person's
`adday`. When the mapped ordinary `par0` relationship path reaches an unknown
input or RNG result, later RNG-dependent work must stop. The known `fallin` path
reads sex, ancestor, friend-list, and tag state, consumes Unity RNG, and may
call `setfriends`; it does not debit the `money` ledger.

Before this change, `advanceSeason` also skipped later people's deterministic
`root.ctoday` money checks after this `adday` stop. It now continues those fee
checks after the already mapped `event78-relationship-proposal` and
`adday-par0-relationships` stops, then skips the RNG-dependent cday/adday tail.
Other stop sites remain gated individually.

## Evidence

- `research/evidence/native-ctoday-money-maintenance-analysis.json` pins the
  fee table, money lookup, strict balance comparison, debit, and subsequent
  `person.cday` call in `root.ctoday`.
- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt` shows the
  per-person `person.cday` call followed by the adday call in the loop.
- `research/evidence/native-defense-incident-callpaths.txt` maps the ordinary
  par0 path to reciprocal `person.fallin` calls.
- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt` shows
  `person.fallin` checking sex/ancestry/friend/tag state and calling
  `person.setfriends`; the mapped path has no money-ledger write.

## Verification

- Focused cday/par0 integration tests: **3 passed, 0 failed**; 585 unrelated
  game tests filtered out.
- Combined cday pricing and UI regressions: **3 passed, 0 failed**; 722
  unrelated tests filtered out.
- `node --check src/game.mjs`, `node --check test/game.test.mjs`, and scoped
  `git diff --check`: **PASS**.
- The regression now reaches the par0 stop and confirms the following person's
  fee is still deducted before that person's RNG-dependent adday is skipped.

No full suite or native-app replay was run. Rows 10 and 13 remain
`PARTIAL_MODELED`; unrelated unresolved stop sites and original-app parity are
still open.
