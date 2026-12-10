import test from 'node:test';
import assert from 'node:assert/strict';
import {
  createGame,
  NATIVE_FACE_SAVE_QUEUE_LIMIT,
  advanceSeason as nativeAdvanceSeason,
  advanceNativeEvent81Proposal as nativeAdvanceNativeEvent81Proposal,
  isValidGameSave,
  resolveNativeGuestRelationshipProposal as nativeResolveNativeGuestRelationshipProposal,
  resolveNativeRelationshipProposal as nativeResolveNativeRelationshipProposal,
} from '../src/game.mjs';
import { withExplicitTestIntegerRange } from './helpers/native-rng-fixtures.mjs';

function advanceSeason(state, rng) {
  return nativeAdvanceSeason(state, rng === undefined ? undefined : withExplicitTestIntegerRange(rng));
}

function resolveNativeGuestRelationshipProposal(state, outcome, rng) {
  return nativeResolveNativeGuestRelationshipProposal(
    state, outcome, rng === undefined ? undefined : withExplicitTestIntegerRange(rng),
  );
}

function resolveNativeRelationshipProposal(state, outcome, rng) {
  return nativeResolveNativeRelationshipProposal(
    state, outcome, rng === undefined ? undefined : withExplicitTestIntegerRange(rng),
  );
}

function advanceNativeEvent81Proposal(state, source, persons0, rng, reservedPeople) {
  return nativeAdvanceNativeEvent81Proposal(
    state, source, persons0,
    rng === undefined ? undefined : withExplicitTestIntegerRange(rng),
    reservedPeople,
  );
}

function knownPerson(person, sexCode) {
  Object.assign(person, {
    age: 25,
    alive: true,
    fly: false,
    leave: false,
    onevent: false,
    isPet: false,
    guest: false,
    sexCode,
    nativeLevelL: 2,
    nativeJob: 0,
    linggenId: 2,
    masterId: -1,
    partner0: -1,
    partnerId: null,
    nativePartnerKnown: true,
    nativePartner0Known: true,
    nativePar0Known: true,
    nativeEnemy0Known: true,
    fatherId: -1,
    motherId: -1,
    enemy0: -1,
    fami: 1,
    tags: [],
    nativeRelationshipsKnown: true,
    friends: [],
    refriends: [],
    enemies: [],
    childrenIds: [],
  });
  return person;
}

function setup() {
  const state = createGame('event81 測試');
  const source = knownPerson(state.disciples[0], 3);
  const candidate = knownPerson(state.disciples[1], 4);
  const persons0 = [candidate];
  state.pendingNativeRelationshipProposals = [];
  return { state, source, candidate, persons0 };
}

function markEvent81CandidateFieldsKnown(candidate, { fatherId = -1, motherId = -1 } = {}) {
  Object.assign(candidate, {
    nativeRelationshipsKnown: false,
    nativeConstructorListsKnown: false,
    fatherId,
    motherId,
    nativeFatherKnown: true,
    nativeMotherKnown: true,
    nativeMasterKnown: true,
    nativeLevelKnown: true,
    nativeAgeKnown: true,
    nativeSexKnown: true,
    nativeFamiKnown: true,
    nativeFriendsKnown: true,
    nativeRefriendsKnown: true,
    nativeEnemyListKnown: true,
    nativeTagsKnown: true,
  });
  candidate.nativeImportedRecord = {
    _sex: candidate.sexCode,
    _age: candidate.age,
    _level_l: candidate.nativeLevelL,
    master: candidate.masterId,
    partner: candidate.partnerId ?? -1,
    father: fatherId,
    mother: motherId,
    _fami: candidate.fami,
    _live: candidate.alive,
    _fly: candidate.fly,
    _leave: candidate.leave,
    onevent: candidate.onevent,
    ispet: candidate.isPet,
    _guest: candidate.guest,
    tags: [...candidate.tags],
    friends: [...candidate.friends],
    refriends: [...candidate.refriends],
    enemy: [...candidate.enemies],
  };
}

function sequence(values) {
  let index = 0;
  const rng = () => values[index++];
  rng.drawCount = () => index;
  return withExplicitTestIntegerRange(rng);
}

test('event81 applies known enemy cleanup before an unknown source sex blocks selection', () => {
  const { state, source, candidate, persons0 } = setup();
  const deadEnemy = { ...candidate, id: 99, alive: false, friends: [], refriends: [], enemies: [] };
  state.disciples.push(deadEnemy);
  source.enemies = [deadEnemy.id];
  source.sexCode = null;
  const rng = sequence([0.1]);

  const result = advanceNativeEvent81Proposal(state, source, persons0, rng);

  assert.equal(result.status, 'unknown-event81-cleanup-inputs');
  assert.equal(result.randomDraws, 0);
  assert.equal(rng.drawCount(), 0);
  assert.deepEqual(source.enemies, [], 'clearenemy runs before the later source-sex selection gate');
  assert.deepEqual(source.friends, []);
  assert.deepEqual(source.refriends, []);
  assert.deepEqual(result.cleanup, { enemiesRemoved: 1, refriendsRemoved: 0, friendsRemoved: 0 });
  assert.equal(source.onevent, false);
  assert.equal(candidate.onevent, false);
  assert.deepEqual(state.pendingNativeRelationshipProposals, []);
});

