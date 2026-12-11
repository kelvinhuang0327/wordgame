import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const verifier = fileURLToPath(
  new URL(
    "../scripts/verify_loadgame_face_restore_partial_evidence.py",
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

test("loadgame face-restore genuine PARTIAL evidence registry matches the repo", () => {
  const { status, body } = runVerifier(repoRoot);
  assert.equal(status, 0, JSON.stringify(body.problems));
  assert.equal(body.ok, true);
  assert.deepEqual(body.problems, []);
  assert.equal(body.key, "native_root_loadgame_face_restore_route");
  assert.deepEqual(body.partial_tokens, [
    "PARTIAL_MODEL_ON_HASH_PINNED_CALLSITE",
  ]);

  // Current hashes are locked here as the Phase 15 registration pins.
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
  assert.equal(body.pinned_addresses.length, 6);
  assert.equal(body.unresolved_present, true);
  assert.ok(body.focused_tests.every((focused) => focused.present));

  // source_hashes refer to the installed native app binary and
  // research-cache dumps, not this repo; registered, not checked.
  assert.equal(body.source_hashes.pin, "external_not_in_repo");
});

function writeFixture(root, { limitations }) {
  const route = {
    native_method: "root.loadgame() / <loadgame>d__46.MoveNext()",
    face_dictionary: "dns.personsface at static +0x40",
    dictionary_key: "current loaded person ID from person +0x28 at 0x00C07618",
    root_receiver: "dns.root0 at static +0x28",
    lookup: "Dictionary<Int32, Int32[]>.TryGetValue at 0x00C0762C",
    lookup_result_use:
      "The TryGetValue bool in X0 is not tested. The 0x00C07630 guard " +
      "checks X21 (dns.root0), then 0x00C07634 loads the out-vector, " +
      "0x00C07638 restores X0=X21, and 0x00C07640 calls savenewface.",
    call_condition:
      "savenewface is called when dns.root0 is non-null, regardless " +
      "of the TryGetValue bool result.",
    saveface_callsite: "0x00C07640",
    unresolved: "malformed vectors remain unresolved.",
  };
  const files = {
    "research/evidence/native-event81-113-prompt-analysis.json":
      JSON.stringify({
        status: "PASS_HASH_PINNED_EVENT81_EVENT113_PROMPTS",
        source_hashes: { unityframework: "0".repeat(64) },
        event81_generated_person_postprocessing: {
          native_face_save_queue: { loadgame_face_restore_route: route },
        },
      }),
    "scripts/analyze_native_event81_113_prompts.py": "# fixture\n",
    "test/native-save-import.test.mjs":
      "test('converts native people, roles, relations, equipment, " +
      "books, legacies and maps losslessly where mapped', () => {});\n" +
      "test('native person face import rejects missing, null, and " +
      "empty vectors before creating a partial game', () => {});\n",
  };
  files["replica-unknowns.md"] = JSON.stringify({
    native_root_loadgame_face_restore_route: {
      status: "PARTIAL_MODEL_ON_HASH_PINNED_CALLSITE",
      dictionary: "dns.personsface, static +0x40",
      key: "current loaded person ID at person +0x28",
      root_receiver: "dns.root0, static +0x28",
      callsite: "root_NestedType__loadgame_d__46.MoveNext 0x00C07640",
      prototype_behavior:
        "convertNativeSaveToGame joins valid face vectors and marks " +
        "live people nativeFaceSaveQueued.",
      limitations: limitations ?? [
        "The call passes the TryGetValue out-vector without a visible success-result branch; null/missing-key serialization is unresolved.",
        "Native queue flush/reload and original-app acceptance are unverified.",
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

test("verifier fails when the loadgame face-restore limitations disappear", () => {
  const dir = mkdtempSync(join(tmpdir(), "loadgame-face-restore-"));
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
