import test from 'node:test';
import assert from 'node:assert/strict';
import {
  advanceSeason as nativeAdvanceSeason,
  createGame,
  createNativeAddayFallbackGuest as nativeCreateNativeAddayFallbackGuest,
  isValidGameSave,
  NATIVE_ADDAY_FALLBACK_GUEST_RATES,
} from '../src/game.mjs';
import { withExplicitTestIntegerRange } from './helpers/native-rng-fixtures.mjs';

function advanceSeason(state, rng) {
  return nativeAdvanceSeason(state, rng === undefined ? undefined : withExplicitTestIntegerRange(rng));
}

function createNativeAddayFallbackGuest(state, source, rng, reservedPeople) {
  return nativeCreateNativeAddayFallbackGuest(
    state, source, rng === undefined ? undefined : withExplicitTestIntegerRange(rng), reservedPeople,
  );
}

function knownSource(game, person = game.disciples[0]) {
  Object.assign(person, {
    linggenId: 2,
    nativeLevelL: 2,
    nativeJob: 0,
    tags: [],
    sexCode: 3,
    fami: 1,
    nativeRelationshipsKnown: true,
    par0: -1,
    partner0: -1,
    nativePartner0Known: true,
    masterId: -1,
    nativeMasterKnown: true,
    fatherId: -1,
    nativeFatherKnown: true,
    motherId: -1,
    nativeMotherKnown: true,
    enemy0: -1,
    nativePar0Known: true,
    nativeEnemy0Known: true,
    nativePartnerKnown: true,
    partnerId: null,
    childrenIds: [],
    friends: [],
    refriends: [],
    enemies: [],
    apprenticeIds: [],
  });
  return person;
}

function sequentialRng(values, fallback = 0.75) {
  let index = 0;
  const rng = () => values[index++] ?? fallback;
  rng.drawCount = () => index;
  return rng;
}

function rawSequence(values, fallback = 0.75) {
  let index = 0;
  const rng = () => {
    if (index < values.length) return values[index++];
    index += 1;
    return fallback;
  };
  rng.drawCount = () => index;
  return rng;
}

test('B139DC fallback keeps tag-10 rate, strict threshold, tag-19 and normalized-job gates', () => {
  const state = createGame();
  const source = knownSource(state);
  source.tags = [10];
  const exactRate = createNativeAddayFallbackGuest(
    state, source, sequentialRng([NATIVE_ADDAY_FALLBACK_GUEST_RATES.tag10]),
  );
  assert.equal(exactRate.status, 'trigger-gate-miss');
  assert.equal(exactRate.rate, 1 / 1800);
  assert.equal(exactRate.triggerRoll, Math.fround(1 / 1800));
  assert.ok(exactRate.triggerRoll > exactRate.rate, 'the nearest Unity float32 sample above the Float64 threshold misses');

  source.tags = [19];
  const tag19 = sequentialRng([0]);
  assert.equal(createNativeAddayFallbackGuest(state, source, tag19).status, 'tag19-gate-miss');
  assert.equal(tag19.drawCount(), 1, 'the 1/3600 trigger draw precedes the tag-19 test');

  source.tags = [];
  source.nativeJob = 1;
  const wrongJob = sequentialRng([0, 0]);
  assert.equal(createNativeAddayFallbackGuest(state, source, wrongJob).status, 'job-gate-miss');
  assert.equal(wrongJob.drawCount(), 2, 'the strict 0.8 draw precedes the remapped-job gate');

  source.nativeJob = 200;
  const highJob = sequentialRng([0, 0]);
  assert.equal(createNativeAddayFallbackGuest(state, source, highJob).status, 'job-gate-miss',
    'rejobt(200) uses (200 & 0xFF) / 10 = 20, not 200 / 100 = 2');
  assert.equal(highJob.drawCount(), 2, 'the high-byte job code is rejected after the same two gates');
});

