# Event 93 exact history resource key

Date: 2026-11-12 (Asia/Taipei)

## Finding

The matrix previously described `eventt930` as a same-build resource candidate. The current hash-pinned `history.re` analysis directly binds its localized lookup to the IL2CPP StringLiteral slot at Mach-O VA `0x1E6B968`.

The encoded usage is `0xA0004DB7` (StringLiteral kind 5, metadata index 9947), which decodes to the exact key `eventt930`. The same-build `resources.assets` TextAsset maps it to `使用仙靈延寿丹增加壽元，解除了休眠`. The event-93 branch uses this key as its third output segment after the cached-year prefix and pill-user name.

The prototype already renders that confirmed text; no product-code change was needed. The evidence correction removes the stale candidate-only caveat from row 9.

## Verification

- `.venv/bin/python -B scripts/analyze_native_history_text_resources.py`: PASS; 198 candidates across 82 known event IDs, including the event-93 branch binding.
- `python3 -B scripts/analyze_native_lifespan_pill.py`: PASS.
- `node --test --test-reporter=spec test/native-history-display.test.mjs`: PASS, 88/88.
- Controlled original-app rendering, year refresh timing, and full runtime/RNG parity remain unverified. Row 9 remains `PARTIAL_MODELED`.
