import assert from 'node:assert/strict';

const base = 'http://localhost:4174';
const checks = [];
for (const [pathname, expectedStatus, expectedType] of [
  ['/', 200, 'text/html'],
  ['/src/main.mjs', 200, 'text/javascript'],
  ['/src/styles.css', 200, 'text/css'],
  ['/favicon.svg', 200, 'image/svg+xml'],
  ['/not-a-real-resource', 404, null],
]) {
  const response = await fetch(`${base}${pathname}`);
  const body = await response.arrayBuffer();
  assert.equal(response.status, expectedStatus, `${pathname} status`);
  if (expectedType) assert.ok(response.headers.get('content-type')?.includes(expectedType), `${pathname} content type`);
  checks.push({ path: pathname, status: response.status, contentType: response.headers.get('content-type'), bytes: body.byteLength });
}
process.stdout.write(`${JSON.stringify({ status: 'PASS_HTTP_API', base, checks, scope: 'local static serving only; native-save endpoints not accessed' }, null, 2)}\n`);
