import { deflateRawSync } from 'node:zlib';

import { decodeNativeSaveDirectory, encodeNativeSaveDirectory } from './native_save_format.mjs';

const ZIP_LOCAL_HEADER = 0x04034b50;
const ZIP_CENTRAL_HEADER = 0x02014b50;
const ZIP_END_RECORD = 0x06054b50;
const ZIP_METHOD_DEFLATE = 8;
const ZIP_DOS_DATE = 33; // 1980-01-01, the first date representable by ZIP.

const crcTable = Uint32Array.from({ length: 256 }, (_, index) => {
  let value = index;
  for (let bit = 0; bit < 8; bit += 1) value = (value & 1) ? (0xedb88320 ^ (value >>> 1)) : (value >>> 1);
  return value >>> 0;
});

function crc32(buffer) {
  let value = 0xffffffff;
  for (const byte of buffer) value = crcTable[(value ^ byte) & 0xff] ^ (value >>> 8);
  return (value ^ 0xffffffff) >>> 0;
}

function assertExpectedKeys(actual, expected, label) {
  if (!Array.isArray(expected)) return;
  const actualKeys = Object.keys(actual).sort();
  const expectedKeys = [...expected].sort();
  if (actualKeys.length !== expectedKeys.length
    || actualKeys.some((key, index) => key !== expectedKeys[index])) {
    throw new TypeError(`Native save ${label} do not match the imported source.`);
  }
}

/** Create a standards-compliant ZIP containing reconstructed native .sa files. */
export function zipNativeSaveFiles(files) {
  if (!(files instanceof Map) || files.size > 0xffff) {
    throw new TypeError('Native save ZIP files must be a Map with at most 65,535 entries.');
  }

  const localParts = [];
  const centralParts = [];
  let localOffset = 0;

  for (const [filename, contents] of files) {
    if (typeof filename !== 'string' || !/^[A-Za-z0-9_]+\.sa$/.test(filename)
      || typeof contents !== 'string') {
      throw new TypeError('Native save ZIP entries must use safe .sa filenames and string contents.');
    }
    const filenameBytes = Buffer.from(filename, 'utf8');
    const plain = Buffer.from(contents, 'utf8');
    const compressed = deflateRawSync(plain);
    if (plain.length > 0xffffffff || compressed.length > 0xffffffff || localOffset > 0xffffffff) {
      throw new RangeError('Native save ZIP entry exceeds the supported classic ZIP size.');
    }
    const checksum = crc32(plain);

    const localHeader = Buffer.alloc(30);
    localHeader.writeUInt32LE(ZIP_LOCAL_HEADER, 0);
    localHeader.writeUInt16LE(20, 4);
    localHeader.writeUInt16LE(0, 6); // UTF-8 is unnecessary for the ASCII-only native filenames.
    localHeader.writeUInt16LE(ZIP_METHOD_DEFLATE, 8);
    localHeader.writeUInt16LE(0, 10);
    localHeader.writeUInt16LE(ZIP_DOS_DATE, 12);
    localHeader.writeUInt32LE(checksum, 14);
    localHeader.writeUInt32LE(compressed.length, 18);
    localHeader.writeUInt32LE(plain.length, 22);
    localHeader.writeUInt16LE(filenameBytes.length, 26);
    localHeader.writeUInt16LE(0, 28);
    localParts.push(localHeader, filenameBytes, compressed);

    const centralHeader = Buffer.alloc(46);
    centralHeader.writeUInt32LE(ZIP_CENTRAL_HEADER, 0);
    centralHeader.writeUInt16LE(20, 4);
    centralHeader.writeUInt16LE(20, 6);
    centralHeader.writeUInt16LE(0, 8);
    centralHeader.writeUInt16LE(ZIP_METHOD_DEFLATE, 10);
    centralHeader.writeUInt16LE(0, 12);
    centralHeader.writeUInt16LE(ZIP_DOS_DATE, 14);
    centralHeader.writeUInt32LE(checksum, 16);
    centralHeader.writeUInt32LE(compressed.length, 20);
    centralHeader.writeUInt32LE(plain.length, 24);
    centralHeader.writeUInt16LE(filenameBytes.length, 28);
    centralHeader.writeUInt16LE(0, 30);
    centralHeader.writeUInt16LE(0, 32);
    centralHeader.writeUInt16LE(0, 34);
    centralHeader.writeUInt16LE(0, 36);
    centralHeader.writeUInt32LE(0, 38);
    centralHeader.writeUInt32LE(localOffset, 42);
    centralParts.push(centralHeader, filenameBytes);

    localOffset += localHeader.length + filenameBytes.length + compressed.length;
  }

  const centralDirectory = Buffer.concat(centralParts);
  if (localOffset > 0xffffffff || centralDirectory.length > 0xffffffff) {
    throw new RangeError('Native save ZIP exceeds the supported classic ZIP size.');
  }
  const end = Buffer.alloc(22);
  end.writeUInt32LE(ZIP_END_RECORD, 0);
  end.writeUInt16LE(0, 4);
  end.writeUInt16LE(0, 6);
  end.writeUInt16LE(files.size, 8);
  end.writeUInt16LE(files.size, 10);
  end.writeUInt32LE(centralDirectory.length, 12);
  end.writeUInt32LE(localOffset, 16);
  end.writeUInt16LE(0, 20);

  return Buffer.concat([...localParts, centralDirectory, end]);
}

/** Encode projected tables and maps into an installable-format ZIP, in memory only. */
export function createNativeSaveExport({ tables, maps }, appUuid, {
  tableNames, mapNames, validateDecoded,
} = {}) {
  if (!tables || typeof tables !== 'object' || Array.isArray(tables)
    || !maps || typeof maps !== 'object' || Array.isArray(maps)) {
    throw new TypeError('Native save export must contain table and map objects.');
  }
  // The game model supplies an empty floats0 object even if the original pair
  // is absent. Omit that placeholder while preserving strict source matching.
  const { floats0, ...otherMaps } = maps;
  const emptyFloats0 = floats0 instanceof Map ? floats0.size === 0
    : floats0 && typeof floats0 === 'object' && !Array.isArray(floats0) && Object.keys(floats0).length === 0;
  const projectedMaps = Array.isArray(mapNames) && !mapNames.includes('floats0') && emptyFloats0
    ? otherMaps : maps;
  assertExpectedKeys(tables, tableNames, 'tables');
  assertExpectedKeys(projectedMaps, mapNames, 'encrypted maps');
  const files = encodeNativeSaveDirectory({ tables, maps: projectedMaps }, appUuid);
  validateDecoded?.(decodeNativeSaveDirectory(files, appUuid));
  return { bytes: zipNativeSaveFiles(files), filenames: [...files.keys()] };
}
