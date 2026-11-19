import test from 'node:test';
import assert from 'node:assert/strict';
import {
  attemptBreakthrough, createGame, createNativeChampionshipCandidate as nativeCreateNativeChampionshipCandidate, resolveNativeChampionshipDecision,
  isValidNativePersonHistoryRecord, refreshNativeLinggenWork, resolveNativeRelationshipProposal, sellNativeEquipment, usePill,
} from '../src/game.mjs';
import { withExplicitTestIntegerRange } from './helpers/native-rng-fixtures.mjs';

function createNativeChampionshipCandidate(game, prizeId, rng) {
  return nativeCreateNativeChampionshipCandidate(
    game, prizeId, rng === undefined ? undefined : withExplicitTestIntegerRange(rng),
  );
}

import {
  getNativeArchiveView,
  nativeArchiveHistoryHeader,
  nativeArchiveHistoryPayload,
  nativeArchiveLivePersonRecords,
  nativeArchivePersonalHistoryRecord,
  nativeArchivePersonName,
  nativeArchiveValueText,
  projectNativeDeadPersonArchive,
} from '../src/native-archive-view.mjs';
import { nativePersonHistoryDisplay } from '../src/native-history-display.mjs';
import { decodeNativeSaveDirectory, encodeNativeSaveDirectory } from '../scripts/native_save_format.mjs';
import { beautifyNativePersonAppearance, generateNativePersonAppearance } from '../src/native-person-appearance.mjs';

function archiveFixture() {
  return {
    deadpersons_n_value: {
      records: Array.from({ length: 125 }, (_, id) => ({
        id,
        namel: id === 117 ? '雲' : '弟子',
        namef: id === 117 ? '中' : `甲${id}`,
        _level_l: id % 7,
        _level_s: id % 3,
        _age: 30 + id,
        eventnum: id === 117 ? 64 : 0,
      })),
    },
    persons_log: {
      records: Array.from({ length: 121 }, (_, index) => ({ re: [64, index, index + 1, 1] })),
    },
  };
}

function equipmentFaceVector(nativeId) {
  const vector = Array(22).fill(0);
  vector[0] = nativeId;
  vector[1] = 3;
  vector[3] = 1;
  vector[9] = -1;
  vector[12] = 140;
  vector[18] = 190;
  return vector;
}

function personFaceVector(nativeId, type = 4) {
  return beautifyNativePersonAppearance(generateNativePersonAppearance(type, nativeId, (minimum) => minimum));
}

test('native archive browser paginates the original table without copying record data', () => {
  const archive = archiveFixture();
  const page = getNativeArchiveView(archive, { view: 'deadPeople', page: 2 });

  assert.equal(page.total, 125);
  assert.equal(page.filteredTotal, 125);
  assert.equal(page.page, 2);
  assert.equal(page.pageCount, 3);
  assert.equal(page.records.length, 25);
  assert.equal(page.records[0].sourceIndex, 100);
  assert.equal(page.records[0].record.id, 100);
});

test('native archive searches dead people by name, ID, and mapped native summary fields', () => {
  const archive = archiveFixture();

  const byName = getNativeArchiveView(archive, { view: 'deadPeople', query: '雲中' });
  assert.deepEqual(byName.records.map(({ sourceIndex }) => sourceIndex), [117]);
  const byEventNumber = getNativeArchiveView(archive, { view: 'deadPeople', query: '64' });
  assert.ok(byEventNumber.records.some(({ sourceIndex }) => sourceIndex === 117), 'the native event-number field is searchable');
  assert.ok(byEventNumber.filteredTotal > 1, 'search text includes ID values as well as event numbers');
});

test('native history search and selection preserve raw payload order and row position', () => {
  const archive = archiveFixture();
  const page = getNativeArchiveView(archive, { view: 'history', query: '117 118' });

  assert.equal(page.total, 121);
  assert.equal(page.filteredTotal, 1);
  assert.equal(page.records[0].sourceIndex, 117);
  assert.deepEqual(nativeArchiveHistoryPayload(page.records[0].record), [64, 117, 118, 1]);
});

test('native history can search inferred live and archived-dead person names without resolving ambiguous IDs', () => {
  const archive = {
    persons_n_value: { records: [{ id: 8, namel: '青', namef: '山' }] },
    deadpersons_n_value: { records: [{ id: 9, namel: '雲', namef: '中' }, { id: 8, namel: '舊', namef: '名' }] },
    persons_log: { records: [
      { re: [8, 12, 97, 4] },
      { re: [9, 12, 2, 6] },
      { re: [77, 12, 15] },
    ] },
  };

  const byName = getNativeArchiveView(archive, { view: 'history', query: '雲中' });
  assert.equal(byName.filteredTotal, 1);
  assert.equal(byName.records[0].sourceIndex, 1);
  assert.deepEqual(byName.records[0].personCandidate, {
    personId: 9,
    status: 'unique',
    candidates: [{ source: 'archived-dead-roster', name: '雲中' }],
    confidence: 'inferred',
  });
  assert.deepEqual(nativeArchiveHistoryPayload(byName.records[0].record), [9, 12, 2, 6],
    'candidate mapping never alters the raw save row');

  const ambiguous = getNativeArchiveView(archive, { view: 'history', query: '8' });
  assert.equal(ambiguous.records[0].personCandidate.status, 'ambiguous');
  assert.equal(ambiguous.records[0].personCandidate.candidates.length, 2);
  assert.deepEqual(ambiguous.records[0].record.re, [8, 12, 97, 4]);

  const unmatched = getNativeArchiveView(archive, { view: 'history', query: '77' });
  assert.equal(unmatched.records[0].personCandidate.status, 'unmatched');
  assert.deepEqual(unmatched.records[0].record.re, [77, 12, 15]);
});

test('native history searches confirmed formatter text without changing the archived row', () => {
  const record = { re: [77, 42, 97] };
  const archive = { persons_log: { records: [record] } };
  const page = getNativeArchiveView(archive, {
    view: 'history',
    query: '重傷保命',
    historyTextForRecord: () => '第42年 渡劫失敗，重傷保命',
  });

  assert.equal(page.filteredTotal, 1);
  assert.equal(page.records[0].record, record);
  assert.deepEqual(record.re, [77, 42, 97]);
});

test('native live-person lookup prefers the decoded table and falls back to the old fixture alias', () => {
  const nativeRows = [{ id: 1 }];
  const legacyRows = [{ id: 2 }];
  assert.equal(nativeArchiveLivePersonRecords({
    livepersons_n_value: { records: nativeRows },
    persons_n_value: { records: legacyRows },
  }), nativeRows);
  assert.equal(nativeArchiveLivePersonRecords({ persons_n_value: { records: legacyRows } }), legacyRows);
  assert.deepEqual(nativeArchiveLivePersonRecords({}), []);
});

test('native archive projects confirmed living-person scalars into a copied JSON row without requiring a death queue', () => {
  const sourceRow = {
    id: 20, _live: true, _exp: 12.5, _lvupsrate: 14.5, _level_l: 2, _level_s: 4,
    _linggen: 5, lgs: [false, true, true, true, false, false, false, false],
    _atk: 40, _feel: 10, _fu: 5, _job: 0, _age: 16, _agecount: 3, _agedrug: 1,
    _eventtime: 360, eventnum: 69, _guest: true, _leave: false, _fly: false,
    ispet: false, onevent: false, nomoney: false, onchange: false, _pet: -1,
    _onstar: false, born: true, dojob1: false,
    lvuptime: 23,
    nativeOnly: { keep: true },
  };
  const archive = {
    livepersons_n_value: {
      format: 'bare-json-sequence', records: [sourceRow], recordEncodings: ['json-string'],
    },
    deadpersons_n_value: { format: 'bare-json-sequence', records: [], recordEncodings: [] },
  };
  const projection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [],
    disciples: [{
      id: 20, alive: true, exp: 25.25, nativeLvupsrate: 37.123456789,
      nativeLevelL: 3, nativeLevelS: 1, nativeLvupTime: 0,
      linggenId: 4, nativeLinggenFlags: [false, true, true, false, false, false, false, false],
      attack: 37, feel: 8, fu: 0, nativeJob: 2, age: 17, agecount: 2, agedrug: 2,
      eventTime: 359, eventNum: 70, guest: false, leave: true, fly: true,
      isPet: true, onevent: true, nomoney: true, nativeOnChange: true, nativePetId: 31,
      nativeOnStar: true, nativeBorn: false, nativeDojob1: true,
      nativeImportedRecord: { id: 20, ...sourceRow },
    }],
  });

  assert.deepEqual([...projection.projectedLivePersonIds], [20]);
  assert.deepEqual([...projection.skippedLivePersonIds], []);
  assert.deepEqual(projection.archive.livepersons_n_value.records[0], {
    id: 20, _live: true, _exp: 25.25, _lvupsrate: Math.fround(37.123456789), _level_l: 3, _level_s: 1,
    _linggen: 4, lgs: [false, true, true, false, false, false, false, false],
    _atk: 37, _feel: 8, _fu: 0, _job: 2, _age: 17, _agecount: 2, _agedrug: 2,
    _eventtime: 359, eventnum: 70, _guest: false, _leave: true, _fly: true,
    ispet: true, onevent: true, nomoney: true, onchange: true, _pet: 31,
    _onstar: true, born: false, dojob1: true,
    lvuptime: 0,
    nativeOnly: { keep: true },
  });
  assert.equal(sourceRow._exp, 12.5, 'projection leaves the source archive row unchanged');
  assert.equal(sourceRow._lvupsrate, 14.5, 'projection leaves the original rate-cache field unchanged');
  assert.equal(sourceRow._linggen, 5, 'projection leaves the original source root grade unchanged');
  assert.deepEqual(sourceRow.lgs, [false, true, true, true, false, false, false, false],
    'projection leaves the original source root flags unchanged');

  const encoded = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(encoded, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.equal(roundTrip.tables.livepersons_n_value.records[0]._lvupsrate, Math.fround(37.123456789));
  assert.equal(roundTrip.tables.livepersons_n_value.recordEncodings[0], 'json-string');
});

test('native archive projects only a provenance-confirmed _lvupdrate cache', () => {
  const sourceRow = {
    id: 20, _live: true, onchange: false, _lvupdrate: 6.5,
  };
  const archive = {
    livepersons_n_value: {
      format: 're-envelope', records: [sourceRow], recordEncodings: ['json-string'],
    },
    deadpersons_n_value: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const confirmed = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [],
    disciples: [{
      id: 20, alive: true, nativeLvupdrate: 2.25, nativeLvupdrateKnown: true,
      nativeOnChange: false, nativeImportedRecord: { ...sourceRow },
    }],
  });
  assert.equal(confirmed.archive.livepersons_n_value.records[0]._lvupdrate, 2.25);
  assert.equal(confirmed.archive.livepersons_n_value.records[0].onchange, true,
    'a confirmed cache update follows the cday dirty-row behavior');
  assert.equal(sourceRow._lvupdrate, 6.5, 'projection leaves the source archive row unchanged');

  const unconfirmed = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [],
    disciples: [{
      id: 20, alive: true, nativeLvupdrate: 2.25, nativeLvupdrateKnown: false,
      nativeOnChange: false, nativeImportedRecord: { ...sourceRow },
    }],
  });
  assert.equal(unconfirmed.archive.livepersons_n_value.records[0]._lvupdrate, 6.5,
    'an estimated or otherwise unconfirmed cache keeps its original native value');
  assert.equal(unconfirmed.archive.livepersons_n_value.records[0].onchange, false);
});

test('native archive projects only known person.partner changes and preserves source rows on codec round-trip', () => {
  const staleFirstPartner = { id: 20, _live: true, partner: -1, _partner0: 5, row: 'earlier' };
  const partnerRow = { id: 21, _live: true, partner: -1, _partner0: 6 };
  const effectivePartnerRow = { id: 20, _live: true, partner: -1, _partner0: 7, row: 'effective' };
  const clearedRow = { id: 22, _live: true, partner: 23, _partner0: 8 };
  const archive = {
    livepersons_n_value: {
      format: 're-envelope',
      records: [staleFirstPartner, partnerRow, effectivePartnerRow, clearedRow],
      recordEncodings: ['json-value', 'json-value', 'json-value', 'json-value'],
    },
    deadpersons_n_value: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const sourceSnapshot = structuredClone(archive);
  const source = {
    id: 20, alive: true, feel: 0, onevent: true, partnerId: null, nativePartnerKnown: true,
    nativeImportedRecord: { id: 20, ...effectivePartnerRow },
  };
  const candidate = {
    id: 21, alive: true, feel: 0, onevent: true, partnerId: null, nativePartnerKnown: true,
    nativeImportedRecord: { id: 21, ...partnerRow },
  };
  const cleared = {
    id: 22, alive: true, partnerId: null, nativePartnerKnown: true,
    nativeImportedRecord: { id: 22, ...clearedRow },
  };
  const game = {
    year: 1, month: 1, xun: 1,
    disciples: [source, candidate, cleared],
    pendingNativeRelationshipProposals: [{ eventId: 113, sourceId: 20, candidateId: 21 }],
  };
  const decision = resolveNativeRelationshipProposal(game, 'accept');
  assert.equal(decision.status, 'accepted');
  assert.equal(source.partnerId, 21);
  assert.equal(candidate.partnerId, 20);

  const projection = projectNativeDeadPersonArchive(archive, game);

  assert.deepEqual(projection.archive.livepersons_n_value.records, [
    staleFirstPartner,
    { ...partnerRow, partner: 20 },
    { ...effectivePartnerRow, partner: 21 },
    { ...clearedRow, partner: -1 },
  ], 'the last source row per ID is projected; null means the native -1 sentinel');
  assert.deepEqual(projection.archive.livepersons_n_value.records.map(({ _partner0 }) => _partner0), [5, 6, 7, 8],
    'person.partner changes do not rewrite the separate _partner0 field');
  assert.deepEqual(archive, sourceSnapshot, 'projection never mutates the imported source archive');

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.livepersons_n_value.records, projection.archive.livepersons_n_value.records);
});

test('native setpartner projects the dirty bit only when the changed partner resolves', () => {
  const sourceRows = [
    { id: 50, _live: true, partner: -1, onchange: false },
    { id: 51, _live: true, partner: -1, onchange: false },
    { id: 52, _live: true, partner: -1, onchange: false },
  ];
  const people = [
    { id: 50, alive: true, partnerId: 51, nativePartnerKnown: true, nativeOnChange: false },
    { id: 51, alive: true, partnerId: -1, nativePartnerKnown: false, nativeOnChange: false },
    { id: 52, alive: true, partnerId: 99, nativePartnerKnown: true, nativeOnChange: false },
  ].map((person, index) => ({ ...person, nativeImportedRecord: { ...sourceRows[index] } }));
  const projection = projectNativeDeadPersonArchive({
    livepersons_n_value: { records: sourceRows },
    deadpersons_n_value: { records: [] },
  }, { nativeDeadPersonIds: [], disciples: people, equipment: [] });

  assert.deepEqual(projection.archive.livepersons_n_value.records, [
    { ...sourceRows[0], partner: 51, onchange: true },
    { ...sourceRows[1], partner: 50, onchange: true },
    { ...sourceRows[2], partner: 99, onchange: false },
  ], 'setpartner writes the reciprocal field and marks both rows only when its target lookup succeeds');
});

test('native archive preserves unknown or malformed person.partner values during projection', () => {
  const rows = [
    { id: 30, _live: true, partner: -1 },
    { id: 31, _live: true },
    { id: 32, _live: true, partner: -2 },
    { id: 33, _live: true, partner: '34' },
  ];
  const archive = {
    livepersons_n_value: { records: rows },
    deadpersons_n_value: { records: [] },
  };
  const projection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [],
    disciples: [
      { id: 30, alive: true, partnerId: 34, nativePartnerKnown: false, nativeImportedRecord: { id: 30, ...rows[0] } },
      { id: 31, alive: true, partnerId: 34, nativePartnerKnown: true, nativeImportedRecord: { id: 31, ...rows[1] } },
      { id: 32, alive: true, partnerId: 34, nativePartnerKnown: true, nativeImportedRecord: { id: 32, ...rows[2] } },
      { id: 33, alive: true, partnerId: 34, nativePartnerKnown: true, nativeImportedRecord: { id: 33, ...rows[3] } },
    ],
  });

  assert.deepEqual(projection.archive.livepersons_n_value.records, rows,
    'unknown provenance, absent fields, and invalid sentinels retain their original bytes/values');
  assert.deepEqual(archive.livepersons_n_value.records, rows, 'the source rows remain unchanged');
});

test('native archive preserves malformed linggen fields instead of normalizing them during projection', () => {
  const sourceRow = { id: 21, _live: true, _linggen: '5', lgs: [false, true, 1, true, false, false, false, false] };
  const projection = projectNativeDeadPersonArchive({
    livepersons_n_value: { records: [sourceRow] },
    deadpersons_n_value: { records: [] },
  }, {
    nativeDeadPersonIds: [],
    disciples: [{
      id: 21, alive: true, linggenId: 4,
      nativeLinggenFlags: [false, true, true, false, false, false, false, false],
      nativeImportedRecord: { id: 21, ...sourceRow },
    }],
  });

  assert.deepEqual([...projection.projectedLivePersonIds], []);
  assert.deepEqual([...projection.skippedLivePersonIds], []);
  assert.deepEqual(projection.archive.livepersons_n_value.records[0], sourceRow);
});

test('native cday linggen work cache survives archive projection and directory round-trip', () => {
  const originalWork = Array(8).fill(99);
  const sourceRow = { id: 21, _live: true, _lg_work: [...originalWork], _work: Array(8).fill(0.25) };
  const person = {
    id: 21, alive: true, nativeImportedRecord: { ...sourceRow },
    nativeLinggenFlags: [true, true, true, true, true, false, false, false],
    nativeLinggenWork: [...originalWork],
    nativeWork: Array(8).fill(1),
  };
  assert.deepEqual(refreshNativeLinggenWork(person).updatedIndexes, [2, 3, 4, 5, 6]);
  const archive = {
    livepersons_n_value: { format: 'bare-json-sequence', records: [sourceRow], recordEncodings: ['json-string'] },
    deadpersons_n_value: { format: 'bare-json-sequence', records: [], recordEncodings: [] },
  };
  const projection = projectNativeDeadPersonArchive(archive, { nativeDeadPersonIds: [], disciples: [person] });
  const expected = [99, 99, 0, 0, 0, 0, 6, 99];
  assert.deepEqual([...projection.projectedLivePersonIds], [21]);
  assert.deepEqual(projection.archive.livepersons_n_value.records[0]._lg_work, expected);
  assert.deepEqual(projection.archive.livepersons_n_value.records[0]._work, Array(8).fill(0.25),
    'the separate floating-point work cache is not overwritten');
  assert.deepEqual(sourceRow._lg_work, originalWork, 'projection does not mutate the imported row');

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const decoded = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(decoded.tables.livepersons_n_value.records[0]._lg_work, expected);

  const deathProjection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [21], disciples: [{ ...person, alive: false }],
  });
  assert.deepEqual(deathProjection.archive.deadpersons_n_value.records[0]._lg_work, expected,
    'the same cache is copied into the queued death snapshot');

  for (const malformed of [undefined, [1, 2], [0, 0, 0, 0, 0, 0, 0, 'bad']]) {
    const original = { id: 21, _live: true, ...(malformed === undefined ? {} : { _lg_work: malformed }) };
    const result = projectNativeDeadPersonArchive({
      livepersons_n_value: { records: [original] }, deadpersons_n_value: { records: [] },
    }, { nativeDeadPersonIds: [], disciples: [{ ...person, nativeImportedRecord: { ...original } }] });
    assert.deepEqual(result.archive.livepersons_n_value.records[0], original,
      'missing or malformed native vectors are preserved');
  }
  for (const malformedLocal of [undefined, [1, 2], [0, 0, 0, 0, 0, 0, 0, 0x80000000]]) {
    const result = projectNativeDeadPersonArchive(archive, {
      nativeDeadPersonIds: [], disciples: [{ ...person, nativeLinggenWork: malformedLocal }],
    });
    assert.deepEqual(result.archive.livepersons_n_value.records[0], sourceRow,
      'an unavailable or malformed local cache cannot replace a valid native vector');
  }
});

test('native marrow washing survives projection into the exported live-person row', () => {
  const game = createGame('洗髓投影測試');
  const person = game.disciples[0];
  const originalLinggenFlags = [false, true, true, true, false, false, false, false];
  const sourceRow = { id: person.id, _live: true, _linggen: 5, lgs: [...originalLinggenFlags] };
  Object.assign(person, {
    linggenId: 5,
    nativeLinggenFlags: [...originalLinggenFlags],
    maxAttack: 99999,
    nativeImportedRecord: { ...sourceRow },
  });
  game.resources.pillItems[10] = 1;
  game.resources.pills += 1;
  const archive = {
    livepersons_n_value: { records: [sourceRow] },
    deadpersons_n_value: { records: [] },
  };

  assert.equal(usePill(game, person.id, 10).ok, true);
  const projection = projectNativeDeadPersonArchive(archive, game);

  assert.deepEqual([...projection.projectedLivePersonIds], [person.id]);
  assert.equal(projection.archive.livepersons_n_value.records[0]._linggen, 4);
  assert.deepEqual(projection.archive.livepersons_n_value.records[0].lgs,
    [false, true, true, false, false, false, false, false]);
  assert.equal(sourceRow._linggen, 5);
  assert.deepEqual(sourceRow.lgs, originalLinggenFlags);

  person.alive = false;
  game.nativeDeadPersonIds.push(person.id);
  const deathProjection = projectNativeDeadPersonArchive(archive, game);
  assert.deepEqual([...deathProjection.projectedIds], [person.id]);
  assert.equal(deathProjection.archive.deadpersons_n_value.records[0]._linggen, 4);
  assert.deepEqual(deathProjection.archive.deadpersons_n_value.records[0].lgs,
    [false, true, true, false, false, false, false, false]);
  assert.equal(sourceRow._live, true, 'live source row remains untouched when appending the death snapshot');
});

test('native archive projects known living equipment slots and owner changes into effective source rows', () => {
  const sourceRow = { id: 20, _live: true, onchange: false, equip: [11, -1, -1, -1, -1] };
  const archive = {
    livepersons_n_value: { format: 're-envelope', records: [sourceRow], recordEncodings: ['json-value'] },
    deadpersons_n_value: { format: 're-envelope', records: [], recordEncodings: [] },
    equips0_n_value: { format: 're-envelope', records: [
      { id: 11, _owner: 20, sourceRevision: 'old-duplicate' },
      { id: 11, _owner: 20, sourceRevision: 'effective-row' },
    ], recordEncodings: ['json-value', 'json-value'] },
    equips1_n_value: { format: 're-envelope', records: [{ id: 12, _owner: -1 }], recordEncodings: ['json-value'] },
  };
  const projection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [],
    disciples: [{
      id: 20, alive: true, nativeImportedRecord: { ...sourceRow },
      equipmentIds: [null, 2, null, null, null],
      nativeEquipmentSlotsKnown: [true, true, false, false, false],
    }],
    equipment: [
      { id: 1, categoryId: 0, nativeId: 11, nativeOwner: -1, nativeOwnerRaw: 20, nativeOwnerKnown: true },
      { id: 2, categoryId: 1, nativeId: 12, nativeOwner: 20, nativeOwnerRaw: -1, nativeOwnerKnown: true },
    ],
  });

  assert.deepEqual([...projection.projectedLiveEquipmentSlotIds], [20]);
  assert.deepEqual([...projection.skippedLiveEquipmentSlotIds], []);
  assert.deepEqual([...projection.projectedEquipmentOwnerKeys], ['0:11', '1:12']);
  assert.deepEqual(projection.archive.livepersons_n_value.records[0].equip, [-1, 12, -1, -1, -1]);
  assert.equal(projection.archive.livepersons_n_value.records[0].onchange, true,
    'person.setequip marks the live native person dirty when a known equipment slot changes');
  assert.deepEqual(projection.archive.equips0_n_value.records, [
    { id: 11, _owner: 20, sourceRevision: 'old-duplicate' },
    { id: 11, _owner: -1, sourceRevision: 'effective-row' },
  ], 'owner projection follows the original app dictionary last-write-wins row');
  assert.deepEqual(projection.archive.equips1_n_value.records, [{ id: 12, _owner: 20 }]);
  assert.deepEqual(sourceRow.equip, [11, -1, -1, -1, -1], 'the imported row remains unchanged');
  assert.deepEqual(archive.equips0_n_value.records.map(({ _owner }) => _owner), [20, 20],
    'the imported equipment rows remain unchanged');

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.livepersons_n_value.records[0].equip, [-1, 12, -1, -1, -1]);
  assert.equal(roundTrip.tables.livepersons_n_value.records[0].onchange, true);
  assert.deepEqual(roundTrip.tables.equips0_n_value.records.map(({ _owner }) => _owner), [20, -1]);
  assert.equal(roundTrip.tables.equips1_n_value.records[0]._owner, 20);
});

test('native equipment sale owner -2 survives projection and native table round-trip', () => {
  const game = createGame('出售投影測試');
  const sourceRow = { id: 902, _owner: -1, sourceRevision: 'imported-storage-row' };
  const item = {
    id: 902, categoryId: 0, nativeId: 902, name: '原生庫房法器', level: 3, mar: false,
    nativeOwner: -1, nativeOwnerRaw: -1, nativeOwnerKnown: true,
  };
  game.equipment.push(item);
  const archive = {
    livepersons_n_value: { format: 'bare-json-sequence', records: [], recordEncodings: [] },
    deadpersons_n_value: { format: 'bare-json-sequence', records: [], recordEncodings: [] },
    equips0_n_value: {
      format: 'bare-json-sequence', records: [sourceRow], recordEncodings: ['json-string'],
    },
  };

  assert.equal(sellNativeEquipment(game, item.id).ok, true);
  assert.equal(item.nativeOwner, -2, 'sale retains the item with the native sold-owner sentinel');
  const projection = projectNativeDeadPersonArchive(archive, game);
  assert.deepEqual([...projection.projectedEquipmentOwnerKeys], ['0:902']);
  assert.deepEqual(projection.archive.equips0_n_value.records[0], {
    id: 902, _owner: -2, sourceRevision: 'imported-storage-row',
  });
  assert.deepEqual(sourceRow, { id: 902, _owner: -1, sourceRevision: 'imported-storage-row' });

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.equal(roundTrip.tables.equips0_n_value.records[0]._owner, -2);
  assert.equal(roundTrip.tables.equips0_n_value.recordEncodings[0], 'json-string');
});