test('event81 schedules the first eligible opposite-sex persons0 candidate and links both ways', () => {
  const { state, source, candidate, persons0 } = setup();
  const rng = sequence([0.1]);

  const result = advanceNativeEvent81Proposal(state, source, persons0, rng);

  assert.equal(result.status, 'scheduled');
  assert.equal(result.eventId, 81);
  assert.deepEqual(result.payload, [81, source.id, candidate.id]);
  assert.deepEqual(source.friends, [candidate.id]);
  assert.deepEqual(source.refriends, [candidate.id]);
  assert.deepEqual(candidate.friends, [source.id]);
  assert.deepEqual(candidate.refriends, [source.id]);
  assert.equal(source.onevent, true);
  assert.equal(candidate.onevent, true);
  assert.deepEqual(state.pendingNativeRelationshipProposals, [
    { eventId: 81, sourceId: source.id, candidateId: candidate.id, nativePromptOrder: 1 },
  ]);
  assert.equal(rng.drawCount(), 1);
  assert.equal(isValidGameSave(state), true, 'the scheduled prompt can be saved');

  const decision = resolveNativeRelationshipProposal(state, 'decline');
  assert.equal(decision.status, 'declined');
  assert.equal(decision.eventId, 82);
  assert.equal(source.onevent, false);
  assert.equal(candidate.onevent, false);
  assert.deepEqual(state.pendingNativeRelationshipProposals, []);
});

test('event81 candidate scan uses its known fields when unrelated relationship fields are incomplete', () => {
  const { state, source, candidate, persons0 } = setup();
  markEvent81CandidateFieldsKnown(candidate);

  const result = advanceNativeEvent81Proposal(state, source, persons0, sequence([0.1]));

  assert.equal(candidate.nativeRelationshipsKnown, false);
  assert.equal(result.status, 'scheduled');
  assert.deepEqual(result.payload, [81, source.id, candidate.id]);
  assert.deepEqual(candidate.friends, [source.id]);
  assert.deepEqual(candidate.refriends, [source.id]);
  assert.equal(candidate.onevent, true);
});

test('event81 stops before relationship writes when the candidate refriends list is explicitly unknown', () => {
  const { state, source, candidate, persons0 } = setup();
  markEvent81CandidateFieldsKnown(candidate);
  candidate.nativeRefriendsKnown = false;

  const result = advanceNativeEvent81Proposal(state, source, persons0, sequence([0.1]));

  assert.equal(result.status, 'unknown-event81-candidate-state');
  assert.equal(result.candidateId, candidate.id);
  assert.deepEqual(candidate.friends, []);
  assert.deepEqual(candidate.refriends, []);
  assert.equal(candidate.onevent, false);
  assert.deepEqual(state.pendingNativeRelationshipProposals, []);
});

test('event81 stops before relationship writes when the candidate enemy list is explicitly unknown', () => {
  const { state, source, candidate, persons0 } = setup();
  markEvent81CandidateFieldsKnown(candidate);
  candidate.nativeEnemyListKnown = false;

  const result = advanceNativeEvent81Proposal(state, source, persons0, sequence([0.1]));

  assert.equal(result.status, 'unknown-event81-candidate-state');
  assert.equal(result.candidateId, candidate.id);
  assert.deepEqual(candidate.friends, []);
  assert.deepEqual(candidate.refriends, []);
  assert.deepEqual(candidate.enemies, []);
  assert.equal(candidate.onevent, false);
  assert.deepEqual(state.pendingNativeRelationshipProposals, []);
});

test('event81 ancestry scan stops when a traversed parent record has unknown parent fields', () => {
  const { state, source, candidate, persons0 } = setup();
  const parent = knownPerson({
    id: 99, age: 60, fatherId: -1, motherId: -1,
    friends: [], refriends: [], enemies: [], childrenIds: [],
  }, 3);
  parent.age = 60;
  parent.nativeAgeKnown = true;
  parent.nativeFatherKnown = false;
  parent.nativeMotherKnown = true;
  parent.nativeRelationshipsKnown = false;
  state.disciples.push(parent);
  markEvent81CandidateFieldsKnown(candidate, { fatherId: parent.id });

  const result = advanceNativeEvent81Proposal(state, source, persons0, sequence([0.1]));

  assert.equal(result.status, 'unknown-event81-candidate-relation');
  assert.equal(result.candidateId, candidate.id);
  assert.equal(result.reason, 'person-parent-or-age-data');
  assert.equal(candidate.friends.length, 0);
  assert.equal(candidate.onevent, false);
  assert.deepEqual(state.pendingNativeRelationshipProposals, []);
});

