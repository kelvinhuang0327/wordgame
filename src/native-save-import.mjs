import {
  allocateNativePersonIdFromSet, createGame, isValidGameSave, NATIVE_AGE_TICKS_PER_YEAR, NATIVE_FIGHT_TARGET_COUNT,
  NATIVE_PERSON_LIMIT,
  NATIVE_EQUIPMENT_SLOT_COUNT, refreshNativeBookEffectsForPerson,
  isValidNativeEquipmentFaceVector, isValidNativePersonHistoryRecord,
} from './game.mjs';
import {
  ENEMIES, EQUIPMENT_CATEGORIES, EQUIPMENT_TIERS, LINGGEN_GRADES, NATIVE_FIGHT_REWARD_LEDGER_KEYS, NATIVE_GAME_TABLES,
  NATIVE_GAME_SPEEDS, NATIVE_ROOT_EFFECT_LENGTH, NATIVE_STATIC_FIELD_CANDIDATES, REALM_STAGES, REALMS,
} from './data.mjs';
import { getNativeJobRole, isNativePeakMasterCode, decodeNativeWorkRoleCode } from './native-roles.mjs';
import { nativeArchiveHistoryHeader, nativeArchivePersonalHistoryRecord } from './native-archive-view.mjs';
import { isNativeInt64, nativeInt64BigInt, nativeInt64Calendar } from './native-int64.mjs';

