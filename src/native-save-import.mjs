import {
  allocateNativePersonIdFromSet, createGame, isValidGameSave, NATIVE_AGE_TICKS_PER_YEAR, NATIVE_BOOK_WRITE_XUNS, NATIVE_FIGHT_TARGET_COUNT,
  NATIVE_PERSON_LIMIT,
  NATIVE_XUNS_PER_YEAR,
  NATIVE_EQUIPMENT_SLOT_COUNT, refreshNativeBookEffectsForPerson,
  isValidNativeEquipmentFaceVector, isValidNativePersonHistoryRecord,
} from './game.mjs';
import {
  ENEMIES, EQUIPMENT_CATEGORIES, EQUIPMENT_TIERS, LINGGEN_GRADES, NATIVE_FIGHT_REWARD_LEDGER_KEYS, NATIVE_GAME_TABLES,
  NATIVE_GAME_SPEEDS, NATIVE_ROOT_EFFECT_LENGTH, NATIVE_STATIC_FIELD_CANDIDATES, REALM_STAGES, REALMS,
} from './data.mjs';
import { getNativeJobRole, isNativePeakMasterCode, decodeNativeWorkRoleCode } from './native-roles.mjs';
import { nativeArchiveHistoryHeader, nativeArchivePersonalHistoryRecord } from './native-archive-view.mjs';

const CONDITION_LENGTHS = [2, 8, 8, 9, 6];
const CONDITION_KEYS = ['c0', 'c1', 'c2', 'c3', 'c4'];
const isObject = (value) => value !== null && typeof value === 'object' && !Array.isArray(value);
const isFinite = (value) => typeof value === 'number' && Number.isFinite(value);
const isInt32 = (value) => Number.isInteger(value) && value >= -0x80000000 && value <= 0x7fffffff;
const integerOr = (value, fallback) => Number.isInteger(value) ? value : fallback;
const boundedInteger = (value, min, max, fallback) => Number.isInteger(value) && value >= min && value <= max ? value : fallback;
const nonnegative = (value) => isFinite(value) ? Math.max(0, value) : 0;
const NATIVE_RELATIONSHIP_ID_FIELDS = Object.freeze(['par0', '_partner0', 'master', 'father', 'mother', 'partner', 'enemy0']);
const NATIVE_RELATIONSHIP_LIST_FIELDS = Object.freeze(['children', 'friends', 'refriends', 'enemy', 'apprentices']);

function hasCompleteNativeRelationships(person) {
  return NATIVE_RELATIONSHIP_ID_FIELDS.every((field) => isInt32(person?.[field]) && person[field] >= -1)
    && NATIVE_RELATIONSHIP_LIST_FIELDS.every((field) => Array.isArray(person?.[field])
      && person[field].every((id) => isInt32(id) && id >= 0)
      && new Set(person[field]).size === person[field].length);
}

function records(decoded, tableName) {
  const table = decoded?.tables?.[tableName];
  if (!Array.isArray(table?.records)) throw new TypeError(`Native save is missing the ${tableName} table.`);
  return table.records;
}

function nativeAppearanceByPersonId(decoded) {
  const rows = decoded?.tables?.persons_face?.records;
  if (!Array.isArray(rows)) {
    return {
      appearances: new Map(), rawVectors: new Map(), sourceFaceIds: new Set(),
      duplicateRowsCollapsed: 0, invalidRowsSkipped: 0,
    };
  }

  const vectorsByNativeId = new Map();
  let duplicateRowsCollapsed = 0;
  let invalidRowsSkipped = 0;
  for (const row of rows) {
    const vector = row?.re;
    if (vector == null) {
      const error = new TypeError('Native persons_face row has no appearance vector.');
      error.name = 'NullReferenceException';
      throw error;
    }
    if (!Array.isArray(vector)) {
      throw new TypeError('Native persons_face appearance vector is not an array.');
    }
    if (vector.length === 0) {
      const error = new RangeError('Native persons_face appearance vector has no slot-0 ID.');
      error.name = 'IndexOutOfRangeException';
      throw error;
    }
    if (!isInt32(vector[0]) || vector[0] < 0) {
      invalidRowsSkipped += 1;
      continue;
    }
    const id = vector[0];
    if (vectorsByNativeId.has(id)) duplicateRowsCollapsed += 1;
    // root.loadgame stores persons_face rows in dns.personsface[id]; preserve
    // the final vector even when it is malformed so it correctly shadows any
    // earlier vector for that ID before the prototype validates the renderer input.
    vectorsByNativeId.set(id, vector);
  }

  const appearances = new Map();
  const rawVectors = new Map();
  for (const [id, vector] of vectorsByNativeId) {
    rawVectors.set(id, [...vector]);
    if (vector.length === 22 && vector.every(isInt32) && (vector[1] === 3 || vector[1] === 4)) {
      appearances.set(id, [...vector]);
    } else {
      invalidRowsSkipped += 1;
    }
  }
  return {
    appearances,
    rawVectors,
    sourceFaceIds: new Set(vectorsByNativeId.keys()),
    duplicateRowsCollapsed,
    invalidRowsSkipped,
  };
}

function mapObject(map) {
  return map instanceof Map ? Object.fromEntries(map) : {};
}

function nativeWritingProgress(source) {
  // A missing serialized Int32 has its native zero default. Present counters
  // outside the ordinary between-ticks range cannot be projected losslessly.
  const progress = source._writenum === undefined ? 0 : source._writenum;
  if (!Number.isInteger(progress) || progress < 0 || progress >= NATIVE_BOOK_WRITE_XUNS) {
    throw new TypeError(`Native person ${source.id} writing progress is outside the supported range.`);
  }
  return progress;
}

function nativeConditions(source) {
  if (!isObject(source)) throw new TypeError('Native record is missing its condition object.');
  const result = {};
  for (let index = 0; index < CONDITION_KEYS.length; index += 1) {
    const key = CONDITION_KEYS[index];
    const values = source[key];
    if (!Array.isArray(values) || values.length !== CONDITION_LENGTHS[index]
      || !values.every((value) => Number.isInteger(value) && value >= -0x80000000 && value <= 0x7fffffff)) {
      throw new TypeError(`Native record has an invalid ${key} condition vector.`);
    }
    result[key] = [...values];
  }
  return result;
}