test('event81 clearenemy removes at the current index and skips the shifted entry', () => {
  const { state, source, candidate, persons0 } = setup();
  const deadFirst = { ...candidate, id: 100, alive: false, tags: [], friends: [], refriends: [], enemies: [] };
  const deadShifted = { ...candidate, id: 101, alive: false, tags: [], friends: [], refriends: [], enemies: [] };
  const liveEnemy = { ...candidate, id: 102, alive: true, tags: [], friends: [], refriends: [], enemies: [] };
  state.disciples.push(deadFirst, deadShifted, liveEnemy);
  source.enemies = [deadFirst.id, deadShifted.id, liveEnemy.id];

  const result = advanceNativeEvent81Proposal(state, source, persons0, sequence([0.1]));

  assert.equal(result.status, 'scheduled');
  assert.deepEqual(result.cleanup, { enemiesRemoved: 1, refriendsRemoved: 0, friendsRemoved: 0 });
  assert.deepEqual(source.enemies, [deadShifted.id, liveEnemy.id],
    'person.clearenemy increments after RemoveAt and retains the shifted dead entry');
  assert.equal(isValidGameSave(state), true);
});

test('event81 preserves the enemy-cleanup prefix before a later missing friend key', () => {
  const { state, source, candidate, persons0 } = setup();
  const deadEnemy = { ...candidate, id: 100, alive: false, tags: [], friends: [], refriends: [], enemies: [] };
  state.disciples.push(deadEnemy);
  source.enemies = [deadEnemy.id];
  source.friends = [999];
  let draws = 0;

  const result = advanceNativeEvent81Proposal(state, source, persons0, () => {
    draws += 1;
    return 0.1;
  });

  assert.equal(result.status, 'unknown-event81-friend-cleanup-partner0');
  assert.equal(result.reason, 'referenced-person-missing');
  assert.equal(result.personId, 999);
  assert.deepEqual(result.cleanup, { enemiesRemoved: 1, refriendsRemoved: 0, friendsRemoved: 0 });
  assert.deepEqual(source.enemies, [], 'clearenemy completes before clearfriends reaches the missing key');
  assert.deepEqual(source.friends, [999]);
  assert.equal(draws, 0, 'cleanup stops before event81 selector RNG');
  assert.equal(source.onevent, false);
  assert.deepEqual(state.pendingNativeRelationshipProposals, []);
});

test('event81 preserves clearenemy removals before a later missing enemy key', () => {
  const { state, source, candidate, persons0 } = setup();
  const deadEnemy = { ...candidate, id: 100, alive: false, tags: [], friends: [], refriends: [], enemies: [] };
  state.disciples.push(deadEnemy);
  source.enemies = [deadEnemy.id, candidate.id, 999];
  let draws = 0;

  const result = advanceNativeEvent81Proposal(state, source, persons0, () => {
    draws += 1;
    return 0.1;
  });

  assert.equal(result.status, 'unknown-event81-enemy-cleanup');
  assert.equal(result.reason, 'referenced-person-missing');
  assert.equal(result.personId, 999);
  assert.deepEqual(result.cleanup, { enemiesRemoved: 1, refriendsRemoved: 0, friendsRemoved: 0 });
  assert.deepEqual(source.enemies, [candidate.id, 999],
    'clearenemy removes the dead entry before the later Dictionary lookup');
  assert.equal(draws, 0, 'cleanup stops before event81 selector RNG');
  assert.equal(source.onevent, false);
  assert.deepEqual(state.pendingNativeRelationshipProposals, []);
});

