import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const verifier = fileURLToPath(
  new URL("../scripts/verify_main_peak_partial_evidence.py", import.meta.url),
);
const repoRoot = fileURLToPath(new URL("..", import.meta.url));

function runVerifier(root) {
  const result = spawnSync(
    "python3",
    [verifier, "--json", "--root", root],
    { encoding: "utf8", timeout: 30_000 },
  );
  return { status: result.status, body: JSON.parse(result.stdout) };
}

test("main-peak genuine PARTIAL evidence registry matches the repo", () => {
  const { status, body } = runVerifier(repoRoot);
  assert.equal(status, 0, JSON.stringify(body.problems));
  assert.equal(body.ok, true);
  assert.deepEqual(body.problems, []);
  assert.equal(body.key, "native_main_peak_upgrade");
  assert.deepEqual(body.partial_tokens, ["PASS_HASH_PINNED_PARTIAL_MODEL"]);
  assert.equal(body.analyzer_exists, true);

  // All three evidence pins matched at registration and are locked here
  // so a later evidence change forces re-registration.
  const byField = Object.fromEntries(
    body.evidence.map((item) => [item.field, item]),
  );
  assert.deepEqual(Object.keys(byField).sort(), [
    "capacity_rea_evidence",
    "rea_evidence",
    "report",
  ]);
  for (const item of body.evidence) {
    assert.equal(item.pin, "match", item.field);
    assert.equal(item.sha256_current, item.sha256_recorded, item.field);
  }
  assert.equal(
    byField.report.sha256_current,
    "1411bf99a146ffe5c131d488247773c8a89126231084d97955cd643a0b619a5b",
  );
  assert.equal(
    byField.rea_evidence.sha256_current,
    "95e754d9f66dc0da2490c6a5448d85ed9c0b99fe72a3f5489e7bf9ec61e4cc0e",
  );
  assert.equal(
    byField.capacity_rea_evidence.sha256_current,
    "f6af8577717c5929f286a6e27ea3e716aa457b5ec413b18b86cdaf166b13fffb",
  );
  assert.equal(body.report_has_limitations, true);
  assert.equal(body.original_app_runtime_comparison, "NOT RUN");
  assert.ok(body.focused_tests.every((focused) => focused.present));
});

function writeFixture(root, { reportPin }) {
  const reportRel = "research/evidence/native-main-peak-upgrade-analysis.json";
  const reaRel = "research/evidence/native-main-peak-upgrade-rea-evidence.json";
  const capacityRel =
    "research/evidence/native-main-peak-capacity-rea-evidence.json";
  const reportBody = JSON.stringify({
    status: "PASS_HASH_PINNED_FUNDED_MAIN_PEAK_UPGRADE_CALLBACK",
    capacity_projection: {
      status: "PASS_HASH_PINNED_NATIVE_WAIMENMAX_CAP_FORMULA_AND_CTODAY_ORDER",
    },
    limitations: ["fixture limitation"],
  });
  const sha = (body) => createHash("sha256").update(body).digest("hex");
  const files = {
    "scripts/analyze_native_main_peak_upgrade.py": "# fixture\n",
    [reportRel]: reportBody,
    [reaRel]: "{}\n",
    [capacityRel]: "{}\n",
    "test/game.test.mjs":
      "test('native housecost and main-peak upgrade match the funded " +
      "root callback', () => {});\n",
    "test/native-overview-ledgers.test.mjs":
      "test('native waimenmax uses a doubled work0lv cap term and " +
      "preserves unknown values', () => {});\n",
    "replica-unknowns.md": JSON.stringify({
      native_main_peak_upgrade: {
        status: "PASS_HASH_PINNED_PARTIAL_MODEL",
        analyzer: "scripts/analyze_native_main_peak_upgrade.py",
        report: reportRel,
        report_sha256: reportPin ?? sha(reportBody),
        rea_evidence: reaRel,
        rea_evidence_sha256: sha("{}\n"),
        capacity_rea_evidence: capacityRel,
        capacity_rea_evidence_sha256: sha("{}\n"),
        limitations: ["fixture limitation"],
        original_app_runtime_comparison: "NOT RUN",
      },
    }),
  };
  for (const [rel, content] of Object.entries(files)) {
    const path = join(root, rel);
    mkdirSync(dirname(path), { recursive: true });
    writeFileSync(path, content);
  }
}

test("verifier fails when any main-peak evidence pin breaks", () => {
  const dir = mkdtempSync(join(tmpdir(), "main-peak-"));
  try {
    writeFixture(dir, {});
    const okRun = runVerifier(dir);
    assert.equal(okRun.status, 0, JSON.stringify(okRun.body.problems));

    writeFixture(dir, { reportPin: "f".repeat(64) });
    const brokenRun = runVerifier(dir);
    assert.equal(brokenRun.status, 1);
    assert.equal(brokenRun.body.ok, false);
    assert.ok(
      brokenRun.body.problems.some((problem) =>
        problem.includes("report pin is drift"),
      ),
    );
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
