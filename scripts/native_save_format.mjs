import { createCipheriv, createDecipheriv } from 'node:crypto';
import { TextDecoder } from 'node:util';
import { parseLosslessJson, stringifyLosslessJson } from '../src/native-int64.mjs';

const UTF8 = new TextDecoder('utf-8', { fatal: true });
const BASE64 = /^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/;

function deriveDesKey(appUuid) {
  if (typeof appUuid !== 'string' || appUuid.length < 10) {
    throw new TypeError('The native app UUID must contain at least ten characters.');
  }

  const keyText = appUuid.slice(2, 10);
  if (!/^[\x00-\x7f]{8}$/.test(keyText)) {
    throw new TypeError('The native app UUID key slice must be eight ASCII bytes.');
  }

  return Buffer.from(keyText, 'ascii');
}

/**
 * Decode a root.savefloats-style Base64 DES payload without writing plaintext
 * to disk. The runtime passes root._uuid; dns.EncryptDES/DecryptDES use its
 * ASCII substring [2, 10] for both DES key and IV.
 */
export function decryptNativeSavePayload(encoded, appUuid) {
  if (typeof encoded !== 'string' || encoded.length === 0 || !BASE64.test(encoded)) {
    throw new TypeError('Native save payload must be canonical Base64.');
  }

  const ciphertext = Buffer.from(encoded, 'base64');
  if (ciphertext.length === 0 || ciphertext.length % 8 !== 0) {
    throw new RangeError('Native DES payload must contain complete eight-byte blocks.');
  }

  const key = deriveDesKey(appUuid);
  // Repeating K three times makes 3DES equivalent to the native single-DES
  // transform while keeping support on OpenSSL builds that disable DES-CBC.
  const tripleDesKey = Buffer.concat([key, key, key]);
  const decipher = createDecipheriv('des-ede3-cbc', tripleDesKey, key);
  const plaintext = Buffer.concat([decipher.update(ciphertext), decipher.final()]);
  return UTF8.decode(plaintext);
}

/** Encode a root.savefloats-style UTF-8 plaintext as the native Base64 DES-CBC payload. */
export function encryptNativeSavePayload(plaintext, appUuid) {
  if (typeof plaintext !== 'string') {
    throw new TypeError('Native save plaintext must be a string.');
  }

  const key = deriveDesKey(appUuid);
  // The native writer uses DES-CBC with PKCS7 padding. K1=K2=K3 in 3DES-CBC
  // is equivalent and remains available on OpenSSL builds that disable DES-CBC.
  const tripleDesKey = Buffer.concat([key, key, key]);
  const cipher = createCipheriv('des-ede3-cbc', tripleDesKey, key);
  const payload = Buffer.from(plaintext, 'utf8');
  return Buffer.concat([cipher.update(payload), cipher.final()]).toString('base64');
}

function parseEnvelope(jsonText, label, { losslessIntegers = false } = {}) {
  let envelope;
  try {
    envelope = losslessIntegers ? parseLosslessJson(jsonText) : JSON.parse(jsonText);
  } catch {
    throw new TypeError(`${label} native save envelope is not valid JSON.`);
  }

  if (!envelope || typeof envelope !== 'object' || Array.isArray(envelope)
    || !Array.isArray(envelope.re)) {
    throw new TypeError(`${label} native save envelope must contain an array field named re.`);
  }

  return envelope.re;
}

function parseJsonSequence(jsonText, label) {
  if (typeof jsonText !== 'string') {
    throw new TypeError(`${label} native save table must contain JSON text.`);
  }
  if (jsonText.trim().length === 0) return { format: 'bare-json-sequence', records: [] };

  try {
    const parsed = JSON.parse(jsonText);
    if (parsed && typeof parsed === 'object' && !Array.isArray(parsed)
      && Array.isArray(parsed.re)) {
      return { format: 're-envelope', records: parsed.re };
    }
    if (Array.isArray(parsed)) return { format: 'json-array', records: parsed };
    return { format: 'single-json-value', records: [parsed] };
  } catch {
    // Several native record tables are written as the contents of a JsonUtility
    // `re` array, with the surrounding object and array brackets stripped and
    // a comma appended after each record. Reinstating the array delimiters and
    // removing that final separator parses the sequence without guessing at
    // record boundaries.
    try {
      const sequence = jsonText.trim().replace(/,\s*$/, '');
      const records = JSON.parse(`[${sequence}]`);
      if (!Array.isArray(records)) throw new TypeError();
      return { format: 'bare-json-sequence', records };
    } catch {
      throw new TypeError(`${label} native save table is not a JSON value, array, envelope, or bare JSON sequence.`);
    }
  }
}