test('event81 preserves earlier cleanup before a complete-dictionary missing-key exception', () => {
  const { state, source, candidate, persons0 } = setup();
  state.disciples.forEach((person, index) => { person.id = index; });
  for (const person of state.disciples) {
    Object.assign(person, {
      alive: true, fly: false, isPet: false, leave: false, onevent: false, guest: false,
    });
  }
  const deadEnemy = { ...candidate, id: state.disciples.length, alive: false, tags: [], friends: [], refriends: [], enemies: [] };
  state.disciples.push(deadEnemy);
  source.enemies = [deadEnemy.id];
  source.friends = [999];
  const importedPersonIdsInOrder = state.disciples.map(({ id }) => id);
  state.nativeImportMetadata = {
    sourceBuild: '1.368',
    peopleImported: importedPersonIdsInOrder.length,
    peopleAfterNativeLoadRepair: importedPersonIdsInOrder.length,
    peopleLoadRepairApplied: 0,
    peopleRejected: 0,
    nativeLoadRepairPlan: { status: 'not-required' },
    nativePostLoadCreatedPersonIds: [],
    persons0OrderProvenance: {
      status: 'proven',
      build: '1.368/4',
      reason: 'dense-zero-based-live-person-ids-skip-load-repair',
      importedPersonIdsInOrder,
    },
  };
  let draws = 0;

  assert.throws(() => advanceNativeEvent81Proposal(state, source, persons0, () => {
    draws += 1;
    return 0.1;
  }), (error) => {
    assert.equal(error.name, 'KeyNotFoundException');
    assert.equal(error.nativeType, 'System.Collections.Generic.KeyNotFoundException');
    assert.equal(error.key, 999);
    return true;
  });

  assert.deepEqual(source.enemies, [], 'the earlier clearenemy effects remain applied');
  assert.deepEqual(source.friends, [999]);
  assert.equal(draws, 0, 'Dictionary.get_Item throws before event81 selector RNG');
  assert.equal(source.onevent, false);
  assert.deepEqual(state.pendingNativeRelationshipProposals, []);
});

test('event81 rejects invalid raw RNG samples instead of coercing or clamping them', () => {
  for (const invalidSample of ['0.5', null, true, -0.01, 1.00000001]) {
    const { state, source, candidate, persons0 } = setup();
    const rng = sequence([invalidSample]);

    const result = advanceNativeEvent81Proposal(state, source, persons0, rng);

    assert.equal(result.status, 'unknown-event81-rng');
    assert.equal(result.reason, 'selector-branch');
    assert.equal(result.sample, invalidSample);
    assert.equal(result.sampleReason, 'random-value-out-of-range');
    assert.equal(result.randomDraws, 1);
    assert.equal(rng.drawCount(), 1);
    assert.equal(source.onevent, false);
    assert.equal(candidate.onevent, false);
    assert.deepEqual(state.pendingNativeRelationshipProposals, []);
  }

  const { state, source, candidate, persons0 } = setup();
  let calls = 0;
  const throwingRng = () => {
    calls += 1;
    throw new Error('invalid provider');
  };
  const thrown = advanceNativeEvent81Proposal(state, source, persons0, throwingRng);

  assert.equal(thrown.status, 'unknown-event81-rng');
  assert.equal(thrown.reason, 'selector-branch');
  assert.equal(thrown.sampleReason, 'random-source-threw');
  assert.equal(thrown.randomDraws, 1);
  assert.equal(calls, 1);
  assert.equal(source.onevent, false);
  assert.equal(candidate.onevent, false);
  assert.deepEqual(state.pendingNativeRelationshipProposals, []);
});