test('B139DC fallback rejects invalid raw gate samples before creating or mutating a guest', () => {
  for (const invalidSample of ['0.5', null, true, -0.01, 1.00000001]) {
    const state = createGame();
    const source = knownSource(state);
    const initialIds = state.disciples.map(({ id }) => id);
    const initialEquipmentCount = state.equipment.length;
    let draws = 0;
    const result = createNativeAddayFallbackGuest(state, source, () => {
      draws += 1;
      return invalidSample;
    });

    assert.equal(result.status, 'invalid-random-value');
    assert.equal(result.invalidRandomValue, invalidSample);
    assert.equal(result.randomSampleReason, 'random-value-out-of-range');
    assert.equal(result.randomDraws, 1);
    assert.equal(draws, 1);
    assert.deepEqual(state.disciples.map(({ id }) => id), initialIds);
    assert.equal(state.equipment.length, initialEquipmentCount);
    assert.deepEqual(state.pendingNativeGuestRelationshipProposals, []);
  }

  const state = createGame();
  const source = knownSource(state);
  const initialIds = state.disciples.map(({ id }) => id);
  const initialEquipmentCount = state.equipment.length;
  const samples = [0, '0.5'];
  let draws = 0;
  const result = createNativeAddayFallbackGuest(state, source, () => samples[draws++]);

  assert.equal(result.status, 'invalid-random-value');
  assert.equal(result.triggerRoll, 0);
  assert.equal(result.invalidRandomValue, '0.5');
  assert.equal(result.randomSampleReason, 'random-value-out-of-range');
  assert.equal(result.randomDraws, 2);
  assert.equal(draws, 2);
  assert.deepEqual(state.disciples.map(({ id }) => id), initialIds);
  assert.equal(state.equipment.length, initialEquipmentCount);
  assert.deepEqual(state.pendingNativeGuestRelationshipProposals, []);
});

