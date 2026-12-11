import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const verifier = fileURLToPath(
  new URL(
    "../scripts/verify_adday_existing_face_requeue_partial_evidence.py",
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

test("adday existing-face requeue genuine PARTIAL evidence registry matches the repo", () => {
  const { status, body } = runVerifier(repoRoot);
  assert.equal(status, 0, JSON.stringify(body.problems));
  assert.equal(body.ok, true);
  assert.deepEqual(body.problems, []);
  assert.equal(body.key, "native_person_adday_existing_face_requeue");
  assert.deepEqual(body.partial_tokens, [
    "PARTIAL_ARCHIVE_EQUIVALENT_MODEL",
  ]);

  // Current hashes are locked here as the Phase 17 registration pins.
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

  assert.equal(body.route_count, 4);
  assert.deepEqual(body.missing_addresses, []);
  assert.equal(body.pinned_routes.length, 4);
  assert.equal(body.unresolved_present, true);
  assert.ok(body.focused_tests.every((focused) => focused.present));

  // source_hashes refer to the installed native app binary and
  // research-cache dumps, not this repo; registered, not checked.
  assert.equal(body.source_hashes.pin, "external_not_in_repo");
});

function writeFixture(root, { limitations }) {
  const pinned = [
    ["0x00B14C60", "0x00B14C6C", "0x00B14C88", "0x00B14C9C"],
    ["0x00B159FC", "0x00B15A08", "0x00B15A24", "0x00B15A38"],
    ["0x00B160E4", "0x00B160F0", "0x00B1610C", "0x00B16120"],
    ["0x00B17D30", "0x00B17D3C", "0x00B17D58", "0x00B17D6C"],
  ];
  const routes = pinned.map(
    ([lookup, personId, tryGet, saveface]) => ({
      replica_helper: "convertNativeSaveToGame",
      native_method: "person.addday()",
      face_lookup_callsite: lookup,
      person_id_load_callsite: personId,
      try_get_value_callsite: tryGet,
      saveface_callsite: saveface,
      coverage:
        "Valid dns.personsface vectors are retained and queued; " +
        "when a live-person face lookup misses and root0 exists, " +
        "savenewface receives null, whose pinned JsonUtility.ToJson " +
        "result is the empty string. Import and archive projection " +
        "preserve that ordered queue entry; present malformed " +
        "vectors remain unresolved.",
    }),
  );
  const files = {
    "research/evidence/native-event81-113-prompt-analysis.json":
      JSON.stringify({
        status: "PASS_HASH_PINNED_EVENT81_EVENT113_PROMPTS",
        source_hashes: { unityframework: "0".repeat(64) },
        event81_generated_person_postprocessing: {
          native_face_save_queue: {
            existing_adday_face_requeue_routes: routes,
          },
        },
      }),
    "scripts/analyze_native_event81_113_prompts.py": "# fixture\n",
    "test/native-archive-view.test.mjs":
      "test('native archive projects only queued generated-person " +
      "faces into persons_face JSON-string rows', () => {});\n" +
      "test('native archive preserves a queued JsonUtility null " +
      "result as an empty JSON-string value', () => {});\n" +
      "test('native face save projection preserves explicit queue " +
      "order and repeated person IDs', () => {});\n",
  };
  files["replica-unknowns.md"] = JSON.stringify({
    native_person_adday_existing_face_requeue: {
      status: "PARTIAL_ARCHIVE_EQUIVALENT_MODEL",
      native_method: "person.adday()",
      face_dictionary: "dns.personsface at static +0x40",
      key: "existing person ID at person +0x28",
      call_sites: pinned.map((route) => route[3]),
      prototype_behavior:
        "Native import preserves each valid face vector and marks " +
        "it nativeFaceSaveQueued; native archive projection " +
        "deduplicates matching source persons_face rows.",
      limitations: limitations ?? [
        "The four callsites can enqueue null/missing TryGetValue out-vectors when their key is absent; this queue payload is not modeled.",
        "Queue order/multiplicity and flush/reload behavior are not modeled.",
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

test("verifier fails when the existing-face requeue limitations disappear", () => {
  const dir = mkdtempSync(join(tmpdir(), "adday-existing-face-requeue-"));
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
