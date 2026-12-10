import { isValidGameSave, isValidNativeEquipmentFaceVector } from '../src/game.mjs';
import { nativePersonFaceLayers } from '../src/native-person-face-renderer.mjs';
import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const origin = new URL(process.argv[2] ?? 'http://127.0.0.1:4174/');
if (origin.protocol !== 'http:' || !['127.0.0.1', 'localhost', '[::1]'].includes(origin.hostname)) {
  throw new Error('A local loopback prototype server is required.');
}

const response = await fetch(new URL('/api/native-save/import', origin), {
  method: 'POST',
  headers: { Origin: origin.origin },
  cache: 'no-store',
});
if (!response.ok) throw new Error(`Native save import endpoint returned HTTP ${response.status}.`);

const payload = await response.json();
if (!payload?.game || !payload?.report || !payload?.archive) {
  throw new Error('Native save import endpoint returned an incomplete projection.');
}

const archiveRecordCount = Object.values(payload.archive).reduce((total, table) => (
  total + (Array.isArray(table?.records) ? table.records.length : 0)
), 0);
const nativePersonScalarKnownness = {
  rows_checked: payload.game.disciples.length,
  family_known: 0,
  family_value_matches_source: 0,
  level_known: 0,
  level_values_match_source: 0,
  supported_sex_knownness_matches_source: 0,
  mismatches: 0,
};
for (const person of payload.game.disciples) {
  const source = person.nativeImportedRecord;
  const sourceFamiValid = Number.isInteger(source?._fami)
    && source._fami >= -0x80000000 && source._fami <= 0x7fffffff;
  const familyMatches = sourceFamiValid && person.nativeFamiKnown === true
    && person.fami === source._fami;
  const sourceLevelValid = Number.isInteger(source?._level_l) && source._level_l >= 0
    && Number.isInteger(source?._level_s) && source._level_s >= 0;
  const levelMatches = sourceLevelValid && person.nativeLevelKnown === true
    && person.nativeLevelL === source._level_l && person.nativeLevelS === source._level_s;
  const supportedSourceSex = source?._sex === 3 || source?._sex === 4;
  const sexMatches = Number.isInteger(source?._sex)
    && person.nativeSexCode === source._sex
    && person.nativeSexKnown === supportedSourceSex
    && person.sexCode === (supportedSourceSex ? source._sex : null);
  if (person.nativeFamiKnown === true) nativePersonScalarKnownness.family_known += 1;
  if (familyMatches) nativePersonScalarKnownness.family_value_matches_source += 1;
  if (person.nativeLevelKnown === true) nativePersonScalarKnownness.level_known += 1;
  if (levelMatches) nativePersonScalarKnownness.level_values_match_source += 1;
  if (sexMatches) nativePersonScalarKnownness.supported_sex_knownness_matches_source += 1;
  if (!familyMatches || !levelMatches || !sexMatches) nativePersonScalarKnownness.mismatches += 1;
}
const peopleWithFiniteExpSpeed = payload.game.disciples.filter((person) => (
  Number.isFinite(person.nativeExpSpeed)
)).length;
const nativeEquipmentFacesByCategory = payload.game.nativeEquipmentFacesByCategory ?? {};
const nativeEquipmentFaceCategoryCounts = {};
let importedNativeEquipmentFaceCount = 0;
let nativeEquipmentFaceVectorsValid = true;
for (const [categoryText, facesById] of Object.entries(nativeEquipmentFacesByCategory)) {
  const categoryId = Number(categoryText);
  const faces = facesById && typeof facesById === 'object' && !Array.isArray(facesById) ? facesById : {};
  nativeEquipmentFaceCategoryCounts[categoryText] = Object.keys(faces).length;
  for (const [nativeIdText, face] of Object.entries(faces)) {
    const nativeId = Number(nativeIdText);
    importedNativeEquipmentFaceCount += 1;
    if (!Number.isSafeInteger(categoryId) || categoryId < 0 || categoryId > 4
      || !Number.isSafeInteger(nativeId) || String(nativeId) !== nativeIdText
      || !isValidNativeEquipmentFaceVector(face, nativeId)) {
      nativeEquipmentFaceVectorsValid = false;
      continue;
    }
    try {
      nativePersonFaceLayers(face, 100, { allowMissingCloth: true });
    } catch {
      nativeEquipmentFaceVectorsValid = false;
    }
  }
}
const nativeEquipmentFaceReportCount = payload.report.nativeEquipmentFacesImported;
const nativeEquipmentFaceCountMatches = Number.isInteger(nativeEquipmentFaceReportCount)
  && importedNativeEquipmentFaceCount === nativeEquipmentFaceReportCount;
