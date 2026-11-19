# Native event 59 personal-history export

Date: 2026-11-13 (Asia/Taipei)

## Finding

Pinned build 1.368 evidence confirms that event 59 writes its personal history to the selected friend. The personal input is `[year, 59, actor.fami, actor.id, selectedFriend.id, displayAmount, displayFlag]`. `person.addhistory` reads the cached `root.ints['year']` at that call site, before the same tick's later `redate` refresh.

The local producer and display adapter already modeled this payload and year cache, but the personal record had no shared sequence token and the `persons_log` projection allowlist omitted event 59.

## Repair

- The selected-friend personal record now carries a shared history sequence and explicit owner/source/family/compensation metadata.
- The archive projection appends event 59 only when the target owner, family code, source/target IDs, amount/flag, year-prefixed payload, unique sequence, and appendable archive encoding all agree.
- Imported archive rows remain in place; invalid or conflicting local records are skipped.

## Evidence

- `research/evidence/native-guest-event59-compensation-analysis.json` pins the selected friend as history owner and the personal and sect payload shapes.
- `research/evidence/native-person-event59-year-analysis.json` pins the writer call and pre-redate year-cache timing.
- `research/evidence/native-person-event59-formatter-analysis.json` pins the personal formatter input and output structure.
- `research/evidence/native-person-history-year-analysis.json` binds the shared writer to `persons_log` serialization.

## Verification and limits

- Focused event 59 producer regression: PASS, 1 test.
- Focused event 59 archive projection/owner rejection regression: PASS, 1 test.
- The full archive-view file passed 92/92 immediately before this event-59 regression was added; the new regression was run separately.
- JavaScript syntax checks passed. Original-app `.sa` acceptance, rendered comparison, and complete event trigger/RNG parity remain unverified.
