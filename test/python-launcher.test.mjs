import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { chmodSync, copyFileSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const repoRoot = fileURLToPath(new URL("..", import.meta.url));
const launcher = join(repoRoot, "scripts", "py");

test("npm scripts and shell scripts launch Python through scripts/py", () => {
  const pkg = JSON.parse(readFileSync(join(repoRoot, "package.json"), "utf8"));
  const offenders = Object.entries(pkg.scripts)
    .filter(([, cmd]) => cmd.includes(".venv/bin/python"))
    .map(([name]) => `package.json:${name}`);
  for (const file of readdirSync(join(repoRoot, "scripts")).filter((f) => f.endsWith(".sh"))) {
    if (readFileSync(join(repoRoot, "scripts", file), "utf8").includes(".venv/bin/python")) {
      offenders.push(`scripts/${file}`);
    }
  }
  assert.deepEqual(offenders, []);
});

test("scripts/py prefers the project venv and falls back to python3", () => {
  const root = mkdtempSync(join(tmpdir(), "py-launcher-"));
  try {
    mkdirSync(join(root, "scripts"));
    copyFileSync(launcher, join(root, "scripts", "py"));
    chmodSync(join(root, "scripts", "py"), 0o755);

    const fallback = spawnSync(join(root, "scripts", "py"), ["-c", "print('system')"], { encoding: "utf8" });
    assert.equal(fallback.status, 0, fallback.stderr);
    assert.equal(fallback.stdout.trim(), "system");

    mkdirSync(join(root, ".venv", "bin"), { recursive: true });
    writeFileSync(join(root, ".venv", "bin", "python"), "#!/bin/sh\necho venv \"$@\"\n");
    chmodSync(join(root, ".venv", "bin", "python"), 0o755);
    const venv = spawnSync(join(root, "scripts", "py"), ["-B", "x.py"], { encoding: "utf8" });
    assert.equal(venv.status, 0, venv.stderr);
    assert.equal(venv.stdout.trim(), "venv -B x.py");
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});
