import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const verifier = fileURLToPath(new URL("../scripts/verify_cday_high_realm_lvup_partial_evidence.py", import.meta.url));
const repoRoot = fileURLToPath(new URL("..", import.meta.url));
function runVerifier(root) {
  const r = spawnSync("python3", [verifier, "--json", "--root", root], { encoding: "utf8", timeout: 30_000 });
  return { status: r.status, body: JSON.parse(r.stdout) };
}

test("cday high-realm lvup genuine PARTIAL evidence registry matches the repo", () => {
  const { status, body } = runVerifier(repoRoot);
  assert.equal(status, 0, JSON.stringify(body.problems));
  assert.equal(body.ok, true);
  assert.equal(body.key, "cday_high_realm_lvup");
  const byField = Object.fromEntries(body.references.map((i) => [i.field, i]));
  assert.equal(byField.report.sha256_current, "f1553e03c11dd31723946ffbbd1fa440fde244e662270ad3d565e44b060eddb6");
  assert.equal(byField.deadfly_analysis.sha256_current, "6afed9e1f3e92cf197fb907ce67d2f3cfadca840ad6b4319d32cac1bec707bc0");
  assert.equal(byField.analyzer.sha256_current, "f325c56b7a3ac7a34d51a2ce5748dc229c4319a478dd4328daba3ebeb35cafc8");
  assert.equal(body.external_pins_match, true);
  // Historical source-pin drift registered, not rewritten.
  assert.equal(body.source_pin_drift.deadfly_analysis.recorded_pin, "618cc78acf04ed234fc1bef03dd3265f78e4726c8ec85add5dab7620e7b50654");
  assert.equal(body.source_pin_drift.deadfly_analysis.pin_matches_current, false);
  assert.equal(body.source_pin_drift.analyzer.recorded_pin, "d4c314a51b3929ea5c6ea8efadc25622501c159be774331c6177d030e532b757");
  assert.equal(body.source_pin_drift.analyzer.pin_matches_current, false);
  assert.equal(body.source_pin_drift.person_death_analysis.recorded_pin, "a97d1c4fb1e088561ceaef98853e88fdfa8557fb9e766f9f600f415920513c8b");
  assert.equal(body.source_pin_drift.person_death_analysis.sha256_current, "f596006056773893dd847575fe18a88f52943e39ec5a25f37aeee073891527b8");
  assert.equal(body.source_pin_drift.person_death_analysis.pin_matches_current, false);
  assert.equal(body.unresolved_present, true);
  assert.ok(body.focused_tests.every((f) => f.present));
  assert.equal(body.source_hashes.pin, "external_not_in_repo");
});

function writeFixture(root, { limitations }) {
  const files = {
    "research/evidence/native-cday-high-realm-deadfly-gate-analysis.json": JSON.stringify({
      status: "PASS_HASH_PINNED_TIANTI_DEADFLY_GATE_AND_LVUPTIME_RESET",
    }),
    "research/evidence/native-person-death-analysis.json": "{}\n",
    "research/evidence/native-cday-high-realm-lvup-analysis.json": JSON.stringify({
      status: "MAPPED_NATIVE_CDAY_HIGH_REALM_ASCENSION_TIANTI_AND_DEADFLY_GATE; NON_GUEST_HISTORY_RELATION_TAIL_PARTIAL",
      target: { unityframework_sha256: "a".repeat(64), metadata_sha256: "b".repeat(64) },
      source_pins: {
        person_isil: { path: ".research-cache/person.txt", sha256: "0".repeat(64) },
        root_isil: { path: ".research-cache/root.txt", sha256: "0".repeat(64) },
        native_person_death_analysis: { path: "research/evidence/native-person-death-analysis.json", sha256: "c".repeat(64) },
        native_high_realm_deadfly_gate_analysis: {
          path: "research/evidence/native-cday-high-realm-deadfly-gate-analysis.json",
          sha256: "d".repeat(64),
          analyzer: "scripts/analyze_native_high_realm_deadfly_gate.py",
          analyzer_sha256: "e".repeat(64),
        },
      },
    }),
    "scripts/analyze_native_high_realm_deadfly_gate.py": "# fixture\n",
    "test/game.test.mjs":
      "test('advanceSeason applies the native cday high-realm forced lvup and early-return gates', () => {});\n",
    "test/native-archive-view.test.mjs":
      "test('native archive projects confirmed living-person scalars', () => {});\n" +
      "test('death projection keeps native table record encodings', () => {});\n",
    "replica-unknowns.md": JSON.stringify({ cday_high_realm_lvup: {
      status: "MAPPED; NON_GUEST_HISTORY_RELATION_TAIL_PARTIAL",
      report: "research/evidence/native-cday-high-realm-lvup-analysis.json",
      installed_unityframework_sha256: "a".repeat(64),
      rea_metadata_sha256: "b".repeat(64),
      ascension_stores: "non-guests consume Random.Range(7,14); deadfly below 10; clears lvuptime at 0x00B43B0C",
      guest_branch: "Guest early return and tianti skip are mapped; non-guest tail partial.",
      verification: { lvuptime_reset: {
        native_store: "0x00B43B0C STR W31, [X19 + 0x168]",
        analysis: "research/evidence/native-cday-high-realm-deadfly-gate-analysis.json",
        analyzer: "scripts/analyze_native_high_realm_deadfly_gate.py",
      } },
      limitations: limitations ?? [
        "Non-guest ascension history/relationship events remain partial.",
        "Controlled original-app gameplay comparison and regenerated .sa reload acceptance remain unverified; full gameplay equivalence is not established.",
      ],
    } }),
  };
  for (const [rel, content] of Object.entries(files)) {
    const p = join(root, rel); mkdirSync(dirname(p), { recursive: true }); writeFileSync(p, content);
  }
}

test("verifier fails when cday high-realm limitations disappear", () => {
  const dir = mkdtempSync(join(tmpdir(), "cday-high-realm-"));
  try {
    writeFixture(dir, {});
    assert.equal(runVerifier(dir).status, 0);
    writeFixture(dir, { limitations: [] });
    const broken = runVerifier(dir);
    assert.equal(broken.status, 1);
    assert.ok(broken.body.problems.some((p) => p.includes("limitations no longer state")));
  } finally { rmSync(dir, { recursive: true, force: true }); }
});
