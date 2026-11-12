# Functional validation report

Validation `20261023-validation-01` assessed the current source tree at `/Users/kelvin/VibeCoding-WorkSpace/wordgame`. The localhost preview is **http://localhost:4174/**.

## Result

`FINAL_CLASSIFICATION=VALIDATION_READY_WITH_GAPS`. The replica builds its current behavior successfully under the available unit, integration, HTTP and real-browser tests. This status measures the testability and validation of the checked-in implementation; it does not mean the replica is 100% equivalent to the original game.

The run discovered 80 meaningful components and accounts for all 80 in `test-matrix.csv`. It exercised all 16 deterministic or mockable unit-testable components, all 60 integration rows, and both desktop and mobile Chrome flows. The full Node suite passes 300/300. Twelve feature rows have passing test coverage, giving 100% feature testability completion for the behaviors currently represented by those tests.

The local browser run verified the battle-roster interaction: selecting a member, applying team treatment, consuming the synthetic medicine count, showing the result toast, keeping the modal open, and confirming the roster. At 390×844, the panel remains within the viewport and the long roster scrolls internally without horizontal overflow. HTTP smoke checks returned the expected HTML, JavaScript, CSS, favicon and 404 responses.

## Inventory and digests

- Source files: 390 at baseline and 390 at final; no paths were added or removed.
- Source files changed: 5 research analyzers: `scripts/analyze_native_book_generation.py`, `scripts/analyze_native_history_text_resources.py`, `scripts/analyze_native_legacy_creation.py`, `scripts/analyze_native_person_history_formatter.py`, `scripts/decode_native_combat_gofight.py`.
- Baseline digest: `7b9f1b429157e115345c109ba08c730718c59519eb03d95d81cca78867f5ebab`; final digest: `ddab4c9857082d883fba8ac09dce53c14d357641496cc8762d30547092fc245c`.
- The initial baseline capture also recorded `ba0608bc79bb0add5bd00ab567703bfaca766cdb17a25f293704366e0c1ef846`. The digests above use the documented canonical manifest algorithm so baseline and final values are directly comparable.
- JavaScript/Python syntax: 38/38 and 53/53 passed. Code coverage was not measured.
- Native-save directory analysis ran against a temporary synthetic fixture with 10 assertions. No user save values or UUID were read or written.

## Remaining fidelity gaps

- No controlled input/output comparison against the original app was performed.
- Combat outcome settlement, damage, death and reward side effects remain unresolved; the recovered `gofight` slice covers the UI/progress path only.
- Native-save disk write-back, cross-device UUID behavior and several history/archive relationships remain unverified.
- Some work output/tick conversion and random-generation parity remain estimated or unknown, as recorded in `research/evidence/validation.json` and `research/evidence/replica-matrix.csv`.

Seven validation-run issues were classified and resolved; none is an open game-function bug. See `bugs.json` and `artifacts/triage.json`. No original-app state was changed.

## Completion fields

```text
FINAL_CLASSIFICATION=VALIDATION_READY_WITH_GAPS
SOURCE_ROOT=/Users/kelvin/VibeCoding-WorkSpace/wordgame
SOURCE_BASELINE_DIGEST=7b9f1b429157e115345c109ba08c730718c59519eb03d95d81cca78867f5ebab
SOURCE_FINAL_DIGEST=ddab4c9857082d883fba8ac09dce53c14d357641496cc8762d30547092fc245c
COMPONENTS_DISCOVERED=80
MATRIX_COMPONENTS_ACCOUNTED=80
UNIT_TESTABLE_COMPONENTS=16
UNIT_TESTED_COMPONENTS=16
UNIT_TESTABILITY_COMPLETION_PERCENT=100
UNIT_TOTAL=300 UNIT_PASS=300 UNIT_FAIL=0
INTEGRATION_TOTAL=60 INTEGRATION_PASS=60 INTEGRATION_FAIL=0
BROWSER_TOTAL=2 BROWSER_PASS=2 BROWSER_FAIL=0
FEATURE_COMPONENTS_DISCOVERED=12
FEATURE_UNIT_TESTABLE=12 FEATURE_UNIT_TESTED=12 FEATURE_UNIT_COMPLETION_PERCENT=100
CONFIRMED_BUG_COUNT=0 CONFIRMED_BUG_IDS=none
ENVIRONMENT_BLOCKER_COUNT=0
REPORT_ROOT=/Users/kelvin/VibeCoding-WorkSpace/wordgame/research/evidence/reports/20261023-validation-01
REPORT_FILE=/Users/kelvin/VibeCoding-WorkSpace/wordgame/research/evidence/reports/20261023-validation-01/report.md
PRODUCT_SOURCE_CHANGED=YES
HANDOFF_READY=YES
```

## HANDOFF_TO_NEXT_AGENT

```text
SOURCE_ROOT=/Users/kelvin/VibeCoding-WorkSpace/wordgame
SOURCE_DIGEST=ddab4c9857082d883fba8ac09dce53c14d357641496cc8762d30547092fc245c
HARNESS_ROOT=/Users/kelvin/VibeCoding-WorkSpace/wordgame/research/evidence
REPORT_ROOT=/Users/kelvin/VibeCoding-WorkSpace/wordgame/research/evidence/reports/20261023-validation-01
TEST_MATRIX=/Users/kelvin/VibeCoding-WorkSpace/wordgame/research/evidence/reports/20261023-validation-01/test-matrix.csv
BUG_DATABASE=/Users/kelvin/VibeCoding-WorkSpace/wordgame/research/evidence/reports/20261023-validation-01/bugs.json
COMMAND_LEDGER=/Users/kelvin/VibeCoding-WorkSpace/wordgame/research/evidence/reports/20261023-validation-01/commands.md
SHA256SUMS=/Users/kelvin/VibeCoding-WorkSpace/wordgame/research/evidence/reports/20261023-validation-01/SHA256SUMS.txt
PRIORITY_FEATURE_PATHS=combat; startup-save; work-management; native-save-import
CONFIRMED_BUG_IDS=none
OPEN_BLOCKERS=original-app parity; battle settlement/damage/death/reward; native-save write-back and cross-device UUID semantics
LAST_COMPILE_COMMAND=python3 research/evidence/reports/20261023-validation-01/syntax-check.py
LAST_UNIT_COMMAND=npm test
LAST_INTEGRATION_COMMAND=node research/evidence/reports/20261023-validation-01/run-analyzers.mjs
LAST_BROWSER_COMMAND=node research/evidence/reports/20261023-validation-01/browser-e2e.mjs
LAST_BUG_REPRO_COMMAND=node research/evidence/reports/20261023-validation-01/test_native_save_directory.mjs
SAFE_NEXT_ACTION=Recover and model the native combat settlement call chain, then add a deterministic before/after parity case when original-app observations are available.
```
