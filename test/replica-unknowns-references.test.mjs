import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { test } from 'node:test';

// Every repo file that replica-unknowns.md cites must exist. One check for
// all entries, instead of a hand-written verifier per PARTIAL item.
// research/private/ and .research-cache/ are git-ignored local inputs.
const root = new URL('../', import.meta.url);
const pathToken = /^(?:research|scripts|src|test|docs)\/[^\s;:,()*|]+\.[A-Za-z0-9]+$/;

function* strings(value) {
  if (typeof value === 'string') yield value;
  else if (Array.isArray(value)) for (const item of value) yield* strings(item);
  else if (value && typeof value === 'object') for (const item of Object.values(value)) yield* strings(item);
}

// Retired duplicate paths whose citations resolve to their single source.
// research/evidence/replica-unknowns.md was a byte-for-byte copy of validation.json.
const aliases = new Map([
  ['research/evidence/replica-unknowns.md', 'research/evidence/validation.json'],
]);

const citedPaths = (entry) => {
  const paths = new Set();
  for (const text of strings(entry)) {
    for (const raw of text.split(/[\s,;()[\]|]+/)) {
      const token = raw.replace(/[`'"]/g, '').split('#')[0].replace(/\.+$/, '');
      if (pathToken.test(token) && !token.startsWith('research/private/')) paths.add(aliases.get(token) ?? token);
    }
  }
  return paths;
};

test('every file cited by replica-unknowns.md exists', () => {
  const unknowns = JSON.parse(readFileSync(new URL('replica-unknowns.md', root), 'utf8'));
  const entries = Object.entries(unknowns);
  const partial = entries.filter(([, entry]) => String(entry?.status ?? '').includes('PARTIAL'));
  assert.ok(entries.length > 100 && partial.length > 20, `unexpected registry size: ${entries.length} entries, ${partial.length} PARTIAL`);
  let cited = 0;
  const missing = [];
  for (const [key, entry] of entries) {
    for (const path of citedPaths(entry)) {
      cited += 1;
      if (!existsSync(new URL(path, root))) missing.push(`${key}: ${path}`);
    }
  }
  assert.ok(cited > 1000, `expected the whole registry to be scanned, found ${cited} citations`);
  assert.deepEqual(missing, []);
});

test('path extraction handles the registry citation forms', () => {
  const cases = [
    ['research/evidence/a.json', ['research/evidence/a.json']],
    ['src/game.mjs#getX', ['src/game.mjs']],
    ['scripts/a.py|test/b.test.mjs', ['scripts/a.py', 'test/b.test.mjs']],
    ['see `docs/x.md`.', ['docs/x.md']],
    ['node --test test/*.test.mjs', []],
    ['research/evidence.', []],
    ['research/private/runtime/home.png', []],
    ['.research-cache/cpp2il-isil/root.txt', []],
    ['tools/call', []],
    ['research/evidence/replica-unknowns.md', ['research/evidence/validation.json']],
    ['research/evidence/replica-unknowns.md research/evidence/validation.json', ['research/evidence/validation.json']],
  ];
  for (const [text, expected] of cases) assert.deepEqual([...citedPaths({ text })], expected, text);
});

test('each retired duplicate is gone and its single source exists', () => {
  for (const [retired, source] of aliases) {
    assert.equal(existsSync(new URL(retired, root)), false, `${retired} must not be re-added as a copy of ${source}`);
    assert.ok(existsSync(new URL(source, root)), `${source} is missing`);
  }
});
