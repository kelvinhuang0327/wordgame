import test from 'node:test';
import assert from 'node:assert/strict';

import { convertNativeSaveToGame } from '../src/native-save-import.mjs';
import { nativePersonFaceLayers } from '../src/native-person-face-renderer.mjs';
import { generateNativeEquipmentSoulFace, generateNativePersonAppearance } from '../src/native-person-appearance.mjs';
import { projectNativeDeadPersonArchive } from '../src/native-archive-view.mjs';
import { decodeNativeSaveDirectory, encodeNativeSaveDirectory } from '../scripts/native_save_format.mjs';
import { advanceNativeGuestEvent56Expiry, advanceNativeGuestEvent58Expiry, advanceSeason as nativeAdvanceSeason, applyNativeLoadRepairs, attemptBreakthrough, createGame, createNativeAutoRecruitment, equipItem, expelDisciple as nativeExpelDisciple, getGuardFormationUpgradePreview, getNativeAutoSaveIntervalIndex, getNativeAutoSelectMode, getNativeBookWritingCapacity, getNativeMarketPreview, isValidGameSave, loadNativeSaveArchiveAsync, loadSavedGame, loadSavedGameAsync, saveGame, saveGameAsync, SAVE_KEY, unequipItem, upgradeBreakthroughMerit, upgradeGuardFormation, usePill } from '../src/game.mjs';
import { createNativeUnityRandom } from '../src/native-unity-rng.mjs';
import { withExplicitTestIntegerRange } from './helpers/native-rng-fixtures.mjs';

function advanceSeason(game, rng) {
  return nativeAdvanceSeason(game, rng === undefined ? undefined : withExplicitTestIntegerRange(rng));
}

function expelDisciple(game, personId, rng) {
  return nativeExpelDisciple(
    game, personId, rng === undefined ? undefined : withExplicitTestIntegerRange(rng),
  );
}

const condition = {
  c0: [1, 1],
  c1: [1, 1, 1, 1, 1, 1, 1, 1],
  c2: [1, 1, 1, 1, 1, 1, 1, 1],
  c3: [1, 1, 1, 1, 1, 1, 1, 1, 1],
  c4: [1, 1, 1, 1, 1, 1],
};
const appearance = (id, type) => {
  const vector = Array(22).fill(0);
  vector[0] = id;
  vector[1] = type;
  return vector;
};
const person = ({ id, job, sex, name }) => ({
  id, namel: name, namef: '', _level_l: 0, _level_s: 1, _linggen: 2, _job: job, _sex: sex,
  _atk: 9, atkmax: 12, _exp: 4, _feel: 1, _fu: 3, _age: 25, _agecount: 40, _agedrug: 0,
  _dan: 0, _lvupsrate: 63.125, _eventtime: 0, eventnum: 0, _writenum: 0, _guest: false, _fly: false, _leave: false,
  onevent: false, _live: true, nomoney: false, ispet: false, _fami: -1, _legacy: 42,
  _partner0: -1, par0: -1, master: -1, father: -1, mother: -1, partner: -1, enemy0: -1,
  children: [], friends: [], refriends: [], enemy: [], apprentices: [], books: [7],
  tags: [2], lgs: [false, false, true, false, false, false, false, false], flags: [],
  _effect0: Array(11).fill(0), _effect1: Array(11).fill(0), _effect2: Array(11).fill(0),
  equip: [31, -1, -1, -1, -1], _expspeed: 0.5, _work: Array(8).fill(0), _lg_work: Array(8).fill(0),
  type1: 2, facekey: [], facevalue: [], born: true, onchange: true, _onstar: false, _pet: 0, lvuptime: 0,
});
const mapSet = (entries) => new Map(Object.entries(entries));

function nativeFixture() {
  const tables = {
    livepersons_n_value: { records: [person({ id: 11, job: 1, sex: 3, name: '青雲' }), person({ id: 12, job: 3, sex: 4, name: '玄月' })] },
    deadpersons_n_value: { records: [] },
    persons_face: { records: [{ re: appearance(12, 4) }, { re: appearance(11, 3) }] },
    legacys_n_value: { records: [{ id: 42, _name: '', cond: condition, effect: Array(11).fill(1) }] },
    books_n_value: { records: [{ id: 7, author: 11, cond: condition, effect: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 5], _name: '原生卷' }] },
    persons_log: { records: [{ id: 11 }] },
    ...Object.fromEntries(Array.from({ length: 5 }, (_, categoryId) => [`equips${categoryId}_n_value`, { records: [] }])),
  };
  const equippedGear = {
    id: 31, _owner: 11, _name: '靈木簪', type: 0, type1: 2, level: 3,
    maker: 17, effect: Array(11).fill(0), cond: condition, mar: false, soulb: false, soul: 0, facekey: [], facevalue: [],
  };
  tables.equips0_n_value.records.push(
    equippedGear,
    { ...equippedGear, _owner: -1, maker: 27, _name: '最後寫入的法器紀錄', effect: [0, 0, 0, 0, 7, 0, 0, 0, 0, 0, 0] },
    { ...equippedGear, id: 32, _owner: -1, _name: '庫存法器' },
    { ...equippedGear, id: 33, _owner: 99, _name: '非在籍持有人法器' },
  );
  tables.livepersons_n_value.records[0].equip[4] = 51;
  const categoryFourGear = { ...equippedGear, id: 51, _owner: -1, _name: '第四類重複法器' };
  tables.equips4_n_value.records.push(
    categoryFourGear,
    { ...categoryFourGear, _name: '第四類最後寫入法器', effect: [0, 0, 0, 0, 9, 0, 0, 0, 0, 0, 0] },
    { ...categoryFourGear, id: 52, _name: '第四類衝突魂相法器' },
  );
  const faceFor = (type, nativeId) => generateNativeEquipmentSoulFace(type, nativeId, (minInclusive) => minInclusive);
  const storedStyleFace = faceFor(3, 31);
  storedStyleFace[10] = 0;
  storedStyleFace[11] = 82;
  storedStyleFace[13] = 120;
  storedStyleFace[14] = 60;
  storedStyleFace[15] = 90;
  const importedFace = faceFor(4, 51);
  const conflictingFace = faceFor(3, 52);
  const conflictingFaceVariant = [...conflictingFace];
  conflictingFaceVariant[2] = 1;
  const invalidFace = faceFor(4, 51);
  invalidFace[2] = 99;
  tables.equips0_face = { records: [{ re: storedStyleFace }] };
  tables.equips4_face = { records: [
    { re: importedFace }, { re: [...importedFace] },
    { re: conflictingFace }, { re: conflictingFaceVariant },
    { re: faceFor(4, 31) },
    { re: invalidFace }, { re: [51, 4] },
  ] };
  const maps = {
    flags: mapSet({ fighttar0: true }),
    floats0: mapSet({}),
    floats: mapSet({ money: 100.5, grass0: 8, rock0: 6, dan0: 2 }),
    helps: mapSet({ homename: '測試仙門' }),
    ints: mapSet({ time: 40, job1: 11, writer: -1, w2: 5, w3: 2, w4: 1, w5: 0, w6: 3, def: 10 }),
    sf: mapSet({ gamespeed: 2 }),
  };
  return {
    tables,
    maps,
    expectedEquipmentFaces: { category0: storedStyleFace, category4: importedFace, category4Conflict: conflictingFaceVariant },
  };
}

test('imported complete native dictionary preserves event56 missing-key exception', () => {
  const decoded = nativeFixture();
  decoded.tables.livepersons_n_value.records[0].id = 0;
  decoded.tables.livepersons_n_value.records[1].id = 1;
  const { game: imported, report } = convertNativeSaveToGame(decoded);
  assert.equal(report.peopleRejected, 0);
  assert.deepEqual(report.persons0OrderProvenance.importedPersonIdsInOrder, [0, 1]);

  const [actor, target] = imported.disciples;
  Object.assign(actor, {
    fami: 3,
    nativeLevelL: 1,
    nativeEnemyListKnown: true,
    enemies: [target.id, 999],
  });
  Object.assign(target, { alive: false });
  let draws = 0;

  assert.throws(() => advanceNativeGuestEvent56Expiry(imported, actor, () => {
    draws += 1;
    return 0.99;
  }), (error) => {
    assert.equal(error.name, 'KeyNotFoundException');
    assert.equal(error.nativeType, 'System.Collections.Generic.KeyNotFoundException');
    assert.equal(error.key, 999);
    return true;
  });
  assert.equal(draws, 1);
  assert.deepEqual(actor.enemies, [999]);
  assert.deepEqual(imported.nativeHistoryEvents, []);
});

test('event56 keeps a missing-key lookup unresolved after an untracked roster mutation', () => {
  const decoded = nativeFixture();
  decoded.tables.livepersons_n_value.records[0].id = 0;
  decoded.tables.livepersons_n_value.records[1].id = 1;
  const { game: imported, report } = convertNativeSaveToGame(decoded);
  assert.equal(report.peopleRejected, 0);

  const [actor, target] = imported.disciples;
  Object.assign(actor, {
    fami: 3,
    nativeLevelL: 1,
    nativeEnemyListKnown: true,
    enemies: [target.id, 999],
  });
  Object.assign(target, { alive: false });
  imported.disciples.push({
    id: 2,
    alive: true,
    fly: false,
    isPet: false,
    leave: false,
    onevent: false,
    guest: false,
  });
  let draws = 0;

  const result = advanceNativeGuestEvent56Expiry(imported, actor, () => {
    draws += 1;
    return 0.99;
  });

  assert.equal(result.status, 'expiry-effect-unresolved');
  assert.equal(result.reason, 'event56-selected-enemy-record-missing');
  assert.equal(result.selectedEnemyId, 999);
  assert.equal(draws, 1);
  assert.deepEqual(actor.enemies, [999]);
  assert.deepEqual(imported.nativeHistoryEvents, []);
});

test('event58 clearrefriends preserves its removal prefix before a proven missing-key exception', () => {
  const decoded = nativeFixture();
  decoded.tables.livepersons_n_value.records[0].id = 0;
  decoded.tables.livepersons_n_value.records[1].id = 1;
  const { game: imported, report } = convertNativeSaveToGame(decoded);
  assert.equal(report.peopleRejected, 0);

  const [actor, staleRefriend] = imported.disciples;
  Object.assign(actor, {
    guest: true,
    fami: 3,
    eventNum: 58,
    eventTime: 0,
    nativeRelationshipsKnown: true,
    friends: [],
    refriends: [staleRefriend.id, 999],
  });
  Object.assign(staleRefriend, { alive: false });
  let draws = 0;

  assert.throws(() => advanceNativeGuestEvent58Expiry(imported, actor, () => {
    draws += 1;
    return 0;
  }), (error) => {
    assert.equal(error.name, 'KeyNotFoundException');
    assert.equal(error.nativeType, 'System.Collections.Generic.KeyNotFoundException');
    assert.equal(error.key, 999);
    return true;
  });

  assert.deepEqual(actor.refriends, [999],
    'the native clearrefriends loop removes a known dead entry before looking up the missing key');
  assert.equal(draws, 0, 'selection and the shared guest-event tail occur after clearrefriends');
  assert.deepEqual(imported.nativeHistoryEvents, []);
});

test('native person order provenance allows repeated dense live IDs but rejects sparse keys', () => {
  const dense = nativeFixture();
  dense.tables.livepersons_n_value.records[0].id = 1;
  dense.tables.livepersons_n_value.records[1].id = 0;
  const denseImport = convertNativeSaveToGame(dense);
  assert.deepEqual(denseImport.report.persons0OrderProvenance, {
    status: 'proven',
    build: '1.368/4',
    reason: 'dense-zero-based-live-person-ids-skip-load-repair',
    importedPersonIdsInOrder: [1, 0],
  });
  assert.deepEqual(denseImport.game.disciples.map(({ id }) => id), [1, 0],
    'the native live-person table order survives import for dictionary reconstruction');

  const repeatedDense = nativeFixture();
  repeatedDense.tables.livepersons_n_value.records[0].id = 0;
  repeatedDense.tables.livepersons_n_value.records[1].id = 1;
  repeatedDense.tables.livepersons_n_value.records.push({
    ...repeatedDense.tables.livepersons_n_value.records[1],
    namel: '最後寫入',
  });
  const repeatedDenseImport = convertNativeSaveToGame(repeatedDense);
  assert.deepEqual(repeatedDenseImport.report.persons0OrderProvenance, {
    status: 'proven',
    build: '1.368/4',
    reason: 'dense-zero-based-live-person-ids-skip-load-repair',
    importedPersonIdsInOrder: [0, 1],
  });
  assert.equal(repeatedDenseImport.report.duplicateLivePersonRowsCollapsed, 1);
  assert.deepEqual(repeatedDenseImport.game.disciples.map(({ id, name }) => [id, name]), [
    [0, '青雲'], [1, '最後寫入'],
  ], 'the native dictionary keeps the first slot and the last duplicate value');

  const sparseImport = convertNativeSaveToGame(nativeFixture());
  assert.deepEqual(sparseImport.report.persons0OrderProvenance, {
    status: 'unknown',
    build: '1.368/4',
    reason: 'person-ids-not-dense-zero-based',
  });

  const duplicate = nativeFixture();
  duplicate.tables.livepersons_n_value.records[1].id = 11;
  assert.deepEqual(convertNativeSaveToGame(duplicate).report.persons0OrderProvenance, {
    status: 'unknown',
    build: '1.368/4',
    reason: 'duplicate-live-person-rows',
  });
});

test('imported repeated dense rows preserve event-70 candidate scan order', () => {
  const decoded = nativeFixture();
  const [source, firstCandidate, secondCandidate] = decoded.tables.livepersons_n_value.records;
  Object.assign(source, {
    id: 0, _guest: false, _leave: true, _eventtime: 1, eventnum: 70,
    _level_l: 2, _feel: 12, _job: 1, enemy: [],
  });
  Object.assign(firstCandidate, {
    id: 1, _guest: false, _leave: false, _eventtime: 0, eventnum: -1,
    _level_l: 2, _feel: 0, _job: 0, tags: [9], enemy: [],
  });
  const second = {
    ...firstCandidate,
    id: 2,
    namel: '第二候選',
    tags: [0],
  };
  decoded.tables.livepersons_n_value.records.push(second, {
    ...source,
    namel: '重複列最後寫入',
  });

  const imported = convertNativeSaveToGame(decoded);
  assert.deepEqual(imported.report.persons0OrderProvenance.importedPersonIdsInOrder, [0, 1, 2]);
  assert.equal(imported.game.disciples[0].name, '重複列最後寫入');

  const result = advanceSeason(imported.game, () => 0.2);
  const event70 = result.nativeLeaveEventResolutions.find(({ eventNum, personId }) => (
    eventNum === 70 && personId === 0
  ));

  assert.ok(event70, JSON.stringify(result.nativeLeaveEventResolutions));
  assert.equal(event70?.candidateId, 1, JSON.stringify(event70));
  assert.equal(event70?.nativeDictionaryOrderParityKnown, true);
  assert.equal(event70?.candidateOrder,
    'provided-persons0-array-order; native dictionary slot parity proven');
  assert.equal(event70?.randomDraws, 1);
});

