import test from 'node:test';
import assert from 'node:assert/strict';
import {
  advanceSeason,
  advanceNativeEvent113AfterPetGate,
  advanceNativeEvent113FromPetGateMiss,
  advanceNativeEvent113Proposal,
  createGame,
  isValidGameSave,
  loadSavedGame,
  saveGame,
} from '../src/game.mjs';

function setup() {
  const game = createGame('event113 scheduler 測試');
  const [source, candidate, friend] = game.disciples;
  Object.assign(source, {
    age: 25,
    onevent: false,
    leave: false,
    nativeJob: 30,
    nativeLevelL: 2,
    linggenId: 0,
    sexCode: 3,
    nativeRelationshipsKnown: true,
    nativePartner0Known: true,
    nativePar0Known: true,
    nativeEnemy0Known: true,
    nativeMasterKnown: true,
    nativeFatherKnown: true,
    nativeMotherKnown: true,
    nativeChildrenKnown: true,
    nativeApprenticesKnown: true,
    nativeFriendsKnown: true,
    nativeEnemyListKnown: true,
    masterId: -1,
    fatherId: -1,
    motherId: -1,
    enemy0: -1,
    childrenIds: [],
    refriends: [],
    enemies: [],
    nativeFlags: [1],
    nativePartnerKnown: true,
    partnerId: null,
    nativePetId: candidate.id,
    nativePetIdKnown: true,
    friends: [],
    tags: [],
    feel: 10,
  });
  candidate.age = 14;
  game.pendingNativeRelationshipProposals = [];
  return { game, source, candidate, friend };
}

function trace(...values) {
  const consumed = [];
  const rng = () => {
    const value = values[consumed.length];
    consumed.push(value);
    return value;
  };
  rng.consumed = consumed;
  return rng;
}

function setupEvent119({ firstHasTag19 = false } = {}) {
  const { game, source, candidate: first, friend: second } = setup();
  source.nativeFlags = [];
  source.nativeLevelL = 10;
  source.nativeRelationshipsKnown = true;
  source.sexCode = 3;
  source.nativePartner0Known = true;
  source.nativePar0Known = true;
  source.nativeEnemy0Known = true;
  source.apprenticeIds = [first.id, second.id];

  for (const person of [first, second]) {
    Object.assign(person, {
      age: 20,
      alive: true,
      isPet: false,
      leave: false,
      onevent: false,
      guest: false,
      fly: false,
      nativeOverviewEligibilityKnown: true,
      nativeRelationshipsKnown: true,
      nativePartnerKnown: true,
      nativePartner0Known: true,
      nativePar0Known: true,
      nativeEnemy0Known: true,
      partnerId: null,
      masterId: -1,
      fatherId: -1,
      motherId: -1,
      friends: [],
      refriends: [],
      enemies: [],
      childrenIds: [],
      apprenticeIds: [],
      tags: [],
    });
  }
  first.tags = firstHasTag19 ? [19] : [];
  first.attack = 150;
  return { game, source, first, second };
}

const petGateMiss = Object.freeze({ status: 'pet-gate-miss' });

test('pet gate miss consumes C258, event113 preselector, then rarity in native order', () => {
  const { game, source, candidate } = setup();
  const rng = trace(1, 0, 0);

  const result = advanceNativeEvent113AfterPetGate(game, source, petGateMiss, rng);

  assert.equal(result.status, 'scheduled');
  assert.equal(result.predecessorRoll, 1);
  assert.equal(result.preselectorRoll, 0);
  assert.equal(result.randomDraws, 3);
  assert.deepEqual(rng.consumed, [1, 0, 0]);
  assert.deepEqual(result.payload, [113, source.id, candidate.id]);
  assert.deepEqual(game.pendingNativeRelationshipProposals.map(({ eventId, sourceId, candidateId }) => (
    [eventId, sourceId, candidateId]
  )), [[113, source.id, candidate.id]]);
});

test('event113 rejects invalid raw RNG samples before float32 coercion or state changes', () => {
  for (const invalidSample of ['0.5', null, true, -0.01, 1.00000001]) {
    const { game, source } = setup();
    const rng = trace(invalidSample, 0, 0);
    const result = advanceNativeEvent113FromPetGateMiss(game, source, rng);

    assert.equal(result.status, 'unknown-event113-predecessor-rng');
    assert.equal(result.randomDraws, 1);
    assert.deepEqual(rng.consumed, [invalidSample]);
    assert.equal(source.feel, 10);
    assert.equal(source.onevent, false);
    assert.deepEqual(game.pendingNativeRelationshipProposals, []);
  }

  const preselectorCase = setup();
  const invalidPreselector = trace('0.5', 0);
  const preselector = advanceNativeEvent113Proposal(
    preselectorCase.game, preselectorCase.source, invalidPreselector,
  );
  assert.equal(preselector.status, 'unknown-event113-preselector-rng');
  assert.equal(preselector.randomDraws, 1);
  assert.deepEqual(invalidPreselector.consumed, ['0.5']);
  assert.equal(preselectorCase.source.onevent, false);
  assert.deepEqual(preselectorCase.game.pendingNativeRelationshipProposals, []);

  const rarityCase = setup();
  const invalidRarity = trace(1, 1.00000001);
  const rarity = advanceNativeEvent113Proposal(rarityCase.game, rarityCase.source, invalidRarity);
  assert.equal(rarity.status, 'unknown-event113-rng');
  assert.equal(rarity.randomDraws, 2);
  assert.deepEqual(invalidRarity.consumed, [1, 1.00000001]);
  assert.equal(rarityCase.source.onevent, false);
  assert.deepEqual(rarityCase.game.pendingNativeRelationshipProposals, []);

  const event115Case = setup();
  const invalidEvent115Gate = trace(1, 1, 1, '0.5');
  const event115 = advanceNativeEvent113AfterPetGate(
    event115Case.game, event115Case.source, petGateMiss, invalidEvent115Gate,
  );
  assert.equal(event115.status, 'unknown-event113-continuation-after-event115-gate');
  assert.equal(event115.continuationReason, 'event115-gate-rng-unknown');
  assert.equal(event115.randomDraws, 4);
  assert.deepEqual(invalidEvent115Gate.consumed, [1, 1, 1, '0.5']);
  assert.equal(event115Case.source.onevent, false);
  assert.deepEqual(event115Case.game.pendingNativeRelationshipProposals, []);
});

