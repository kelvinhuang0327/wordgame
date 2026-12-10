import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const classifier = fileURLToPath(
  new URL("../scripts/classify_replica_partials.py", import.meta.url),
);
const evidenceFile = fileURLToPath(
  new URL("../replica-unknowns.md", import.meta.url),
);

function runClassifier(path) {
  const stdout = execFileSync("python3", [classifier, "--json", path], {
    encoding: "utf8",
    timeout: 30_000,
  });
  return JSON.parse(stdout);
}

test("replica-unknowns PARTIAL items classify into the documented counts", () => {
  const result = runClassifier(evidenceFile);
  assert.equal(result.total, 43);
  assert.deepEqual(result.counts, {
    aggregate_snapshot: 4,
    row_partial_only: 15,
    genuine_partial: 24,
  });
  // Every referenced evidence report must still exist in the repo.
  for (const item of result.items) {
    if (item.report) {
      assert.equal(item.report_exists, true, `${item.key}: ${item.report}`);
    }
  }
});

test("classifier distinguishes row-only partials from genuine partials", () => {
  const dir = mkdtempSync(join(tmpdir(), "partials-"));
  try {
    const fixture = join(dir, "evidence.json");
    writeFileSync(
      fixture,
      JSON.stringify({
        latest_evidence_increment: { status: "PASS_X; ROW15_REMAINS_PARTIAL" },
        row_only: { status: "PASS_X; ROW13_ROW15_REMAIN_PARTIAL" },
        genuine: { status: "PASS_X; PARTIAL_VISUAL_PARITY" },
        done: { status: "PASS_X" },
      }),
    );
    const result = runClassifier(fixture);
    assert.equal(result.total, 3);
    const byKey = Object.fromEntries(
      result.items.map((item) => [item.key, item.category]),
    );
    assert.deepEqual(byKey, {
      latest_evidence_increment: "aggregate_snapshot",
      row_only: "row_partial_only",
      genuine: "genuine_partial",
    });
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