function repeatedDenseGuestExpiryFixture(eventNum) {
  const decoded = nativeFixture();
  const [source, firstCandidate] = decoded.tables.livepersons_n_value.records;
  Object.assign(source, {
    id: 0,
    _guest: true,
    _leave: false,
    _eventtime: 1,
    eventnum: eventNum,
    _fami: 2,
    _job: 1,
    _level_l: 2,
    _sex: 3,
    par0: 3,
    friends: [],
    refriends: [],
    enemy: [],
    tags: [2],
    equip: [-1, -1, -1, -1, -1],
  });
  Object.assign(firstCandidate, {
    id: 1,
    _guest: false,
    _leave: false,
    _eventtime: 0,
    eventnum: -1,
    _fami: 2,
    _job: 0,
    _level_l: 1,
    _sex: eventNum === 55 ? 4 : 3,
    friends: [],
    refriends: [],
    enemy: [],
    tags: [9],
    equip: [-1, -1, -1, -1, -1],
  });
  const secondCandidate = {
    ...structuredClone(firstCandidate),
    id: 2,
    namel: '第二候選',
    tags: [0],
  };
  const parent = {
    ...structuredClone(firstCandidate),
    id: 3,
    namel: '客卿引薦人',
    _job: 1,
    _sex: 3,
    tags: [],
  };
  const duplicateSource = { ...structuredClone(source), namel: '重複列最後寫入' };
  decoded.tables.livepersons_n_value.records = [source, firstCandidate, secondCandidate, parent, duplicateSource];
  decoded.tables.persons_face.records = [source, firstCandidate, secondCandidate, parent]
    .map(({ id, _sex }) => ({ re: appearance(id, _sex) }));
  decoded.tables.books_n_value.records = [];
  for (let categoryId = 0; categoryId < 5; categoryId += 1) {
    decoded.tables[`equips${categoryId}_n_value`].records = [];
  }
  return { decoded, firstCandidateId: 1, secondCandidateId: 2 };
}

test('imported repeated dense rows preserve event-55 candidate scan order', () => {
  const { decoded, firstCandidateId, secondCandidateId } = repeatedDenseGuestExpiryFixture(55);
  const imported = convertNativeSaveToGame(decoded);
  assert.deepEqual(imported.report.persons0OrderProvenance.importedPersonIdsInOrder, [0, 1, 2, 3]);
  assert.equal(imported.game.disciples[0].name, '重複列最後寫入');
  assert.equal(isValidGameSave(imported.game), true, 'the duplicate-row import starts from a valid local save');

  const result = advanceSeason(imported.game, () => 0.2);
  const event55 = result.nativeGuestEvent55Resolutions.find(({ personId }) => personId === 0);

  assert.ok(event55, JSON.stringify(result.nativeGuestEvent55Resolutions));
  assert.equal(event55?.status, 'applied', JSON.stringify(event55));
  assert.equal(event55?.targetPersonId, secondCandidateId, JSON.stringify(event55));
  assert.deepEqual(event55?.candidateSearch?.candidateDraws, [
    { candidateId: firstCandidateId, acceptanceThreshold: Math.fround(0.01), chanceRoll: Math.fround(0.2) },
    { candidateId: secondCandidateId, acceptanceThreshold: Math.fround(0.5), chanceRoll: Math.fround(0.2) },
  ]);
  assert.equal(event55?.candidateSearch?.nativeDictionaryOrderParityKnown, true);
  assert.equal(event55?.candidateSearch?.candidateOrder, 'native-dictionary-entry-slot-order');
  assert.equal(imported.game.nativeHistoryEvents.at(-1)?.eventId, 55);
  assert.equal(isValidGameSave(imported.game), true);
});

test('imported repeated dense rows preserve event-65 candidate scan order', () => {
  const { decoded, firstCandidateId, secondCandidateId } = repeatedDenseGuestExpiryFixture(65);
  const imported = convertNativeSaveToGame(decoded);
  assert.deepEqual(imported.report.persons0OrderProvenance.importedPersonIdsInOrder, [0, 1, 2, 3]);
  assert.equal(imported.game.disciples[0].name, '重複列最後寫入');

  const result = advanceSeason(imported.game, () => 0.2);
  const event65 = result.nativeGuestEvent65Resolutions.find(({ personId }) => personId === 0);

  assert.ok(event65, JSON.stringify(result.nativeGuestEvent65Resolutions));
  assert.equal(event65?.route, 'persons0-fallback-selected', JSON.stringify(event65));
  assert.equal(event65?.candidateId, secondCandidateId, JSON.stringify(event65));
  assert.deepEqual(event65?.randomDraws, [
    { candidateId: firstCandidateId, threshold: Math.fround(0.1), roll: Math.fround(0.2) },
    { candidateId: secondCandidateId, threshold: Math.fround(0.3), roll: Math.fround(0.2) },
  ]);
  assert.equal(event65?.candidateEnumerationOrderParity, true);
  assert.equal(imported.game.nativeHistoryEvents.at(-1)?.eventId, 65);
  assert.equal(isValidGameSave(imported.game), true);
});

function sparseRepairedGuestExpiryFixture(eventNum) {
  const { decoded } = repeatedDenseGuestExpiryFixture(eventNum);
  const [source, firstCandidate, secondCandidate, parent] = decoded.tables.livepersons_n_value.records;
  Object.assign(firstCandidate, { id: 2 });
  Object.assign(secondCandidate, { id: 4 });
  Object.assign(parent, { id: 3 });
  decoded.tables.livepersons_n_value.records = [source, firstCandidate, secondCandidate, parent];
  decoded.tables.persons_face.records = decoded.tables.livepersons_n_value.records.map(({ id, _sex }) => ({
    re: appearance(id, _sex),
  }));

  const imported = convertNativeSaveToGame(decoded);
  assert.deepEqual(imported.report.nativeLoadRepairPlan.sourcePersonIdsInOrder, [0, 2, 4, 3]);
  assert.deepEqual(imported.report.nativeLoadRepairPlan.missingTargetIds, [1]);
  assert.deepEqual(imported.report.nativeLoadRepairPlan.expectedDictionaryIdsInOrder, [0, 2, 4, 3, 1]);

  const repaired = applyNativeLoadRepairs(
    imported.game,
    createNativeUnityRandom([11111103, 68888889, 29999997, 88888887]),
  );
  assert.equal(repaired.status, 'applied-partial');
  assert.deepEqual(repaired.game.disciples.map(({ id }) => id), [0, 2, 4, 3, 1]);
  return { game: repaired.game, firstCandidateId: 2, secondCandidateId: 4 };
}

test('sparse repaired native imports preserve event-55 candidate scan order', () => {
  const { game, firstCandidateId, secondCandidateId } = sparseRepairedGuestExpiryFixture(55);
  assert.equal(isValidGameSave(game), true);

  const result = advanceSeason(game, () => 0.2);
  const event55 = result.nativeGuestEvent55Resolutions.find(({ personId }) => personId === 0);

  assert.ok(event55, JSON.stringify(result.nativeGuestEvent55Resolutions));
  assert.equal(event55?.status, 'applied', JSON.stringify(event55));
  assert.equal(event55?.targetPersonId, secondCandidateId, JSON.stringify(event55));
  assert.deepEqual(event55?.candidateSearch?.candidateDraws, [
    { candidateId: firstCandidateId, acceptanceThreshold: Math.fround(0.01), chanceRoll: Math.fround(0.2) },
    { candidateId: secondCandidateId, acceptanceThreshold: Math.fround(0.5), chanceRoll: Math.fround(0.2) },
  ]);
  assert.equal(event55?.candidateSearch?.nativeDictionaryOrderParityKnown, true);
  assert.equal(event55?.candidateSearch?.candidateOrder, 'native-dictionary-entry-slot-order');
  assert.equal(game.nativeHistoryEvents.at(-1)?.eventId, 55);
  assert.equal(isValidGameSave(game), true);
});

test('sparse repaired native imports preserve event-65 candidate scan order', () => {
  const { game, firstCandidateId, secondCandidateId } = sparseRepairedGuestExpiryFixture(65);
  assert.equal(isValidGameSave(game), true);

  const result = advanceSeason(game, () => 0.2);
  const event65 = result.nativeGuestEvent65Resolutions.find(({ personId }) => personId === 0);

  assert.ok(event65, JSON.stringify(result.nativeGuestEvent65Resolutions));
  assert.equal(event65?.route, 'persons0-fallback-selected', JSON.stringify(event65));
  assert.equal(event65?.candidateId, secondCandidateId, JSON.stringify(event65));
  assert.deepEqual(event65?.randomDraws, [
    { candidateId: firstCandidateId, threshold: Math.fround(0.1), roll: Math.fround(0.2) },
    { candidateId: secondCandidateId, threshold: Math.fround(0.3), roll: Math.fround(0.2) },
  ]);
  assert.equal(event65?.candidateEnumerationOrderParity, true);
  assert.equal(game.nativeHistoryEvents.at(-1)?.eventId, 65);
  assert.equal(isValidGameSave(game), true);
});

test('sparse repaired persons0 order follows creator insertion history, not roster commit order', () => {
  const { game, firstCandidateId } = sparseRepairedGuestExpiryFixture(55);
  const secondCandidate = game.disciples.find(({ id }) => id === 4);
  secondCandidate.tags = [9];

  const deferredCreator = structuredClone(secondCandidate);
  Object.assign(deferredCreator, {
    id: 5,
    name: '先插入、延後提交',
    tags: [0],
    nativeCreationCoverage: 'partial-test-native-adday-creator',
  });
  deferredCreator.nativeAppearance[0] = deferredCreator.id;
  const immediatelyAppendedCreator = structuredClone(secondCandidate);
  Object.assign(immediatelyAppendedCreator, {
    id: 6,
    name: '後插入、先提交',
    tags: [9],
    nativeCreationCoverage: 'partial-test-native-event71-creator',
  });
  immediatelyAppendedCreator.nativeAppearance[0] = immediatelyAppendedCreator.id;

  // During one xun, ID 5 can be created into a deferred list before an event-71
  // child with ID 6 is appended directly. The physical commit order is then
  // the reverse of the native Dictionary insertion order.
  game.disciples.push(immediatelyAppendedCreator, deferredCreator);
  game.nextDiscipleId = 7;
  game.nativeImportMetadata.nativePostLoadCreatedPersonIds = [5, 6];

  const result = advanceSeason(game, () => 0.2);
  const event55 = result.nativeGuestEvent55Resolutions.find(({ personId }) => personId === 0);

  assert.equal(event55?.status, 'applied', JSON.stringify(event55));
  assert.equal(event55?.targetPersonId, 5,
    'the creator inserted first occupies the sparse repair hole and is scanned first');
  assert.deepEqual(event55?.candidateSearch?.candidateDraws.map(({ candidateId }) => candidateId), [
    firstCandidateId, 4, 5,
  ]);
  assert.equal(event55?.candidateSearch?.nativeDictionaryOrderParityKnown, true);
  assert.equal(event55?.candidateSearch?.candidateOrder, 'native-dictionary-entry-slot-order');
});