function effectVector(source, label) {
  if (!Array.isArray(source) || source.length !== 11 || !source.every(isFinite)) {
    throw new TypeError(`Native ${label} effect vector must contain eleven finite values.`);
  }
  return [...source];
}

function jobForNativeCode(code) {
  const role = getNativeJobRole(code);
  if (isNativePeakMasterCode(code)) return 'peak-master';
  return role?.jobId ?? 'cultivate';
}

function displayName(record, id) {
  const given = typeof record?.namel === 'string' ? record.namel : '';
  const family = typeof record?.namef === 'string' ? record.namef : '';
  return `${given}${family}` || `未命名人物 #${id}`;
}

function makeNativeWorkRosterCounts(people, ints = {}) {
  const counts = Object.fromEntries(['herbs', 'mining', 'alchemy', 'forge'].map((job) => [job, Object.fromEntries(Array.from({ length: 10 }, (_, index) => [String(index), 0]))]));
  for (const person of people) {
    const role = getNativeJobRole(person.nativeJob);
    const path = decodeNativeWorkRoleCode(person.nativeJob);
    if (role?.rank !== 'assistant' || path?.kind !== 'target-person' || !counts[role.jobId]) continue;
    const key = String(path.targetIndex);
    counts[role.jobId][key] = Math.max(counts[role.jobId][key], path.personIndex + 1);
  }
  // retarspeed iterates the saved work{type}tar{slot}lv bound. Inferring it
  // from active _job codes loses trailing empty slots and changes the native
  // loop after import, so the integer map is authoritative when present.
  const workTypes = { herbs: 3, mining: 4, alchemy: 5, forge: 6 };
  for (const [jobId, workType] of Object.entries(workTypes)) {
    for (let targetIndex = 0; targetIndex < 10; targetIndex += 1) {
      const key = `work${workType}tar${targetIndex}lv`;
      const savedBound = ints[key];
      if (Number.isSafeInteger(savedBound) && savedBound >= 0 && savedBound <= 10) {
        counts[jobId][String(targetIndex)] = savedBound;
      }
    }
  }
  return counts;
}

function importEquipment(decoded, peopleRecords) {
  const slotReferences = new Set();
  for (const person of peopleRecords) {
    if (!Array.isArray(person.equip) || person.equip.length !== 5) continue;
    person.equip.forEach((id, categoryId) => {
      if (Number.isInteger(id) && id >= 0) slotReferences.add(`${categoryId}:${id}`);
    });
  }

  const selected = [];
  const allCounts = [];
  let duplicateRowsCollapsed = 0;
  let invalidRows = 0;
  for (let categoryId = 0; categoryId < EQUIPMENT_CATEGORIES.length; categoryId += 1) {
    const rows = records(decoded, `equips${categoryId}_n_value`);
    allCounts.push(rows.length);
    const itemsByNativeId = new Map();
    for (const item of rows) {
      if (!Number.isInteger(item?.id)) {
        invalidRows += 1;
        continue;
      }
      if (itemsByNativeId.has(item.id)) duplicateRowsCollapsed += 1;
      // root.loadgame assigns equipment rows into the category dictionary by
      // native ID. Preserve the dictionary's last-write-wins behavior when a
      // serialized table contains duplicate IDs.
      itemsByNativeId.set(item.id, item);
    }
    for (const item of itemsByNativeId.values()) selected.push({ categoryId, item });
  }

  const sourceIdToLocalId = new Map();
  const equipment = selected.map(({ categoryId, item }, index) => {
    const localId = index + 1;
    sourceIdToLocalId.set(`${categoryId}:${item.id}`, localId);
    const category = EQUIPMENT_CATEGORIES[categoryId];
    const rawType = integerOr(item.type1, 0);
    const subtypeId = Math.max(0, Math.min(category.subtypes.length - 1, rawType));
    const rawLevel = integerOr(item.level, 0);
    const level = boundedInteger(rawLevel, 0, EQUIPMENT_TIERS.length - 1, 0);
    const effects = effectVector(item.effect, `equipment ${categoryId}`);
    const cond = nativeConditions(item.cond);
    const rawOwner = integerOr(item._owner, -1);
    return {
      id: localId,
      name: typeof item._name === 'string' && item._name.trim() ? item._name : `原生法器 #${item.id}`,
      nativeName: typeof item._name === 'string' ? item._name : null,
      nativeNameKnown: typeof item._name === 'string' && item._name.length > 0,
      kind: category.name,
      subtype: category.subtypes[subtypeId],
      attack: effects[3],
      hp: 0,
      cultivation: 0,
      effects,
      effectKeys: effects.flatMap((value, effectIndex) => value !== 0 ? [effectIndex] : []),
      tier: EQUIPMENT_TIERS[level],
      categoryId,
      subtypeId,
      nativeType1: boundedInteger(rawType, 0, 5, undefined),
      forgeLevel: level,
      level,
      nativeId: item.id,
      maker: integerOr(item.maker, -1),
      nativeConditionC1: cond.c1,
      nativeConditions: cond,
      nativeOwner: rawOwner >= -2 ? rawOwner : -1,
      nativeOwnerRaw: rawOwner,
      nativeOwnerKnown: true,
      mar: Boolean(item.mar),
      nativeMarKnown: typeof item.mar === 'boolean',
      soulb: Boolean(item.soulb),
      soul: integerOr(item.soul, 0),
      facekey: Array.isArray(item.facekey) ? [...item.facekey] : [],
      facevalue: Array.isArray(item.facevalue) ? [...item.facevalue] : [],
    };
  });

  const allCount = allCounts.reduce((sum, count) => sum + count, 0);
  return {
    equipment,
    sourceIdToLocalId,
    allCount,
    referencedCount: slotReferences.size,
    duplicateRowsCollapsed,
    invalidRows,
  };
}

