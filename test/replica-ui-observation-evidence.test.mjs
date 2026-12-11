import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const verifier = fileURLToPath(
  new URL(
    "../scripts/verify_ui_observation_partial_evidence.py",
    import.meta.url,
  ),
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

test("ui-observation genuine PARTIAL evidence registry matches the repo", () => {
  const { status, body } = runVerifier(repoRoot);
  assert.equal(status, 0, JSON.stringify(body.problems));
  assert.equal(body.ok, true);
  assert.deepEqual(body.problems, []);
  assert.equal(body.key, "native_ui_observation_20261029");
  assert.deepEqual(body.partial_tokens, ["PARTIAL_UI_COVERAGE"]);

  // All three in-repo evidence pins matched at registration and are
  // locked here so a later evidence change forces re-registration.
  const byField = Object.fromEntries(
    body.evidence.map((item) => [item.field, item]),
  );
  assert.deepEqual(Object.keys(byField).sort(), [
    "analysis",
    "evidence_bundle",
    "screenshot",
  ]);
  for (const item of body.evidence) {
    assert.equal(item.pin, "match", item.field);
    assert.equal(item.sha256_current, item.sha256_recorded, item.field);
  }
  assert.equal(
    byField.evidence_bundle.sha256_current,
    "efd60e8b818cf43583609c87b4ef95f6a7766922ca2d07bd592e569cdbfc5790",
  );
  assert.equal(
    byField.analysis.sha256_current,
    "5194925535ab908044ec0c51192baa6e3c363379d29bc8f3a09b4095a15047ac",
  );
  assert.equal(
    byField.screenshot.sha256_current,
    "fc159a8a60e6c750d072182bd2e3623f4f0a08a78241e10869e3ef578215190e",
  );
  assert.equal(body.analysis_has_limitations, true);
  assert.equal(body.bundle_evidence_id, body.evidence_id);
  assert.ok(body.focused_tests.every((focused) => focused.present));
});

function writeFixture(root, { analysisPin }) {
  const bundleRel = "research/evidence/native-ui-observation-20261029.json";
  const analysisRel =
    "research/evidence/native-ui-observation-20261029-analysis.json";
  const screenshotRel = "research/evidence/native-ui-observation-20261029.png";
  const evidenceId = "ev_fixture";
  const mainExecutableSha = "a".repeat(64);
  const unityframeworkSha = "b".repeat(64);
  const screenshotBody = "fixture-png-bytes";
  const sha = (body) => createHash("sha256").update(body).digest("hex");
  const bundleBody = JSON.stringify({
    artifacts: [{ digest: { sha256: mainExecutableSha } }],
    records: [{ evidence_id: evidenceId }],
  });
  const analysisBody = JSON.stringify({
    evidence_id: evidenceId,
    operation: "observe_native_ui",
    target: {
      version: "1.368",
      build: "4",
      architecture: "arm64",
      unityframework_sha256: unityframeworkSha,
      main_executable_sha256: mainExecutableSha,
    },
    screenshot: { path: screenshotRel, sha256: sha(screenshotBody) },
    limitations: ["fixture limitation"],
  });
  const files = {
    [bundleRel]: bundleBody,
    [analysisRel]: analysisBody,
    [screenshotRel]: screenshotBody,
    "test/ui.test.mjs":
      "test('status sidebar uses native showfloats formatting for money " +
      "and people ledgers', () => {});\n",
    "replica-unknowns.md": JSON.stringify({
      native_ui_observation_20261029: {
        status:
          "PARTIAL_UI_COVERAGE; MONEY_TREND_ARROW_CALLER_UNRESOLVED",
        target_version: "1.368",
        target_build: "4",
        target_architecture: "arm64",
        unityframework_sha256: unityframeworkSha,
        main_executable_sha256: mainExecutableSha,
        operation: "observe_native_ui",
        evidence_id: evidenceId,
        evidence_bundle: bundleRel,
        evidence_bundle_sha256: sha(bundleBody),
        analysis: analysisRel,
        analysis_sha256: analysisPin ?? sha(analysisBody),
        screenshot: {
          path: screenshotRel,
          width: 1060,
          height: 773,
          sha256: sha(screenshotBody),
        },
        limitations: ["fixture limitation"],
      },
    }),
  };
  for (const [rel, content] of Object.entries(files)) {
    const path = join(root, rel);
    mkdirSync(dirname(path), { recursive: true });
    writeFileSync(path, content);
  }
}

test("verifier fails when any ui-observation evidence pin breaks", () => {
  const dir = mkdtempSync(join(tmpdir(), "ui-observation-"));
  try {
    writeFixture(dir, {});
    const okRun = runVerifier(dir);
    assert.equal(okRun.status, 0, JSON.stringify(okRun.body.problems));

    writeFixture(dir, { analysisPin: "f".repeat(64) });
    const brokenRun = runVerifier(dir);
    assert.equal(brokenRun.status, 1);
    assert.equal(brokenRun.body.ok, false);
    assert.ok(
      brokenRun.body.problems.some((problem) =>
        problem.includes("analysis pin is drift"),
      ),
    );
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