test('event113 duplicate source IDs stop before predecessor or producer draws', () => {
  const integrated = setup();
  integrated.game.disciples.push(structuredClone(integrated.source));
  const integratedRng = trace(0, 0, 0);
  const integratedResult = advanceNativeEvent113AfterPetGate(
    integrated.game, integrated.source, petGateMiss, integratedRng,
  );
  assert.equal(integratedResult.status, 'unknown-event113-source-record');
  assert.equal(integratedResult.randomDraws, 0);
  assert.deepEqual(integratedRng.consumed, []);
  assert.equal(integrated.source.onevent, false);
  assert.deepEqual(integrated.game.pendingNativeRelationshipProposals, []);

  const producer = setup();
  producer.game.disciples.push(structuredClone(producer.source));
  const producerRng = trace(0, 0);
  const producerResult = advanceNativeEvent113Proposal(producer.game, producer.source, producerRng);
  assert.equal(producerResult.status, 'unknown-event113-source-record');
  assert.equal(producerResult.randomDraws, 0);
  assert.deepEqual(producerRng.consumed, []);
});

test('event113 preselector throws only for a proven complete dictionary missing pet key', () => {
  const incomplete = setup();
  incomplete.source.nativePetId = 99;
  incomplete.source.nativePetIdKnown = true;
  incomplete.source.nativeFlags = [];
  const incompleteRng = trace(0);
  const incompleteResult = advanceNativeEvent113Proposal(
    incomplete.game, incomplete.source, incompleteRng,
  );
  assert.equal(incompleteResult.status, 'unknown-event113-preselector-pet-record');
  assert.equal(incompleteResult.candidateId, 99);
  assert.deepEqual(incompleteRng.consumed, [0]);

  const complete = setup();
  complete.game.disciples.forEach((person, index) => {
    person.id = index;
    person.fly = false;
  });
  complete.source.nativePetId = 99;
  complete.source.nativePetIdKnown = true;
  complete.source.nativeFlags = [];
  complete.game.nativeImportMetadata = {
    sourceBuild: '1.368',
    peopleRejected: 0,
    peopleAfterNativeLoadRepair: complete.game.disciples.length,
    peopleImported: complete.game.disciples.length,
    peopleLoadRepairApplied: 0,
    nativePostLoadCreatedPersonIds: [],
    nativeLoadRepairPlan: { status: 'not-required' },
    persons0OrderProvenance: {
      status: 'proven',
      build: '1.368/4',
      reason: 'dense-zero-based-live-person-ids-skip-load-repair',
      importedPersonIdsInOrder: complete.game.disciples.map(({ id }) => id),
    },
  };
  const completeRng = trace(0);
  assert.throws(() => advanceNativeEvent113Proposal(complete.game, complete.source, completeRng), (error) => {
    assert.equal(error.name, 'KeyNotFoundException');
    assert.equal(error.nativeType, 'System.Collections.Generic.KeyNotFoundException');
    assert.equal(error.key, 99);
    return true;
  });
  assert.deepEqual(completeRng.consumed, [0], 'the native lookup follows the preselector draw');
  assert.equal(complete.source.onevent, false);
});

test('event118 and event119 entry gates reject malformed raw Random.value samples', () => {
  const event118Case = setupEvent119({ firstHasTag19: true });
  const invalidEvent118Gate = trace(1, 1, 0, 0, null);
  const event118 = advanceNativeEvent113AfterPetGate(
    event118Case.game, event118Case.source, petGateMiss, invalidEvent118Gate,
  );
  assert.equal(event118.status, 'unknown-event113-continuation-after-event118-gate');
  assert.equal(event118.reason, 'event118-gate-rng-unknown');
  assert.equal(event118.gateSampleReason, 'random-value-out-of-range');
  assert.equal(event118.randomDraws, 5);
  assert.deepEqual(invalidEvent118Gate.consumed, [1, 1, 0, 0, null]);

  const event118PairCase = setupEvent119({ firstHasTag19: true });
  const invalidEvent118Pair = trace(1, 1, 0, 0, 0, 1.00000001);
  const event118Pair = advanceNativeEvent113AfterPetGate(
    event118PairCase.game, event118PairCase.source, petGateMiss, invalidEvent118Pair,
  );
  assert.equal(event118Pair.status, 'unknown-event113-continuation-after-event118-gate');
  assert.equal(event118Pair.reason, 'event118-pair-rng-unknown');
  assert.equal(event118Pair.pairSampleReason, 'random-value-out-of-range');
  assert.equal(event118Pair.invalidSample, 1.00000001);
  assert.equal(event118Pair.randomDraws, 6);
  assert.deepEqual(invalidEvent118Pair.consumed, [1, 1, 0, 0, 0, 1.00000001]);

  for (const invalidSample of [null, '0.5', true, 1.00000001]) {
    const event119Case = setupEvent119({ firstHasTag19: true });
    const invalidEvent119Gate = trace(1, 1, 0, 0, 1, invalidSample);
    const event119 = advanceNativeEvent113AfterPetGate(
      event119Case.game, event119Case.source, petGateMiss, invalidEvent119Gate,
    );
    assert.equal(event119.status, 'unknown-event113-continuation-after-event119-gate');
    assert.equal(event119.reason, 'event119-level-gate-rng-unknown');
    assert.equal(event119.gateSampleReason, 'random-value-out-of-range');
    assert.equal(event119.invalidSample, invalidSample);
    assert.equal(event119.randomDraws, 6);
    assert.deepEqual(invalidEvent119Gate.consumed, [1, 1, 0, 0, 1, invalidSample]);
    assert.equal(event119Case.first.attack, 150);
    assert.equal(event119Case.game.nativeHistoryEvents.length, 0);
  }
});