test('B14344 fallback rejects malformed creator samples before mutating the source or equipment', () => {
  const invalidSamples = ['0.5', null, true, -0.01, 1.00000001];
  const stages = [
    { drawIndex: 2, stage: 'fallback-family' },
    { drawIndex: 3, stage: 'fallback-sex' },
    { drawIndex: 41, stage: 'fallback-age-range' },
    { drawIndex: 42, stage: 'fallback-equipment-roll-0' },
  ];

  for (const { drawIndex, stage } of stages) {
    for (const invalidSample of invalidSamples) {
      const state = createGame();
      const source = knownSource(state);
      const before = {
        discipleIds: state.disciples.map(({ id }) => id),
        equipment: structuredClone(state.equipment),
        nextEquipmentId: state.nextEquipmentId,
        source: structuredClone(source),
        sectHistoryCount: state.nativeHistoryEvents?.length ?? 0,
        hadFaceQueue: Object.hasOwn(state, 'nativeFaceSaveQueue'),
      };
      const samples = Array(64).fill(0.75);
      samples[0] = 0;
      samples[1] = 0;
      samples[drawIndex] = invalidSample;

      const result = createNativeAddayFallbackGuest(state, source, rawSequence(samples));

      assert.equal(result.status, 'invalid-random-value', `${stage}: ${String(invalidSample)}`);
      assert.equal(result.randomStage, stage, `${stage}: ${String(invalidSample)}`);
      assert.equal(result.invalidRandomValue, invalidSample, `${stage}: ${String(invalidSample)}`);
      assert.equal(result.person, null, `${stage}: no partial guest is returned`);
      assert.deepEqual(state.disciples.map(({ id }) => id), before.discipleIds);
      assert.deepEqual(state.equipment, before.equipment, `${stage}: generated equipment is rolled back`);
      assert.equal(state.nextEquipmentId, before.nextEquipmentId);
      assert.equal(Object.hasOwn(state, 'nativeFaceSaveQueue'), before.hadFaceQueue,
        `${stage}: no face row remains for the uncommitted guest`);
      assert.deepEqual(source, before.source, `${stage}: source relationships and histories are unchanged`);
      assert.equal(state.nativeHistoryEvents?.length ?? 0, before.sectHistoryCount);
      assert.deepEqual(state.pendingNativeGuestRelationshipProposals, []);
    }
  }

  const state = createGame();
  const source = knownSource(state);
  const before = {
    discipleIds: state.disciples.map(({ id }) => id),
    equipment: structuredClone(state.equipment),
    nextEquipmentId: state.nextEquipmentId,
    source: structuredClone(source),
  };
  const rng = rawSequence([0, 0, 0.5, 0.25]);
  rng.rangeInt = () => null;
  const result = createNativeAddayFallbackGuest(state, source, rng);

  assert.equal(result.status, 'invalid-random-value');
  assert.equal(result.randomStage, 'fallback-person-appearance');
  assert.equal(result.person, null);
  assert.deepEqual(state.disciples.map(({ id }) => id), before.discipleIds);
  assert.deepEqual(state.equipment, before.equipment);
  assert.equal(state.nextEquipmentId, before.nextEquipmentId);
  assert.deepEqual(source, before.source);

  const rangeState = createGame();
  const rangeSource = knownSource(rangeState);
  const rangeBefore = {
    discipleIds: rangeState.disciples.map(({ id }) => id),
    equipment: structuredClone(rangeState.equipment),
    nextEquipmentId: rangeState.nextEquipmentId,
    source: structuredClone(rangeSource),
  };
  const rangeRng = rawSequence([0, 0], 0);
  let rangeDraws = 0;
  rangeRng.rangeFloat = (minInclusive, maxInclusive) => {
    rangeDraws += 1;
    if (rangeDraws === 4) return '0.5';
    return (minInclusive + maxInclusive) / 2;
  };
  const rangeResult = createNativeAddayFallbackGuest(rangeState, rangeSource, rangeRng);
  assert.equal(rangeResult.status, 'invalid-random-value');
  assert.equal(rangeResult.randomStage, 'fallback-equipment-generation-0');
  assert.equal(rangeResult.invalidRandomValue, '0.5');
  assert.equal(rangeResult.person, null);
  assert.deepEqual(rangeState.disciples.map(({ id }) => id), rangeBefore.discipleIds);
  assert.deepEqual(rangeState.equipment, rangeBefore.equipment);
  assert.equal(rangeState.nextEquipmentId, rangeBefore.nextEquipmentId);
  assert.equal(Object.hasOwn(rangeState, 'nativeFaceSaveQueue'), false,
    'malformed equipment generation rolls back the earlier face queue append');
  assert.deepEqual(rangeSource, rangeBefore.source);

  let rolledBackAfterEarlierEquipment = false;
  for (let drawIndex = 43; drawIndex < 100; drawIndex += 1) {
    const lateState = createGame();
    const lateSource = knownSource(lateState);
    const lateBefore = {
      equipment: structuredClone(lateState.equipment),
      nextEquipmentId: lateState.nextEquipmentId,
      source: structuredClone(lateSource),
    };
    const samples = Array(110).fill(0.75);
    samples[0] = 0;
    samples[1] = 0;
    samples[42] = 0;
    samples[drawIndex] = '0.5';

    const lateResult = createNativeAddayFallbackGuest(lateState, lateSource, rawSequence(samples));
    if (lateResult.randomStage !== 'fallback-equipment-roll-1') continue;

    assert.equal(lateResult.status, 'invalid-random-value');
    assert.equal(lateResult.person, null);
    assert.deepEqual(lateState.equipment, lateBefore.equipment,
      'equipment from the earlier successful category is rolled back');
    assert.equal(lateState.nextEquipmentId, lateBefore.nextEquipmentId);
    assert.deepEqual(lateSource, lateBefore.source);
    rolledBackAfterEarlierEquipment = true;
    break;
  }
  assert.equal(rolledBackAfterEarlierEquipment, true,
    'the invalid second equipment attempt is covered after one item was generated');
});