export function importNativeEquipmentFaces(decoded, equipment) {
  const nativeEquipmentFacesByCategory = Object.fromEntries(
    EQUIPMENT_CATEGORIES.map(({ id }) => [String(id), {}]),
  );
  const equipmentIdsByCategory = new Map(EQUIPMENT_CATEGORIES.map(({ id }) => [
    id,
    new Set(equipment.filter((item) => item.categoryId === id && Number.isInteger(item.nativeId))
      .map((item) => item.nativeId)),
  ]));
  const metadata = {
    nativeEquipmentFaceTablesAvailable: 0,
    nativeEquipmentFacesAvailable: 0,
    nativeEquipmentFacesImported: 0,
    nativeEquipmentFaceDuplicateRowsCollapsed: 0,
    nativeEquipmentFaceConflictIdsSkipped: 0,
    nativeEquipmentFaceOrphanRowsSkipped: 0,
    nativeEquipmentFaceInvalidRowsSkipped: 0,
  };

  for (const { id: categoryId } of EQUIPMENT_CATEGORIES) {
    const rows = decoded?.tables?.[`equips${categoryId}_face`]?.records;
    if (!Array.isArray(rows)) continue;
    metadata.nativeEquipmentFaceTablesAvailable += 1;
    metadata.nativeEquipmentFacesAvailable += rows.length;
    const vectorsById = new Map();
    for (const row of rows) {
      const vector = row?.re;
      const nativeId = vector?.[0];
      if (!Array.isArray(vector) || !Number.isInteger(nativeId) || nativeId < 0) {
        metadata.nativeEquipmentFaceInvalidRowsSkipped += 1;
        continue;
      }
      const prior = vectorsById.get(nativeId);
      if (prior) metadata.nativeEquipmentFaceDuplicateRowsCollapsed += 1;
      if (!isValidNativeEquipmentFaceVector(vector, nativeId)) {
        metadata.nativeEquipmentFaceInvalidRowsSkipped += 1;
      }
      vectorsById.set(nativeId, { vector, rowCount: (prior?.rowCount ?? 0) + 1 });
    }

    for (const [nativeId, { vector, rowCount }] of vectorsById) {
      // root.loadgame assigns each category's equipsface record by native ID.
      // The last record owns the dictionary key even when vectors conflict.
      if (!isValidNativeEquipmentFaceVector(vector, nativeId)) continue;
      if (!equipmentIdsByCategory.get(categoryId).has(nativeId)) {
        metadata.nativeEquipmentFaceOrphanRowsSkipped += rowCount;
        continue;
      }
      nativeEquipmentFacesByCategory[String(categoryId)][String(nativeId)] = [...vector];
      metadata.nativeEquipmentFacesImported += 1;
    }
  }

  return { nativeEquipmentFacesByCategory, metadata };
}

function importBooks(decoded) {
  const rows = records(decoded, 'books_n_value');
  const booksByNativeId = new Map();
  for (const book of rows) {
    if (!Number.isInteger(book?.id) || book.id < 0) throw new TypeError('Native book record has an invalid ID.');
    // root.loadgame writes each saved book into dns.books through the same
    // dictionary indexer used for equipment. Repeated IDs replace the earlier
    // value; addbookeff must see only that final record, not both serialized rows.
    booksByNativeId.set(book.id, book);
  }
  return [...booksByNativeId.values()].map((book) => {
    const effect = effectVector(book.effect, 'book');
    return {
      id: book.id,
      name: typeof book._name === 'string' && book._name.trim() ? book._name : `原生典籍 #${book.id}`,
      cultivation: 0,
      effects: [0, 0, 0],
      description: '原生條件與 11 格效果索引已匯入，條件相符時依原生流程重算人物效果；索引名稱尚未逐項還原。',
      nativeImportedRecord: {
        nativeId: book.id,
        authorId: integerOr(book.author, -1),
        conditions: nativeConditions(book.cond),
        effect,
      },
    };
  });
}

function importLegacyRecords(decoded) {
  const rows = records(decoded, 'legacys_n_value');
  const legaciesByNativeId = new Map();
  rows.forEach((legacy, index) => {
    // root.loadgame assigns legacies into dns.legacys by ID. Keep malformed
    // rows distinct for the existing projection path, while valid repeated
    // IDs follow Dictionary.set_Item's last-write-wins behavior.
    const key = Number.isInteger(legacy?.id) ? `id:${legacy.id}` : `row:${index}`;
    legaciesByNativeId.set(key, legacy);
  });
  return {
    records: [...legaciesByNativeId.values()].map((legacy) => ({
      id: legacy.id,
      // legacy.get_name lazily fills an empty _name from cond.c1/c4. Preserve an
      // already materialized native name instead of discarding it on import.
      name: typeof legacy._name === 'string' ? legacy._name : '',
      cond: nativeConditions(legacy.cond),
      effect: effectVector(legacy.effect, 'legacy'),
    })),
    duplicateRowsCollapsed: rows.length - legaciesByNativeId.size,
  };
}

function hasKnownNativeEquipmentSlot4(source, equipmentByNativeId, equipmentByLocalId) {
  if (!Array.isArray(source?.equip) || source.equip.length !== 5) return false;
  const nativeEquipmentId = source.equip[4];
  if (nativeEquipmentId === -1) return true;
  if (!Number.isInteger(nativeEquipmentId) || nativeEquipmentId < 0) return false;
  const localEquipmentId = equipmentByNativeId.get(`4:${nativeEquipmentId}`);
  if (!Number.isInteger(localEquipmentId)) return false;
  const equipment = equipmentByLocalId.get(localEquipmentId);
  // The ccond evidence reads the fifth equipped object's Int32 at +0x30.
  // type1 is the best-supported field mapping for that offset; its product-level
  // meaning remains inferred and is not used in the UI label.
  return Number.isInteger(equipment?.nativeType1);
}

function knownNativeEquipmentSlots(source, equipmentByNativeId) {
  if (!Array.isArray(source?.equip) || source.equip.length !== NATIVE_EQUIPMENT_SLOT_COUNT) {
    return Array(NATIVE_EQUIPMENT_SLOT_COUNT).fill(false);
  }
  return source.equip.map((nativeId, categoryId) => nativeId === -1
    || (Number.isInteger(nativeId) && nativeId >= 0
      && equipmentByNativeId.has(`${categoryId}:${nativeId}`)));
}

function refreshImportedNativeBookEffects(people, game) {
  const summary = {
    refreshedPeople: 0,
    unresolvedPeople: 0,
    eligibleBookApplications: 0,
    conditionMismatches: 0,
  };
  for (const person of people) {
    const result = refreshNativeBookEffectsForPerson(game, person);
    if (result.status !== 'applied') {
      summary.unresolvedPeople += 1;
      continue;
    }
    summary.refreshedPeople += 1;
    for (const bookResult of result.bookResults) {
      if (bookResult.status === 'applied') summary.eligibleBookApplications += 1;
      else if (bookResult.status === 'condition-mismatch') summary.conditionMismatches += 1;
    }
  }
  return summary;
}

