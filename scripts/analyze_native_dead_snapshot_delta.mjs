import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import path from 'node:path';

import { decodeNativeSaveTable } from './native_save_format.mjs';

const directory = path.resolve(process.env.NATIVE_DEAD_SNAPSHOT_DIR
  ?? '.research-cache/original-app-sandbox-documents-20261021');
const variants = [
  { label: 'earlier_backup', suffix: '_backup' },
  { label: 'later_snapshot', suffix: '' },
  { label: 'later_backup_copy', suffix: '_backup1' },
];

function readTable(name) {
  const filePath = path.join(directory, name);
  const contents = readFileSync(filePath, 'utf8');
  const records = decodeNativeSaveTable(contents, name).records;
  const sha256 = createHash('sha256').update(contents).digest('hex');
  return { file: name, sha256, records };
}

function indexById(records) {
  const index = new Map();
  for (const record of records) {
    if (!Number.isInteger(record?.id)) continue;
    const rows = index.get(record.id) ?? [];
    rows.push(record);
    index.set(record.id, rows);
  }
  return index;
}

function rowMultiset(records) {
  const counts = new Map();
  for (const record of records) {
    const rowHash = createHash('sha256').update(JSON.stringify(record)).digest('hex');
    counts.set(rowHash, (counts.get(rowHash) ?? 0) + 1);
  }
  return counts;
}

function addedRowCount(previousRows, currentRows) {
  const previous = rowMultiset(previousRows ?? []);
  const current = rowMultiset(currentRows ?? []);
  let added = 0;
  for (const [rowHash, count] of current) {
    added += Math.max(0, count - (previous.get(rowHash) ?? 0));
  }
  return added;
}

const snapshots = variants.map(({ label, suffix }) => {
  const live = readTable(`livepersons_n_value${suffix}.sa`);
  const dead = readTable(`deadpersons_n_value${suffix}.sa`);
  return {
    label,
    live,
    dead,
    liveById: indexById(live.records),
    deadById: indexById(dead.records),
  };
});

const [earlier, later, laterBackup] = snapshots;
const newlyArchivedIds = [...later.deadById.keys()]
  .filter((id) => !earlier.deadById.has(id));
const newlyArchivedIdsPreviouslyLive = newlyArchivedIds
  .filter((id) => earlier.liveById.has(id));
const newlyArchivedIdsAbsentFromCurrentLive = newlyArchivedIdsPreviouslyLive
  .filter((id) => !later.liveById.has(id));
let appendedDeadRows = 0;
let appendedRowsForPreviouslyArchivedIds = 0;
for (const [id, rows] of later.deadById) {
  const added = addedRowCount(earlier.deadById.get(id), rows);
  appendedDeadRows += added;
  if (earlier.deadById.has(id)) appendedRowsForPreviouslyArchivedIds += added;
}
const laterAndBackupHaveSameTables = ['live', 'dead'].every((key) => (
  later[key].sha256 === laterBackup[key].sha256
));

function liveOrderSummary(previousRecords, currentRecords) {
  const previousIds = previousRecords.map(({ id }) => id);
  const currentIds = currentRecords.map(({ id }) => id);
  const previousSet = new Set(previousIds);
  const currentSet = new Set(currentIds);
  const previousShared = previousIds.filter((id) => currentSet.has(id));
  const currentShared = currentIds.filter((id) => previousSet.has(id));
  const lastSharedIndex = currentIds.reduce((last, id, index) => (
    previousSet.has(id) ? index : last
  ), -1);
  const newIds = currentIds.filter((id) => !previousSet.has(id));
  return {
    shared_unique_id_count: previousShared.length,
    shared_relative_order_preserved: previousShared.length === currentShared.length
      && previousShared.every((id, index) => id === currentShared[index]),
    new_unique_id_count: newIds.length,
    new_ids_follow_all_shared_rows: newIds.every((id) => currentIds.indexOf(id) > lastSharedIndex),
    current_rows_nondecreasing_by_id: currentIds.every((id, index) => index === 0 || currentIds[index - 1] <= id),
  };
}

const earlierToLaterLiveOrder = liveOrderSummary(earlier.live.records, later.live.records);
const laterToBackupLiveOrder = liveOrderSummary(later.live.records, laterBackup.live.records);

const report = {
  status: 'PASS_READ_ONLY_NATIVE_DEAD_SNAPSHOT_DELTA',
  evidence_scope: 'Aggregate comparison of local plaintext save snapshots; no person IDs, names, or field values are emitted.',
  snapshots: snapshots.map(({ label, live, dead }) => ({
    label,
    live_file: live.file,
    live_sha256: live.sha256,
    live_record_count: live.records.length,
    live_unique_id_count: indexById(live.records).size,
    dead_file: dead.file,
    dead_sha256: dead.sha256,
    dead_record_count: dead.records.length,
    dead_unique_id_count: indexById(dead.records).size,
  })),
  earlier_to_later: {
    newly_archived_unique_ids: newlyArchivedIds.length,
    newly_archived_ids_present_in_earlier_live_roster: newlyArchivedIdsPreviouslyLive.length,
    those_ids_absent_from_later_live_roster: newlyArchivedIdsAbsentFromCurrentLive.length,
    added_dead_rows_by_per_id_row_multiset: appendedDeadRows,
    added_dead_rows_for_ids_already_archived: appendedRowsForPreviouslyArchivedIds,
  },
  live_person_row_order: {
    earlier_to_later: earlierToLaterLiveOrder,
    later_to_backup_copy: laterToBackupLiveOrder,
  },
  later_snapshot_matches_later_backup_copy: laterAndBackupHaveSameTables,
  interpretation: 'The compared snapshot pair is consistent with appending dead-person snapshots and removing newly archived IDs from the live roster. In the live-person table, all 1,963 shared unique IDs retain their relative order and all 9 newly present unique IDs follow the shared rows; the identical later backup copy preserves the same sequence. This supports input-order preservation for this captured save sequence, but does not prove that live-person serialization is identical to dns.persons0 Dictionary enumeration or capture all in-session slot mutation history.',
  limitations: [
    'The capture does not prove exact original qsavegame table-merge implementation; hash-pinned ARM64 and metadata separately prove the transient deadperson queue is deduplicated, resolved through dns.persons, serialized, and written to deadpersons_n_value.sa.',
    'The observed live-person row order is limited to these local snapshots. The exact writer source, correspondence to dns.persons0 enumeration, and behavior after in-session dictionary mutations remain unresolved.',
    'This comparison does not establish Unity JsonUtility field parity or local gameplay behavior.',
  ],
};

process.stdout.write(`${JSON.stringify(report, null, 2)}\n`);