test('event119 apprentice selection and tag gates reject invalid raw samples before choosing effects', () => {
  const selectionCase = setupEvent119({ firstHasTag19: true });
  const invalidSelection = trace(1, 1, 0, 0, 1, 0, null);
  const selectionResult = advanceNativeEvent113AfterPetGate(
    selectionCase.game, selectionCase.source, petGateMiss, invalidSelection,
  );
  assert.equal(selectionResult.status, 'unknown-event113-continuation-after-event119-gate');
  assert.equal(selectionResult.reason, 'event119-apprentice-selection-rng-unknown');
  assert.equal(selectionResult.rangeSampleReason, 'random-value-out-of-range');
  assert.equal(selectionResult.invalidSample, null);
  assert.equal(selectionResult.randomDraws, 7);
  assert.equal(selectionCase.first.attack, 150);
  assert.equal(selectionCase.game.nativeHistoryEvents.length, 0);

  for (const invalidSample of [null, '0.5', true, 1.00000001]) {
    const tagCase = setupEvent119({ firstHasTag19: true });
    const invalidTagGate = trace(1, 1, 0, 0, 1, 0, 0.9, 0.1, invalidSample);
    const tagResult = advanceNativeEvent113AfterPetGate(
      tagCase.game, tagCase.source, petGateMiss, invalidTagGate,
    );
    assert.equal(tagResult.status, 'unknown-event113-continuation-after-event119-gate');
    assert.equal(tagResult.reason, 'event119-tag19-rng-unknown');
    assert.equal(tagResult.rngReason, 'random-value-out-of-range');
    assert.equal(tagResult.invalidSample, invalidSample);
    assert.equal(tagResult.randomDraws, 9);
    assert.deepEqual(invalidTagGate.consumed, [1, 1, 0, 0, 1, 0, 0.9, 0.1, invalidSample]);
    assert.equal(tagCase.first.attack, 150);
    assert.equal(tagCase.game.nativeHistoryEvents.length, 0);
  }
});

test('event119 does not invent an enemy relation from an invalid post-attack sample', () => {
  const { game, source, first, second } = setupEvent119();
  const rng = trace(1, 1, 0, 0, 1, 0, 0.9, 0.1, null);

  const result = advanceNativeEvent113AfterPetGate(game, source, petGateMiss, rng);

  assert.equal(result.status, 'event119-early-return');
  assert.equal(result.relationshipMutation.status, 'unknown-enemy-gate-rng');
  assert.equal(result.relationshipMutation.rngReason, 'random-value-out-of-range');
  assert.equal(result.relationshipMutation.invalidSample, null);
  assert.equal(first.attack, 50, 'the preceding attack effect remains applied before the unknown later draw');
  assert.deepEqual(first.enemies, []);
  assert.deepEqual(second.enemies, []);
  assert.equal(result.randomDraws, 9);
  assert.deepEqual(rng.consumed, [1, 1, 0, 0, 1, 0, 0.9, 0.1, null]);
});

test('C258 tag-4 keeps D11 unknown only when tag-20/21 side routes diverge', () => {
  const event111 = setup();
  const event111Roll = trace(0, 0, 0);
  event111.source.tags = [4, 20];
  const unknownLow = advanceNativeEvent113AfterPetGate(
    event111.game, event111.source, petGateMiss, event111Roll,
  );
  assert.equal(unknownLow.status, 'unknown-event113-predecessor-tag4-threshold');
  assert.equal(unknownLow.thresholdStatus, 'unresolved-D11-reaching-definition-at-0x00B1C264');
  assert.equal(Object.hasOwn(unknownLow, 'predecessorThreshold'), false);
  assert.equal(unknownLow.randomDraws, 1);
  assert.deepEqual(event111Roll.consumed, [0]);

  const unknownHigh = setup();
  const highRoll = trace(1, 0, 0);
  unknownHigh.source.tags = [4];
  const highResult = advanceNativeEvent113AfterPetGate(
    unknownHigh.game, unknownHigh.source, petGateMiss, highRoll,
  );
  assert.equal(highResult.status, 'scheduled',
    'with neither tag 20 nor tag 21, both D11 comparison outcomes rejoin event113');
  assert.equal(highResult.predecessorRoll, 1);
  assert.equal(highResult.predecessorThreshold, null,
    'the implementation must leave D11 unresolved even when its value cannot affect this route');
  assert.equal(highResult.randomDraws, 3);
  assert.deepEqual(highRoll.consumed, [1, 0, 0]);
  assert.deepEqual(unknownHigh.game.pendingNativeRelationshipProposals.map(({ eventId }) => eventId), [113]);
});

test('known D10 C258 hit routes tag20/21 to event111/110 and returns before later RNG', () => {
  const event111 = setup();
  const event111Roll = trace(0, 0, 0);
  event111.source.tags = [20];
  const withFlag = advanceNativeEvent113AfterPetGate(
    event111.game, event111.source, petGateMiss, event111Roll,
  );
  assert.equal(withFlag.status, 'event111-early-return');
  assert.equal(withFlag.predecessorThreshold, 1 / 3600);
  assert.equal(withFlag.feel, 30);
  assert.equal(withFlag.randomDraws, 1);
  assert.deepEqual(event111Roll.consumed, [0]);

  const event110 = setup();
  const event110Roll = trace(0);
  event110.source.tags = [21];
  event110.source.nativeFlags = [];
  const withoutFlag = advanceNativeEvent113AfterPetGate(
    event110.game, event110.source, petGateMiss, event110Roll,
  );
  assert.equal(withoutFlag.status, 'event110-early-return');
  assert.equal(withoutFlag.predecessorThreshold, 1 / 3600);
  assert.equal(withoutFlag.feel, 30);
  assert.equal(withoutFlag.randomDraws, 1);
  assert.deepEqual(event110Roll.consumed, [0]);
});