test('native archive projects repaired imported equipment damage and dirty flags without changing soulb', () => {
  const sourceRow = { id: 903, _owner: -1, mar: true, onchange: false, soulb: false, revision: 'source' };
  const archive = {
    deadpersons_n_value: { format: 'bare-json-sequence', records: [], recordEncodings: [] },
    equips0_n_value: {
      format: 'bare-json-sequence', records: [sourceRow], recordEncodings: ['json-string'],
    },
  };
  const projection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [],
    disciples: [],
    equipment: [{
      id: 903, categoryId: 0, nativeId: 903, mar: false, nativeMarKnown: true,
      onchange: true, soulb: false, nativeSoulbKnown: false,
    }],
  });

  assert.deepEqual([...projection.projectedEquipmentRepairKeys], ['0:903']);
  assert.deepEqual(projection.archive.equips0_n_value.records[0], {
    id: 903, _owner: -1, mar: false, onchange: true, soulb: false, revision: 'source',
  });
  assert.deepEqual(sourceRow, { id: 903, _owner: -1, mar: true, onchange: false, soulb: false, revision: 'source' },
    'the source archive remains unchanged');

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.equips0_n_value.records[0], projection.archive.equips0_n_value.records[0]);
  assert.equal(roundTrip.tables.equips0_n_value.recordEncodings[0], 'json-string');
});

test('native tianti gold equipment is projected with ctor defaults and survives native table round-trip', () => {
  const game = createGame('天梯法器投影測試');
  const person = game.disciples[0];
  game.nativeSaveMaps = { ints: {} };
  Object.assign(person, {
    nativeLevelL: 0,
    nativeLevelS: 0,
    nativeLinggenFlags: [true, false, false, false, false, false, false, false],
    nativeEffectsKnown: true,
    nativeRelationshipsKnown: true,
    partnerId: null,
    exp: 1000,
  });
  const randomDraws = [0.99, 0.5];
  const result = attemptBreakthrough(
    game, person.id, 0, withExplicitTestIntegerRange(() => randomDraws.shift()), { nativeLevelUp: true },
  );
  assert.equal(result.success, true);
  assert.equal(result.nativeTiantiProgress.awardedItems.length, 1);
  const goldItem = game.equipment.find(({ name }) => name === '仙靈暖玉');
  assert.equal(goldItem.nativeSaveRecordProjectable, true);
  assert.equal(goldItem.onchange, false);
  assert.equal(goldItem.tempcan, false);

  const sourceGear = { id: 555, _owner: -1, sourceRevision: 'existing-native-equipment' };
  const archive = {
    deadpersons_n_value: { format: 'bare-json-sequence', records: [], recordEncodings: [] },
    equips3_n_value: {
      format: 'bare-json-sequence', records: [sourceGear], recordEncodings: ['json-string'],
    },
  };
  const projection = projectNativeDeadPersonArchive(archive, game);
  assert.deepEqual([...projection.projectedNewEquipmentKeys], ['3:99999']);
  assert.deepEqual([...projection.skippedNewEquipmentKeys], []);
  const projectedGear = projection.archive.equips3_n_value.records[1];
  assert.equal(projectedGear.id, 99999);
  assert.equal(projectedGear._owner, -1);
  assert.equal(projectedGear.maker, -2);
  assert.equal(projectedGear.onchange, false);
  assert.equal(projectedGear.tempcan, false);
  assert.deepEqual(projectedGear.cond, goldItem.nativeConditions);
  assert.deepEqual(sourceGear, { id: 555, _owner: -1, sourceRevision: 'existing-native-equipment' });

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.equal(roundTrip.tables.equips3_n_value.records[1].id, 99999);
  assert.equal(roundTrip.tables.equips3_n_value.records[1]._owner, -1);
  assert.equal(roundTrip.tables.equips3_n_value.recordEncodings[1], 'json-string');
});

test('native archive appends fully mapped generated equipment and writes its live category slot', () => {
  const sourcePerson = { id: 20, _live: true, equip: [-1, -1, -1, -1, -1] };
  const sourceGear = { id: 22, _owner: -1, sourceRevision: 'existing' };
  const archive = {
    livepersons_n_value: { format: 'bare-json-sequence', records: [sourcePerson], recordEncodings: ['json-string'] },
    deadpersons_n_value: { format: 'bare-json-sequence', records: [], recordEncodings: [] },
    equips2_n_value: {
      format: 'bare-json-sequence', records: [sourceGear], recordEncodings: ['json-string'],
    },
    equips2_face: {
      format: 'bare-json-sequence', records: [{ re: equipmentFaceVector(22) }], recordEncodings: ['json-string'],
    },
  };
  const item = {
    id: 31, nativeId: 10003, nativeSaveRecordProjectable: true,
    categoryId: 2, nativeType1: 3, level: 1, maker: 20, nativeOwner: 20,
    name: '宙階鞋·青雲', soulname: '雲', soul: 0,
    onchange: false, soulb: false, tempcan: false, mar: false,
    effects: [0, 0, 2, 3, 0, 0, 0, 0, 0.5, -0.05, 1],
    nativeConditions: {
      c0: [1, 1], c1: [2, 2, 1, 1, 1, 1, 1, 1],
      c2: Array(8).fill(1), c3: Array(9).fill(1), c4: Array(6).fill(1),
    },
    facekey: [], facevalue: [],
  };
  const mappedGame = {
    nativeDeadPersonIds: [],
    disciples: [{
      id: 20, alive: true, nativeImportedRecord: { ...sourcePerson },
      equipmentIds: [null, null, 31, null, null],
      nativeEquipmentSlotsKnown: [false, false, true, false, false],
    }],
    equipment: [item],
    nativeEquipmentFacesByCategory: { '2': { '10003': equipmentFaceVector(10003) } },
  };
  const projection = projectNativeDeadPersonArchive(archive, mappedGame);

  assert.deepEqual([...projection.projectedNewEquipmentKeys], ['2:10003']);
  assert.deepEqual([...projection.skippedNewEquipmentKeys], []);
  assert.deepEqual([...projection.projectedLiveEquipmentSlotIds], [20]);
  assert.deepEqual([...projection.projectedEquipmentFaceKeys], ['2:10003']);
  assert.deepEqual([...projection.skippedEquipmentFaceKeys], []);
  assert.deepEqual(projection.archive.livepersons_n_value.records[0].equip, [-1, -1, 10003, -1, -1]);
  const row = projection.archive.equips2_n_value.records[1];
  assert.deepEqual(Object.keys(row), [
    'id', 'cond', 'effect', 'onchange', 'soulb', 'type', 'type1', 'tempcan',
    '_owner', 'maker', 'mar', '_name', 'level', 'soul', 'soulname', 'facekey', 'facevalue',
  ]);
  assert.equal(row.id, 10003);
  assert.equal(row.type, 2);
  assert.equal(row.type1, 3);
  assert.equal(row._owner, 20);
  assert.equal(row._name, item.name);
  assert.equal(row.soulname, item.soulname, 'generated equipment keeps the native second suffix field in save projection');
  assert.deepEqual(row.cond.c1, item.nativeConditions.c1);
  assert.deepEqual(row.effect, item.effects.map(Math.fround));
  assert.equal(projection.archive.equips2_n_value.recordEncodings[1], 'json-string');
  assert.deepEqual(projection.archive.equips2_face.records[1], { re: equipmentFaceVector(10003) });
  assert.equal(projection.archive.equips2_face.recordEncodings[1], 'json-string');
  assert.deepEqual(sourcePerson.equip, [-1, -1, -1, -1, -1]);
  assert.deepEqual(archive.equips2_n_value.records, [sourceGear], 'source archive rows remain unchanged');
  assert.deepEqual(archive.equips2_face.records, [{ re: equipmentFaceVector(22) }], 'source face rows remain unchanged');

  const secondProjection = projectNativeDeadPersonArchive(projection.archive, mappedGame);
  assert.deepEqual([...secondProjection.projectedNewEquipmentKeys], [],
    'an exact row already appended by the previous projection is not appended a second time');
  assert.deepEqual([...secondProjection.skippedNewEquipmentKeys], [],
    'a uniquely matching source row is not reported as an ID collision');
  assert.deepEqual(secondProjection.archive.equips2_n_value.records, projection.archive.equips2_n_value.records);
  assert.deepEqual(secondProjection.archive.livepersons_n_value.records[0].equip, [-1, -1, 10003, -1, -1]);

  const reorderKeysRecursively = (value) => {
    if (Array.isArray(value)) return value.map(reorderKeysRecursively);
    if (!value || typeof value !== 'object') return value;
    return Object.fromEntries(Object.entries(value).reverse()
      .map(([key, nested]) => [key, reorderKeysRecursively(nested)]));
  };
  const reorderedArchive = structuredClone(projection.archive);
  reorderedArchive.equips2_n_value.records[1] = reorderKeysRecursively(
    reorderedArchive.equips2_n_value.records[1],
  );
  const reorderedProjection = projectNativeDeadPersonArchive(reorderedArchive, mappedGame);
  assert.deepEqual([...reorderedProjection.skippedNewEquipmentKeys], [],
    'object key order does not change full-record equality');
  assert.deepEqual(reorderedProjection.archive.equips2_n_value.records, reorderedArchive.equips2_n_value.records);

  const unknownEncodingArchive = structuredClone(projection.archive);
  unknownEncodingArchive.equips2_n_value.recordEncodings[1] = 'json-value';
  const unknownEncodingProjection = projectNativeDeadPersonArchive(unknownEncodingArchive, mappedGame);
  assert.deepEqual([...unknownEncodingProjection.projectedNewEquipmentKeys], []);
  assert.deepEqual([...unknownEncodingProjection.skippedNewEquipmentKeys], ['2:10003'],
    'an unsupported source row encoding remains fail-closed');

  const duplicateSourceArchive = structuredClone(projection.archive);
  duplicateSourceArchive.equips2_n_value.records.push(structuredClone(row));
  duplicateSourceArchive.equips2_n_value.recordEncodings.push('json-string');
  const duplicateSourceProjection = projectNativeDeadPersonArchive(duplicateSourceArchive, mappedGame);
  assert.deepEqual([...duplicateSourceProjection.projectedNewEquipmentKeys], []);
  assert.deepEqual([...duplicateSourceProjection.skippedNewEquipmentKeys], ['2:10003'],
    'duplicate source IDs are not considered an unambiguous prior projection');

  const duplicateCandidateProjection = projectNativeDeadPersonArchive(archive, {
    ...mappedGame, equipment: [item, { ...item, id: 32 }],
  });
  assert.deepEqual([...duplicateCandidateProjection.projectedNewEquipmentKeys], []);
  assert.deepEqual([...duplicateCandidateProjection.skippedNewEquipmentKeys], ['2:10003'],
    'duplicate generated candidates remain fail-closed');

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.livepersons_n_value.records[0].equip, [-1, -1, 10003, -1, -1]);
  assert.deepEqual(roundTrip.tables.equips2_n_value.records[1], row);
  assert.equal(roundTrip.tables.equips2_n_value.recordEncodings[1], 'json-string');
  assert.deepEqual(roundTrip.tables.equips2_face.records[1], { re: equipmentFaceVector(10003) });
  assert.equal(roundTrip.tables.equips2_face.recordEncodings[1], 'json-string');

  const unknownDamageProjection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [], disciples: [],
    equipment: [{ ...item, id: 32, nativeId: 10004, nativeMarKnown: false }],
    nativeEquipmentFacesByCategory: { '2': { '10004': equipmentFaceVector(10004) } },
  });
  assert.deepEqual([...unknownDamageProjection.projectedNewEquipmentKeys], []);
  assert.deepEqual([...unknownDamageProjection.skippedNewEquipmentKeys], ['2:10004'],
    'an explicit unknown mar marker blocks native equipment row synthesis');

  const unknownSoulProjection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [], disciples: [],
    equipment: [
      { ...item, id: 33, nativeId: 10005, nativeSoulKnown: false },
      { ...item, id: 34, nativeId: 10006, nativeSoulbKnown: false },
    ],
    nativeEquipmentFacesByCategory: {
      '2': {
        '10005': equipmentFaceVector(10005),
        '10006': equipmentFaceVector(10006),
      },
    },
  });
  assert.deepEqual([...unknownSoulProjection.projectedNewEquipmentKeys], []);
  assert.deepEqual([...unknownSoulProjection.skippedNewEquipmentKeys], ['2:10005', '2:10006'],
    'explicit unknown soul/soulb markers block native equipment row synthesis');
});

test('native archive updates every consistent duplicate face row when a soul portrait changes', () => {
  const oldFace = equipmentFaceVector(22);
  const newFace = equipmentFaceVector(22);
  newFace[2] = 3;
  const archive = {
    deadpersons_n_value: { records: [] },
    equips2_n_value: { records: [{ id: 22 }], recordEncodings: ['json-string'] },
    equips2_face: {
      records: [{ re: oldFace }, { re: [...oldFace] }], recordEncodings: ['json-string', 'json-string'],
    },
  };
  const projection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [], disciples: [],
    equipment: [{ id: 1, categoryId: 2, nativeId: 22 }],
    nativeEquipmentFacesByCategory: { '2': { '22': newFace } },
  });

  assert.deepEqual([...projection.projectedEquipmentFaceKeys], ['2:22']);
  assert.deepEqual([...projection.skippedEquipmentFaceKeys], []);
  assert.deepEqual(projection.archive.equips2_face.records, [{ re: newFace }, { re: newFace }],
    'all source duplicates stay equal so native import does not treat them as a conflict');
  assert.deepEqual(archive.equips2_face.records, [{ re: oldFace }, { re: oldFace }]);
});

test('native archive projects only queued generated-person faces into persons_face JSON-string rows', () => {
  const existingFace = personFaceVector(19, 3);
  const generatedFace = personFaceVector(20, 4);
  const archive = {
    deadpersons_n_value: { format: 'bare-json-sequence', records: [], recordEncodings: [] },
    persons_face: {
      format: 'bare-json-sequence',
      records: [{ re: existingFace }],
      recordEncodings: ['json-string'],
    },
  };
  const game = {
    disciples: [
      { id: 20, sexCode: 4, nativeFaceSaveQueued: true, nativeAppearance: generatedFace },
      { id: 21, sexCode: 4, nativeAppearance: personFaceVector(21, 4) },
    ],
  };

  const projection = projectNativeDeadPersonArchive(archive, game);

  assert.deepEqual([...projection.projectedPersonFaceIds], [20]);
  assert.deepEqual([...projection.skippedPersonFaceIds], []);
  assert.deepEqual(projection.archive.persons_face.records, [
    { re: existingFace }, { re: generatedFace },
  ]);
  assert.deepEqual(projection.archive.persons_face.recordEncodings, ['json-string', 'json-string']);
  assert.deepEqual(archive.persons_face.records, [{ re: existingFace }], 'source archive rows remain unchanged');

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_face.records, [
    { re: existingFace }, { re: generatedFace },
  ]);
  assert.deepEqual(roundTrip.tables.persons_face.recordEncodings, ['json-string', 'json-string']);

  const queueClearedGame = {
    disciples: game.disciples.map((person) => ({ ...person, nativeFaceSaveQueued: false })),
  };
  const replay = projectNativeDeadPersonArchive(projection.archive, queueClearedGame);
  assert.equal(replay.archive.persons_face.records.length, 2, 'qsavegame clears the face queue after appending it');
  assert.deepEqual([...replay.projectedPersonFaceIds], []);
  assert.deepEqual([...replay.skippedPersonFaceIds], []);
});

test('native archive preserves a queued JsonUtility null result as an empty JSON-string value', () => {
  const archive = {
    persons_face: {
      format: 'bare-json-sequence',
      records: [],
      recordEncodings: [],
    },
  };
  const game = {
    disciples: [],
    nativeFaceSaveQueue: [{ personId: 20, serializedJson: '' }],
  };

  const projection = projectNativeDeadPersonArchive(archive, game);

  assert.deepEqual([...projection.projectedPersonFaceIds], [20]);
  assert.deepEqual([...projection.skippedPersonFaceIds], []);
  assert.deepEqual(projection.archive.persons_face.records, ['']);
  assert.deepEqual(projection.archive.persons_face.recordEncodings, ['json-value']);
  assert.deepEqual(archive.persons_face.records, [], 'the source archive remains unchanged');

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_face.records, ['']);
  assert.deepEqual(roundTrip.tables.persons_face.recordEncodings, ['json-value']);
});

test('native archive marks present malformed person-face serialization unresolved', () => {
  const malformedVector = [20, 4];
  const archive = {
    persons_face: {
      format: 'bare-json-sequence',
      records: [{ re: malformedVector }],
      recordEncodings: ['json-string'],
    },
  };
  const game = {
    disciples: [],
    nativeFaceSaveQueue: [{
      personId: 20,
      serializationStatus: 'unresolved-native-face-vector-json',
      rawVector: malformedVector,
    }],
  };

  const projection = projectNativeDeadPersonArchive(archive, game);

  assert.deepEqual([...projection.projectedPersonFaceIds], []);
  assert.deepEqual([...projection.skippedPersonFaceIds], [20]);
  assert.deepEqual(projection.archive.persons_face.records, [{ re: malformedVector }],
    'projection retains the source row and does not invent the serializer output');
  assert.deepEqual(archive.persons_face.records, [{ re: malformedVector }],
    'the imported source archive remains unchanged');
});

test('native archive appends a queued replacement face after an existing persons_face row', () => {
  const previousFace = personFaceVector(20, 3);
  const replacementFace = personFaceVector(20, 4);
  const archive = {
    persons_face: {
      format: 'bare-json-sequence',
      records: [{ re: previousFace }],
      recordEncodings: ['json-string'],
    },
  };
  const game = {
    disciples: [{
      id: 20,
      sexCode: 4,
      nativeFaceSaveQueued: true,
      nativeAppearance: replacementFace,
    }],
  };

  const projection = projectNativeDeadPersonArchive(archive, game);

  assert.deepEqual([...projection.projectedPersonFaceIds], [20]);
  assert.deepEqual([...projection.skippedPersonFaceIds], []);
  assert.deepEqual(projection.archive.persons_face.records, [
    { re: previousFace }, { re: replacementFace },
  ]);
  assert.deepEqual(projection.archive.persons_face.recordEncodings, ['json-string', 'json-string']);
  assert.deepEqual(archive.persons_face.records, [{ re: previousFace }], 'source archive remains immutable');

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_face.records, [
    { re: previousFace }, { re: replacementFace },
  ]);
});

test('native face save projection preserves explicit queue order and repeated person IDs', () => {
  const firstFace = personFaceVector(20, 4);
  const otherFace = personFaceVector(21, 3);
  const replacementFace = [...firstFace];
  replacementFace[11] += 1;
  const archive = {
    persons_face: {
      format: 'bare-json-sequence',
      records: [{ re: personFaceVector(19, 3) }],
      recordEncodings: ['json-string'],
    },
  };
  const game = {
    disciples: [
      { id: 20, sexCode: 4, nativeAppearance: replacementFace, nativeFaceSaveQueued: true },
      { id: 21, sexCode: 3, nativeAppearance: otherFace, nativeFaceSaveQueued: true },
    ],
    nativeFaceSaveQueue: [
      { personId: 20, vector: firstFace },
      { personId: 21, vector: otherFace },
      { personId: 20, vector: replacementFace },
    ],
  };

  const projection = projectNativeDeadPersonArchive(archive, game);

  assert.deepEqual(projection.archive.persons_face.records, [
    { re: personFaceVector(19, 3) },
    { re: firstFace },
    { re: otherFace },
    { re: replacementFace },
  ]);
  assert.deepEqual([...projection.projectedPersonFaceIds], [20, 21]);
  assert.deepEqual([...projection.skippedPersonFaceIds], []);
  assert.deepEqual(archive.persons_face.records, [{ re: personFaceVector(19, 3) }],
    'projection keeps the original source archive immutable');

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_face.records, projection.archive.persons_face.records);
});

test('championship face enters persons_face export only after dischampion confirmation', () => {
  const game = createGame('大比外觀存檔');
  const prize = {
    id: 921, name: '外觀持久化測試法器', kind: '佩飾', categoryId: 3, level: 3, forgeLevel: 3,
    nativeOwner: -1, nativeOwnerKnown: true, mar: false,
  };
  game.equipment.push(prize);
  const generated = createNativeChampionshipCandidate(game, prize.id, () => 0.5);
  assert.equal(generated.ok, true);
  const candidate = generated.candidate;
  const archive = {
    deadpersons_n_value: { format: 'bare-json-sequence', records: [], recordEncodings: [] },
    persons_face: { format: 'bare-json-sequence', records: [], recordEncodings: [] },
  };

  const pendingProjection = projectNativeDeadPersonArchive(archive, game);
  assert.deepEqual([...pendingProjection.projectedPersonFaceIds], [],
    'a generated but unconfirmed candidate has not reached root.dischampion.savenewface');

  assert.equal(resolveNativeChampionshipDecision(game, candidate.id, 'no-master').ok, true);
  const resolvedProjection = projectNativeDeadPersonArchive(archive, game);
  assert.deepEqual([...resolvedProjection.projectedPersonFaceIds], [candidate.id]);
  assert.deepEqual(resolvedProjection.archive.persons_face.records, [{ re: candidate.nativeAppearance }]);
  assert.deepEqual(resolvedProjection.archive.persons_face.recordEncodings, ['json-string']);
  assert.deepEqual(archive.persons_face.records, [], 'source archive remains immutable');
});

test('native archive skips queued person faces when their table encoding or vector is not confirmed', () => {
  const face = personFaceVector(20, 4);
  const person = { id: 20, sexCode: 4, nativeFaceSaveQueued: true, nativeAppearance: face };
  const wrongEncoding = projectNativeDeadPersonArchive({
    persons_face: { format: 'bare-json-sequence', records: [{ re: personFaceVector(19, 3) }], recordEncodings: ['object'] },
  }, { disciples: [person] });
  assert.deepEqual([...wrongEncoding.projectedPersonFaceIds], []);
  assert.deepEqual([...wrongEncoding.skippedPersonFaceIds], [20]);
  assert.equal(wrongEncoding.archive.persons_face.records.length, 1);

  const malformed = projectNativeDeadPersonArchive({
    persons_face: { format: 'bare-json-sequence', records: [], recordEncodings: [] },
  }, { disciples: [{ ...person, nativeAppearance: [20, 4] }] });
  assert.deepEqual([...malformed.projectedPersonFaceIds], []);
  assert.deepEqual([...malformed.skippedPersonFaceIds], [20]);
  assert.deepEqual(malformed.archive.persons_face.records, []);
});

test('native archive skips generated equipment when its field projection is incomplete', () => {
  const archive = {
    deadpersons_n_value: { records: [] },
    equips0_n_value: { records: [{ id: 10 }], recordEncodings: ['json-string'] },
    equips0_face: { records: [{ re: equipmentFaceVector(10) }], recordEncodings: ['json-string'] },
  };
  const projection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [], disciples: [],
    equipment: [{ id: 11, categoryId: 0, nativeId: 10000, nativeSaveRecordProjectable: true }],
    nativeEquipmentFacesByCategory: { '0': { '10000': [10000] } },
  });

  assert.deepEqual([...projection.projectedNewEquipmentKeys], []);
  assert.deepEqual([...projection.skippedNewEquipmentKeys], ['0:10000']);
  assert.deepEqual([...projection.projectedEquipmentFaceKeys], []);
  assert.deepEqual([...projection.skippedEquipmentFaceKeys], ['0:10000']);
  assert.deepEqual(projection.archive.equips0_n_value.records, [{ id: 10 }]);
  assert.deepEqual(projection.archive.equips0_face.records, [{ re: equipmentFaceVector(10) }]);
  assert.equal(archive.equips0_n_value.records.length, 1);
});

test('native archive skips generated equipment when imported level or subtype certainty is false', () => {
  const archive = {
    deadpersons_n_value: { records: [] },
    equips0_n_value: { records: [{ id: 10 }], recordEncodings: ['json-string'] },
    equips0_face: { records: [{ re: equipmentFaceVector(10) }], recordEncodings: ['json-string'] },
  };
  const completeGear = {
    id: 11, nativeId: 10001, nativeSaveRecordProjectable: true,
    categoryId: 0, nativeType1: 0, nativeType1Known: true,
    level: 1, nativeEquipmentLevelKnown: true, maker: 20, nativeOwner: -1,
    name: '完整投影測試法器', soulname: '測試', soul: 0,
    onchange: false, soulb: false, tempcan: false, mar: false,
    nativeMarKnown: true, nativeSoulKnown: true, nativeSoulbKnown: true,
    effects: Array(11).fill(0), facekey: [], facevalue: [],
    nativeConditions: {
      c0: [1, 1], c1: Array(8).fill(1), c2: Array(8).fill(1),
      c3: Array(9).fill(1), c4: Array(6).fill(1),
    },
  };

  for (const unknownField of ['nativeEquipmentLevelKnown', 'nativeType1Known']) {
    const item = { ...completeGear, [unknownField]: false };
    const projection = projectNativeDeadPersonArchive(archive, {
      nativeDeadPersonIds: [], disciples: [], equipment: [item],
      nativeEquipmentFacesByCategory: { '0': { '10001': equipmentFaceVector(10001) } },
    });
    assert.deepEqual([...projection.projectedNewEquipmentKeys], [], `${unknownField}: item row is not serialized`);
    assert.deepEqual([...projection.skippedNewEquipmentKeys], ['0:10001'], `${unknownField}: uncertainty is surfaced`);
    assert.deepEqual([...projection.skippedEquipmentFaceKeys], [],
      `${unknownField}: a face row is not considered until its generated gear row is projectable`);
  }
});