function decodeSerializedRecord(record) {
  if (typeof record !== 'string') return record;
  const trimmed = record.trim();
  if (!trimmed.startsWith('{') && !trimmed.startsWith('[')) return record;

  try {
    const decoded = JSON.parse(trimmed);
    return decoded && typeof decoded === 'object' ? decoded : record;
  } catch {
    return record;
  }
}

/**
 * Decode one plaintext native .sa table. Native record tables commonly store
 * each JsonUtility object as a JSON string inside a `re` array or bare sequence.
 */
export function decodeNativeSaveTable(jsonText, label = 'Plaintext') {
  const parsed = parseJsonSequence(jsonText, label);
  const recordEncodings = parsed.records.map((record) => {
    if (typeof record !== 'string') return 'json-value';
    const trimmed = record.trim();
    if (!trimmed.startsWith('{') && !trimmed.startsWith('[')) return 'json-value';
    try {
      const decoded = JSON.parse(trimmed);
      return decoded && typeof decoded === 'object' ? 'json-string' : 'json-value';
    } catch {
      return 'json-value';
    }
  });
  return {
    format: parsed.format,
    records: parsed.records.map(decodeSerializedRecord),
    // JsonUtility rows are often JSON strings inside an outer table. Preserve
    // that representation so an in-memory decode/encode round-trip can emit
    // the same native record type instead of silently changing its schema.
    recordEncodings,
  };
}

const ENCRYPTED_MAP_NAMES = new Set(['flags', 'floats0', 'floats', 'helps', 'ints', 'sf']);

/**
 * Decode a directory snapshot supplied as a Map, object, or {name, contents}[]
 * without writing it anywhere. Backup files are ignored. Encrypted map pairs
 * are returned as Maps; plaintext .sa files are returned as record tables.
 */
export function decodeNativeSaveDirectory(entries, appUuid) {
  let files;
  if (entries instanceof Map) {
    files = [...entries.entries()];
  } else if (Array.isArray(entries)) {
    files = entries.map((entry) => [entry?.name, entry?.contents]);
  } else if (entries && typeof entries === 'object') {
    files = Object.entries(entries);
  } else {
    throw new TypeError('Native save directory entries must be a Map, object, or array.');
  }

  const tables = {};
  const encryptedFiles = new Map();
  for (const [rawName, rawContents] of files) {
    if (typeof rawName !== 'string' || typeof rawContents !== 'string') continue;
    const name = rawName.split(/[\\/]/).pop();
    if (!name?.endsWith('.sa') || /_backup(?:1)?\.sa$/i.test(name)) continue;

    const stem = name.slice(0, -3);
    const encryptedMatch = /^(flags|floats0|floats|helps|ints|sf)_(key|value)$/.exec(stem);
    if (encryptedMatch && ENCRYPTED_MAP_NAMES.has(encryptedMatch[1])) {
      const [, group, side] = encryptedMatch;
      const pair = encryptedFiles.get(group) ?? {};
      pair[side] = rawContents;
      encryptedFiles.set(group, pair);
      continue;
    }

    tables[stem] = decodeNativeSaveTable(rawContents, name);
  }

  const maps = {};
  for (const [group, pair] of encryptedFiles) {
    if (typeof pair.key !== 'string' || typeof pair.value !== 'string') {
      throw new TypeError(`Native ${group} key/value save pair is incomplete.`);
    }
    maps[group] = decodeNativeSaveMapPair(pair.key, pair.value, appUuid, {
      losslessIntegers: group === 'ints' || group === 'sf',
    });
  }

  return { tables, maps };
}