const CONDITION_LENGTHS = [2, 8, 8, 9, 6];
const CONDITION_KEYS = ['c0', 'c1', 'c2', 'c3', 'c4'];
const isObject = (value) => value !== null && typeof value === 'object' && !Array.isArray(value);
const isFinite = (value) => typeof value === 'number' && Number.isFinite(value);
const isFiniteSingle = (value) => isFinite(value) && Number.isFinite(Math.fround(value));
const isInt32 = (value) => Number.isInteger(value) && value >= -0x80000000 && value <= 0x7fffffff;
const isNativeBoolean = (value) => typeof value === 'boolean' || value === 0 || value === 1;
const integerOr = (value, fallback) => Number.isInteger(value) ? value : fallback;
const nativeRelationshipIdOr = (value) => isInt32(value) && value >= -1 ? value : -1;
const nativePersonIdList = (value) => Array.isArray(value)
  ? value.filter((id) => isInt32(id) && id >= 0)
  : [];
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
    // A saved JsonUtility.ToJson(null) result carries no appearance or ID.
    if (row === '') continue;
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
  // retain their complete signed Int32 domain, including out-of-threshold values.
  const progress = source._writenum === undefined ? 0 : source._writenum;
  if (!isInt32(progress)) {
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
  if (!Array.isArray(source) || source.length !== 11 || !source.every(isFiniteSingle)) {
    throw new TypeError(`Native ${label} effect vector must contain eleven finite Single values.`);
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
      if (!isInt32(item?.id) || item.id < 0) {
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
    const nativeEquipmentTypeKnown = isInt32(item.type);
    const nativeType1Known = isInt32(item.type1) && item.type1 >= 0 && item.type1 < category.subtypes.length;
    const nativeEquipmentLevelKnown = isInt32(item.level) && item.level >= 0 && item.level < EQUIPMENT_TIERS.length;
    const subtypeId = nativeType1Known ? item.type1 : 0;
    const level = nativeEquipmentLevelKnown ? item.level : 0;
    const effects = effectVector(item.effect, `equipment ${categoryId}`);
    const cond = nativeConditions(item.cond);
    const nativeMakerKnown = isInt32(item.maker);
    const nativeFaceKeyKnown = Array.isArray(item.facekey)
      && item.facekey.every((value) => typeof value === 'string');
    const nativeFaceValueKnown = Array.isArray(item.facevalue)
      && item.facevalue.every(isInt32);
    const rawOwnerKnown = isInt32(item._owner) && item._owner >= -2;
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
      ...(nativeEquipmentTypeKnown ? { nativeEquipmentType: item.type } : {}),
      nativeEquipmentTypeKnown,
      ...(nativeType1Known ? { nativeType1: item.type1 } : {}),
      nativeType1Known,
      forgeLevel: level,
      level,
      nativeEquipmentLevelKnown,
      nativeId: item.id,
      maker: nativeMakerKnown ? item.maker : -1,
      nativeMakerKnown,
      nativeConditionC1: cond.c1,
      nativeConditions: cond,
      nativeOwner: rawOwnerKnown ? item._owner : null,
      nativeOwnerRaw: isInt32(item._owner) ? item._owner : null,
      nativeOwnerKnown: rawOwnerKnown,
      mar: typeof item.mar === 'boolean' ? item.mar : false,
      nativeMarKnown: typeof item.mar === 'boolean',
      soulb: typeof item.soulb === 'boolean' ? item.soulb : false,
      nativeSoulbKnown: typeof item.soulb === 'boolean',
      soul: isInt32(item.soul) && item.soul >= 0 ? item.soul : 0,
      nativeSoulKnown: isInt32(item.soul) && item.soul >= 0,
      facekey: nativeFaceKeyKnown ? [...item.facekey] : [],
      nativeFaceKeyKnown,
      facevalue: nativeFaceValueKnown ? [...item.facevalue] : [],
      nativeFaceValueKnown,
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
    if (!isInt32(book?.id) || book.id < 0) throw new TypeError('Native book record has an invalid ID.');
    // root.loadgame writes each saved book into dns.books through the same
    // dictionary indexer used for equipment. Repeated IDs replace the earlier
    // value; addbookeff must see only that final record, not both serialized rows.
    booksByNativeId.set(book.id, book);
  }
  return [...booksByNativeId.values()].map((book) => {
    const authorId = book.author === undefined ? -1 : book.author;
    if (!isInt32(authorId) || authorId < -1) throw new TypeError('Native book author ID is invalid.');
    const effect = effectVector(book.effect, 'book');
    return {
      id: book.id,
      name: typeof book._name === 'string' && book._name.trim() ? book._name : `原生典籍 #${book.id}`,
      cultivation: 0,
      effects: [0, 0, 0],
      description: '原生條件與 11 格效果索引已匯入，條件相符時依原生流程重算人物效果；索引名稱尚未逐項還原。',
      nativeImportedRecord: {
        nativeId: book.id,
        authorId,
        conditions: nativeConditions(book.cond),
        effect,
      },
    };
  });
}

function importLegacyRecords(decoded) {
  const rows = records(decoded, 'legacys_n_value');
  const legaciesByNativeId = new Map();
  rows.forEach((legacy) => {
    // root.loadgame assigns legacies into dns.legacys by ID. Keep malformed
    // rows distinct for the existing projection path, while valid repeated
    // IDs follow Dictionary.set_Item's last-write-wins behavior.
    if (!isInt32(legacy?.id) || legacy.id < 0) {
      throw new TypeError('Native legacy record has an invalid ID.');
    }
    const key = `id:${legacy.id}`;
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
  return equipment?.nativeType1Known !== false && Number.isInteger(equipment?.nativeType1);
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
  if (!isObject(person) || !isInt32(person.id) || person.id < 0 || !Number.isInteger(person._level_l)
    || !Number.isInteger(person._level_s) || !Number.isInteger(person._linggen)
    || !isInt32(person._job) || !isInt32(person._sex)
    || !Number.isInteger(person.type1) || person.type1 < 0 || person.type1 > 8) return false;
  if (['namel', 'namef'].some((field) => Object.hasOwn(person, field)
    && person[field] !== null && typeof person[field] !== 'string')) return false;
  if (['nomoney', 'born', '_onstar', '_live', 'ispet', '_guest', '_fly', '_leave', 'onevent']
    .some((field) => Object.hasOwn(person, field)
    && !isNativeBoolean(person[field]))) return false;
  if (person._level_l < 0 || person._level_l >= REALMS.length
    || person._level_s < 0 || person._level_s >= (REALM_STAGES[person._level_l]?.length ?? 0)
    || person._linggen < 0 || person._linggen >= LINGGEN_GRADES.length) return false;
  if (!['_atk', 'atkmax', '_feel', '_dan', '_agedrug', '_fami', '_eventtime', 'eventnum']
    .every((key) => isInt32(person[key]))) return false;
  if (person._eventtime < 0 || person.eventnum < -1 || person.atkmax < 0
    || (person.atkmax === 0 && person._atk !== 0)) return false;
  return isFiniteSingle(person._exp)
    && ['_age', '_agecount'].every((key) => Number.isFinite(person[key]));
}

function nativeLoadRepairPlan(
  importedPersonIdsInOrder,
  allDictionaryRowsLive,
  nonLiveSourceIds = [],
  sourceRosterPersonIdsInOrder = importedPersonIdsInOrder,
) {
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

  const localOnlyIdSet = new Set(nonLiveSourceIds);
  const conflictingLocalOnlyIds = [...new Set([...missingTargetIds, ...creatorIdsInOrder])]
    .filter((id) => localOnlyIdSet.has(id));
  const canModelRepair = allDictionaryRowsLive === true && conflictingLocalOnlyIds.length === 0;
  return {
    status: missingTargetIds.length === 0
      ? 'not-required'
      : canModelRepair ? 'pending' : 'unresolved',
    ...(missingTargetIds.length > 0 && !canModelRepair
      ? {
        reason: conflictingLocalOnlyIds.length > 0
          ? 'sparse-repair-ID-conflicts-with-local-nonlive-record'
          : 'source-live-person-rows-not-proven-live',
        ...(conflictingLocalOnlyIds.length > 0 ? { conflictingLocalOnlyIds } : {}),
      }
      : {}),
    build: '1.368/4',
    creatorType: 3,
    creatorLevel: 1,
    maxExistingPersonId,
    sourcePersonIdsInOrder: [...importedPersonIdsInOrder],
    sourceRosterPersonIdsInOrder: [...sourceRosterPersonIdsInOrder],
    nonLiveSourceIds: [...nonLiveSourceIds],
    allSourceRowsLive: allDictionaryRowsLive === true,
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
  const liveStateBySourceId = new Map();
  const mixedLiveStateDuplicateIds = new Set();
  for (const person of validPeopleRows) {
    const isLive = person._live === true || person._live === 1;
    const previousLiveState = liveStateBySourceId.get(person.id);
    if (previousLiveState !== undefined && previousLiveState !== isLive) {
      mixedLiveStateDuplicateIds.add(person.id);
    } else {
      liveStateBySourceId.set(person.id, isLive);
    }
  }
  const peopleByNativeId = new Map();
  for (const person of validPeopleRows) {
    // root.loadgame writes live-person records into dns.persons by person ID
    // through Dictionary.set_Item. If a serialized table repeats an ID, the
    // later object replaces the prior dictionary value; it is not a load error.
    peopleByNativeId.set(person.id, person);
  }
  const importPeople = [...peopleByNativeId.values()];
  const duplicateLivePersonRowsCollapsed = validPeopleRows.length - importPeople.length;
  // root.cutperson routes `_live == true` rows into livepersonstring and
  // routes `_live == false` rows into deadpersonstring. root.loadgame builds
  // dns.persons, the source for persons0, from the former dictionary only.
  // Preserve the table's relative order while projecting just those keys.
  const dictionaryPeople = importPeople.filter((person) => person._live === true || person._live === 1);
  const importedPersonIdsInOrder = dictionaryPeople.map(({ id }) => id);
  const nonLiveSourceIds = importPeople
    .filter((person) => person._live === false || person._live === 0)
    .map(({ id }) => id);
  const sourceRosterPersonIdsInOrder = importPeople.map(({ id }) => id);
  let loadRepairPlan = dictionaryPeople.length > 0
    ? nativeLoadRepairPlan(
      importedPersonIdsInOrder,
      dictionaryPeople.every((person) => person._live === true || person._live === 1),
      nonLiveSourceIds,
      sourceRosterPersonIdsInOrder,
    )
    : {
      status: 'unresolved',
      reason: 'native-live-person-dictionary-empty',
      build: '1.368/4',
      creatorType: 3,
      creatorLevel: 1,
      maxExistingPersonId: null,
      sourcePersonIdsInOrder: [],
      sourceRosterPersonIdsInOrder,
      nonLiveSourceIds,
      allSourceRowsLive: false,
      missingTargetIds: [],
      creatorIdsInOrder: [],
      expectedDictionaryIdsInOrder: [],
      creatorFieldParity: 'not-applicable',
    };
  if (mixedLiveStateDuplicateIds.size > 0) {
    loadRepairPlan = {
      ...loadRepairPlan,
      status: 'unresolved',
      reason: 'duplicate-person-id-crosses-live-dictionary-boundary',
      mixedLiveStateDuplicateIds: [...mixedLiveStateDuplicateIds],
    };
  }
  const importedPersonIdSet = new Set(importedPersonIdsInOrder);
  // Native Dictionary.set_Item uses TryInsert(OverwriteExisting). When a
  // repeated ID is found, the pinned target-build path replaces that existing
  // Entry's value in place; it does not allocate a new Entry slot. Map.set has
  // the same first-slot/last-value behavior, so repeated rows do not invalidate
  // enumeration provenance when the unique live IDs are dense and skip repair.
  const denseZeroBasedLivePersonIds = mixedLiveStateDuplicateIds.size === 0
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
      sourceRosterPersonIdsInOrder,
      nonLiveSourceIds,
    }
    : {
      status: 'unknown',
      build: '1.368/4',
      reason: mixedLiveStateDuplicateIds.size > 0
        ? 'duplicate-person-id-crosses-live-dictionary-boundary'
        : loadRepairPlan.status === 'unresolved'
          ? loadRepairPlan.reason
          : 'live-dictionary-ids-not-dense-zero-based',
      sourceRosterPersonIdsInOrder,
      nonLiveSourceIds,
      ...(mixedLiveStateDuplicateIds.size > 0
        ? { mixedLiveStateDuplicateIds: [...mixedLiveStateDuplicateIds] }
        : {}),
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
    const nativeLinggenWorkKnown = Array.isArray(source._lg_work)
      && source._lg_work.length === 8 && source._lg_work.every(isInt32);
    const nativeWorkVectorKnown = Array.isArray(source._work)
      && source._work.length === 8 && source._work.every(isFiniteSingle);
    const nativeAgeKnown = isInt32(source._age) && source._age >= 0;
    const nativePersonFaceKeyKnown = Array.isArray(source.facekey)
      && source.facekey.every((value) => typeof value === 'string');
    const nativePersonFaceValueKnown = Array.isArray(source.facevalue)
      && source.facevalue.every(isInt32);
    const attack = Number(source._atk) || 0;
    // person..ctor leaves both combat fields at zero until the first cday
    // getatkmax write. Preserve that exact pre-initialized phase on import.
    const nativeCombatStatsUninitialized = source.atkmax === 0 && source._atk === 0;
    const maxAttack = nativeCombatStatsUninitialized
      ? 0 : Math.max(1, Number(source.atkmax) || 1);
    // The source field is signed Int32. Preserve negative native timer values
    // instead of silently normalizing them to the local zero fallback.
    const eventTime = source._eventtime;
    // person..ctor uses -1 for an unscheduled event. Preserve the whole signed
    // Int32 source domain instead of normalizing other negative values.
    const eventNum = source.eventnum;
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
      nativeIsPetKnown: isNativeBoolean(source.ispet),
      nativeGuestKnown: isNativeBoolean(source._guest),
      nativeFlyKnown: isNativeBoolean(source._fly),
      nativeLeaveKnown: isNativeBoolean(source._leave),
      nativeOverviewEligibilityKnown: ['_live', 'ispet', '_guest', '_fly', '_leave']
        .every((field) => typeof source[field] === 'boolean' || source[field] === 0 || source[field] === 1),
      nomoney: Boolean(source.nomoney),
      // The local display model must not expose values that cannot exist in
      // the native Int32 field (including positive overflow) as a real age.
      // Keep the untouched source row in nativeImportedRecord and mark it
      // unknown so native age-gated paths stop safely.
      age: nativeAgeKnown ? source._age : 0,
      nativeAgeKnown,
      agecount: boundedInteger(source._agecount, 0, 0x7fffffff, NATIVE_AGE_TICKS_PER_YEAR),
      // Keep the local constructor fallback from masquerading as the imported
      // native counter when the serialized value is malformed.
      nativeAgeCounterKnown: isInt32(source._agecount) && source._agecount >= 0,
      // The mapped age formula consumes this source Int32 directly. Keep a
      // signed value instead of replacing a negative serialized value with 0.
      agedrug: source._agedrug,
      eventTime,
      eventNum,
      attack,
      maxAttack,
      nativeMaxAttackExact: true,
      ...(nativeCombatStatsUninitialized ? { nativeCombatStatsInitialized: false } : {}),
      hp: maxAttack,
      maxHp: maxAttack,
      injury: attack < maxAttack ? 1 : 0,
      dan: Number(source._dan),
      partnerId: isInt32(source.partner) && source.partner >= 0 ? source.partner : null,
      nativePartnerKnown: isInt32(source.partner) && source.partner >= -1,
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
      nativeFatherKnown: isInt32(source.father) && source.father >= -1,
      nativeMotherKnown: isInt32(source.mother) && source.mother >= -1,
      sexCode,
      nativeSexCode: source._sex,
      nativeSexKnown: sexCode !== null,
      par0: nativeRelationshipIdOr(source.par0),
      partner0: nativeRelationshipIdOr(source._partner0),
      nativePartner0Known: isInt32(source._partner0) && source._partner0 >= -1,
      masterId: nativeRelationshipIdOr(source.master),
      fatherId: nativeRelationshipIdOr(source.father),
      motherId: nativeRelationshipIdOr(source.mother),
      childrenIds: nativePersonIdList(source.children),
      enemy0: nativeRelationshipIdOr(source.enemy0),
      fami: source._fami,
      // The live-person row validator requires this native Int32 source field.
      nativeFamiKnown: true,
      friends: nativePersonIdList(source.friends),
      nativeFriendsKnown: Array.isArray(source.friends)
        && source.friends.every((value) => isInt32(value) && value >= 0),
      refriends: nativePersonIdList(source.refriends),
      nativeRefriendsKnown: Array.isArray(source.refriends)
        && source.refriends.every((value) => isInt32(value) && value >= 0),
      enemies: nativePersonIdList(source.enemy),
      nativeEnemyListKnown: Array.isArray(source.enemy)
        && source.enemy.every((value) => isInt32(value) && value >= 0),
      ...(Array.isArray(source.enemy) ? { nativeEnemyListPresent: true }
        : source.enemy === null ? { nativeEnemyListPresent: false } : {}),
      apprenticeIds: nativePersonIdList(source.apprentices),
      effects: nativeEffects,
      equipmentIds,
      techniqueId: null,
      nativeBookWriteProgress: nativeWritingProgress(source),
      nativeHistoryEvents: [],
      legacyPassed: false,
      legacy: [],
      nativeLegacyId: isInt32(source._legacy) && source._legacy >= -1 ? source._legacy : -1,
      nativeLegacyIdKnown: isInt32(source._legacy) && source._legacy >= -1,
      nativeEffectsKnown: true,
      ...(typeof source.namel === 'string' && typeof source.namef === 'string'
        ? { nativeNameParts: { namel: source.namel, namef: source.namef } } : {}),
      nativeLinggenFlags: lgs,
      nativeLinggenDataKnown,
      // A missing serialized flags list is not proof that the person has no
      // flags; guest scheduling can branch on membership in this list.
      ...(Array.isArray(source.flags) && source.flags.every(isInt32) ? { nativeFlags: [...source.flags] } : {}),
      nativeLevelL: source._level_l,
      nativeLevelS: source._level_s,
      // validLivePersonRecord admits only in-range integer native levels.
      nativeLevelKnown: true,
      ...(isFiniteSingle(source._lvupsrate) ? { nativeLvupsrate: source._lvupsrate } : {}),
      nativeType1: boundedInteger(source.type1, 0, 8, 0),
      nativeFaceKey: nativePersonFaceKeyKnown ? [...source.facekey] : [],
      nativePersonFaceKeyKnown,
      nativeFaceValue: nativePersonFaceValueKnown ? [...source.facevalue] : [],
      nativePersonFaceValueKnown,
      ...(isFiniteSingle(source._expspeed) ? { nativeExpSpeed: source._expspeed } : {}),
      nativeLvupTime: isInt32(source.lvuptime) ? source.lvuptime : 0,
      nativeLvupTimeKnown: isInt32(source.lvuptime),
      nativeWork: nativeWorkVectorKnown ? [...source._work] : [],
      nativeWorkVectorKnown,
      nativeLinggenWork: nativeLinggenWorkKnown ? [...source._lg_work] : [],
      nativeLinggenWorkKnown,
      // A serialized empty list proves the author has no saved native books.
      // An absent field leaves the historical count unknown; do not turn it
      // into a known zero that can incorrectly pass the writer-limit gate.
      ...(Array.isArray(source.books) && source.books.every((id) => isInt32(id) && id >= 0)
        ? { nativeBookIds: [...source.books] } : {}),
      nativeBorn: Boolean(source.born),
      nativeBornKnown: isNativeBoolean(source.born),
      // Retain the exact source row so later local death-cache writes can
      // project confirmed fields back into the native archive view.
      nativeImportedRecord: JSON.parse(JSON.stringify(source)),
      ...(typeof source.onchange === 'boolean' ? { nativeOnChange: source.onchange } : {}),
      ...(typeof source.dojob1 === 'boolean' ? { nativeDojob1: source.dojob1 } : {}),
      nativeOnStar: Boolean(source._onstar),
      nativePetId: isInt32(source._pet) ? source._pet : 0,
      nativePetIdKnown: isInt32(source._pet),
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
  if (Object.hasOwn(ints, 'work01lv')
    && (!Number.isInteger(ints.work01lv) || ints.work01lv < 0 || ints.work01lv >= NATIVE_GAME_TABLES.protdef.length)) {
    throw new TypeError('Native guard formation level is unsupported.');
  }
  if (!Object.values(ints).every(isNativeInt64)) {
    throw new TypeError('Native integer map contains a value outside the exact JavaScript integer range.');
  }
  const exactTime = nativeInt64BigInt(Object.hasOwn(ints, 'time') ? ints.time : 0);
  const calendar = nativeInt64Calendar(exactTime < 0n ? 0n : exactTime);
  const { time, year, month, xun } = calendar;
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
  const sourceWriterInt64 = nativeInt64BigInt(sourceWriterValue);
  if (sourceWriterInt64 === null) throw new TypeError('Native writer reference is not an exact supported integer.');
  const requestedPersonId = sourceWriterInt64 === -1n ? null : Number(BigInt.asIntN(32, sourceWriterInt64));
  const restoredWriter = requestedPersonId === null ? null : people.find((person) => person.id === requestedPersonId);
  game.bookWriterId = restoredWriter?.id ?? null;
  const bookWriting = {
    status: sourceWriterInt64 === -1n ? 'paused' : restoredWriter ? 'restored' : 'unresolved-writer',
    writerKeyPresent,
    sourceWriterValue,
    requestedPersonId,
    writerId: game.bookWriterId,
    writerName: restoredWriter?.name ?? null,
    progressRecords: people.length,
    progressingPeople: people.filter((person) => person.nativeBookWriteProgress !== 0).length,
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

