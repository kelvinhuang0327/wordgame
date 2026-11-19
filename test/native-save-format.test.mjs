import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { createCipheriv, createHash } from 'node:crypto';
import { once } from 'node:events';
import { mkdir, mkdtemp, readFile, readdir, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { inflateRawSync } from 'node:zlib';
import test from 'node:test';

import {
  decodeNativeSaveMapPair,
  decryptNativeSavePayload,
  decodeNativeSaveDirectory,
  decodeNativeSaveTable,
  encodeNativeSaveMapPair,
  encodeNativeSaveTable,
  encodeNativeSaveDirectory,
  encryptNativeSavePayload,
  summarizeNativeSaveJson,
} from '../scripts/native_save_format.mjs';
import { createNativeSaveExport, zipNativeSaveFiles } from '../scripts/native_save_export.mjs';
import { setGameSpeed } from '../src/game.mjs';
import { projectNativeDeadPersonArchive } from '../src/native-archive-view.mjs';
import { NATIVE_INT64_MAX, parseLosslessJson, stringifyLosslessJson } from '../src/native-int64.mjs';
import { beautifyNativePersonAppearance, generateNativePersonAppearance } from '../src/native-person-appearance.mjs';

const APP_UUID = 'ab12345678-90ab-cdef-1234-567890abcdef';
const DES_KEY = Buffer.from(APP_UUID.slice(2, 10), 'ascii');
const TRIPLE_DES_KEY = Buffer.concat([DES_KEY, DES_KEY, DES_KEY]);

function encryptFixture(text) {
  const cipher = createCipheriv('des-ede3-cbc', TRIPLE_DES_KEY, DES_KEY);
  return Buffer.concat([cipher.update(text, 'utf8'), cipher.final()]).toString('base64');
}

function readZipEntries(zip) {
  const entries = new Map();
  let offset = 0;
  while (zip.readUInt32LE(offset) === 0x04034b50) {
    const compressedLength = zip.readUInt32LE(offset + 18);
    const filenameLength = zip.readUInt16LE(offset + 26);
    const extraLength = zip.readUInt16LE(offset + 28);
    const nameStart = offset + 30;
    const filename = zip.toString('utf8', nameStart, nameStart + filenameLength);
    const dataStart = nameStart + filenameLength + extraLength;
    const compressed = zip.subarray(dataStart, dataStart + compressedLength);
    entries.set(filename, inflateRawSync(compressed).toString('utf8'));
    offset = dataStart + compressedLength;
  }
  assert.equal(zip.readUInt32LE(offset), 0x02014b50);
  assert.equal(zip.readUInt32LE(zip.length - 22), 0x06054b50);
  return entries;
}

test('decodes the native Base64 DES-CBC UTF-8 payload using the UUID slice as key and IV', () => {
  const expected = '{"re":["alpha","beta"]}';
  assert.equal(decryptNativeSavePayload(encryptFixture(expected), APP_UUID), expected);
});

test('encodes native DES-CBC payloads to an independent OpenSSL vector', () => {
  const plaintext = '{"re":["time","money"]}';
  const expectedCiphertext = '0un825Lv//Eyv0FGbHM4B6M0IrOxGXkX';
  assert.equal(encryptNativeSavePayload(plaintext, APP_UUID), expectedCiphertext);
  assert.equal(decryptNativeSavePayload(expectedCiphertext, APP_UUID), plaintext);
});

test('encodes encrypted native key/value files in key order and decodes the pair', () => {
  const encoded = encodeNativeSaveMapPair(
    new Map([['time', 18], ['money', 2]]),
    new Map([['money', 2], ['time', 18]]),
    APP_UUID,
  );
  assert.deepEqual(encoded, {
    keyPayload: '0un825Lv//Eyv0FGbHM4B6M0IrOxGXkX',
    valuePayload: 'QZEaTBgvIa28MUWpRuCT/A==',
  });
  assert.deepEqual([...decodeNativeSaveMapPair(encoded.keyPayload, encoded.valuePayload, APP_UUID)], [
    ['time', 18],
    ['money', 2],
  ]);
});

test('aligns native key and value envelopes by their shared list index', () => {
  const keys = encryptFixture('{"re":["time","money","sect"]}');
  const values = encryptFixture('{"re":[12,45.5,"Cloud Hall"]}');

  assert.deepEqual([...decodeNativeSaveMapPair(keys, values, APP_UUID)], [
    ['time', 12],
    ['money', 45.5],
    ['sect', 'Cloud Hall'],
  ]);
});

test('keeps signed Int64 map values exact across native directory decode and encode', () => {
  const keys = encryptFixture('{"re":["time","writer","minimum","maximum"]}');
  const values = encryptFixture('{"re":[9007199254740993,-9223372036854775808,-9223372036854775808,9223372036854775807]}');
  const sfKeys = encryptFixture('{"re":["longSetting"]}');
  const sfValues = encryptFixture('{"re":[9007199254740993]}');
  const decoded = decodeNativeSaveDirectory({
    'ints_key.sa': keys, 'ints_value.sa': values,
    'sf_key.sa': sfKeys, 'sf_value.sa': sfValues,
  }, APP_UUID);
  assert.deepEqual([...decoded.maps.ints], [
    ['time', 9007199254740993n],
    ['writer', -9223372036854775808n],
    ['minimum', -9223372036854775808n],
    ['maximum', 9223372036854775807n],
  ]);
  assert.deepEqual([...decoded.maps.sf], [['longSetting', 9007199254740993n]]);

  const files = encodeNativeSaveDirectory(decoded, APP_UUID);
  const plaintext = decryptNativeSavePayload(files.get('ints_value.sa'), APP_UUID);
  assert.equal(plaintext, '{"re":[9007199254740993,-9223372036854775808,-9223372036854775808,9223372036854775807]}');
  assert.equal(decryptNativeSavePayload(files.get('sf_value.sa'), APP_UUID), '{"re":[9007199254740993]}');
  const redecoded = decodeNativeSaveDirectory(files, APP_UUID);
  assert.deepEqual([...redecoded.maps.ints], [...decoded.maps.ints]);
  assert.deepEqual([...redecoded.maps.sf], [...decoded.maps.sf]);
});

test('rejects malformed native payloads and mismatched key/value arrays', () => {
  assert.throws(() => decryptNativeSavePayload('not base64!', APP_UUID), /canonical Base64/);
  assert.throws(() => decryptNativeSavePayload('AA==', APP_UUID), /eight-byte blocks/);
  assert.throws(() => encryptNativeSavePayload({}, APP_UUID), /plaintext must be a string/);

  const keys = encryptFixture('{"re":["time","money"]}');
  const values = encryptFixture('{"re":[1]}');
  assert.throws(() => decodeNativeSaveMapPair(keys, values, APP_UUID), /same number of entries/);
  assert.throws(() => encodeNativeSaveMapPair(new Map([['time', 1]]), new Map([['money', 1]]), APP_UUID), /same unique keys/);
  assert.throws(() => encodeNativeSaveMapPair(new Map([['time', Number.NaN]]), new Map([['time', 1]]), APP_UUID), /cannot be represented exactly/);
});

test('summarizes plaintext record envelopes without returning record values', () => {
  const summary = summarizeNativeSaveJson('{"re":[{"id":1,"name":"private"},{"id":2,"atk":7}]}');
  assert.deepEqual(summary, { entryCount: 2, recordFieldNames: ['atk', 'id', 'name'] });
  assert.equal(Object.hasOwn(summary, 'records'), false);
});

test('decodes native tables stored as bare comma-separated JSON string records', () => {
  const table = decodeNativeSaveTable('"{\\"id\\":7,\\"name\\":\\"private\\"}","{\\"id\\":8,\\"atk\\":12}",', 'people.sa');
  assert.equal(table.format, 'bare-json-sequence');
  assert.deepEqual(table.recordEncodings, ['json-string', 'json-string']);
  assert.deepEqual(table.records, [
    { id: 7, name: 'private' },
    { id: 8, atk: 12 },
  ]);
  assert.equal(encodeNativeSaveTable(table), '"{\\"id\\":7,\\"name\\":\\"private\\"}","{\\"id\\":8,\\"atk\\":12}",');
});

test('preserves envelope, array, single-value, and mixed record representations during table round-trip', () => {
  const serializedRecord = JSON.stringify({ id: 3 });
  const cases = [
    [JSON.stringify({ re: [serializedRecord, { id: 4 }] }), 're-envelope'],
    [JSON.stringify([serializedRecord, { id: 4 }]), 'json-array'],
    [JSON.stringify(serializedRecord), 'single-json-value'],
  ];
  for (const [source, expectedFormat] of cases) {
    const decoded = decodeNativeSaveTable(source);
    assert.equal(decoded.format, expectedFormat);
    const redecoded = decodeNativeSaveTable(encodeNativeSaveTable(decoded));
    assert.deepEqual(redecoded.records, decoded.records);
    assert.deepEqual(redecoded.recordEncodings, decoded.recordEncodings);
  }
  assert.equal(encodeNativeSaveTable({ format: 'bare-json-sequence', records: [] }), '');
  assert.deepEqual(decodeNativeSaveTable('').records, []);
});

test('decodes plaintext envelopes and encrypted maps from a read-only directory snapshot', () => {
  const mapKeys = encryptFixture('{"re":["time","speed"]}');
  const mapValues = encryptFixture('{"re":[18,2]}');
  const snapshot = decodeNativeSaveDirectory({
    'livepersons_n_value.sa': '{"re":["{\\"id\\":3,\\"_age\\":20}"]}',
    'flags_key.sa': mapKeys,
    'flags_value.sa': mapValues,
    'livepersons_n_value_backup.sa': 'intentionally ignored',
  }, APP_UUID);

  assert.deepEqual(snapshot.tables['livepersons_n_value'], {
    format: 're-envelope',
    records: [{ id: 3, _age: 20 }],
    recordEncodings: ['json-string'],
  });
  assert.deepEqual([...snapshot.maps.flags], [['time', 18], ['speed', 2]]);
  assert.equal(Object.hasOwn(snapshot.tables, 'livepersons_n_value_backup'), false);
});

test('rebuilds a complete decoded native directory without writing files or changing table/map meaning', () => {
  const source = decodeNativeSaveDirectory({
    'livepersons_n_value.sa': JSON.stringify({ re: [JSON.stringify({ id: 3, _age: 20 })] }),
    'persons_log.sa': `${JSON.stringify(JSON.stringify({ re: [3, 1, 97, 1] }))},`,
    'onstars.sa': '[1,2,3]',
    'flags_key.sa': encryptFixture('{"re":["live","enabled"]}'),
    'flags_value.sa': encryptFixture('{"re":["live",true]}'),
  }, APP_UUID);
  const encoded = encodeNativeSaveDirectory(source, APP_UUID);
  assert.deepEqual([...encoded.keys()], [
    'livepersons_n_value.sa', 'persons_log.sa', 'onstars.sa', 'flags_key.sa', 'flags_value.sa',
  ]);
  const roundTrip = decodeNativeSaveDirectory(encoded, APP_UUID);
  assert.deepEqual(roundTrip.tables, source.tables);
  assert.deepEqual([...roundTrip.maps.flags], [...source.maps.flags]);
});

test('packages projected native tables and encrypted maps into a ZIP of .sa files', () => {
  const sourceTables = {
    livepersons_n_value: decodeNativeSaveTable(JSON.stringify({ re: [JSON.stringify({ id: 4, _atk: 10 })] })),
    persons_log: decodeNativeSaveTable(`${JSON.stringify(JSON.stringify({ re: [4, 1, 91] }))},`),
  };
  sourceTables.livepersons_n_value.records[0]._atk = 12;
  const exported = createNativeSaveExport({
    tables: sourceTables,
    maps: { flags: { 'portrait-color': 3 }, sf: { gamespeed: 2, gd11: 5 } },
  }, APP_UUID, {
    tableNames: ['livepersons_n_value', 'persons_log'],
    mapNames: ['flags', 'sf'],
  });

  assert.deepEqual(exported.filenames, [
    'livepersons_n_value.sa', 'persons_log.sa', 'flags_key.sa', 'flags_value.sa', 'sf_key.sa', 'sf_value.sa',
  ]);
  const encodedFiles = readZipEntries(exported.bytes);
  const roundTrip = decodeNativeSaveDirectory(encodedFiles, APP_UUID);
  assert.deepEqual(roundTrip.tables.livepersons_n_value.records, [{ id: 4, _atk: 12 }]);
  assert.deepEqual(roundTrip.tables.persons_log.records, [{ re: [4, 1, 91] }]);
  assert.deepEqual([...roundTrip.maps.flags], [['portrait-color', 3]]);
  assert.deepEqual([...roundTrip.maps.sf], [['gamespeed', 2], ['gd11', 5]]);
});

test('rejects changed source table or map sets and unsafe ZIP entry names', () => {
  assert.throws(() => createNativeSaveExport({
    tables: { changed: { format: 'json-array', records: [] } }, maps: {},
  }, APP_UUID, { tableNames: ['source'], mapNames: [] }), /tables do not match/);
  assert.throws(() => zipNativeSaveFiles(new Map([['../ints_key.sa', '{}']])), /safe \.sa filenames/);
});

test('rejects lossy table values, mismatched encoding metadata, and unsupported directory entries', () => {
  assert.throws(() => encodeNativeSaveTable({ format: 'json-array', records: [Number.NaN] }), /finite/);
  assert.throws(() => encodeNativeSaveTable({ format: 'bare-json-sequence', records: [{}], recordEncodings: [] }), /does not match/);
  assert.throws(() => encodeNativeSaveDirectory({ tables: {}, maps: { secret: new Map() } }, APP_UUID), /Unsupported native encrypted map/);
});

test('rejects an incomplete encrypted map pair and malformed plaintext table', () => {
  assert.throws(() => decodeNativeSaveDirectory({ 'ints_key.sa': encryptFixture('{"re":[]}') }, APP_UUID), /pair is incomplete/);
  assert.throws(() => decodeNativeSaveTable('{"re":[}', 'broken.sa'), /not a JSON value/);
});

function saveRoundTripFixture() {
  const person = {
    id: 0, namel: '測試', namef: '', _level_l: 0, _level_s: 0, _linggen: 2, _job: 1, _sex: 3,
    _atk: 9, atkmax: 12, _exp: 4, _feel: 1, _age: 25, _agecount: 40, _agedrug: 0, _dan: 1,
    _fami: -1, _eventtime: 0, eventnum: 0, _live: true, type1: 2,
    _effect0: Array(11).fill(0), _effect1: Array(11).fill(0), _effect2: Array(11).fill(0),
    equip: [-1, -1, -1, -1, -1], unmapped: { label: '保留', indices: [1, 2] },
  };
  const face = beautifyNativePersonAppearance(generateNativePersonAppearance(3, 0, (minimum) => minimum));
  const emptyTable = decodeNativeSaveTable('');
  const tables = {
    livepersons_n_value: decodeNativeSaveTable(JSON.stringify({ re: [JSON.stringify(person)] })),
    deadpersons_n_value: emptyTable,
    persons_face: decodeNativeSaveTable(`${JSON.stringify(JSON.stringify({ re: face }))},`),
    persons_log: emptyTable,
    books_n_value: emptyTable,
    legacys_n_value: emptyTable,
    ...Object.fromEntries(Array.from({ length: 5 }, (_, index) => [`equips${index}_n_value`, emptyTable])),
  };
  const maps = {
    flags: {}, floats0: { kept: 1.5 }, floats: {}, helps: {},
    ints: { time: 40, job1: 0, unmappedInt64: NATIVE_INT64_MAX }, sf: { gamespeed: 2 },
  };
  return { face, files: encodeNativeSaveDirectory({ tables, maps }, APP_UUID) };
}

async function nativeSaveServer(t, directory) {
  const child = spawn(process.execPath, ['scripts/serve_game.mjs'], {
    cwd: new URL('..', import.meta.url),
    env: { ...process.env, PORT: '0', NATIVE_SAVE_DIRECTORY: directory, NATIVE_SAVE_UUID: APP_UUID },
    stdio: ['ignore', 'pipe', 'inherit'],
  });
  const exit = once(child, 'exit');
  t.after(async () => {
    child.kill();
    await exit;
  });
  const baseUrl = await Promise.race([
    once(child.stdout, 'data').then(([message]) => message.toString().match(/http:\/\/127\.0\.0\.1:\d+/)?.[0]),
    exit.then(([code]) => { throw new Error(`Native save server exited before listening: ${code}`); }),
  ]);
  assert.ok(baseUrl, 'native save server returned its listening address');
  return (action, body) => fetch(`${baseUrl}/api/native-save/${action}`, {
    method: 'POST',
    headers: { Origin: baseUrl, 'Content-Type': 'application/json' },
    body: body === undefined ? undefined : stringifyLosslessJson(body),
  });
}

async function writeSaveDirectory(directory, files) {
  await mkdir(directory);
  await Promise.all([...files].map(([name, contents]) => writeFile(path.join(directory, name), contents)));
}

async function saveDirectoryHashes(directory) {
  return Object.fromEntries(await Promise.all((await readdir(directory)).sort().map(async (name) => [
    name, createHash('sha256').update(await readFile(path.join(directory, name))).digest('hex'),
  ])));
}

test('round-trips projected .sa ZIPs through the local import and export endpoints', async (t) => {
  const root = await mkdtemp(path.join(tmpdir(), 'wordgame-save-roundtrip-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  const cases = [
    { name: 'blank person face', blankFace: true },
    { name: 'absent floats0 pair', absentFloats0: true },
    { name: 'invalid projected _dan', invalidDan: true },
    { name: 'complete source' },
    { name: 'incomplete floats0 pair', incompleteFloats0: true },
  ];

  for (const [index, scenario] of cases.entries()) {
    await t.test(scenario.name, async (subtest) => {
      const { files, face } = saveRoundTripFixture();
      if (scenario.blankFace) files.set('persons_face.sa', '\n');
      if (scenario.absentFloats0) files.delete('floats0_key.sa');
      if (scenario.absentFloats0 || scenario.incompleteFloats0) files.delete('floats0_value.sa');
      const source = path.join(root, `source-${index}`);
      await writeSaveDirectory(source, files);
      const sourceHashes = await saveDirectoryHashes(source);
      subtest.after(async () => assert.deepEqual(await saveDirectoryHashes(source), sourceHashes));
      const request = await nativeSaveServer(subtest, source);
      const imported = await request('import');
      subtest.diagnostic(`source import HTTP ${imported.status}`);
      if (scenario.incompleteFloats0) {
        assert.equal(imported.status, 503);
        return;
      }
      assert.equal(imported.status, 200);
      const { game, archive } = parseLosslessJson(await imported.text());
      assert.equal(game.gameSpeedIndex, 2);
      assert.equal(setGameSpeed(game, 1), true);
      const projection = projectNativeDeadPersonArchive(archive, game);
      assert.equal(projection.skippedPersonFaceIds.size, 0);
      if (scenario.invalidDan) projection.archive.livepersons_n_value.records[0]._dan = '1';
      const exported = await request('export', { tables: projection.archive, maps: game.nativeSaveMaps });
      subtest.diagnostic(`ZIP export HTTP ${exported.status}`);
      let reimported;
      let extractedFiles;
      if (exported.ok) {
        assert.equal(exported.headers.get('Content-Type'), 'application/zip');
        extractedFiles = readZipEntries(Buffer.from(await exported.arrayBuffer()));
        const extracted = path.join(root, `extracted-${index}`);
        await writeSaveDirectory(extracted, extractedFiles);
        const reimport = await nativeSaveServer(subtest, extracted);
        reimported = await reimport('import');
        subtest.diagnostic(`ZIP reimport HTTP ${reimported.status}`);
      }
      if (scenario.invalidDan) {
        assert.equal(exported.ok, false);
        assert.match(exported.headers.get('Content-Type'), /^application\/json\b/);
        return;
      }
      assert.equal(exported.status, 200);
      assert.equal(reimported.status, 200);
      const restored = parseLosslessJson(await reimported.text());
      assert.equal(restored.game.gameSpeedIndex, 1);
      assert.equal(restored.game.nativeSaveMaps.ints.unmappedInt64, NATIVE_INT64_MAX);
      assert.equal(restored.archive.livepersons_n_value.format, archive.livepersons_n_value.format);
      assert.deepEqual(restored.archive.livepersons_n_value.recordEncodings, archive.livepersons_n_value.recordEncodings);
      assert.deepEqual(restored.archive.livepersons_n_value.records[0].unmapped, archive.livepersons_n_value.records[0].unmapped);
      if (scenario.blankFace) {
        assert.equal(restored.game.disciples[0].nativeAppearance, undefined);
        assert.deepEqual(restored.archive.persons_face.records, ['']);
        assert.deepEqual(restored.archive.persons_face.recordEncodings, ['json-value']);
      } else {
        assert.deepEqual(restored.game.disciples[0].nativeAppearance, face);
      }
      assert.equal(extractedFiles.has('floats0_key.sa'), !scenario.absentFloats0);
      assert.equal(extractedFiles.has('floats0_value.sa'), !scenario.absentFloats0);
      assert.deepEqual(restored.game.nativeSaveMaps.floats0, scenario.absentFloats0 ? {} : { kept: 1.5 });
      if (scenario.absentFloats0) {
        const altered = await request('export', {
          tables: projection.archive, maps: { ...game.nativeSaveMaps, floats0: { unexpected: 1 } },
        });
        assert.equal(altered.status, 503, 'a nonempty map cannot replace the absent source pair');
      }
    });
  }
});