test('B14344 creates a live guest with equipment, reciprocal enemy, and event-54 histories', () => {
  const state = createGame('支線建立測試');
  const source = knownSource(state);
  state.nativeBookCollectionKnown = true;
  const bookCondition = {
    c0: Array(2).fill(1), c1: Array(8).fill(1), c2: Array(8).fill(1),
    c3: Array(9).fill(1), c4: Array(6).fill(1),
  };
  bookCondition.c3[0] = 2;
  const bookEffect = Array(11).fill(0);
  bookEffect[0] = 8;
  state.techniques[0].nativeBookRecord = { cond: bookCondition, effect: bookEffect };
  const values = [0, 0, 0.5, 0.25];
  // The first optional equipment roll is draw 43 in the recovered creator
  // sequence; the remaining attempts skip, and guestevent selects event 60.
  values[42] = 0;
  const rng = sequentialRng(values);
  const result = createNativeAddayFallbackGuest(state, source, rng);

  assert.equal(result.status, 'created-guest');
  assert.equal(result.callSite, '0x00B14344');
  assert.equal(result.person.alive, true);
  assert.equal(result.person.guest, true);
  assert.equal(result.person.nativeFaceSaveQueued, true);
  assert.equal(result.person.nativeLevelL, source.nativeLevelL);
  assert.equal(result.person.effects[0][0], 8,
    'root.creatperson cached the level-zero book effect before adday copied the source level');
  assert.equal(result.person.nativeLevelS, 2);
  assert.equal(result.person.nativeOnChange, true);
  assert.equal(result.person.nativeType1, 0);
  assert.equal(result.person.nativeOnStar, false);
  assert.equal(result.person.nativePetId, -1);
  assert.equal(result.person.nativeBorn, true);
  assert.equal(result.person.nativeLvupTime, 0);
  assert.ok(result.person.tags.includes(15));
  assert.ok(result.person.fami >= 4 && result.person.fami <= 6);
  assert.ok(result.person.age >= 15 && result.person.age <= 300);
  assert.equal(result.equipmentAttempts[0].status, 'equipped');
  assert.equal(result.person.equipmentIds[0], result.equipmentAttempts[0].equipmentId);
  const createdGear = state.equipment.find(({ id }) => id === result.person.equipmentIds[0]);
  assert.equal(createdGear.nativeOwner, -2);
  assert.ok(createdGear.name.startsWith(`宙階${createdGear.subtype}·`),
    'the guest createquip path uses the native tier/subtype/suffix format');
  assert.equal(createdGear.name.split('·')[1].length, 2, 'the guest name contains both selected suffix characters');
  assert.equal(createdGear.nativeNameCoverage, 'verified-equip-initname-name-format');
  assert.equal(createdGear.soulname, '', 'below-level-6 guest gear does not write the native soulname field');
  assert.ok(source.enemies.includes(result.person.id));
  assert.ok(result.person.enemies.includes(source.id));
  assert.deepEqual(source.nativeHistoryEvents.at(-1).payload, [54, result.person.fami, result.person.id]);
  assert.equal(source.nativeHistoryEvents.at(-1).payloadOffset, 1);
  assert.equal(source.nativeHistoryEvents.at(-1).sourcePersonId, source.id);
  assert.equal(source.nativeHistoryEvents.at(-1).createdPersonId, result.person.id);
  assert.ok(Number.isSafeInteger(source.nativeHistoryEvents.at(-1).nativeHistorySequence));
  assert.deepEqual(state.nativeHistoryEvents.at(-1).payload, [54, source.id, result.person.fami, result.person.id]);
  assert.equal(result.person.eventNum, 60);

  state.disciples.push(result.person);
  delete state.techniques[0].nativeBookRecord;
  assert.equal(isValidGameSave(state), true, 'the generated roster, equipment slots, and histories persist');
});

