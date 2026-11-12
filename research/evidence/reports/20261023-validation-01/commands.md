# Command ledger

Validation run: `20261023-validation-01`  
Working directory: `/Users/kelvin/VibeCoding-WorkSpace/wordgame`  
Report root: `/Users/kelvin/VibeCoding-WorkSpace/wordgame/research/evidence/reports/20261023-validation-01`

| ID | Purpose | Working directory | Command | Exit | Result | Output artifact |
|---|---|---|---|---:|---|---|
| C-001 | Full unit and UI regression suite | `/Users/kelvin/VibeCoding-WorkSpace/wordgame` | `npm test` | 0 | PASS, 300 passed / 0 failed | `artifacts/npm-test-final.log` |
| C-002 | Static analyzer suite | `/Users/kelvin/VibeCoding-WorkSpace/wordgame` | `node research/evidence/reports/20261023-validation-01/run-analyzers.mjs` | 0 | PASS, 38 passed / 0 failed; growth is separately included below | `artifacts/analyzers/summary.json` |
| C-003 | Refresh Cpp2IL declarations/ISIL and growth evidence | `/Users/kelvin/VibeCoding-WorkSpace/wordgame` | `npm run analyze:growth` | 0 | PASS | `artifacts/analyze-growth.log` |
| C-004 | Direct evidence scripts, including UnityPy-bound scripts | `/Users/kelvin/VibeCoding-WorkSpace/wordgame` | `node research/evidence/reports/20261023-validation-01/run-direct-scripts.mjs` | 0 | PASS, 13 passed / 0 failed | `artifacts/direct-scripts/run.log` |
| C-005 | REA and app/Unity probes | `/Users/kelvin/VibeCoding-WorkSpace/wordgame` | `node research/evidence/reports/20261023-validation-01/run-probes.mjs` | 0 | PASS, 4 passed / 0 failed | `artifacts/probes/run.log` |
| C-006 | Native save-directory analyzer with synthetic records and encrypted map pair | `/Users/kelvin/VibeCoding-WorkSpace/wordgame` | `node research/evidence/reports/20261023-validation-01/test_native_save_directory.mjs` | 0 | PASS, 10 assertions; no private save input | `artifacts/native-save-directory-synthetic.json` |
| C-007 | Export app and facial-layer assets | `/Users/kelvin/VibeCoding-WorkSpace/wordgame` | `npm run export:assets` | 0 | PASS, 285 PNGs, 0 missing | `artifacts/export-assets.log` |
| C-008 | JavaScript and Python syntax checks | `/Users/kelvin/VibeCoding-WorkSpace/wordgame` | `python3 research/evidence/reports/20261023-validation-01/syntax-check.py` | 0 | PASS, 38 JavaScript + 53 Python files | `artifacts/syntax-check-final.json` |
| C-009 | Local HTTP route/content/404 assertions | `/Users/kelvin/VibeCoding-WorkSpace/wordgame` | `node research/evidence/reports/20261023-validation-01/http-smoke.mjs` | 0 | PASS, 5 assertions | `artifacts/http-check-final.json` |
| C-010 | Real Chrome desktop and mobile battle-roster interactions | `/Users/kelvin/VibeCoding-WorkSpace/wordgame` | `node research/evidence/reports/20261023-validation-01/browser-e2e.mjs` | 0 | PASS, desktop + mobile flows | `artifacts/browser-e2e-final.log`, screenshots under `artifacts/` |
| C-011 | Check matrix totals, raw test outputs, source digest and evidence mirror | `/Users/kelvin/VibeCoding-WorkSpace/wordgame` | `python3 research/evidence/reports/20261023-validation-01/verify_report.py` | 0 | PASS, all report consistency assertions | `verify_report.py` stdout |
| C-012 | Generate durable report manifest and SHA-256 file list | `/Users/kelvin/VibeCoding-WorkSpace/wordgame` | `python3 research/evidence/reports/20261023-validation-01/seal_report.py` | 0 | PASS, report sealed | `MANIFEST.txt`, `SHA256SUMS.txt` |
| C-013 | Verify every sealed report payload hash | `/Users/kelvin/VibeCoding-WorkSpace/wordgame/research/evidence/reports/20261023-validation-01` | `shasum -a 256 -c SHA256SUMS.txt` | 0 | PASS, all hashes match | `SHA256SUMS.txt` verification output |

The runner was not executed against the user's actual Documents save directory. Its parsing, aggregation and output-privacy behavior were instead exercised with temporary synthetic records. The localhost service on port 4174 was reused; this run did not mutate game saves or launch the original app.
