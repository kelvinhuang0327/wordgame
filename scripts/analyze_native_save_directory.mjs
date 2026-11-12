import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';

import { decodeNativeSaveDirectory, encodeNativeSaveDirectory } from './native_save_format.mjs';

// Small, statically recovered event IDs only. The analyzer emits occurrence
// counts for these IDs by payload position, never the surrounding save values.
const KNOWN_HISTORY_EVENT_IDS = [7, 17, 18, 19, 20, 47, 48, 49, 63, 64, 68, 74, 93, 97, 105, 106, 125];

function findNativeSavePaths() {
  const configuredDirectory = process.env.NATIVE_SAVE_DIRECTORY;
  const configuredPreferences = process.env.NATIVE_SAVE_PREFERENCES;
  if (configuredDirectory || configuredPreferences || process.env.NATIVE_SAVE_UUID) {
    if (!configuredDirectory) throw new Error('Set NATIVE_SAVE_DIRECTORY when overriding native save settings.');
    return { directory: configuredDirectory, preferences: configuredPreferences };
  }
  if (process.platform !== 'darwin') throw new Error('Set NATIVE_SAVE_DIRECTORY and NATIVE_SAVE_UUID.');

  const containers = path.join(os.homedir(), 'Library', 'Containers');
  for (const containerId of readdirSync(containers)) {
    const data = path.join(containers, containerId, 'Data');
    const directory = path.join(data, 'Documents');
    const preferences = path.join(data, 'Library', 'Preferences', 'com.hydrozoa.bac.plist');
    try {
      if (readdirSync(directory).includes('livepersons_n_value.sa') && existsSync(preferences)) {
        return { directory, preferences };
      }
    } catch {
      // Skip unrelated or inaccessible app containers.
    }
  }
  throw new Error('Native app save was not found.');
}

function appUuidFromEnvironment(preferencesPath) {
  if (process.env.NATIVE_SAVE_UUID) return process.env.NATIVE_SAVE_UUID;
  if (!preferencesPath || process.platform !== 'darwin') {
    throw new Error('Set NATIVE_SAVE_UUID or, on macOS, NATIVE_SAVE_PREFERENCES.');
  }

  return execFileSync('/usr/libexec/PlistBuddy', ['-c', 'Print :uuid', preferencesPath], {
    encoding: 'utf8',
    stdio: ['ignore', 'pipe', 'ignore'],
  }).trim();
}

function valueShape(value) {
  if (value === null) return 'null';
  if (Array.isArray(value)) {
    const itemTypes = [...new Set(value.slice(0, 32).map((item) => (
      item === null ? 'null' : Array.isArray(item) ? 'array' : typeof item
    )))].sort();
    return `array[${value.length}]<${itemTypes.join('|')}>`;
  }
  return typeof value;
}

const { directory, preferences } = findNativeSavePaths();
const appUuid = appUuidFromEnvironment(preferences);

const entries = Object.fromEntries(readdirSync(directory)
  .filter((name) => name.endsWith('.sa'))
  .map((name) => [name, readFileSync(path.join(directory, name), 'utf8')]));
const decoded = decodeNativeSaveDirectory(entries, appUuid);
const rebuiltFiles = encodeNativeSaveDirectory(decoded, appUuid);
const roundTrip = decodeNativeSaveDirectory(rebuiltFiles, appUuid);
const sameJson = (left, right) => JSON.stringify(left) === JSON.stringify(right);
const tableMismatches = [];
for (const name of new Set([...Object.keys(decoded.tables), ...Object.keys(roundTrip.tables)])) {
  if (!sameJson(decoded.tables[name], roundTrip.tables[name])) tableMismatches.push(name);
}
const mapMismatches = [];
for (const name of new Set([...Object.keys(decoded.maps), ...Object.keys(roundTrip.maps)])) {
  const left = decoded.maps[name];
  const right = roundTrip.maps[name];
  if (!left || !right || !sameJson([...left.entries()], [...right.entries()])) mapMismatches.push(name);
}
const tables = Object.fromEntries(Object.entries(decoded.tables).map(([name, table]) => {
  const types = new Set();
  const fields = new Set();
  const fieldShapes = new Map();
  const fieldOrders = new Map();
  for (const record of table.records) {
    types.add(record === null ? 'null' : Array.isArray(record) ? 'array' : typeof record);
    if (record && typeof record === 'object' && !Array.isArray(record)) {
      const entries = Object.entries(record);
      const order = entries.map(([field]) => field);
      const orderSignature = JSON.stringify(order);
      const observedOrder = fieldOrders.get(orderSignature) ?? { count: 0, fields: order };
      observedOrder.count += 1;
      fieldOrders.set(orderSignature, observedOrder);
      for (const [field, value] of entries) {
        fields.add(field);
        const shape = valueShape(value);
        const counts = fieldShapes.get(field) ?? new Map();
        counts.set(shape, (counts.get(shape) ?? 0) + 1);
        fieldShapes.set(field, counts);
      }
    }
  }
  return [name, {
    format: table.format,
    recordCount: table.records.length,
    recordTypes: [...types].sort(),
    recordFieldNames: [...fields].sort(),
    ...(name === 'livepersons_n_value' ? {
      recordFieldOrderVariants: [...fieldOrders.values()],
    } : {}),
    recordFieldShapes: Object.fromEntries([...fieldShapes.entries()].sort(([left], [right]) => left.localeCompare(right)).map(([field, counts]) => [
      field,
      Object.fromEntries([...counts.entries()].sort(([left], [right]) => left.localeCompare(right))),
    ])),
  }];
}));
const maps = Object.fromEntries(Object.entries(decoded.maps).map(([name, map]) => [name, {
  entryCount: map.size,
  valueTypes: [...new Set([...map.values()].map((value) => (
    value === null ? 'null' : Array.isArray(value) ? 'array' : typeof value
  )))].sort(),
}]));