test('sparse native load repair recreates missing people with the pinned partial creator projection', () => {
  const decoded = nativeFixture();
  decoded.tables.livepersons_n_value.records[0].id = 0;
  decoded.tables.livepersons_n_value.records[1].id = 2;

  const imported = convertNativeSaveToGame(decoded);
  assert.equal(imported.report.nativeLoadRepairPlan.status, 'pending');
  assert.deepEqual(imported.report.nativeLoadRepairPlan.sourcePersonIdsInOrder, [0, 2]);
  assert.deepEqual(imported.report.nativeLoadRepairPlan.missingTargetIds, [1]);
  assert.deepEqual(imported.report.nativeLoadRepairPlan.creatorIdsInOrder, [3]);
  assert.deepEqual(imported.report.nativeLoadRepairPlan.expectedDictionaryIdsInOrder, [0, 2, 1]);

  const stagedRng = createNativeUnityRandom([11111103, 68888889, 29999997, 88888887]);
  const beforeRng = stagedRng.getState();
  const result = applyNativeLoadRepairs(imported.game, stagedRng.clone());

  assert.equal(result.status, 'applied-partial');
  assert.equal(result.applied, 1);
  assert.ok(result.randomDraws > 0);
  assert.notDeepEqual(result.rngStateAfter, beforeRng,
    'creator generation advances only the staged RNG supplied by the import transaction');
  assert.deepEqual(imported.game.disciples.map(({ id }) => id), [0, 2],
    'failed or staged import work does not mutate the original converted game');

  const repaired = result.game;
  const generated = repaired.disciples.find(({ id }) => id === 1);
  assert.ok(generated);
  assert.equal(generated.nativeLoadRepairCreatorId, 3);
  assert.equal(generated.nativeLoadRepairTargetId, 1);
  assert.equal(generated.age, 0);
  assert.equal(generated.agecount, 36,
    'root.creatperson preserves the native constructor age-count default');
  assert.equal(generated.fami, 0);
  assert.equal(generated.realm, 0);
  assert.equal(generated.layer, 0);
  assert.equal(generated.nativeAgeKnown, true);
  assert.equal(generated.nativeFamiKnown, true);
  assert.equal(generated.nativeLevelKnown, true);
  assert.equal(generated.nativeLinggenDataKnown, true);
  assert.equal(generated.nativeTagsKnown, true);
  assert.deepEqual(generated.nativeFlags, [],
    'root.creatperson constructs an empty native flags list and does not add a flag on this repair route');
  assert.equal(generated.nativeHistoryContainersKnown, true,
    'person..ctor initializes both native history lists before the repaired person is returned');
  assert.deepEqual(generated.nativeHistoryEvents, [],
    "the repaired person's constructor history list has no modeled personal events yet");
  assert.deepEqual(generated.equipmentIds, Array(5).fill(null),
    'the sparse-repair creator route has no equipped prototype items');
  assert.deepEqual(generated.nativeEquipmentSlotsKnown, Array(5).fill(true),
    'the sparse-repair person starts with every equipment slot known empty');
  assert.deepEqual(generated.nativeFaceKey, [],
    'the sparse-repair person starts with an empty person.facekey custom list');
  assert.deepEqual(generated.nativeFaceValue, [],
    'the sparse-repair person starts with an empty person.facevalue custom list');
  assert.equal(generated.nativePersonFaceListsKnown, true,
    'the mapped sparse-repair route retains constructor provenance for both custom lists');
  assert.equal(generated.nativeCreationUnknowns.some((unknown) => /facekey\/facevalue 與 history\/_history 僅映射到建構器空列表狀態/.test(unknown)), true,
    'the remaining creator-field unknown distinguishes constructor-empty list state from later cache/helper behavior');
  assert.equal(generated.nativeCreationUnknowns.some((unknown) => unknown.includes(
    'dns.saveface 靜態初始化及 qsavegame 佇列追加／清除路徑已釘定',
  )), true, 'the disclosure distinguishes pinned queue construction/flush behavior from unresolved archive acceptance');
  assert.equal(generated.nativeCreationUnknowns.some((unknown) => unknown.includes(
    'dns.personsface[暫存 creator ID]，不是直接加入 dns.saveface 佇列；qsavegame 已釘定的 persons_face.sa 追加路徑只序列化 dns.saveface.re',
  )), true, 'the disclosure distinguishes the creator-ID runtime face cache from the persisted queue writer');
  assert.equal(generated.nativeSparseRepairEffect0Known, true,
    'a fully resolved sparse-repair addbookeff collection records its computed effect0 as known');
  assert.equal(generated.nativeSparseRepairEffectTailKnown, true,
    'root.creatperson and addbookeff leave constructor-zero effect1/effect2 vectors unchanged');
  assert.equal(generated.effects[0][10], 5,
    'the known global book collection is applied to the repaired person effect0');
  assert.deepEqual(generated.effects[1], Array(11).fill(0));
  assert.deepEqual(generated.effects[2], Array(11).fill(0));
  assert.equal(generated.nativeCreationCoverage, 'partial-root-loadgame-creatperson-repair');
  assert.equal(generated.masterId, -1);
  assert.equal(generated.fatherId, -1);
  assert.equal(generated.motherId, -1);
  assert.equal(generated.nativeMasterKnown, true);
  assert.equal(generated.nativeFatherKnown, true);
  assert.equal(generated.nativeMotherKnown, true);
  assert.equal(generated.par0, -1);
  assert.equal(generated.nativePar0Known, true);
  assert.equal(generated.enemy0, -1);
  assert.equal(generated.nativeEnemy0Known, true);
  assert.equal(generated.nativeType1, 0);
  assert.equal(generated.nativeOnStar, false);
  assert.equal(generated.nativeDojob1, false);
  assert.equal(generated.nativePetId, -1);
  assert.equal(generated.nativePetIdKnown, true);
  assert.equal(generated.nativeLegacyId, -1);
  assert.equal(generated.nativeLegacyIdKnown, true);
  assert.equal(generated.nativeBorn, true);
  assert.equal(generated.nativeLvupTime, 0);
  assert.equal(generated.nativeExpSpeed, 0);
  assert.equal(generated.nativeExpSpeedProjectionKnown, true);
  assert.equal(generated.nativeLvupsrate, 100,
    'person..ctor initializes the native breakthrough success rate to 100 before later cday refresh');
  assert.equal(generated.nativeLvupsrateKnown, true,
    'the sparse-repair route has not reached the later cday cache writer');
  assert.equal(generated.nativeLvupdrate, 0,
    'person..ctor leaves the native breakthrough death-rate cache at fresh-object zero before cday');
  assert.equal(generated.nativeLvupdrateKnown, true);
  assert.equal(generated.partnerId, -1);
  assert.equal(generated.nativePartnerKnown, true);
  assert.equal(generated.partner0, -1);
  assert.equal(generated.nativePartner0Known, true);
  assert.equal(generated.nativeConstructorListsKnown, true);
  assert.deepEqual(generated.childrenIds, []);
  assert.deepEqual(generated.apprenticeIds, []);
  assert.deepEqual(generated.friends, []);
  assert.deepEqual(generated.refriends, []);
  assert.deepEqual(generated.enemies, []);
  assert.equal(generated.fu, 0);
  assert.equal(generated.nativeFuKnown, true);
  assert.deepEqual(generated.nativeWork, Array(8).fill(0));
  assert.deepEqual(generated.nativeLinggenWork, Array(8).fill(0));
  assert.equal(generated.nativeWorkProjectionStatus, 'constructor-default');
  assert.deepEqual(generated.nativeBookIds, []);
  assert.equal(generated.nativeAppearanceStatus, 'unresolved-load-repair-face-rekey');
  assert.equal(generated.nativeAppearance, undefined,
    'the generated creator face is not rebound to the repaired target ID without a saved target face row');
  assert.notEqual(generated.nativeFaceSaveQueued, true,
    'the repaired person is not marked with a target-face queue entry when that source row is absent');
  assert.deepEqual(repaired.nativeFaceSaveQueue, [
    { personId: 0, serializedJson: '' },
    { personId: 2, serializedJson: '' },
    { personId: 1, serializedJson: '' },
  ], 'the post-repair loadgame face pass queues JsonUtility.ToJson(null) for the repaired target lookup miss');
  assert.deepEqual(repaired.nativeOrphanPersonFaceVectors['3'], generated.nativeLoadRepairGeneratedAppearance,
    'root.creatperson stores the generated vector under its temporary creator ID before loadgame rekeys the person');
  assert.equal(repaired.nativeImportMetadata.nativeLoadRepairPlan.status, 'applied');
  assert.deepEqual(repaired.nativeImportMetadata.persons0OrderProvenance.expectedDictionaryIdsInOrder, [0, 2, 1]);
  assert.equal(isValidGameSave(repaired), true);

  const archiveForProjection = structuredClone(decoded.tables);
  archiveForProjection.livepersons_n_value.format = 're-envelope';
  archiveForProjection.livepersons_n_value.recordEncodings = Array(archiveForProjection.livepersons_n_value.records.length)
    .fill('json-string');
  archiveForProjection.persons_face.format = 'bare-json-sequence';
  archiveForProjection.persons_face.recordEncodings = Array(archiveForProjection.persons_face.records.length)
    .fill('json-string');
  const archiveProjection = projectNativeDeadPersonArchive(archiveForProjection, repaired);
  assert.deepEqual([...archiveProjection.projectedPersonFaceIds], [0, 2, 1],
    'the native face queue projection includes repaired-person lookup misses after the imported-person entries');
  assert.deepEqual(archiveProjection.archive.persons_face.records.slice(-3), ['', '', ''],
    'the sparse-repair face misses serialize as native empty-string records without fabricated vectors');
  assert.deepEqual([...archiveProjection.projectedPartialLivePersonIds], [1],
    'the exact sparse-repair route emits a partial archive candidate row after import acceptance');
  assert.deepEqual(archiveProjection.archive.livepersons_n_value.records.map(({ id }) => id), [0, 2, 1]);
  assert.deepEqual(archiveProjection.archive.livepersons_n_value.recordEncodings, [
    'json-string', 'json-string', 'json-string',
  ]);
  const repairCandidate = archiveProjection.archive.livepersons_n_value.records.find(({ id }) => id === 1);
  assert.equal(Object.keys(repairCandidate).length, 64,
    'the mapped import-to-archive fixture emits a value for every observed live-person row field');
  assert.deepEqual({
    type1: repairCandidate.type1,
    _onstar: repairCandidate._onstar,
    dojob1: repairCandidate.dojob1,
    _guest: repairCandidate._guest,
    _leave: repairCandidate._leave,
    onevent: repairCandidate.onevent,
    ispet: repairCandidate.ispet,
    _fly: repairCandidate._fly,
    nomoney: repairCandidate.nomoney,
    _pet: repairCandidate._pet,
    _legacy: repairCandidate._legacy,
    born: repairCandidate.born,
    lvuptime: repairCandidate.lvuptime,
    _writenum: repairCandidate._writenum,
    _expspeed: repairCandidate._expspeed,
    _lvupsrate: repairCandidate._lvupsrate,
    master: repairCandidate.master,
    father: repairCandidate.father,
    mother: repairCandidate.mother,
    children: repairCandidate.children,
    apprentices: repairCandidate.apprentices,
    friends: repairCandidate.friends,
    refriends: repairCandidate.refriends,
    enemy: repairCandidate.enemy,
    partner: repairCandidate.partner,
    _partner0: repairCandidate._partner0,
    _fu: repairCandidate._fu,
    _work: repairCandidate._work,
    _lg_work: repairCandidate._lg_work,
    books: repairCandidate.books,
    facekey: repairCandidate.facekey,
    facevalue: repairCandidate.facevalue,
    equip: repairCandidate.equip,
  }, {
    type1: 0,
    _onstar: false,
    dojob1: false,
    _guest: false,
    _leave: false,
    onevent: false,
    ispet: false,
    _fly: false,
    nomoney: false,
    _pet: -1,
    _legacy: -1,
    born: true,
    lvuptime: 0,
    _writenum: 0,
    _expspeed: 0,
    _lvupsrate: 100,
    master: -1,
    father: -1,
    mother: -1,
    children: [],
    apprentices: [],
    friends: [],
    refriends: [],
    enemy: [],
    partner: -1,
    _partner0: -1,
    _fu: 0,
    _work: Array(8).fill(0),
    _lg_work: Array(8).fill(0),
    books: [],
    facekey: [],
    facevalue: [],
    equip: Array(5).fill(-1),
  });
});

test('sparse native load repair binds saved target faces after rekey and lets later face rows win', () => {
  const decoded = nativeFixture();
  decoded.tables.livepersons_n_value.records[0].id = 0;
  decoded.tables.livepersons_n_value.records[1].id = 2;
  const targetFace = generateNativePersonAppearance(3, 1, (minimum) => minimum);
  const creatorIdFace = appearance(3, 4);
  decoded.tables.persons_face.records.push({ re: targetFace }, { re: creatorIdFace });

  const imported = convertNativeSaveToGame(decoded);
  assert.deepEqual(imported.game.nativeOrphanPersonFaceVectors['1'], targetFace);
  assert.deepEqual(imported.game.nativeOrphanPersonFaceVectors['3'], creatorIdFace);

  const stagedRng = createNativeUnityRandom([11111103, 68888889, 29999997, 88888887]);
  const result = applyNativeLoadRepairs(imported.game, stagedRng.clone());
  assert.equal(result.status, 'applied-partial');

  const repaired = result.game;
  const generated = repaired.disciples.find(({ id }) => id === 1);
  assert.deepEqual(generated.nativeAppearance, targetFace,
    'the saved persons_face vector keyed by the repaired target ID is visible to the rekeyed person');
  assert.equal(generated.nativeAppearanceStatus, 'restored-from-native-persons-face');
  assert.equal(generated.nativeFaceSaveQueued, true,
    'root.loadgame requeues the restored target-ID face after repairing the person dictionary');
  assert.equal(Object.hasOwn(repaired.nativeOrphanPersonFaceVectors, '1'), false,
    'a source face moved from the orphan cache once the target person exists');
  assert.deepEqual(repaired.nativeOrphanPersonFaceVectors['3'], creatorIdFace,
    'the later /persons_face load replaces the earlier temporary creator cache at the same key');
  assert.deepEqual(decoded.tables.persons_face.records.at(-1), { re: creatorIdFace },
    'the original decoded persons_face table remains unchanged while the runtime cache is overwritten');
  assert.equal(repaired.nativeImportMetadata.nativeAppearanceVectorsImported, 1,
    'the imported target vector is counted; source fixture face IDs 11 and 12 are outside this sparse roster');
  assert.equal(isValidGameSave(repaired), true);
});

test('sparse repair carries a temporary creator face into a later hole only when no saved face row replaces it', () => {
  const decoded = nativeFixture();
  decoded.tables.livepersons_n_value.records[0].id = 0;
  decoded.tables.livepersons_n_value.records[1].id = 4;
  const targetFaces = [1, 2, 3].map((id) => generateNativePersonAppearance(3, id, (minimum) => minimum));
  decoded.tables.persons_face.records.push(...targetFaces.map((re) => ({ re })));
  const sourceFaces = structuredClone(decoded.tables.persons_face.records);

  const imported = convertNativeSaveToGame(decoded);
  assert.deepEqual(imported.report.nativeLoadRepairPlan.missingTargetIds, [1, 2, 3]);
  assert.deepEqual(imported.report.nativeLoadRepairPlan.creatorIdsInOrder, [2, 3, 5]);
  const result = applyNativeLoadRepairs(
    imported.game,
    createNativeUnityRandom([11111103, 68888889, 29999997, 88888887]).clone(),
  );
  assert.equal(result.status, 'applied-partial');

  for (const id of [1, 2, 3]) {
    assert.deepEqual(result.game.disciples.find(({ id: personId }) => personId === id).nativeAppearance,
      targetFaces[id - 1], `the later persons_face row for repaired ID ${id} wins`);
  }
  assert.equal(Object.hasOwn(result.game.nativeOrphanPersonFaceVectors, '2'), false,
    'creator ID 2 first occupies target ID 2, then that target face is consumed by the next repair');
  assert.equal(Object.hasOwn(result.game.nativeOrphanPersonFaceVectors, '3'), false,
    'creator ID 3 first occupies target ID 3, then that target face is consumed by the next repair');
  assert.deepEqual(decoded.tables.persons_face.records, sourceFaces,
    'sparse repair does not mutate the serialized source rows');
  assert.equal(isValidGameSave(result.game), true);
});

test('sparse repair reuses a prior temporary creator face when a later hole has no saved face row', () => {
  const decoded = nativeFixture();
  decoded.tables.livepersons_n_value.records[0].id = 0;
  decoded.tables.livepersons_n_value.records[1].id = 4;
  const sourceFaces = structuredClone(decoded.tables.persons_face.records);
  const imported = convertNativeSaveToGame(decoded);
  assert.deepEqual(imported.report.nativeLoadRepairPlan.creatorIdsInOrder, [2, 3, 5]);

  const result = applyNativeLoadRepairs(
    imported.game,
    createNativeUnityRandom([11111103, 68888889, 29999997, 88888887]).clone(),
  );
  assert.equal(result.status, 'applied-partial');

  const targetOne = result.game.disciples.find(({ id }) => id === 1);
  const targetTwo = result.game.disciples.find(({ id }) => id === 2);
  const targetThree = result.game.disciples.find(({ id }) => id === 3);
  assert.equal(targetOne.nativeAppearance, undefined,
    'target 1 remains a true face-key miss when no earlier creator populated key 1');
  assert.deepEqual(targetTwo.nativeAppearance, targetOne.nativeLoadRepairGeneratedAppearance,
    'temporary creator ID 2 remains cached and is found when target 2 is processed');
  assert.deepEqual(targetThree.nativeAppearance, targetTwo.nativeLoadRepairGeneratedAppearance,
    'temporary creator ID 3 remains cached and is found when target 3 is processed');
  assert.deepEqual(result.game.nativeFaceSaveQueue.map(({ personId, serializedJson, vector }) => ({
    personId,
    serializedJson,
    vector: vector ? vector[0] : undefined,
  })), [
    { personId: 0, serializedJson: '', vector: undefined },
    { personId: 4, serializedJson: '', vector: undefined },
    { personId: 1, serializedJson: '', vector: undefined },
    { personId: 2, serializedJson: undefined, vector: 2 },
    { personId: 3, serializedJson: undefined, vector: 3 },
  ], 'the ordered savenewface queue distinguishes a true miss from a prior creator-key hit');
  assert.deepEqual(decoded.tables.persons_face.records, sourceFaces,
    'cache reuse does not mutate the original persons_face rows');
  assert.equal(isValidGameSave(result.game), true);
});

