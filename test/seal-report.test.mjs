import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import {
  cpSync, mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync,
} from "node:fs";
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

// W7 negative drill: tampering after sealing must be intercepted, including
// tampering with the seal files themselves. Each case flips exactly one
// byte / one line so a pass cannot hide behind a size or count change.
function flipByte(path, offset = 0) {
  const bytes = readFileSync(path);
  bytes[offset] ^= 1;
  writeFileSync(path, bytes);
}

function editSums(dir, edit) {
  const path = join(dir, "SHA256SUMS.txt");
  writeFileSync(path, edit(readFileSync(path, "utf8")));
}

const drillCases = [
  {
    name: "one-byte flip in text payload (same length) is intercepted",
    files: { "report.md": "hello world\n" },
    mutate: (dir) => flipByte(join(dir, "report.md"), 4),
    match: /MISMATCH report\.md/,
  },
  {
    name: "one-byte flip in binary payload (same length) is intercepted",
    files: { "bin.dat": Buffer.from(Array.from({ length: 256 }, (_, i) => i)) },
    mutate: (dir) => flipByte(join(dir, "bin.dat"), 200),
    match: /MISMATCH bin\.dat/,
  },
  {
    name: "one-byte flip in MANIFEST.txt is intercepted",
    files: { "report.md": "hi\n" },
    mutate: (dir) => flipByte(join(dir, "MANIFEST.txt")),
    match: /MISMATCH MANIFEST\.txt/,
  },
  {
    name: "one hex digit flipped in SHA256SUMS.txt is intercepted",
    files: { "report.md": "hi\n" },
    mutate: (dir) => editSums(dir, (s) => (s[0] === "0" ? "1" : "0") + s.slice(1)),
    match: /MISMATCH /,
  },
  {
    name: "MANIFEST.txt line deleted from SHA256SUMS.txt is intercepted",
    files: { "report.md": "hi\n" },
    mutate: (dir) => editSums(dir, (s) => s.split("\n").filter((l) => !l.endsWith("MANIFEST.txt")).join("\n")),
    match: /UNLISTED MANIFEST\.txt/,
  },
  {
    name: "payload line deleted from SHA256SUMS.txt is intercepted",
    files: { "report.md": "hi\n" },
    mutate: (dir) => editSums(dir, (s) => s.split("\n").filter((l) => !l.endsWith("report.md")).join("\n")),
    match: /UNLISTED report\.md/,
  },
  {
    name: "duplicate SHA256SUMS.txt line is intercepted",
    files: { "report.md": "hi\n" },
    mutate: (dir) => editSums(dir, (s) => s + s.split("\n")[0] + "\n"),
    match: /DUPLICATE /,
  },
  {
    name: "malformed SHA256SUMS.txt line fails closed without a traceback",
    files: { "report.md": "hi\n" },
    mutate: (dir) => editSums(dir, () => "garbage-no-space\n"),
    match: /MALFORMED /,
  },
  {
    name: "path-traversal entry in SHA256SUMS.txt is intercepted",
    files: { "report.md": "hi\n" },
    mutate: (dir) => {
      const outside = join(dirname(dir), "outside-seal-drill.txt");
      writeFileSync(outside, "x\n");
      const digest = createHash("sha256").update("x\n").digest("hex");
      try {
        editSums(dir, (s) => s + `${digest}  ../outside-seal-drill.txt\n`);
      } finally {
        rmSync(outside, { force: true });
      }
    },
    match: /INVALID-PATH \.\.\/outside-seal-drill\.txt/,
  },
  {
    name: "absolute-path entry in SHA256SUMS.txt is intercepted",
    files: { "report.md": "hi\n" },
    mutate: (dir) => editSums(dir, (s) => s + `${"0".repeat(64)}  /etc/hostname\n`),
    match: /INVALID-PATH \/etc\/hostname/,
  },
  {
    name: "MANIFEST.txt listing edited to hide a payload file is intercepted",
    files: { "report.md": "hi\n", "extra.txt": "x\n" },
    mutate: (dir) => {
      // Attacker drops extra.txt from the manifest and fixes the manifest's
      // own hash in SHA256SUMS.txt; the listing must still disagree with disk.
      const manifest = join(dir, "MANIFEST.txt");
      writeFileSync(manifest, "report.md\n");
      const digest = createHash("sha256").update(readFileSync(manifest)).digest("hex");
      editSums(dir, (s) => s.replace(/^[0-9a-f]{64}(  MANIFEST\.txt)$/m, `${digest}$1`));
    },
    match: /MANIFEST-DRIFT /,
  },
  {
    name: "payload replaced by a symlink to identical content is intercepted",
    files: { "report.md": "hi\n" },
    mutate: (dir) => {
      const target = join(dirname(dir), "seal-drill-target.txt");
      writeFileSync(target, "hi\n");
      rmSync(join(dir, "report.md"));
      symlinkSync(target, join(dir, "report.md"));
    },
    match: /SYMLINK report\.md/,
  },
];

for (const c of drillCases) {
  test(`seal drill: ${c.name}`, () => {
    const dir = fixture(c.files);
    try {
      assert.equal(run(["seal", dir]).status, 0);
      c.mutate(dir);
      const { status, stdout } = run(["verify", dir]);
      assert.equal(status, 1, stdout);
      assert.match(stdout, c.match);
      assert.doesNotMatch(stdout, /Traceback/);
    } finally {
      rmSync(dir, { recursive: true, force: true });
      rmSync(join(dirname(dir), "seal-drill-target.txt"), { force: true });
    }
  });
}

test("seal drill: empty directory cannot be sealed or verified as a vacuous seal", () => {
  const dir = mkdtempSync(join(tmpdir(), "seal-report-"));
  try {
    assert.equal(run(["seal", dir]).status, 1);
    writeFileSync(join(dir, "SHA256SUMS.txt"), "");
    const { status, stdout } = run(["verify", dir]);
    assert.equal(status, 1, stdout);
    assert.match(stdout, /EMPTY /);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("seal drill: one-byte flip in a copy of the real validation-02 report is intercepted", () => {
  const real = fileURLToPath(new URL("../research/evidence/reports/20261023-validation-02", import.meta.url));
  const before = createHash("sha256").update(readFileSync(join(real, "report.md"))).digest("hex");
  const dir = mkdtempSync(join(tmpdir(), "seal-report-real-"));
  try {
    cpSync(real, dir, { recursive: true });
    assert.equal(run(["verify", dir]).status, 0);
    flipByte(join(dir, "report.md"), 10);
    const { status, stdout } = run(["verify", dir]);
    assert.equal(status, 1, stdout);
    assert.match(stdout, /MISMATCH report\.md/);
    assert.match(stdout, /23 ok, 1 mismatch, 0 missing, 0 unlisted/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
  // The drill worked on a copy: the sealed original is untouched (no reseal).
  const after = createHash("sha256").update(readFileSync(join(real, "report.md"))).digest("hex");
  assert.equal(after, before);
});

test("usage errors exit 2", () => {
  assert.equal(run([]).status, 2);
  assert.equal(run(["verify"]).status, 2);
  assert.equal(run(["seal", "/nonexistent-seal-dir"]).status, 2);
});
