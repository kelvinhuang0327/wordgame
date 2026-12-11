import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const verifier = fileURLToPath(
  new URL(
    "../scripts/verify_disstartgame_founder_face_partial_evidence.py",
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

test("disstartgame founder-face genuine PARTIAL evidence registry matches the repo", () => {
  const { status, body } = runVerifier(repoRoot);
  assert.equal(status, 0, JSON.stringify(body.problems));
  assert.equal(body.ok, true);
  assert.deepEqual(body.problems, []);
  assert.equal(body.key, "native_disstartgame_founder_face_route");
  assert.deepEqual(body.partial_tokens, [
    "PARTIAL_MODEL_ON_HASH_PINNED_CALLSITE",
  ]);

  // Current hashes are locked here as the Phase 16 registration pins.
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
  assert.equal(body.pinned_addresses.length, 2);
  assert.equal(body.unresolved_present, true);
  assert.ok(body.focused_tests.every((focused) => focused.present));

  // source_hashes refer to the installed native app binary and
  // research-cache dumps, not this repo; registered, not checked.
  assert.equal(body.source_hashes.pin, "external_not_in_repo");
});

function writeFixture(root, { limitations }) {
  const route = {
    native_method: "root.disstartgame()",
    face_dictionary: "dns.personsface at static +0x40",
    lookup_callsite: "0x00B610DC",
    saveface_callsite: "0x00B610E4",
    coverage:
      "The local fresh-start constructor retains a validated supplied " +
      "founder vector and marks it nativeFaceSaveQueued for archive " +
      "projection.",
    unresolved:
      "The exact source of the native initial founder vector and " +
      "missing lookup behavior remain partial.",
  };
  const files = {
    "research/evidence/native-event81-113-prompt-analysis.json":
      JSON.stringify({
        status: "PASS_HASH_PINNED_EVENT81_EVENT113_PROMPTS",
        source_hashes: { unityframework: "0".repeat(64) },
        event81_generated_person_postprocessing: {
          native_face_save_queue: { disstartgame_founder_face_route: route },
        },
      }),
    "scripts/analyze_native_event81_113_prompts.py": "# fixture\n",
    "test/game.test.mjs":
      "test('fresh startup queues the supplied founder face for " +
      "native persistence', () => {});\n",
  };
  files["replica-unknowns.md"] = JSON.stringify({
    native_disstartgame_founder_face_route: {
      status: "PARTIAL_MODEL_ON_HASH_PINNED_CALLSITE",
      native_method: "root.disstartgame()",
      face_dictionary: "dns.personsface at static +0x40",
      callsite: "0x00B610E4",
      prototype_behavior:
        "A validated founderAppearance supplied to createGame is " +
        "retained and marked nativeFaceSaveQueued for native archive " +
        "projection.",
      limitations: limitations ?? [
        "Native initial founder vector sourcing is not established by this constructor argument alone.",
        "Missing/null lookup queue behavior and native queue flush/reload acceptance remain unverified.",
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

test("verifier fails when the disstartgame founder-face limitations disappear", () => {
  const dir = mkdtempSync(join(tmpdir(), "disstartgame-founder-face-"));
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