test('sparse repair target face survives archive projection and local directory round-trip', () => {
  const decoded = nativeFixture();
  decoded.tables.livepersons_n_value.records[0].id = 0;
  decoded.tables.livepersons_n_value.records[1].id = 2;
  const targetFace = generateNativePersonAppearance(3, 1, (minimum) => minimum);
  decoded.tables.persons_face.records.push({ re: targetFace });

  const imported = convertNativeSaveToGame(decoded);
  const stagedRng = createNativeUnityRandom([11111103, 68888889, 29999997, 88888887]);
  const repaired = applyNativeLoadRepairs(imported.game, stagedRng.clone()).game;
  const archive = {
    livepersons_n_value: {
      format: 'bare-json-sequence',
      records: decoded.tables.livepersons_n_value.records,
      recordEncodings: decoded.tables.livepersons_n_value.records.map(() => 'json-string'),
    },
    deadpersons_n_value: { format: 'bare-json-sequence', records: [], recordEncodings: [] },
    persons_face: {
      format: 'bare-json-sequence',
      records: decoded.tables.persons_face.records,
      recordEncodings: decoded.tables.persons_face.records.map(() => 'json-string'),
    },
  };
  const sourceFaceRows = structuredClone(archive.persons_face.records);

  const projection = projectNativeDeadPersonArchive(archive, repaired);

  assert.deepEqual([...projection.projectedPersonFaceIds], [0, 2, 1],
    'loadgame queues the null serialization for both missing source faces before the repaired target vector');
  assert.deepEqual(projection.archive.persons_face.records, [
    ...sourceFaceRows,
    '',
    '',
    { re: targetFace },
  ], 'the complete ordered savenewface queue is appended after the imported face rows');
  assert.deepEqual(archive.persons_face.records, sourceFaceRows,
    'face projection leaves the imported archive immutable');

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_face.records, [
    ...sourceFaceRows,
    '',
    '',
    { re: targetFace },
  ]);
  assert.deepEqual(roundTrip.tables.persons_face.recordEncodings,
    sourceFaceRows.map(() => 'json-string').concat('json-value', 'json-value', 'json-string'));
});

test('sparse repair preserves a present malformed target face instead of queueing a null miss', () => {
  const decoded = nativeFixture();
  decoded.tables.livepersons_n_value.records[0].id = 0;
  decoded.tables.livepersons_n_value.records[1].id = 2;
  const malformedTargetFace = [1, 3, 99];
  decoded.tables.persons_face.records.push({ re: malformedTargetFace });

  const imported = convertNativeSaveToGame(decoded);
  assert.deepEqual(imported.game.nativeOrphanPersonFaceVectors['1'], malformedTargetFace,
    'the source dictionary key and raw non-empty vector survive even though it cannot drive the renderer');

  const stagedRng = createNativeUnityRandom([11111103, 68888889, 29999997, 88888887]);
  const repaired = applyNativeLoadRepairs(imported.game, stagedRng.clone()).game;
  const generated = repaired.disciples.find(({ id }) => id === 1);
  assert.equal(generated.nativeAppearance, undefined,
    'a malformed vector is not treated as a renderable 22-slot appearance');
  assert.equal(generated.nativeAppearanceStatus, 'unresolved-present-malformed-native-persons-face-vector');
  assert.deepEqual(repaired.nativeOrphanPersonFaceVectors['1'], malformedTargetFace,
    'the raw source row remains available as the present target key');
  assert.deepEqual(repaired.nativeFaceSaveQueue, [
    { personId: 0, serializedJson: '' },
    { personId: 2, serializedJson: '' },
    {
      personId: 1,
      serializationStatus: 'unresolved-native-face-vector-json',
      rawVector: malformedTargetFace,
    },
  ], 'the two misses queue null output, while the present malformed key remains an unresolved serialization call');
  assert.equal(isValidGameSave(repaired), true,
    'save validation accepts the preserved archive-only raw vector without claiming it is renderable');

  const sourceFaceRows = structuredClone(decoded.tables.persons_face.records);
  const archive = {
    livepersons_n_value: {
      format: 'bare-json-sequence',
      records: decoded.tables.livepersons_n_value.records,
      recordEncodings: decoded.tables.livepersons_n_value.records.map(() => 'json-string'),
    },
    deadpersons_n_value: { format: 'bare-json-sequence', records: [], recordEncodings: [] },
    persons_face: {
      format: 'bare-json-sequence',
      records: sourceFaceRows,
      recordEncodings: sourceFaceRows.map(() => 'json-string'),
    },
  };
  const projection = projectNativeDeadPersonArchive(archive, repaired);
  assert.deepEqual([...projection.projectedPersonFaceIds], [0, 2],
    'only the two known null-serialization queue entries are projected');
  assert.deepEqual([...projection.skippedPersonFaceIds], [1],
    'the present malformed key is surfaced as unresolved and cannot be silently exported');
  assert.deepEqual(projection.archive.persons_face.records.filter((row) => row?.re?.[0] === 1), [
    { re: malformedTargetFace },
  ], 'archive projection preserves the original malformed target row without appending an empty-string duplicate');
  assert.deepEqual(archive.persons_face.records, sourceFaceRows,
    'the source archive remains immutable');
});

test('sparse native load repair fails closed for non-live source rows and tampered creator sequences', () => {
  const nonLive = nativeFixture();
  nonLive.tables.livepersons_n_value.records[0].id = 0;
  nonLive.tables.livepersons_n_value.records[1].id = 2;
  nonLive.tables.livepersons_n_value.records[1]._live = false;
  const nonLiveImport = convertNativeSaveToGame(nonLive);
  assert.equal(nonLiveImport.report.nativeLoadRepairPlan.status, 'unresolved');
  assert.equal(
    applyNativeLoadRepairs(nonLiveImport.game, createNativeUnityRandom([1, 2, 3, 4])).status,
    'unresolved',
  );

  const sparse = nativeFixture();
  sparse.tables.livepersons_n_value.records[0].id = 0;
  sparse.tables.livepersons_n_value.records[1].id = 2;
  const imported = convertNativeSaveToGame(sparse);
  imported.game.nativeImportMetadata.nativeLoadRepairPlan.creatorIdsInOrder[0] = 4;
  const rng = createNativeUnityRandom([11111103, 68888889, 29999997, 88888887]);
  const before = rng.getState();
  const result = applyNativeLoadRepairs(imported.game, rng);
  assert.equal(result.status, 'unresolved');
  assert.equal(result.reason, 'native-load-repair-plan-sequence-mismatch');
  assert.deepEqual(rng.getState(), before, 'invalid plan rejection occurs before creator RNG draws');
});

test('converts native people, roles, relations, equipment, books, legacies and maps losslessly where mapped', () => {
  const decoded = nativeFixture();
  const { category0: storedStyleFace, category4: importedFace, category4Conflict } = decoded.expectedEquipmentFaces;
  decoded.tables.livepersons_n_value.records[1].books = [];
  const { game, report } = convertNativeSaveToGame(decoded);
  assert.equal(isValidGameSave(game), true);
  assert.equal(game.sectName, '測試仙門');
  assert.deepEqual([game.year, game.month, game.xun, game.seasonCount, game.gameSpeedIndex], [2, 2, 2, 40, 2]);
  assert.equal(game.nativeYearCache, 2, 'loading runs preloopgame -> redate before the first processed xun');
  assert.equal(game.resources.nativeDrugInventoryKnown, false,
    'the native .sa archive does not include the separate root.drugs account array');
  assert.equal(game.nativeSaveMaps.ints.year, 2, 'the load-time redate populates the native year cache');
  assert.deepEqual(game.rootEffect, Array(11).fill(0),
    'loadgame keeps the root constructor\'s newly allocated zero-filled Single[11] cache');
  assert.equal(game.nativeRootEffectKnown, true,
    'the first root.ctoday refresh has not run yet, so its constructor cache is exactly zero');
  assert.equal(game.sectMasterId, 11);
  assert.deepEqual(game.nativeFightTargets, [true, false, false, false, false, false, false, false]);
  assert.deepEqual(game.workforceCounts, { herbs: 2, mining: 1, alchemy: 0, forge: 3 });
  assert.equal(game.disciples[0].nativeExpSpeed, 0.5,
    'the native _expspeed cache is preserved for the home-page per-xun display');
  assert.equal(game.disciples[0].nativePartnerKnown, true,
    'the imported numeric person.partner value is preserved as known even if other relation lists are incomplete');
  assert.equal(game.disciples[0].partnerId, null,
    'the imported -1 no-partner sentinel remains distinct from the fresh-constructor zero value');
  assert.equal(game.disciples[0].nativeLvupsrate, 63.125,
    'the native _lvupsrate float cache is preserved from the original person row');
  assert.equal(game.disciples[0].fu, 3, 'the native _fu field is imported when present');
  assert.equal(game.disciples[0].nativeFuKnown, true);
  assert.equal(game.nativeSaveMaps.ints.w2, 5, 'the separate native w2 count stays available to cw2speed ledger settlement');
  assert.deepEqual(game.resources.pillItems, { 0: 2, 1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 7: 0, 8: 0, 9: 0, 10: 0 });
  assert.deepEqual([game.resources.nativeItems[1], game.resources.nativeItems[2], game.resources.nativeItems[10]], [undefined, 8, 6],
    'native people, grass0 and rock0 ledgers join the resource IDs used by recipe checks');
  assert.equal(game.disciples[0].name, '青雲');
  assert.equal(game.disciples[0].nativeOnChange, true,
    'an explicit native onchange flag survives save import');
  assert.deepEqual(game.disciples[0].nativeAppearance, appearance(11, 3),
    'persons_face vectors join to live people by their embedded native ID, independent of row order');
  assert.equal(game.disciples[0].nativeFaceSaveQueued, true,
    'root.loadgame queues an existing personsface vector through savenewface for persistence');
  assert.deepEqual(game.disciples[1].nativeAppearance, appearance(12, 4));
  assert.deepEqual(game.nativeFaceSaveQueue, [
    { personId: 11, vector: appearance(11, 3) },
    { personId: 12, vector: appearance(12, 4) },
  ], 'import snapshots restored vectors in the reconstructed person order');
  assert.equal(nativePersonFaceLayers(game.disciples[0].nativeAppearance, game.disciples[0].age).nativeType, 3,
    'an imported appearance vector flows directly into the playable avatar renderer');
  assert.equal(game.disciples[0].nativeLegacyId, 42);
  assert.equal(game.disciples[0].nativeLegacyIdKnown, true);
  assert.equal(game.disciples[0].equipmentIds[0], 1);
  assert.equal(game.disciples[0].equipmentIds[4], 4);
  assert.deepEqual(game.disciples[0].nativeEquipmentSlotsKnown, [true, true, true, true, true]);
  assert.equal(game.equipment[0].nativeId, 31);
  assert.equal(game.equipment[0].maker, 27, 'the native creator ID survives duplicate-row resolution and import');
  assert.equal(game.equipment[0].name, '最後寫入的法器紀錄', 'duplicate native IDs use the final dictionary value');
  assert.equal(game.equipment[0].nativeName, '最後寫入的法器紀錄');
  assert.equal(game.equipment[0].nativeNameKnown, true,
    'event142 equip{category}_{id} resolves only a saved nonempty native _name');
  assert.equal(game.equipment[1].nativeNameKnown, true,
    'unowned native items also retain their exact saved names for historical tokens');
  assert.equal(game.equipment[0].effects[4], 7);
  assert.equal(game.equipment[1].nativeId, 32, 'unowned stock records are imported even without a person slot reference');
  assert.equal(game.equipment[2].nativeOwner, 99, 'records owned by a person outside the live roster remain present');
  assert.equal(game.equipment[3].categoryId, 4);
  assert.equal(game.equipment[3].name, '第四類最後寫入法器');
  assert.equal(game.equipment[3].effects[4], 9);
  assert.deepEqual(game.nativeEquipmentFacesByCategory['0']['31'], storedStyleFace,
    'category-zero faces join by category and native ID while preserving stored color slots');
  assert.equal(game.nativeEquipmentFacesByCategory['4']['51'], undefined,
    'a malformed final duplicate shadows earlier valid vectors instead of reviving stale data');
  assert.equal(game.nativeEquipmentFacesByCategory['4']['31'], undefined,
    'a matching ID in another equipment category does not create a cross-category face join');
  assert.deepEqual(game.nativeEquipmentFacesByCategory['4']['52'], category4Conflict,
    'a category-local conflicting ID keeps the final serialized vector');
  assert.equal(isValidGameSave(game), true, 'stored RGBMA fields remain valid even when they differ from fresh-generation constants');
  assert.equal(nativePersonFaceLayers(storedStyleFace, 100, { allowMissingCloth: true }).nativeType, 3,
    'the renderer accepts an imported stored face with its original color slots');
  assert.equal(game.techniques[0].nativeImportedRecord.nativeId, 7);
  assert.equal(game.disciples[0].effects[0][10], 5,
    'loadgame addbookeff applies the global native book collection to a matching person');
  assert.equal(game.disciples[1].effects[0][10], 5,
    'the native refresh enumerates dns.books and does not filter by person.books membership');
  assert.deepEqual(report.bookEffectRefresh, {
    refreshedPeople: 2,
    unresolvedPeople: 0,
    eligibleBookApplications: 2,
    conditionMismatches: 0,
  });
  assert.equal(game.nativeLegacyRecords[0].id, 42);
  assert.equal(game.nativeLegacyRecords[0].name, '', 'the empty native _name lazy-generation sentinel survives import');
  assert.equal(report.peopleImported, 2);
  assert.equal(report.nativeAppearanceVectorsImported, 2);
  assert.equal(report.equipmentImported, 5);
  assert.equal(report.equipmentAvailable, 7);
  assert.equal(report.equipmentReferenced, 2);
  assert.equal(report.equipmentUnimported, 0);
  assert.equal(report.equipmentDuplicateRowsCollapsed, 2);
  assert.equal(game.nativeImportMetadata.equipmentCollectionKnown, true,
    'the import marks the five native equipment dictionaries complete only when every item has a known mar flag');
  assert.deepEqual({
    tables: report.nativeEquipmentFaceTablesAvailable,
    available: report.nativeEquipmentFacesAvailable,
    imported: report.nativeEquipmentFacesImported,
    duplicateRows: report.nativeEquipmentFaceDuplicateRowsCollapsed,
    conflicts: report.nativeEquipmentFaceConflictIdsSkipped,
    orphans: report.nativeEquipmentFaceOrphanRowsSkipped,
    invalid: report.nativeEquipmentFaceInvalidRowsSkipped,
  }, { tables: 2, available: 8, imported: 2, duplicateRows: 4, conflicts: 0, orphans: 1, invalid: 2 });
  const savedValues = new Map();
  const storage = { getItem: (key) => savedValues.get(key) ?? null, setItem: (key, value) => savedValues.set(key, value) };
  assert.equal(saveGame(game, storage), true);
  assert.deepEqual(loadSavedGame(storage).nativeEquipmentFacesByCategory, game.nativeEquipmentFacesByCategory,
    'imported category-indexed face vectors survive prototype save/load');
  assert.equal(report.historyRecordsAvailable, 1);
});