function validLivePersonRecord(person) {
  if (!isObject(person) || !Number.isInteger(person.id) || !Number.isInteger(person._level_l)
    || !Number.isInteger(person._level_s) || !Number.isInteger(person._linggen)
    || !Number.isInteger(person._job) || !Number.isInteger(person._sex)) return false;
  if (person._level_l < 0 || person._level_l >= REALMS.length
    || person._level_s < 0 || person._level_s >= (REALM_STAGES[person._level_l]?.length ?? 0)
    || person._linggen < 0 || person._linggen >= LINGGEN_GRADES.length) return false;
  return ['_atk', 'atkmax', '_exp', '_feel', '_age', '_agecount', '_agedrug', '_dan', '_eventtime', 'eventnum']
    .every((key) => isFinite(person[key]));
}

function nativeLoadRepairPlan(importedPersonIdsInOrder, allSourceRowsLive) {
  if (!Array.isArray(importedPersonIdsInOrder) || importedPersonIdsInOrder.length === 0) {
    throw new TypeError('Native load repair requires at least one imported person.');
  }
  if (importedPersonIdsInOrder.some((id) => !isInt32(id))) {
    throw new TypeError('Native load repair person IDs must be signed 32-bit integers.');
  }

  const existingIds = new Set(importedPersonIdsInOrder);
  const maxExistingPersonId = importedPersonIdsInOrder.reduce(
    (maximum, id) => (id >= 0 ? Math.max(maximum, id) : maximum),
    0,
  );
  const nonnegativeIdsAtOrBelowMax = importedPersonIdsInOrder.filter(
    (id) => id >= 0 && id <= maxExistingPersonId,
  ).length;
  const missingCount = maxExistingPersonId + 1 - nonnegativeIdsAtOrBelowMax;
  if (!Number.isSafeInteger(missingCount) || missingCount < 0
    || importedPersonIdsInOrder.length + missingCount > NATIVE_PERSON_LIMIT) {
    throw new RangeError('Native sparse load repair exceeds the supported person limit.');
  }

  const missingTargetIds = [];
  const creatorIdsInOrder = [];
  const currentIds = new Set(importedPersonIdsInOrder);
  for (let targetId = 0; targetId <= maxExistingPersonId; targetId += 1) {
    if (existingIds.has(targetId)) continue;
    const creatorId = allocateNativePersonIdFromSet(currentIds);
    if (creatorId === null || currentIds.has(targetId) || creatorId === targetId) {
      throw new RangeError('Native sparse load repair cannot allocate a creator ID.');
    }
    missingTargetIds.push(targetId);
    creatorIdsInOrder.push(creatorId);
    // root.loadgame removes the temporary creator key after inserting the
    // target key, so the next root.creatperson starts from the incremented
    // Dictionary.Count with only the target key left in the active map.
    currentIds.add(targetId);
  }

  return {
    status: missingTargetIds.length === 0
      ? 'not-required'
      : allSourceRowsLive ? 'pending' : 'unresolved',
    ...(missingTargetIds.length > 0 && !allSourceRowsLive
      ? { reason: 'source-live-person-rows-not-proven-live' }
      : {}),
    build: '1.368/4',
    creatorType: 3,
    creatorLevel: 1,
    maxExistingPersonId,
    sourcePersonIdsInOrder: [...importedPersonIdsInOrder],
    allSourceRowsLive: allSourceRowsLive === true,
    missingTargetIds,
    creatorIdsInOrder,
    expectedDictionaryIdsInOrder: [...importedPersonIdsInOrder, ...missingTargetIds],
    creatorFieldParity: missingTargetIds.length > 0 ? 'partial' : 'not-applicable',
  };
}