test('live equipment projection preserves unknown or malformed native slots', () => {
  const archive = {
    livepersons_n_value: { records: [{ id: 20, equip: [11, -1, -1, -1, -1] }] },
    deadpersons_n_value: { records: [] },
  };
  const projection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [],
    disciples: [{
      id: 20, alive: true, nativeImportedRecord: { id: 20 },
      equipmentIds: [null, null, null, null, null],
      nativeEquipmentSlotsKnown: [false, true, false, false, false],
    }],
    equipment: [],
  });
  assert.deepEqual(projection.archive.livepersons_n_value.records[0].equip, [11, -1, -1, -1, -1],
    'a slot without known source or local mutation provenance retains its source value');
  assert.deepEqual([...projection.projectedLiveEquipmentSlotIds], []);
});

test('native live-person archive projection preserves malformed scalar fields and reports a missing source row', () => {
  const archive = {
    livepersons_n_value: { records: [{
      id: 20, _live: true, _exp: 'unknown', _atk: 40, _job: 0,
      _age: '16', _agecount: -1, _agedrug: 1.5,
      _eventtime: -1, eventnum: '69', _guest: 'invalid', _leave: false,
    }] },
    deadpersons_n_value: { records: [] },
  };
  const projection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [],
    disciples: [
      {
        id: 20, alive: true, exp: 50, attack: 25, nativeJob: 1, age: 20,
        agecount: 1, agedrug: 4, eventTime: 5, eventNum: 71,
        guest: true, leave: true, nativeImportedRecord: { id: 20 },
      },
      { id: 21, alive: true, exp: 1, nativeImportedRecord: { id: 21 } },
    ],
  });

  assert.deepEqual([...projection.projectedLivePersonIds], [20]);
  assert.deepEqual([...projection.skippedLivePersonIds], [21]);
  assert.deepEqual(projection.archive.livepersons_n_value.records[0], {
    id: 20, _live: true, _exp: 'unknown', _atk: 25, _job: 1,
    _age: '16', _agecount: -1, _agedrug: 1.5,
    _eventtime: -1, eventnum: '69', _guest: 'invalid', _leave: true,
  });
});

test('native live-person archive projection persists changed family codes through the exact Int32 field', () => {
  const sourceRows = [
    { id: 20, _live: true, _fami: 2, onchange: false },
    { id: 21, _live: true, _fami: '3', onchange: false },
    { id: 22, _live: true, _fami: 4, onchange: false },
  ];
  const archive = {
    livepersons_n_value: { format: 're-envelope', records: sourceRows },
    deadpersons_n_value: { format: 're-envelope', records: [] },
  };
  const projection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [],
    disciples: [
      {
        id: 20, alive: true, fami: 7, nativeOnChange: false,
        nativeImportedRecord: { ...sourceRows[0] },
      },
      {
        id: 21, alive: true, fami: 7, nativeOnChange: false,
        nativeImportedRecord: { ...sourceRows[1] },
      },
      {
        id: 22, alive: true, fami: 0x80000000, nativeOnChange: false,
        nativeImportedRecord: { ...sourceRows[2] },
      },
    ],
  });

  assert.deepEqual([...projection.projectedLivePersonIds], [20]);
  assert.deepEqual(projection.archive.livepersons_n_value.records, [
    { ...sourceRows[0], _fami: 7, onchange: true },
    sourceRows[1],
    sourceRows[2],
  ], 'only a changed Int32 family value is projected, with the native setter onchange effect');
  assert.deepEqual(archive.livepersons_n_value.records, sourceRows,
    'projection keeps the imported source archive immutable');
  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.livepersons_n_value.records, projection.archive.livepersons_n_value.records,
    'the exact family projection survives the native table codec round-trip');

  const deathProjection = projectNativeDeadPersonArchive({
    livepersons_n_value: { records: [{ ...sourceRows[0] }] },
    deadpersons_n_value: { records: [] },
  }, {
    nativeDeadPersonIds: [20],
    disciples: [{
      id: 20, alive: false, fami: 7, nativeOnChange: false,
      nativeImportedRecord: { ...sourceRows[0] },
    }],
    equipment: [],
  });
  assert.equal(deathProjection.archive.deadpersons_n_value.records[0]._fami, 7,
    'the same known family field is included in a newly appended death snapshot');
  assert.equal(deathProjection.archive.deadpersons_n_value.records[0].onchange, true,
    'the death snapshot retains person.set_fami onchange even when local imported state was stale');
});

test('native live-person archive projection copies complete known relation lists and round-trips them', () => {
  const sourceRow = {
    id: 30,
    _live: true,
    friends: [1],
    refriends: [2],
    enemy: [3],
    children: [4],
    apprentices: [5],
    onchange: false,
  };
  const sourceRows = [sourceRow];
  const sourceRowsBefore = structuredClone(sourceRows);
  const archive = {
    livepersons_n_value: { format: 're-envelope', records: sourceRows },
    deadpersons_n_value: { format: 're-envelope', records: [] },
  };
  const person = {
    id: 30,
    alive: true,
    friends: [10, 11],
    refriends: [12],
    enemies: [13, 14],
    childrenIds: [15],
    apprenticeIds: [16, 17],
    nativeFriendsKnown: true,
    nativeRelationshipsKnown: true,
    nativeEnemyListKnown: true,
    nativeOnChange: false,
    nativeImportedRecord: { ...sourceRow },
  };

  const projection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [],
    disciples: [person],
  });
  const expectedRow = {
    ...sourceRow,
    friends: [10, 11],
    refriends: [12],
    enemy: [13, 14],
    children: [15],
    apprentices: [16, 17],
    onchange: true,
  };

  assert.deepEqual([...projection.projectedLivePersonIds], [30]);
  assert.deepEqual(projection.archive.livepersons_n_value.records, [expectedRow]);
  assert.deepEqual(sourceRows, sourceRowsBefore, 'projection keeps the source archive immutable');

  const files = encodeNativeSaveDirectory(
    { tables: projection.archive, maps: {} },
    'ab12345678-90ab-cdef-1234-567890abcdef',
  );
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.livepersons_n_value.records, [expectedRow],
    'all five relation lists and the native onchange side effect survive the table codec');

  for (const sourceOnChange of [false, true, undefined]) {
    const deathSourceRow = { ...sourceRow };
    if (sourceOnChange === undefined) delete deathSourceRow.onchange;
    else deathSourceRow.onchange = sourceOnChange;
    const deathProjection = projectNativeDeadPersonArchive({
      livepersons_n_value: { records: [deathSourceRow] },
      deadpersons_n_value: { records: [] },
    }, {
      nativeDeadPersonIds: [30],
      disciples: [{ ...person, alive: false, nativeImportedRecord: { ...deathSourceRow } }],
      equipment: [],
    });
    assert.deepEqual(deathProjection.archive.deadpersons_n_value.records[0], {
      ...expectedRow,
      _live: false,
      onchange: true,
    }, `new death snapshots retain known relation changes and setter onchange (source onchange: ${sourceOnChange})`);
  }
});

test('native archive projects independently known child and apprentice lists when other relations are unknown', () => {
  const source = { id: 44, _live: true, apprentices: [5], children: [2], onchange: false };
  const archive = {
    livepersons_n_value: { format: 're-envelope', records: [source] },
    deadpersons_n_value: { format: 're-envelope', records: [] },
  };
  const person = {
    id: 44,
    alive: true,
    apprenticeIds: [5, 12],
    childrenIds: [2, 7],
    nativeApprenticesKnown: true,
    nativeChildrenKnown: true,
    nativeRelationshipsKnown: false,
    nativeOnChange: false,
    nativeImportedRecord: { ...source },
  };

  const projection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [],
    disciples: [person],
  });

  assert.deepEqual([...projection.projectedLivePersonIds], [44]);
  assert.deepEqual(projection.archive.livepersons_n_value.records, [{
    ...source,
    apprentices: [5, 12],
    children: [2, 7],
    onchange: true,
  }]);
  assert.deepEqual(source.apprentices, [5], 'the original archive row remains immutable');
  assert.deepEqual(source.children, [2], 'the original children row remains immutable');

  const files = encodeNativeSaveDirectory(
    { tables: projection.archive, maps: {} },
    'ab12345678-90ab-cdef-1234-567890abcdef',
  );
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.livepersons_n_value.records, [{
    ...source,
    apprentices: [5, 12],
    children: [2, 7],
    onchange: true,
  }], 'independently known child and apprentice edits survive the table codec');
});

test('native live-person archive projection copies known relationship IDs without inventing unknown relations', () => {
  const sourceRows = [
    { id: 40, _live: true, par0: 10, enemy0: 11, master: 1, father: 2, mother: 3, onchange: false },
    { id: 41, _live: true, par0: 12, enemy0: 13, master: 4, father: 5, mother: 6, onchange: false },
    { id: 42, _live: true, par0: 14, enemy0: 15, master: 7, father: 8, mother: 9, onchange: false },
    { id: 43, _live: true, onchange: false },
  ];
  const sourceRowsBefore = structuredClone(sourceRows);
  const archive = {
    livepersons_n_value: { format: 're-envelope', records: sourceRows },
    deadpersons_n_value: { format: 're-envelope', records: [] },
  };
  const projection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [],
    disciples: [
      {
        id: 40, alive: true, par0: 20, enemy0: 21, masterId: 10, fatherId: 11, motherId: 12,
        nativeMasterKnown: true, nativeRelationshipsKnown: true, nativeOnChange: true,
        nativeImportedRecord: { ...sourceRows[0] },
      },
      {
        id: 41, alive: true, par0: 22, enemy0: 23, masterId: 14, fatherId: 15, motherId: 16,
        nativeMasterKnown: true, nativeRelationshipsKnown: false, nativeOnChange: false,
        nativeImportedRecord: { ...sourceRows[1] },
      },
      {
        id: 42, alive: true, par0: -2, enemy0: -2, masterId: -2, fatherId: -2, motherId: -2,
        nativeMasterKnown: true, nativeRelationshipsKnown: true, nativeOnChange: false,
        nativeImportedRecord: { ...sourceRows[2] },
      },
      {
        id: 43, alive: true, masterId: 14, fatherId: 15, motherId: 16,
        nativeMasterKnown: false, nativeRelationshipsKnown: false, nativeOnChange: false,
        nativeImportedRecord: { ...sourceRows[3] },
      },
    ],
  });

  assert.deepEqual([...projection.projectedLivePersonIds], [40, 41]);
  assert.deepEqual(projection.archive.livepersons_n_value.records, [
    { ...sourceRows[0], par0: 20, enemy0: 21, master: 10, father: 11, mother: 12, onchange: true },
    { ...sourceRows[1], master: 14 },
    sourceRows[2],
    sourceRows[3],
  ], 'known relation scalars project while incomplete state and invalid IDs remain unchanged');
  assert.deepEqual(sourceRows, sourceRowsBefore, 'projection keeps the source archive immutable');

  const files = encodeNativeSaveDirectory(
    { tables: projection.archive, maps: {} },
    'ab12345678-90ab-cdef-1234-567890abcdef',
  );
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.livepersons_n_value.records, projection.archive.livepersons_n_value.records,
    'known master/father/mother IDs survive the native table codec round-trip');

  const deathProjection = projectNativeDeadPersonArchive({
    livepersons_n_value: { records: [{ ...sourceRows[0] }] },
    deadpersons_n_value: { records: [] },
  }, {
    nativeDeadPersonIds: [40],
    disciples: [{
      id: 40, alive: false, par0: 20, enemy0: 21, masterId: 10, fatherId: 11, motherId: 12,
      nativeMasterKnown: true, nativeRelationshipsKnown: true, nativeOnChange: true,
      nativeImportedRecord: { ...sourceRows[0] },
    }],
    equipment: [],
  });
  assert.deepEqual(deathProjection.archive.deadpersons_n_value.records[0], {
    ...sourceRows[0], _live: false, par0: 20, enemy0: 21, master: 10, father: 11, mother: 12, onchange: true,
  }, 'the same known relationship scalars survive in a newly appended death snapshot');
});

test('native archive projection writes known flags, book IDs, and writer progress for live and dead rows', () => {
  const liveSourceRow = {
    id: 30, _live: true, flags: [1], books: [7], onchange: false,
  };
  const deathSourceRow = {
    id: 31, _live: true, flags: [2], books: [8], _writenum: 359, onchange: false,
  };
  const sourceRows = [liveSourceRow, deathSourceRow];
  const sourceRowsBefore = structuredClone(sourceRows);
  const archive = {
    livepersons_n_value: { format: 're-envelope', records: sourceRows },
    deadpersons_n_value: { format: 're-envelope', records: [] },
  };
  const projection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [31],
    disciples: [
      {
        id: 30, alive: true, nativeFlags: [1, 4], nativeBookIds: [7], nativeBookWriteProgress: 1,
        nativeOnChange: false, nativeImportedRecord: { ...liveSourceRow },
      },
      {
        id: 31, alive: false, nativeFlags: [2], nativeBookIds: [8, 9], nativeBookWriteProgress: 0,
        nativeOnChange: false, nativeImportedRecord: { ...deathSourceRow },
      },
    ],
    equipment: [],
  });

  const expectedLive = {
    ...liveSourceRow,
    flags: [1, 4],
    _writenum: 1,
    onchange: true,
  };
  const expectedDead = {
    ...deathSourceRow,
    _live: false,
    books: [8, 9],
    _writenum: 0,
    onchange: true,
  };
  assert.deepEqual(projection.archive.livepersons_n_value.records, [expectedLive]);
  assert.deepEqual(projection.archive.deadpersons_n_value.records, [expectedDead]);
  assert.deepEqual(sourceRows, sourceRowsBefore, 'projection does not mutate source rows');

  const files = encodeNativeSaveDirectory(
    { tables: projection.archive, maps: {} },
    'ab12345678-90ab-cdef-1234-567890abcdef',
  );
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.livepersons_n_value.records, [expectedLive]);
  assert.deepEqual(roundTrip.tables.deadpersons_n_value.records, [expectedDead]);
});

test('native archive projection preserves signed Int32 writer progress across its full range', () => {
  const sourceRows = [
    { id: 40, _live: true, _writenum: 359, onchange: false },
    { id: 41, _live: true, _writenum: 0, onchange: false },
    { id: 42, _live: true, _writenum: 0, onchange: false },
    { id: 43, _live: true, _writenum: 0, onchange: false },
  ];
  const projection = projectNativeDeadPersonArchive({
    livepersons_n_value: { records: sourceRows },
    deadpersons_n_value: { records: [] },
  }, {
    nativeDeadPersonIds: [],
    disciples: [
      { id: 40, alive: true, nativeBookWriteProgress: 360, nativeOnChange: false, nativeImportedRecord: { ...sourceRows[0] } },
      { id: 41, alive: true, nativeBookWriteProgress: -1, nativeOnChange: false, nativeImportedRecord: { ...sourceRows[1] } },
      { id: 42, alive: true, nativeBookWriteProgress: -0x80000000, nativeOnChange: false, nativeImportedRecord: { ...sourceRows[2] } },
      { id: 43, alive: true, nativeBookWriteProgress: 0x7fffffff, nativeOnChange: false, nativeImportedRecord: { ...sourceRows[3] } },
    ],
    equipment: [],
  });
  assert.deepEqual(projection.archive.livepersons_n_value.records, [
    { ...sourceRows[0], _writenum: 360, onchange: true },
    { ...sourceRows[1], _writenum: -1, onchange: true },
    { ...sourceRows[2], _writenum: -0x80000000, onchange: true },
    { ...sourceRows[3], _writenum: 0x7fffffff, onchange: true },
  ]);
});

test('native flag changes set the live person dirty bit in archive projection', () => {
  const sourceRow = {
    id: 33, _live: true, flags: [1], books: [7], onchange: false,
  };
  const projection = projectNativeDeadPersonArchive({
    livepersons_n_value: { records: [sourceRow] },
    deadpersons_n_value: { records: [] },
  }, {
    nativeDeadPersonIds: [],
    disciples: [{
      id: 33,
      alive: true,
      nativeFlags: [1, 4],
      nativeBookIds: [7],
      nativeBookWriteProgress: 0,
      nativeOnChange: false,
      nativeImportedRecord: { ...sourceRow },
    }],
    equipment: [],
  });

  assert.deepEqual(projection.archive.livepersons_n_value.records, [{
    ...sourceRow,
    flags: [1, 4],
    onchange: true,
  }]);
});

test('native flag removal alone does not infer the addflag dirty-bit side effect', () => {
  const sourceRow = {
    id: 34, _live: true, flags: [1, 4], books: [7], onchange: false,
  };
  const projection = projectNativeDeadPersonArchive({
    livepersons_n_value: { records: [sourceRow] },
    deadpersons_n_value: { records: [] },
  }, {
    nativeDeadPersonIds: [],
    disciples: [{
      id: 34,
      alive: true,
      nativeFlags: [1],
      nativeBookIds: [7],
      nativeBookWriteProgress: 0,
      nativeOnChange: false,
      nativeImportedRecord: { ...sourceRow },
    }],
    equipment: [],
  });

  assert.deepEqual(projection.archive.livepersons_n_value.records, [{
    ...sourceRow,
    flags: [1],
  }]);
});

test('native live-state changes set the live-person dirty bit in archive projection', () => {
  const sourceRow = {
    id: 35, _live: false, flags: [1], books: [7], onchange: false,
  };
  const projection = projectNativeDeadPersonArchive({
    livepersons_n_value: { records: [sourceRow] },
    deadpersons_n_value: { records: [] },
  }, {
    nativeDeadPersonIds: [],
    disciples: [{
      id: 35,
      alive: true,
      nativeFlags: [1],
      nativeBookIds: [7],
      nativeBookWriteProgress: 0,
      nativeOnChange: false,
      nativeImportedRecord: { ...sourceRow },
    }],
    equipment: [],
  });

  assert.deepEqual(projection.archive.livepersons_n_value.records, [{
    ...sourceRow,
    _live: true,
    onchange: true,
  }]);
});

test('native dan, legacy, partner0, and tag setters project exact known fields and dirty additions', () => {
  const sourceRows = [
    { id: 36, _live: true, _dan: 3, onchange: false },
    { id: 37, _live: true, _legacy: 2, onchange: false },
    { id: 38, _live: true, _partner0: 5, onchange: false },
    { id: 39, _live: true, tags: [1], onchange: false },
    { id: 40, _live: true, tags: [1, 2], onchange: false },
    { id: 41, _live: true, _legacy: 2, onchange: false },
    { id: 42, _live: true, _partner0: 5, onchange: false },
  ];
  const projection = projectNativeDeadPersonArchive({
    livepersons_n_value: { records: sourceRows },
    deadpersons_n_value: { records: [] },
  }, {
    nativeDeadPersonIds: [],
    disciples: [
      { id: 36, alive: true, dan: 9 },
      { id: 37, alive: true, nativeLegacyId: 8, nativeLegacyIdKnown: true },
      { id: 38, alive: true, partner0: 8, nativePartner0Known: true },
      { id: 39, alive: true, tags: [1, 2] },
      { id: 40, alive: true, tags: [1] },
      { id: 41, alive: true, nativeLegacyId: 8, nativeLegacyIdKnown: false },
      { id: 42, alive: true, partner0: 8, nativePartner0Known: false },
    ].map((person, index) => ({
      ...person,
      nativeOnChange: false,
      nativeImportedRecord: { ...sourceRows[index] },
    })),
    equipment: [],
  });

  assert.deepEqual(projection.archive.livepersons_n_value.records, [
    { ...sourceRows[0], _dan: 9, onchange: true },
    { ...sourceRows[1], _legacy: 8, onchange: true },
    { ...sourceRows[2], _partner0: 8, onchange: true },
    { ...sourceRows[3], tags: [1, 2], onchange: true },
    { ...sourceRows[4], tags: [1] },
    sourceRows[5],
    sourceRows[6],
  ]);
  assert.deepEqual(sourceRows, [
    { id: 36, _live: true, _dan: 3, onchange: false },
    { id: 37, _live: true, _legacy: 2, onchange: false },
    { id: 38, _live: true, _partner0: 5, onchange: false },
    { id: 39, _live: true, tags: [1], onchange: false },
    { id: 40, _live: true, tags: [1, 2], onchange: false },
    { id: 41, _live: true, _legacy: 2, onchange: false },
    { id: 42, _live: true, _partner0: 5, onchange: false },
  ], 'the imported native rows remain unchanged');
});

test('native person scalar setters and cday caches mark changed live rows dirty', () => {
  const sourceRow = {
    id: 43, _live: true, onchange: false,
    _linggen: 1, _lg_work: Array(8).fill(0), _exp: 1, _lvupsrate: 1,
    _level_l: 1, _level_s: 0, _atk: 10, _feel: 0, _fu: 0, _pet: 0, _job: 0,
    _age: 15, _agecount: 0, _agedrug: 0, _eventtime: 0,
    _guest: false, _leave: false, _fly: false,
  };
  const projection = projectNativeDeadPersonArchive({
    livepersons_n_value: { records: [sourceRow] },
    deadpersons_n_value: { records: [] },
  }, {
    nativeDeadPersonIds: [],
    disciples: [{
      id: 43, alive: true, nativeOnChange: false,
      linggenId: 2, nativeLinggenWork: [1, 0, 0, 0, 0, 0, 0, 0],
      exp: 1.25, nativeLvupsrate: 1.5, nativeLevelL: 2, nativeLevelS: 1,
      attack: 20, feel: 1, fu: 1, nativePetId: 4, nativeJob: 2,
      age: 16, agecount: 1, agedrug: 1, eventTime: 1,
      guest: true, leave: true, fly: true,
      nativeImportedRecord: { ...sourceRow },
    }],
    equipment: [],
  });

  assert.deepEqual(projection.archive.livepersons_n_value.records, [{
    ...sourceRow,
    onchange: true,
    _linggen: 2,
    _lg_work: [1, 0, 0, 0, 0, 0, 0, 0],
    _exp: 1.25,
    _lvupsrate: 1.5,
    _level_l: 2,
    _level_s: 1,
    _atk: 20,
    _feel: 1,
    _fu: 1,
    _pet: 4,
    _job: 2,
    _age: 16,
    _agecount: 1,
    _agedrug: 1,
    _eventtime: 1,
    _guest: true,
    _leave: true,
    _fly: true,
  }]);
  assert.equal(sourceRow.onchange, false, 'projection does not mutate the imported row');
});

test('native archive projection leaves malformed flag and book lists untouched', () => {
  const sourceRow = {
    id: 32, _live: true, flags: [1, 0x80000000], books: [7, -1], _writenum: 0, onchange: false,
  };
  const before = structuredClone(sourceRow);
  const projection = projectNativeDeadPersonArchive({
    livepersons_n_value: { format: 're-envelope', records: [sourceRow] },
    deadpersons_n_value: { format: 're-envelope', records: [] },
  }, {
    nativeDeadPersonIds: [],
    disciples: [{
      id: 32, alive: true, nativeFlags: [4], nativeBookIds: [8], nativeBookWriteProgress: 1,
      nativeOnChange: false, nativeImportedRecord: { ...sourceRow },
    }],
    equipment: [],
  });

  assert.deepEqual(projection.archive.livepersons_n_value.records, [{
    ...sourceRow,
    _writenum: 1,
    onchange: true,
  }], 'invalid raw lists are not overwritten by local arrays without complete source proof');
  assert.deepEqual(sourceRow, before, 'projection keeps malformed source rows immutable');
});

test('native live-person archive projection preserves unknown or invalid relation lists', () => {
  const unknownSourceRow = {
    id: 31,
    _live: true,
    friends: [1],
    refriends: [2],
    enemy: [3],
    children: [4],
    apprentices: [5],
    onchange: false,
  };
  const invalidLocalSourceRow = {
    id: 32,
    _live: true,
    friends: [6],
    refriends: [7],
    enemy: [8],
    children: [9],
    apprentices: [10],
    onchange: false,
  };
  const sourceRows = [unknownSourceRow, invalidLocalSourceRow];
  const sourceRowsBefore = structuredClone(sourceRows);
  const archive = {
    livepersons_n_value: { format: 're-envelope', records: sourceRows },
    deadpersons_n_value: { format: 're-envelope', records: [] },
  };
  const projection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [],
    disciples: [
      {
        id: 31,
        alive: true,
        friends: [11],
        refriends: [12],
        enemies: [13],
        childrenIds: [14],
        apprenticeIds: [15],
        nativeFriendsKnown: false,
        nativeRelationshipsKnown: false,
        nativeEnemyListKnown: false,
        nativeOnChange: false,
        nativeImportedRecord: { ...unknownSourceRow },
      },
      {
        id: 32,
        alive: true,
        friends: [16, -1],
        refriends: [7],
        enemies: [8],
        childrenIds: [9],
        apprenticeIds: [10],
        nativeFriendsKnown: true,
        nativeRelationshipsKnown: true,
        nativeEnemyListKnown: true,
        nativeOnChange: false,
        nativeImportedRecord: { ...invalidLocalSourceRow },
      },
    ],
  });

  assert.deepEqual([...projection.projectedLivePersonIds], [],
    'unknown source completeness and invalid local IDs must not create a projected row');
  assert.deepEqual(projection.archive.livepersons_n_value.records, sourceRows);
  assert.deepEqual(sourceRows, sourceRowsBefore,
    'unknown and invalid inputs leave the source archive untouched');
});