const historyRecords = decoded.tables.persons_log?.records ?? [];
const livePersonIds = new Set((decoded.tables.livepersons_n_value?.records ?? decoded.tables.persons_n_value?.records ?? [])
  .map((record) => record?.id).filter(Number.isInteger));
const deadPersonIds = new Set((decoded.tables.deadpersons_n_value?.records ?? [])
  .map((record) => record?.id).filter(Number.isInteger));
let historyRowsWithPersonIdPrefix = 0;
let historyPersonIdMatchesLive = 0;
let historyPersonIdMatchesDead = 0;
let historyPersonIdMatchesEither = 0;
const knownHistoryPositionCounts = Object.fromEntries([0, 1, 2].map((position) => [
  String(position),
  Object.fromEntries(KNOWN_HISTORY_EVENT_IDS.map((eventId) => [String(eventId), 0])),
]));
for (const record of historyRecords) {
  const payload = record?.re;
  if (!Array.isArray(payload)) continue;
  const personId = payload[0];
  if (Number.isInteger(personId)) {
    historyRowsWithPersonIdPrefix += 1;
    const matchesLive = livePersonIds.has(personId);
    const matchesDead = deadPersonIds.has(personId);
    if (matchesLive) historyPersonIdMatchesLive += 1;
    if (matchesDead) historyPersonIdMatchesDead += 1;
    if (matchesLive || matchesDead) historyPersonIdMatchesEither += 1;
  }
  for (const position of [0, 1, 2]) {
    const value = payload[position];
    if (Number.isInteger(value) && KNOWN_HISTORY_EVENT_IDS.includes(value)) {
      knownHistoryPositionCounts[String(position)][String(value)] += 1;
    }
  }
}

const result = {
  status: tableMismatches.length === 0 && mapMismatches.length === 0
    ? 'PASS_READ_ONLY_NATIVE_SAVE_DIRECTORY_AND_IN_MEMORY_ROUNDTRIP'
    : 'FAIL_NATIVE_SAVE_DIRECTORY_ROUNDTRIP',
  inMemoryRoundTrip: {
    sourceSaFilesRead: Object.keys(entries).length,
    rebuiltSaFiles: rebuiltFiles.size,
    plaintextTables: Object.keys(decoded.tables).length,
    encryptedMaps: Object.keys(decoded.maps).length,
    plaintextMismatches: tableMismatches,
    encryptedMapMismatches: mapMismatches,
    writesToInstalledSave: false,
  },
  tables,
  maps,
  historyEventCodePositionProbe: {
    table: 'persons_log',
    recordsScanned: historyRecords.length,
    knownStaticEventIds: KNOWN_HISTORY_EVENT_IDS,
    occurrencesAtPayloadPositions: knownHistoryPositionCounts,
    confirmedRowLayout: '[person.id, native-year, event-code, tail...]',
    interpretation: 'Hash-pinned person.addhistory and root.qsavegame ARM64/IL2CPP evidence confirms this table path: person.addhistory appends [year, event-code, tail...] to person.history and separately serializes [person.id, year, event-code, tail...] into dns.saveinfolog; root.qsavegame writes its comma-separated records to persons_log.sa. These aggregate position counts corroborate the confirmed layout but do not establish unknown tail-field meanings.',
  },
  historyPersonIdJoinProbe: {
    table: 'persons_log',
    rowsScanned: historyRecords.length,
    rowsWithIntegerAtIndex0: historyRowsWithPersonIdPrefix,
    index0MatchesLivePersonIds: historyPersonIdMatchesLive,
    index0MatchesArchivedDeadPersonIds: historyPersonIdMatchesDead,
    index0MatchesEitherPersonTable: historyPersonIdMatchesEither,
    interpretation: 'Aggregate-only join against current live and archived-dead person ID sets. Static person.addhistory evidence confirms persons_log.re index 0 is person.id; these counts describe which current roster tables contain a matching ID. No IDs are emitted.',
  },
  privacy: 'Only filenames, record counts, field names, aggregate field type/array-shape counts, a whitelist of statically known event-ID occurrence counts by payload position, aggregate joins to live/dead person IDs, and primitive types are emitted; individual save values and the UUID are not printed or written.',
  roundTripScope: 'The in-memory writer round-trip proves decoded structural/value preservation for this snapshot; it does not write files or prove original-app acceptance.',
};

if (process.argv.includes('--summary')) {
  process.stdout.write(`${JSON.stringify({
    status: result.status,
    inMemoryRoundTrip: result.inMemoryRoundTrip,
    tables: Object.fromEntries(Object.entries(tables).map(([name, table]) => [name, {
      format: table.format,
      recordCount: table.recordCount,
      ...(name === 'livepersons_n_value' ? {
        recordFieldOrderVariants: table.recordFieldOrderVariants,
      } : {}),
    }])),
    maps,
    roundTripScope: result.roundTripScope,
  })}\n`);
} else {
  process.stdout.write(`${JSON.stringify(result)}\n`);
}
if (tableMismatches.length > 0 || mapMismatches.length > 0) process.exitCode = 1;
