# Event 52/53 sect-history evidence-chain revalidation

The event 52 and 53 sect-history analyzers now run from pinned shipped-code evidence, their direct resource inputs, and the event-53 personal-history report:

- `python3 -B scripts/analyze_native_event52_sect_history.py` — PASS; event 52 formatter at `0xad2970`, 125 REA assembly instructions.
- `python3 -B scripts/analyze_native_event53_sect_history.py` — PASS; event 53 formatter at `0xad2114`, 125 REA assembly instructions.
- `python3 -B scripts/analyze_native_adday_pet_generation.py` — PASS; 187 raw words, 55 direct call targets, and 68 direct branch targets.
- `python3 -B scripts/analyze_native_history_text_resources.py` — PASS; 205 event-text candidates across 84 event IDs.

The sect-history analyzers previously pinned the aggregate history-resource report even though event 52's relevant resource text is available in the independently hash-pinned resource sample, and event 53's shared-format string checks are already covered by the pinned personal-history report. The aggregate report also consumes the event-53 sect and adday-pet reports, creating a report-hash dependency cycle. The analyzers now validate those needed values from their direct evidence inputs and no longer depend on the aggregate report's whole-file hash.

Current output SHA-256 values:

- Event 52 sect history: `1d7d88384dc93a1e6f57c0dda8b2458b5ad14a169ae14a071b9de3936d67421a`
- Event 53 sect history: `cf4b599a94a49d39459fe93119a7ad9c7c88efde05b1434679b5dbe90319a43c`
- Adday pet generation: `bf950a180fc58a49edfdebba42c352c9c66fe277ccf2a6c741c5f65c5359ab6f`
- Aggregate history resources: `2cf347274792801650b5b32c12e3be1d04b97c786180991eea8dbe0e42706dbf`

This refresh resolves analyzer-chain staleness only. It does not establish controlled build-1.368 runtime behavior, UI/chronicle parity, RNG stream parity, or overall gameplay equivalence.