test('native archive exports partial sparse-repair rows for live and queued dead persons', () => {
  const sourceRow = { id: 0, _live: true, _level_l: 1, _level_s: 0, _linggen: 6, _job: 1, _sex: 3 };
  const archive = {
    livepersons_n_value: {
      format: 're-envelope',
      records: [sourceRow],
      recordEncodings: ['json-string'],
    },
    deadpersons_n_value: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const person = {
    id: 2,
    alive: true,
    nativeLiveKnown: true,
    nativeOnChange: true,
    nativeSexKnown: true,
    sexCode: 3,
    nativeLevelKnown: true,
    nativeLevelL: 0,
    nativeLevelS: 0,
    nativeLinggenDataKnown: true,
    linggenId: 4,
    nativeTagsKnown: true,
    tags: [2],
    nativeLinggenFlags: [false, true, false, false, false, false, false, false],
    nativeNameParts: { namel: '玄', namef: '石' },
    nativeJob: 0,
    attack: 0,
    maxAttack: 0,
    exp: 0,
    feel: 0,
    age: 0,
    agecount: 36,
    agedrug: 0,
    dan: 0,
    eventTime: 0,
    eventNum: -1,
    nativeFamiKnown: true,
    fami: 0,
    par0: -1,
    nativePar0Known: true,
    enemy0: -1,
    nativeEnemy0Known: true,
    masterId: -1,
    fatherId: -1,
    motherId: -1,
    nativeMasterKnown: true,
    nativeFatherKnown: true,
    nativeMotherKnown: true,
    nativeConstructorListsKnown: true,
    childrenIds: [],
    apprenticeIds: [],
    friends: [],
    refriends: [],
    enemies: [],
    nativeFlags: [],
    nativeFaceKey: [],
    nativeFaceValue: [],
    nativePersonFaceListsKnown: true,
    effects: [Array.from({ length: 11 }, (_, index) => index / 10), Array(11).fill(0), Array(11).fill(0)],
    nativeSparseRepairEffect0Known: true,
    nativeSparseRepairEffectTailKnown: true,
    nativeType1: 0,
    nativeOnStar: false,
    nativeDojob1: false,
    guest: false,
    leave: false,
    onevent: false,
    isPet: false,
    fly: false,
    nomoney: false,
    nativePetId: -1,
    nativePetIdKnown: true,
    nativeBorn: true,
    nativeLvupTime: 0,
    nativeExpSpeed: 0,
    nativeExpSpeedProjectionKnown: true,
    nativeLvupdrate: 0,
    nativeLvupdrateKnown: true,
    nativeLvupsrate: 100,
    nativeLvupsrateKnown: true,
    nativeLegacyId: -1,
    nativeLegacyIdKnown: true,
    partnerId: -1,
    nativePartnerKnown: true,
    partner0: -1,
    nativePartner0Known: true,
    fu: 0,
    nativeFuKnown: true,
    nativeWork: Array(8).fill(0),
    nativeWorkProjectionStatus: 'constructor-default',
    nativeLinggenWork: Array(8).fill(0),
    nativeBookIds: [],
    nativeBookWriteProgress: 0,
    nativeHistoryContainersKnown: true,
    nativeHistoryEvents: [],
    equipmentIds: Array(5).fill(null),
    nativeEquipmentSlotsKnown: Array(5).fill(true),
    nativeCreationCoverage: 'partial-root-loadgame-creatperson-repair',
  };

  const deadPerson = { ...person, id: 3, alive: false };
  const projection = projectNativeDeadPersonArchive(archive, { nativeDeadPersonIds: [3], disciples: [
    { id: 0, alive: true, nativeImportedRecord: sourceRow }, person, deadPerson,
  ] });

  assert.deepEqual([...projection.projectedPartialLivePersonIds], [2]);
  assert.deepEqual([...projection.projectedLivePersonIds], []);
  assert.deepEqual([...projection.skippedLivePersonIds], []);
  assert.deepEqual(projection.archive.livepersons_n_value.records, [sourceRow, {
    id: 2, namel: '玄', namef: '石', _live: true, onchange: true,
    _sex: 3, _level_l: 0, _level_s: 0, _linggen: 4, _job: 0, _atk: 0, atkmax: 0,
    _exp: 0, _feel: 0, _age: 0, _agecount: 36, _agedrug: 0, _dan: 0,
    _eventtime: 0, eventnum: -1, _fami: 0, par0: -1, enemy0: -1, master: -1, father: -1, mother: -1,
    children: [], apprentices: [], friends: [], refriends: [], enemy: [],
    _effect0: Array.from({ length: 11 }, (_, index) => Math.fround(index / 10)),
    _effect1: Array(11).fill(0), _effect2: Array(11).fill(0),
    flags: [],
    facekey: [], facevalue: [],
    equip: Array(5).fill(-1),
    _history: [],
    type1: 0, _onstar: false,
    dojob1: false, _guest: false, _leave: false, onevent: false, ispet: false,
    _fly: false, nomoney: false, _pet: -1, _legacy: -1, _expspeed: 0, _lvupdrate: 0, _lvupsrate: 100, lvuptime: 0,
    partner: -1, _partner0: -1, _fu: 0, born: true, _writenum: 0,
    _work: Array(8).fill(0), _lg_work: Array(8).fill(0), books: [],
    lgs: [false, true, false, false, false, false, false, false], tags: [2],
  }]);
  assert.deepEqual(Object.keys(projection.archive.livepersons_n_value.records[1]), [
    'onchange', 'namel', 'namef', 'id', 'facekey', 'facevalue', 'enemy0', '_history',
    'type1', 'par0', '_live', '_sex', '_fly', 'nomoney', '_onstar', '_age', '_agedrug', '_agecount',
    'ispet', '_fu', '_linggen', 'lgs', '_job', '_fami', 'master', 'father', 'mother', 'partner',
    'children', 'apprentices', 'books', 'tags', 'equip', '_legacy', '_exp', '_level_l', '_pet',
    'flags', '_level_s', '_atk', '_writenum', '_effect0', '_effect1', '_effect2', '_lvupsrate',
    '_lvupdrate', '_expspeed', 'atkmax', '_work', '_lg_work', '_dan', 'born', 'dojob1', '_leave',
    '_feel', 'onevent', 'friends', 'refriends', 'enemy', '_guest', '_eventtime', 'eventnum',
    '_partner0', 'lvuptime',
  ], 'partial candidate fields use the observed native person-row order');
  assert.equal(Object.hasOwn(projection.archive.livepersons_n_value.records[1], 'history'), false,
    'runtime person.history is not serialized in the observed native person-row schema');
  assert.deepEqual(projection.archive.livepersons_n_value.recordEncodings, ['json-string', 'json-string']);
  assert.deepEqual(archive.livepersons_n_value.records, [sourceRow], 'projection keeps source rows immutable');
  assert.deepEqual([...projection.projectedIds], [3]);
  assert.deepEqual(projection.archive.deadpersons_n_value.records, [{
    ...projection.archive.livepersons_n_value.records[1], id: 3, _live: false,
  }], 'a constructor-proven sparse-repair person can produce its queued death snapshot');
  assert.deepEqual(projection.archive.deadpersons_n_value.recordEncodings, ['json-string']);

  const unprovenDeadPerson = {
    ...deadPerson, id: 4, nativeCreationCoverage: 'partial-adday-fallback-guest-route',
  };
  const unresolvedDeath = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [4], disciples: [unprovenDeadPerson],
  });
  assert.deepEqual([...unresolvedDeath.skippedIds], [4],
    'other partially modeled creator routes remain skipped without a native source row');

  const candidateFiles = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} },
    'ab12345678-90ab-cdef-1234-567890abcdef');
  const candidateRoundTrip = decodeNativeSaveDirectory(candidateFiles,
    'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrippedCandidate = candidateRoundTrip.tables.livepersons_n_value.records.find(({ id }) => id === 2);
  assert.deepEqual(Object.keys(roundTrippedCandidate), Object.keys(projection.archive.livepersons_n_value.records[1]),
    'the local native-directory codec preserves candidate field order');
  assert.deepEqual(candidateRoundTrip.tables.deadpersons_n_value.records[0],
    projection.archive.deadpersons_n_value.records[0],
    'the codec preserves the sparse queued death snapshot and its mapped native fields');
  assert.deepEqual(roundTrippedCandidate.equip, Array(5).fill(-1),
    'constructor-empty equipment IDs survive the local native-directory codec round-trip');
  assert.deepEqual(roundTrippedCandidate.facekey, []);
  assert.deepEqual(roundTrippedCandidate.facevalue, []);
  assert.equal(Object.hasOwn(roundTrippedCandidate, 'history'), false,
    'the native table candidate omits runtime person.history');
  assert.deepEqual(roundTrippedCandidate._history, [],
    'the constructor-empty history cache survives the local codec round-trip');

  const unknownLists = { ...person, nativeConstructorListsKnown: false };
  const unknownListProjection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [], disciples: [{ id: 0, alive: true, nativeImportedRecord: sourceRow }, unknownLists],
  });
  const unknownListCandidate = unknownListProjection.archive.livepersons_n_value.records.find(({ id }) => id === 2);
  for (const field of ['children', 'apprentices', 'friends', 'refriends', 'enemy']) {
    assert.equal(Object.hasOwn(unknownListCandidate, field), false,
      `${field} stays omitted when constructor-list certainty is unknown`);
  }

  const unknownFlags = { ...person };
  delete unknownFlags.nativeFlags;
  const unknownFlagsProjection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [], disciples: [{ id: 0, alive: true, nativeImportedRecord: sourceRow }, unknownFlags],
  });
  const unknownFlagsCandidate = unknownFlagsProjection.archive.livepersons_n_value.records.find(({ id }) => id === 2);
  assert.equal(Object.hasOwn(unknownFlagsCandidate, 'flags'), false,
    'flags stay omitted when constructor-list provenance is absent');

  const unknownFaceLists = { ...person, nativePersonFaceListsKnown: false };
  const unknownFaceListProjection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [], disciples: [{ id: 0, alive: true, nativeImportedRecord: sourceRow }, unknownFaceLists],
  });
  const unknownFaceListCandidate = unknownFaceListProjection.archive.livepersons_n_value.records
    .find(({ id }) => id === 2);
  assert.equal(Object.hasOwn(unknownFaceListCandidate, 'facekey'), false);
  assert.equal(Object.hasOwn(unknownFaceListCandidate, 'facevalue'), false);

  const unknownEquipment = { ...person, nativeEquipmentSlotsKnown: [false, true, true, true, true] };
  const unknownEquipmentProjection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [], disciples: [{ id: 0, alive: true, nativeImportedRecord: sourceRow }, unknownEquipment],
  });
  const unknownEquipmentCandidate = unknownEquipmentProjection.archive.livepersons_n_value.records
    .find(({ id }) => id === 2);
  assert.equal(Object.hasOwn(unknownEquipmentCandidate, 'equip'), false,
    'constructor equipment IDs stay omitted when any local slot is unknown');

  const occupiedEquipment = { ...person, equipmentIds: [9, null, null, null, null] };
  const occupiedEquipmentProjection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [], disciples: [{ id: 0, alive: true, nativeImportedRecord: sourceRow }, occupiedEquipment],
  });
  const occupiedEquipmentCandidate = occupiedEquipmentProjection.archive.livepersons_n_value.records
    .find(({ id }) => id === 2);
  assert.equal(Object.hasOwn(occupiedEquipmentCandidate, 'equip'), false,
    'constructor-empty equipment IDs are not emitted after a local slot is occupied');

  const personWithRecordedHistory = { ...person, nativeHistoryEvents: [{ eventId: 55 }] };
  const historyProjection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [], disciples: [{ id: 0, alive: true, nativeImportedRecord: sourceRow }, personWithRecordedHistory],
  });
  const personWithRecordedHistoryCandidate = historyProjection.archive.livepersons_n_value.records
    .find(({ id }) => id === 2);
  assert.equal(Object.hasOwn(personWithRecordedHistoryCandidate, 'history'), false,
    'constructor-empty history is not projected after a personal event has been recorded');
  assert.deepEqual(personWithRecordedHistoryCandidate._history, [],
    'personal events are stored in runtime history/persons_log and do not populate the constructor-empty cache');

  const unknownHistoryContainers = { ...person, nativeHistoryContainersKnown: false };
  const unknownHistoryProjection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [], disciples: [{ id: 0, alive: true, nativeImportedRecord: sourceRow }, unknownHistoryContainers],
  });
  const unknownHistoryCandidate = unknownHistoryProjection.archive.livepersons_n_value.records
    .find(({ id }) => id === 2);
  assert.equal(Object.hasOwn(unknownHistoryCandidate, 'history'), false,
    'history stays omitted when constructor-list provenance is unknown');
  assert.equal(Object.hasOwn(unknownHistoryCandidate, '_history'), false,
    'history cache stays omitted when constructor-list provenance is unknown');

  const unknownEffects = { ...person };
  delete unknownEffects.nativeSparseRepairEffect0Known;
  delete unknownEffects.nativeSparseRepairEffectTailKnown;
  const unknownEffectsProjection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [], disciples: [{ id: 0, alive: true, nativeImportedRecord: sourceRow }, unknownEffects],
  });
  const unknownEffectsCandidate = unknownEffectsProjection.archive.livepersons_n_value.records.find(({ id }) => id === 2);
  for (const field of ['_effect0', '_effect1', '_effect2']) {
    assert.equal(Object.hasOwn(unknownEffectsCandidate, field), false,
      `${field} stays omitted when effect-vector provenance is unknown`);
  }

  const oneUnknownList = { ...person, nativeChildrenKnown: false };
  const oneUnknownListProjection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [], disciples: [{ id: 0, alive: true, nativeImportedRecord: sourceRow }, oneUnknownList],
  });
  const oneUnknownListCandidate = oneUnknownListProjection.archive.livepersons_n_value.records.find(({ id }) => id === 2);
  assert.equal(Object.hasOwn(oneUnknownListCandidate, 'children'), false,
    'an explicitly unknown children list remains omitted');
  assert.deepEqual(oneUnknownListCandidate.friends, [],
    'other constructor-known lists remain independently projectable');

  const oneUnknownScalar = { ...person, nativePar0Known: false };
  const oneUnknownScalarProjection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [], disciples: [{ id: 0, alive: true, nativeImportedRecord: sourceRow }, oneUnknownScalar],
  });
  const oneUnknownScalarCandidate = oneUnknownScalarProjection.archive.livepersons_n_value.records.find(({ id }) => id === 2);
  assert.equal(Object.hasOwn(oneUnknownScalarCandidate, 'par0'), false,
    'an explicitly unknown par0 stays omitted');
  assert.equal(oneUnknownScalarCandidate.enemy0, -1,
    'the constructor-known enemy0 sentinel remains independently projectable');

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.livepersons_n_value.records[1], projection.archive.livepersons_n_value.records[1]);
  assert.equal(roundTrip.tables.livepersons_n_value.recordEncodings[1], 'json-string');

  const afterPartialCday = {
    ...person,
    nativeWorkProjectionStatus: 'partial-cday-refresh',
    nativeExpSpeedProjectionKnown: false,
    nativeLvupdrateKnown: false,
    nativeLvupsrateKnown: false,
  };
  const uncertainProjection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [],
    disciples: [{ id: 0, alive: true, nativeImportedRecord: sourceRow }, afterPartialCday],
  });
  const uncertainCandidate = uncertainProjection.archive.livepersons_n_value.records[1];
  assert.equal(Object.hasOwn(uncertainCandidate, '_work'), false);
  assert.equal(Object.hasOwn(uncertainCandidate, '_lg_work'), false);
  assert.equal(Object.hasOwn(uncertainCandidate, '_expspeed'), false);
  assert.equal(Object.hasOwn(uncertainCandidate, '_lvupdrate'), false,
    'a later estimated cday death-rate cache is not serialized as a known constructor value');
  assert.equal(Object.hasOwn(uncertainCandidate, '_lvupsrate'), false,
    'a later estimated cday success-rate cache is not serialized as a known constructor value');
});

test('death projection keeps native table record encodings aligned for a directory serializer round-trip', () => {
  const sourceRow = {
    id: 20, _live: true, _lvupsrate: 22.5, lvuptime: 23, _atk: 40, _job: 0, _age: 16, _agecount: 2, _agedrug: 0,
    _eventtime: 1, eventnum: 69, _guest: true, _leave: true, onevent: true,
    equip: [-1, -1, -1, -1, -1],
  };
  const source = decodeNativeSaveDirectory({
    'livepersons_n_value.sa': JSON.stringify({ re: [JSON.stringify(sourceRow)] }),
    'deadpersons_n_value.sa': '',
  }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const projection = projectNativeDeadPersonArchive(source.tables, {
    nativeDeadPersonIds: [20],
    disciples: [{
      id: 20, alive: false, nativeLvupsrate: 100, nativeLvupTime: 0, attack: 0, nativeJob: 0, age: 17, agecount: 1, agedrug: 1,
      eventTime: 0, eventNum: 0, guest: false, leave: false, onevent: false,
      nativeImportedRecord: sourceRow,
    }],
    equipment: [],
  });

  assert.deepEqual(projection.archive.livepersons_n_value.recordEncodings, []);
  assert.deepEqual(projection.archive.deadpersons_n_value.recordEncodings, ['json-string']);
  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.deadpersons_n_value.records, [
    {
      ...sourceRow, _live: false, onchange: true, _lvupsrate: 100, lvuptime: 0, _atk: 0, _job: 0,
      _age: 17, _agecount: 1, _agedrug: 1, _eventtime: 0, eventnum: 0,
      _guest: false, _leave: false, onevent: false,
    },
  ]);
  assert.deepEqual(roundTrip.tables.deadpersons_n_value.recordEncodings, ['json-string']);
});

test('local death projection removes dead IDs from the live roster and appends snapshots without changing the source archive', () => {
  const olderDeadSnapshot = { id: 4, namel: '青', namef: '山', _live: false, _age: 44, eventnum: 2 };
  const latestDeadSnapshot = { id: 4, namel: '青', namef: '山', _live: false, _age: 48, eventnum: 8 };
  const archive = {
    livepersons_n_value: { records: [
      { id: 4, namel: '青', namef: '山', _live: true },
      { id: 5, namel: '白', namef: '石', _live: true },
    ] },
    deadpersons_n_value: { records: [olderDeadSnapshot, latestDeadSnapshot] },
    equips0_n_value: { records: [
      { id: 31, _owner: 4, sourceRevision: 'old-duplicate' },
      { id: 31, _owner: 4, sourceRevision: 'effective-row' },
      { id: 32, _owner: 5 },
    ] },
    equips1_n_value: { records: [{ id: 41, _owner: 6, sourceRevision: 'transferred' }] },
  };
  const originalLiveRecords = archive.livepersons_n_value.records;
  const originalDeadRecords = archive.deadpersons_n_value.records;
  const originalEquipmentRows = archive.equips0_n_value.records;
  const game = {
    nativeDeadPersonIds: [4, 6, 6, 7],
    disciples: [
      { id: 4, alive: false, nativeOnChange: true, attack: 0, nativeJob: 0,
        equipmentIds: Array(5).fill(null), nativeEquipmentSlotsKnown: Array(5).fill(true),
        nativeImportedRecord: { id: 4, namel: '青', namef: '山', _live: true, _age: 49, equip: [31, -1, -1, -1, -1], customNativeField: [3, 9] } },
      { id: 6, alive: false, attack: 17, nativeJob: 3,
        equipmentIds: Array(5).fill(null), nativeEquipmentSlotsKnown: Array(5).fill(true),
        nativeImportedRecord: { id: 6, namel: '玄', namef: '月', _live: true, _age: 33, equip: [-1, 41, -1, -1, -1] } },
      { id: 7, alive: false },
    ],
    equipment: [
      { id: 101, categoryId: 0, nativeId: 31, nativeOwner: -1 },
      { id: 102, categoryId: 1, nativeId: 41, nativeOwner: 8 },
    ],
  };

  const projection = projectNativeDeadPersonArchive(archive, game);

  assert.deepEqual([...projection.projectedIds], [4, 6]);
  assert.deepEqual([...projection.skippedIds], [7]);
  assert.deepEqual([...projection.projectedEquipmentSlotIds], [4, 6]);
  assert.deepEqual([...projection.projectedEquipmentOwnerKeys], ['0:31', '1:41']);
  assert.deepEqual(projection.archive.livepersons_n_value.records.map(({ id }) => id), [5]);
  assert.equal(projection.archive.deadpersons_n_value.records.length, 4,
    'old archival rows remain and each unique queued ID appends one new snapshot');
  assert.equal(projection.archive.deadpersons_n_value.records[0], olderDeadSnapshot);
  assert.equal(projection.archive.deadpersons_n_value.records[1], latestDeadSnapshot);
  assert.deepEqual(projection.archive.deadpersons_n_value.records[2], {
    id: 4, namel: '青', namef: '山', _live: false, _age: 49, equip: [-1, -1, -1, -1, -1], customNativeField: [3, 9],
    onchange: true, _atk: 0, _job: 0,
  });
  assert.deepEqual(projection.archive.deadpersons_n_value.records[3], {
    id: 6, namel: '玄', namef: '月', _live: false, _age: 33, equip: [-1, -1, -1, -1, -1], onchange: true, _atk: 17, _job: 3,
  });
  assert.deepEqual(projection.archive.equips0_n_value.records, [
    { id: 31, _owner: 4, sourceRevision: 'old-duplicate' },
    { id: 31, _owner: -1, sourceRevision: 'effective-row' },
    { id: 32, _owner: 5 },
  ], 'only the last-write-wins native gear row receives the owner update');
  assert.deepEqual(projection.archive.equips1_n_value.records, [
    { id: 41, _owner: 8, sourceRevision: 'transferred' },
  ]);
  assert.equal(archive.livepersons_n_value.records, originalLiveRecords);
  assert.equal(archive.deadpersons_n_value.records, originalDeadRecords);
  assert.equal(archive.equips0_n_value.records, originalEquipmentRows);
  assert.equal(originalLiveRecords.length, 2);
  assert.equal(originalDeadRecords.length, 2);
  assert.equal(originalEquipmentRows[1]._owner, 4, 'source equipment rows remain unchanged');
});

test('native archive appends a fresh death snapshot when the same person dies in a later save cycle', () => {
  const sourceRow = {
    id: 44, namel: '玄', namef: '月', _live: true, _age: 31, equip: [-1, -1, -1, -1, -1],
  };
  const initialArchive = {
    livepersons_n_value: {
      format: 're-envelope', records: [{ ...sourceRow }], recordEncodings: ['json-string'],
    },
    deadpersons_n_value: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const person = {
    id: 44,
    alive: false,
    age: 31,
    nativeImportedRecord: { ...sourceRow },
  };

  const firstDeath = projectNativeDeadPersonArchive(initialArchive, {
    nativeDeadPersonIds: [44],
    disciples: [person],
    equipment: [],
  });
  assert.equal(firstDeath.archive.deadpersons_n_value.records.length, 1);
  assert.deepEqual(firstDeath.archive.livepersons_n_value.records, []);

  // A successful qsavegame flush advances the archive baseline and clears the
  // transient queue. The person is later revived, saved live, and dies again.
  const revivedArchive = structuredClone(firstDeath.archive);
  revivedArchive.livepersons_n_value.records.push({ ...sourceRow, _live: true });
  revivedArchive.livepersons_n_value.recordEncodings.push('json-string');
  const laterDeath = projectNativeDeadPersonArchive(revivedArchive, {
    nativeDeadPersonIds: [44],
    disciples: [{ ...person, age: 35 }],
    equipment: [],
  });

  assert.equal(laterDeath.archive.deadpersons_n_value.records.length, 2,
    'a prior flushed snapshot remains and one new snapshot is appended for the later queue');
  assert.deepEqual(laterDeath.archive.deadpersons_n_value.records.map(({ id, _age }) => [id, _age]), [
    [44, 31], [44, 35],
  ]);
  assert.deepEqual(laterDeath.archive.deadpersons_n_value.recordEncodings, ['json-string', 'json-string'],
    'each append keeps the native JSON-string encoding aligned with its snapshot');
  const files = encodeNativeSaveDirectory(
    { tables: laterDeath.archive, maps: {} },
    'ab12345678-90ab-cdef-1234-567890abcdef',
  );
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.deadpersons_n_value.records, laterDeath.archive.deadpersons_n_value.records,
    'both death snapshots survive a native directory codec round-trip');
  assert.deepEqual(firstDeath.archive.deadpersons_n_value.records.map(({ _age }) => _age), [31],
    'the second cycle does not rewrite the previously flushed snapshot');
  assert.deepEqual(initialArchive.deadpersons_n_value.records, [],
    'both projection cycles leave the original imported archive unchanged');
});

test('a revived person still queued for death keeps its live row and pending death snapshot', () => {
  const sourceLiveRow = { id: 12, _live: false, onchange: false, _age: 31 };
  const archive = {
    livepersons_n_value: { records: [sourceLiveRow] },
    deadpersons_n_value: { records: [] },
  };
  const person = {
    id: 12,
    alive: true,
    nativeOnChange: true,
    nativeImportedRecord: { id: 12, _live: false, onchange: false, _age: 31 },
  };

  const projection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [12],
    disciples: [person],
  });

  assert.deepEqual(projection.archive.livepersons_n_value.records, [
    { id: 12, _live: true, onchange: true, _age: 31 },
  ], 'set_live(true) projects the living state even while the independent death queue is pending');
  assert.deepEqual(projection.archive.deadpersons_n_value.records, [
    { id: 12, _live: true, onchange: true, _age: 31 },
  ]);
  assert.equal(sourceLiveRow._live, false, 'projection keeps the imported live row immutable');
});

