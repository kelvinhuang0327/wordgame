import assert from "node:assert/strict";
import { globSync, readFileSync } from "node:fs";
import test from "node:test";
import { fileURLToPath } from "node:url";

// `npm test` runs `node --test <globs>`. A test file the globs miss (a
// subfolder of test/, a .test.js, a test next to its module) never runs and
// CI stays green, so every committed test file must be matched.

const root = fileURLToPath(new URL("..", import.meta.url));
const testScript = JSON.parse(readFileSync(new URL("../package.json", import.meta.url), "utf8")).scripts.test;
const skipped = new Set(["node_modules", ".git", ".research-cache"]);

const scriptGlobs = testScript.split(/\s+/).filter((token) => !token.startsWith("-") && /[*?]|\.test\./.test(token));
const collected = new Set(scriptGlobs.flatMap((pattern) => globSync(pattern, { cwd: root })));

for (const naming of ["**/*.test.{js,mjs,cjs,ts,mts,cts}", "**/*.spec.{js,mjs,cjs,ts,mts,cts}", "**/test_*.py"]) {
  test(`every ${naming} file is run by npm test`, () => {
    const committed = globSync(naming, {
      cwd: root,
      exclude: (path) => path.split(/[\\/]/).some((part) => skipped.has(part)),
    });
    assert.deepEqual(committed.filter((file) => !collected.has(file)).sort(), []);
  });
}

test("npm test collects the existing test files", () => {
  assert.ok(collected.size > 0);
});
