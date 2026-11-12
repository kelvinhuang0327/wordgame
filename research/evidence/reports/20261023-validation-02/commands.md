# Commands and observed outcomes

- `npm test` — PASS; 331 tests, 331 passed, 0 failed, 0 skipped. Full output: `artifacts/npm-test.log`.
- `node --experimental-test-coverage --test test/*.test.mjs` — PASS; same suite; measured summary in `artifacts/node-test-coverage.log`.
- `node --check` over `src/*.mjs` and `scripts/*.mjs` — PASS; 24 files.
- Python `ast.parse` over `scripts/*.py` — PASS; 63 files.
- `npm ls --depth=0` and `npm run` — PASS; REA dependency and available script inventory captured in `artifacts/npm-dependencies.log` and `artifacts/npm-scripts.log`.
- `node artifacts/http-api-smoke.mjs` — PASS; 10 isolated HTTP/API assertions. Uses a temporary port and an empty save directory under this report; it does not read or write the user's native save.
- Fetch `http://localhost:4173/` — PASS; HTTP 200 with `id="app"`.
- Public asset scan — PASS; 285 PNG files have valid signature/IHDR and nonzero dimensions (`asset-integrity.json`).
- Source manifest rehash — PASS; 458 files match the pinned baseline (`baseline-verification.json`).
- `npm run analyze:legacy-creation` — PASS; verified the recorded creator call paths and defaults; output log at `artifacts/legacy-analysis.log`.
- `npm run analyze:itemtohome-callers` — PASS; 12 direct callers and five root event cases; output log at `artifacts/itemtohome-analysis.log`.

The initial broad syntax check was corrected to check every module individually; only the final 24-file result is counted. The browser inventory reported local browser use disabled, so browser E2E was not run. A REA `analyze_function` attempt for a combat entry did not return usable evidence; it is not counted as a passing analysis.

- Combat call-path follow-up: inspected the hash-pinned Cpp2IL `root.txt`/`root.cs`/`dns` dumps and the existing reward-ID analyzer. The `root.gofight` path remains progress UI; the target-page callback's `rereward` call is formatting-only. REA `search_procedures` returned `provider_timeout` at 330,000 ms and did not add evidence; see `combat-path-followup.md`.
