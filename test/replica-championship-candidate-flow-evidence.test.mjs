import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const verifier = fileURLToPath(new URL("../scripts/verify_championship_candidate_flow_partial_evidence.py", import.meta.url));
const repoRoot = fileURLToPath(new URL("..", import.meta.url));
function runVerifier(root) {
  const r = spawnSync("python3", [verifier, "--json", "--root", root], { encoding: "utf8", timeout: 30_000 });
  return { status: r.status, body: JSON.parse(r.stdout) };
}

test("championship candidate-flow genuine PARTIAL evidence registry matches the repo", () => {
  const { status, body } = runVerifier(repoRoot);
  assert.equal(status, 0, JSON.stringify(body.problems));
  assert.equal(body.ok, true);
  assert.equal(body.key, "championship_candidate_flow");
  const byField = Object.fromEntries(body.references.map((i) => [i.field, i]));
  assert.equal(byField.report.sha256_current, "c317c43b440dd68ae2030d0df720558de15da3441a7f072d971545c85e0efcc6");
  assert.equal(byField.analyzer.sha256_current, "55e42acadb1f845731b9947e887be3f89fb69664ec22b46ceafc4580bb35b4dd");
  // Historical pin drift registered, not rewritten.
  assert.equal(body.recorded_pin, "14abfecb8e3fc29929d10f4bf75b7a2e3f20564a452bbd3de98cf66845c64640");
  assert.equal(body.pin_matches_current, false);
  assert.equal(body.prize_selector_dependency.pin_matches_current, true);
  assert.equal(body.prize_selector_dependency.sha256_current, "462353d223aa6586dd317b14387950484019143734d3d3be4f65389674092147");
  assert.equal(body.unresolved_present, true);
  assert.ok(body.focused_tests.every((f) => f.present));
  assert.equal(body.source_hashes.pin, "external_not_in_repo");
});

function writeFixture(root, { gaps }) {
  const depContent = "{}\n";
  const depHash = createHash("sha256").update(depContent).digest("hex");
  const files = {
    "research/evidence/native-championship-prize-selector-analysis.json": depContent,
    "research/evidence/native-championship-candidate-flow-analysis.json": JSON.stringify({
      status: "PASS_HASH_PINNED_CHAMPIONSHIP_CANDIDATE_DECISION_AND_MASTER_APPEND_STATIC_FLOW",
      sources: { unity_framework: { sha256: "0".repeat(64) } },
      evidence_dependencies: { prize_selector: { path: "research/evidence/native-championship-prize-selector-analysis.json", sha256: depHash } },
      prototype_mapping: { not_modeled: ["complete setjobbts row enumeration", "controlled original-app flow comparison"] },
      analysis_limits: ["No controlled original-app interaction or save mutation was performed."],
    }),
    "scripts/analyze_native_championship_candidate_flow.py": "# fixture\n",
    "test/game.test.mjs":
      "test('championship master eligibility uses the strict candidate age and live apprentice cap gates', () => {});\n" +
      "test('championship candidate uses the recovered creator, family, equipment, age, and level_s branches', () => {});\n" +
      "test('championship decision callbacks apply verified prize writes and preserve unresolved outcomes', () => {});\n",
    "replica-unknowns.md": JSON.stringify({ championship_candidate_flow: {
      status: "PASS_HASH_PINNED_DISCHAMPION_ROUTES_MASTER_APPEND_AND_PARTIAL_CDAY_LVUPSRATE_INTEGRATION",
      command: "npm run analyze:championship-candidate-flow",
      report: "research/evidence/native-championship-candidate-flow-analysis.json",
      report_sha256: "f".repeat(64),
      remaining_runtime_gaps: gaps ?? [
        "remaining candidate field completeness and Unity RNG parity",
        "complete setjobbts roster enumeration",
        "runtime mutation of dns.fueffect and other outputs",
        "controlled original-app flow/visual comparison",
      ],
      corrected_history_routes: {
        selected_master: "event 16 [16,masterId,candidateId] after selected prize settlement; person.cday follows",
        no_master: "event 15 [15] before owner -2 prize settlement",
      },
      rea_master_apprentice_append: { append_address: "0x00B83EC4", itemtohome_address: "0x00B83ED4", dedup_guard: false },
    } }),
  };
  for (const [rel, content] of Object.entries(files)) {
    const p = join(root, rel); mkdirSync(dirname(p), { recursive: true }); writeFileSync(p, content);
  }
}

test("verifier fails when championship remaining gaps disappear", () => {
  const dir = mkdtempSync(join(tmpdir(), "championship-candidate-"));
  try {
    writeFixture(dir, {});
    assert.equal(runVerifier(dir).status, 0);
    writeFixture(dir, { gaps: [] });
    const broken = runVerifier(dir);
    assert.equal(broken.status, 1);
    assert.ok(broken.body.problems.some((p) => p.includes("remaining_runtime_gaps no longer state")));
  } finally { rmSync(dir, { recursive: true, force: true }); }
});