test('native book import uses the last row for each ID without rewriting the source archive', () => {
  const decoded = nativeFixture();
  const original = decoded.tables.books_n_value.records[0];
  decoded.tables.books_n_value = {
    format: 'bare-json-sequence',
    records: [
      { ...original, unparsed: { original: [1, null, 'kept'] } },
      { ...original, id: 8, _name: '另一卷', effect: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 3] },
      { ...original, author: 12, _name: '最後寫入卷',
        effect: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 6], unparsed: { replacement: [false, 4] } },
    ],
  };
  const sourceBooks = structuredClone(decoded.tables.books_n_value);

  const { game, report } = convertNativeSaveToGame(decoded);

  assert.deepEqual(game.techniques.map(({ id, name }) => ({ id, name })), [
    { id: 7, name: '最後寫入卷' }, { id: 8, name: '另一卷' },
  ], 'dictionary replacement retains the ID insertion order and final saved name');
  assert.equal(game.techniques[0].nativeImportedRecord.authorId, 12);
  assert.equal(game.techniques[0].nativeImportedRecord.effect[10], 6);
  assert.equal(game.disciples[0].effects[0][10], 9,
    'load-time addbookeff applies each effective dictionary value once');
  assert.equal(report.booksImported, 2);
  assert.equal(report.bookEffectRefresh.eligibleBookApplications, 4);
  assert.deepEqual(decoded.tables.books_n_value, sourceBooks,
    'duplicate raw rows and unknown fields remain unmodified rather than merged or invented');

  const savedValues = new Map();
  const storage = { getItem: (key) => savedValues.get(key) ?? null, setItem: (key, value) => savedValues.set(key, value) };
  assert.equal(saveGame(game, storage), true);
  assert.deepEqual(loadSavedGame(storage).techniques, game.techniques);
  const uuid = 'ab12345678-90ab-cdef-1234-567890abcdef';
  const archive = { tables: { books_n_value: decoded.tables.books_n_value }, maps: {} };
  const roundTrip = decodeNativeSaveDirectory(encodeNativeSaveDirectory(archive, uuid), uuid);
  assert.deepEqual(roundTrip.tables.books_n_value.records, sourceBooks.records,
    'native codec round-trip retains all original rows and uninterpreted field values');
});

test('native _fu remains unknown when an older live-person record omits the optional field', () => {
  const decoded = nativeFixture();
  delete decoded.tables.livepersons_n_value.records[0]._fu;

  const { game } = convertNativeSaveToGame(decoded);
  const imported = game.disciples.find(({ id }) => id === 11);

  assert.equal(imported.nativeFuKnown, false);
  assert.equal(Object.hasOwn(imported, 'fu'), false,
    'an omitted native scalar is not normalized to a known zero');
});

test('preserves persons_face vectors whose IDs are absent from the live roster', () => {
  const decoded = nativeFixture();
  const orphanFace = appearance(99, 3);
  decoded.tables.persons_face.records.push({ re: orphanFace });

  const { game } = convertNativeSaveToGame(decoded);

  assert.deepEqual(game.nativeOrphanPersonFaceVectors['99'], orphanFace,
    'dns.personsface retains vectors for historical IDs outside dns.persons0');
  assert.equal(isValidGameSave(game), true, 'orphan face vectors survive normal save validation');
});

test('imports person.partner separately from person._partner0', () => {
  const decoded = nativeFixture();
  decoded.tables.livepersons_n_value.records[1]._partner0 = 11;
  const { game } = convertNativeSaveToGame(decoded);
  const candidate = game.disciples.find((item) => item.id === 12);

  assert.equal(candidate.partnerId, null, 'person.partner=-1 remains the no-partner value');
  assert.equal(candidate.partner0, 11, 'person._partner0 stays in its separate native field');
  assert.equal(candidate.nativePartnerKnown, true);
  assert.equal(candidate.nativePartner0Known, true);
});

test('tracks an omitted _partner0 as unknown instead of importing the -1 fallback as native state', () => {
  const decoded = nativeFixture();
  delete decoded.tables.livepersons_n_value.records[1]._partner0;
  const { game } = convertNativeSaveToGame(decoded);
  const candidate = game.disciples.find((item) => item.id === 12);

  assert.equal(candidate.partner0, -1, 'the runtime projection still has a safe integer fallback');
  assert.equal(candidate.nativePartner0Known, false);
  assert.equal(candidate.nativeRelationshipsKnown, false, 'the missing field prevents overclaiming a complete relationship record');
});

test('imports the native _pet ID link and tracks whether its payload was saved', () => {
  const decoded = nativeFixture();
  decoded.tables.livepersons_n_value.records[0]._pet = 12;
  delete decoded.tables.livepersons_n_value.records[1]._pet;
  const { game } = convertNativeSaveToGame(decoded);
  const source = game.disciples.find((item) => item.id === 11);
  const omitted = game.disciples.find((item) => item.id === 12);

  assert.equal(source.nativePetId, 12);
  assert.equal(source.nativePetIdKnown, true);
  assert.equal(omitted.nativePetIdKnown, false,
    'the importer does not treat its fallback numeric value as saved native evidence');
});

test('imports and locally saves the native sf.gd11 market bonus input', () => {
  const decoded = nativeFixture();
  decoded.maps.sf = mapSet({ gamespeed: 2, gd11: 5 });
  const { game } = convertNativeSaveToGame(decoded);
  assert.equal(game.nativeSaveMaps.sf.gd11, 5);
  const quote = getNativeMarketPreview(game, 'rock', 0);
  assert.equal(quote.saleBonusLevel, 5);
  assert.equal(quote.sellUnitPrice, 5);

  const savedValues = new Map();
  const storage = { getItem: (key) => savedValues.get(key) ?? null, setItem: (key, value) => savedValues.set(key, value) };
  assert.equal(saveGame(game, storage), true);
  assert.equal(loadSavedGame(storage).nativeSaveMaps.sf.gd11, 5);
});

test('native author book counts distinguish a missing list from a known empty list', () => {
  const decoded = nativeFixture();
  delete decoded.tables.livepersons_n_value.records[0].books;
  decoded.tables.livepersons_n_value.records[1].books = [];

  const { game } = convertNativeSaveToGame(decoded);
  assert.equal(Object.hasOwn(game.disciples[0], 'nativeBookIds'), false,
    'an omitted native person.books field stays unknown');
  assert.deepEqual(getNativeBookWritingCapacity(game.disciples[0]), {
    status: 'unknown', reason: 'nativeBookIds',
  });
  assert.deepEqual(game.disciples[1].nativeBookIds, [],
    'an explicitly serialized empty list remains a known zero count');
  assert.deepEqual(getNativeBookWritingCapacity(game.disciples[1]), {
    status: 'known', count: 0, limit: 0, canWrite: false,
  });
});

test('malformed native flags and book-ID lists remain unknown instead of becoming partial data', () => {
  const decoded = nativeFixture();
  const source = decoded.tables.livepersons_n_value.records[0];
  source.flags = [1, 0x80000000];
  source.books = [7, -1];
  const before = structuredClone(decoded);

  const { game } = convertNativeSaveToGame(decoded);
  assert.equal(Object.hasOwn(game.disciples[0], 'nativeFlags'), false,
    'a list with one out-of-range value must stay unknown as a whole');
  assert.equal(Object.hasOwn(game.disciples[0], 'nativeBookIds'), false,
    'book IDs must be nonnegative native Int32 values');
  assert.deepEqual(getNativeBookWritingCapacity(game.disciples[0]), {
    status: 'unknown', reason: 'nativeBookIds',
  });
  assert.equal(isValidGameSave(game), true,
    'invalid raw lists remain available in the immutable source row without overclaiming local knowledge');
  assert.deepEqual(decoded, before, 'native import does not mutate malformed source rows');

  const invalidLocal = structuredClone(game);
  invalidLocal.disciples[0].nativeFlags = [0x80000000];
  assert.equal(isValidGameSave(invalidLocal), false, 'local flags must fit the native Int32 field');
});

test('malformed native tags stay unknown without aborting import or altering the raw archive', () => {
  const cases = [
    {
      name: 'omitted tags',
      prepare: (source) => { delete source.tags; },
      projectedTags: [],
      expectedRaw: undefined,
    },
    {
      name: 'mixed valid and malformed tags',
      prepare: (source) => { source.tags = [2, '12', null, 12.5, 0x80000000, 12]; },
      projectedTags: [2, 12],
      expectedRaw: [2, '12', null, 12.5, 0x80000000, 12],
    },
    {
      name: 'non-list tags value',
      prepare: (source) => { source.tags = '12'; },
      projectedTags: [],
      expectedRaw: '12',
    },
  ];
  const uuid = 'ab12345678-90ab-cdef-1234-567890abcdef';

  for (const scenario of cases) {
    const decoded = nativeFixture();
    const source = decoded.tables.livepersons_n_value.records[0];
    scenario.prepare(source);
    decoded.tables.livepersons_n_value.format = 're-envelope';
    const rawTableBeforeImport = structuredClone(decoded.tables.livepersons_n_value);

    const { game } = convertNativeSaveToGame(decoded);
    const imported = game.disciples.find(({ id }) => id === 11);

    assert.deepEqual(imported.tags, scenario.projectedTags, `${scenario.name}: use only safe local Int32 values`);
    assert.equal(imported.nativeTagsKnown, false, `${scenario.name}: never claim the full tag list is known`);
    if (scenario.expectedRaw === undefined) {
      assert.equal(Object.hasOwn(imported.nativeImportedRecord, 'tags'), false,
        `${scenario.name}: retain the source row without fabricating a tags field`);
    } else {
      assert.deepEqual(imported.nativeImportedRecord.tags, scenario.expectedRaw,
        `${scenario.name}: retain the original malformed field in the source row`);
    }
    assert.equal(isValidGameSave(game), true, `${scenario.name}: the local playable save remains valid`);
    assert.deepEqual(decoded.tables.livepersons_n_value, rawTableBeforeImport,
      `${scenario.name}: conversion does not mutate the source archive`);

    const savedValues = new Map();
    const storage = {
      getItem: (key) => savedValues.get(key) ?? null,
      setItem: (key, value) => savedValues.set(key, value),
    };
    assert.equal(saveGame(game, storage), true, `${scenario.name}: sanitized game can be saved locally`);
    const reloaded = loadSavedGame(storage).disciples.find(({ id }) => id === 11);
    assert.deepEqual(reloaded.tags, scenario.projectedTags, `${scenario.name}: local projection survives reload`);
    assert.equal(reloaded.nativeTagsKnown, false, `${scenario.name}: unknown marker survives reload`);
    if (scenario.expectedRaw === undefined) {
      assert.equal(Object.hasOwn(reloaded.nativeImportedRecord, 'tags'), false);
    } else {
      assert.deepEqual(reloaded.nativeImportedRecord.tags, scenario.expectedRaw,
        `${scenario.name}: raw source field survives local save/reload`);
    }

    const archive = { tables: { livepersons_n_value: rawTableBeforeImport }, maps: {} };
    const roundTrip = decodeNativeSaveDirectory(encodeNativeSaveDirectory(archive, uuid), uuid);
    assert.deepEqual(roundTrip.tables.livepersons_n_value.records, rawTableBeforeImport.records,
      `${scenario.name}: encoded native archive round-trip preserves the untouched source table`);
  }
});

test('native guest flags distinguish an omitted list from a known empty list', () => {
  const missingFlags = nativeFixture();
  delete missingFlags.tables.livepersons_n_value.records[0].flags;
  missingFlags.tables.livepersons_n_value.records[0]._fami = 17;
  const missing = convertNativeSaveToGame(missingFlags).game;
  assert.equal(Object.hasOwn(missing.disciples[0], 'nativeFlags'), false,
    'an omitted native flags field stays unknown');
  const missingRolls = [0.99, 0.1, 0.99, 0.99, 0.99];
  const unresolved = expelDisciple(missing, 11, () => missingRolls.shift() ?? 0.99);
  assert.equal(unresolved.guestEventResult.status, 'unknown-flags',
    'missing flag data does not take the known no-special-flag selector path');
  assert.equal(unresolved.guestEventResult.remainingGuestEventUnknown, true);

  const emptyFlags = nativeFixture();
  emptyFlags.tables.livepersons_n_value.records[0].flags = [];
  emptyFlags.tables.livepersons_n_value.records[0]._fami = 17;
  const empty = convertNativeSaveToGame(emptyFlags).game;
  assert.deepEqual(empty.disciples[0].nativeFlags, [],
    'an explicitly serialized empty list remains known');
  const emptyRolls = [0.99, 0.1, 0.99, 0.99, 0.99];
  const resolved = expelDisciple(empty, 11, () => emptyRolls.shift() ?? 0.99);
  assert.equal(resolved.guestEventResult.status, 'scheduled-no-event',
    'known empty flags can follow the mapped generic guest selector');
  assert.equal(resolved.guestEventResult.remainingGuestEventUnknown, false);
});

test('native material float ledgers populate recipe inventory and stay synchronized after spending', () => {
  const decoded = nativeFixture();
  decoded.maps.ints.set('work01lv', 1);
  decoded.maps.floats.set('people', 12);
  decoded.maps.floats.set('rock0', 1000);
  const grassBalances = Array.from({ length: 8 }, (_, index) => 3 + index);
  const rockBalances = Array.from({ length: 8 }, (_, index) => 5 + index);
  rockBalances[0] = 1000;
  grassBalances.forEach((value, index) => decoded.maps.floats.set(`grass${index}`, value));
  rockBalances.forEach((value, index) => decoded.maps.floats.set(`rock${index}`, value));
  const { game } = convertNativeSaveToGame(decoded);

  assert.deepEqual(game.resources.nativeItems, Object.fromEntries([
    [1, 12],
    ...grassBalances.map((value, index) => [2 + index, value]),
    ...rockBalances.map((value, index) => [10 + index, value]),
  ]), 'all saved people, grass, and rock float keys map to their recovered native item IDs');
  assert.equal(game.resources.protectedPeople, 12);
  assert.equal(game.resources.ore, 1000);
  assert.equal(getGuardFormationUpgradePreview(game).ok, true,
    'the imported rock0 balance is available to the native formation recipe using resource ID 10');

  game.nativeSaveMaps.floats = { ...game.nativeFloats };
  assert.equal(upgradeGuardFormation(game).ok, true);
  assert.equal(game.nativeFloats.rock0, 0);
  assert.equal(game.nativeSaveMaps.floats.rock0, 0);
  assert.equal(game.resources.nativeItems[10], 0);
  assert.equal(game.resources.ore, 0);
  assert.equal(isValidGameSave(game), true);
});

test('missing native float people balance defaults to zero without borrowing an integer-map value', () => {
  const decoded = nativeFixture();
  decoded.maps.ints.set('people', 37);
  decoded.maps.ints.set('peoples', 91);
  decoded.maps.floats.delete('people');

  const { game } = convertNativeSaveToGame(decoded);

  assert.equal(game.resources.protectedPeople, 0,
    'mydicfloat.get_Item("people") uses its zero default when the float key is absent');
  assert.equal(Object.hasOwn(game.nativeSaveMaps.floats, 'people'), false,
    'the importer does not invent a native float ledger key');
  assert.equal(game.nativeSaveMaps.ints.people, 37,
    'an unrelated integer key remains preserved in the raw native map');
  assert.equal(game.nativeSaveMaps.ints.peoples, 91,
    'the separate native protected-population aggregate remains preserved');
  assert.equal(Object.hasOwn(game.resources.nativeItems, 1), false,
    'resource ID 1 is projected only from its native float ledger key');
});

