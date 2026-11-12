import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, rmSync, writeFileSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

import { encodeNativeSaveMapPair } from '../../../../scripts/native_save_format.mjs';

const reportRoot = path.dirname(fileURLToPath(import.meta.url));
const projectRoot = path.resolve(reportRoot, '../../../..');
const temporaryRoot = mkdtempSync(path.join(os.tmpdir(), 'native-save-directory-validation-'));
const uuid = 'ab12345678-90ab-cdef-1234-567890abcdef';

try {
  const directory = path.join(temporaryRoot, 'synthetic-documents');
  mkdirSync(directory, { recursive: true });
  const records = (rows) => JSON.stringify({ re: rows.map((row) => JSON.stringify(row)) });
  writeFileSync(path.join(directory, 'persons_n_value.sa'), records([
    { id: 101, _age: 21, name: 'SYNTHETIC_SECRET_NAME' },
  ]));
  writeFileSync(path.join(directory, 'deadpersons_n_value.sa'), records([
    { id: 202, _age: 80, name: 'SYNTHETIC_DEAD_NAME' },
  ]));
  writeFileSync(path.join(directory, 'persons_log.sa'), records([
    { re: [101, 2040, 7, 202] },
  ]));
  const pair = encodeNativeSaveMapPair(
    new Map([['year', 2040], ['money', 55]]),
    new Map([['year', 2040], ['money', 55]]),
    uuid,
  );
  writeFileSync(path.join(directory, 'ints_key.sa'), pair.keyPayload);
  writeFileSync(path.join(directory, 'ints_value.sa'), pair.valuePayload);

  const run = spawnSync(process.execPath, [path.join(projectRoot, 'scripts/analyze_native_save_directory.mjs')], {
    cwd: projectRoot,
    encoding: 'utf8',
    env: { ...process.env, NATIVE_SAVE_DIRECTORY: directory, NATIVE_SAVE_UUID: uuid },
    timeout: 10_000,
  });
  assert.equal(run.status, 0, run.stderr || run.stdout);
  const result = JSON.parse(run.stdout);
  assert.equal(result.status, 'PASS_READ_ONLY_NATIVE_SAVE_DIRECTORY');
  assert.equal(result.tables.persons_n_value.recordCount, 1);
  assert.equal(result.tables.persons_log.recordCount, 1);
  assert.equal(result.maps.ints.entryCount, 2);
  assert.equal(result.historyEventCodePositionProbe.occurrencesAtPayloadPositions['2']['7'], 1);
  assert.equal(result.historyPersonIdJoinProbe.index0MatchesLivePersonIds, 1);
  assert.equal(run.stdout.includes('SYNTHETIC_SECRET_NAME'), false);
  assert.equal(run.stdout.includes('SYNTHETIC_DEAD_NAME'), false);
  assert.equal(run.stdout.includes(uuid), false);
  process.stdout.write(JSON.stringify({
    status: 'PASS_SYNTHETIC_SAVE_DIRECTORY_INTEGRATION',
    assertions: 10,
    tables: Object.keys(result.tables).length,
    maps: Object.keys(result.maps).length,
    privacy: 'synthetic values and UUID are absent from analyzer output',
  }) + '\n');
} finally {
  rmSync(temporaryRoot, { recursive: true, force: true });
}