test('D10 event110/111 early returns capture exact personal and sect writer payloads', () => {
  const event110 = setup();
  event110.source.tags = [21];
  event110.source.nativeFlags = [];
  event110.game.nativeYearCache = 12;
  const event110Result = advanceNativeEvent113AfterPetGate(
    event110.game, event110.source, petGateMiss, trace(0),
  );
  assert.equal(event110Result.status, 'event110-early-return');
  assert.equal(event110Result.historyStatus,
    'hash-pinned-personal-and-sect-formatters; resource-keys-resolved');
  assert.deepEqual(event110Result.personalHistoryPayload, [110, event110.source.id]);
  assert.deepEqual(event110Result.personalHistoryInputPayload, [12, 110, event110.source.id]);
  assert.deepEqual(event110Result.sectHistoryPayload, [110, event110.source.id]);
  assert.deepEqual(event110.source.nativeHistoryEvents.at(-1).payload, [110, event110.source.id]);
  assert.deepEqual(event110.source.nativeHistoryEvents.at(-1).nativeInputPayload,
    [12, 110, event110.source.id]);
  assert.ok(Number.isSafeInteger(event110.source.nativeHistoryEvents.at(-1).nativeHistorySequence),
    'event110 personal history receives a local archive-order token');
  assert.deepEqual(event110.game.nativeHistoryEvents.at(-1), {
    eventId: 110,
    relatedPersonId: event110.source.id,
    payload: [110, event110.source.id],
    season: event110.game.nativeHistoryEvents.at(-1).season,
    nativeYear: 12,
    nativeYearKnown: true,
  });
  assert.equal(isValidGameSave(event110.game), true);

  const event111 = setup();
  event111.source.tags = [20];
  event111.source.nativePetId = -1;
  event111.source.nativePetIdKnown = true;
  event111.game.nativeYearCache = 12;
  const event111Result = advanceNativeEvent113AfterPetGate(
    event111.game, event111.source, petGateMiss, trace(0),
  );
  assert.equal(event111Result.status, 'event111-early-return');
  assert.equal(event111Result.historyStatus,
    'hash-pinned-personal-and-sect-formatters; resource-keys-resolved');
  assert.deepEqual(event111Result.personalHistoryPayload, [111, -1, event111.source.id]);
  assert.deepEqual(event111Result.personalHistoryInputPayload, [12, 111, -1, event111.source.id]);
  assert.deepEqual(event111Result.sectHistoryPayload, [111, -1, event111.source.id]);
  assert.deepEqual(event111.source.nativeHistoryEvents.at(-1).payload,
    [111, -1, event111.source.id]);
  assert.ok(Number.isSafeInteger(event111.source.nativeHistoryEvents.at(-1).nativeHistorySequence),
    'event111 personal history receives a local archive-order token');
  assert.deepEqual(event111.game.nativeHistoryEvents.at(-1).payload,
    [111, -1, event111.source.id]);
  assert.equal(isValidGameSave(event111.game), true);
  const stored = new Map();
  const browserStorage = {
    getItem(key) { return stored.get(key) ?? null; },
    setItem(key, value) { stored.set(key, value); },
  };
  assert.equal(saveGame(event111.game, browserStorage), true);
  const reloaded = loadSavedGame(browserStorage);
  assert.deepEqual(
    reloaded.disciples.find(({ id }) => id === event111.source.id).nativeHistoryEvents.at(-1),
    event111.source.nativeHistoryEvents.at(-1),
    'the personal event111 raw payload survives local save/reload',
  );

  const unknownPet = setup();
  unknownPet.source.tags = [20];
  unknownPet.source.nativePetIdKnown = false;
  const unknownPetResult = advanceNativeEvent113AfterPetGate(
    unknownPet.game, unknownPet.source, petGateMiss, trace(0),
  );
  assert.equal(unknownPetResult.status, 'event111-early-return');
  assert.equal(unknownPetResult.historyStatus, 'unknown-event111-pet-payload');
  assert.equal(unknownPet.source.nativeHistoryEvents.length, 0);
  assert.equal(unknownPet.game.nativeHistoryEvents.length, 0);
  assert.equal(isValidGameSave(unknownPet.game), true);

  const invalidPet = setup();
  invalidPet.source.tags = [20];
  invalidPet.source.nativePetId = -2;
  invalidPet.source.nativePetIdKnown = true;
  const invalidPetResult = advanceNativeEvent113AfterPetGate(
    invalidPet.game, invalidPet.source, petGateMiss, trace(0),
  );
  assert.equal(invalidPetResult.status, 'event111-early-return');
  assert.equal(invalidPetResult.historyStatus, 'unknown-event111-pet-payload');
  assert.equal(invalidPet.source.nativeHistoryEvents.length, 0,
    'event111 rejects pet sentinels below the confirmed -1 boundary');
  assert.equal(invalidPet.game.nativeHistoryEvents.length, 0);
});

test('event115 checklive miss routes dead and ascended partners to events 117 and 138', () => {
  for (const { fly, eventId } of [{ fly: false, eventId: 117 }, { fly: true, eventId: 138 }]) {
    const { game, source, candidate } = setup();
    source.partnerId = candidate.id;
    source.nativePetId = -1;
    source.nativePetIdKnown = true;
    game.nativeYearCache = 12;
    candidate.alive = false;
    candidate.fly = fly;
    const rng = trace(1, 1, 1, 0);

    const result = advanceNativeEvent113AfterPetGate(game, source, petGateMiss, rng);

    assert.equal(result.status, `event${eventId}-early-return`);
    assert.equal(result.event115ContinuationReason, 'event115-checklive-dead-partner');
    assert.equal(result.feel, 5, 'the native branch applies source.feel -= 5');
    assert.equal(source.nativeOnChange, true);
    assert.deepEqual(result.personalHistoryPayload, [eventId, -1, source.id]);
    assert.deepEqual(result.personalHistoryInputPayload, [12, eventId, -1, source.id]);
    assert.deepEqual(source.nativeHistoryEvents.at(-1).payload, [eventId, -1, source.id]);
    assert.deepEqual(game.nativeHistoryEvents.at(-1).payload, [eventId, -1, source.id]);
    assert.equal(result.randomDraws, 4, 'the 117/138 branch returns before consuming later RNG');
    assert.deepEqual(rng.consumed, [1, 1, 1, 0]);
    assert.equal(isValidGameSave(game), true);

    const stored = new Map();
    const browserStorage = {
      getItem(key) { return stored.get(key) ?? null; },
      setItem(key, value) { stored.set(key, value); },
    };
    assert.equal(saveGame(game, browserStorage), true);
    const reloaded = loadSavedGame(browserStorage);
    assert.deepEqual(
      reloaded.disciples.find(({ id }) => id === source.id).nativeHistoryEvents.at(-1),
      source.nativeHistoryEvents.at(-1),
      `event ${eventId} personal history survives local save/reload`,
    );
  }
});