test('native guard upgrade reads saved level independently of current defense', () => {
  for (const levelPresent of [true, false]) {
    const decoded = nativeFixture();
    if (levelPresent) decoded.maps.ints.set('work01lv', 0);
    decoded.maps.floats.set('rock0', 99);
    const { game } = convertNativeSaveToGame(decoded);
    assert.deepEqual(game.guardFormation, { level: 0, defense: 10 });
    assert.equal(isValidGameSave(game), true);
    assert.deepEqual(getGuardFormationUpgradePreview(game).costs, [{ resourceId: 10, amount: 100 }]);
    const before = structuredClone({ guard: game.guardFormation, ints: game.nativeSaveMaps.ints, floats: game.nativeFloats });
    assert.equal(upgradeGuardFormation(game).ok, false);
    assert.deepEqual({ guard: game.guardFormation, ints: game.nativeSaveMaps.ints, floats: game.nativeFloats }, before);
    game.nativeFloats.rock0 = 100;
    assert.equal(upgradeGuardFormation(game).ok, true);
    assert.deepEqual(game.guardFormation, { level: 1, defense: 10 });
    assert.equal(game.nativeSaveMaps.ints.work01lv, 1);
    assert.equal(game.nativeFloats.rock0, 0);
    assert.equal(isValidGameSave(game), true);
    const uuid = 'ab12345678-90ab-cdef-1234-567890abcdef';
    const files = encodeNativeSaveDirectory({ tables: {}, maps: game.nativeSaveMaps }, uuid);
    const roundTrip = decodeNativeSaveDirectory(files, uuid);
    assert.equal(roundTrip.maps.ints.get('work01lv'), 1);
    assert.equal(roundTrip.maps.ints.get('def'), 10);
  }
});

test('native guard level survives encrypted map round-trip and unsupported levels remain unknown', () => {
  const uuid = 'ab12345678-90ab-cdef-1234-567890abcdef';
  for (const level of [0, 5, 16]) {
    const decoded = nativeFixture();
    decoded.maps.ints.set('work01lv', level);
    decoded.maps.ints.set('untouched', 314);
    const { game } = convertNativeSaveToGame(decoded);
    const files = encodeNativeSaveDirectory({ tables: {}, maps: game.nativeSaveMaps }, uuid);
    const roundTrip = decodeNativeSaveDirectory(files, uuid);
    assert.equal(roundTrip.maps.ints.get('work01lv'), level);
    assert.equal(roundTrip.maps.ints.get('def'), 10);
    assert.equal(roundTrip.maps.ints.get('untouched'), 314);
  }
  for (const level of [null, -1, 17, 1.5]) {
    const decoded = nativeFixture();
    decoded.maps.ints.set('work01lv', level);
    assert.throws(() => convertNativeSaveToGame(decoded), /Native guard formation level is unsupported/);
  }
  const negativeDefense = nativeFixture();
  negativeDefense.maps.ints.set('def', -5);
  const { game } = convertNativeSaveToGame(negativeDefense);
  assert.equal(game.guardFormation.defense, -5);
  assert.equal(isValidGameSave(game), true);
});

test('native _lvupsrate import leaves missing or malformed float caches unknown', () => {
  for (const invalid of [undefined, '65.5', Number.NaN]) {
    const decoded = nativeFixture();
    if (invalid === undefined) delete decoded.tables.livepersons_n_value.records[0]._lvupsrate;
    else decoded.tables.livepersons_n_value.records[0]._lvupsrate = invalid;
    const { game } = convertNativeSaveToGame(decoded);
    const imported = game.disciples.find(({ id }) => id === 11);
    assert.equal(Object.hasOwn(imported, 'nativeLvupsrate'), false,
      'the importer does not invent a cached rate when the raw Float32 field is absent or malformed');
  }
});

test('native _expspeed import leaves missing or malformed caches unknown without invalidating the save', () => {
  for (const invalid of [undefined, '0.75', Number.NaN]) {
    const decoded = nativeFixture();
    if (invalid === undefined) delete decoded.tables.livepersons_n_value.records[0]._expspeed;
    else decoded.tables.livepersons_n_value.records[0]._expspeed = invalid;
    const { game } = convertNativeSaveToGame(decoded);
    const imported = game.disciples.find(({ id }) => id === 11);
    assert.equal(Object.hasOwn(imported, 'nativeExpSpeed'), false,
      'only a finite native Float32 is retained as the experience-speed cache');
    assert.equal(isValidGameSave(game), true,
      'an absent or malformed optional cache must not inject NaN and invalidate the imported game');
  }
});

test('native root-effect import starts at constructor zero and refreshes gd0 through gd10 after ctoday processing', () => {
  const decoded = nativeFixture();
  const levels = [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 11];
  levels.forEach((level, index) => decoded.maps.sf.set(`gd${index}`, level));
  decoded.maps.sf.set('gd11', 99);
  decoded.maps.sf.set('unresolved0', 7);

  const { game } = convertNativeSaveToGame(decoded);
  assert.deepEqual(game.rootEffect, Array(11).fill(0),
    'the loaded cache remains zero until the first processed root.ctoday');
  assert.equal(game.nativeRootEffectKnown, true);
  advanceSeason(game, () => 0.5);
  assert.deepEqual(game.rootEffect, [10, 0, 12, 0, 24, 28, 32, 36, 10, -3, 44],
    'root.ctoday uses the fixed gd prefix, float32 multiplication, and only indices 0 through 10');
  assert.equal(game.nativeRootEffectKnown, true,
    'unrelated numeric suffixes and gd11 do not make the mapped cache uncertain');

  const values = new Map();
  const storage = { getItem: (key) => values.get(key) ?? null, setItem: (key, value) => values.set(key, value) };
  assert.equal(saveGame(game, storage), true);
  assert.deepEqual(loadSavedGame(storage).rootEffect, game.rootEffect,
    'the refreshed root-effect cache survives a prototype save round-trip');

  const missingSf = nativeFixture();
  delete missingSf.maps.sf;
  const missing = convertNativeSaveToGame(missingSf).game;
  assert.equal(missing.nativeRootEffectKnown, true,
    'the root constructor zero vector is exact even before the missing sf map can be refreshed');
  advanceSeason(missing, () => 0.5);
  assert.equal(missing.nativeRootEffectKnown, false,
    'a missing sf map cannot supply the next root.ctoday cache refresh');
});

test('native root-effect formula fails closed on unsafe Int64 values and respects the local merit override', () => {
  const decoded = nativeFixture();
  decoded.maps.sf.set('gd2', Number.MAX_SAFE_INTEGER + 1);
  const { game } = convertNativeSaveToGame(decoded);
  advanceSeason(game, () => 0.5);
  assert.equal(game.nativeRootEffectKnown, false,
    'values outside Number safe-integer range are not rounded into a false exact effect');
  assert.deepEqual(game.rootEffect, Array(11).fill(0),
    'the cache is not partially overwritten when one generated key is unsafe');

  const override = convertNativeSaveToGame(nativeFixture()).game;
  override.resources.merit = 5;
  assert.equal(upgradeBreakthroughMerit(override).ok, true);
  advanceSeason(override, () => 0.5);
  assert.equal(override.rootEffect[8], 1);
  assert.equal(override.nativeRootEffectKnown, false,
    'the unmapped prototype merit-board write is kept separate from the native sf formula');
  const overrideValues = new Map();
  const overrideStorage = { getItem: (key) => overrideValues.get(key) ?? null, setItem: (key, value) => overrideValues.set(key, value) };
  assert.equal(saveGame(override, overrideStorage), true);
  const reloadedOverride = loadSavedGame(overrideStorage);
  assert.equal(reloadedOverride.nativeRootEffectFormulaBlocked, true,
    'the unsupported local override remains explicit after save/reload');
  advanceSeason(reloadedOverride, () => 0.5);
  assert.equal(reloadedOverride.rootEffect[8], 1,
    'the native gd0..gd10 cache refresh does not overwrite the restored local merit value');
  assert.equal(reloadedOverride.nativeRootEffectKnown, false);
});

test('exact imported root-effect certainty survives a prototype save round-trip', () => {
  const { game } = convertNativeSaveToGame(nativeFixture());
  const values = new Map();
  const storage = { getItem: (key) => values.get(key) ?? null, setItem: (key, value) => values.set(key, value) };

  assert.equal(saveGame(game, storage), true);
  const reloaded = loadSavedGame(storage);
  assert.deepEqual(reloaded.rootEffect, Array(11).fill(0));
  assert.equal(reloaded.nativeRootEffectKnown, true);
});

test('native ten-stage imports advance and survive a local save round-trip with their cached stage', () => {
  for (const [nativeStage, expectedRealm, expectedStage] of [[8, 0, 9], [9, 1, 0]]) {
    const decoded = nativeFixture();
    decoded.tables.livepersons_n_value.records[0]._level_s = nativeStage;
    const { game } = convertNativeSaveToGame(decoded);
    const disciple = game.disciples[0];

    assert.equal(disciple.nativeLevelS, nativeStage);
    assert.equal(isValidGameSave(game), true, `native _level_s=${nativeStage} is valid in a ten-stage realm`);
    disciple.exp = game.config.expThresholds[disciple.realm];

    const result = attemptBreakthrough(game, disciple.id, 0, () => 1, { nativeLevelUp: true });

    assert.equal(result.success, true);
    assert.equal(result.nativeLevelUpRate.value, nativeStage === 8 ? 61 : 66,
      'the imported native stage selects the matching dns.lvup table entry');
    assert.equal(result.nativeLevelUpRate.estimated, false,
      'complete imported growth and relationship fields use the recovered native formula');
    assert.deepEqual(
      [disciple.realm, disciple.layer, disciple.nativeLevelL, disciple.nativeLevelS],
      [expectedRealm, expectedStage, expectedRealm, expectedStage],
      `native _level_s=${nativeStage} advances and persists the resulting native index`,
    );
    assert.equal(isValidGameSave(game), true, 'the progressed native record remains saveable');

    const values = new Map();
    const storage = {
      getItem: (key) => values.get(key) ?? null,
      setItem: (key, value) => values.set(key, value),
    };
    assert.equal(saveGame(game, storage), true);
    const reloaded = loadSavedGame(storage);
    const reloadedDisciple = reloaded?.disciples.find(({ id }) => id === disciple.id);
    assert.deepEqual(
      [reloadedDisciple?.realm, reloadedDisciple?.layer, reloadedDisciple?.nativeLevelL, reloadedDisciple?.nativeLevelS],
      [expectedRealm, expectedStage, expectedRealm, expectedStage],
      'prototype JSON persistence preserves the native level pair after breakthrough',
    );
    assert.equal(isValidGameSave(reloaded), true);
  }

  const invalid = convertNativeSaveToGame(nativeFixture()).game;
  invalid.disciples[0].nativeLevelS = 10;
  assert.equal(isValidGameSave(invalid), false, 'stage index 10 remains outside the native table range');
});

test('preserves native unscheduled event sentinel and pending event timers on import', () => {
  const decoded = nativeFixture();
  decoded.tables.livepersons_n_value.records[0].eventnum = -1;
  decoded.tables.livepersons_n_value.records[0]._eventtime = 7200;
  decoded.tables.livepersons_n_value.records[1].eventnum = 71;
  decoded.tables.livepersons_n_value.records[1]._eventtime = 360;

  const { game } = convertNativeSaveToGame(decoded);
  assert.equal(game.disciples[0].eventNum, -1, 'the native constructor sentinel remains distinguishable from event 0');
  assert.equal(game.disciples[0].eventTime, 7200);
  assert.equal(game.disciples[1].eventNum, 71, 'scheduled event identifiers survive import');
  assert.equal(game.disciples[1].eventTime, 360);
  assert.equal(isValidGameSave(game), true);
});

test('native save import treats an empty books table as a complete collection and clears stale effect0', () => {
  const decoded = nativeFixture();
  decoded.tables.books_n_value.records = [];
  decoded.tables.livepersons_n_value.records[0]._effect0.fill(19);

  const { game, report } = convertNativeSaveToGame(decoded);

  assert.equal(game.nativeBookCollectionKnown, true,
    'the imported books_n_value table establishes complete dns.books coverage even when empty');
  assert.deepEqual(game.disciples[0].effects[0], Array(11).fill(0),
    'person.addbookeff clears _effect0 before enumerating a known empty global collection');
  assert.deepEqual(report.bookEffectRefresh, {
    refreshedPeople: 2,
    unresolvedPeople: 0,
    eligibleBookApplications: 0,
    conditionMismatches: 0,
  });
  assert.equal(isValidGameSave(game), true);
});

test('import marks native overview eligibility as unknown when a counter flag is absent', () => {
  const decoded = nativeFixture();
  const { game } = convertNativeSaveToGame(decoded);
  assert.equal(game.disciples[0].nativeOverviewEligibilityKnown, true);

  delete decoded.tables.livepersons_n_value.records[0]._fly;
  const partial = convertNativeSaveToGame(decoded).game;
  assert.equal(partial.disciples[0].fly, false, 'import keeps the existing normalized field shape');
  assert.equal(partial.disciples[0].nativeOverviewEligibilityKnown, false, 'derived counters must not treat a defaulted missing flag as source truth');
});

test('import accepts exact numeric zero and one for native checklive flags only', () => {
  const decoded = nativeFixture();
  const record = decoded.tables.livepersons_n_value.records[0];
  Object.assign(record, {
    _live: 1,
    ispet: 0,
    _guest: 0,
    _fly: 0,
    _leave: 0,
    onevent: 0,
  });

  const imported = convertNativeSaveToGame(decoded).game.disciples[0];

  assert.equal(imported.alive, true);
  assert.equal(imported.nativeLiveKnown, true);
  assert.equal(imported.nativeOverviewEligibilityKnown, true);
  assert.equal(imported.nativeOneventKnown, true);

  record._fly = 2;
  const malformed = convertNativeSaveToGame(decoded).game.disciples[0];
  assert.equal(malformed.nativeOverviewEligibilityKnown, false,
    'out-of-domain numeric flags stay incomplete even though the normalized display field is truthy');
});

test('restores native speed from ints when sf has no valid gamespeed value', () => {
  const decoded = nativeFixture();
  decoded.maps.sf = mapSet({ gamespeed: 9 });
  decoded.maps.ints.set('gamespeed', 3);
  const { game } = convertNativeSaveToGame(decoded);
  assert.equal(game.gameSpeedIndex, 3);
});

test('native import keeps root.sf settings available to the prototype selectors', () => {
  const decoded = nativeFixture();
  decoded.maps.sf = mapSet({ gamespeed: 2, savetime: 3, autoselect: 0 });

  const { game } = convertNativeSaveToGame(decoded);

  assert.deepEqual([getNativeAutoSaveIntervalIndex(game), getNativeAutoSelectMode(game)], [3, 0]);
  assert.deepEqual([game.nativeSaveMaps.sf.savetime, game.nativeSaveMaps.sf.autoselect], [3, 0]);
});

test('imports the native dojob1 flag without inventing it when absent', () => {
  const decoded = nativeFixture();
  decoded.tables.livepersons_n_value.records[0].dojob1 = false;
  decoded.tables.livepersons_n_value.records[1].dojob1 = true;

  const { game } = convertNativeSaveToGame(decoded);

  assert.equal(game.disciples[0].nativeDojob1, false);
  assert.equal(game.disciples[1].nativeDojob1, true);
  delete decoded.tables.livepersons_n_value.records[1].dojob1;
  const withoutSourceFlag = convertNativeSaveToGame(decoded).game;
  assert.equal(Object.hasOwn(withoutSourceFlag.disciples[1], 'nativeDojob1'), false,
    'missing source flags remain unknown');
});