const valid = isValidGameSave(payload.game)
  && payload.report.peopleRejected === 0
  && nativePersonScalarKnownness.mismatches === 0
  && nativeEquipmentFaceVectorsValid
  && nativeEquipmentFaceCountMatches;
const result = {
  schema_version: 1,
  status: valid
    ? 'PASS_READ_ONLY_CURRENT_INSTALLED_SAVE_CONVERSION_AND_EQUIPMENT_FACE_RENDER_VALIDATION'
    : 'FAIL_CURRENT_INSTALLED_SAVE_OR_EQUIPMENT_FACE_VALIDATION',
  checked_at: new Date().toISOString(),
  target: { application: '/Applications/建立门派.app', version: payload.report.sourceBuild ?? null },
  endpoint: new URL('/api/native-save/import', origin).href,
  http_status: response.status,
  game_save_valid: valid,
  people_imported: payload.report.peopleImported,
  people_rejected: payload.report.peopleRejected,
  native_person_scalar_knownness: nativePersonScalarKnownness,
  people_with_finite_imported_expspeed: peopleWithFiniteExpSpeed,
  dead_people_archived: payload.report.deadPeopleArchived,
  history_records_archived: payload.report.historyRecordsArchived,
  books_imported: payload.report.booksImported,
  legacy_records_imported: payload.report.legacyRecordsImported,
  equipment_imported: payload.report.equipmentImported,
  equipment_available: payload.report.equipmentAvailable,
  native_equipment_faces: {
    tables_available: payload.report.nativeEquipmentFaceTablesAvailable,
    records_available: payload.report.nativeEquipmentFacesAvailable,
    unique_vectors_imported: nativeEquipmentFaceReportCount,
    imported_vectors_by_category: nativeEquipmentFaceCategoryCounts,
    duplicate_rows_collapsed: payload.report.nativeEquipmentFaceDuplicateRowsCollapsed,
    conflicting_ids_skipped: payload.report.nativeEquipmentFaceConflictIdsSkipped,
    orphan_rows_skipped: payload.report.nativeEquipmentFaceOrphanRowsSkipped,
    invalid_rows_skipped: payload.report.nativeEquipmentFaceInvalidRowsSkipped,
    map_count_matches_report: nativeEquipmentFaceCountMatches,
    all_vectors_validate_and_render: nativeEquipmentFaceVectorsValid,
  },
  decoded_tables: payload.report.decodedTables,
  decoded_maps: payload.report.decodedMaps,
  archive_record_count: archiveRecordCount,
  archive_stored: payload.report.archiveStored,
  verifier_side_effects: {
    writes_to_installed_save: false,
    writes_to_browser_storage: false,
    emits_uuid_or_person_values: false,
  },
  limitations: [
    'The loopback endpoint returns a projection; browser persistence is performed only by a separate UI confirmation action.',
    'This verifies one installed snapshot and local validation, not original-app reload acceptance or complete gameplay equivalence.',
  ],
  privacy: 'Only table aggregates, category counts, validation status, and endpoint metadata are written; native person and equipment IDs and vector values are omitted.',
};
const evidencePath = fileURLToPath(new URL('../research/evidence/native-save-equipment-faces-current-import-20261029.json', import.meta.url));
result.evidence = 'research/evidence/native-save-equipment-faces-current-import-20261029.json';
writeFileSync(evidencePath, `${JSON.stringify(result, null, 2)}\n`);
process.stdout.write(`${JSON.stringify(result, null, 2)}\n`);
if (!valid) process.exitCode = 1;