test('event115 stops at an explicitly unknown checklive field before dead-partner routing', () => {
  const { game, source, candidate } = setup();
  source.partnerId = candidate.id;
  source.nativePetId = -1;
  source.nativePetIdKnown = true;
  candidate.alive = false;
  candidate.fly = false;
  candidate.isPet = false;
  candidate.nativeIsPetKnown = false;
  const rng = trace(1, 1, 1, 0);

  const result = advanceNativeEvent113AfterPetGate(game, source, petGateMiss, rng);

  assert.equal(result.status, 'unknown-event113-continuation-after-event115-gate');
  assert.equal(result.continuationReason, 'event115-checklive-inputs-unknown');
  assert.equal(result.unknownLifecycleField, 'isPet');
  assert.equal(result.randomDraws, 4);
  assert.deepEqual(rng.consumed, [1, 1, 1, 0]);
  assert.equal(source.feel, 10, 'an unknown checklive input does not invent an event117/138 feel effect');
  assert.equal(source.nativeHistoryEvents.length, 0);
  assert.equal(game.nativeHistoryEvents.length, 0);
  assert.equal(isValidGameSave(game), true);
});

test('event115 partner-equals-pet branch falls through to the event118 gate', () => {
  const { game, source, candidate: petPartner } = setup();
  Object.assign(petPartner, {
    alive: true,
    isPet: true,
    leave: false,
    onevent: false,
    guest: false,
    fly: false,
  });
  source.partnerId = petPartner.id;
  source.nativePetId = petPartner.id;
  source.nativePetIdKnown = true;
  source.nativeLevelL = 0;

  const result = advanceNativeEvent113AfterPetGate(game, source, petGateMiss, trace(1, 1, 1, 0, 1, 1));

  assert.equal(result.event115ContinuationReason, 'event115-partner-equals-pet-falls-through-to-event118');
  assert.equal(result.event118ContinuationReason, 'event118-gate-miss');
  assert.equal(result.event118GateRoll, 1);
  assert.equal(result.continuationOffset, '0x00B1C770', 'the modeled event119 gate records the next continuation');
});

test('event118 preserves a known flying-apprentice checklive prefix with incomplete later flags', () => {
  const { game, source, first } = setupEvent119({ firstHasTag19: true });
  source.partnerId = first.id;
  source.nativePetId = first.id;
  source.nativePetIdKnown = true;
  first.isPet = true;
  first.fly = true;
  first.nativeFlyKnown = true;
  first.nativeOverviewEligibilityKnown = false;

  const result = advanceNativeEvent113AfterPetGate(
    game, source, petGateMiss, trace(1, 1, 0, 0, 0, 0.5, 0.1, 0.9, 0.2),
  );

  assert.equal(first.alive, false,
    'event118 calls root.checklive in list order, so known fly=true sets live=false before later fields');
  assert.equal(first.nativeOnChange, true);
  assert.equal(first.nativeHistoryEvents.some(({ eventId }) => eventId === 118), false);
  assert.ok(result.status.startsWith('unknown-event113-continuation-')
    || result.status === 'event119-early-return');
});

test('event115 partner=-1 branch applies event113 proposal effects without another RNG draw', () => {
  const { game, source, candidate, friend } = setup();
  source.friends = [candidate.id, friend.id];
  candidate.refriends = [source.id];
  friend.refriends = [source.id];
  source.partnerId = null;
  source.nativePetId = candidate.id;
  source.nativePetIdKnown = true;

  const rng = trace(1, 1, 1, 0);
  const result = advanceNativeEvent113AfterPetGate(game, source, petGateMiss, rng);

  assert.equal(result.status, 'scheduled');
  assert.equal(result.event115ContinuationReason, 'event115-no-partner-event113-proposal');
  assert.deepEqual(result.payload, [113, source.id, candidate.id]);
  assert.equal(result.randomDraws, 4);
  assert.deepEqual(rng.consumed, [1, 1, 1, 0], 'the event113 re-entry does not consume extra selector RNG');
  assert.equal(source.onevent, true);
  assert.equal(source.nativeOnChange, true);
  assert.deepEqual(game.pendingNativeRelationshipProposals.map(({ eventId, sourceId, candidateId }) => (
    [eventId, sourceId, candidateId]
  )), [[113, source.id, candidate.id]]);
  assert.deepEqual(source.friends, [friend.id], 'native blankfriends skips the shifted second entry');
  assert.deepEqual(candidate.refriends, []);
  assert.deepEqual(friend.refriends, [source.id]);
  assert.equal(isValidGameSave(game), true);
});

test('event113 keeps an unknown imported source friend list unresolved before blankfriends writes', () => {
  const { game, source, candidate } = setup();
  source.nativeRelationshipsKnown = false;
  source.nativeFriendsKnown = false;
  source.nativeTagsKnown = true;
  source.nativeConstructorListsKnown = false;
  source.nativeImportedRecord = { tags: [] };
  source.friends = [];
  source.partnerId = null;
  source.nativePetId = candidate.id;
  source.nativePetIdKnown = true;

  const rng = trace(1, 1, 1, 0);
  const result = advanceNativeEvent113AfterPetGate(game, source, petGateMiss, rng);

  assert.equal(result.status, 'unknown-event113-friends');
  assert.equal(result.event115ContinuationReason, 'event115-no-partner-event113-proposal');
  assert.deepEqual(rng.consumed, [1, 1, 1, 0]);
  assert.equal(source.onevent, false);
  assert.deepEqual(source.friends, []);
  assert.deepEqual(game.pendingNativeRelationshipProposals, []);
});

