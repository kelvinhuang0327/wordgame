import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const verifier = fileURLToPath(
  new URL(
    "../scripts/verify_adday_missing_face_partial_evidence.py",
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

test("adday missing-face genuine PARTIAL evidence registry matches the repo", () => {
  const { status, body } = runVerifier(repoRoot);
  assert.equal(status, 0, JSON.stringify(body.problems));
  assert.equal(body.ok, true);
  assert.deepEqual(body.problems, []);
  assert.equal(body.key, "native_person_adday_missing_face_route");
  assert.deepEqual(body.partial_tokens, [
    "PARTIAL_MODEL_ON_HASH_PINNED_PERSONSFACE_PARENT_GATES",
  ]);

  // Current hashes are locked here as the Phase 14 registration pins.
  const byField = Object.fromEntries(
    body.references.map((item) => [item.field, item]),
  );
  assert.deepEqual(Object.keys(byField).sort(), [
    "analysis_report",
    "analyzer",
  ]);
  assert.equal(byField.analysis_report.exists, true);
  assert.equal(
    byField.analysis_report.sha256_current,
    "d9d592aec870cb0a63822c72942312aad84c17b385ca3d21e5e752a012080f90",
  );
  assert.equal(byField.analyzer.exists, true);
  assert.equal(
    byField.analyzer.sha256_current,
    "07701731054853bf08f5552c2f73f453e221c5bd64b886a135e3eb72fa5f4f97",
  );

  // The entry's recorded pin predates the current report content;
  // the drift is registered here, not silently rewritten. If either
  // side changes, re-register deliberately.
  assert.equal(
    body.recorded_pin,
    "feb563d9761deb1d726922b7761248a592b0198fab72e71cac84794d30476696",
  );
  assert.equal(body.pin_matches_current, false);

  assert.deepEqual(body.missing_addresses, []);
  assert.equal(body.pinned_addresses.length, 9);
  assert.equal(body.unresolved_present, true);
  assert.ok(body.focused_tests.every((focused) => focused.present));

  // source_hashes refer to the installed native app binary and
  // research-cache dumps, not this repo; registered, not checked.
  assert.equal(body.source_hashes.pin, "external_not_in_repo");
});

function writeFixture(root, { limitations }) {
  const addresses = [
    "0x00B0D07C",
    "0x00B0D104",
    "0x00B0D13C",
    "0x00B0D1CC",
    "0x00B0D1F8",
    "0x00B0D214",
    "0x00B0D278",
    "0x00B0D2F0",
    "0x00B0D350",
  ];
  const files = {
    "research/evidence/native-event81-113-prompt-analysis.json":
      JSON.stringify({
        status: "PASS_HASH_PINNED_EVENT81_EVENT113_PROMPTS",
        source_hashes: { unityframework: "0".repeat(64) },
        pinned_instructions: addresses,
      }),
    "scripts/analyze_native_event81_113_prompts.py": "# fixture\n",
    "test/game.test.mjs":
      "test('native adday queues a missing disciple face using beanface " +
      "when both parent faces exist', () => {});\n" +
      "test('native adday uses raw randomface and queues it when a " +
      "parent face is absent', () => {});\n",
  };
  files["replica-unknowns.md"] = JSON.stringify({
    native_person_adday_missing_face_route: {
      status: "PARTIAL_MODEL_ON_HASH_PINNED_PERSONSFACE_PARENT_GATES",
      current_person_face_lookup: "probes dns.personsface at 0x00B0D07C",
      parent_face_lookup: "probe at 0x00B0D104 and 0x00B0D13C",
      beanface_path: "call beanface at 0x00B0D214, queue savenewface at 0x00B0D350",
      randomface_path: "calls dns.randomface at 0x00B0D2F0 without root.beauty",
      limitations: limitations ?? [
        "Malformed vectors present under a parent key are reported unresolved rather than replaying the native exception boundary.",
        "Missing/null-vector queue behavior in root.loadgame remains unresolved.",
        "Unity RNG stream parity and dns.saveface flush/reload acceptance remain unverified.",
      ],
      analysis_report:
        "research/evidence/native-event81-113-prompt-analysis.json",
      analysis_report_sha256: "f".repeat(64),
    },
  });
  for (const [rel, content] of Object.entries(files)) {
    const path = join(root, rel);
    mkdirSync(dirname(path), { recursive: true });
    writeFileSync(path, content);
  }
}

test("verifier fails when the missing-face limitations disappear", () => {
  const dir = mkdtempSync(join(tmpdir(), "adday-missing-face-"));
  try {
    writeFixture(dir, {});
    const okRun = runVerifier(dir);
    assert.equal(okRun.status, 0, JSON.stringify(okRun.body.problems));

    writeFixture(dir, { limitations: [] });
    const brokenRun = runVerifier(dir);
    assert.equal(brokenRun.status, 1);
    assert.equal(brokenRun.body.ok, false);
    assert.ok(
      brokenRun.body.problems.some((problem) =>
        problem.includes("limitations no longer state"),
      ),
    );
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
