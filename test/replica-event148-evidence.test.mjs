import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const verifier = fileURLToPath(
  new URL("../scripts/verify_event148_partial_evidence.py", import.meta.url),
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

test("event-148 genuine PARTIAL evidence registry matches the repo", () => {
  const { status, body } = runVerifier(repoRoot);
  assert.equal(status, 0, JSON.stringify(body.problems));
  assert.equal(body.ok, true);
  assert.deepEqual(body.problems, []);

  const byKey = Object.fromEntries(body.items.map((item) => [item.key, item]));
  assert.deepEqual(Object.keys(byKey).sort(), [
    "native_event148_history_analysis",
    "native_event148_threshold_audit",
  ]);
  // The threshold audit pins the current report version exactly.
  const audit = byKey.native_event148_threshold_audit;
  assert.equal(audit.report_pin, "match");
  assert.equal(
    audit.report_sha256_current,
    "fd9559c12adfe90103bb8cf1264253adda7abb3ae707a33f7ca0702ced5f35ca",
  );
  // The history entry pins an earlier report version: registered drift,
  // locked here so a further report change forces re-registration.
  const history = byKey.native_event148_history_analysis;
  assert.equal(history.report_pin, "drift");
  assert.equal(
    history.report_sha256_recorded,
    "6faf4f31f4b5d2a5c208208c5b534ad012e0f413f1c19f79df9f89904b275227",
  );
  assert.equal(history.report_sha256_current, audit.report_sha256_current);
  // Corrected prompt report also drifted from its recorded pin.
  assert.equal(body.prompt_report.pin, "drift");
  assert.equal(
    body.prompt_report.sha256_recorded,
    "5040dce99fac5c38e9f5a05a64e285bc207ee065d6180d66497ef677d0dff445",
  );
  assert.equal(
    body.prompt_report.sha256_current,
    "d9d592aec870cb0a63822c72942312aad84c17b385ca3d21e5e752a012080f90",
  );
  assert.equal(body.registered_drifts.length, 2);
  assert.equal(body.report_has_limitations, true);
  assert.ok(body.focused_tests.every((focused) => focused.present));
});

function writeFixture(root, { thresholdPin }) {
  const reportRel = "research/evidence/native-sect-history-event148-analysis.json";
  const promptRel = "research/evidence/native-event81-113-prompt-analysis.json";
  const reportBody = JSON.stringify({
    status:
      "PASS_HASH_PINNED_EVENT148_WRITER_DISPATCH_FORMATTER_AND_THRESHOLD_AUDIT",
    limitations: ["fixture limitation"],
  });
  const reportSha = createHash("sha256").update(reportBody).digest("hex");
  const files = {
    "scripts/analyze_native_sect_history_event148.py": "# fixture\n",
    [reportRel]: reportBody,
    [promptRel]: "{}\n",
    "test/game.test.mjs":
      "test('native event 148 personal and sect history rows preserve " +
      "source/candidate payload order in saves', () => {});\n",
    "test/ui.test.mjs":
      "test('sect chronicle renders event-148 discovery and pact-breaking " +
      "history from native payload order', () => {});\n",
    "replica-unknowns.md": JSON.stringify({
      native_event148_history_analysis: {
        status: "PASS_X; PARTIAL_FIRST_D11_REACHING_VALUE",
        analyzer: "scripts/analyze_native_sect_history_event148.py",
        report: reportRel,
        report_sha256: "0".repeat(64),
      },
      native_event148_threshold_audit: {
        status: "PASS_Y; PARTIAL_D11_REACHING_VALUE_UNRESOLVED",
        analyzer: "scripts/analyze_native_sect_history_event148.py",
        report: reportRel,
        report_sha256: thresholdPin ?? reportSha,
        prompt_report_corrected: promptRel,
        prompt_report_sha256: "1".repeat(64),
      },
    }),
  };
  for (const [rel, content] of Object.entries(files)) {
    const path = join(root, rel);
    mkdirSync(dirname(path), { recursive: true });
    writeFileSync(path, content);
  }
}

test("verifier reports drift and fails when the threshold pin breaks", () => {
  const dir = mkdtempSync(join(tmpdir(), "event148-"));
  try {
    writeFixture(dir, {});
    const okRun = runVerifier(dir);
    assert.equal(okRun.status, 0, JSON.stringify(okRun.body.problems));
    assert.equal(okRun.body.registered_drifts.length, 2);

    writeFixture(dir, { thresholdPin: "f".repeat(64) });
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