test('event113 keeps an unknown reciprocal refriends list unresolved before blankfriends writes', () => {
  const { game, source, candidate: friend } = setup();
  source.nativeRelationshipsKnown = false;
  source.nativeFriendsKnown = true;
  source.nativeTagsKnown = true;
  source.nativeConstructorListsKnown = false;
  source.nativeImportedRecord = { friends: [friend.id], tags: [] };
  source.friends = [friend.id];
  source.partnerId = null;
  source.nativePetId = friend.id;
  source.nativePetIdKnown = true;
  friend.nativeRelationshipsKnown = false;
  friend.nativeRefriendsKnown = false;
  friend.nativeConstructorListsKnown = false;
  friend.nativeImportedRecord = {};
  friend.refriends = [source.id];

  const rng = trace(1, 1, 1, 0);
  const result = advanceNativeEvent113AfterPetGate(game, source, petGateMiss, rng);

  assert.equal(result.status, 'unknown-event113-blankfriends-record');
  assert.equal(result.friendId, friend.id);
  assert.deepEqual(rng.consumed, [1, 1, 1, 0]);
  assert.equal(source.onevent, false);
  assert.deepEqual(source.friends, [friend.id]);
  assert.deepEqual(friend.refriends, [source.id]);
  assert.deepEqual(game.pendingNativeRelationshipProposals, []);
});

test('event115 partner=-1 with missing pet still applies event113 onevent and blankfriends effects', () => {
  const { game, source, friend } = setup();
  source.friends = [friend.id];
  friend.refriends = [source.id];
  source.partnerId = null;
  source.nativePetId = -1;
  source.nativePetIdKnown = true;

  const rng = trace(1, 1, 1, 0);
  const result = advanceNativeEvent113AfterPetGate(game, source, petGateMiss, rng);

  assert.equal(result.status, 'scheduled-prompt-skipped-missing-pet');
  assert.equal(result.event115ContinuationReason, 'event115-no-partner-event113-proposal');
  assert.deepEqual(result.payload, [113, source.id, -1]);
  assert.equal(result.randomDraws, 4);
  assert.deepEqual(rng.consumed, [1, 1, 1, 0]);
  assert.equal(source.onevent, true);
  assert.deepEqual(source.friends, []);
  assert.deepEqual(friend.refriends, []);
  assert.deepEqual(game.pendingNativeRelationshipProposals, []);
  assert.equal(isValidGameSave(game), true);
});

test('advanceSeason routes the event115 partner=-1 branch into the live event113 prompt queue', () => {
  const { game, source, candidate } = setup();
  Object.assign(source, {
    age: 25,
    onevent: false,
    leave: false,
    nativeFlags: [1],
    nativePartnerKnown: true,
    nativePartner0Known: true,
    nativePar0Known: true,
    nativeEnemy0Known: true,
    partnerId: null,
    nativePetId: candidate.id,
    nativePetIdKnown: true,
    nativeRelationshipsKnown: true,
    nativePartner0Known: true,
    nativePar0Known: true,
    nativeEnemy0Known: true,
    nativeMasterKnown: true,
    masterId: -1,
    sexCode: 3,
    tags: [],
    friends: [],
    refriends: [],
    enemies: [],
    apprenticeIds: [],
  });
  const rng = trace(...[
    ...Array(18).fill(0.99), // cday, adday growth and earlier selector gates miss
    1, 1, 1, 0, // C258, event113 preselector/rarity misses, then event115 hit
    ...Array(6).fill(0.99), // later people continue their own adday gates
  ]);

  const result = advanceSeason(game, rng);
  const [proposal] = result.nativeEvent113ProposalEvents;

  assert.equal(result.nativeEvent113ProposalEvents.length, 1);
  assert.equal(proposal.status, 'scheduled');
  assert.equal(proposal.event115ContinuationReason, 'event115-no-partner-event113-proposal');
  assert.equal(proposal.randomDraws, 4);
  assert.deepEqual(proposal.payload, [113, source.id, candidate.id]);
  assert.equal(source.onevent, true);
  assert.deepEqual(game.pendingNativeRelationshipProposals.map(({ eventId, sourceId, candidateId }) => (
    [eventId, sourceId, candidateId]
  )), [[113, source.id, candidate.id]]);
  assert.deepEqual(rng.consumed.slice(18, 22), [1, 1, 1, 0]);
  assert.equal(isValidGameSave(game), true);
});

test('event115 success validates both writers and persists personal history on reload', () => {
  const { game, source, candidate: partner } = setup();
  Object.assign(partner, {
    alive: true,
    isPet: false,
    leave: false,
    onevent: false,
    guest: false,
    fly: false,
  });
  source.partnerId = partner.id;
  source.nativePetId = -1;
  source.nativePetIdKnown = true;
  game.nativeYearCache = 12;

  const result = advanceNativeEvent113AfterPetGate(game, source, petGateMiss, trace(1, 1, 1, 0));

  assert.equal(result.status, 'event115-early-return');
  assert.deepEqual(result.personalHistoryPayload, [115, -1, partner.id]);
  assert.deepEqual(result.personalHistoryInputPayload, [12, 115, -1, partner.id]);
  assert.deepEqual(partner.nativeHistoryEvents.at(-1).payload, [115, -1, partner.id]);
  assert.ok(Number.isSafeInteger(partner.nativeHistoryEvents.at(-1).nativeHistorySequence),
    'the mapped personal writer receives a save-export ordering token');
  assert.deepEqual(game.nativeHistoryEvents.at(-1).payload, [115, -1, partner.id]);
  assert.equal(isValidGameSave(game), true);

  const stored = new Map();
  const browserStorage = {
    getItem(key) { return stored.get(key) ?? null; },
    setItem(key, value) { stored.set(key, value); },
  };
  assert.equal(saveGame(game, browserStorage), true);
  const reloaded = loadSavedGame(browserStorage);
  assert.deepEqual(reloaded.nativeHistoryEvents, [], 'the native sect feed is transient and is cleared on save');
  assert.deepEqual(
    reloaded.disciples.find(({ id }) => id === partner.id).nativeHistoryEvents.at(-1),
    partner.nativeHistoryEvents.at(-1),
  );
});

