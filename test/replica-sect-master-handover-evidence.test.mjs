import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const verifier = fileURLToPath(
  new URL(
    "../scripts/verify_sect_master_handover_partial_evidence.py",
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

test("sect-master handover genuine PARTIAL evidence registry matches the repo", () => {
  const { status, body } = runVerifier(repoRoot);
  assert.equal(status, 0, JSON.stringify(body.problems));
  assert.equal(body.ok, true);
  assert.deepEqual(body.problems, []);
  assert.equal(body.key, "native_sect_master_handover");
  assert.deepEqual(body.partial_tokens, ["PARTIAL_STATIC_AND_PLAYABLE"]);

  // Referenced evidence/analyzer carry no pin in the entry; current
  // hashes are locked here as the Phase 13 registration pins.
  const byField = Object.fromEntries(
    body.references.map((item) => [item.field, item]),
  );
  assert.deepEqual(Object.keys(byField).sort(), ["analyzer", "evidence"]);
  assert.equal(byField.evidence.exists, true);
  assert.equal(
    byField.evidence.sha256_current,
    "f0a4c47f2e6a461e232f0150ccc6adb7a482e952fab47dfcdf059bd228b9c5f1",
  );
  assert.equal(byField.analyzer.exists, true);
  assert.equal(
    byField.analyzer.sha256_current,
    "9520169179cbe9881528233bfaf0b5d48744711c9f1d10c264136e89ab176253",
  );

  assert.equal(body.minimum_age, 15);
  assert.equal(body.maximum_rows, 30);
  assert.equal(body.cancel_sentinel, -1);
  assert.deepEqual(body.sect_payload_layout, [139, "selectedPersonId"]);
  assert.equal(body.downstream_dayevent_effects, "unresolved");
  assert.equal(body.unresolved_present, true);
  assert.ok(body.focused_tests.every((focused) => focused.present));

  // source_hashes refer to the installed native app binary and
  // research-cache dumps, not this repo; registered, not checked.
  assert.equal(body.source_hashes.pin, "external_not_in_repo");
});

function writeFixture(root, { unresolved }) {
  const files = {
    "research/evidence/native-sect-master-handover-analysis.json":
      JSON.stringify({
        analysis: "native-sect-master-handover",
        source_hashes: { UnityFramework: "0".repeat(64) },
        native_picker: { minimum_age: 15, row_limit: { maximum_rows: 30 } },
        handover: { cancel_sentinel: -1 },
        history: {
          sect_payload_layout: [139, "selectedPersonId"],
          downstream_dayevent_effects: "unresolved",
        },
        limitations: [
          "The dictionary's static-field declaring type/identity and " +
            "runtime enumeration order, row text/layout, and original " +
            "picker visual behavior remain partially mapped.",
          "root.dayevent follow-up effects remain unresolved.",
          "Controlled interaction with the installed original app was " +
            "unavailable during this increment.",
        ],
      }),
    "scripts/analyze_native_sect_master_handover.py": "# fixture\n",
    "test/native-sect-master-handover.test.mjs":
      "test('hash-pinned sect-master analysis records native writes and " +
      "unresolved boundaries', () => {});\n",
  };
  files["replica-unknowns.md"] = JSON.stringify({
    native_sect_master_handover: {
      status: "PARTIAL_STATIC_AND_PLAYABLE",
      verified: "age >=15 and the 30-row cap are mapped.",
      unresolved: unresolved ?? [
        "declaring type/identity of the static dictionary slot at +0x30",
        "native Dictionary enumeration order versus local disciples order",
        "native row text/layout and controlled original-app interaction",
        "root.dayevent follow-up effects and year-cache refresh timing",
      ],
      evidence:
        "research/evidence/native-sect-master-handover-analysis.json",
    },
  });
  for (const [rel, content] of Object.entries(files)) {
    const path = join(root, rel);
    mkdirSync(dirname(path), { recursive: true });
    writeFileSync(path, content);
  }
}

test("verifier fails when the sect-master unresolved boundary disappears", () => {
  const dir = mkdtempSync(join(tmpdir(), "sect-master-handover-"));
  try {
    writeFixture(dir, {});
    const okRun = runVerifier(dir);
    assert.equal(okRun.status, 0, JSON.stringify(okRun.body.problems));

    writeFixture(dir, { unresolved: [] });
    const brokenRun = runVerifier(dir);
    assert.equal(brokenRun.status, 1);
    assert.equal(brokenRun.body.ok, false);
    assert.ok(
      brokenRun.body.problems.some((problem) =>
        problem.includes("unresolved no longer states"),
      ),
    );
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