test('advanceSeason follows a known auto-recruitment fall-through into B14344', () => {
  const state = createGame('旬回退整合測試');
  for (const [index, person] of state.disciples.entries()) {
    knownSource(state, person);
    person.linggenId = index % 8;
    person.nativeLevelL = 1;
    person.age = 14;
  }

  let draws = 0;
  const result = advanceSeason(state, () => {
    draws += 1;
    return draws === 2 || draws === 3 ? 0 : 0.99;
  });

  assert.equal(result.nativeAddayFallbackGuestCreations.length, 1);
  const [creation] = result.nativeAddayFallbackGuestCreations;
  assert.equal(creation.sourcePersonId, state.disciples[0].id);
  assert.equal(creation.callSite, '0x00B14344');
  assert.ok(state.disciples.some(({ id }) => id === creation.personId));
  assert.equal(isValidGameSave(state), true);
});

test('advanceSeason stops the partner-child gate after an unresolved fallback-guest prefix', () => {
  const state = createGame('fallback guest 未知 RNG 後停止旬支線');
  const source = knownSource(state);
  source.nativeLevelL = 1;
  source.apprenticeIds = [];
  for (const person of state.disciples.slice(1)) {
    person.age = 2;
    person.alive = false;
  }

  let fallbackDraws = 0;
  let partnerChildDraws = 0;
  const rng = () => {
    const stack = new Error().stack ?? '';
    if (stack.includes('at createNativeAutoRecruitment (')) return 0.99;
    if (stack.includes('createNativeAddayFallbackGuest')) {
      fallbackDraws += 1;
      return fallbackDraws === 1 ? '0.5' : 0.99;
    }
    if (stack.includes('createNativeAddayPartnerChild')) partnerChildDraws += 1;
    return 0.99;
  };

  const result = advanceSeason(state, rng);

  assert.equal(result.nativeAddayFallbackGuestUnknowns.length, 1);
  assert.equal(result.nativeAddayFallbackGuestUnknowns[0].personId, source.id);
  assert.equal(result.nativeAddayFallbackGuestUnknowns[0].status, 'invalid-random-value');
  assert.equal(fallbackDraws, 1);
  assert.equal(partnerChildDraws, 0,
    'the later partner-child callsite must not consume a shifted shared RNG value');
});

test('advanceSeason stops event78 after an unresolved partner-child prefix', () => {
  const state = createGame('partner-child 未知 RNG 後停止 event78');
  const source = knownSource(state);
  source.nativeLevelL = 1;
  source.apprenticeIds = [];
  source.nativePartnerKnown = true;
  source.partnerId = -1;
  for (const person of state.disciples.slice(1)) {
    person.age = 2;
    person.alive = false;
    person.guest = true;
  }

  let partnerChildDraws = 0;
  let event78Draws = 0;
  const rng = () => {
    const stack = new Error().stack ?? '';
    if (stack.includes('at createNativeAutoRecruitment (')) return 0.99;
    if (stack.includes('createNativeAddayFallbackGuest')) return 0.99;
    if (stack.includes('createNativeAddayPartnerChild')) {
      partnerChildDraws += 1;
      return partnerChildDraws === 1 ? '0.5' : 0.99;
    }
    if (stack.includes('at advanceNativeRelationshipProposalEvent78 (')) event78Draws += 1;
    return 0.99;
  };

  const result = advanceSeason(state, rng);

  assert.equal(result.nativeAddayPartnerChildUnknowns.length, 1);
  assert.equal(result.nativeAddayPartnerChildUnknowns[0].personId, source.id);
  assert.equal(result.nativeAddayPartnerChildUnknowns[0].status, 'unknown-native-adday-partner-child-inputs');
  assert.equal(partnerChildDraws, 1);
  assert.equal(event78Draws, 0,
    'event78 must not consume RNG after the partner-child prefix is unresolved');
});