test('event119 applies its attack and history effect when the first apprentice lacks tag 19', () => {
  const { game, source, first, second } = setupEvent119();
  const rng = trace(1, 1, 0, 0, 1, 0, 0.9, 0.1, 0.05);

  const result = advanceNativeEvent113AfterPetGate(game, source, petGateMiss, rng);

  assert.equal(result.status, 'event119-early-return');
  assert.equal(result.firstApprenticeId, first.id);
  assert.equal(result.secondApprenticeId, second.id);
  assert.equal(result.previousAttack, 150);
  assert.equal(first.attack, 50);
  assert.deepEqual(first.enemies, [second.id]);
  assert.deepEqual(second.enemies, [first.id]);
  assert.deepEqual(first.nativeHistoryEvents.at(-1).payload, [119, second.id, first.id]);
  assert.deepEqual(second.nativeHistoryEvents.at(-1).payload, [119, second.id, first.id]);
  assert.deepEqual(game.nativeHistoryEvents.at(-1).payload, [119, second.id, first.id]);
  assert.equal(isValidGameSave(game), true);
  const stored = new Map();
  const browserStorage = {
    getItem(key) { return stored.get(key) ?? null; },
    setItem(key, value) { stored.set(key, value); },
  };
  assert.equal(saveGame(game, browserStorage), true);
  const reloaded = loadSavedGame(browserStorage);
  assert.deepEqual(
    reloaded.disciples.find(({ id }) => id === first.id).nativeHistoryEvents.at(-1),
    first.nativeHistoryEvents.at(-1),
    'the event119 personal history and payload metadata survive local save/reload',
  );
  assert.equal(result.randomDraws, 9);
  assert.deepEqual(rng.consumed, [1, 1, 0, 0, 1, 0, 0.9, 0.1, 0.05]);
});

test('event119 preserves a known flying-prefix side effect when later checklive inputs are unknown', () => {
  const { game, source, first, second } = setupEvent119();
  first.fly = true;
  first.nativeFlyKnown = true;
  first.nativeOverviewEligibilityKnown = false;
  const rng = trace(1, 1, 0, 0, 1, 0, 0.9, 0.1, 0.05);

  const result = advanceNativeEvent113AfterPetGate(game, source, petGateMiss, rng);

  assert.equal(result.reason, 'event119-first-apprentice-not-live');
  assert.equal(result.randomDraws, 8,
    'both apprentice selections precede the first selected apprentice checklive');
  assert.equal(first.alive, false,
    'root.checklive sets the known flying apprentice not live before later fields are read');
  assert.equal(first.nativeOnChange, true);
  assert.equal(second.alive, true);
  assert.equal(first.attack, 150);
  assert.equal(game.nativeHistoryEvents.some(({ eventId }) => eventId === 119), false);
  assert.deepEqual(rng.consumed, [1, 1, 0, 0, 1, 0, 0.9, 0.1]);
});

test('event119 tag-19 unpartnered path reaches the rare-creation miss return', () => {
  const { game, source, first, second } = setupEvent119({ firstHasTag19: true });
  const rng = trace(1, 1, 0, 0, 1, 0, 0.9, 0.1, 0.05, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9,
    0.11, 0.22, 0.33, 0.44, 0.55, 0.66, 0.77);

  const result = advanceNativeEvent113AfterPetGate(game, source, petGateMiss, rng);

  assert.equal(result.status, 'event119-tag19-present-no-effect-early-return');
  assert.equal(result.continuationOffset, '0x00B0D37C');
  assert.equal(result.branchOffset, '0x00B200F8');
  assert.equal(first.attack, 150);
  assert.deepEqual(first.enemies, []);
  assert.deepEqual(second.enemies, []);
  assert.equal(first.nativeHistoryEvents.length, 0);
  assert.equal(second.nativeHistoryEvents.length, 0);
  assert.equal(game.nativeHistoryEvents.length, 0);
  assert.equal(result.randomDraws, 24);
  assert.deepEqual(rng.consumed, [1, 1, 0, 0, 1, 0, 0.9, 0.1, 0.05, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9,
    0.11, 0.22, 0.33, 0.44, 0.55, 0.66, 0.77]);
});

test('event119 propagates an unknown nested adday creator RNG result', () => {
  const { game, source } = setupEvent119({ firstHasTag19: true });
  const initialPersonCount = game.disciples.length;
  const rng = trace(1, 1, 0, 0, 1, 0, 0.9, 0.1, 0.05, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9,
    0.11, 0.22, 0.33, 0.44, 0.55, 0.66, 0, 0.5, 0, 0, 0, 0, 0, null);
  rng.rangeInt = (minInclusive) => minInclusive;

  const result = advanceNativeEvent113AfterPetGate(game, source, petGateMiss, rng);

  assert.equal(result.status, 'unknown-event113-continuation-after-event119-gate');
  assert.equal(result.reason, 'event119-rare-person-creator-rng-unknown');
  assert.equal(result.creatorFailure, 'adday-guest-type1-random-value-out-of-range');
  assert.equal(result.continuationOffset, '0x00B20144');
  assert.equal(result.randomDraws, 51);
  assert.equal(game.disciples.length, initialPersonCount, 'an unknown nested creator result does not append a guest');
  assert.deepEqual(rng.consumed, [1, 1, 0, 0, 1, 0, 0.9, 0.1, 0.05, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9,
    0.11, 0.22, 0.33, 0.44, 0.55, 0.66, 0, 0.5, 0, 0, 0, 0, 0, null]);
});

test('C258 values at and above the D10 literal take the native B.LE continuation', () => {
  const { game, source, candidate } = setup();
  const rng = trace(1 / 3600, 0, 0);

  // Random.value is converted to float32 before the double comparison, so
  // this literal input rounds to the adjacent float above D10 (exact equality
  // is not representable by the RNG result).
  assert.ok(Math.fround(1 / 3600) > 1 / 3600);

  const result = advanceNativeEvent113AfterPetGate(game, source, petGateMiss, rng);

  assert.equal(result.status, 'scheduled');
  assert.equal(result.predecessorThreshold, 1 / 3600);
  assert.equal(result.randomDraws, 3);
  assert.deepEqual(rng.consumed, [1 / 3600, 0, 0]);
  assert.equal(game.pendingNativeRelationshipProposals[0].candidateId, candidate.id);
});