test('repeated equipment projection preserves onchange after the local snapshot stays false', () => {
  const archive = {
    livepersons_n_value: { records: [
      { id: 20, _live: true, onchange: false, equip: [-1, -1, -1, -1, -1] },
      { id: 21, _live: true, onchange: false },
      { id: 22, _live: true },
    ] },
    equips0_n_value: { records: [{ id: 51, _owner: 20 }] },
  };
  const staleLocalPerson = {
    id: 20,
    alive: true,
    nativeOnChange: false,
    nativeImportedRecord: { id: 20, _live: true, onchange: false, equip: [-1, -1, -1, -1, -1] },
    equipmentIds: [501, null, null, null, null],
    nativeEquipmentSlotsKnown: [true, true, true, true, true],
  };
  const game = {
    disciples: [
      staleLocalPerson,
      { id: 21, alive: true, nativeOnChange: false, nativeImportedRecord: { id: 21, _live: true, onchange: false } },
      { id: 22, alive: true, nativeOnChange: false, nativeImportedRecord: { id: 22, _live: true } },
    ],
    equipment: [{ id: 501, categoryId: 0, nativeId: 51, nativeOwner: 20 }],
  };

  const first = projectNativeDeadPersonArchive(archive, game);
  assert.deepEqual(first.archive.livepersons_n_value.records[0], {
    id: 20, _live: true, onchange: true, equip: [51, -1, -1, -1, -1],
  }, 'the first equipment setter marks the native row dirty');

  const second = projectNativeDeadPersonArchive(first.archive, game);
  assert.equal(second.archive.livepersons_n_value.records[0].onchange, true,
    'the next projection does not clear the imported dirty bit from a stale local false');
  assert.equal(second.archive.livepersons_n_value.records[1].onchange, false,
    'an unchanged false control remains false');
  assert.equal(Object.hasOwn(second.archive.livepersons_n_value.records[2], 'onchange'), false,
    'a missing source dirty bit is not fabricated');
});

test('a queued set-live transition preserves equipment when deadfly did not clear the local slots', () => {
  const sourceRow = { id: 18, _live: true, onchange: false, equip: [51, -1, -1, -1, -1] };
  const archive = {
    livepersons_n_value: { records: [sourceRow] },
    deadpersons_n_value: { records: [] },
    equips0_n_value: { records: [{ id: 51, _owner: 18 }] },
  };

  const projection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [18],
    disciples: [{
      id: 18,
      alive: false,
      nativeOnChange: true,
      equipmentIds: [501, null, null, null, null],
      nativeEquipmentSlotsKnown: [true, true, true, true, true],
      nativeImportedRecord: { id: 18, _live: true, onchange: false, equip: [51, -1, -1, -1, -1] },
    }],
    equipment: [{
      id: 501, categoryId: 0, nativeId: 51, nativeOwner: 18,
      nativeOwnerKnown: true, nativeOwnerRaw: 18,
    }],
  });

  assert.deepEqual(projection.archive.deadpersons_n_value.records[0].equip, [51, -1, -1, -1, -1],
    'the dead-person queue alone does not prove that person.deadfly cleared equipment');
  assert.deepEqual(projection.archive.equips0_n_value.records, [{ id: 51, _owner: 18 }],
    'a set_live(false) path does not transfer the item owner');
  assert.deepEqual([...projection.projectedEquipmentSlotIds], []);
  assert.deepEqual([...projection.skippedEquipmentSlotIds], []);
  assert.equal(sourceRow._live, true, 'projection keeps the imported live row immutable');
});

test('native death projection preserves malformed source equipment slots and skips unknown gear ownership', () => {
  const archive = {
    deadpersons_n_value: { records: [] },
    equips0_n_value: { records: [{ id: 31, _owner: 4 }] },
  };
  const projection = projectNativeDeadPersonArchive(archive, {
    nativeDeadPersonIds: [4],
    disciples: [{ id: 4, alive: false, nativeImportedRecord: { id: 4, _live: true, equip: [31, -1] } }],
    equipment: [{ id: 1, categoryId: 0, nativeId: 31, nativeOwner: null, nativeOwnerKnown: false }],
  });

  assert.deepEqual(projection.archive.deadpersons_n_value.records[0].equip, [31, -1],
    'the projector leaves an unrecognized native slot shape untouched');
  assert.deepEqual([...projection.skippedEquipmentSlotIds], [4]);
  assert.deepEqual([...projection.skippedEquipmentOwnerKeys], ['0:31']);
  assert.deepEqual(archive.equips0_n_value.records, [{ id: 31, _owner: 4 }]);
});

test('native death projection updates confirmed relationship fields for live and same-cycle dead relatives', () => {
  const archive = {
    livepersons_n_value: { records: [
      { id: 10, _feel: 0, _level_s: 2, onchange: false },
      { id: 11, _feel: 0, _level_s: 2, onchange: false },
      { id: 20, _feel: 0, _level_s: 2, onchange: false },
      { id: 21, _feel: 4, _level_s: 2, onchange: false },
      { id: 22, _feel: 'unknown', _level_s: 2, onchange: false },
      { id: 30, _feel: 0, _level_s: 2, onchange: false },
    ] },
    deadpersons_n_value: { records: [] },
  };
  const sourceLiveRecords = archive.livepersons_n_value.records;
  const game = {
    nativeDeadPersonIds: [10, 11, 30],
    disciples: [
      { id: 10, alive: false, nativeImportedRecord: { id: 10, _live: true, equip: [-1, -1, -1, -1, -1] } },
      { id: 11, alive: false, nativeImportedRecord: { id: 11, _live: true, equip: [-1, -1, -1, -1, -1] } },
      { id: 20, alive: true, feel: -10, layer: 1, nativeHistoryEvents: [
        { eventId: 48, sourcePersonId: 10 },
        { eventId: 47, sourcePersonId: 11 },
      ] },
      { id: 21, alive: true, feel: 34, layer: 2, nativeHistoryEvents: [
        { eventId: 49, sourcePersonId: 999 },
      ] },
      { id: 22, alive: true, feel: 25, layer: 2, nativeHistoryEvents: [
        { eventId: 48, sourcePersonId: 10 },
      ] },
      { id: 30, alive: false, feel: 30, layer: 2, nativeHistoryEvents: [
        { eventId: 49, sourcePersonId: 10 },
      ], nativeImportedRecord: { id: 30, _live: true, _feel: 0, _level_s: 2, equip: [-1, -1, -1, -1, -1] } },
    ],
  };

  const projection = projectNativeDeadPersonArchive(archive, game);
  const liveById = new Map(projection.archive.livepersons_n_value.records.map((row) => [row.id, row]));
  const sameCycleDead = projection.archive.deadpersons_n_value.records.find((row) => row.id === 30);

  assert.deepEqual([...projection.projectedDeathRelationPersonIds], [20, 22, 30]);
  assert.deepEqual([...projection.skippedDeathRelationPersonIds], [22]);
  assert.deepEqual({ _feel: liveById.get(20)._feel, _level_s: liveById.get(20)._level_s, onchange: liveById.get(20).onchange }, {
    _feel: -10, _level_s: 1, onchange: true,
  }, 'events 48 and 47 project the final local feel/layer and the native onchange write');
  assert.deepEqual({ _feel: liveById.get(21)._feel, _level_s: liveById.get(21)._level_s, onchange: liveById.get(21).onchange }, {
    _feel: 4, _level_s: 2, onchange: false,
  }, 'a relationship event from a death outside the current queue does not alter the archive row');
  assert.deepEqual({ _feel: sameCycleDead._feel, onchange: sameCycleDead.onchange }, {
    _feel: 30, onchange: true,
  }, 'a recipient who also dies in this cycle receives the relationship update in the appended dead snapshot');
  assert.deepEqual({ _feel: liveById.get(22)._feel, onchange: liveById.get(22).onchange }, {
    _feel: 'unknown', onchange: true,
  }, 'malformed source values remain intact while a confirmed onchange write is retained');
  assert.deepEqual(sourceLiveRecords[2], { id: 20, _feel: 0, _level_s: 2, onchange: false },
    'the imported archive row remains unchanged');
});

test('native archive helpers render names and nested values without interpreting unknown history fields', () => {
  assert.equal(nativeArchivePersonName({ id: 9, namel: '青', namef: '山' }), '青山');
  assert.equal(nativeArchivePersonName({ id: 9 }), '原生人物 #9');
  assert.equal(nativeArchiveValueText([1, false, [2, 3]]), '[1, false, [2, 3]]');
  assert.deepEqual(nativeArchiveHistoryPayload({ re: 'not-an-array' }), []);
});

test('native history header follows the recovered person.id/year/event layout and preserves unknown tails', () => {
  assert.deepEqual(nativeArchiveHistoryHeader({ re: [777, 1234, 97, 1] }), {
    personId: 777,
    nativeYear: 1234,
    eventCode: 97,
    payloadIndex: 2,
    personalHistoryPayload: [1234, 97, 1],
    tailPayload: [1],
    personalHistoryEventIndex: 1,
    personalHistoryLayoutConfidence: 'confirmed',
    personsLogBindingConfidence: 'confirmed',
    personalFormatterResourceBindings: [{
      key: 'eventt970',
      variant: 0,
      text: '渡劫失敗，險些身死，幸好提前做足了準備，重傷保命',
      condition: '事件 97 分支中無條件讀取',
    }],
    localizedTextResourceCandidates: [{
      key: 'eventt970',
      variant: 0,
      text: '渡劫失敗，險些身死，幸好提前做足了準備，重傷保命',
    }],
  });
  assert.deepEqual(
    nativeArchiveHistoryHeader({ re: [777, 1234, 63] })?.localizedTextResourceCandidates.map(({ key, variant }) => ({ key, variant })),
    [
      { key: 'eventt630', variant: 0 },
      { key: 'eventt631', variant: 1 },
      { key: 'eventt632', variant: 2 },
    ],
    'the event code exposes resource-name candidates without selecting a row narrative',
  );
  assert.deepEqual(
    nativeArchiveHistoryHeader({ re: [777, 1234, 125, 3, 42] })?.personalFormatterResourceBindings.map(({ key, condition, text }) => ({ key, condition, text })),
    [
      { key: 'event0', condition: '事件 125 分支無條件讀取的年份前綴', text: '第' },
      { key: 'event1', condition: '事件 125 分支無條件讀取的年份單位', text: '年 ' },
      { key: 'eventt1250', condition: '事件 125 分支先讀取的前綴', text: '因' },
      { key: 'eventt1251', condition: '輸入 Int32[] 長度至少 4 時讀取', text: '被逐出師門，心境動搖，突破成功率-5%' },
    ],
  );
  assert.deepEqual(
    nativeArchiveHistoryHeader({ re: [777, 1234, 125] })?.localizedTextResourceCandidates.map(({ key }) => key),
    ['eventt1250', 'eventt1251'],
  );
  assert.deepEqual(nativeArchiveHistoryHeader({ re: [777, 1234, 999, 97] })?.eventCode, 999,
    'unknown event codes use the recovered slot and remain visible as raw numbers');
  assert.equal(nativeArchiveHistoryHeader({ re: [777, 125] }), null,
    'short rows stay uninterpreted');
  assert.equal(nativeArchiveHistoryHeader({ re: [777, 'time', 125] }), null,
    'malformed rows stay uninterpreted');
});

test('native archive adapter maps only the confirmed personal-history tail layouts', () => {
  const base = { nativeTimeValue: null, nativeTimeKnown: false, season: '第20年' };
  const event57 = nativeArchivePersonalHistoryRecord({ re: [777, 20, 57, 2, -1, 3, 0, 31] });
  assert.deepEqual(event57, {
    ...base,
    eventId: 57,
    nativeYearKnown: true,
    nativeYear: 20,
    namePersonId: 2,
    familyCode: -1,
    infoPersonId: 3,
    equipmentCategoryId: 0,
    equipmentId: 31,
    payload: [57, 2, -1, 3, 0, 31],
    payloadOffset: 1,
    nativeInputPayload: [20, 57, 2, -1, 3, 0, 31],
  });
  assert.equal(isValidNativePersonHistoryRecord(event57), true,
    'decoded event-57 personal rows must remain saveable');

  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [777, 20, 51, 24, 5] }), {
    ...base,
    eventId: 51,
    nativeYearKnown: true,
    nativeYear: 20,
    age: 24,
    callerPersonId: 5,
    payload: [51, 24, 5],
    payloadOffset: 1,
    nativeInputPayload: [20, 51, 24, 5],
  });
  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [5, 20, 52, 5, 91] }), {
    ...base,
    eventId: 52,
    nativeYearKnown: true,
    nativeYear: 20,
    callerPersonId: 5,
    newPersonId: 91,
    payload: [52, 5, 91],
    payloadOffset: 1,
    nativeInputPayload: [20, 52, 5, 91],
  });
  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [5, 20, 53, 5, 91] }), {
    ...base,
    eventId: 53,
    nativeYearKnown: true,
    nativeYear: 20,
    callerPersonId: 5,
    createdPersonId: 91,
    payload: [53, 5, 91],
    payloadOffset: 1,
    nativeInputPayload: [20, 53, 5, 91],
  }, 'event 53 maps caller and created-person IDs from the native decline row');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [777, 20, 53, 5, 91] }), null,
    'event 53 row owner must match the callback caller who receives the personal history');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [5, 20, 51, 24, 5] }), null,
    'event 51 row owner is the newcomer and cannot also be the caller');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [777, 20, 52, 5, 91] }), null,
    'event 52 row owner must match the callback caller');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [5, 20, 53, 5, 5] }), null,
    'event 53 rejects a caller repeated as the created-person ID');
  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [777, 20, 71, 777, 91] }), {
    ...base,
    eventId: 71,
    nativeYearKnown: true,
    nativeYear: 20,
    sourcePersonId: 777,
    childPersonId: 91,
    payload: [71, 777, 91],
    payloadOffset: 1,
    nativeInputPayload: [20, 71, 777, 91],
  }, 'event 71 maps the source and child IDs in native infohistory order');
  assert.deepEqual(nativeArchiveHistoryHeader({ re: [777, 20, 71, 777, 91] })
    .personalFormatterResourceBindings.map(({ key }) => key), ['event0', 'event1', 'eventt710', 'info']);
  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [22, 20, 70, 21, 22] }), {
    ...base,
    eventId: 70,
    nativeYearKnown: true,
    nativeYear: 20,
    historyPersonId: 22,
    candidatePersonId: 21,
    sourcePersonId: 22,
    relatedPersonId: 21,
    payload: [70, 21, 22],
    payloadOffset: 1,
    nativeInputPayload: [20, 70, 21, 22],
  }, 'event 70 maps the captured year, candidate, and history-owning source');
  assert.deepEqual(nativeArchiveHistoryHeader({ re: [22, 20, 70, 21, 22] })
    .personalFormatterResourceBindings.map(({ key }) => key), [
    'event0', 'event1', 'name', 'eventt700', 'name', 'eventt701',
  ]);
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [99, 20, 70, 21, 22] }), null,
    'event 70 personal history belongs to the source person in the payload');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [22, 20, 70, 22, 22] }), null,
    'event 70 rejects a candidate ID equal to the source ID');
  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [91, 20, 87, 2, 777] }), {
    ...base,
    eventId: 87,
    nativeYearKnown: true,
    nativeYear: 20,
    sourcePersonId: 777,
    childPersonId: 91,
    payload: [87, 2, 777],
    payloadOffset: 1,
    nativeInputPayload: [20, 87, 2, 777],
  }, 'event 87 preserves its writer-confirmed tail and exact formatter input');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [91, 20, 87, 1, 777] }), null,
    'event 87 rejects a row that differs from the callback writer payload');
  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [777, 20, 91, 5, 18, 9] }), {
    ...base,
    eventId: 91,
    nativeYearKnown: true,
    nativeYear: 20,
    sourcePersonId: 5,
    tagId: 18,
    partnerPersonId: 9,
    payload: [91, 5, 18, 9],
    payloadOffset: 1,
    nativeInputPayload: [20, 91, 5, 18, 9],
  });
  const event92 = nativeArchivePersonalHistoryRecord({ re: [777, 20, 92, 5, 17, 9] });
  assert.deepEqual(event92.payload, [92, 5, 17, 9]);
  assert.equal(event92.partnerPersonId, 9, 'the fourth formatter payload field is the partner ID');
  assert.deepEqual(nativeArchiveHistoryHeader({ re: [777, 20, 92, 5, 17, 9] })
    .personalFormatterResourceBindings.map(({ key }) => key), [
    'event0', 'event1', 'name', 'tag', 'eventt910', 'eventt911', 'eventt912', 'eventt920',
  ]);
  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [777, 20, 12, 5] }), {
    ...base,
    eventId: 12,
    nativeYearKnown: true,
    nativeYear: 20,
    bookId: 5,
    payload: [12, 5],
    payloadOffset: 1,
    nativeInputPayload: [0, 12, 5],
  });
  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [777, 20, 93] }), {
    ...base,
    eventId: 93,
    nativeYearKnown: true,
    nativeYear: 20,
    payload: [93],
    payloadOffset: 1,
    nativeInputPayload: [20, 93],
  }, 'event 93 maps its saved year to the personal formatter input');
  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [777, 20, 17, 42, 9] }), {
    ...base, eventId: 17, nativeYearKnown: true, nativeYear: 20, heirPersonId: 42, legacyId: 9,
  });
  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [777, 20, 19, 42] }), {
    ...base,
    eventId: 19,
    nativeYearKnown: true,
    nativeYear: 20,
    heirPersonId: 42,
    payload: [19, 42],
    payloadOffset: 1,
    nativeInputPayload: [20, 19, 42],
  });
  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [777, 20, 20] }), {
    ...base,
    eventId: 20,
    nativeYearKnown: true,
    nativeYear: 20,
    payload: [20],
    payloadOffset: 1,
    nativeInputPayload: [20, 20],
  });
  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [777, 20, 21, 3, 4] }), {
    ...base,
    eventId: 21,
    nativeYearKnown: true,
    nativeYear: 20,
    nativeLevel: 3,
    nativeStage: 4,
    payload: [21, 3, 4],
    payloadOffset: 1,
    nativeInputPayload: [20, 21, 3, 4],
  }, 'event 21 maps its native level and stage fields in formatter order');
  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [777, 20, 22, 2, 1] }), {
    ...base,
    eventId: 22,
    nativeYearKnown: true,
    nativeYear: 20,
    nativeLevel: 2,
    nativeStage: 1,
    payload: [22, 2, 1],
    payloadOffset: 1,
    nativeInputPayload: [20, 22, 2, 1],
  }, 'event 22 maps the saved native level and stage fields');
  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [777, 20, 23] }), {
    ...base,
    eventId: 23,
    nativeYearKnown: true,
    nativeYear: 20,
    payload: [23],
    payloadOffset: 1,
    nativeInputPayload: [20, 23],
  }, 'event 23 takes its year from the native row and has no tail fields');
  assert.deepEqual(nativeArchiveHistoryHeader({ re: [777, 20, 23] })
    .personalFormatterResourceBindings.map(({ key }) => key), ['event0', 'event1', 'eventt230']);
  assert.deepEqual(nativeArchiveHistoryHeader({ re: [777, 20, 21, 1, 2] })
    .personalFormatterResourceBindings.map(({ key }) => key), [
    'event0', 'event1', 'eventt210', 'level_l', 'level_s0', 'level_s1', 'eventt211',
  ]);
  assert.deepEqual(nativeArchiveHistoryHeader({ re: [777, 20, 22, 2, 1] })
    .personalFormatterResourceBindings.map(({ key }) => key), [
    'event0', 'event1', 'eventt220', 'level_l', 'level_s0', 'level_s1',
  ]);
  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [777, 20, 35, 42] }), {
    ...base, eventId: 35, nativeYearKnown: true, nativeYear: 20, partnerPersonId: 42,
    payload: [35, 42], payloadOffset: 1, nativeInputPayload: [20, 35, 42],
  });
  assert.deepEqual(nativeArchiveHistoryHeader({ re: [777, 20, 35, 42] })
    .personalFormatterResourceBindings.map(({ key }) => key), [
    'event0', 'event1', 'eventt340', 'fami', 'de', 'name', 'ieventt350',
  ]);
  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [777, 20, 36, 42] }), {
    ...base, eventId: 36, nativeYearKnown: true, nativeYear: 20, relatedPersonId: 42,
    payload: [36, 42], payloadOffset: 1, nativeInputPayload: [20, 36, 42],
  });
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [42, 20, 35, 42] }), null,
    'event 35 partner cannot be the personal-history owner');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [42, 20, 36, 42] }), null,
    'event 36 related person cannot be the personal-history owner');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [42, 20, 37, 18, 42] }), null,
    'event 37 partner cannot be the personal-history owner');
  assert.ok(nativeArchivePersonalHistoryRecord({ re: [4, 20, 79, -1, 7] }),
    'event 79 preserves the native no-family sentinel in its saved row');
  assert.deepEqual(nativeArchiveHistoryHeader({ re: [4, 20, 79, -1, 7] })
    .personalFormatterResourceBindings.map(({ key }) => key), [
    'event0', 'event1', 'eventt780', 'fami', 'de', 'name', 'ieventt790',
  ]);
  assert.deepEqual(nativeArchiveHistoryHeader({ re: [777, 20, 36, 42] })
    .personalFormatterResourceBindings.map(({ key }) => key), [
    'event0', 'event1', 'eventt340', 'fami', 'de', 'info', 'eventt360',
  ]);
  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [777, 20, 125, 3, 42] }), {
    ...base, eventId: 125, relationCode: 3, sourcePersonId: 42,
  });
  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [777, 20, 139] }), {
    ...base,
    eventId: 139,
    nativeYearKnown: true,
    nativeYear: 20,
    payload: [139],
    payloadOffset: 1,
    nativeInputPayload: [0, 139],
  });
  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [777, 20, 102] }), {
    ...base,
    eventId: 102,
    nativeYearKnown: true,
    nativeYear: 20,
    payload: [102],
    payloadOffset: 1,
    nativeInputPayload: [20, 102],
  });
  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [777, 20, 59, 4, 21, 22, 100, 1] }), {
    ...base,
    eventId: 59,
    nativeYearKnown: true,
    nativeYear: 20,
    payload: [59, 4, 21, 22, 100, 1],
    payloadOffset: 1,
    nativeInputPayload: [20, 59, 4, 21, 22, 100, 1],
  });
  assert.deepEqual(nativeArchiveHistoryHeader({ re: [41, 20, 58, 41, 4, 42] })
    .personalFormatterResourceBindings.map(({ key }) => key), [
    'event0', 'event1', 'name', 'eventt580', 'fami', 'de', 'info', 'eventt581', 'eventt582',
  ]);
  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [41, 20, 58, 41, 4, 42] }), {
    ...base,
    eventId: 58,
    nativeYearKnown: true,
    nativeYear: 20,
    selectedPersonId: 41,
    expiringPersonFamilyCode: 4,
    expiringPersonId: 42,
    payload: [58, 41, 4, 42],
    payloadOffset: 1,
    nativeInputPayload: [20, 58, 41, 4, 42],
  }, 'event 58 maps the selected-person row owner and formatter payload from persons_log');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [99, 20, 58, 41, 4, 42] }), null,
    'event 58 personal history belongs to its selected-person row owner');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [41, 20, 58, 41, 8, 42] }), null,
    'event 58 rejects a family code outside the native family table');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [41, 20, 58, 41, 4] }), null,
    'event 58 rows with a truncated native payload remain uninterpreted');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [777, 20, 125, 3] }), null,
    'a known event with an incomplete tail is not guessed');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [777, 20, 999] }), null,
    'an unknown event remains raw');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [777, 20, 125, 99, 42] }), null,
    'unknown relation codes remain raw');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [777, 20, 19, -1] }), null,
    'a malformed event-19 heir ID remains raw');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [777, 20, 51, -1, 5] }), null,
    'a malformed event-51 age remains raw');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [777, 20, 52, 5, -1] }), null,
    'a malformed event-52 person ID remains raw');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [777, 20, 71, 777, -1] }), null,
    'a malformed event-71 child ID remains raw');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [777, 20, 20, 42] }), null,
    'event 20 personal history has no trailing fields');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [777, 20, 21, 3] }), null,
    'event 21 with a truncated tail remains uninterpreted');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [777, 20, 22, 3] }), null,
    'event 22 with a truncated tail remains uninterpreted');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [777, 20, 23, 1] }), null,
    'event 23 rows with an unexpected tail remain uninterpreted');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [777, 20, 102, 42] }), null,
    'event 102 personal history has no trailing fields');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [777, 20, 91, 5, 17, -1] }), null,
    'event 91 with a negative partner ID remains uninterpreted');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [777, 20, 92, 5, 19, 9] }), null,
    'event 92 with an unsupported tag ID remains uninterpreted');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [777, 20, 59, 4, 21, 22, 100] }), null,
    'event 59 with an incomplete payload remains raw');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [777, 20, 59, 4, 21, 22, 100, 2] }), null,
    'event 59 with an unsupported compensation flag remains raw');
});

test('event 66 personal-history adapter retains the adday writer payload', () => {
  const adapted = nativeArchivePersonalHistoryRecord({ re: [2, 20, 66, -1, 1] });
  assert.deepEqual(adapted, {
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第20年',
    eventId: 66,
    nativeYearKnown: true,
    nativeYear: 20,
    historyPersonId: 2,
    sourcePersonId: 1,
    payload: [66, -1, 1],
    payloadOffset: 1,
    nativeInputPayload: [20, 66, -1, 1],
  });
  assert.equal(isValidNativePersonHistoryRecord(adapted), true);
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [1, 20, 66, -1, 1] }), null,
    'a personal event 66 cannot refer back to its own history owner');
});

test('renders event-58 personal history from its imported persons_log row', () => {
  const row = { re: [41, 20, 58, 41, 4, 42] };
  const adapted = nativeArchivePersonalHistoryRecord(row);
  const display = nativePersonHistoryDisplay(adapted, {
    people: [
      { id: 41, namel: '雲', namef: '青', nativeOnStar: true },
      { id: 42, namel: '陸', namef: '知遠', nativeOnStar: true },
    ],
    includeYearPrefix: true,
  });

  assert.deepEqual(display?.segments, [
    '第20年 ',
    '雲青★',
    '對妙音門的',
    '陸知遠',
    '一往情深，奈何落花有意流水無情，黯然神傷，突破率降低5%',
  ]);
  assert.equal(display?.text, display?.segments.join(''));
  assert.equal(display?.yearSource, 'native-root-ints-year-cache');
  assert.deepEqual(row.re, [41, 20, 58, 41, 4, 42], 'display adapts without changing the raw save row');
});

