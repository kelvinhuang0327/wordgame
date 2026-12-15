import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { globSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

// Every report that ships a SHA256SUMS.txt is sealed by seal_report.py. An edit,
// addition or removal inside a sealed report must come with a reseal, or the
// seal silently stops proving anything.

const root = fileURLToPath(new URL("..", import.meta.url));
const skipped = new Set(["node_modules", ".git", ".research-cache"]);
const reseal = "python3 -B research/evidence/reports/20261023-validation-01/seal_report.py";

const reports = globSync("**/SHA256SUMS*", {
  cwd: root,
  exclude: (path) => path.split(/[\\/]/).some((part) => skipped.has(part)),
}).map((path) => dirname(path)).sort();

test("sealed reports are discovered", () => {
  assert.ok(reports.length > 0);
});

for (const report of reports) {
  const dir = join(root, report);
  const onDisk = globSync("**/*", { cwd: dir, withFileTypes: true })
    .filter((entry) => entry.isFile())
    .map((entry) => join(entry.parentPath, entry.name).slice(dir.length + 1).split("\\").join("/"))
    .filter((path) => path !== "SHA256SUMS.txt")
    .sort();
  const sums = readFileSync(join(dir, "SHA256SUMS.txt"), "utf8").trimEnd().split("\n")
    .map((line) => line.match(/^([0-9a-f]{64}) {2}(.+)$/))
    .map((match, index) => {
      assert.ok(match, `${report}/SHA256SUMS.txt line ${index + 1} is not "<sha256>  <path>"`);
      return { digest: match[1], path: match[2] };
    });

  test(`${report}: SHA256SUMS.txt lists exactly the report's files`, () => {
    assert.deepEqual(sums.map((row) => row.path), onDisk, `reseal: ${reseal} ${report}`);
  });

  test(`${report}: every SHA256SUMS.txt hash matches`, () => {
    const stale = sums
      .filter((row) => onDisk.includes(row.path))
      .filter((row) => createHash("sha256").update(readFileSync(join(dir, row.path))).digest("hex") !== row.digest)
      .map((row) => row.path);
    assert.deepEqual(stale, [], `reseal: ${reseal} ${report}`);
  });

  test(`${report}: MANIFEST.txt lists every payload file`, () => {
    const lines = readFileSync(join(dir, "MANIFEST.txt"), "utf8").trimEnd().split("\n");
    const listed = lines[0].endsWith(":") ? lines.slice(1) : lines;
    assert.deepEqual(listed, onDisk.filter((path) => path !== "MANIFEST.txt"), `reseal: ${reseal} ${report}`);
  });
}