test('event81 generated guest rejects malformed creator draws before committing the guest', () => {
  const invalidSamples = ['0.5', null, true, -0.01, 1.00000001];
  const stages = [
    { drawIndex: 38, stage: 'event81-generated-family' },
    { drawIndex: 39, stage: 'event81-generated-level' },
    { drawIndex: 40, stage: 'event81-generated-age-range' },
    { drawIndex: 41, stage: 'event81-generated-equipment-roll-0' },
  ];

  for (const { drawIndex, stage } of stages) {
    for (const invalidSample of invalidSamples) {
      const { state, source, persons0 } = setup();
      source.nativeJob = 0;
      const before = {
        discipleIds: state.disciples.map(({ id }) => id),
        equipment: structuredClone(state.equipment),
        nextEquipmentId: state.nextEquipmentId,
        source: structuredClone(source),
        hadFaceQueue: Object.hasOwn(state, 'nativeFaceSaveQueue'),
      };
      const samples = Array(64).fill(0.5);
      samples[0] = 0.9;
      samples[drawIndex] = invalidSample;

      const result = advanceNativeEvent81Proposal(state, source, persons0, sequence(samples));

      assert.equal(result.status, 'unknown-event81-rng', `${stage}: ${String(invalidSample)}`);
      assert.equal(result.randomStage, stage, `${stage}: ${String(invalidSample)}`);
      assert.equal(result.invalidSample, invalidSample, `${stage}: ${String(invalidSample)}`);
      assert.equal(result.scanRoll, Math.fround(0.9));
      assert.deepEqual(state.disciples.map(({ id }) => id), before.discipleIds);
      assert.deepEqual(state.equipment, before.equipment, `${stage}: no equipment remains`);
      assert.equal(state.nextEquipmentId, before.nextEquipmentId);
      assert.equal(Object.hasOwn(state, 'nativeFaceSaveQueue'), before.hadFaceQueue,
        `${stage}: no face-save row remains for the uncommitted guest`);
      assert.equal(source.onevent, before.source.onevent, `${stage}: source event flag remains unchanged`);
      assert.deepEqual(state.pendingNativeGuestRelationshipProposals, []);
    }
  }

  const { state, source, persons0 } = setup();
  source.nativeJob = 0;
  const beforeIds = state.disciples.map(({ id }) => id);
  const badRange = sequence([0.9, ...Array(50).fill(0.5)]);
  badRange.rangeInt = () => null;
  const rangeResult = advanceNativeEvent81Proposal(state, source, persons0, badRange);

  assert.equal(rangeResult.status, 'unknown-event81-rng');
  assert.equal(rangeResult.randomStage, 'event81-generated-person-appearance');
  assert.deepEqual(state.disciples.map(({ id }) => id), beforeIds);
  assert.deepEqual(state.pendingNativeGuestRelationshipProposals, []);

  const floatRangeSetup = setup();
  floatRangeSetup.source.nativeJob = 0;
  const floatRangeBefore = {
    equipment: structuredClone(floatRangeSetup.state.equipment),
    nextEquipmentId: floatRangeSetup.state.nextEquipmentId,
  };
  const floatRangeSamples = Array(64).fill(0.5);
  floatRangeSamples[0] = 0.9;
  floatRangeSamples[38] = 0;
  const floatRangeRng = sequence(floatRangeSamples);
  let floatRangeCalls = 0;
  floatRangeRng.rangeFloat = (minInclusive, maxInclusive) => {
    floatRangeCalls += 1;
    if (floatRangeCalls === 4) return '0.5';
    return (minInclusive + maxInclusive) / 2;
  };
  const floatRangeResult = advanceNativeEvent81Proposal(
    floatRangeSetup.state, floatRangeSetup.source, floatRangeSetup.persons0, floatRangeRng,
  );
  assert.equal(floatRangeResult.status, 'unknown-event81-rng');
  assert.equal(floatRangeResult.randomStage, 'event81-generated-equipment-0');
  assert.equal(floatRangeResult.invalidSample, '0.5');
  assert.deepEqual(floatRangeSetup.state.equipment, floatRangeBefore.equipment);
  assert.equal(floatRangeSetup.state.nextEquipmentId, floatRangeBefore.nextEquipmentId);
  assert.equal(floatRangeSetup.source.onevent, false);
  assert.deepEqual(floatRangeSetup.state.pendingNativeGuestRelationshipProposals, []);

  let rolledBackAfterEarlierEquipment = false;
  for (let drawIndex = 42; drawIndex < 100; drawIndex += 1) {
    const lateSetup = setup();
    lateSetup.source.nativeJob = 0;
    const lateBefore = {
      equipment: structuredClone(lateSetup.state.equipment),
      nextEquipmentId: lateSetup.state.nextEquipmentId,
    };
    const samples = Array(110).fill(0.5);
    samples[0] = 0.9;
    samples[41] = 0;
    samples[drawIndex] = '0.5';

    const lateResult = advanceNativeEvent81Proposal(
      lateSetup.state, lateSetup.source, lateSetup.persons0, sequence(samples),
    );
    if (lateResult.randomStage !== 'event81-generated-equipment-roll-1') continue;

    assert.equal(lateResult.status, 'unknown-event81-rng');
    assert.deepEqual(lateSetup.state.equipment, lateBefore.equipment,
      'equipment from the earlier category is rolled back');
    assert.equal(lateSetup.state.nextEquipmentId, lateBefore.nextEquipmentId);
    assert.equal(lateSetup.source.onevent, false);
    assert.deepEqual(lateSetup.state.pendingNativeGuestRelationshipProposals, []);
    rolledBackAfterEarlierEquipment = true;
    break;
  }
  assert.equal(rolledBackAfterEarlierEquipment, true,
    'a malformed second equipment attempt is covered after an earlier item was generated');
});

test('event81 rolls back generated equipment when guest-event scheduling RNG is invalid', () => {
  const { state, source, persons0 } = setup();
  state.nativeBookCollectionKnown = true;
  source.nativeJob = 0;
  const existingFaceQueue = [{
    personId: 999,
    vector: [999, 3, ...Array(20).fill(0)],
  }];
  state.nativeFaceSaveQueue = existingFaceQueue;
  const before = {
    discipleIds: state.disciples.map(({ id }) => id),
    equipment: structuredClone(state.equipment),
    nextEquipmentId: state.nextEquipmentId,
    faceQueue: structuredClone(existingFaceQueue),
  };
  const samples = Array(64).fill(0.5);
  samples[0] = 0.9;
  samples[41] = 0;
  samples[54] = '0.5';
  const rng = sequence(samples);

  const result = advanceNativeEvent81Proposal(state, source, persons0, rng);

  assert.equal(result.status, 'unknown-event81-rng');
  assert.equal(result.randomStage, 'event81-generated-guest-event-schedule');
  assert.equal(result.invalidSample, '0.5');
  assert.equal(result.creatorRandomDraws, 54);
  assert.equal(rng.drawCount(), 55);
  assert.deepEqual(state.disciples.map(({ id }) => id), before.discipleIds);
  assert.deepEqual(state.equipment, before.equipment, 'equipment created before the invalid selector is rolled back');
  assert.equal(state.nextEquipmentId, before.nextEquipmentId);
  assert.strictEqual(state.nativeFaceSaveQueue, existingFaceQueue,
    'rollback retains the original durable queue object');
  assert.deepEqual(state.nativeFaceSaveQueue, before.faceQueue,
    'rollback removes only the uncommitted guest face row');
  assert.equal(source.onevent, false);
  assert.deepEqual(state.pendingNativeGuestRelationshipProposals, []);
});