test('renders death-fly events 19/20 with the native year from persons_log', () => {
  const event19Row = { re: [7, 20, 19, 8] };
  const event20Row = { re: [7, 20, 20] };
  const people = [{ id: 8, namel: '明', namef: '夜' }];
  const event19 = nativePersonHistoryDisplay(nativeArchivePersonalHistoryRecord(event19Row), { people });
  const event20 = nativePersonHistoryDisplay(nativeArchivePersonalHistoryRecord(event20Row));

  assert.equal(event19?.text, '第20年 儲物袋裡的法寶被傳給了他的首徒明夜');
  assert.equal(event19?.yearSource, 'native-root-ints-year-cache');
  assert.equal(event20?.text, '第20年 由於沒有弟子，儲物袋的法寶被送入宗門公庫');
  assert.equal(event20?.yearSource, 'native-root-ints-year-cache');
  assert.deepEqual(event19Row.re, [7, 20, 19, 8], 'adapting the archive row is read-only');
  assert.deepEqual(event20Row.re, [7, 20, 20], 'adapting the archive row is read-only');
});

test('native archive exports death-fly events 19/20 to the deceased owner in sequence order', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const deceasedHistory = {
    eventId: 19,
    payload: [19, 15],
    payloadOffset: 1,
    nativeInputPayload: [20, 19, 15],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 20,
    nativeHistorySequence: 3,
    relatedPersonId: 8,
    heirPersonId: 15,
    season: '第20年',
  };
  const noHeirHistory = {
    eventId: 20,
    payload: [20],
    payloadOffset: 1,
    nativeInputPayload: [20, 20],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 20,
    nativeHistorySequence: 4,
    relatedPersonId: 9,
    season: '第20年',
  };
  const sourceArchive = structuredClone(archive);
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 9, nativeHistoryEvents: [noHeirHistory] },
      { id: 8, nativeHistoryEvents: [deceasedHistory] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [8, 20, 19, 15] },
    { re: [9, 20, 20] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['1:0', '0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], []);

  const decoded = projection.archive.persons_log.records.map((row) => (
    nativeArchivePersonalHistoryRecord(row)
  ));
  assert.deepEqual(decoded.map(({ eventId, nativeYear, payload }) => [eventId, nativeYear, payload]), [
    [19, 20, [19, 15]],
    [20, 20, [20]],
  ]);
  assert.equal(nativePersonHistoryDisplay(decoded[0], {
    people: [{ id: 15, namel: '明', namef: '夜' }],
  })?.text, '第20年 儲物袋裡的法寶被傳給了他的首徒明夜');
  assert.equal(nativePersonHistoryDisplay(decoded[1])?.text,
    '第20年 由於沒有弟子，儲物袋的法寶被送入宗門公庫');

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(archive, sourceArchive, 'projection keeps the source archive immutable');
});

test('native archive exports breakthrough events 21/22 in sequence and renders the saved payload', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const history = (eventId, level, stage, sequence) => ({
    eventId,
    payload: [eventId, level, stage],
    payloadOffset: 1,
    nativeInputPayload: [12, eventId, level, stage],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 12,
    nativeHistorySequence: sequence,
    nativeLevel: level,
    nativeStage: stage,
    season: '第12年',
  });
  const sourceArchive = structuredClone(archive);
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [{ id: 33, nativeHistoryEvents: [
      history(22, 2, 1, 9),
      history(21, 1, 2, 8),
    ] }],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [33, 12, 21, 1, 2] },
    { re: [33, 12, 22, 2, 1] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['0:1', '0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], []);

  const decoded = projection.archive.persons_log.records.map((row) => (
    nativeArchivePersonalHistoryRecord(row)
  ));
  assert.deepEqual(decoded.map((record) => [record.eventId, record.nativeYear, record.nativeInputPayload]), [
    [21, 12, [12, 21, 1, 2]],
    [22, 12, [12, 22, 2, 1]],
  ]);
  assert.deepEqual(decoded.map((record) => nativePersonHistoryDisplay(record)?.text), [
    '第12年 衝擊築基三階失敗',
    '第12年 成功突破到金丹中期',
  ]);

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(archive, sourceArchive, 'projection keeps the source archive immutable');
});

test('renders imported personal histories from their saved native year across supported event branches', () => {
  const people = [{ id: 8, namel: '明', namef: '夜' }];
  const legacies = [{ id: 41, name: '金拂塵法' }];
  const rows = [
    { eventId: 2, row: { re: [7, 20, 2] } },
    { eventId: 7, row: { re: [8, 20, 7, 8, 41] } },
    { eventId: 17, row: { re: [8, 20, 17, 8, 41] } },
    { eventId: 18, row: { re: [8, 20, 18, 41] } },
    { eventId: 78, row: { re: [7, 20, 78, 4, 8] } },
    { eventId: 79, row: { re: [7, 20, 79, 4, 8] } },
    { eventId: 80, row: { re: [7, 20, 80, 30, 8] } },
    { eventId: 139, row: { re: [8, 20, 139] } },
  ];

  for (const { eventId, row } of rows) {
    const record = nativeArchivePersonalHistoryRecord(row);
    const display = nativePersonHistoryDisplay(record, { people, legacies, sectName: '青雲宗' });
    assert.equal(display?.eventId, eventId, `event ${eventId} should still render`);
    assert.match(display?.text ?? '', /^第20年/, `event ${eventId} should use the stored year`);
    assert.equal(display?.yearSource, 'native-root-ints-year-cache', `event ${eventId} should retain year provenance`);
    assert.deepEqual(row.re.slice(0, 3), [row.re[0], 20, eventId], `event ${eventId} adaptation should not mutate its source row`);
  }
});

test('native event-91/92 personal history uses the verified five-segment formatter', () => {
  const people = [
    { id: 5, namel: '玄', namef: '鈴' },
    { id: 9, namel: '青', namef: '衡' },
  ];
  for (const [eventId, tagId, finalTail, expectedTag] of [
    [91, 18, '後，強行突破了一個境界', '殺夫證道'],
    [92, 17, '後，神志漸回，舉目而望，萬念俱灰，自斷心脈而死', '殺妻證道'],
  ]) {
    const record = nativeArchivePersonalHistoryRecord({ re: [777, 20, eventId, 5, tagId, 9] });
    const display = nativePersonHistoryDisplay(record, { people, includeYearPrefix: true });
    assert.equal(display.eventId, eventId);
    assert.deepEqual(display.nativeOutputSegments, [
      '第20年 ',
      '玄鈴',
      `百年不得突破，心魔橫生，竟意圖${expectedTag}，在殺死了自己的道侶`,
      '青衡',
      finalTail,
    ]);
  }
});

test('native archive adapter decodes event-143/144 replacement-spouse history rows', () => {
  const candidateOwned = nativeArchivePersonalHistoryRecord({ re: [31, 20, 143, 31, 22] });
  assert.deepEqual(candidateOwned, {
    eventId: 143,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第20年',
    nativeYearKnown: true,
    nativeYear: 20,
    historyPersonId: 31,
    candidatePersonId: 31,
    sourcePersonId: 22,
    payload: [143, 31, 22],
    payloadOffset: 1,
    nativeInputPayload: [20, 143, 31, 22],
  });
  assert.deepEqual(nativeArchivePersonalHistoryRecord({ re: [22, 20, 144, 31, 22] }), {
    eventId: 144,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第20年',
    nativeYearKnown: true,
    nativeYear: 20,
    historyPersonId: 22,
    candidatePersonId: 31,
    sourcePersonId: 22,
    payload: [144, 31, 22],
    payloadOffset: 1,
    nativeInputPayload: [20, 144, 31, 22],
  });
  assert.deepEqual(nativeArchiveHistoryHeader({ re: [31, 20, 143, 31, 22] })
    .personalFormatterResourceBindings.map(({ key }) => key), [
    'event0', 'event1', 'name', 'eventt1430', 'name', 'eventt1431',
  ]);
  assert.deepEqual(nativeArchiveHistoryHeader({ re: [22, 20, 144, 31, 22] })
    .personalFormatterResourceBindings.map(({ key }) => key), [
    'event0', 'event1', 'name', 'eventt1430', 'name', 'eventt1440',
  ]);
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [99, 20, 143, 31, 22] }), null,
    'the archive row owner must be one of the two formatter participants');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [31, 20, 144, 31, 31] }), null,
    'the candidate and source must be distinct people');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [31, 20, 143, -1, 22] }), null,
    'negative participant IDs remain uninterpreted');
});

test('native archive exports personal death and legacy events 2, 17, 7, and 18 in writer order', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const history = (eventId, payload, sequence, extra) => ({
    eventId,
    ...extra,
    nativeYearKnown: true,
    nativeYear: 35,
    payloadOffset: 1,
    payload,
    nativeInputPayload: [35, ...payload],
    nativeHistorySequence: sequence,
  });
  const heirHistory = history(7, [7, 10, 41], 5, { sourcePersonId: 10, legacyId: 41 });
  const deceasedHistory = history(17, [17, 20, 41], 4, { heirPersonId: 20, legacyId: 41 });
  const noHeirHistory = history(18, [18, 42], 6, { legacyId: 42 });
  const deathHistory = history(2, [2], 3, { relatedPersonId: 9 });
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 20, nativeHistoryEvents: [heirHistory] },
      { id: 10, nativeHistoryEvents: [deceasedHistory] },
      { id: 30, nativeHistoryEvents: [noHeirHistory] },
      { id: 9, nativeHistoryEvents: [deathHistory] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [9, 35, 2] },
    { re: [10, 35, 17, 20, 41] },
    { re: [20, 35, 7, 10, 41] },
    { re: [30, 35, 18, 42] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['3:0', '1:0', '0:0', '2:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], []);
  assert.deepEqual(projection.archive.persons_log.records.map((row) =>
    nativeArchivePersonalHistoryRecord(row)?.eventId), [2, 17, 7, 18]);
  assert.deepEqual(archive.persons_log.records, [], 'projection does not mutate the imported archive');

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);

  const invalidProjection = projectNativeDeadPersonArchive(archive, {
    disciples: [{ id: 10, nativeHistoryEvents: [{ ...deceasedHistory, nativeHistorySequence: 7, heirPersonId: 99 }] }],
  });
  assert.deepEqual(invalidProjection.archive.persons_log.records, [],
    'conflicting owner metadata is not projected');
  assert.deepEqual([...invalidProjection.skippedPersonalHistoryRows], ['0:0']);
});

test('native event-59 personal formatter bindings include its verified dynamic and optional resources', () => {
  const entry = nativeArchiveHistoryHeader({ re: [777, 20, 59, 4, 21, 22, 100, 1] });
  assert.deepEqual(entry.personalFormatterResourceBindings.map(({ key }) => key), [
    'event0', 'event1', 'fami', 'de', 'eventt590',
    'eventt591', 'eventt592', 'wan', 'money',
  ]);
  assert.match(entry.personalFormatterResourceBindings.find(({ key }) => key === 'eventt591').condition,
    /list\[6\] 等於 1/);
});

test('personal formatter key bindings come from branch evidence for death, legacy, and longevity events', () => {
  const inheritedLegacy = nativeArchiveHistoryHeader({ re: [8, 1234, 7, 13, 41] });
  assert.deepEqual(inheritedLegacy.personalFormatterResourceBindings.map(({ key }) => key), [
    'event0', 'event1', 'ieventt70', 'ieventt71',
  ]);
  for (const [eventCode, expectedKeys] of [
    [2, ['eventt20']], [97, ['eventt970']], [105, ['eventt1050']], [106, ['eventt1060']],
  ]) {
    const event = nativeArchiveHistoryHeader({ re: [777, 1234, eventCode] });
    assert.deepEqual(event.personalFormatterResourceBindings.map(({ key }) => key), expectedKeys);
    assert.match(event.personalFormatterResourceBindings[0].condition, new RegExp(`事件 ${eventCode} 分支`));
  }
  const lifespanEvent = nativeArchiveHistoryHeader({ re: [777, 1234, 93] });
  assert.deepEqual(lifespanEvent.personalFormatterResourceBindings.map(({ key }) => key), [
    'event0', 'event1', 'eventt930',
  ]);
});

test('renders imported personal lifespan-pill history with the saved native year', () => {
  const row = { re: [777, 20, 93] };
  const historyRecord = nativeArchivePersonalHistoryRecord(row);
  const display = nativePersonHistoryDisplay(historyRecord);

  assert.equal(display?.text, '第20年 使用仙靈延寿丹增加壽元，解除了休眠');
  assert.deepEqual(display?.nativeOutputSegments, ['第20年 使用仙靈延寿丹增加壽元，解除了休眠']);
  assert.equal(display?.yearSource, 'native-root-ints-year-cache');
  assert.deepEqual(row.re, [777, 20, 93], 'adapting the archive row does not mutate it');
});

test('archive details identify native legacy and relationship-history resource keys', () => {
  const expected = new Map([
    [17, ['eventt170', 'eventt171']],
    [18, ['ieventt180', 'ieventt181']],
    [47, ['event0', 'event1', 'eventt470', 'eventt471', 'eventt472']],
    [48, ['event0', 'event1', 'eventt470', 'eventt471', 'eventt480']],
    [49, ['event0', 'event1', 'eventt470', 'eventt471', 'eventt490']],
    [68, ['event0', 'event1', 'eventt680', 'eventt681']],
  ]);
  for (const [eventCode, keys] of expected) {
    const event = nativeArchiveHistoryHeader({ re: [777, 1234, eventCode, 3, 42] });
    assert.deepEqual(event.personalFormatterResourceBindings.map(({ key }) => key), keys);
  }
});

test('native archive appends fully mapped exile relationship history in persisted action order', () => {
  const sourceRow = { re: [64, 117, 118, 1] };
  const archive = {
    persons_log: {
      format: 're-envelope',
      records: [sourceRow],
      recordEncodings: ['json-string'],
    },
  };
  const exileHistory = {
    eventId: 125,
    relationCode: 3,
    sourcePersonId: 10,
    nativeYearKnown: true,
    nativeYear: 42,
    payloadOffset: 1,
    nativeInputPayload: [42, 125, 3, 10],
    nativeHistorySequence: 7,
  };
  const earlierHistory = {
    ...exileHistory,
    relatedPersonId: 30,
    relationCode: 1,
    sourcePersonId: 11,
    nativeYear: 41,
    nativeInputPayload: [41, 125, 1, 11],
    nativeHistorySequence: 4,
  };

  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 20, nativeHistoryEvents: [exileHistory] },
      { id: 30, nativeHistoryEvents: [earlierHistory] },
    ],
  });

  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['1:0', '0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], []);
  assert.deepEqual(projection.archive.persons_log.records, [
    sourceRow,
    { re: [30, 41, 125, 1, 11] },
    { re: [20, 42, 125, 3, 10] },
  ]);
  assert.deepEqual(projection.archive.persons_log.recordEncodings, ['json-string', 'json-string', 'json-string']);
  assert.equal(projection.archive.persons_log.format, 're-envelope');
  assert.deepEqual(archive.persons_log.records, [sourceRow], 'projection leaves the imported table unchanged');

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, [
    sourceRow,
    { re: [30, 41, 125, 1, 11] },
    { re: [20, 42, 125, 3, 10] },
  ]);
  assert.deepEqual(roundTrip.tables.persons_log.recordEncodings, ['json-string', 'json-string', 'json-string']);
});

test('native archive appends ordinary adday event-179 gift rows for par0 then source', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const payload = [179, 10, 20, 12, 47];
  const event = (historyPersonId, nativeHistorySequence) => ({
    eventId: 179,
    historyKind: 'native-adday-par0-gift',
    historyPersonId,
    sourcePersonId: 10,
    recipientPersonId: 20,
    equipmentType: 12,
    equipmentId: 47,
    payloadOffset: 1,
    payload: [...payload],
    nativeInputPayload: [43, ...payload],
    nativeYearKnown: true,
    nativeYear: 43,
    nativeHistorySequence,
  });
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 20, nativeHistoryEvents: [event(20, 8)] },
      { id: 10, nativeHistoryEvents: [event(10, 9)] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [20, 43, 179, 10, 20, 12, 47] },
    { re: [10, 43, 179, 10, 20, 12, 47] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['0:0', '1:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], []);
  assert.deepEqual(archive.persons_log.records, [], 'projection leaves the imported history table unchanged');

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(roundTrip.tables.persons_log.recordEncodings, ['json-string', 'json-string']);
});

test('native archive exports accepted-birth personal event 71 and formatted event 87 rows in writer order', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const sourceRecord = {
    eventId: 71, sourcePersonId: 10, childPersonId: 20,
    nativeYearKnown: true, nativeYear: 43, payloadOffset: 1,
    payload: [71, 10, 20], nativeInputPayload: [43, 71, 10, 20],
    nativeHistorySequence: 8,
  };
  const childRecord = {
    eventId: 87, sourcePersonId: 10, childPersonId: 20,
    nativeYearKnown: true, nativeYear: 43, payloadOffset: 1,
    payload: [87, 2, 10], nativeInputPayload: [43, 87, 2, 10],
    nativeHistorySequence: 9,
  };
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 10, nativeHistoryEvents: [sourceRecord] },
      { id: 20, nativeHistoryEvents: [childRecord] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [10, 43, 71, 10, 20] },
    { re: [20, 43, 87, 2, 10] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['0:0', '1:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], []);
  assert.equal(nativeArchivePersonalHistoryRecord(projection.archive.persons_log.records[0])?.childPersonId, 20);
  assert.equal(nativeArchivePersonalHistoryRecord(projection.archive.persons_log.records[1])?.sourcePersonId, 10);
  assert.equal(nativeArchivePersonalHistoryRecord(projection.archive.persons_log.records[1])?.eventId, 87,
    'the child record retains the formatter-confirmed event 87 schema');
  assert.deepEqual(archive.persons_log.records, [], 'projection does not modify the imported table');
});

test('native archive exports compact event 87 and both event 88 owners, rejecting owner metadata conflicts', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const history = (ownerId, eventId, payload, sequence, extra = {}) => ({
    eventId,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第43年',
    nativeYearKnown: true,
    nativeYear: 43,
    payloadOffset: 1,
    payload,
    nativeInputPayload: [43, ...payload],
    nativeHistorySequence: sequence,
    historyPersonId: ownerId,
    ...extra,
  });
  const childBirth = history(20, 87, [87], 8, { childPersonId: 20 });
  const sourceHistory = history(10, 88, [88, 11, 20], 9, {
    relatedPersonId: 11, sourcePersonId: 10, partnerPersonId: 11, childPersonId: 20,
  });
  const partnerHistory = history(11, 88, [88, 10, 20], 10, {
    relatedPersonId: 10, sourcePersonId: 10, partnerPersonId: 11, childPersonId: 20,
  });
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 20, nativeHistoryEvents: [childBirth] },
      { id: 10, nativeHistoryEvents: [sourceHistory] },
      { id: 11, nativeHistoryEvents: [partnerHistory] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [20, 43, 87] },
    { re: [10, 43, 88, 11, 20] },
    { re: [11, 43, 88, 10, 20] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['0:0', '1:0', '2:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], []);
  for (const row of projection.archive.persons_log.records) {
    assert.equal(isValidNativePersonHistoryRecord(nativeArchivePersonalHistoryRecord(row)), true);
  }
  const sourceDisplay = nativePersonHistoryDisplay(
    nativeArchivePersonalHistoryRecord(projection.archive.persons_log.records[1]),
    { people: [{ id: 11, name: '伴侶甲' }, { id: 20, name: '子女乙' }] },
  );
  assert.equal(sourceDisplay?.eventId, 88);
  assert.match(sourceDisplay?.text ?? '', /伴侶甲.*子女乙/);
  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);

  const invalidProjection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 20, nativeHistoryEvents: [
        history(99, 87, [87], 11, { childPersonId: 20 }),
        history(20, 87, [87], 13, { childPersonId: 99 }),
      ] },
      { id: 10, nativeHistoryEvents: [history(99, 88, [88, 11, 20], 12, {
        relatedPersonId: 11, sourcePersonId: 10, partnerPersonId: 11, childPersonId: 20,
      })] },
    ],
  });
  assert.deepEqual(invalidProjection.archive.persons_log.records, []);
  assert.deepEqual([...invalidProjection.projectedPersonalHistoryRows], []);
  assert.deepEqual([...invalidProjection.skippedPersonalHistoryRows], ['0:0', '0:1', '1:0']);
});

test('native archive exports and decodes the no-partner event-121 personal history row', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const event121 = {
    eventId: 121,
    nativeYearKnown: true,
    nativeYear: 43,
    payloadOffset: 1,
    payload: [121, 10, 20],
    nativeInputPayload: [43, 121, 10, 20],
    nativeHistorySequence: 8,
  };

  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [{ id: 10, nativeHistoryEvents: [event121] }],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [10, 43, 121, 10, 20] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], []);
  const decoded = nativeArchivePersonalHistoryRecord(projection.archive.persons_log.records[0]);
  assert.equal(decoded?.eventId, 121);
  assert.equal(decoded?.nativeYear, 43);
  assert.equal(decoded?.sourcePersonId, 10);
  assert.equal(decoded?.apprenticePersonId, 20);
  assert.deepEqual(decoded?.nativeInputPayload, [43, 121, 10, 20]);
  assert.deepEqual(archive.persons_log.records, [], 'projection leaves the input save rows unchanged');

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, [{ re: [10, 43, 121, 10, 20] }]);
  assert.equal(nativeArchivePersonalHistoryRecord(roundTrip.tables.persons_log.records[0])?.eventId, 121);
});

test('native archive exports event-112 and event-115 personal history in recorded order', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const event115 = {
    eventId: 115,
    relatedPersonId: 30,
    nativeYearKnown: true,
    nativeYear: 43,
    payloadOffset: 1,
    payload: [115, -1, 30],
    nativeInputPayload: [43, 115, -1, 30],
    nativeHistorySequence: 7,
  };
  const event112 = {
    eventId: 112,
    relatedPersonId: 10,
    nativeYearKnown: true,
    nativeYear: 43,
    payloadOffset: 1,
    payload: [112, 10, 20],
    nativeInputPayload: [43, 112, 10, 20],
    nativeHistorySequence: 6,
  };
  const invalidEvent115 = {
    ...event115,
    payload: [115, -2, 31],
    nativeInputPayload: [43, 115, -2, 31],
    relatedPersonId: 31,
    nativeHistorySequence: 8,
  };
  const invalidEvent112 = {
    ...event112,
    relatedPersonId: 10,
    nativeHistorySequence: 9,
  };

  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 30, nativeHistoryEvents: [event115] },
      { id: 10, nativeHistoryEvents: [event112] },
      { id: 31, nativeHistoryEvents: [invalidEvent115] },
      { id: 11, nativeHistoryEvents: [invalidEvent112] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [10, 43, 112, 10, 20] },
    { re: [30, 43, 115, -1, 30] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['1:0', '0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['2:0', '3:0']);
  const decoded112 = nativeArchivePersonalHistoryRecord(projection.archive.persons_log.records[0]);
  assert.equal(decoded112?.ownerPersonId, 10);
  assert.equal(decoded112?.petId, 20);
  const decoded115 = nativeArchivePersonalHistoryRecord(projection.archive.persons_log.records[1]);
  assert.equal(decoded115?.petId, -1);
  assert.equal(decoded115?.partnerPersonId, 30);
  assert.deepEqual(archive.persons_log.records, [], 'projection preserves the imported archive table');

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(roundTrip.tables.persons_log.records.map((row) => (
    nativeArchivePersonalHistoryRecord(row)?.eventId
  )), [112, 115]);
});

test('native archive exports event-110 and event-111 personal history in recorded order', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const event110 = {
    eventId: 110,
    relatedPersonId: 20,
    nativeYearKnown: true,
    nativeYear: 43,
    payloadOffset: 1,
    payload: [110, 20],
    nativeInputPayload: [43, 110, 20],
    nativeHistorySequence: 4,
  };
  const event111 = {
    eventId: 111,
    relatedPersonId: 30,
    nativeYearKnown: true,
    nativeYear: 43,
    payloadOffset: 1,
    payload: [111, -1, 30],
    nativeInputPayload: [43, 111, -1, 30],
    nativeHistorySequence: 5,
  };
  const invalidOwner = {
    ...event110,
    relatedPersonId: 21,
    nativeHistorySequence: 6,
  };
  const invalidPet = {
    ...event111,
    payload: [111, -2, 31],
    nativeInputPayload: [43, 111, -2, 31],
    relatedPersonId: 31,
    nativeHistorySequence: 7,
  };
  const missingSequence = { ...event110 };
  delete missingSequence.nativeHistorySequence;
  missingSequence.payload = [110, 22];
  missingSequence.nativeInputPayload = [43, 110, 22];
  missingSequence.relatedPersonId = 22;
  const unknownYear = { ...event111, nativeYearKnown: false, nativeHistorySequence: 8 };

  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 30, nativeHistoryEvents: [event111] },
      { id: 20, nativeHistoryEvents: [event110] },
      { id: 21, nativeHistoryEvents: [invalidOwner] },
      { id: 31, nativeHistoryEvents: [invalidPet] },
      { id: 22, nativeHistoryEvents: [missingSequence] },
      { id: 32, nativeHistoryEvents: [unknownYear] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [20, 43, 110, 20] },
    { re: [30, 43, 111, -1, 30] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['1:0', '0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['2:0', '3:0', '4:0', '5:0']);
  assert.equal(nativeArchivePersonalHistoryRecord(projection.archive.persons_log.records[0])?.relatedPersonId, 20);
  const decoded111 = nativeArchivePersonalHistoryRecord(projection.archive.persons_log.records[1]);
  assert.equal(decoded111?.relatedPersonId, 30);
  assert.equal(decoded111?.petId, -1, 'the native sentinel pet ID remains valid');
  assert.deepEqual(archive.persons_log.records, [], 'projection preserves the input archive table');

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(roundTrip.tables.persons_log.records.map((row) => (
    nativeArchivePersonalHistoryRecord(row)?.eventId
  )), [110, 111]);
});

