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
    "../scripts/verify_overview_order_partial_evidence.py",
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

test("overview-order genuine PARTIAL evidence registry matches the repo", () => {
  const { status, body } = runVerifier(repoRoot);
  assert.equal(status, 0, JSON.stringify(body.problems));
  assert.equal(body.ok, true);
  assert.deepEqual(body.problems, []);
  assert.equal(body.key, "prototype_native_overview_order_20261101");
  assert.deepEqual(body.partial_tokens, [
    "PARTIAL_SAME_SAVE_AND_BLOCK0_POSITION_UNVERIFIED",
  ]);

  // All three screenshot pins matched at registration and are locked
  // here so a later evidence change forces re-registration.
  const byField = Object.fromEntries(
    body.screenshots.map((item) => [item.field, item]),
  );
  assert.deepEqual(Object.keys(byField).sort(), [
    "native_screenshot",
    "prototype_screenshot_0",
    "prototype_screenshot_1",
  ]);
  for (const item of body.screenshots) {
    assert.equal(item.pin, "match", item.field);
    assert.equal(item.sha256_current, item.sha256_recorded, item.field);
  }
  assert.equal(
    byField.native_screenshot.sha256_current,
    "eddfcf269c25c5a6043705d628b8fb951bf962fc39a144c7d6af4d5b054b5172",
  );
  assert.equal(
    byField.prototype_screenshot_0.sha256_current,
    "f9f62792978da18728876a5c14deda476a3c42f9517508621cb283e714bb95a6",
  );
  assert.equal(
    byField.prototype_screenshot_1.sha256_current,
    "ddea0bae1675054ecfeba953265c21675cce9de8b9209ad4a342a405d0f2879c",
  );

  // The report has no pin in the entry; the current hash is locked
  // here as the Phase 11 registration pin.
  assert.equal(body.report.exists, true);
  assert.equal(
    body.report.sha256_current,
    "8b4f48df66963f74ead9281197ab36c0698b6e3b71e4aec4613264e1658ebba2",
  );

  assert.equal(body.scope_note_present, true);
  assert.equal(
    body.interaction,
    "none in native app; prototype screenshot only",
  );
  assert.equal(body.overview_dom_order.length, 4);
  assert.deepEqual(body.synthetic_gate_state, {
    "nativeSaveMaps.ints.waimen": 3,
    "nativeSaveMaps.ints.championtime": 1,
  });
  assert.ok(body.focused_tests.every((focused) => focused.present));

  // The historical source pin drifted after the 2026-11-01 capture;
  // drift is registered, not claimed as a match.
  assert.equal(body.source.path, "src/main.mjs");
  assert.equal(body.source.pin, "drift");
});

function writeFixture(root, { nativePin }) {
  const sha = (body) => createHash("sha256").update(body).digest("hex");
  const shots = {
    native: "research/evidence/native-ui-overview-live-20261101.png",
    prototype: "research/evidence/prototype-native-overview-order-20261101.png",
    gateOpen:
      "research/evidence/prototype-native-overview-gate-open-20261101.png",
  };
  const files = {
    "research/evidence/prototype-native-overview-order-20261101.md":
      "# fixture\n",
    "src/main.mjs": "// fixture\n",
    "test/ui.test.mjs":
      "test('overview reproduces the native leader and hunt actions, " +
      "including direct roster entry', () => {});\n" +
      "test('overview reproduces the observed block0 main-peak values " +
      "and native controls', () => {});\n",
  };
  for (const rel of Object.values(shots)) {
    files[rel] = `fixture:${rel}\n`;
  }
  files["replica-unknowns.md"] = JSON.stringify({
    prototype_native_overview_order_20261101: {
      status:
        "PASS_NATIVE_ORDER_RETAINED_AND_PROTOTYPE_GATE_OPEN_CAPTURE; " +
        "PARTIAL_SAME_SAVE_AND_BLOCK0_POSITION_UNVERIFIED",
      report: "research/evidence/prototype-native-overview-order-20261101.md",
      native_screenshot: shots.native,
      native_screenshot_sha256: nativePin ?? sha(files[shots.native]),
      prototype_screenshots: [
        { path: shots.prototype, sha256: sha(files[shots.prototype]) },
        { path: shots.gateOpen, sha256: sha(files[shots.gateOpen]) },
      ],
      source: "src/main.mjs",
      source_sha256: "0".repeat(64),
      overview_dom_order: [
        "home-master-overview",
        "native-championship-entry-panel (when gate available)",
        "home-combat-panel",
        "native-action-scene",
      ],
      synthetic_gate_state: {
        "nativeSaveMaps.ints.waimen": 3,
        "nativeSaveMaps.ints.championtime": 1,
      },
      interaction: "none in native app; prototype screenshot only",
      scope_note:
        "The prototype capture used an isolated synthetic fresh save, " +
        "not the native save. Exact native block0 placement remains unknown.",
    },
  });
  for (const [rel, content] of Object.entries(files)) {
    const path = join(root, rel);
    mkdirSync(dirname(path), { recursive: true });
    writeFileSync(path, content);
  }
}

test("verifier fails when any overview-order screenshot pin breaks", () => {
  const dir = mkdtempSync(join(tmpdir(), "overview-order-"));
  try {
    writeFixture(dir, {});
    const okRun = runVerifier(dir);
    assert.equal(okRun.status, 0, JSON.stringify(okRun.body.problems));

    writeFixture(dir, { nativePin: "f".repeat(64) });
    const brokenRun = runVerifier(dir);
    assert.equal(brokenRun.status, 1);
    assert.equal(brokenRun.body.ok, false);
    assert.ok(
      brokenRun.body.problems.some((problem) =>
        problem.includes("native_screenshot pin is drift"),
      ),
    );
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