test('event81 refuses to commit a generated guest when the face-save queue is full', () => {
  const { state, source, persons0 } = setup();
  source.nativeJob = 0;
  const fullQueue = [];
  fullQueue.length = NATIVE_FACE_SAVE_QUEUE_LIMIT;
  state.nativeFaceSaveQueue = fullQueue;
  const originalEquipment = structuredClone(state.equipment);
  const originalNextEquipmentId = state.nextEquipmentId;
  const originalDisciples = state.disciples.slice();
  const samples = Array(64).fill(0.5);
  samples[0] = 0.9;

  const result = advanceNativeEvent81Proposal(state, source, persons0, sequence(samples));

  assert.equal(result.status, 'unknown-event81-generated-face-save-queue');
  assert.strictEqual(state.nativeFaceSaveQueue, fullQueue);
  assert.equal(state.nativeFaceSaveQueue.length, NATIVE_FACE_SAVE_QUEUE_LIMIT);
  assert.deepEqual(state.disciples, originalDisciples);
  assert.deepEqual(state.equipment, originalEquipment);
  assert.equal(state.nextEquipmentId, originalNextEquipmentId);
  assert.equal(source.onevent, false);
  assert.deepEqual(state.pendingNativeGuestRelationshipProposals, []);
});

test('event81 rolls back generated equipment when guest-event delay Range is invalid', () => {
  const { state, source, persons0 } = setup();
  state.nativeBookCollectionKnown = true;
  source.nativeJob = 0;
  const before = {
    discipleIds: state.disciples.map(({ id }) => id),
    equipment: structuredClone(state.equipment),
    nextEquipmentId: state.nextEquipmentId,
  };
  const samples = Array(100).fill(0.5);
  samples[0] = 0.9;
  samples[41] = 0;
  const rng = sequence(samples);
  const validRangeInt = rng.rangeInt;
  let rangeCalls = 0;
  rng.rangeInt = (minInclusive, maxExclusive) => {
    rangeCalls += 1;
    if (rangeCalls === 23) return null;
    return validRangeInt(minInclusive, maxExclusive);
  };

  const result = advanceNativeEvent81Proposal(state, source, persons0, rng);

  assert.equal(result.status, 'unknown-event81-rng');
  assert.equal(result.randomStage, 'event81-generated-guest-event-schedule');
  assert.equal(rangeCalls, 23, 'the malformed Range result is the guest-event delay draw');
  assert.deepEqual(state.disciples.map(({ id }) => id), before.discipleIds);
  assert.deepEqual(state.equipment, before.equipment, 'equipment created before the invalid delay is rolled back');
  assert.equal(state.nextEquipmentId, before.nextEquipmentId);
  assert.equal(source.onevent, false);
  assert.deepEqual(state.pendingNativeGuestRelationshipProposals, []);
});

test('event81 scan excludes existing guests because root.checklive omits guest records', () => {
  const { state, source, candidate, persons0 } = setup();
  candidate.guest = true;
  const rng = sequence([0.1]);

  const result = advanceNativeEvent81Proposal(state, source, persons0, rng);

  assert.equal(result.status, 'event81-no-scan-candidate');
  assert.deepEqual(source.friends, []);
  assert.deepEqual(source.refriends, []);
  assert.deepEqual(candidate.friends, []);
  assert.deepEqual(candidate.refriends, []);
  assert.equal(source.onevent, false);
  assert.equal(candidate.onevent, false);
  assert.deepEqual(state.pendingNativeRelationshipProposals, []);
  assert.deepEqual(state.pendingNativeGuestRelationshipProposals, []);
  assert.equal(rng.drawCount(), 1);
  assert.equal(isValidGameSave(state), true, 'the skipped guest does not corrupt the save');
});