test('native relationship completeness requires every serialized scalar and relation list', () => {
  const complete = convertNativeSaveToGame(nativeFixture()).game;
  assert.equal(complete.disciples[0].nativeRelationshipsKnown, true);
  assert.equal(complete.disciples[0].nativePar0Known, true);
  assert.equal(complete.disciples[0].nativeEnemy0Known, true);
  assert.equal(complete.disciples[0].nativeApprenticesKnown, true);
  assert.equal(complete.disciples[0].nativeChildrenKnown, true);

  const priorCurrentVersion = structuredClone(complete);
  delete priorCurrentVersion.disciples[0].nativePar0Known;
  delete priorCurrentVersion.disciples[0].nativeEnemy0Known;
  const priorStorageValues = new Map([[SAVE_KEY, JSON.stringify(priorCurrentVersion)]]);
  const priorStorage = {
    getItem: (key) => priorStorageValues.get(key) ?? null,
    setItem: (key, value) => priorStorageValues.set(key, value),
  };
  const migratedPriorCurrent = loadSavedGame(priorStorage);
  assert.equal(migratedPriorCurrent.disciples[0].nativePar0Known, true,
    'a prior current-version aggregate relationship claim backfills this scalar provenance');
  assert.equal(migratedPriorCurrent.disciples[0].nativeEnemy0Known, true);

  const contradictedClaim = structuredClone(complete);
  contradictedClaim.disciples[0].nativePar0Known = false;
  const contradictedStorageValues = new Map([[SAVE_KEY, JSON.stringify(contradictedClaim)]]);
  const contradictedStorage = {
    getItem: (key) => contradictedStorageValues.get(key) ?? null,
    setItem: (key, value) => contradictedStorageValues.set(key, value),
  };
  const downgradedClaim = loadSavedGame(contradictedStorage);
  assert.equal(downgradedClaim.disciples[0].nativeRelationshipsKnown, false,
    'a complete relationship claim is downgraded when an independent scalar marker contradicts it');

  const overclaimed = structuredClone(complete);
  delete overclaimed.disciples[0].apprenticeIds;
  assert.equal(isValidGameSave(overclaimed), false,
    'current-version saves cannot claim complete relationships while omitting the apprentice list');
  const savedValues = new Map([[SAVE_KEY, JSON.stringify(overclaimed)]]);
  const storage = {
    getItem: (key) => savedValues.get(key) ?? null,
    setItem: (key, value) => savedValues.set(key, value),
  };
  const repaired = loadSavedGame(storage);
  assert.ok(repaired, 'the current save remains loadable after its invalid completeness claim is downgraded');
  assert.equal(repaired.disciples[0].nativeRelationshipsKnown, false);
  assert.equal(repaired.disciples[0].apprenticeIds, undefined,
    'migration preserves the missing source field instead of inventing an empty list');
  assert.equal(saveGame(repaired, storage), true);
  assert.equal(loadSavedGame(storage).disciples[0].nativeRelationshipsKnown, false,
    'saving and reloading must not restore the invalid known claim');

  const missing = nativeFixture();
  delete missing.tables.livepersons_n_value.records[0].apprentices;
  const missingResult = convertNativeSaveToGame(missing).game;
  const missingPerson = missingResult.disciples.find(({ id }) => id === 11);
  assert.equal(missingPerson.nativeRelationshipsKnown, false,
    'an omitted native apprentice list must not become a certified empty roster');
  assert.equal(missingPerson.nativeApprenticesKnown, false,
    'an omitted native apprentice list is independently unknown');
  assert.equal(missingPerson.nativeChildrenKnown, true,
    'an omitted apprentice list does not obscure a valid children list');
  assert.deepEqual(missingPerson.apprenticeIds, [], 'the playable projection stays bounded while its provenance remains unknown');
  assert.equal(isValidGameSave(missingResult), true, 'incomplete native relation data remains importable and saveable');
  let missingRosterDraws = 0;
  assert.equal(createNativeAutoRecruitment(missingResult, missingPerson, [missingPerson], () => {
    missingRosterDraws += 1;
    return 0;
  }).status, 'unknown-caller-capacity',
  'incomplete apprentice data keeps this partly modeled route from entering the random branch');
  assert.equal(missingRosterDraws, 0,
    'the prototype does not advance Unity-like randomness when the route entry cannot be established');

  const missingScalar = nativeFixture();
  delete missingScalar.tables.livepersons_n_value.records[0].master;
  const missingScalarGame = convertNativeSaveToGame(missingScalar).game;
  const missingScalarPerson = missingScalarGame.disciples.find(({ id }) => id === 11);
  assert.equal(missingScalarPerson.nativeRelationshipsKnown, false,
    'a missing scalar relation that projects to the -1 sentinel must also remain unknown');
  assert.equal(missingScalarPerson.nativeApprenticesKnown, true,
    'a valid apprentice list remains independently known when an unrelated scalar is missing');
  assert.equal(missingScalarPerson.nativeChildrenKnown, true,
    'a valid children list remains independently known when an unrelated scalar is missing');
  assert.equal(missingScalarPerson.masterId, -1);

  const missingParEnemy = nativeFixture();
  delete missingParEnemy.tables.livepersons_n_value.records[0].par0;
  delete missingParEnemy.tables.livepersons_n_value.records[0].enemy0;
  const missingParEnemyPerson = convertNativeSaveToGame(missingParEnemy).game.disciples[0];
  assert.equal(missingParEnemyPerson.nativePar0Known, false);
  assert.equal(missingParEnemyPerson.nativeEnemy0Known, false);
  assert.equal(missingParEnemyPerson.nativeRelationshipsKnown, false);
  assert.equal(isValidGameSave({
    ...structuredClone(complete),
    disciples: complete.disciples.map((item, index) => index === 0
      ? { ...item, nativePar0Known: 'true' } : item),
  }), false, 'relationship scalar provenance markers must be booleans');
  let missingScalarCapacityDraws = 0;
  const missingScalarRecruitment = createNativeAutoRecruitment(
    missingScalarGame,
    missingScalarPerson,
    missingScalarGame.disciples,
    () => { missingScalarCapacityDraws += 1; return 1; },
  );
  assert.equal(missingScalarRecruitment.status, 'one-in-7200-gate-miss',
    'an unrelated missing scalar no longer blocks the route when the apprentice list itself is known');
  assert.equal(missingScalarCapacityDraws, 1);

  const malformed = nativeFixture();
  malformed.tables.livepersons_n_value.records[0].friends = [12, -1];
  const malformedResult = convertNativeSaveToGame(malformed).game;
  const malformedPerson = malformedResult.disciples.find(({ id }) => id === 11);
  assert.equal(malformedPerson.nativeRelationshipsKnown, false,
    'a relation list that loses a serialized entry during normalization is not complete');
  assert.deepEqual(malformedPerson.friends, [12]);

  const malformedApprentices = nativeFixture();
  malformedApprentices.tables.livepersons_n_value.records[0].apprentices = [12, 'malformed'];
  const malformedApprenticePerson = convertNativeSaveToGame(malformedApprentices).game.disciples.find(({ id }) => id === 11);
  assert.equal(malformedApprenticePerson.nativeApprenticesKnown, false,
    'a filtered apprentice roster stays unknown even when its playable projection is an integer array');
  assert.deepEqual(malformedApprenticePerson.apprenticeIds, [12]);

  const malformedChildren = nativeFixture();
  malformedChildren.tables.livepersons_n_value.records[0].children = [12, 'malformed'];
  const malformedChildPerson = convertNativeSaveToGame(malformedChildren).game.disciples.find(({ id }) => id === 11);
  assert.equal(malformedChildPerson.nativeChildrenKnown, false,
    'a filtered children list remains unknown rather than becoming a certified partial list');
  assert.deepEqual(malformedChildPerson.childrenIds, [12]);

  const missingChildren = nativeFixture();
  delete missingChildren.tables.livepersons_n_value.records[0].children;
  const missingChildPerson = convertNativeSaveToGame(missingChildren).game.disciples.find(({ id }) => id === 11);
  assert.equal(missingChildPerson.nativeChildrenKnown, false,
    'an omitted native children list stays unknown');
});

test('native person face import follows last-write-wins and skips a malformed final vector', () => {
  const decoded = nativeFixture();
  const firstAppearance = appearance(11, 3);
  const finalAppearance = appearance(11, 3);
  finalAppearance[2] = 1;
  decoded.tables.persons_face.records = [
    { re: firstAppearance },
    { re: finalAppearance },
    { re: [11, 3] },
    { re: [99, 3] },
    { re: appearance(12, 4) },
  ];
  const { game, report } = convertNativeSaveToGame(decoded);
  assert.equal(game.disciples[0].nativeAppearance, undefined,
    'a malformed final duplicate shadows the earlier valid dictionary value before vector validation');
  assert.deepEqual(game.disciples[1].nativeAppearance, appearance(12, 4));
  assert.equal(report.nativeAppearanceVectorsImported, 1);
  assert.equal(report.nativeAppearanceVectorDuplicateRowsCollapsed, 2);
  assert.equal(report.nativeAppearanceVectorInvalidRowsSkipped, 2);
  assert.deepEqual(game.nativeFaceSaveQueue, [
    {
      personId: 11,
      serializationStatus: 'unresolved-native-face-vector-json',
      rawVector: [11, 3],
    },
    { personId: 12, vector: appearance(12, 4) },
  ], 'a present malformed final vector stays an unresolved serialization call, not a null-key miss');
  assert.equal(isValidGameSave(game), true,
    'the unresolved queue marker remains serializable in the local save until native export is resolved');
});

test('native load queues JsonUtility empty-string output only for a missing face key', () => {
  const decoded = nativeFixture();
  decoded.tables.persons_face.records = [{ re: appearance(11, 3) }];

  const { game } = convertNativeSaveToGame(decoded);

  assert.deepEqual(game.nativeFaceSaveQueue, [
    { personId: 11, vector: appearance(11, 3) },
    { personId: 12, serializedJson: '' },
  ], 'the TryGetValue miss passes null to savenewface, which queues JsonUtility.ToJson(null)');
  assert.equal(game.disciples[1].nativeAppearance, undefined,
    'the serialized empty string is not treated as a renderable face vector');
  assert.equal(isValidGameSave(game), true,
    'the native null-serialization queue entry survives prototype game-save validation');
});

test('native person face import rejects missing, null, and empty vectors before creating a partial game', () => {
  const malformedRows = [
    { row: {}, errorName: 'NullReferenceException' },
    { row: { re: null }, errorName: 'NullReferenceException' },
    { row: { re: [] }, errorName: 'IndexOutOfRangeException' },
  ];
  for (const { row, errorName } of malformedRows) {
    const decoded = nativeFixture();
    decoded.tables.persons_face.records = [row];
    const original = structuredClone(decoded);
    assert.throws(() => convertNativeSaveToGame(decoded), (error) => error.name === errorName);
    assert.deepEqual(decoded, original, 'failed face-vector import leaves the decoded native archive unchanged');
  }
});

test('native import refreshes a missing or stale year cache from the loaded time before gameplay', () => {
  const missing = nativeFixture();
  const missingResult = convertNativeSaveToGame(missing);
  assert.equal(missingResult.game.nativeYearCache, 2);
  assert.equal(missingResult.game.nativeSaveMaps.ints.year, 2);

  const stale = nativeFixture();
  stale.maps.ints.set('year', 1);
  const staleResult = convertNativeSaveToGame(stale);
  assert.equal(staleResult.game.nativeYearCache, 2);
  assert.equal(staleResult.game.nativeSaveMaps.ints.year, 2,
    'root.redate recomputes year from time rather than retaining a stale serialized value');
});

test('restores an imported in-progress fightbar without inventing the unpersisted easy-preview flag', () => {
  const decoded = nativeFixture();
  decoded.maps.ints.set('fightbar', 4);
  decoded.maps.ints.set('fighttar', 1);
  decoded.maps.floats.set('atk', 220.5);
  const { game } = convertNativeSaveToGame(decoded);
  assert.deepEqual(game.nativeCombat, {
    targetIndex: 1,
    remainingXuns: 4,
    teamAttack: 220.5,
    previewStatus: 'unknown',
    startedAt: 40,
  });
  assert.equal(isValidGameSave(game), true, 'an imported in-progress fight remains saveable');
});

test('native save import preserves an already generated legacy _name', () => {
  const decoded = nativeFixture();
  decoded.tables.legacys_n_value.records[0]._name = '金拂塵法';
  const { game } = convertNativeSaveToGame(decoded);
  assert.equal(game.nativeLegacyRecords[0].name, '金拂塵法');
});

test('native save import marks missing equipped records as unknown per equipment slot', () => {
  const decoded = nativeFixture();
  decoded.tables.livepersons_n_value.records[0].equip[0] = 999;
  const { game } = convertNativeSaveToGame(decoded);

  assert.equal(game.disciples[0].equipmentIds[0], null);
  assert.deepEqual(game.disciples[0].nativeEquipmentSlotsKnown, [false, true, true, true, true]);
});

test('native save import keeps a missing legacy ID unknown instead of treating it as no legacy', () => {
  const decoded = nativeFixture();
  delete decoded.tables.livepersons_n_value.records[0]._legacy;
  const { game } = convertNativeSaveToGame(decoded);

  assert.equal(game.disciples[0].nativeLegacyId, -1);
  assert.equal(game.disciples[0].nativeLegacyIdKnown, false);
});

test('native save import refreshes ordinary-book effects through c1 and the fifth equipped item selector', () => {
  const decoded = nativeFixture();
  const sourceBook = decoded.tables.books_n_value.records[0];
  sourceBook.cond = structuredClone(condition);
  sourceBook.cond.c1[2] = 2;
  sourceBook.cond.c4[2] = 2;
  sourceBook.effect = Array(11).fill(0);
  sourceBook.effect[0] = 12.5;
  sourceBook.effect[9] = -30;
  decoded.tables.livepersons_n_value.records[0]._effect0[0] = 77;
  decoded.tables.livepersons_n_value.records[1]._effect0[0] = 55;

  const { game, report } = convertNativeSaveToGame(decoded);
  assert.equal(game.equipment.find(({ nativeId, categoryId }) => nativeId === 51 && categoryId === 4).nativeType1, 2);
  assert.deepEqual(game.disciples[0].effects[0], sourceBook.effect,
    'the fifth equipped record type1 selector satisfies c4 and the active linggen satisfies c1');
  assert.deepEqual(game.disciples[1].effects[0], Array(11).fill(0),
    'a known unequipped fifth slot fails a required c4 selector and the native refresh clears effect0');
  assert.deepEqual(report.bookEffectRefresh, {
    refreshedPeople: 2,
    unresolvedPeople: 0,
    eligibleBookApplications: 1,
    conditionMismatches: 1,
  });
  assert.equal(isValidGameSave(game), true);
});

test('native save import preserves the saved effect vector when a required fifth-slot book selector is unresolved', () => {
  const decoded = nativeFixture();
  const sourceBook = decoded.tables.books_n_value.records[0];
  sourceBook.cond = structuredClone(condition);
  sourceBook.cond.c4[2] = 2;
  decoded.tables.livepersons_n_value.records[0]._effect0[0] = 44;
  decoded.tables.equips4_n_value.records = [];

  const { game, report } = convertNativeSaveToGame(decoded);
  assert.equal(game.disciples[0].effects[0][0], 44,
    'an equipped native ID with no resolved item row leaves the original vector untouched');
  assert.deepEqual(game.disciples[1].effects[0], Array(11).fill(0),
    'the known -1 unequipped sentinel still runs and clears the native collection refresh');
  assert.deepEqual(report.bookEffectRefresh, {
    refreshedPeople: 1,
    unresolvedPeople: 1,
    eligibleBookApplications: 0,
    conditionMismatches: 1,
  });
});