/** Parse and align one native mydic*_key.sa / mydic*_value.sa pair. */
export function decodeNativeSaveMapPair(keyPayload, valuePayload, appUuid, { losslessIntegers = false } = {}) {
  const keys = parseEnvelope(decryptNativeSavePayload(keyPayload, appUuid), 'Key');
  const values = parseEnvelope(decryptNativeSavePayload(valuePayload, appUuid), 'Value', { losslessIntegers });

  if (keys.length !== values.length) {
    throw new RangeError('Native key and value arrays must have the same number of entries.');
  }

  const pairs = new Map();
  for (let index = 0; index < keys.length; index += 1) {
    if (typeof keys[index] !== 'string' || pairs.has(keys[index])) {
      throw new TypeError('Native key array must contain unique strings.');
    }
    pairs.set(keys[index], values[index]);
  }
  return pairs;
}

function nativeMapEntries(map, label, { int64Values = false } = {}) {
  const entries = map instanceof Map
    ? [...map.entries()]
    : map && typeof map === 'object' && !Array.isArray(map)
      ? Object.entries(map)
      : null;
  if (!entries) throw new TypeError(`Native ${label} map must be a Map or object.`);

  const keys = new Set();
  for (const [key, value] of entries) {
    if (typeof key !== 'string' || keys.has(key)) {
      throw new TypeError(`Native ${label} map keys must be unique strings.`);
    }
    keys.add(key);
    try {
      assertNativeJsonValue(value, new Set(), int64Values);
    } catch {
      throw new TypeError(`Native ${label} map contains a value that cannot be represented exactly as JSON.`);
    }
  }
  return entries;
}

/** Encode one mydic*_key.sa / mydic*_value.sa pair without writing files. */
export function encodeNativeSaveMapPair(keyMap, valueMap, appUuid, { int64Values = false } = {}) {
  const keyEntries = nativeMapEntries(keyMap, 'key', { int64Values });
  const valueEntries = nativeMapEntries(valueMap, 'value', { int64Values });
  if (keyEntries.length !== valueEntries.length) {
    throw new RangeError('Native key and value maps must have the same number of entries.');
  }

  const valueLookup = new Map(valueEntries);
  if (valueLookup.size !== valueEntries.length
    || keyEntries.some(([key]) => !valueLookup.has(key))) {
    throw new TypeError('Native key and value maps must contain the same unique keys.');
  }

  const orderedKeys = keyEntries.map(([key]) => key);
  const orderedValues = orderedKeys.map((key) => valueLookup.get(key));
  return {
    keyPayload: encryptNativeSavePayload(JSON.stringify({ re: orderedKeys }), appUuid),
    valuePayload: encryptNativeSavePayload(stringifyLosslessJson({ re: orderedValues }), appUuid),
  };
}

function assertNativeJsonValue(value, seen = new Set(), allowInt64 = false) {
  if (allowInt64) {
    if (typeof value === 'bigint' && value >= -(1n << 63n) && value <= (1n << 63n) - 1n) return;
    if (Number.isSafeInteger(value)) return;
    throw new TypeError('Native Int64 maps require exact signed integer values.');
  }
  if (value === null || typeof value === 'string' || typeof value === 'boolean') return;
  if (typeof value === 'bigint') throw new TypeError('BigInt is not a supported native JSON value.');
  if (typeof value === 'number') {
    if (!Number.isFinite(value)) throw new TypeError('JSON numbers must be finite.');
    return;
  }
  if (typeof value !== 'object' || value === undefined) {
    throw new TypeError('Value is not JSON-compatible.');
  }
  if (seen.has(value)) throw new TypeError('Circular JSON value.');
  if (!Array.isArray(value) && Object.getPrototypeOf(value) !== Object.prototype
    && Object.getPrototypeOf(value) !== null) throw new TypeError('Only plain objects are supported.');
  seen.add(value);
  if (Array.isArray(value)) {
    for (let index = 0; index < value.length; index += 1) {
      if (!Object.hasOwn(value, index)) throw new TypeError('Sparse JSON arrays are not supported.');
      assertNativeJsonValue(value[index], seen, allowInt64);
    }
  } else {
    for (const item of Object.values(value)) assertNativeJsonValue(item, seen, allowInt64);
  }
  seen.delete(value);
}