test('event81 skips candidates related by a direct master link', () => {
  const { state, source, candidate, persons0 } = setup();
  candidate.masterId = source.id;

  const result = advanceNativeEvent81Proposal(state, source, persons0, sequence([0.1]));

  assert.equal(result.status, 'event81-no-scan-candidate');
  assert.deepEqual(state.pendingNativeRelationshipProposals, []);
});

test('event81 uses person.partner instead of the separate _partner0 field', () => {
  const { state, source, candidate, persons0 } = setup();
  source.partner0 = candidate.id;
  candidate.partner0 = source.id;

  const result = advanceNativeEvent81Proposal(state, source, persons0, sequence([0.1]));

  assert.equal(result.status, 'scheduled');
  assert.equal(source.partnerId, null);
  assert.equal(candidate.partnerId, null);
});

test('event81 excludes a person.partner link even when _partner0 is empty', () => {
  const { state, source, candidate, persons0 } = setup();
  candidate.partner0 = -1;
  candidate.partnerId = source.id;

  const result = advanceNativeEvent81Proposal(state, source, persons0, sequence([0.1]));

  assert.equal(result.status, 'event81-no-scan-candidate');
  assert.deepEqual(state.pendingNativeRelationshipProposals, []);
});

test('event81 applies the low-byte job mapper before the generated-person branch', () => {
  const { state, source, persons0 } = setup();
  source.nativeJob = 200;
  const rejectedRng = sequence([0.9]);
  const rejected = advanceNativeEvent81Proposal(state, source, persons0, rejectedRng);
  assert.equal(rejected.status, 'event81-creator-job-gate-miss');
  assert.equal(rejected.mappedJob, 20);
  assert.equal(rejectedRng.drawCount(), 1);
});

test('event81 creates the mapped guest fields and queues the event34 route', () => {
  const { state, source, persons0 } = setup();
  state.nativeBookCollectionKnown = true;
  const bookCondition = {
    c0: Array(2).fill(1), c1: Array(8).fill(1), c2: Array(8).fill(1),
    c3: Array(9).fill(1), c4: Array(6).fill(1),
  };
  bookCondition.c3[0] = 2;
  const bookEffect = Array(11).fill(0);
  bookEffect[0] = 8;
  state.techniques[0].nativeBookRecord = { cond: bookCondition, effect: bookEffect };
  let first = true;
  const rng = () => {
    if (first) {
      first = false;
      return 0.9;
    }
    return 0.5;
  };
  const reservedPeople = [];

  const result = advanceNativeEvent81Proposal(state, source, persons0, rng, reservedPeople);

  assert.equal(result.status, 'generated-guest-event34-pending');
  assert.equal(state.disciples.some(({ id }) => id === result.person.id), false);
  assert.equal(result.person.sexCode, 4);
  assert.equal(result.person.nativeSexCode, 4);
  assert.equal(result.person.nativeSexKnown, true,
    'event81 inverts a required supported source-sex code without consuming RNG');
  assert.equal(result.person.guest, true);
  assert.equal(result.person.alive, true);
  assert.equal(result.person.nativeFaceSaveQueued, true);
  assert.equal(result.person.fami, 5);
  assert.equal(result.person.nativeLevelL, 1);
  assert.equal(result.person.effects[0][0], 8,
    'root.creatperson cached level-zero book effects before event81 changed the level to one');
  assert.equal(result.person.nativeLevelS, 2);
  assert.ok(result.person.age >= 15);
  assert.equal(result.person.nativeCreationCoverage, 'partial-event81-generated-guest-route');
  assert.equal(result.equipmentAttempts.length, 5);
  assert.equal(result.guestEvent.scheduled, false);
  assert.equal(result.creatorCallSite, '0x00B18938');
  assert.equal(result.guestRouteCallSite, '0x00B20FCC');
  assert.equal(result.rngParity, 'unresolved-preselector-135-callsite-region-and-Unity-global-state');
  assert.equal(source.onevent, true);
  assert.equal(result.person.onevent, true);
  assert.deepEqual(state.pendingNativeGuestRelationshipProposals, [
    { eventId: 34, sourceId: source.id, candidateId: result.person.id, nativePromptOrder: 1 },
  ]);

  reservedPeople.push(result.person);
  state.disciples.push(...reservedPeople);
  state.nextDiscipleId = Math.max(state.nextDiscipleId, result.person.id + 1);
  delete state.techniques[0].nativeBookRecord;
  assert.equal(isValidGameSave(state), true, 'the generated event34 guest can be saved');
});

