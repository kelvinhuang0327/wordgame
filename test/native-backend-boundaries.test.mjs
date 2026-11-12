import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';

const evidence = JSON.parse(readFileSync(new URL('../research/evidence/native-backend-boundaries-analysis.json', import.meta.url), 'utf8'));

function sourceFiles(directory) {
  return readdirSync(directory, { withFileTypes: true }).flatMap((entry) => {
    const path = join(directory, entry.name);
    return entry.isDirectory() ? sourceFiles(path) : path.endsWith('.mjs') ? [path] : [];
  });
}

test('backend boundary evidence maps endpoint names without claiming server behavior', () => {
  assert.equal(evidence.status, 'PARTIAL_STATIC_BACKEND_BOUNDARY_MAPPED');
  assert.deepEqual(evidence.target, { bundle_id: 'com.hydrozoa.bac', version: '1.368', build: '4' });
  assert.equal(evidence.scope.network_requests_sent, 0);
  assert.equal(evidence.scope.external_behavior_status, 'NOT VERIFIED');
  assert.equal(evidence.php_route_references.length, 20);
  assert.deepEqual([...new Set(evidence.php_route_references.map(({ route }) => route))].sort(), [
    'buydrug.php', 'changepw.php', 'deleteaccount.php', 'geterr.php', 'getv1.php', 'mycheck_google.php',
    'mycheck_ios.php', 'mycheck_ios_v2.php', 'signin.php', 'signup.php', 'useitemv.php',
  ]);
  assert.deepEqual(evidence.failover_policy.excluded_routes, [
    'mycheck_google.php', 'mycheck_ios.php', 'mycheck_ios_v2.php',
  ]);
  assert.equal(evidence.unverified.length, 3);
});

test('request signing and backup behavior are tied to hash-pinned native instruction windows', () => {
  assert.equal(evidence.native_methods['root.canFailoverEndpoint'].raw_instruction_roundtrip, true);
  assert.equal(evidence.native_methods['root.tryUseBackupApi'].raw_instruction_roundtrip, true);
  assert.equal(evidence.native_methods['root.verifyServerResponse'].raw_instruction_roundtrip, true);
  assert.equal(evidence.native_methods['dns.TryUseBackupMyUrl'].raw_instruction_roundtrip, true);
  assert.equal(evidence.request_integrity.request_header.name, 'X-Hydrozoa-Request-Nonce');
  assert.deepEqual(evidence.request_integrity.response_headers.map(({ name }) => name), [
    'X-Hydrozoa-Response-Nonce', 'X-Hydrozoa-Response-Signature',
  ]);
  assert.match(evidence.request_integrity.primary_only, /requestWasPrimary is false/);
  assert.equal(evidence.coroutine_call_chains.getpost.includes('UnityWebRequest.SendWebRequest'), true);
  assert.equal(evidence.coroutine_call_chains.getpostnowait.includes('root.tryUseBackupApi'), true);
});

test('prototype source does not embed or call the original backend hosts', () => {
  const source = sourceFiles(new URL('../src/', import.meta.url).pathname)
    .map((path) => readFileSync(path, 'utf8')).join('\n');
  assert.doesNotMatch(source, /https?:\/\/(?:[^\s"'`/]+\.)*felisworks\.com\b/i,
    'the prototype must not embed a remote original-service URL');
  assert.doesNotMatch(source, /fetch\s*\(\s*['"`]\s*(?:https?:\/\/[^'"`]*|\/)?(?:mycheck_(?:ios|google)(?:_v2)?|useitemv|signup)\.php\b/i,
    'explanatory copy may name native routes, but code must not fetch them');
  assert.match(source, /fetch\('\/api\/native-save\//);
});
