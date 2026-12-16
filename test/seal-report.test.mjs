import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const tool = fileURLToPath(new URL("../scripts/seal_report.py", import.meta.url));

function run(args) {
  try {
    const stdout = execFileSync("python3", ["-B", tool, ...args], {
      encoding: "utf8",
      timeout: 30_000,
    });
    return { status: 0, stdout };
  } catch (err) {
    return { status: err.status, stdout: err.stdout ?? "" };
  }
}

function fixture(files) {
  const dir = mkdtempSync(join(tmpdir(), "seal-report-"));
  for (const [name, content] of Object.entries(files)) {
    mkdirSync(dirname(join(dir, name)), { recursive: true });
    writeFileSync(join(dir, name), content);
  }
  return dir;
}

// Table-driven: each case builds a report dir, optionally mutates it after
// sealing, then checks verify's exit code and output.
const cases = [
  {
    name: "sealed then verified clean",
    files: { "report.md": "hi\n", "artifacts/a.log": "log\n" },
    mutate: null,
    status: 0,
    match: /3 ok, 0 mismatch, 0 missing, 0 unlisted/,
  },
  {
    name: "payload drift after sealing is a mismatch",
    files: { "report.md": "hi\n" },
    mutate: (dir) => writeFileSync(join(dir, "report.md"), "changed\n"),
    status: 1,
    match: /MISMATCH report\.md/,
  },
  {
    name: "payload deleted after sealing is missing",
    files: { "report.md": "hi\n", "gone.txt": "x\n" },
    mutate: (dir) => rmSync(join(dir, "gone.txt")),
    status: 1,
    match: /MISSING gone\.txt/,
  },
  {
    name: "payload added after sealing is unlisted",
    files: { "report.md": "hi\n" },
    mutate: (dir) => writeFileSync(join(dir, "extra.txt"), "x\n"),
    status: 1,
    match: /UNLISTED extra\.txt/,
  },
  {
    name: "reseal after explained drift verifies clean again",
    files: { "report.md": "hi\n" },
    mutate: (dir) => {
      writeFileSync(join(dir, "report.md"), "changed\n");
      assert.equal(run(["seal", dir]).status, 0);
    },
    status: 0,
    match: /0 mismatch/,
  },
];

for (const c of cases) {
  test(c.name, () => {
    const dir = fixture(c.files);
    try {
      assert.equal(run(["seal", dir]).status, 0);
      c.mutate?.(dir);
      const { status, stdout } = run(["verify", dir]);
      assert.equal(status, c.status, stdout);
      assert.match(stdout, c.match);
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });
}

test("unsealed directory fails verify and coverage counts it", () => {
  const dir = fixture({ "sealed/report.md": "hi\n", "plain/report.md": "hi\n", "loose.md": "hi\n" });
  try {
    assert.equal(run(["seal", join(dir, "sealed")]).status, 0);
    const unsealed = run(["verify", join(dir, "plain")]);
    assert.equal(unsealed.status, 1);
    assert.match(unsealed.stdout, /unsealed/);
    const cov = run(["coverage", dir]);
    assert.equal(cov.status, 1);
    assert.match(cov.stdout, /report entries: 3 \(2 directories, 1 files\)/);
    assert.match(cov.stdout, /sealed directories: 1\/2/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("usage errors exit 2", () => {
  assert.equal(run([]).status, 2);
  assert.equal(run(["verify"]).status, 2);
  assert.equal(run(["seal", "/nonexistent-seal-dir"]).status, 2);
});