test('advanceSeason commits an event81-generated guest to the roster and summary', () => {
  const state = createGame('event81 旬推進測試');
  const source = knownPerson(state.disciples[0], 3);
  source.nativeJob = 0;
  for (const person of state.disciples.slice(1)) person.age = 2;

  const result = advanceSeason(state, () => 0.9);

  assert.equal(result.nativeEvent81GeneratedGuests.length, 1);
  const generated = result.nativeEvent81GeneratedGuests[0];
  assert.equal(generated.status, 'generated-guest-event34-pending');
  const guest = state.disciples.find(({ id }) => id === generated.personId);
  assert.ok(guest);
  assert.equal(guest.guest, true);
  assert.equal(guest.onevent, true);
  assert.equal(source.onevent, true);
  assert.deepEqual(state.pendingNativeGuestRelationshipProposals, [{
    eventId: 34,
    sourceId: source.id,
    candidateId: guest.id,
    nativePromptOrder: 1,
  }]);
  assert.equal(state.nextDiscipleId, guest.id + 1);
  assert.equal(isValidGameSave(state), true, 'the full advanceSeason result remains saveable');

  const resolution = resolveNativeGuestRelationshipProposal(state, 'accept', () => 0.99);
  assert.equal(resolution.status, 'accepted');
  assert.equal(source.guest, false);
  assert.equal(guest.guest, false, 'the generated guest joins the roster when its event34 proposal is accepted');
  assert.equal(guest.partnerId, source.id);
  assert.equal(source.partnerId, guest.id);
  assert.equal(guest.partner0, -1);
  assert.equal(source.partner0, -1);
  assert.deepEqual(resolution.payload, [35, source.id, guest.id]);
  assert.equal(isValidGameSave(state), true, 'the accepted generated-guest callback remains saveable');
});

test('advanceSeason consumes the event81 draw before the later adday guest gate', () => {
  const state = createGame('event81 / guest RNG 順序');
  const source = knownPerson(state.disciples[0], 3);
  for (const person of state.disciples.slice(1)) {
    knownPerson(person, 4);
    person.age = 2;
  }

  let drawIndex = 0;
  const result = advanceSeason(state, () => Math.fround(0.99 - drawIndex++ * 0.001));

  assert.equal(result.nativeEvent81GeneratedGuests.length, 1);
  assert.equal(result.nativeEvent81GeneratedGuests[0].scanRoll, Math.fround(0.981));
  assert.equal(result.nativeEvent81GeneratedGuests[0].randomDraws, 1);
  assert.equal(result.nativeGuestCreations.length, 0,
    'the event81 early return occurs before the later guest-creation callsite');
});

test('advanceSeason stops later shared-RNG adday gates after unresolved event81 input', () => {
  const state = createGame('event81 未知 RNG 後停止旬支線');
  state.seasonCount = 35;
  state.nativeFightTargets = Array(8).fill(false);
  const source = knownPerson(state.disciples[0], 3);
  source.nativeJob = 0;
  source.nativePetIdKnown = true;
  source.nativePetId = -1;
  const laterSource = knownPerson(state.disciples[1], 4);
  const laterSourceBefore = { age: laterSource.age, exp: laterSource.exp };
  for (const person of state.disciples.slice(1)) {
    if (person.id !== laterSource.id) {
      person.age = 2;
      person.alive = false;
    }
  }

  let event81Draws = 0;
  let laterPetGateDraws = 0;
  let event81InvalidSeen = false;
  let drawsAfterUnknownPrefix = 0;
  const rng = () => {
    const stack = new Error().stack ?? '';
    if (event81InvalidSeen) drawsAfterUnknownPrefix += 1;
    if (stack.includes('advanceNativeEvent81Proposal')) {
      event81Draws += 1;
      if (event81Draws === 1) {
        event81InvalidSeen = true;
        return '0.5';
      }
    }
    if (stack.includes('createNativeAddayPet')) laterPetGateDraws += 1;
    return 0.99;
  };

  const result = advanceSeason(state, rng);

  assert.equal(result.nativeEvent81ProposalUnknowns.length, 1);
  assert.equal(result.nativeEvent81ProposalUnknowns[0].personId, source.id);
  assert.equal(result.nativeEvent81ProposalUnknowns[0].status, 'unknown-event81-rng');
  assert.equal(event81Draws, 1);
  assert.equal(laterPetGateDraws, 0,
    'the unknown event81 call-count must not shift later shared-stream adday gates');
  assert.ok(result.nativeAddayRngOrderSkippedPeople.some(({ personId }) => personId === laterSource.id),
    'later roster members must be explicitly left unresolved after an unknown global RNG prefix');
  assert.deepEqual({ age: laterSource.age, exp: laterSource.exp }, laterSourceBefore,
    'a later person is not partially advanced after the shared stream becomes unknown');
  assert.equal(drawsAfterUnknownPrefix, 0,
    'no later roster member or annual defense event may consume a shifted Unity RNG value');
  assert.equal(result.nativeDefenseIncident.status, 'skipped-after-unresolved-shared-rng-prefix',
    'an annual post-ctoday RNG gate remains unresolved when adday taints the global stream');
});