test('native archive exports mapped event-68 relationship history and rejects invalid relation codes', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const event68 = {
    eventId: 68,
    relationCode: 3,
    sourcePersonId: 10,
    nativeYearKnown: true,
    nativeYear: 43,
    payloadOffset: 1,
    nativeInputPayload: [43, 68, 3, 10],
    nativeHistorySequence: 5,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第43年',
  };
  const invalidEvent68 = {
    ...event68,
    relationCode: 6,
    nativeInputPayload: [43, 68, 6, 10],
    nativeHistorySequence: 6,
  };

  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 20, nativeHistoryEvents: [event68] },
      { id: 21, nativeHistoryEvents: [invalidEvent68] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [20, 43, 68, 3, 10] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['1:0']);
  const decoded = nativeArchivePersonalHistoryRecord(projection.archive.persons_log.records[0]);
  assert.equal(decoded?.relationCode, 3);
  assert.equal(decoded?.sourcePersonId, 10);
  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, [{ re: [20, 43, 68, 3, 10] }]);
  assert.equal(nativeArchivePersonalHistoryRecord(roundTrip.tables.persons_log.records[0])?.relationCode, 3);
  assert.deepEqual(archive.persons_log.records, [], 'projection preserves the input archive');
});

test('native archive exports death-related personal events 47, 48, and 49 in writer order', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const event = (eventId, ownerId, relationCode, sourcePersonId, sequence, overrides = {}) => ({
    eventId,
    relatedPersonId: ownerId,
    relationCode,
    sourcePersonId,
    nativeYearKnown: true,
    nativeYear: 43,
    payloadOffset: 1,
    nativeInputPayload: [43, eventId, relationCode, sourcePersonId],
    nativeHistorySequence: sequence,
    ...overrides,
  });
  const events = [
    event(49, 32, 5, 10, 9),
    event(47, 30, 3, 10, 7),
    event(48, 31, -1, 10, 8),
    event(47, 33, 3, 10, 10, { relatedPersonId: 32 }),
    event(48, 34, 6, 10, 11),
    event(49, 35, 5, -1, 12),
  ];
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: events.map((history, index) => ({
      id: [32, 30, 31, 33, 34, 35][index],
      nativeHistoryEvents: [history],
    })),
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [30, 43, 47, 3, 10] },
    { re: [31, 43, 48, -1, 10] },
    { re: [32, 43, 49, 5, 10] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['1:0', '2:0', '0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['3:0', '4:0', '5:0']);
  for (const [index, eventId] of [47, 48, 49].entries()) {
    const decoded = nativeArchivePersonalHistoryRecord(projection.archive.persons_log.records[index]);
    assert.equal(decoded?.eventId, eventId);
    assert.equal(decoded?.relationCode, [3, -1, 5][index]);
    assert.equal(decoded?.sourcePersonId, 10);
    const display = nativePersonHistoryDisplay(decoded, {
      people: [{ id: 10, name: '故人' }],
      includeYearPrefix: true,
    });
    assert.equal(display?.eventId, eventId);
    assert.equal(display?.sourcePersonResolved, true);
    assert.equal(display?.nativeOutputSegments[1], '故人');
    assert.match(display?.text ?? '', /^第43年 因/);
  }

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(roundTrip.tables.persons_log.records.map((row) => (
    nativeArchivePersonalHistoryRecord(row)?.eventId
  )), [47, 48, 49]);
  assert.deepEqual(archive.persons_log.records, [], 'projection preserves the input archive');
});

test('native archive exports event-70 return history with captured year and writer order', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const event70 = (sourcePersonId, candidatePersonId, nativeYear, nativeHistorySequence, overrides = {}) => ({
    eventId: 70,
    relatedPersonId: sourcePersonId,
    payloadOffset: 1,
    payload: [70, candidatePersonId, sourcePersonId],
    nativeInputPayload: [nativeYear, 70, candidatePersonId, sourcePersonId],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear,
    nativeHistorySequence,
    season: `第${nativeYear}年`,
    ...overrides,
  });
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 10, nativeHistoryEvents: [event70(10, 20, 10, 9)] },
      { id: 12, nativeHistoryEvents: [event70(12, 21, 9, 8)] },
      { id: 30, nativeHistoryEvents: [event70(30, 31, 8, 10, { relatedPersonId: 31 })] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [12, 9, 70, 21, 12] },
    { re: [10, 10, 70, 20, 10] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['1:0', '0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['2:0']);
  const decoded = projection.archive.persons_log.records.map((row) => nativeArchivePersonalHistoryRecord(row));
  assert.deepEqual(decoded.map(({ nativeInputPayload }) => nativeInputPayload), [
    [9, 70, 21, 12], [10, 70, 20, 10],
  ]);
  assert.equal(isValidNativePersonHistoryRecord(decoded[0]), true,
    'the imported archive adapter keeps its native history-owner/candidate roles save-valid');
  const display = nativePersonHistoryDisplay(decoded[1], {
    people: [{ id: 20, name: '候選門人' }, { id: 10, name: '歸返門人' }],
    includeYearPrefix: true,
  });
  assert.equal(display?.eventId, 70);
  assert.deepEqual(display?.nativeOutputSegments.slice(0, 2), ['第10年 ', '候選門人']);
  assert.equal(display?.nativeOutputSegments[3], '歸返門人');

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(roundTrip.tables.persons_log.records.map((row) => (
    nativeArchivePersonalHistoryRecord(row)?.eventId
  )), [70, 70]);
  assert.deepEqual(archive.persons_log.records, [], 'projection preserves the imported archive');
});

test('native archive exports event-69 return history with the native year prefix', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const event69 = (nativeYear, nativeHistorySequence, overrides = {}) => ({
    eventId: 69,
    payloadOffset: 1,
    payload: [69],
    nativeInputPayload: [nativeYear, 69],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear,
    nativeHistorySequence,
    season: `第${nativeYear}年`,
    ...overrides,
  });
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 20, nativeHistoryEvents: [event69(9, 4)] },
      { id: 10, nativeHistoryEvents: [event69(8, 3)] },
      { id: 30, nativeHistoryEvents: [event69(7, 5, { nativeInputPayload: [0, 69] })] },
      { id: 40, nativeHistoryEvents: [event69(6, undefined)] },
      { id: 50, nativeHistoryEvents: [event69(5, 6, { nativeYearKnown: false })] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [10, 8, 69] },
    { re: [20, 9, 69] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['1:0', '0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['2:0', '3:0', '4:0']);
  const decoded = projection.archive.persons_log.records.map((row) => (
    nativeArchivePersonalHistoryRecord(row)
  ));
  assert.ok(decoded.every((record) => isValidNativePersonHistoryRecord(record)));
  assert.deepEqual(decoded.map(({ nativeInputPayload, nativeYear }) => [nativeInputPayload, nativeYear]), [
    [[8, 69], 8],
    [[9, 69], 9],
  ]);
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [10, 0x80000000, 69] }), null,
    'native event-69 years are signed Int32 values');
  assert.match(nativePersonHistoryDisplay(decoded[0])?.text ?? '', /^第8年 /);

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(roundTrip.tables.persons_log.records.map((row) => (
    nativeArchivePersonalHistoryRecord(row)?.eventId
  )), [69, 69]);
  assert.deepEqual(archive.persons_log.records, [], 'projection preserves the imported archive');
});

test('native archive exports auto-recruitment personal events 51, 52, and 53 in callback order', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const history = (eventId, payload, nativeYear, nativeHistorySequence) => ({
    eventId,
    payload,
    payloadOffset: 1,
    nativeInputPayload: [nativeYear, ...payload],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear,
    nativeHistorySequence,
    season: `第${nativeYear}年`,
  });
  const sourceArchive = structuredClone(archive);
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 4, nativeHistoryEvents: [
        history(52, [52, 4, 7], 43, 8),
        history(53, [53, 4, 9], 44, 10),
        history(52, [52, 5, 10], 44, 11),
      ] },
      { id: 7, nativeHistoryEvents: [history(51, [51, 22, 4], 43, 9)] },
      { id: 5, nativeHistoryEvents: [history(51, [51, 18, 5], 43, 12)] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [4, 43, 52, 4, 7] },
    { re: [7, 43, 51, 22, 4] },
    { re: [4, 44, 53, 4, 9] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['0:0', '1:0', '0:1']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['0:2', '2:0']);
  const decoded = projection.archive.persons_log.records.map((row) => (
    nativeArchivePersonalHistoryRecord(row)
  ));
  assert.deepEqual(decoded.map(({ eventId, nativeYear, payload }) => [eventId, nativeYear, payload]), [
    [52, 43, [52, 4, 7]],
    [51, 43, [51, 22, 4]],
    [53, 44, [53, 4, 9]],
  ]);

  const people = [
    { id: 4, name: '恩人甲' },
    { id: 7, name: '新門人乙' },
    { id: 9, name: '被拒丙' },
  ];
  const displays = decoded.map((record) => nativePersonHistoryDisplay(record, { people, includeYearPrefix: true }));
  assert.equal(displays[0]?.eventId, 52);
  assert.ok(displays[0]?.nativeOutputSegments.includes('新門人乙'));
  assert.ok(displays[0]?.nativeOutputSegments.includes('恩人甲'));
  assert.equal(displays[1]?.eventId, 51);
  assert.equal(displays[1]?.callerPersonResolved, true);
  assert.ok(displays[1]?.nativeOutputSegments.includes('恩人甲'));
  assert.equal(displays[2]?.eventId, 53);
  assert.equal(displays[2]?.createdPersonResolved, true);
  assert.equal(displays[2]?.callerPersonResolved, true);

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(roundTrip.tables.persons_log.records.map((row) => (
    nativeArchivePersonalHistoryRecord(row)?.eventId
  )), [52, 51, 53]);
  assert.deepEqual(archive, sourceArchive, 'projection keeps the source archive immutable');
});

test('native archive exports event-58 personal history only for its selected-person owner', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const record = (sequence, overrides = {}) => ({
    eventId: 58,
    payload: [58, 41, 4, 42],
    payloadOffset: 1,
    nativeInputPayload: [7, 58, 41, 4, 42],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 7,
    nativeHistorySequence: sequence,
    season: '第8年2月中旬',
    ...overrides,
  });
  const sourceArchive = structuredClone(archive);
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 41, nativeHistoryEvents: [record(3)] },
      { id: 42, nativeHistoryEvents: [record(4, {
        payload: [58, 41, 4, 42],
        nativeInputPayload: [7, 58, 41, 4, 42],
      })] },
      { id: 43, nativeHistoryEvents: [record(undefined, {
        payload: [58, 43, 5, 42],
        nativeInputPayload: [7, 58, 43, 5, 42],
      })] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [41, 7, 58, 41, 4, 42] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['1:0', '2:0']);
  const decoded = nativeArchivePersonalHistoryRecord(projection.archive.persons_log.records[0]);
  assert.deepEqual(decoded?.nativeInputPayload, [7, 58, 41, 4, 42]);
  assert.equal(decoded?.selectedPersonId, 41);
  assert.equal(decoded?.expiringPersonId, 42);
  const display = nativePersonHistoryDisplay(decoded, {
    people: [{ id: 41, name: '雲青' }, { id: 42, name: '陸知遠' }],
  });
  assert.equal(display?.selectedPersonResolved, true);
  assert.equal(display?.expiringPersonResolved, true);
  assert.deepEqual(display?.segments.slice(1, 4), ['雲青', '對妙音門的', '陸知遠']);

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.equal(nativeArchivePersonalHistoryRecord(roundTrip.tables.persons_log.records[0])?.eventId, 58);
  assert.deepEqual(archive, sourceArchive, 'projection keeps the source archive immutable');
});

test('native archive exports lifespan-pill event 93 to the owning person in sequence order', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const history = (sequence, overrides = {}) => ({
    eventId: 93,
    payload: [93],
    payloadOffset: 1,
    nativeInputPayload: [9, 93],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 9,
    nativeHistorySequence: sequence,
    season: '第10年2月中旬',
    ...overrides,
  });
  const sourceArchive = structuredClone(archive);
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 41, nativeHistoryEvents: [history(4)] },
      { id: 42, nativeHistoryEvents: [history(3)] },
      { id: 43, nativeHistoryEvents: [history(undefined)] },
      { id: 44, nativeHistoryEvents: [history(5, { payload: [93, 1], nativeInputPayload: [9, 93, 1] })] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [42, 9, 93] },
    { re: [41, 9, 93] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['1:0', '0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['2:0', '3:0']);
  const decoded = projection.archive.persons_log.records.map((row) => nativeArchivePersonalHistoryRecord(row));
  assert.ok(decoded.every((record) => record?.nativeYear === 9
    && JSON.stringify(record.nativeInputPayload) === JSON.stringify([9, 93])
    && isValidNativePersonHistoryRecord(record)));
  assert.equal(nativePersonHistoryDisplay(decoded[0], { people: [{ id: 42, name: '掌門' }] })?.eventId, 93);

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(archive, sourceArchive, 'projection keeps the source archive immutable');
});

test('native archive exports tag-12 survival event 97 with its captured year and unique writer order', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const history = (sequence, overrides = {}) => ({
    eventId: 97,
    payload: [97],
    payloadOffset: 1,
    nativeInputPayload: [9, 97],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 9,
    nativeHistorySequence: sequence,
    season: '第10年2月中旬',
    ...overrides,
  });
  const sourceArchive = structuredClone(archive);
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 41, nativeHistoryEvents: [history(4)] },
      { id: 42, nativeHistoryEvents: [history(3)] },
      { id: 43, nativeHistoryEvents: [history(5, { nativeHistorySequence: undefined })] },
      { id: 44, nativeHistoryEvents: [history(6, { nativeYearKnown: false, nativeYear: null })] },
      { id: 45, nativeHistoryEvents: [history(7, { payload: [97, 1], nativeInputPayload: [9, 97, 1] })] },
      { id: 46, nativeHistoryEvents: [history(8)] },
      { id: 47, nativeHistoryEvents: [history(8)] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [42, 9, 97] },
    { re: [41, 9, 97] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['1:0', '0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['2:0', '3:0', '4:0', '5:0', '6:0']);
  const decoded = projection.archive.persons_log.records.map((row) => nativeArchivePersonalHistoryRecord(row));
  assert.ok(decoded.every((record) => record?.eventId === 97
    && record.nativeYear === 9
    && JSON.stringify(record.nativeInputPayload) === JSON.stringify([9, 97])
    && isValidNativePersonHistoryRecord(record)));
  const display = nativePersonHistoryDisplay(decoded[0], { people: [{ id: 42, name: '渡劫弟子' }] });
  assert.equal(display?.eventId, 97);
  assert.equal(display?.text, '渡劫失敗，險些身死，幸好提前做足了準備，重傷保命');

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(archive, sourceArchive, 'projection keeps the source archive immutable');
});

test('native archive exports combat tag-12 event 102 with its writer sequence and captured year', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const history = (sequence, overrides = {}) => ({
    eventId: 102,
    payload: [102],
    payloadOffset: 1,
    nativeInputPayload: [9, 102],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 9,
    nativeHistorySequence: sequence,
    season: '第10年2月中旬',
    ...overrides,
  });
  const sourceArchive = structuredClone(archive);
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 41, nativeHistoryEvents: [history(4)] },
      { id: 42, nativeHistoryEvents: [history(3)] },
      { id: 43, nativeHistoryEvents: [history(undefined)] },
      { id: 44, nativeHistoryEvents: [history(6, { nativeYearKnown: false, nativeYear: null })] },
      { id: 45, nativeHistoryEvents: [history(7, { payload: [102, 1], nativeInputPayload: [9, 102, 1] })] },
      { id: 46, nativeHistoryEvents: [history(8)] },
      { id: 47, nativeHistoryEvents: [history(8)] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [42, 9, 102] },
    { re: [41, 9, 102] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['1:0', '0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['2:0', '3:0', '4:0', '5:0', '6:0']);
  const decoded = projection.archive.persons_log.records.map((row) => nativeArchivePersonalHistoryRecord(row));
  assert.ok(decoded.every((record) => record?.eventId === 102
    && record.nativeYearKnown === true
    && record.nativeYear === 9
    && JSON.stringify(record.nativeInputPayload) === JSON.stringify([9, 102])
    && isValidNativePersonHistoryRecord(record)));
  assert.equal(nativePersonHistoryDisplay(decoded[0])?.text,
    '第9年 在剿除魔修時險些被魔修殺死，幸好早做準備，重傷逃出');

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(archive, sourceArchive, 'projection keeps the source archive immutable');
});

test('native archive exports event-54 creation-conflict history for its source owner', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const history = (sourcePersonId, sequence, familyCode = 5) => ({
    eventId: 54,
    payload: [54, familyCode, 20],
    payloadOffset: 1,
    nativeInputPayload: [9, 54, familyCode, 20],
    sourcePersonId,
    createdPersonId: 20,
    familyCode,
    personId: 20,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 9,
    nativeHistorySequence: sequence,
    season: '第10年2月中旬',
  });
  const sourceArchive = structuredClone(archive);
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 10, nativeHistoryEvents: [history(10, 4)] },
      { id: 12, nativeHistoryEvents: [history(10, 5)] },
      { id: 13, nativeHistoryEvents: [history(13, undefined)] },
      { id: 14, nativeHistoryEvents: [history(14, 6, 7)] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [{ re: [10, 9, 54, 5, 20] }]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['1:0', '2:0', '3:0']);
  const decoded = nativeArchivePersonalHistoryRecord(projection.archive.persons_log.records[0]);
  assert.equal(isValidNativePersonHistoryRecord(decoded), true);
  const display = nativePersonHistoryDisplay(decoded, { people: [{ id: 20, name: '新客' }] });
  assert.equal(display?.eventId, 54);
  assert.equal(display?.personId, 20);
  assert.equal(display?.familyCode, 5);

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(archive, sourceArchive, 'projection keeps the source archive immutable');
});

test('native archive exports event-56 injury history for its victim owner', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const history = (sequence, payload = [56, 20, 5, 10]) => ({
    eventId: 56,
    payload,
    payloadOffset: 1,
    nativeInputPayload: [9, ...payload],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 9,
    nativeHistorySequence: sequence,
    season: '第10年2月中旬',
  });
  const sourceArchive = structuredClone(archive);
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 20, nativeHistoryEvents: [history(4)] },
      { id: 21, nativeHistoryEvents: [history(5)] },
      { id: 22, nativeHistoryEvents: [history(undefined)] },
      { id: 23, nativeHistoryEvents: [history(6, [56, 20, 8, 10])] },
      { id: 24, nativeHistoryEvents: [history(7, [56, 24, 5, 24])] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [{ re: [20, 9, 56, 20, 5, 10] }]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['1:0', '2:0', '3:0', '4:0']);
  const decoded = nativeArchivePersonalHistoryRecord(projection.archive.persons_log.records[0]);
  assert.equal(isValidNativePersonHistoryRecord(decoded), true);
  const display = nativePersonHistoryDisplay(decoded, {
    people: [{ id: 20, name: '受傷者' }, { id: 10, name: '攻擊者' }],
  });
  assert.equal(display?.eventId, 56);
  assert.equal(display?.victimPersonId, 20);
  assert.equal(display?.attackerPersonId, 10);

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(archive, sourceArchive, 'projection keeps the source archive immutable');
});

test('native archive exports event-57 personal history by receiver owner and sequence', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const history = (sequence, payload) => ({
    eventId: 57,
    payload,
    payloadOffset: 1,
    nativeInputPayload: [9, ...payload],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 9,
    nativeHistorySequence: sequence,
    season: '第10年2月中旬',
  });
  const sourceArchive = structuredClone(archive);
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 43, nativeHistoryEvents: [history(5, [57, 43, 7, 41, 4, 9])] },
      { id: 41, nativeHistoryEvents: [history(4, [57, 42, -1, 2, 0, 31])] },
      { id: 44, nativeHistoryEvents: [history(undefined, [57, 44, 1, 5, 0, 31])] },
      { id: 45, nativeHistoryEvents: [history(6, [57, 45, 8, 5, 0, 31])] },
      { id: 46, nativeHistoryEvents: [history(7, [57, 46, 1, -1, 0, 31])] },
      { id: 47, nativeHistoryEvents: [history(8, [57, 47, 1, 5, 0, 31])] },
      { id: 48, nativeHistoryEvents: [history(8, [57, 48, 1, 5, 0, 31])] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [41, 9, 57, 42, -1, 2, 0, 31] },
    { re: [43, 9, 57, 43, 7, 41, 4, 9] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['1:0', '0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['2:0', '3:0', '4:0', '5:0', '6:0']);
  const decoded = projection.archive.persons_log.records.map((row) => (
    nativeArchivePersonalHistoryRecord(row)
  ));
  assert.ok(decoded.every((record) => isValidNativePersonHistoryRecord(record)));
  assert.deepEqual(decoded.map(({ namePersonId, familyCode, infoPersonId, equipmentCategoryId, equipmentId }) => (
    [namePersonId, familyCode, infoPersonId, equipmentCategoryId, equipmentId]
  )), [
    [42, -1, 2, 0, 31],
    [43, 7, 41, 4, 9],
  ]);

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(archive, sourceArchive, 'projection keeps the source archive immutable');
});

test('native archive decodes and renders event-67 personal history from its year-prefixed row', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const history = (sequence, overrides = {}) => ({
    eventId: 67,
    payload: [67],
    payloadOffset: 1,
    nativeInputPayload: [9, 67],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 9,
    nativeHistorySequence: sequence,
    season: '第10年2月中旬',
    ...overrides,
  });
  const sourceArchive = structuredClone(archive);
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 21, nativeHistoryEvents: [history(4)] },
      { id: 22, nativeHistoryEvents: [history(undefined)] },
      { id: 23, nativeHistoryEvents: [history(5, {
        payload: [67, 1], nativeInputPayload: [9, 67, 1],
      })] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [{ re: [21, 9, 67] }]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['1:0', '2:0']);
  assert.equal(isValidNativePersonHistoryRecord(history(4)), true);
  const decoded = nativeArchivePersonalHistoryRecord(projection.archive.persons_log.records[0]);
  assert.equal(decoded?.historyPersonId, 21);
  assert.deepEqual(decoded?.nativeInputPayload, [9, 67]);
  const display = nativePersonHistoryDisplay(decoded);
  assert.equal(display?.text, '第9年 在外遊歷時不知所蹤，宗門內魂燈未滅，想來至少尚在人間');
  assert.deepEqual(display?.nativeOutputSegments, [display?.text]);

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(archive, sourceArchive, 'projection keeps the source archive immutable');
});

test('native archive exports event-59 personal history to the selected friend owner', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const history = {
    eventId: 59,
    payloadOffset: 1,
    payload: [59, 4, 10, 20, 120, 0],
    nativeInputPayload: [35, 59, 4, 10, 20, 120, 0],
    nativeYearKnown: true,
    nativeYear: 35,
    nativeHistorySequence: 8,
    sourcePersonId: 10,
    targetPersonId: 20,
    relatedPersonId: 20,
    fami: 4,
    compensationAmount: 120,
    compensationDisplayFlag: 0,
  };
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [{ id: 20, nativeHistoryEvents: [history] }],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [20, 35, 59, 4, 10, 20, 120, 0] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], []);
  assert.equal(nativeArchivePersonalHistoryRecord(projection.archive.persons_log.records[0])?.eventId, 59);

  const invalidProjection = projectNativeDeadPersonArchive(archive, {
    disciples: [{ id: 21, nativeHistoryEvents: [{ ...history, targetPersonId: 21, relatedPersonId: 21 }] }],
  });
  assert.deepEqual(invalidProjection.archive.persons_log.records, []);
  assert.deepEqual([...invalidProjection.skippedPersonalHistoryRows], ['0:0']);
});

test('native archive exports event-143/144 personal history in source-then-candidate writer order', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const history = (eventId, sequence) => ({
    eventId,
    payload: [eventId, 22, 11],
    payloadOffset: 1,
    nativeInputPayload: [9, eventId, 22, 11],
    candidatePersonId: 22,
    sourcePersonId: 11,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 9,
    nativeHistorySequence: sequence,
    season: '第10年2月中旬',
  });
  const sourceArchive = structuredClone(archive);
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 11, nativeHistoryEvents: [history(143, 0), history(144, 2)] },
      { id: 22, nativeHistoryEvents: [history(143, 1), history(144, 3)] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [11, 9, 143, 22, 11] },
    { re: [22, 9, 143, 22, 11] },
    { re: [11, 9, 144, 22, 11] },
    { re: [22, 9, 144, 22, 11] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['0:0', '1:0', '0:1', '1:1']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], []);
  const decoded = projection.archive.persons_log.records.map((row) => (
    nativeArchivePersonalHistoryRecord(row)
  ));
  assert.ok(decoded.every((record) => isValidNativePersonHistoryRecord(record)));

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(archive, sourceArchive, 'projection keeps the source archive immutable');
});

