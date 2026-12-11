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
    "../scripts/verify_equipment_soul_face_partial_evidence.py",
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

test("equipment soul-face genuine PARTIAL evidence registry matches the repo", () => {
  const { status, body } = runVerifier(repoRoot);
  assert.equal(status, 0, JSON.stringify(body.problems));
  assert.equal(body.ok, true);
  assert.deepEqual(body.problems, []);
  assert.equal(body.key, "native_equipment_soul_face_display");
  assert.deepEqual(body.partial_tokens, ["PARTIAL_VISUAL_PARITY"]);

  // The report pin matched at registration and is locked here so a
  // later report change forces re-registration. The installed-save
  // evidence had no recorded pin; its current hash is locked as the
  // Phase 9 registration pin.
  const byField = Object.fromEntries(
    body.evidence.map((item) => [item.field, item]),
  );
  assert.equal(byField.report.pin, "match");
  assert.equal(
    byField.report.sha256_current,
    "bf11361af5046284c61a65c80d1c5c1177ed56093047352bb6b38f9904b87564",
  );
  assert.equal(
    byField.current_installed_save_evidence.sha256_current,
    "df6d785235ec00dba348d80866744e3e54b9a1a4590e7c5a3f6b9bd53ccbf9fc",
  );

  assert.equal(body.raw_slices.length, 7);
  assert.ok(
    body.raw_slices.every((slice) => slice.length_ok && slice.nested_match),
  );
  assert.equal(body.known_limits_count, 4);
  // Historical in-repo source pins are reported, not claimed to
  // match: all four drifted after the 2026-10-29 analysis.
  assert.equal(body.source_pins.length, 4);
  assert.ok(body.source_pins.every((pin) => pin.pin === "drift"));
  assert.ok(body.focused_tests.every((focused) => focused.present));
});

function writeFixture(root, { reportPin }) {
  const reportRel = "research/evidence/native-equipment-soul-face-analysis.json";
  const saveRel =
    "research/evidence/native-save-equipment-faces-current-import-20261029.json";
  const sha = (body) => createHash("sha256").update(body).digest("hex");
  const slice = (start, length) => ({
    start: `0x${start.toString(16)}`,
    end_exclusive: `0x${(start + length).toString(16)}`,
    length,
    sha256: sha(`slice-${start}`),
  });
  const slices = {
    "dns.randomsoulface": slice(0x1000, 16),
    "person.addday.soul_face_branch": slice(0x2000, 16),
    "root.savenewequipface": slice(0x3000, 16),
    "Dictionary`2.set_Item": slice(0x4000, 16),
    "faceCamera.creatface.slot9_cloth_guard": slice(0x5000, 16),
    "faceCamera.creatface.base_cloth_assignment": slice(0x6000, 16),
    "faceCamera.creatface.slot9_sprite_guard": slice(0x7000, 16),
  };
  const reportBody = JSON.stringify({
    status: "PASS_HASH_PINNED_SOUL_FACE_GENERATION_AND_QUEUE",
    dns_randomsoulface: { raw_slice: slices["dns.randomsoulface"] },
    person_addday_completion: {
      raw_slice: slices["person.addday.soul_face_branch"],
    },
    native_save_queue: { raw_slice: slices["root.savenewequipface"] },
    runtime_face_dictionary: { raw_slice: slices["Dictionary`2.set_Item"] },
    equipment_detail_renderer_bridge: {
      native_renderer_slot9_guard: {
        raw_slice: slices["faceCamera.creatface.slot9_cloth_guard"],
      },
      native_renderer_slot9_sprite_guard: {
        separate_base_cloth_assignment_path:
          slices["faceCamera.creatface.base_cloth_assignment"],
        slot9_guard: slices["faceCamera.creatface.slot9_sprite_guard"],
      },
    },
    prototype: { status: "PARTIALLY_MODELED" },
    known_limits: ["fixture limit"],
    raw_slices: slices,
    sources: [],
  });
  const saveSummary = {
    status: "PASS_FIXTURE",
    evidence: saveRel,
    http_status: 200,
    people_imported: 1,
    people_rejected: 0,
    equipment_imported: 2,
    equipment_available: 3,
    equipment_face_rows: 4,
    equipment_face_vectors_imported: 5,
    equipment_face_vectors_renderable: true,
    equipment_face_duplicate_rows_collapsed: 6,
    equipment_face_conflicts: 0,
    equipment_face_orphans: 0,
    equipment_face_invalid_rows: 0,
    archive_records: 7,
    checked_at: "2026-10-29T00:00:00Z",
  };
  const saveBody = JSON.stringify({
    status: saveSummary.status,
    http_status: 200,
    checked_at: saveSummary.checked_at,
    people_imported: 1,
    equipment_imported: 2,
    equipment_available: 3,
    native_equipment_faces: {
      records_available: 4,
      unique_vectors_imported: 5,
      duplicate_rows_collapsed: 6,
      conflicting_ids_skipped: 0,
      orphan_rows_skipped: 0,
      invalid_rows_skipped: 0,
    },
    archive_record_count: 7,
    limitations: ["fixture limitation"],
  });
  const files = {
    [reportRel]: reportBody,
    [saveRel]: saveBody,
    "test/game.test.mjs":
      "test('dns.randomsoulface maps its selector code separately from " +
      "the category-indexed save queue', () => {});\n",
    "test/ui.test.mjs":
      "test('equipment library previews only a mapped native soul face " +
      "and closes the portrait dialog', () => {});\n",
    "replica-unknowns.md": JSON.stringify({
      native_equipment_soul_face_display: {
        status: "PASS_STATIC_BRIDGE_AND_PROTOTYPE_UI; PARTIAL_VISUAL_PARITY",
        report: reportRel,
        report_sha256: reportPin ?? sha(reportBody),
        remaining: "pixel parity remains unverified",
        current_installed_save: saveSummary,
      },
    }),
  };
  for (const [rel, content] of Object.entries(files)) {
    const path = join(root, rel);
    mkdirSync(dirname(path), { recursive: true });
    writeFileSync(path, content);
  }
}

test("verifier fails when the equipment soul-face report pin breaks", () => {
  const dir = mkdtempSync(join(tmpdir(), "equipment-soul-face-"));
  try {
    writeFixture(dir, {});
    const okRun = runVerifier(dir);
    assert.equal(okRun.status, 0, JSON.stringify(okRun.body.problems));

    writeFixture(dir, { reportPin: "f".repeat(64) });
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
