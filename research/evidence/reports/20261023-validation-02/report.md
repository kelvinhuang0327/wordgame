# Functional validation report — 2026-10-23

**Classification: `VALIDATION_READY_WITH_GAPS`**

This run validated the local recreation and its supporting research scripts without editing product source. The configured Node test suite passed **331/331** tests (0 failed, 0 skipped). Node reported **97.97% line, 87.48% branch, and 97.07% function coverage across all covered files**, including test modules and `scripts/native_save_format.mjs`; this is not an app-only aggregate. These figures measure code execution, not similarity to the original game.

The 26-component test matrix is fully accounted for: **23 PASS, 2 ENVIRONMENT_BLOCKER, and 1 PARTIAL**. A separate isolated-server smoke harness passed **10/10** HTTP/API assertions, including static delivery, HEAD, 404, encoded path traversal rejection, unsupported methods, cross-origin import rejection, and safe handling of an empty isolated native-save directory. The running local page at `http://localhost:4173/` returned HTTP 200 and contained the application root.

All **285 public PNGs** had valid PNG signatures, IHDR chunks, and nonzero dimensions. Syntax checks passed for **24 Node ES modules** and **63 Python scripts**. `npm ls --depth=0`, the package script inventory, `npm run analyze:legacy-creation`, and `npm run analyze:itemtohome-callers` also passed. The pinned source manifest verified **458/458** files and retained digest `07e65deb27482a69a71c4a27f2fc6e88345bc06125ea65cdc0faa34a655f1759`; no product-source file changed during validation.

## Gaps that remain

- Browser E2E and visual layout checks could not run: local browser use is disabled in this Work session, and Playwright/Puppeteer are absent. HTTP delivery and DOM tests do not establish rendered layout or real interaction parity.
- The research-analysis toolchain is only partially exercised. Syntax checks cover its scripts, and two native analyses passed, but this run did not execute every analyzer against every artifact/provider. The combat follow-up is recorded in `combat-path-followup.md`; REA Ghidra timed out during startup at 330,000 ms, so that query produced no new native evidence.
- Combat preview evidence does not establish native battle settlement. Native battle outcome, damage, deaths, rewards, and some party rules remain unresolved; the prototype still labels its outcome estimate accordingly.
- The original application's backend, account/purchase transactions, native-save write-back, and acceptance of exported data in the original app were not exercised.
- The broader `research/evidence/replica-matrix.csv` still classifies all feature families as mapped/partial rather than complete. The validation results do not support a defensible overall reproduction percentage or a 100% claim.

No product defect was found in the checks that ran. The two browser rows are environment blockers; the research-toolchain row is partial, not a failure. Treat unresolved native behavior as unknown and keep it out of exact-parity claims.

## Resume block

Continue the existing fidelity goal from the current workspace. The highest-value evidence gap remains the native combat settlement path: establish the actual battle coroutine and its damage/death/reward side effects from the pinned app build before changing the prototype. Do not substitute the `gofight` presentation trace or the current estimated preview formula for settlement evidence. The target-page callback was traced to reward-label formatting, which does not establish actual reward credit. Then update `research/evidence/replica-matrix.csv`, add focused state and UI tests for any newly verified branch, and rerun only the affected checks plus the configured suite. Browser visual verification remains blocked until local browser use is available.