test('native archive exports event-91/92 partner-breakthrough personal history in writer order', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const history = (eventId, tagId, sequence) => ({
    eventId,
    payload: [eventId, 11, tagId, 22],
    payloadOffset: 1,
    nativeInputPayload: [9, eventId, 11, tagId, 22],
    sourcePersonId: 11,
    partnerPersonId: 22,
    tagId,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 9,
    nativeHistorySequence: sequence,
    season: '第10年2月中旬',
  });
  const sourceArchive = structuredClone(archive);
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 11, nativeHistoryEvents: [history(91, 18, 0), history(92, 17, 2)] },
      { id: 22, nativeHistoryEvents: [history(91, 18, 1), history(92, 17, 3)] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [11, 9, 91, 11, 18, 22] },
    { re: [22, 9, 91, 11, 18, 22] },
    { re: [11, 9, 92, 11, 17, 22] },
    { re: [22, 9, 92, 11, 17, 22] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['0:0', '1:0', '0:1', '1:1']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], []);
  const decoded = projection.archive.persons_log.records.map((row) => (
    nativeArchivePersonalHistoryRecord(row)
  ));
  assert.ok(decoded.every((record) => isValidNativePersonHistoryRecord(record)));

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(archive, sourceArchive, 'projection keeps the source archive immutable');
});

test('native archive exports event-55 equipment gift history for its recipient owner', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const history = (sequence, payload = [55, 5, 10, 20, 2, 42]) => ({
    eventId: 55,
    payload,
    payloadOffset: 1,
    nativeInputPayload: [9, ...payload],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 9,
    nativeHistorySequence: sequence,
    season: '第10年2月中旬',
  });
  const sourceArchive = structuredClone(archive);
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 20, nativeHistoryEvents: [history(4)] },
      { id: 21, nativeHistoryEvents: [history(5)] },
      { id: 22, nativeHistoryEvents: [history(undefined)] },
      { id: 23, nativeHistoryEvents: [history(6, [55, 8, 10, 20, 2, 42])] },
      { id: 24, nativeHistoryEvents: [history(7, [55, -1, 10, 24, 5, 42])] },
      { id: 25, nativeHistoryEvents: [history(8, [55, 5, 25, 25, 2, 42])] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [{ re: [20, 9, 55, 5, 10, 20, 2, 42] }]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['1:0', '2:0', '3:0', '4:0', '5:0']);
  const decoded = nativeArchivePersonalHistoryRecord(projection.archive.persons_log.records[0]);
  assert.equal(isValidNativePersonHistoryRecord(decoded), true);
  const display = nativePersonHistoryDisplay(decoded, {
    people: [{ id: 10, name: '贈送者' }, { id: 20, name: '受贈者' }],
    equipment: [{ categoryId: 2, nativeId: 42, _name: '法寶' }],
  });
  assert.equal(display?.eventId, 55);
  assert.equal(display?.infoPersonId, 10);
  assert.equal(display?.namePersonId, 20);
  assert.equal(display?.equipmentId, 42);

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(archive, sourceArchive, 'projection keeps the source archive immutable');
});

test('native archive skips event-55 history that references local equipment without a native row', () => {
  const item = { id: 20000, categoryId: 0, nativeId: null, name: '合成贈禮' };
  const event = {
    eventId: 55,
    payload: [55, 5, 10, 20, 0, item.id],
    payloadOffset: 1,
    nativeInputPayload: [9, 55, 5, 10, 20, 0, item.id],
    nativeYearKnown: true,
    nativeYear: 9,
    nativeHistorySequence: 4,
  };
  const archive = {
    livepersons_n_value: {
      format: 'bare-json-sequence',
      records: [{ id: 20, _live: true, equip: [-1, -1, -1, -1, -1] }],
      recordEncodings: ['json-string'],
    },
    deadpersons_n_value: { format: 'bare-json-sequence', records: [], recordEncodings: [] },
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
    equips0_n_value: {
      format: 'bare-json-sequence', records: [{ id: 77, _owner: -1 }], recordEncodings: ['json-string'],
    },
  };
  const sourceArchive = structuredClone(archive);
  const sourceItem = structuredClone(item);
  const sourceEvent = structuredClone(event);
  const game = {
    disciples: [{
      id: 20,
      alive: true,
      nativeImportedRecord: { id: 20, _live: true, equip: [-1, -1, -1, -1, -1] },
      equipmentIds: [null, null, null, null, null],
      nativeEquipmentSlotsKnown: [true, true, true, true, true],
      nativeHistoryEvents: [event],
    }],
    equipment: [item],
  };

  const projection = projectNativeDeadPersonArchive(archive, game);

  assert.deepEqual(projection.archive.persons_log.records, [], 'do not append a reference without its native equipment row');
  assert.deepEqual([...projection.projectedPersonalHistoryRows], []);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['0:0']);
  assert.deepEqual(game.equipment[0], sourceItem, 'the local equipment remains available in the local game state');
  assert.deepEqual(game.disciples[0].nativeHistoryEvents[0], sourceEvent, 'the local event55 history remains available');
  assert.deepEqual(archive, sourceArchive, 'projection does not mutate the source archive');
});

test('native archive maps event-55 local equipment references only through a projected native row', () => {
  const sourcePerson = { id: 20, _live: true, equip: [-1, -1, -1, -1, -1] };
  const item = {
    id: 31, nativeId: 10003, nativeSaveRecordProjectable: true,
    categoryId: 2, nativeType1: 3, level: 1, maker: 20, nativeOwner: 20,
    name: '宙階鞋·青雲', soulname: '雲', soul: 0,
    onchange: false, soulb: false, tempcan: false, mar: false,
    effects: [0, 0, 2, 3, 0, 0, 0, 0, 0.5, -0.05, 1],
    nativeConditions: {
      c0: [1, 1], c1: [2, 2, 1, 1, 1, 1, 1, 1],
      c2: Array(8).fill(1), c3: Array(9).fill(1), c4: Array(6).fill(1),
    },
    facekey: [], facevalue: [],
  };
  const event = {
    eventId: 55,
    payload: [55, 5, 10, 20, 2, item.id],
    payloadOffset: 1,
    nativeInputPayload: [9, 55, 5, 10, 20, 2, item.id],
    nativeYearKnown: true,
    nativeYear: 9,
    nativeHistorySequence: 4,
  };
  const archive = {
    livepersons_n_value: {
      format: 'bare-json-sequence', records: [sourcePerson], recordEncodings: ['json-string'],
    },
    deadpersons_n_value: { format: 'bare-json-sequence', records: [], recordEncodings: [] },
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
    equips2_n_value: {
      format: 'bare-json-sequence', records: [{ id: 22, _owner: -1 }], recordEncodings: ['json-string'],
    },
    equips2_face: {
      format: 'bare-json-sequence', records: [{ re: equipmentFaceVector(22) }], recordEncodings: ['json-string'],
    },
  };
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [{
      id: 20,
      alive: true,
      nativeImportedRecord: { ...sourcePerson },
      equipmentIds: [null, null, item.id, null, null],
      nativeEquipmentSlotsKnown: [false, false, true, false, false],
      nativeHistoryEvents: [event],
    }],
    equipment: [item],
  });

  assert.deepEqual([...projection.projectedNewEquipmentKeys], ['2:10003']);
  assert.deepEqual([...projection.skippedNewEquipmentKeys], []);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], []);
  assert.equal(projection.archive.equips2_n_value.records[1].id, 10003,
    'the native equipment row is exported under its authoritative ID');
  assert.deepEqual(projection.archive.livepersons_n_value.records[0].equip, [-1, -1, 10003, -1, -1]);
  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [20, 9, 55, 5, 10, 20, 2, 10003] },
  ], 'event55 points at the same native equipment row, not the local runtime ID');
});

test('native archive exports event-65 rescued-person history in writer order', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const record = (sequence, payload = [65, 4, 42]) => ({
    eventId: 65,
    payload,
    payloadOffset: 1,
    nativeInputPayload: [7, ...payload],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 7,
    nativeHistorySequence: sequence,
    season: '第8年2月中旬',
  });
  const sourceArchive = structuredClone(archive);
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 41, nativeHistoryEvents: [record(5)] },
      { id: 42, nativeHistoryEvents: [record(6)] },
      { id: 43, nativeHistoryEvents: [record(undefined, [65, -1, 42])] },
      { id: 44, nativeHistoryEvents: [record(4, [65, -1, 42])] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [44, 7, 65, -1, 42] },
    { re: [41, 7, 65, 4, 42] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['3:0', '0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['1:0', '2:0']);
  const decoded = projection.archive.persons_log.records.map((row) => (
    nativeArchivePersonalHistoryRecord(row)
  ));
  assert.ok(decoded.every((record) => isValidNativePersonHistoryRecord(record)),
    'both family branches produce history records accepted by native save import');
  assert.deepEqual(decoded.map(({ eventId, historyPersonId, familyCode, rescuedById }) => (
    [eventId, historyPersonId, familyCode, rescuedById]
  )), [
    [65, 44, -1, 42],
    [65, 41, 4, 42],
  ]);
  const display = nativePersonHistoryDisplay(decoded[1], {
    people: [{ id: 41, name: '受救者' }, { id: 42, name: '救援者' }],
  });
  assert.equal(display?.rescuedById, 42);
  assert.equal(display?.rescuedByResolved, true);
  assert.ok(display?.nativeOutputSegments.includes('救援者'));

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(archive, sourceArchive, 'projection keeps the source archive immutable');
});

test('native archive exports adday event-66 personal history with its mapped writer payload', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const sourceArchive = structuredClone(archive);
  const event66 = {
    eventId: 66,
    payload: [66, -1, 1],
    payloadOffset: 1,
    nativeInputPayload: [7, 66, -1, 1],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 7,
    nativeHistorySequence: 10,
    historyPersonId: 2,
    sourcePersonId: 1,
    season: '第8年2月中旬',
  };
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [{ id: 2, nativeHistoryEvents: [event66] }],
  });

  assert.deepEqual(projection.archive.persons_log.records, [{ re: [2, 7, 66, -1, 1] }]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], []);
  const decoded = nativeArchivePersonalHistoryRecord(projection.archive.persons_log.records[0]);
  assert.equal(isValidNativePersonHistoryRecord(decoded), true);
  assert.deepEqual(decoded.nativeInputPayload, [7, 66, -1, 1]);
  assert.deepEqual(archive, sourceArchive, 'projection keeps the source archive immutable');
});

test('native archive retains raw lifespan-pill relationship event 147 rows in writer order', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const history = (sequence) => ({
    eventId: 147,
    payload: [147, 10, 20],
    payloadOffset: 1,
    nativeInputPayload: [43, 147, 10, 20],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 43,
    nativeHistorySequence: sequence,
    season: '第44年2月中旬',
  });
  const sourceArchive = structuredClone(archive);
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 10, nativeHistoryEvents: [history(8)] },
      { id: 20, nativeHistoryEvents: [history(9)] },
      { id: 21, nativeHistoryEvents: [history(10)] },
      { id: 22, nativeHistoryEvents: [history(undefined)] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [10, 43, 147, 10, 20] },
    { re: [20, 43, 147, 10, 20] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['0:0', '1:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['2:0', '3:0']);
  const decoded = projection.archive.persons_log.records.map((row) => nativeArchivePersonalHistoryRecord(row));
  assert.ok(decoded.every((record) => isValidNativePersonHistoryRecord(record)));
  assert.deepEqual(decoded.map(({ eventId, historyPersonId, relatedPersonId, pillUserId, partnerId }) => (
    [eventId, historyPersonId, relatedPersonId, pillUserId, partnerId]
  )), [
    [147, 10, 20, 10, 20],
    [147, 20, 10, 10, 20],
  ]);
  const display = nativePersonHistoryDisplay(decoded[0], {
    people: [{ id: 10, name: '服藥者' }, { id: 20, name: '道侶' }],
  });
  assert.deepEqual(display?.nativeOutputSegments, [
    '第43年 ',
    '服藥者',
    '從長久的沉眠中醒來，發現自己的道侶',
    '道侶',
    '已經另覓他人，一番傷心之後決定放手，去尋找屬於自己的人生',
  ]);

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(archive, sourceArchive, 'projection keeps the source archive immutable');
});

test('native archive projects event-139 handover history using the captured archive year', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const history = (sequence, overrides = {}) => ({
    eventId: 139,
    payload: [139],
    payloadOffset: 1,
    nativeInputPayload: [0, 139],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 9,
    nativeHistorySequence: sequence,
    season: '第10年2月中旬',
    ...overrides,
  });
  const sourceArchive = structuredClone(archive);
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 10, nativeHistoryEvents: [history(4)] },
      { id: 20, nativeHistoryEvents: [history(3)] },
      { id: 30, nativeHistoryEvents: [history(undefined)] },
      { id: 40, nativeHistoryEvents: [history(6, { nativeYearKnown: false, nativeYear: null })] },
      { id: 50, nativeHistoryEvents: [history(7, { nativeInputPayload: [0, 138] })] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [20, 9, 139] },
    { re: [10, 9, 139] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['1:0', '0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['2:0', '3:0', '4:0']);
  const decoded = projection.archive.persons_log.records.map((row) => nativeArchivePersonalHistoryRecord(row));
  assert.ok(decoded.every((record) => record?.eventId === 139 && record.nativeYear === 9));
  assert.equal(nativePersonHistoryDisplay(decoded[0])?.text, '第9年 成為新的掌門');

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(archive, sourceArchive, 'projection keeps the source archive immutable');
});

test('native archive exports event-142 equipment-gift histories in source-then-recipient order', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const history = (sequence) => ({
    eventId: 142,
    payload: [142, 10, 11, 3, 42],
    payloadOffset: 1,
    nativeInputPayload: [9, 142, 10, 11, 3, 42],
    sourcePersonId: 10,
    recipientPersonId: 11,
    equipmentCategoryId: 3,
    equipmentId: 42,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 9,
    nativeHistorySequence: sequence,
    season: '第10年2月中旬',
  });
  const sourceArchive = structuredClone(archive);
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 11, nativeHistoryEvents: [history(8)] },
      { id: 10, nativeHistoryEvents: [history(7)] },
      { id: 12, nativeHistoryEvents: [history(9)] },
      { id: 13, nativeHistoryEvents: [history(undefined)] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [10, 9, 142, 10, 11, 3, 42] },
    { re: [11, 9, 142, 10, 11, 3, 42] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['1:0', '0:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['2:0', '3:0']);
  const decoded = projection.archive.persons_log.records.map((row) => nativeArchivePersonalHistoryRecord(row));
  assert.ok(decoded.every((record) => isValidNativePersonHistoryRecord(record)));
  assert.deepEqual(decoded.map(({ sourcePersonId, recipientPersonId, equipmentCategoryId, equipmentId }) => (
    [sourcePersonId, recipientPersonId, equipmentCategoryId, equipmentId]
  )), [[10, 11, 3, 42], [10, 11, 3, 42]]);
  const display = nativePersonHistoryDisplay(decoded[0], {
    people: [
      { id: 10, namel: '青', namef: '松', nativeOnStar: true },
      { id: 11, namel: '白', namef: '露' },
    ],
    equipment: [{ categoryId: 3, nativeId: 42, nativeName: '流雲玉佩', nativeNameKnown: true }],
  });
  assert.deepEqual(display?.segments, [
    '第9年 ', '青松★', '對', '白露', '體貼入微關懷備至，贈送了法寶', '流雲玉佩',
  ]);

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(archive, sourceArchive, 'projection keeps the source archive immutable');
});

test('native archive exports both event-148 personal histories in native writer order', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const history = (historyPersonId, sequence, overrides = {}) => ({
    eventId: 148,
    payload: [148, 10, 20],
    payloadOffset: 1,
    nativeInputPayload: [43, 148, 10, 20],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 43,
    nativeHistorySequence: sequence,
    historyPersonId,
    sourcePersonId: 10,
    candidatePersonId: 20,
    season: '第44年2月中旬',
    ...overrides,
  });
  const sourceArchive = structuredClone(archive);
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 10, nativeHistoryEvents: [history(10, 7)] },
      { id: 20, nativeHistoryEvents: [history(20, 8), history(20, undefined)] },
      { id: 21, nativeHistoryEvents: [history(21, 9)] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [10, 43, 148, 10, 20] },
    { re: [20, 43, 148, 10, 20] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['0:0', '1:0']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['1:1', '2:0']);
  const decoded = projection.archive.persons_log.records.map((row) => (
    nativeArchivePersonalHistoryRecord(row)
  ));
  assert.ok(decoded.every((record) => isValidNativePersonHistoryRecord(record)));
  assert.deepEqual(decoded.map(({ historyPersonId, sourcePersonId, candidatePersonId }) => (
    [historyPersonId, sourcePersonId, candidatePersonId]
  )), [
    [10, 10, 20],
    [20, 10, 20],
  ]);
  const personal = nativePersonHistoryDisplay(decoded[1], {
    people: [{ id: 10, namel: '雲', namef: '青', name: '雲青' }, { id: 20, namel: '月', namef: '白', name: '月白' }],
  });
  assert.equal(personal?.eventId, 148);
  assert.equal(personal?.sourcePersonId, 10);
  assert.equal(personal?.candidatePersonId, 20);

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(archive, sourceArchive, 'projection keeps the source archive immutable');
});

test('native archive exports relationship callback histories 35–37 and 78–80 in writer order', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const history = (eventId, payload, nativeYear, nativeHistorySequence) => ({
    eventId,
    payload,
    payloadOffset: 1,
    nativeInputPayload: [nativeYear, ...payload],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear,
    nativeHistorySequence,
    season: `第${nativeYear}年`,
  });
  const sourceArchive = structuredClone(archive);
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 4, nativeHistoryEvents: [
        history(35, [35, 7], 8, 20),
        history(36, [36, 7], 9, 22),
        history(78, [78, 5, 7], 10, 23),
        history(79, [79, -1, 7], 11, 25),
      ] },
      { id: 7, fami: 5, nativeHistoryEvents: [
        history(37, [37, 18, 4], 8, 21),
        history(80, [80, 18, 4], 10, 24),
        history(80, [80, 18, 7], 12, 26),
      ] },
      { id: 9, nativeHistoryEvents: [history(37, [37, 18, 8], 12, undefined)] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [4, 8, 35, 7] },
    { re: [7, 8, 37, 18, 4] },
    { re: [4, 9, 36, 7] },
    { re: [4, 10, 78, 5, 7] },
    { re: [7, 10, 80, 18, 4] },
    { re: [4, 11, 79, -1, 7] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], [
    '0:0', '1:0', '0:1', '0:2', '1:1', '0:3',
  ]);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], ['1:2', '2:0']);
  const decoded = projection.archive.persons_log.records.map((row) => (
    nativeArchivePersonalHistoryRecord(row)
  ));
  assert.deepEqual(decoded.map(({ eventId, nativeYear }) => [eventId, nativeYear]), [
    [35, 8], [37, 8], [36, 9], [78, 10], [80, 10], [79, 11],
  ]);
  const people = [
    { id: 4, name: '掌門甲', fami: 4 },
    { id: 7, name: '客卿乙', fami: 5 },
  ];
  for (const index of [0, 1, 2, 3, 4]) {
    assert.equal(nativePersonHistoryDisplay(decoded[index], { people, sectName: '雲棲宗' })?.eventId,
      decoded[index].eventId);
  }
  const event79NoFamilyDisplay = nativePersonHistoryDisplay(decoded[5], { people, sectName: '雲棲宗' });
  assert.equal(event79NoFamilyDisplay?.eventId, 79,
    'the confirmed no-family formatter branch is available without a family-name resource');
  assert.deepEqual(event79NoFamilyDisplay?.nativeOutputSegments, [
    '第11年 和',
    '客卿乙',
    '日久生情，意欲結為道侶，卻為掌門所阻，心中鬱結，突破機率減少5%',
  ]);

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records);
  assert.deepEqual(roundTrip.tables.persons_log.records.map((row) => (
    nativeArchivePersonalHistoryRecord(row)?.eventId
  )), [35, 37, 36, 78, 80, 79]);
  assert.deepEqual(archive, sourceArchive, 'projection keeps the source archive immutable');
});

test('native archive exports and decodes family-7 adday events 122 and 123 in history order', () => {
  const archive = {
    persons_log: { format: 're-envelope', records: [], recordEncodings: [] },
  };
  const records = [122, 123].map((eventId, index) => ({
    eventId,
    nativeYearKnown: true,
    nativeYear: 43,
    payloadOffset: 1,
    payload: [eventId, 10, 20],
    nativeInputPayload: [43, eventId, 10, 20],
    nativeHistorySequence: 8 + index,
  }));
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [{ id: 10, nativeHistoryEvents: records }],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [10, 43, 122, 10, 20] },
    { re: [10, 43, 123, 10, 20] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], ['0:0', '0:1']);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], []);
  for (const [index, eventId] of [122, 123].entries()) {
    const decoded = nativeArchivePersonalHistoryRecord(projection.archive.persons_log.records[index]);
    assert.equal(decoded?.eventId, eventId);
    assert.equal(decoded?.sourcePersonId, 10);
    assert.equal(decoded?.familySevenFriendId, 20);
    assert.deepEqual(decoded?.nativeInputPayload, [43, eventId, 10, 20]);
  }

  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, 'ab12345678-90ab-cdef-1234-567890abcdef');
  const roundTrip = decodeNativeSaveDirectory(files, 'ab12345678-90ab-cdef-1234-567890abcdef');
  assert.deepEqual(roundTrip.tables.persons_log.records, [
    { re: [10, 43, 122, 10, 20] },
    { re: [10, 43, 123, 10, 20] },
  ]);
  assert.deepEqual(roundTrip.tables.persons_log.records.map((row) => (
    nativeArchivePersonalHistoryRecord(row)?.eventId
  )), [122, 123]);
});

test('native archive skips personal history when its persisted event order is missing or duplicated', () => {
  const archive = { persons_log: { format: 're-envelope', records: [], recordEncodings: [] } };
  const record = (id, sequence) => ({
    id,
    nativeHistoryEvents: [{
      eventId: 125, relationCode: 3, sourcePersonId: 10,
      nativeYearKnown: true, nativeYear: 42, payloadOffset: 1,
      nativeInputPayload: [42, 125, 3, 10],
      ...(sequence === undefined ? {} : { nativeHistorySequence: sequence }),
    }],
  });

  const missing = projectNativeDeadPersonArchive(archive, { disciples: [record(20)] });
  assert.equal(missing.projectedPersonalHistoryRows.size, 0);
  assert.equal(missing.skippedPersonalHistoryRows.size, 1);

  const duplicate = projectNativeDeadPersonArchive(archive, { disciples: [record(20, 4), record(30, 4)] });
  assert.equal(duplicate.projectedPersonalHistoryRows.size, 0);
  assert.equal(duplicate.skippedPersonalHistoryRows.size, 2);
  assert.deepEqual(duplicate.archive.persons_log.records, []);
});

test('native archive skips exile history with unknown payloads or unconfirmed persons_log encoding', () => {
  const event = (overrides = {}) => ({
    eventId: 125,
    relatedPersonId: 20,
    relationCode: 3,
    sourcePersonId: 10,
    nativeYearKnown: true,
    nativeYear: 42,
    payloadOffset: 1,
    nativeInputPayload: [42, 125, 20, 3, 10],
    ...overrides,
  });
  const game = { disciples: [{ id: 20, nativeHistoryEvents: [
    event({ nativeInputPayload: [42, 125, 21, 3, 10] }),
    event({ nativeYearKnown: false, nativeYear: null, nativeInputPayload: undefined, nativeHistorySequence: 4 }),
  ] }] };

  for (const historyTable of [
    { format: 're-envelope', records: [], recordEncodings: [] },
    { format: 'single-json-value', records: [{ re: [1, 2, 3] }], recordEncodings: ['json-string'] },
    { format: 're-envelope', records: [{ re: [1, 2, 3] }], recordEncodings: ['json-value'] },
    { format: 're-envelope', records: [{ re: [1, 2, 3] }] },
  ]) {
    const archive = { persons_log: historyTable };
    const projection = projectNativeDeadPersonArchive(archive, game);
    assert.equal(projection.projectedPersonalHistoryRows.size, 0);
    assert.equal(projection.skippedPersonalHistoryRows.size, 2);
    assert.equal(projection.archive.persons_log, historyTable, 'unknown row encodings and unsupported layouts remain untouched');
  }
});

test('decodes and renders a native event-36 persons_log row through the archive path', () => {
  const historyRecord = nativeArchivePersonalHistoryRecord({ re: [777, 8, 36, 42] });
  assert.equal(historyRecord?.relatedPersonId, 42);
  const display = nativePersonHistoryDisplay(historyRecord, {
    people: [{
      id: 42,
      namel: '雲',
      namef: '青',
      fami: 17,
      nativeOnStar: true,
    }],
  });
  assert.equal(display?.text,
    '第8年 在遊歷時和出身 十萬大山的雲青互通心意，意欲結為道侶，卻因掌門的阻止黯然分離，胸中鬱壘，突破機率減少5%');
  assert.equal(display?.yearSource, 'native-root-ints-year-cache');
  assert.deepEqual(display?.infoPersonReferences, [{ segmentIndex: 1, personId: 42 }]);
});

test('decodes and renders a native event-37 accepted-partner persons_log row through the archive path', () => {
  const historyRecord = nativeArchivePersonalHistoryRecord({ re: [777, 8, 37, 18, 42] });
  assert.deepEqual(historyRecord, {
    eventId: 37,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第8年',
    nativeYearKnown: true,
    nativeYear: 8,
    age: 18,
    partnerPersonId: 42,
    payload: [37, 18, 42],
    payloadOffset: 1,
    nativeInputPayload: [8, 37, 18, 42],
  });
  assert.deepEqual(nativeArchiveHistoryHeader({ re: [777, 8, 37, 18, 42] })
    .personalFormatterResourceBindings.map(({ key }) => key), [
    'event0', 'event1', 'ieventt370', 'name', 'ieventt371', 'homename',
  ]);
  const display = nativePersonHistoryDisplay(historyRecord, {
    people: [{ id: 42, nativeNameParts: { namel: '青', namef: '松' }, nativeOnStar: true }],
    sectName: '雲棲宗',
  });
  assert.equal(display?.text,
    '第8年 18歲時在遊歷中結識了青松★，與之互生情愫，結為了道侶，並以客卿身份搬入了雲棲宗');
});