test('unmodeled eventnum-93 guest expiry stops later shared adday roster processing', () => {
  const { game, source, candidate } = setup();
  game.disciples = [source, candidate];
  Object.assign(source, {
    age: 25,
    guest: true,
    alive: true,
    fly: false,
    isPet: false,
    leave: false,
    eventNum: 93,
    eventTime: 1,
    nativeAgeKnown: true,
    tags: [],
    nativeTagsKnown: true,
  });
  Object.assign(candidate, {
    age: 25,
    guest: false,
    alive: true,
    fly: false,
    isPet: false,
    leave: false,
    eventNum: -1,
    eventTime: 0,
  });
  const candidateAge = candidate.age;
  const rng = () => 0.99;
  rng.rangeInt = (minimum) => minimum;

  const result = advanceSeason(game, rng);

  assert.equal(source.eventTime, 0, 'the known guest timer decrement is retained');
  assert.deepEqual(result.nativeGuestUnresolvedEventExpirations, [{
    personId: source.id,
    eventNum: 93,
    eventTime: 0,
    status: 'expiry-effect-unresolved',
  }]);
  assert.deepEqual(result.nativeAddayRngOrderStop, {
    sourcePersonId: source.id,
    callSite: 'eventnum93-expiry-adday-prefix',
    unresolvedStatus: 'unknown-native-eventnum93-adday-rng-prefix',
    consumedDraws: null,
    drawCountUnknown: true,
  });
  assert.ok(result.nativeAddayRngOrderSkippedPeople.some((entry) => (
    entry.personId === candidate.id && entry.status === 'skipped-after-unresolved-shared-rng-prefix'
  )));
  assert.equal(candidate.age, candidateAge, 'the later resident is not advanced from a shifted stream');
});

test('eventnum-93 guest countdown above one does not taint the adday RNG stream', () => {
  const { game, source } = setup();
  game.disciples = [source];
  Object.assign(source, {
    age: 25,
    guest: true,
    alive: true,
    fly: false,
    isPet: false,
    leave: false,
    eventNum: 93,
    eventTime: 2,
    nativeAgeKnown: true,
  });
  const rng = () => 0.99;
  rng.rangeInt = (minimum) => minimum;

  const result = advanceSeason(game, rng);

  assert.equal(source.eventTime, 1);
  assert.equal(result.nativeAddayRngOrderStop, null);
  assert.deepEqual(result.nativeGuestUnresolvedEventExpirations, []);
});

test('event113 age, flags, partner, and candidate gates preserve their draw boundary', () => {
  const age = setup();
  age.source.nativeFlags = [];
  age.candidate.age = 15;
  age.game.nativeYearCache = 12;
  const ageRng = trace(1, 0, 0);
  const ageResult = advanceNativeEvent113FromPetGateMiss(age.game, age.source, ageRng);
  assert.equal(ageResult.status, 'applied-event112-pet-transformation');
  assert.equal(ageResult.randomDraws, 2);
  assert.deepEqual(ageRng.consumed, [1, 0]);
  assert.deepEqual(age.source.nativeFlags, [1]);
  assert.equal(age.source.nativeOnChange, true);
  assert.deepEqual(age.source.nativeHistoryEvents.at(-1), {
    eventId: 112,
    payloadOffset: 1,
    payload: [112, age.source.id, age.candidate.id],
    nativeInputPayload: [12, 112, age.source.id, age.candidate.id],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 1 年 1 月上旬',
    nativeHistorySequence: 0,
    nativeYear: 12,
    nativeYearKnown: true,
    relatedPersonId: age.source.id,
  });
  assert.deepEqual(age.game.nativeHistoryEvents.at(-1), {
    eventId: 112,
    relatedPersonId: age.source.id,
    payload: [112, age.source.id, age.candidate.id],
    season: '第 1 年 1 月上旬',
    nativeYear: 12,
    nativeYearKnown: true,
  });
  assert.equal(isValidGameSave(age.game), true);

  const flags = setup();
  flags.source.nativeFlags = [];
  const flagsRng = trace(1, 1, 0);
  const flagsResult = advanceNativeEvent113FromPetGateMiss(flags.game, flags.source, flagsRng);
  assert.equal(flagsResult.status, 'event113-flag-gate-miss');
  assert.equal(flagsResult.randomDraws, 3);
  assert.deepEqual(flagsRng.consumed, [1, 1, 0]);

  const partner = setup();
  partner.source.partnerId = partner.friend.id;
  const partnerRng = trace(1, 1, 0);
  const partnerResult = advanceNativeEvent113FromPetGateMiss(partner.game, partner.source, partnerRng);
  assert.equal(partnerResult.status, 'event113-partner-gate-miss');
  assert.equal(partnerResult.randomDraws, 3);
  assert.deepEqual(partnerRng.consumed, [1, 1, 0]);

  const missingPet = setup();
  missingPet.source.nativePetId = 99999;
  const missingPetRng = trace(1, 1, 0);
  const missingPetResult = advanceNativeEvent113FromPetGateMiss(
    missingPet.game, missingPet.source, missingPetRng,
  );
  assert.equal(missingPetResult.status, 'unknown-event113-pet-record');
  assert.equal(missingPetResult.randomDraws, 3);
  assert.deepEqual(missingPetRng.consumed, [1, 1, 0]);
});

test('unrelated pet outcomes do not enter the event113 RNG path', () => {
  const { game, source } = setup();
  let calls = 0;
  const result = advanceNativeEvent113AfterPetGate(
    game, source, { status: 'created' }, () => { calls += 1; return 0; },
  );
  assert.equal(result.status, 'not-entered');
  assert.equal(result.randomDraws, 0);
  assert.equal(calls, 0);
});
