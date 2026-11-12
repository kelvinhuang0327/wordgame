import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { isValidNativeEquipmentFaceVector } from '../src/game.mjs';
import { importNativeEquipmentFaces } from '../src/native-save-import.mjs';
import { nativePersonFaceLayers } from '../src/native-person-face-renderer.mjs';
import { decodeNativeSaveTable } from './native_save_format.mjs';

const project = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const sourceDirectory = process.env.NATIVE_SAVE_DIRECTORY
  ?? path.join(project, '.research-cache/original-app-sandbox-documents-20261021');
const expectedHashes = {
  'equips4_face.sa': '642a4e187af871a6893411d184f1229eb01cd9e211644fc3e1cd7f3ab916fe0c',
  'equips4_n_value.sa': '5a75dff5e92bd2c6f1706ee9d03b764c9e3393f412d698f1f70886397e38c35d',
};

function loadPinnedTable(name) {
  const bytes = readFileSync(path.join(sourceDirectory, name));
  const sha256 = createHash('sha256').update(bytes).digest('hex');
  assert.equal(sha256, expectedHashes[name], `${name} no longer matches the analyzed app-save snapshot`);
  return { bytes, sha256, rows: decodeNativeSaveTable(bytes.toString('utf8'), name).records };
}

const faceTable = loadPinnedTable('equips4_face.sa');
const equipmentTable = loadPinnedTable('equips4_n_value.sa');
const equipmentIds = new Set(equipmentTable.rows
  .map((record) => record?.id)
  .filter((id) => Number.isInteger(id) && id >= 0));
const vectorsById = new Map();
let invalidVectors = 0;
let rendererAcceptedRows = 0;
let rendererRejectedRows = 0;

for (const row of faceTable.rows) {
  const vector = row?.re;
  const nativeId = vector?.[0];
  if (!Array.isArray(vector) || !Number.isInteger(nativeId) || nativeId < 0
    || !isValidNativeEquipmentFaceVector(vector, nativeId)) {
    invalidVectors += 1;
    continue;
  }
  try {
    nativePersonFaceLayers(vector, 100, { allowMissingCloth: true });
    rendererAcceptedRows += 1;
  } catch {
    rendererRejectedRows += 1;
  }
  const rows = vectorsById.get(nativeId) ?? [];
  rows.push(vector);
  vectorsById.set(nativeId, rows);
}

let identicalDuplicateRows = 0;
let conflictingIdGroups = 0;
let joinedUniqueIds = 0;
let orphanRows = 0;
for (const [nativeId, rows] of vectorsById) {
  const distinctVectors = new Set(rows.map((vector) => JSON.stringify(vector)));
  if (distinctVectors.size !== 1) {
    conflictingIdGroups += 1;
    continue;
  }
  if (!equipmentIds.has(nativeId)) {
    orphanRows += rows.length;
    continue;
  }
  joinedUniqueIds += 1;
  identicalDuplicateRows += rows.length - 1;
}

const faceTableCategories = readdirSync(sourceDirectory)
  .map((name) => /^equips([0-4])_face\.sa$/.exec(name))
  .filter(Boolean)
  .map((match) => Number(match[1]))
  .sort((left, right) => left - right);
const checks = {
  everyFaceVectorIsValid: invalidVectors === 0,
  everyFaceVectorRenders: rendererAcceptedRows === faceTable.rows.length && rendererRejectedRows === 0,
  everyUniqueFaceIdJoinsCategoryFourGear: joinedUniqueIds === vectorsById.size && orphanRows === 0,
  noConflictingDuplicates: conflictingIdGroups === 0,
};
const nativeImport = importNativeEquipmentFaces({
  tables: { equips4_face: { records: faceTable.rows } },
}, [...equipmentIds].map((nativeId) => ({ categoryId: 4, nativeId })));
const importedFaceIds = Object.keys(nativeImport.nativeEquipmentFacesByCategory['4']).length;
checks.prototypeImporterJoinsEveryNativeFace = importedFaceIds === joinedUniqueIds
  && nativeImport.metadata.nativeEquipmentFacesImported === joinedUniqueIds
  && nativeImport.metadata.nativeEquipmentFaceDuplicateRowsCollapsed === identicalDuplicateRows
  && nativeImport.metadata.nativeEquipmentFaceConflictIdsSkipped === conflictingIdGroups
  && nativeImport.metadata.nativeEquipmentFaceOrphanRowsSkipped === orphanRows
  && nativeImport.metadata.nativeEquipmentFaceInvalidRowsSkipped === invalidVectors;
const report = {
  schema_version: 1,
  date: new Date().toISOString().slice(0, 10),
  status: Object.values(checks).every(Boolean) ? 'PASS_HASH_PINNED_NATIVE_EQUIPMENT_FACE_IMPORT' : 'PARTIAL_NATIVE_EQUIPMENT_FACE_IMPORT',
  target: { application: '/Applications/建立门派.app', version: '1.368', build: '4' },
  source: {
    directory: path.relative(project, sourceDirectory),
    category_face_tables_present: faceTableCategories,
    face_table_sha256: faceTable.sha256,
    category_four_equipment_table_sha256: equipmentTable.sha256,
  },
  aggregate_counts: {
    face_rows: faceTable.rows.length,
    category_four_equipment_rows: equipmentTable.rows.length,
    category_four_equipment_unique_ids: equipmentIds.size,
    unique_face_id_groups: vectorsById.size,
    unique_face_ids_joined_by_category_and_native_id: joinedUniqueIds,
    identical_duplicate_rows_collapsed: identicalDuplicateRows,
    conflicting_id_groups_skipped: conflictingIdGroups,
    orphan_face_rows_skipped: orphanRows,
    invalid_face_vectors_skipped: invalidVectors,
    renderer_accepted_rows: rendererAcceptedRows,
    renderer_rejected_rows: rendererRejectedRows,
    prototype_importer_joined_face_ids: importedFaceIds,
    prototype_importer_duplicate_rows_collapsed: nativeImport.metadata.nativeEquipmentFaceDuplicateRowsCollapsed,
  },
  checks,
  interpretation: 'Stored equipment portraits are imported by (equipment category, embedded native equipment ID). Their RGBMA slots are preserved as stored; fresh-generation constants are not imposed on older saved appearances. Identical rows collapse; conflicting duplicate IDs are skipped rather than resolved using an unverified row order.',
  privacy: 'Only source hashes, table categories, validation results, and aggregate counts are emitted. No native IDs or face-vector values are written.',
};

const output = path.join(project, 'research/evidence/native-equipment-soul-face-import-analysis.json');
mkdirSync(path.dirname(output), { recursive: true });
writeFileSync(output, `${JSON.stringify(report, null, 2)}\n`);
process.stdout.write(`${JSON.stringify(report, null, 2)}\n`);
if (report.status !== 'PASS_HASH_PINNED_NATIVE_EQUIPMENT_FACE_IMPORT') process.exitCode = 1;