test('native book effects refresh after fifth-slot equipment changes and retain the inferred type1 selector', () => {
  const decoded = nativeFixture();
  const sourceBook = decoded.tables.books_n_value.records[0];
  sourceBook.cond = structuredClone(condition);
  sourceBook.cond.c4[2] = 2;
  sourceBook.effect = Array(11).fill(0);
  sourceBook.effect[9] = 24;
  const { game } = convertNativeSaveToGame(decoded);
  const person = game.disciples[0];
  const originalGearId = person.equipmentIds[4];
  assert.equal(person.effects[0][9], 24);

  const alternateGear = {
    ...game.equipment.find(({ id }) => id === originalGearId),
    id: 100,
    nativeId: 100,
    nativeType1: 1,
    nativeOwner: -1,
  };
  game.equipment.push(alternateGear);
  assert.equal(equipItem(game, person.id, alternateGear.id).ok, true);
  assert.equal(person.nativeEquipmentSlot4Known, true);
  assert.equal(person.effects[0][9], 0,
    'a known alternate type1 fails the c4 requirement and rebuilds the cleared vector');
  assert.equal(isValidGameSave(game), true);

  assert.equal(unequipItem(game, person.id, 4).ok, true);
  assert.equal(person.effects[0][9], 0, 'the explicit -1 no-item selector does not satisfy c4 == 2');
  assert.equal(equipItem(game, person.id, originalGearId).ok, true);
  assert.equal(person.effects[0][9], 24, 're-equipping the original selector restores its native book effect');
});

test('native book effects refresh after breakthrough changes the constrained native realm', () => {
  const decoded = nativeFixture();
  const sourceBook = decoded.tables.books_n_value.records[0];
  sourceBook.cond = structuredClone(condition);
  sourceBook.cond.c3[0] = 2;
  sourceBook.effect = Array(11).fill(0);
  sourceBook.effect[8] = 31;
  const { game } = convertNativeSaveToGame(decoded);
  const person = game.disciples[0];
  assert.equal(person.effects[0][8], 31, 'the book condition matches the imported realm before breakthrough');
  person.layer = game.config.breakthroughRates[0].length - 1;
  person.exp = game.config.expThresholds[0];
  game.config.breakthroughRates[0][person.layer] = 100;

  const result = attemptBreakthrough(game, person.id, 0, () => 1);
  assert.equal(result.success, true);
  assert.equal(person.realm, 1);
  assert.equal(person.nativeLevelL, 1);
  assert.equal(person.effects[0][8], 0,
    'the native c3 selector no longer matches after realm progression and effect0 is rebuilt');
  assert.equal(isValidGameSave(game), true);
});

test('native book effects refresh after marrow washing changes the active linggen condition', () => {
  const decoded = nativeFixture();
  const sourcePerson = decoded.tables.livepersons_n_value.records[0];
  sourcePerson._linggen = 5;
  sourcePerson.lgs = [false, true, true, true, false, false, false, false];
  decoded.maps.floats.set('dan10', 1);
  const sourceBook = decoded.tables.books_n_value.records[0];
  sourceBook.cond = structuredClone(condition);
  sourceBook.cond.c1[1] = 2;
  sourceBook.cond.c1[2] = 2;
  sourceBook.cond.c1[3] = 2;
  sourceBook.effect = Array(11).fill(0);
  sourceBook.effect[9] = 26;

  const { game } = convertNativeSaveToGame(decoded);
  const person = game.disciples[0];
  assert.equal(person.effects[0][9], 26);
  const result = usePill(game, person.id, 10, () => 0);
  assert.equal(result.ok, true);
  assert.equal(person.nativeLinggenFlags.filter(Boolean).length, 2);
  assert.equal(person.effects[0][9], 0,
    'removing any one of the required active roots triggers the native book collection refresh');
});

test('native import does not enable wash marrow from malformed lgs values coerced to booleans', () => {
  const decoded = nativeFixture();
  const sourcePerson = decoded.tables.livepersons_n_value.records[0];
  sourcePerson._linggen = 5;
  sourcePerson.lgs = [false, true, 1, true, false, false, false, false];
  decoded.maps.floats.set('dan10', 1);

  const { game } = convertNativeSaveToGame(decoded);
  const imported = game.disciples[0];
  assert.equal(imported.nativeLinggenDataKnown, false);
  assert.deepEqual(imported.nativeLinggenFlags, [false, true, false, true, false, false, false, false],
    'valid Boolean entries remain mapped while the malformed slot stays unknown');
  const inventoryBefore = game.resources.pillItems[10];
  const result = usePill(game, imported.id, 10);
  assert.equal(result.ok, false);
  assert.match(result.message, /缺少完整且一致的原生靈根資料/);
  assert.equal(game.resources.pillItems[10], inventoryBefore);
  assert.equal(sourcePerson.lgs[2], 1, 'the malformed source row remains available unchanged in the archive');
});

test('native import preserves the saved per-target member lv bound including trailing holes', () => {
  const decoded = nativeFixture();
  decoded.tables.livepersons_n_value.records[0]._job = 520;
  decoded.maps.ints.set('work5tar2lv', 4);
  const { game } = convertNativeSaveToGame(decoded);

  assert.equal(game.nativeWorkRosterCounts.alchemy['2'], 4,
    'root.retarspeed visits p0..p3 even when the current live-person table has no active worker there');
  assert.equal(game.nativeWorkRosterCounts.alchemy['2'], 4,
    'the saved bound overrides the shorter bound inferred from live _job entries');
  assert.equal(isValidGameSave(game), true);
});

test('native import restores the selected writer and every person progress, then continues to one completed book', () => {
  const decoded = nativeFixture();
  const [source, other] = decoded.tables.livepersons_n_value.records;
  Object.assign(source, { _level_l: 2, _level_s: 0, _writenum: 359 });
  other._writenum = 37;
  decoded.maps.ints.set('writer', source.id);
  const original = structuredClone(decoded);
  const { game, report } = convertNativeSaveToGame(decoded);
  assert.equal(game.bookWriterId, source.id);
  assert.deepEqual(game.disciples.map((item) => item.nativeBookWriteProgress), [359, 37]);
  assert.equal(report.bookWriting.status, 'restored');
  assert.equal(report.bookWriting.progressRecords, 2);
  assert.equal(report.bookWriting.progressingPeople, 2);
  assert.equal(report.bookWriting.writerName, '青雲');
  assert.deepEqual(decoded, original, 'conversion must leave the native projection source untouched');

  const completed = advanceSeason(game, () => 0.99).nativeBookWriting;
  assert.equal(completed.status, 'completed');
  assert.equal(completed.technique.id, 8);
  assert.deepEqual(game.disciples[0].nativeBookIds, [7, 8]);
  assert.equal(game.disciples[0].nativeBookWriteProgress, 0);
  assert.equal(game.disciples[1].nativeBookWriteProgress, 37);
  assert.equal(game.bookWriterId, null, 'the author stops at its two-book limit');
  assert.deepEqual(game.nativeHistoryEvents.at(-1).payload, [12, source.id, 8]);
  const personal = game.disciples[0].nativeHistoryEvents.at(-1);
  assert.deepEqual(personal.payload, [12, 8]);
  assert.deepEqual(personal.nativeInputPayload, [0, 12, 8]);
  assert.equal(personal.nativeTimeKnown, false, 'the year refresh order is not invented');
  assert.equal(game.nativeHistoryEvents.filter(({ eventId }) => eventId === 12).length, 1);
  assert.equal(game.disciples[0].nativeHistoryEvents.filter(({ eventId }) => eventId === 12).length, 1);
  const invalidPersonal = structuredClone(game);
  invalidPersonal.disciples[0].nativeHistoryEvents.at(-1).nativeInputPayload[0] = 1;
  assert.equal(isValidGameSave(invalidPersonal), false, 'the native input zero must not masquerade as a stored year');
  const invalidSect = structuredClone(game);
  invalidSect.nativeHistoryEvents.at(-1).payload[2] = 9;
  assert.equal(isValidGameSave(invalidSect), false, 'the sect event must reference the completed book');
  const beforeSecondTick = game.techniques.length;
  assert.equal(advanceSeason(game, () => 0.99).nativeBookWriting, null);
  assert.equal(game.techniques.length, beforeSecondTick);
  assert.equal(game.nativeHistoryEvents.filter(({ eventId }) => eventId === 12).length, 1,
    'the stopped author must not produce another completion record');
  const values = new Map();
  const storage = { getItem: (key) => values.get(key) ?? null, setItem: (key, value) => values.set(key, value) };
  assert.equal(saveGame(game, storage), true);
  assert.deepEqual(loadSavedGame(storage).disciples[0].nativeHistoryEvents, game.disciples[0].nativeHistoryEvents);
  assert.deepEqual(loadSavedGame(storage).nativeHistoryEvents, [],
    'sect history cards stay in the live session and are omitted from the save snapshot');
});

test('native import retains paused progress and exposes unresolved author references without retargeting', () => {
  const decoded = nativeFixture();
  decoded.tables.livepersons_n_value.records[0]._writenum = 91;
  let result = convertNativeSaveToGame(decoded);
  assert.equal(result.game.bookWriterId, null);
  assert.equal(result.report.bookWriting.status, 'paused');
  assert.equal(result.game.disciples[0].nativeBookWriteProgress, 91);
  decoded.maps.ints.set('writer', 999);
  result = convertNativeSaveToGame(decoded);
  assert.equal(result.game.bookWriterId, null);
  assert.equal(result.report.bookWriting.status, 'unresolved-writer');
  assert.equal(result.report.bookWriting.requestedPersonId, 999);
  assert.equal(result.game.nativeSaveMaps.ints.writer, 999);
  assert.equal(result.game.disciples[0].nativeBookWriteProgress, 91);
});

test('native import mirrors the Int64 writer sentinel, Int32 lookup and zero-on-missing getter', () => {
  const decoded = nativeFixture();
  decoded.maps.ints.set('writer', 0x1_0000_0000 + 11);
  let result = convertNativeSaveToGame(decoded);
  assert.equal(result.game.bookWriterId, 11);
  assert.equal(result.report.bookWriting.sourceWriterValue, 0x1_0000_0000 + 11);
  assert.equal(result.report.bookWriting.requestedPersonId, 11);
  decoded.maps.ints.set('writer', 0xffff_ffff);
  result = convertNativeSaveToGame(decoded);
  assert.equal(result.report.bookWriting.status, 'unresolved-writer', 'low Int32 -1 is not the full Int64 pause sentinel');
  decoded.tables.livepersons_n_value.records[0].id = 0;
  decoded.maps.ints.delete('writer');
  result = convertNativeSaveToGame(decoded);
  assert.equal(result.game.bookWriterId, 0);
  assert.equal(result.report.bookWriting.writerKeyPresent, false);
  assert.equal(result.report.bookWriting.sourceWriterValue, 0);
});

test('native import rejects unsupported progress counters and records missing Int32 defaults', () => {
  for (const value of [-1, 360, 1.5, '12', null]) {
    const decoded = nativeFixture();
    decoded.tables.livepersons_n_value.records[0]._writenum = value;
    assert.throws(() => convertNativeSaveToGame(decoded), /writing progress/, `must not silently reset ${value}`);
  }
  const decoded = nativeFixture();
  delete decoded.tables.livepersons_n_value.records[0]._writenum;
  const { game, report } = convertNativeSaveToGame(decoded);
  assert.equal(game.disciples[0].nativeBookWriteProgress, 0);
  assert.equal(report.bookWriting.defaultedProgressRecords, 1);
});

test('native import retains an existing guest author without running the new-selection gate on it', () => {
  const decoded = nativeFixture();
  Object.assign(decoded.tables.livepersons_n_value.records[0], { _guest: true, _writenum: 24 });
  decoded.maps.ints.set('writer', 11);
  const { game } = convertNativeSaveToGame(decoded);
  assert.equal(game.bookWriterId, 11);
  assert.equal(isValidGameSave(game), true);
  assert.equal(advanceSeason(game, () => 0.99).nativeBookWriting.progress, 25,
    'ccrect1 resolves and advances an existing author without a checklive call');
  assert.equal(game.bookWriterId, 11);
});

test('rejects incomplete native sources instead of silently importing a partial roster', () => {
  const decoded = nativeFixture();
  delete decoded.tables.livepersons_n_value;
  assert.throws(() => convertNativeSaveToGame(decoded), /missing the livepersons_n_value table/);
});

test('stores multi-megabyte saves in IndexedDB and reloads them without a localStorage-sized payload', async () => {
  const records = new Map();
  const stores = new Set();
  const database = {
    objectStoreNames: { contains: (name) => stores.has(name) },
    createObjectStore(name) { stores.add(name); records.set(name, new Map()); },
    transaction() {
      const transaction = {
        objectStore(name) {
          const store = records.get(name);
          return {
            get(key) {
              const request = {};
              queueMicrotask(() => { request.result = store.get(key); request.onsuccess?.(); });
              return request;
            },
            put(record, key) {
              store.set(key, record);
              queueMicrotask(() => transaction.oncomplete?.());
            },
          };
        },
      };
      return transaction;
    },
  };
  const indexedDB = {
    open() {
      const request = { result: database };
      queueMicrotask(() => { request.onupgradeneeded?.(); request.onsuccess?.(); });
      return request;
    },
  };
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const game = createGame('大型測試宗門');
  game.largeNativeFixture = 'x'.repeat(16_000_000);
  const sectEvent = {
    eventId: 93, relatedPersonId: 1, payload: [93, 1], season: '第 1 年・春',
    nativeYear: 1, nativeYearKnown: true,
  };
  const personalEvent = {
    eventId: 93, payloadOffset: 1, payload: [93], nativeInputPayload: [1, 93],
    nativeTimeValue: null, nativeTimeKnown: false, season: '第 1 年・春',
    nativeYear: 1, nativeYearKnown: true,
  };
  game.nativeHistoryEvents.push(sectEvent);
  game.disciples[0].nativeHistoryEvents.push(personalEvent);
  const archive = { sample_table: { records: [{ payload: 'y'.repeat(27_350_000) }] } };

  assert.equal(await saveGameAsync(game, storage, indexedDB, archive), true);
  assert.equal(JSON.parse(storage.getItem(SAVE_KEY)).persistenceStore, 'indexeddb');
  const savedSnapshot = JSON.parse(records.get('saves').get('current').serialized);
  assert.deepEqual(savedSnapshot.nativeHistoryEvents, [], 'IndexedDB omits session-only sect history cards');
  assert.deepEqual(savedSnapshot.disciples[0].nativeHistoryEvents, [personalEvent],
    'IndexedDB keeps person-bound history');
  const loaded = await loadSavedGameAsync(storage, indexedDB);
  assert.equal(loaded.sectName, '大型測試宗門');
  assert.equal(loaded.largeNativeFixture.length, 16_000_000);
  assert.deepEqual(loaded.nativeHistoryEvents, []);
  assert.deepEqual(loaded.disciples[0].nativeHistoryEvents, [personalEvent]);
  assert.deepEqual(game.nativeHistoryEvents, [sectEvent], 'saving preserves the live session feed');
  assert.deepEqual(await loadNativeSaveArchiveAsync(indexedDB), archive);
});

