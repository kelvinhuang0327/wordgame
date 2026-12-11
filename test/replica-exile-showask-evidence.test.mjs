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
    "../scripts/verify_exile_showask_partial_evidence.py",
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

test("exile-showask genuine PARTIAL evidence registry matches the repo", () => {
  const { status, body } = runVerifier(repoRoot);
  assert.equal(status, 0, JSON.stringify(body.problems));
  assert.equal(body.ok, true);
  assert.deepEqual(body.problems, []);
  assert.equal(
    body.key,
    "native_exile_shared_showask_ui_observation_20261029",
  );
  assert.deepEqual(body.partial_tokens, [
    "PARTIAL_EXILE_SPECIFIC_LIVE_BEHAVIOR",
  ]);

  // The screenshot pin matched at registration and is locked here so
  // a later evidence change forces re-registration.
  assert.equal(body.screenshot.pin, "match");
  assert.equal(
    body.screenshot.sha256_current,
    "fc159a8a60e6c750d072182bd2e3623f4f0a08a78241e10869e3ef578215190e",
  );

  // Referenced reports carry no pin in the entry; current hashes are
  // locked here as the Phase 12 registration pins.
  const byField = Object.fromEntries(
    body.references.map((item) => [item.field, item]),
  );
  assert.deepEqual(Object.keys(byField).sort(), [
    "exile_linkage_evidence",
    "source_report",
  ]);
  assert.equal(byField.source_report.exists, true);
  assert.equal(
    byField.source_report.sha256_current,
    "efd60e8b818cf43583609c87b4ef95f6a7766922ca2d07bd592e569cdbfc5790",
  );
  assert.equal(byField.exile_linkage_evidence.exists, true);
  assert.equal(
    byField.exile_linkage_evidence.sha256_current,
    "dc6a793f363e65cc291dd71b221476d2e51e6b9bde9581d4dc541de60606166f",
  );

  assert.equal(body.scope_present, true);
  assert.deepEqual(body.visible_controls, ["是", "否"]);
  assert.equal(body.remaining_countdown_sample_seconds, 34);
  assert.equal(body.localized_prompt, "確定要將此人逐出師門嗎？");
  assert.ok(body.focused_tests.every((focused) => focused.present));

  // The UnityFramework pin refers to the installed native app binary,
  // which is not in this repo; it is registered, not claimed checked.
  assert.equal(body.unityframework.pin, "external_not_in_repo");
});

function writeFixture(root, { screenshotPin }) {
  const sha = (body) => createHash("sha256").update(body).digest("hex");
  const files = {
    "research/evidence/native-ui-observation-20261029.png": "fixture:png\n",
    "research/evidence/native-ui-observation-20261029.json": "{}\n",
    "research/evidence/native-exile-button-binding-analysis.json": "{}\n",
    "test/game.test.mjs":
      "test('expulsion applies the recovered leave, guest, equipment, " +
      "and work-state effects', () => {});\n" +
      "test('expulsion preserves equipped references and effect vectors " +
      "after leavec0 changes ownership', () => {});\n" +
      "test('native expulsion applies five-point feel changes only to " +
      "known eligible relation targets', () => {});\n",
  };
  files["replica-unknowns.md"] = JSON.stringify({
    native_exile_shared_showask_ui_observation_20261029: {
      status:
        "PASS_SHARED_ROOT_SHOWASK_VISUAL_AND_YES_NO_CONTROLS_OBSERVED; " +
        "PARTIAL_EXILE_SPECIFIC_LIVE_BEHAVIOR",
      target: { unityframework_sha256: "0".repeat(64) },
      native_observation: {
        screenshot: "research/evidence/native-ui-observation-20261029.png",
        screenshot_sha256:
          screenshotPin ??
          sha(files["research/evidence/native-ui-observation-20261029.png"]),
        source_report: "research/evidence/native-ui-observation-20261029.json",
        visible_controls: ["是", "否"],
        remaining_countdown_sample_seconds: 34,
        scope:
          "The prompt was not the exile prompt. " +
          "No native dialog control was pressed.",
      },
      exile_linkage: {
        evidence: "research/evidence/native-exile-button-binding-analysis.json",
        localized_prompt: "確定要將此人逐出師門嗎？",
        inference: "The exile-specific prompt instance itself was not triggered.",
      },
      prototype_comparison: {
        visual_review:
          "This is a component-level visual comparison, " +
          "not a pixel-diff measurement.",
        code_change_this_increment: false,
      },
      limitations: [
        "The live exile button was not activated.",
        "Pixel-level matching was not measured.",
        "Exile callback execution remain unverified.",
      ],
    },
  });
  for (const [rel, content] of Object.entries(files)) {
    const path = join(root, rel);
    mkdirSync(dirname(path), { recursive: true });
    writeFileSync(path, content);
  }
}

test("verifier fails when the exile-showask screenshot pin breaks", () => {
  const dir = mkdtempSync(join(tmpdir(), "exile-showask-"));
  try {
    writeFixture(dir, {});
    const okRun = runVerifier(dir);
    assert.equal(okRun.status, 0, JSON.stringify(okRun.body.problems));

    writeFixture(dir, { screenshotPin: "f".repeat(64) });
    const brokenRun = runVerifier(dir);
    assert.equal(brokenRun.status, 1);
    assert.equal(brokenRun.body.ok, false);
    assert.ok(
      brokenRun.body.problems.some((problem) =>
        problem.includes("screenshot pin is drift"),
      ),
    );
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
