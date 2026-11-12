import assert from 'node:assert/strict';
import { createCipheriv } from 'node:crypto';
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