function encodeNativeTableRecord(record, encoding) {
  assertNativeJsonValue(record);
  const json = JSON.stringify(record);
  if (encoding === 'json-string') return JSON.stringify(json);
  if (encoding === 'json-value' || encoding === undefined) return json;
  throw new TypeError(`Unsupported native record encoding: ${encoding}`);
}

/** Encode a decoded .sa table while preserving its outer format and record representation. */
export function encodeNativeSaveTable(table, label = 'Plaintext') {
  if (!table || typeof table !== 'object' || !Array.isArray(table.records)) {
    throw new TypeError(`${label} native save table must contain a records array.`);
  }
  const format = table.format;
  if (!['re-envelope', 'json-array', 'bare-json-sequence', 'single-json-value'].includes(format)) {
    throw new TypeError(`${label} native save table has an unsupported format.`);
  }
  const hasRecordEncodings = Array.isArray(table.recordEncodings);
  const recordEncodings = hasRecordEncodings ? table.recordEncodings : [];
  if (hasRecordEncodings && recordEncodings.length !== table.records.length) {
    throw new RangeError(`${label} native record-encoding metadata does not match its record count.`);
  }
  const encodedRecords = table.records.map((record, index) => (
    encodeNativeTableRecord(record, recordEncodings[index])
  ));
  const rawRecords = encodedRecords.map((record) => JSON.parse(record));
  if (format === 're-envelope') return JSON.stringify({ re: rawRecords });
  if (format === 'json-array') return JSON.stringify(rawRecords);
  if (format === 'single-json-value') {
    if (encodedRecords.length !== 1) {
      throw new RangeError(`${label} single-value native table must contain exactly one record.`);
    }
    return encodedRecords[0];
  }
  return encodedRecords.length === 0 ? '' : `${encodedRecords.join(',')},`;
}

/** Encode decoded plaintext tables and encrypted dictionary pairs in memory without writing files. */
export function encodeNativeSaveDirectory(decoded, appUuid) {
  if (!decoded || typeof decoded !== 'object'
    || !decoded.tables || typeof decoded.tables !== 'object' || Array.isArray(decoded.tables)
    || !decoded.maps || typeof decoded.maps !== 'object' || Array.isArray(decoded.maps)) {
    throw new TypeError('Decoded native save directory must contain table and map objects.');
  }
  const files = new Map();
  for (const [stem, table] of Object.entries(decoded.tables)) {
    if (typeof stem !== 'string' || !/^[A-Za-z0-9_]+$/.test(stem)
      || /^(?:flags|floats0|floats|helps|ints|sf)_(?:key|value)$/.test(stem)) {
      throw new TypeError(`Invalid native save table name: ${stem}`);
    }
    const filename = `${stem}.sa`;
    if (files.has(filename)) throw new TypeError(`Duplicate native save filename: ${filename}`);
    files.set(filename, encodeNativeSaveTable(table, filename));
  }
  for (const [name, map] of Object.entries(decoded.maps)) {
    if (!ENCRYPTED_MAP_NAMES.has(name)) throw new TypeError(`Unsupported native encrypted map: ${name}`);
    const payload = encodeNativeSaveMapPair(map, map, appUuid, {
      int64Values: name === 'ints' || name === 'sf',
    });
    const keyFilename = `${name}_key.sa`;
    const valueFilename = `${name}_value.sa`;
    if (files.has(keyFilename) || files.has(valueFilename)) {
      throw new TypeError(`Native save table collides with encrypted map: ${name}`);
    }
    files.set(keyFilename, payload.keyPayload);
    files.set(valueFilename, payload.valuePayload);
  }
  return files;
}

/** Return structure only; callers can record schema without exposing save values. */
export function summarizeNativeSaveJson(jsonText) {
  const rows = parseEnvelope(jsonText, 'Plaintext');
  const fieldSet = new Set();
  for (const row of rows) {
    if (row && typeof row === 'object' && !Array.isArray(row)) {
      for (const field of Object.keys(row)) fieldSet.add(field);
    }
  }
  return { entryCount: rows.length, recordFieldNames: [...fieldSet].sort() };
}
