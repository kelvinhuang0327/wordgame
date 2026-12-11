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
    "../scripts/verify_overview_visual_revision_partial_evidence.py",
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

test("overview visual-revision genuine PARTIAL evidence registry matches the repo", () => {
  const { status, body } = runVerifier(repoRoot);
  assert.equal(status, 0, JSON.stringify(body.problems));
  assert.equal(body.ok, true);
  assert.deepEqual(body.problems, []);
  assert.equal(
    body.key,
    "prototype_native_overview_visual_revision_20261101",
  );
  assert.deepEqual(body.partial_tokens, [
    "PARTIAL_FULL_GAMEPLAY_AND_PIXEL_PARITY",
  ]);

  // All five screenshot pins matched at registration and are locked
  // here so a later evidence change forces re-registration.
  const byField = Object.fromEntries(
    body.screenshots.map((item) => [item.field, item]),
  );
  assert.deepEqual(Object.keys(byField).sort(), [
    "event34_native_screenshot",
    "event34_prototype_screenshot",
    "event34_punctuation_wrap_screenshot",
    "native_window_screenshot",
    "prototype_screenshot",
  ]);
  for (const item of body.screenshots) {
    assert.equal(item.pin, "match", item.field);
    assert.equal(item.sha256_current, item.sha256_recorded, item.field);
  }
  assert.equal(
    byField.native_window_screenshot.sha256_current,
    "52be3f838f2aec9ed44c6b6811d6bf04788e3cdb8a964048fba07b7331b9963a",
  );
  assert.equal(
    byField.prototype_screenshot.sha256_current,
    "68498a5b8e31b0781aa20c210b78936409c9d50d266a4ac0ea997aca1a03d724",
  );
  assert.equal(
    byField.event34_native_screenshot.sha256_current,
    "fc159a8a60e6c750d072182bd2e3623f4f0a08a78241e10869e3ef578215190e",
  );
  assert.equal(
    byField.event34_prototype_screenshot.sha256_current,
    "b4d576e42eed4ac4959b9c88ce7c3ebe995b8894692dc80fd9dd4b348e013655",
  );
  assert.equal(
    byField.event34_punctuation_wrap_screenshot.sha256_current,
    "19ec25b2d6e442ae267ddd0a4667448d7769530e781e6150bfc6034021bf4655",
  );

  // Report and native evidence bundle have no pin in the entry; the
  // current hashes are locked here as the Phase 10 registration pins.
  const unpinned = Object.fromEntries(
    body.unpinned_evidence.map((item) => [item.field, item]),
  );
  assert.equal(unpinned.report.exists, true);
  assert.equal(
    unpinned.report.sha256_current,
    "ca32f969453d1672b74ac195c0f57a5ab0439862792a4e99b6d7926059efb742",
  );
  assert.equal(unpinned.native_evidence_bundle.exists, true);
  assert.equal(
    unpinned.native_evidence_bundle.sha256_current,
    "3098c727c6bfd57cbcd0b65946dee1740eaf349cb768b2534dcbaf629681e11b",
  );

  assert.equal(body.scope_note_present, true);
  assert.equal(body.native_interaction, "none");
  assert.equal(body.responsive_routes.length, 9);
  assert.ok(body.focused_tests.every((focused) => focused.present));

  // Historical source pins all drifted after the 2026-11-01 capture;
  // drift is registered, not claimed as a match.
  assert.deepEqual(
    body.source_files.map((item) => [item.path, item.pin]),
    [
      ["src/main.mjs", "drift"],
      ["src/styles.css", "drift"],
      ["test/ui.test.mjs", "drift"],
    ],
  );
});

function writeFixture(root, { nativePin }) {
  const sha = (body) => createHash("sha256").update(body).digest("hex");
  const shots = {
    native_window_screenshot:
      "research/evidence/native-ui-window-overview-20261101.png",
    prototype_screenshot:
      "research/evidence/prototype-native-overview-final-20261101.png",
  };
  const event34Shots = {
    native_observation_screenshot:
      "research/evidence/native-ui-observation-20261029.png",
    prototype_screenshot:
      "research/evidence/prototype-native-event34-prompt-20261101.png",
    punctuation_wrap_screenshot:
      "research/evidence/prototype-native-event34-punctuation-wrap-20261101.png",
  };
  const files = {
    "research/evidence/prototype-native-overview-visual-revision-20261101.md":
      "# fixture\n",
    "research/evidence/native-ui-observation-20261101.rea.json": "{}\n",
    "src/main.mjs": "// fixture\n",
    "src/styles.css": "/* fixture */\n",
    "test/ui.test.mjs":
      "test('overview reproduces the native leader and hunt actions, " +
      "including direct roster entry', () => {});\n" +
      "test('overview reproduces the observed block0 main-peak values " +
      "and native controls', () => {});\n" +
      "test('event34 renders a resumable relationship decision and " +
      "persists the partner callback', () => {});\n",
  };
  for (const rel of [...Object.values(shots), ...Object.values(event34Shots)]) {
    files[rel] = `fixture:${rel}\n`;
  }
  files["replica-unknowns.md"] = JSON.stringify({
    prototype_native_overview_visual_revision_20261101: {
      status: "PARTIAL_FULL_GAMEPLAY_AND_PIXEL_PARITY",
      report:
        "research/evidence/prototype-native-overview-visual-revision-20261101.md",
      native_window_screenshot: shots.native_window_screenshot,
      native_window_screenshot_sha256:
        nativePin ?? sha(files[shots.native_window_screenshot]),
      native_evidence_bundle:
        "research/evidence/native-ui-observation-20261101.rea.json",
      prototype_screenshot: shots.prototype_screenshot,
      prototype_screenshot_sha256: sha(files[shots.prototype_screenshot]),
      source_files: {
        "src/main.mjs": "0".repeat(64),
        "src/styles.css": "0".repeat(64),
        "test/ui.test.mjs": "0".repeat(64),
      },
      browser_page_errors: [],
      native_interaction: "none",
      scope_note: "Font rasterization remain unverified.",
      responsive_route_smoke: {
        routes: [
          "overview", "production", "disciples", "library", "settings",
          "exploration", "market", "battle", "chronicle",
        ],
        routes_checked: 9,
        overflow_routes: [],
        page_errors: [],
      },
      native_event34_prompt_visual_check: {
        native_observation_screenshot:
          event34Shots.native_observation_screenshot,
        native_screenshot_sha256:
          sha(files[event34Shots.native_observation_screenshot]),
        prototype_screenshot: event34Shots.prototype_screenshot,
        prototype_screenshot_sha256:
          sha(files[event34Shots.prototype_screenshot]),
        punctuation_wrap_screenshot:
          event34Shots.punctuation_wrap_screenshot,
        punctuation_wrap_screenshot_sha256:
          sha(files[event34Shots.punctuation_wrap_screenshot]),
      },
    },
  });
  for (const [rel, content] of Object.entries(files)) {
    const path = join(root, rel);
    mkdirSync(dirname(path), { recursive: true });
    writeFileSync(path, content);
  }
}

test("verifier fails when any overview screenshot pin breaks", () => {
  const dir = mkdtempSync(join(tmpdir(), "overview-visual-"));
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
        problem.includes("native_window_screenshot pin is drift"),
      ),
    );
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