/** Convert decoded native tables/maps into the local playable save model. */
export function convertNativeSaveToGame(decoded) {
  const rawPeople = records(decoded, 'livepersons_n_value');
  const deadPeople = records(decoded, 'deadpersons_n_value');
  const validPeopleRows = rawPeople.filter(validLivePersonRecord);
  if (validPeopleRows.length !== rawPeople.length) throw new TypeError('Native live-person table contains unsupported records.');
  const peopleByNativeId = new Map();
  for (const person of validPeopleRows) {
    // root.loadgame writes live-person records into dns.persons by person ID
    // through Dictionary.set_Item. If a serialized table repeats an ID, the
    // later object replaces the prior dictionary value; it is not a load error.
    peopleByNativeId.set(person.id, person);
  }
  const importPeople = [...peopleByNativeId.values()];
  const duplicateLivePersonRowsCollapsed = validPeopleRows.length - importPeople.length;
  const importedPersonIdsInOrder = importPeople.map(({ id }) => id);
  const loadRepairPlan = nativeLoadRepairPlan(
    importedPersonIdsInOrder,
    validPeopleRows.every((person) => person._live === true),
  );
  const importedPersonIdSet = new Set(importedPersonIdsInOrder);
  // Native Dictionary.set_Item uses TryInsert(OverwriteExisting). When a
  // repeated ID is found, the pinned target-build path replaces that existing
  // Entry's value in place; it does not allocate a new Entry slot. Map.set has
  // the same first-slot/last-value behavior, so repeated rows do not invalidate
  // enumeration provenance when the unique live IDs are dense and skip repair.
  const denseZeroBasedLivePersonIds = validPeopleRows.every((person) => person._live === true)
    && importedPersonIdsInOrder.length > 0
    && importedPersonIdSet.size === importedPersonIdsInOrder.length
    && importedPersonIdsInOrder.every((id) => Number.isInteger(id)
      && id >= 0 && id < importedPersonIdsInOrder.length)
    && Array.from({ length: importedPersonIdsInOrder.length }, (_, id) => id)
      .every((id) => importedPersonIdSet.has(id));
  const persons0OrderProvenance = denseZeroBasedLivePersonIds
    ? {
      status: 'proven',
      build: '1.368/4',
      reason: 'dense-zero-based-live-person-ids-skip-load-repair',
      importedPersonIdsInOrder,
    }
    : {
      status: 'unknown',
      build: '1.368/4',
      reason: duplicateLivePersonRowsCollapsed > 0
        ? 'duplicate-live-person-rows'
        : validPeopleRows.some((person) => person._live !== true)
          ? 'live-person-table-contains-non-live-record'
          : 'person-ids-not-dense-zero-based',
    };
  if (importPeople.length === 0 || importPeople.length > NATIVE_PERSON_LIMIT) throw new RangeError('Native live-person count is outside the supported import range.');

  const {
    equipment,
    sourceIdToLocalId,
    allCount: allEquipmentCount,
    referencedCount,
    duplicateRowsCollapsed: equipmentDuplicateRowsCollapsed,
    invalidRows: equipmentUnimported,
  } = importEquipment(decoded, importPeople);
  const { nativeEquipmentFacesByCategory, metadata: nativeEquipmentFaceMetadata } = importNativeEquipmentFaces(decoded, equipment);
  const {
    appearances: appearancesByPersonId,
    rawVectors: rawFaceVectorsByPersonId,
    sourceFaceIds: sourceFaceIdsByPersonId,
    duplicateRowsCollapsed: nativeAppearanceVectorDuplicateRowsCollapsed,
    invalidRowsSkipped: nativeAppearanceVectorInvalidRowsSkipped,
  } = nativeAppearanceByPersonId(decoded);
  const equipmentByNativeId = sourceIdToLocalId;
  const equipmentByLocalId = new Map(equipment.map((item) => [item.id, item]));
  const people = importPeople.map((source) => {
    const id = source.id;
    const nativeJob = source._job;
    const nativeEffects = [source._effect0, source._effect1, source._effect2].map((effect, index) => effectVector(effect, `person ${index}`));
    const nativeLinggenDataKnown = Number.isInteger(source._linggen)
      && source._linggen >= 0 && source._linggen < LINGGEN_GRADES.length
      && Array.isArray(source.lgs) && source.lgs.length === 8
      && source.lgs.every((flag) => typeof flag === 'boolean');
    const lgs = Array.isArray(source.lgs) && source.lgs.length === 8
      ? source.lgs.map((flag) => typeof flag === 'boolean' ? flag : false)
      : Array(8).fill(false);
    const sexCode = source._sex === 3 || source._sex === 4 ? source._sex : null;
    const equipmentIds = Array.from({ length: 5 }, (_, categoryId) => {
      const nativeId = source.equip?.[categoryId];
      return Number.isInteger(nativeId) && nativeId >= 0
        ? equipmentByNativeId.get(`${categoryId}:${nativeId}`) ?? null
        : null;
    });
    const nativeEquipmentSlot4Known = hasKnownNativeEquipmentSlot4(source, equipmentByNativeId, equipmentByLocalId);
    const maxAttack = Math.max(1, Number(source.atkmax) || 1);
    const attack = Number(source._atk) || 0;
    const eventTime = boundedInteger(source._eventtime, 0, 0x7fffffff, 0);
    // person..ctor uses -1 for an unscheduled event. Preserve that sentinel
    // when importing native saves instead of normalizing it to event 0.
    const eventNum = boundedInteger(source.eventnum, -1, 0x7fffffff, -1);
    const person = {
      id,
      name: displayName(source, id),
      realm: source._level_l,
      layer: source._level_s,
      exp: source._exp,
      linggen: LINGGEN_GRADES[source._linggen],
      linggenId: source._linggen,
      color: sexCode === 3 ? 'rose' : sexCode === 4 ? 'blue' : 'green',
      // The playable model requires integer tag IDs. Keep only values that
      // can be represented locally; nativeImportedRecord and the separately
      // returned decoded archive retain the untouched source field. The
      // nativeTagsKnown marker below remains false for any malformed list.
      tags: Array.isArray(source.tags) ? source.tags.filter(isInt32) : [],
      nativeTagsKnown: Array.isArray(source.tags) && source.tags.every(isInt32),
      feel: source._feel,
      ...(isInt32(source._fu) ? { fu: source._fu, nativeFuKnown: true } : { nativeFuKnown: false }),
      job: jobForNativeCode(nativeJob),
      nativeJob,
      guest: Boolean(source._guest),
      isPet: Boolean(source.ispet),
      leave: Boolean(source._leave),
      onevent: Boolean(source.onevent),
      fly: Boolean(source._fly),
      alive: Boolean(source._live),
      nativeLiveKnown: typeof source._live === 'boolean' || source._live === 0 || source._live === 1,
      nativeOneventKnown: typeof source.onevent === 'boolean' || source.onevent === 0 || source.onevent === 1,
      nativeOverviewEligibilityKnown: ['_live', 'ispet', '_guest', '_fly', '_leave']
        .every((field) => typeof source[field] === 'boolean' || source[field] === 0 || source[field] === 1),
      nomoney: Boolean(source.nomoney),
      age: Math.max(0, Math.trunc(source._age)),
      agecount: boundedInteger(source._agecount, 0, 0x7fffffff, NATIVE_AGE_TICKS_PER_YEAR),
      agedrug: boundedInteger(source._agedrug, 0, 0x7fffffff, 0),
      eventTime,
      eventNum,
      attack,
      maxAttack,
      nativeMaxAttackExact: true,
      hp: maxAttack,
      maxHp: maxAttack,
      injury: attack < maxAttack ? 1 : 0,
      dan: Number(source._dan),
      partnerId: Number.isInteger(source.partner) && source.partner >= 0 ? source.partner : null,
      nativePartnerKnown: Number.isInteger(source.partner),
      // Do not turn omitted or malformed relationship collections into known
      // empty lists. Several native rules (including live-apprentice caps and
      // death/exile fallout) branch on this completeness marker.
      nativeRelationshipsKnown: sexCode !== null && hasCompleteNativeRelationships(source),
      nativePar0Known: isInt32(source.par0) && source.par0 >= -1,
      nativeEnemy0Known: isInt32(source.enemy0) && source.enemy0 >= -1,
      // setmaster mutates the apprentices list independently of unrelated
      // relationship fields, so retain this list's knownness separately.
      nativeApprenticesKnown: Array.isArray(source.apprentices)
        && source.apprentices.every((id) => isInt32(id) && id >= 0),
      nativeChildrenKnown: Array.isArray(source.children)
        && source.children.every((id) => isInt32(id) && id >= 0),
      nativeMasterKnown: isInt32(source.master) && source.master >= -1,
      sexCode,
      nativeSexCode: source._sex,
      par0: integerOr(source.par0, -1),
      partner0: integerOr(source._partner0, -1),
      nativePartner0Known: isInt32(source._partner0) && source._partner0 >= -1,
      masterId: integerOr(source.master, -1),
      fatherId: integerOr(source.father, -1),
      motherId: integerOr(source.mother, -1),
      childrenIds: Array.isArray(source.children) ? source.children.filter((value) => Number.isInteger(value) && value >= 0) : [],
      enemy0: integerOr(source.enemy0, -1),
      fami: Number.isInteger(source._fami) ? source._fami : null,
      friends: Array.isArray(source.friends) ? source.friends.filter((value) => Number.isInteger(value) && value >= 0) : [],
      nativeFriendsKnown: Array.isArray(source.friends)
        && source.friends.every((value) => isInt32(value) && value >= 0),
      refriends: Array.isArray(source.refriends) ? source.refriends.filter((value) => Number.isInteger(value) && value >= 0) : [],
      enemies: Array.isArray(source.enemy) ? source.enemy.filter((value) => Number.isInteger(value) && value >= 0) : [],
      nativeEnemyListKnown: Array.isArray(source.enemy)
        && source.enemy.every((value) => isInt32(value) && value >= 0),
      apprenticeIds: Array.isArray(source.apprentices) ? source.apprentices.filter((value) => Number.isInteger(value) && value >= 0) : [],
      effects: nativeEffects,
      equipmentIds,
      techniqueId: null,
      nativeBookWriteProgress: nativeWritingProgress(source),
      nativeHistoryEvents: [],
      legacyPassed: false,
      legacy: [],
      nativeLegacyId: integerOr(source._legacy, -1),
      nativeLegacyIdKnown: Number.isInteger(source._legacy),
      nativeEffectsKnown: true,
      nativeNameParts: { namel: String(source.namel ?? ''), namef: String(source.namef ?? '') },
      nativeLinggenFlags: lgs,
      nativeLinggenDataKnown,
      // A missing serialized flags list is not proof that the person has no
      // flags; guest scheduling can branch on membership in this list.
      ...(Array.isArray(source.flags) && source.flags.every(isInt32) ? { nativeFlags: [...source.flags] } : {}),
      nativeLevelL: source._level_l,
      nativeLevelS: source._level_s,
      ...(isFinite(source._lvupsrate) ? { nativeLvupsrate: source._lvupsrate } : {}),
      nativeType1: boundedInteger(source.type1, 0, 8, 0),
      nativeFaceKey: Array.isArray(source.facekey) ? [...source.facekey] : [],
      nativeFaceValue: Array.isArray(source.facevalue) ? [...source.facevalue] : [],
      ...(isFinite(source._expspeed) ? { nativeExpSpeed: source._expspeed } : {}),
      nativeLvupTime: integerOr(source.lvuptime, 0),
      nativeWork: Array.isArray(source._work) ? [...source._work] : [],
      nativeLinggenWork: Array.isArray(source._lg_work) ? [...source._lg_work] : [],
      // A serialized empty list proves the author has no saved native books.
      // An absent field leaves the historical count unknown; do not turn it
      // into a known zero that can incorrectly pass the writer-limit gate.
      ...(Array.isArray(source.books) && source.books.every((id) => isInt32(id) && id >= 0)
        ? { nativeBookIds: [...source.books] } : {}),
      nativeBorn: Boolean(source.born),
      // Retain the exact source row so later local death-cache writes can
      // project confirmed fields back into the native archive view.
      nativeImportedRecord: JSON.parse(JSON.stringify(source)),
      ...(typeof source.onchange === 'boolean' ? { nativeOnChange: source.onchange } : {}),
      ...(typeof source.dojob1 === 'boolean' ? { nativeDojob1: source.dojob1 } : {}),
      nativeOnStar: Boolean(source._onstar),
      nativePetId: integerOr(source._pet, 0),
      nativePetIdKnown: Number.isInteger(source._pet),
      ...(appearancesByPersonId.has(id) ? {
        nativeAppearance: [...appearancesByPersonId.get(id)],
        nativeFaceSaveQueued: true,
      } : {}),
      nativeEquipmentSlot4Known,
      nativeEquipmentSlotsKnown: knownNativeEquipmentSlots(source, equipmentByNativeId),
    };
    return person;
  });

  const nativeHistoryRows = Array.isArray(decoded?.tables?.persons_log?.records)
    ? decoded.tables.persons_log.records : [];
  let historyRecordsImported = 0;
  const peopleById = new Map(people.map((person) => [person.id, person]));
  for (const [nativeHistorySequence, row] of nativeHistoryRows.entries()) {
    const header = nativeArchiveHistoryHeader(row);
    const person = header ? peopleById.get(header.personId) : null;
    if (!person) continue;
    // root.showinfo chooses the century window from the person's final source
    // history row, even when that row's formatter is not yet modeled.
    person.nativeHistoryLatestArchiveSequence = nativeHistorySequence;
    person.nativeHistoryLatestArchiveYear = header.nativeYear;
    const history = nativeArchivePersonalHistoryRecord(row);
    if (!history || !isValidNativePersonHistoryRecord(history)) continue;
    // Keep source order for each detail page and retain the original row in the
    // read-only archive. The row index also prevents archive export from
    // appending a second copy of an already archived event.
    person.nativeHistoryEvents.push({
      ...history,
      nativeHistorySequence,
      nativeImportedArchiveRowIndex: nativeHistorySequence,
    });
    historyRecordsImported += 1;
  }

  const ids = new Set(people.map(({ id }) => id));
  if (ids.size !== people.length) throw new TypeError('Native live-person IDs are not unique.');
  const maps = decoded?.maps ?? {};
  const nativeMaps = Object.fromEntries(['flags', 'floats0', 'floats', 'helps', 'ints', 'sf'].map((key) => [key, mapObject(maps[key])]));
  const floats = nativeMaps.floats;
  if (!Object.values(floats).every(isFinite)) throw new TypeError('Native float map contains non-finite values.');
  const ints = nativeMaps.ints;
  const time = Math.max(0, integerOr(ints.time, 0));
  const year = Math.floor(time / NATIVE_XUNS_PER_YEAR) + 1;
  const month = Math.floor((time % 36) / 3) + 1;
  const xun = (time % 3) + 1;
  const sectMasterId = Number.isInteger(ints.job1) && ids.has(ints.job1)
    ? ints.job1
    : (people.find((person) => person.nativeJob === 1)?.id ?? people[0].id);
  const game = createGame(typeof nativeMaps.helps.homename === 'string' ? nativeMaps.helps.homename : '原生宗門');
  game.sectName = typeof nativeMaps.helps.homename === 'string' && nativeMaps.helps.homename.trim()
    ? nativeMaps.helps.homename.trim().slice(0, 18)
    : '原生宗門';
  game.disciples = people;
  const nativeFaceSaveQueue = people.flatMap((person) => {
    if (person.nativeFaceSaveQueued === true && Array.isArray(person.nativeAppearance)) {
      return [{ personId: person.id, vector: [...person.nativeAppearance] }];
    }
    const rawVector = rawFaceVectorsByPersonId.get(person.id);
    if (rawVector) {
      // root.loadgame calls savenewface for every live person whose face key
      // exists. We preserve the call, but do not invent JsonUtility output for
      // a present vector that is outside the mapped 22-slot shape.
      return [{
        personId: person.id,
        serializationStatus: 'unresolved-native-face-vector-json',
        rawVector: [...rawVector],
      }];
    }
    // root.loadgame calls savenewface with TryGetValue's null out-vector when
    // no persons_face key exists. On this Unity build JsonUtility.ToJson(null)
    // resolves to the empty string, which savenewface appends to its List<String>.
    // Invalid vectors at an existing key remain unresolved; they are not misses.
    if (!sourceFaceIdsByPersonId.has(person.id)) {
      return [{ personId: person.id, serializedJson: '' }];
    }
    return [];
  });
  if (nativeFaceSaveQueue.length > 0) game.nativeFaceSaveQueue = nativeFaceSaveQueue;
  // Reserve sequence numbers for every source row, including rows that remain
  // archive-only, before new prototype events are generated.
  game.nativeHistorySequenceNext = nativeHistoryRows.length;
  game.nativeOrphanPersonFaceVectors = Object.fromEntries(
    [...rawFaceVectorsByPersonId]
      .filter(([personId]) => !ids.has(personId))
      .map(([personId, face]) => [String(personId), [...face]]),
  );
  game.sectMasterId = sectMasterId;
  // mydicint.get_Item returns Int64 zero for a missing key. ccrect1 tests the
  // full -1 sentinel, then passes the low Int32 to the person dictionary. An
  // existing selection is restored directly, without rerunning picker gates.
  const writerKeyPresent = Object.hasOwn(ints, 'writer');
  const sourceWriterValue = writerKeyPresent ? ints.writer : 0;
  if (!Number.isSafeInteger(sourceWriterValue)) throw new TypeError('Native writer reference is not an exact supported integer.');
  const requestedPersonId = sourceWriterValue === -1 ? null : sourceWriterValue | 0;
  const restoredWriter = requestedPersonId === null ? null : people.find((person) => person.id === requestedPersonId);
  game.bookWriterId = restoredWriter?.id ?? null;
  const bookWriting = {
    status: sourceWriterValue === -1 ? 'paused' : restoredWriter ? 'restored' : 'unresolved-writer',
    writerKeyPresent,
    sourceWriterValue,
    requestedPersonId,
    writerId: game.bookWriterId,
    writerName: restoredWriter?.name ?? null,
    progressRecords: people.length,
    progressingPeople: people.filter((person) => person.nativeBookWriteProgress > 0).length,
    defaultedProgressRecords: importPeople.filter((source) => source._writenum === undefined).length,
  };
  game.year = year;
  game.month = month;
  game.xun = xun;
  game.seasonCount = time;
  game.season = Math.floor((month - 1) / 3);
  const speed = [nativeMaps.sf.gamespeed, ints.gamespeed].find((value) =>
    Number.isInteger(value) && value >= 0 && value < NATIVE_GAME_SPEEDS.length);
  if (speed !== undefined) game.gameSpeedIndex = speed;
  game.nativeFloats = floats;
  game.nativeSaveMaps = nativeMaps;
  // root..ctor allocates a fresh zero-filled Single[11] for root.rooteffect.
  // loadgame restores sf but does not refresh this cache; the first processed
  // root.ctoday does so after its person-processing loop. See the pinned
  // constructor/load path and root.ctoday mapping in
  // research/evidence/native-root-effect-import-certainty-analysis.json.
  game.rootEffect = Array(NATIVE_ROOT_EFFECT_LENGTH).fill(0);
  game.nativeRootEffectKnown = true;
  game.nativeRootEffectInputsKnown = maps.sf instanceof Map;
  game.nativeRootEffectFormulaBlocked = false;
  // root.loadgame reaches preloopgame -> showlrect0 -> redate before the next
  // processed xun. Mirror that cache refresh from the imported time counter,
  // including when a legacy save omitted or retained a stale `year` entry.
  ints.year = year;
  game.nativeYearCache = year;
  game.nativeFightTargets = Array.from({ length: NATIVE_FIGHT_TARGET_COUNT }, (_, index) => nativeMaps.flags[`fighttar${index}`] === true);
  const importedFightbar = ints.fightbar;
  const importedFightTarget = ints.fighttar;
  if (Number.isInteger(importedFightbar) && importedFightbar > 0
    && importedFightbar <= NATIVE_GAME_TABLES.fighttime
    && Number.isInteger(importedFightTarget) && ENEMIES[importedFightTarget]) {
    game.nativeCombat = {
      targetIndex: importedFightTarget,
      remainingXuns: importedFightbar,
      teamAttack: Number.isFinite(floats.atk) ? floats.atk : 0,
      previewStatus: 'unknown',
      startedAt: time,
    };
  }
  const maxDef = NATIVE_GAME_TABLES.protdef;
  const nativeDefense = Object.hasOwn(ints, 'def') ? ints.def : 0;
  if (!Number.isSafeInteger(nativeDefense)) throw new TypeError('Native guard defense is unsupported.');
  // <showcrect1>b__9 reads and increments ints["work01lv"] when upgrading
  // the formation; the native dictionary getter returns zero on a missing key.
  const savedGuardLevel = Object.hasOwn(ints, 'work01lv') ? ints.work01lv : 0;
  if (!Number.isInteger(savedGuardLevel) || savedGuardLevel < 0 || savedGuardLevel >= maxDef.length) {
    throw new TypeError('Native guard formation level is unsupported.');
  }
  game.guardFormation = {
    level: savedGuardLevel,
    defense: nativeDefense,
  };
  const pillItems = Object.fromEntries(Array.from({ length: 11 }, (_, index) => [String(index), nonnegative(floats[`dan${index}`] ?? 0)]));
  // `people` is the mydicfloat resource ledger. Keep its zero default when
  // absent; the separate ints.peoples aggregate is not this balance.
  const protectedPeople = nonnegative(floats.people ?? 0);
  const nativeItems = Object.fromEntries(Object.entries(NATIVE_FIGHT_REWARD_LEDGER_KEYS)
    .filter(([resourceId, ledgerKey]) => Number(resourceId) >= 1
      && (resourceId !== '1' || Object.hasOwn(floats, ledgerKey)))
    .map(([resourceId, ledgerKey]) => [resourceId,
      resourceId === '1'
        ? nonnegative(floats[ledgerKey])
        : isFinite(floats[ledgerKey]) ? floats[ledgerKey] : 0]));
  game.resources = {
    stones: isFinite(floats.money) ? floats.money : 0,
    herbs: isFinite(floats.grass0) ? floats.grass0 : 0,
    ore: isFinite(floats.rock0) ? floats.rock0 : 0,
    pills: Object.values(pillItems).reduce((sum, count) => sum + count, 0),
    pillItems,
    protectedPeople,
    merit: nonnegative(ints.merit ?? 0),
    nativeItems,
    drugs: [0, 0],
    // root.drugs is an account/backend array, not part of the six native maps
    // or plaintext .sa tables decoded here.
    nativeDrugInventoryKnown: false,
  };
  const {
    records: nativeLegacyRecords,
    duplicateRowsCollapsed: legacyDuplicateRowsCollapsed,
  } = importLegacyRecords(decoded);
  game.nativeLegacyRecords = nativeLegacyRecords;
  game.techniques = importBooks(decoded);
  // The native books_n_value table is the complete dns.books collection. Keep
  // its completeness even when it is empty so addbookeff can reproduce the
  // native clear-first behavior and reset a stale _effect0 vector to zeros.
  game.nativeBookCollectionKnown = true;
  game.equipment = equipment;
  game.nativeEquipmentFacesByCategory = nativeEquipmentFacesByCategory;
  // root.loadgame calls person.addbookeff after rebuilding each live person.
  // That method clears _effect0, then evaluates every value in dns.books; it
  // does not filter by person.books. Keep the saved vector if a required native
  // selector cannot be recovered rather than applying a partial refresh.
  const bookEffectRefresh = refreshImportedNativeBookEffects(people, game);
  game.workforceCounts = {
    herbs: Math.max(0, integerOr(ints.w3, 0)),
    mining: Math.max(0, integerOr(ints.w4, 0)),
    alchemy: Math.max(0, integerOr(ints.w5, 0)),
    forge: Math.max(0, integerOr(ints.w6, 0)),
  };
  game.nativeWorkRosterCounts = makeNativeWorkRosterCounts(people, ints);
  game.nextDiscipleId = Math.max(...people.map(({ id }) => id)) + 1;
  game.nextEquipmentId = equipment.length + 1;
  game.nextTechniqueId = Math.max(0, ...game.techniques.map(({ id }) => id)) + 1;
  // Sect history is a session UI list, not a confirmed native save table.
  // Keep the imported chronicle empty instead of presenting an import receipt
  // as if it were an in-game event; the receipt belongs in the app notice.
  game.log = [];

  const tableCounts = Object.fromEntries(Object.entries(decoded.tables ?? {}).map(([key, table]) => [key, table.records.length]));
  const totalEquipment = Array.from({ length: 5 }, (_, index) => tableCounts[`equips${index}_n_value`] ?? 0).reduce((sum, count) => sum + count, 0);
  const archiveRecordCount = Object.values(tableCounts).reduce((sum, count) => sum + count, 0);
  game.nativeImportMetadata = {
    sourceBuild: '1.368',
    persons0OrderProvenance,
    // Post-import root.creatperson insertions are recorded when they occur.
    // The roster array can commit deferred adday creators after immediately
    // appended children, so it cannot stand in for Dictionary insertion order.
    nativePostLoadCreatedPersonIds: [],
    nativeLoadRepairPlan: loadRepairPlan,
    peopleImported: people.length,
    peopleLoadRepairPlanned: loadRepairPlan.status === 'pending' ? loadRepairPlan.missingTargetIds.length : 0,
    peopleAfterNativeLoadRepair: loadRepairPlan.status === 'unresolved'
      ? null
      : loadRepairPlan.expectedDictionaryIdsInOrder.length,
    peopleLoadRepairApplied: 0,
    peopleRejected: rawPeople.length - validPeopleRows.length,
    duplicateLivePersonRowsCollapsed,
    nativeAppearanceVectorsAvailable: appearancesByPersonId.size,
    nativeAppearanceVectorDuplicateRowsCollapsed,
    nativeAppearanceVectorInvalidRowsSkipped,
    nativeAppearanceVectorsImported: people.filter((person) => Array.isArray(person.nativeAppearance)).length,
    deadPeopleAvailable: deadPeople.length,
    deadPeopleImported: 0,
    deadPeopleArchived: deadPeople.length,
    booksImported: game.techniques.length,
    bookWriting,
    legacyRecordsImported: game.nativeLegacyRecords.length,
    legacyDuplicateRowsCollapsed,
    equipmentImported: equipment.length,
    equipmentCollectionKnown: equipmentUnimported === 0 && equipment.every((item) =>
      Number.isInteger(item.categoryId) && item.categoryId >= 0 && item.categoryId < EQUIPMENT_CATEGORIES.length
      && item.nativeMarKnown === true),
    equipmentAvailable: allEquipmentCount,
    equipmentReferenced: referencedCount,
    equipmentUnimported,
    equipmentDuplicateRowsCollapsed,
    ...nativeEquipmentFaceMetadata,
    historyRecordsAvailable: nativeHistoryRows.length,
    historyRecordsImported,
    historyRecordsArchived: tableCounts.persons_log ?? 0,
    decodedTables: Object.keys(decoded.tables ?? {}).length,
    decodedMaps: Object.keys(decoded.maps ?? {}).length,
    totalEquipment,
    archiveRecordCount,
    archiveStored: false,
    bookEffectRefresh,
  };

  if (!isValidGameSave(game)) throw new TypeError('Converted native records do not satisfy the local save model.');
  return { game, report: { ...game.nativeImportMetadata } };
}

