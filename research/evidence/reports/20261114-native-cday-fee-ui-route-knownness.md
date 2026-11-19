# Native cday fee label route-knownness repair

Date: 2026-11-14 (Asia/Taipei)

## Finding

The assignment panel displayed a numeric per-xun maintenance fee from projected `nativeJob` and `nativeLevelL` values without first confirming that the person reaches the native `ctoday` resident/guest `cday` route. In particular, a legacy local save can retain `nativeFlyKnown=false` while its UI-safe `fly=false` fallback makes the fee look definite.

## Repair

- The assignment label now calls the same `resolveNativeCtodayPersonRoute` decision used by the season simulation.
- Unknown lifecycle routing displays `旬費未知`; known routes that bypass `cday` display `本旬不收旬費`.
- Numeric fees are shown only for known resident/guest `cday` routes with a usable native job and level. When an imported source row has no valid `_job`, the display does not infer one from the prototype role.
- This changes only local status text; it does not change fee collection or native behavior.

## Verification and limits

- Focused assignment-panel regression: PASS (1 selected, 0 failed). It covers a known fee, unknown native level, and unknown `_fly` route.
- Source syntax and scoped whitespace checks: PASS.
- Static route evidence: `research/evidence/native-ctoday-money-maintenance-analysis.json` and `research/evidence/reports/20261114-native-cday-fee-imported-job-authority.md`.
- The original build 1.368 app remains unavailable, so row 10 stays partial and no native visual/runtime equivalence is claimed.
