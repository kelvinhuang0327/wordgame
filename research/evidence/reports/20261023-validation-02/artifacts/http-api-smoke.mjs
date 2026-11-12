import assert from 'node:assert/strict';
import { mkdir, writeFile } from 'node:fs/promises';
import { spawn } from 'node:child_process';
import net from 'node:net';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const reportDir = path.dirname(fileURLToPath(import.meta.url));
const projectRoot = path.resolve(reportDir, '../../../../../');
const isolatedSaveDir = path.join(reportDir, 'isolated-native-save');
await mkdir(isolatedSaveDir, { recursive: true });

function allocatePort() {
  return new Promise((resolve, reject) => {
    const server = net.createServer();
    server.once('error', reject);
    server.listen(0, '127.0.0.1', () => {
      const { port } = server.address();
      server.close((error) => error ? reject(error) : resolve(port));
    });
  });
}

const port = await allocatePort();
const base = `http://127.0.0.1:${port}`;
const output = [];
let stdout = '';
let stderr = '';
const child = spawn(process.execPath, [path.join(projectRoot, 'scripts/serve_game.mjs')], {
  cwd: projectRoot,
  env: {
    ...process.env,
    PORT: String(port),
    NATIVE_SAVE_DIRECTORY: isolatedSaveDir,
    NATIVE_SAVE_PREFERENCES: '',
    NATIVE_SAVE_UUID: 'isolated-validation-fixture',
  },
  stdio: ['ignore', 'pipe', 'pipe'],
});
child.stdout.setEncoding('utf8').on('data', (chunk) => { stdout += chunk; });
child.stderr.setEncoding('utf8').on('data', (chunk) => { stderr += chunk; });

async function waitForServer() {
  for (let attempt = 0; attempt < 40; attempt += 1) {
    if (child.exitCode !== null) throw new Error(`server exited early (${child.exitCode}): ${stderr}`);
    try {
      const response = await fetch(`${base}/`);
      if (response.status === 200) return;
    } catch {}
    await new Promise((resolve) => setTimeout(resolve, 100));
  }
  throw new Error(`server did not become ready: ${stderr}`);
}

try {
  await waitForServer();

  let response = await fetch(`${base}/`);
  let body = await response.text();
  assert.equal(response.status, 200);
  assert.match(response.headers.get('content-type') ?? '', /text\/html/);
  assert.equal(response.headers.get('x-content-type-options'), 'nosniff');
  assert.match(body, /id="app"/);
  output.push('PASS GET /: playable HTML entry and nosniff header');

  response = await fetch(`${base}/src/main.mjs`);
  body = await response.text();
  assert.equal(response.status, 200);
  assert.match(response.headers.get('content-type') ?? '', /javascript/);
  assert.match(body, /function discipleDetail/);
  output.push('PASS GET /src/main.mjs: served UI module');

  response = await fetch(`${base}/src/game.mjs`, { method: 'HEAD' });
  assert.equal(response.status, 200);
  assert.equal(await response.text(), '');
  output.push('PASS HEAD /src/game.mjs: metadata response without body');

  response = await fetch(`${base}/public/assets/arrow-left.png`);
  const png = Buffer.from(await response.arrayBuffer());
  assert.equal(response.status, 200);
  assert.equal(response.headers.get('content-type'), 'image/png');
  assert.deepEqual(png.subarray(0, 8), Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]));
  output.push('PASS GET /public/assets/arrow-left.png: valid served PNG');

  response = await fetch(`${base}/missing-validation-route`);
  assert.equal(response.status, 404);
  output.push('PASS missing route: 404');

  response = await fetch(`${base}/..%2f..%2fetc%2fpasswd`);
  assert.equal(response.status, 403);
  output.push('PASS encoded traversal attempt: rejected with 403');

  response = await fetch(`${base}/`, { method: 'PUT' });
  assert.equal(response.status, 405);
  assert.match(response.headers.get('allow') ?? '', /GET/);
  output.push('PASS unsupported method: 405 with Allow header');

  response = await fetch(`${base}/api/native-save/import`, {
    method: 'POST',
    headers: { Origin: 'https://attacker.invalid', 'Content-Type': 'application/json' },
    body: '{}',
  });
  assert.equal(response.status, 403);
  output.push('PASS cross-origin native-save import: 403');

  response = await fetch(`${base}/api/native-save/summary`);
  const summary = await response.json();
  assert.equal(response.status, 503);
  assert.equal(summary.available, false);
  output.push('PASS isolated empty native-save summary: 503, no original save read');

  response = await fetch(`${base}/api/native-save/import`, {
    method: 'POST',
    headers: { Origin: base, 'Content-Type': 'application/json' },
    body: '{}',
  });
  const importFailure = await response.json();
  assert.equal(response.status, 503);
  assert.match(importFailure.message, /既有進度未變更/);
  output.push('PASS same-origin import with isolated empty data: failure preserves prior browser progress');
} finally {
  await writeFile(path.join(reportDir, 'isolated-server.stdout.log'), stdout);
  await writeFile(path.join(reportDir, 'isolated-server.stderr.log'), stderr);
  if (child.exitCode === null) {
    child.kill('SIGTERM');
    await new Promise((resolve) => child.once('exit', resolve));
  }
}

console.log(output.join('\n'));
console.log(`ASSERTIONS ${output.length}/${output.length}`);
