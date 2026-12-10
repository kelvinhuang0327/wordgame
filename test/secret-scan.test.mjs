import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const scanner = fileURLToPath(new URL("../scripts/scan_secrets.py", import.meta.url));

// Fake credential-shaped strings are assembled at runtime so this test
// file never contains a literal secret-shaped value.
const fakeGithubToken = "ghp_" + "A".repeat(36);
const fakeAssignment = 'api_key = "' + "b".repeat(24) + '"';

function runScanner(files) {
  const dir = mkdtempSync(join(tmpdir(), "secret-scan-"));
  try {
    for (const [name, content] of Object.entries(files)) {
      writeFileSync(join(dir, name), content);
    }
    try {
      const stdout = execFileSync(
        "python3",
        [scanner, "--root", dir, ...Object.keys(files)],
        { encoding: "utf8", timeout: 30_000 },
      );
      return { status: 0, stdout };
    } catch (err) {
      return { status: err.status, stdout: err.stdout ?? "" };
    }
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}

test("clean files produce no findings and exit 0", () => {
  const { status, stdout } = runScanner({ "ok.txt": "hello world\n" });
  assert.equal(status, 0);
  assert.match(stdout, /0 finding\(s\)/);
});

test("credential-shaped values are reported by path and type only", () => {
  const { status, stdout } = runScanner({
    "leak.txt": `token: ${fakeGithubToken}\n${fakeAssignment}\n`,
  });
  assert.equal(status, 1);
  assert.match(stdout, /leak\.txt:1: github-token/);
  assert.match(stdout, /leak\.txt:2: generic-credential-assignment/);
  // The matched content itself must never be echoed.
  assert.ok(!stdout.includes(fakeGithubToken));
  assert.ok(!stdout.includes("b".repeat(24)));
});

test("placeholders are not flagged", () => {
  const { status, stdout } = runScanner({
    "doc.txt": 'api_key = "example-placeholder-value"\n',
  });
  assert.equal(status, 0);
  assert.match(stdout, /0 finding\(s\)/);
});
