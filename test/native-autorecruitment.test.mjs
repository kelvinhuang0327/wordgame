import test from 'node:test';
import assert from 'node:assert/strict';
import {
  createGame,
  createNativeAutoRecruitment as nativeCreateNativeAutoRecruitment,
  advanceSeason as nativeAdvanceSeason,
  isValidGameSave,
  NATIVE_AUTO_RECRUITMENT_CHANCE,
  resolveNativeEvent51Proposal,
  resolveNativeAutoRecruitment,
  loadSavedGame,
  saveGame,
} from '../src/game.mjs';
import { beautifyNativePersonAppearance } from '../src/native-person-appearance.mjs';
import { withExplicitTestIntegerRange } from './helpers/native-rng-fixtures.mjs';

function advanceSeason(game, rng) {
  return nativeAdvanceSeason(game, rng === undefined ? undefined : withExplicitTestIntegerRange(rng));
}

function createNativeAutoRecruitment(game, caller, persons0, rng, reservedPeople) {
  return nativeCreateNativeAutoRecruitment(
    game, caller, persons0,
    rng === undefined ? undefined : withExplicitTestIntegerRange(rng),
    reservedPeople,
  );
}

function eligibleRouteState() {
  const game = createGame('招募路徑測試');
  const caller = game.disciples[0];
  const target = game.disciples[1];
  caller.nativeLevelL = 1;
  caller.nativeRelationshipsKnown = true;
  caller.apprenticeIds = [];
  caller.sexCode = 3;
  caller.nativePar0Known = true;
  caller.nativeEnemy0Known = true;
  caller.nativePartner0Known = true;
  caller.fami = 1;
  target.fami = 7;
  target.nativeLevelL = 2;
  return { game, caller, target, persons0: [...game.disciples] };
}

function nativeCreationRng(
  highBranchRoll = null,
  invalidDraw = null,
  invalidSample = '0.5',
  growthPrelude = false,
  onDraw = null,
) {
  let draw = 0;
  let drawingRange = false;
  const rng = () => {
    draw += 1;
    onDraw?.(draw);
    if (draw === invalidDraw) return invalidSample;
    if (drawingRange) return Math.fround(0.999999);
    if (growthPrelude && draw <= 2) return 0.99;
    const recruitmentGateDraw = growthPrelude ? 57 : 55;
    return draw === recruitmentGateDraw && highBranchRoll !== null ? highBranchRoll : 0;
  };
  rng.rangeFloat = (min, max) => {
    drawingRange = true;
    let sample;
    try { sample = rng(); } finally { drawingRange = false; }
    const min32 = Math.fround(min);
    const max32 = Math.fround(max);
    const value32 = Math.fround(sample);
    return Math.fround(
      Math.fround(min32 * value32)
        + Math.fround(max32 * Math.fround(1 - value32)),
    );
  };
  return rng;
}

function offerRng() {
  // The event-branch roll follows both equip.initname suffix draws in each
  // reached root.createquip call. Keep this offset explicit so new native
  // draws cannot silently turn an event164 fixture into event51.
  return nativeCreationRng(0.9);
}

function event51Rng() {
  // The low half of person.adday's final branch queues event51.
  return nativeCreationRng(0.1);
}

test('automatic recruitment stops before RNG when the caller ID is duplicated in the local roster', () => {
  const { game, caller, persons0 } = eligibleRouteState();
  const duplicate = structuredClone(caller);
  game.disciples.push(duplicate);
  const beforePersonIds = game.disciples.map(({ id }) => id);
  const beforeEquipmentCount = game.equipment.length;
  let draws = 0;

  const result = createNativeAutoRecruitment(game, caller, persons0, () => {
    draws += 1;
    return 0;
  });

  assert.equal(result.status, 'unknown-caller-identity');
  assert.equal(result.reason, 'duplicate-person-id');
  assert.equal(result.matchingCallers, 2);
  assert.equal(draws, 0, 'ambiguous identity is detected before native RNG gates');
  assert.deepEqual(game.disciples.map(({ id }) => id), beforePersonIds);
  assert.equal(game.equipment.length, beforeEquipmentCount);
  assert.deepEqual(game.pendingNativeAutoRecruitments, []);
});

test('automatic recruitment preserves strict chance gates and counts live apprentices through checklive', () => {
  const { game, caller, persons0 } = eligibleRouteState();
  const exactChance = createNativeAutoRecruitment(game, caller, persons0, () => NATIVE_AUTO_RECRUITMENT_CHANCE);
  assert.equal(exactChance.status, 'one-in-7200-gate-miss');
  assert.equal(game.pendingNativeAutoRecruitments.length, 0);

  const hiddenApprentice = game.disciples[1];
  Object.assign(hiddenApprentice, { fly: true, alive: true });
  caller.nativeLevelL = 0;
  caller.apprenticeIds = [hiddenApprentice.id];
  const capacity = createNativeAutoRecruitment(game, caller, persons0, () => 0);
  assert.equal(capacity.status, 'apprentice-cap-reached');
  assert.equal(capacity.liveApprenticeCount, 0);
  assert.equal(hiddenApprentice.alive, false, 'checklive marks a flying apprentice non-live before excluding it');
});

test('automatic recruitment rejects invalid raw gate samples without claiming a gate miss', () => {
  for (const invalidSample of ['0.5', null, true, -0.01, 1.00000001]) {
    const { game, caller, persons0 } = eligibleRouteState();
    const initialDiscipleIds = game.disciples.map(({ id }) => id);
    let draws = 0;
    const result = createNativeAutoRecruitment(game, caller, persons0, () => {
      draws += 1;
      return invalidSample;
    });

    assert.equal(result.status, 'unknown-rng');
    assert.equal(result.reason, 'spawn-gate');
    assert.equal(result.sample, invalidSample);
    assert.equal(result.sampleReason, 'random-value-out-of-range');
    assert.equal(result.randomDraws, 1);
    assert.equal(draws, 1);
    assert.deepEqual(game.disciples.map(({ id }) => id), initialDiscipleIds);
    assert.deepEqual(game.pendingNativeAutoRecruitments, []);
  }

  const { game, caller, persons0 } = eligibleRouteState();
  const samples = [0, true];
  let draws = 0;
  const result = createNativeAutoRecruitment(game, caller, persons0, () => samples[draws++]);

  assert.equal(result.status, 'unknown-rng');
  assert.equal(result.reason, 'population-gate');
  assert.equal(result.sample, true);
  assert.equal(result.sampleReason, 'random-value-out-of-range');
  assert.equal(result.randomDraws, 2);
  assert.equal(draws, 2);
  assert.deepEqual(game.pendingNativeAutoRecruitments, []);
});

test('automatic recruitment reports an invalid raw trait-tag draw as unknown RNG', () => {
  const { game, caller, persons0 } = eligibleRouteState();
  const initialDiscipleIds = game.disciples.map(({ id }) => id);
  const initialEquipmentCount = game.equipment.length;
  const result = createNativeAutoRecruitment(game, caller, persons0, nativeCreationRng(null, 27));

  assert.equal(result.status, 'unknown-rng');
  assert.equal(result.reason, 'creator-profile');
  assert.equal(result.sample, '0.5');
  assert.equal(result.sampleReason, 'random-value-out-of-range');
  assert.equal(result.randomDraws, 27);
  assert.deepEqual(game.disciples.map(({ id }) => id), initialDiscipleIds,
    'the unresolved creator profile must not append a partial person');
  assert.equal(game.equipment.length, initialEquipmentCount,
    'creator-tag failure precedes the equipment branches');
  assert.deepEqual(game.pendingNativeAutoRecruitments, []);
});

test('automatic recruitment rejects invalid post-gate RNG draws without partial equipment or prompts', () => {
  const cases = [
    { draw: 3, stage: 'creator-type' },
    { draw: 5, stage: 'appearance' },
    { draw: 27, stage: 'creator-profile' },
    { draw: 28, stage: 'creator-profile' },
    { draw: 30, stage: 'age' },
    { draw: 31, stage: 'family-gate' },
    { draw: 32, stage: 'family-three-tag-gate' },
    { draw: 42, stage: 'family-three-equipment' },
    { draw: 55, stage: 'event-branch' },
    { draw: 56, stage: 'revenge-target', highBranchRoll: 0.9, makeTargetLive: true },
  ];
  const invalidSamples = ['0.5', null, true, -0.01, 1.00000001];

  for (const invalidSample of invalidSamples) {
    for (const { draw, stage, highBranchRoll = null, makeTargetLive = false } of cases) {
      const { game, caller, target, persons0 } = eligibleRouteState();
      if (makeTargetLive) target.alive = true;
      const initialDiscipleIds = game.disciples.map(({ id }) => id);
      const initialEquipmentIds = game.equipment.map(({ id }) => id);
      const initialNextEquipmentId = game.nextEquipmentId;
      const hadFaceQueue = Object.hasOwn(game, 'nativeFaceSaveQueue');
      const result = createNativeAutoRecruitment(
        game, caller, persons0, nativeCreationRng(highBranchRoll, draw, invalidSample),
      );

      assert.equal(result.status, 'unknown-rng', `draw ${draw} must reject ${String(invalidSample)}`);
      assert.equal(result.reason, stage, `draw ${draw} must identify its native creator stage`);
      assert.equal(result.randomDraws, draw, `draw ${draw} must count the complete gate/creator prefix`);
      assert.deepEqual(game.disciples.map(({ id }) => id), initialDiscipleIds,
        `draw ${draw} must not append a partial person`);
      assert.deepEqual(game.equipment.map(({ id }) => id), initialEquipmentIds,
        `draw ${draw} must roll back equipment created earlier in the route`);
      assert.equal(game.nextEquipmentId, initialNextEquipmentId,
        `draw ${draw} must roll back the next equipment identity`);
      assert.equal(Object.hasOwn(game, 'nativeFaceSaveQueue'), hadFaceQueue,
        `draw ${draw} must not leave a face row for the uncommitted person`);
      assert.deepEqual(game.pendingNativeAutoRecruitments, [],
        `draw ${draw} must not enqueue an event callback`);
    }
  }
});

test('automatic recruitment preserves an existing face queue after a late RNG failure', () => {
  const { game, caller, persons0 } = eligibleRouteState();
  const queue = [{ personId: 999, vector: [999, 3, ...Array(20).fill(0)] }];
  game.nativeFaceSaveQueue = queue;
  const original = structuredClone(queue);
  const result = createNativeAutoRecruitment(
    game, caller, persons0, nativeCreationRng(null, 55),
  );

  assert.equal(result.status, 'unknown-rng');
  assert.equal(result.reason, 'event-branch');
  assert.strictEqual(game.nativeFaceSaveQueue, queue);
  assert.deepEqual(game.nativeFaceSaveQueue, original);
  assert.deepEqual(game.pendingNativeAutoRecruitments, []);
});

test('advanceSeason stops later shared-RNG adday gates after unresolved auto-recruitment', () => {
  const { game, caller } = eligibleRouteState();
  caller.nativeLevelL = 1;
  caller.apprenticeIds = [];
  for (const person of game.disciples.slice(1)) {
    person.age = 2;
    person.alive = false;
  }

  let recruitmentDraws = 0;
  let laterPetGateDraws = 0;
  const rng = () => {
    const stack = new Error().stack ?? '';
    if (stack.includes('at createNativeAutoRecruitment (')) {
      recruitmentDraws += 1;
      return recruitmentDraws === 1 ? '0.5' : 0.99;
    }
    if (stack.includes('createNativeAddayPet')) laterPetGateDraws += 1;
    return 0.99;
  };

  const result = advanceSeason(game, rng);

  assert.equal(result.nativeAutoRecruitmentUnknowns.length, 1);
  assert.equal(result.nativeAutoRecruitmentUnknowns[0].personId, caller.id);
  assert.equal(result.nativeAutoRecruitmentUnknowns[0].status, 'unknown-rng');
  assert.equal(result.nativeAutoRecruitmentUnknowns[0].reason, 'spawn-gate');
  assert.equal(recruitmentDraws, 1);
  assert.equal(laterPetGateDraws, 0,
    'the unresolved recruitment prefix must not shift later shared-stream gates');
});

test('automatic recruitment rejects invalid native float and integer Range provider results', () => {
  for (const { stage, reason, randomDraws, makeRng } of [
    {
      stage: 'creator-level',
      reason: 'random-range-value-out-of-range',
      randomDraws: 4,
      makeRng() {
        const rng = () => 0;
        rng.rangeFloat = () => '2';
        return rng;
      },
    },
    {
      stage: 'appearance',
      reason: 'range-int-result-invalid',
      randomDraws: 5,
      makeRng() {
        const rng = () => 0;
        rng.rangeInt = (_minInclusive, maxExclusive) => maxExclusive;
        return rng;
      },
    },
  ]) {
    const { game, caller, persons0 } = eligibleRouteState();
    const initialDiscipleIds = game.disciples.map(({ id }) => id);
    const initialEquipmentIds = game.equipment.map(({ id }) => id);
    const result = createNativeAutoRecruitment(game, caller, persons0, withExplicitTestIntegerRange(makeRng()));

    assert.equal(result.status, 'unknown-rng');
    assert.equal(result.reason, stage);
    assert.equal(result.sampleReason, reason);
    assert.equal(result.randomDraws, randomDraws);
    assert.deepEqual(game.disciples.map(({ id }) => id), initialDiscipleIds);
    assert.deepEqual(game.equipment.map(({ id }) => id), initialEquipmentIds);
    assert.deepEqual(game.pendingNativeAutoRecruitments, []);
  }
});

test('persons0 count is the strict 10/count denominator captured before recruitment creation', () => {
  const { game, caller } = eligibleRouteState();
  const persons0 = Array.from({ length: 11 }, (_, index) => ({ ...caller, id: 100 + index }));
  const gate = createNativeAutoRecruitment(game, caller, persons0, (() => {
    let draw = 0;
    return () => (++draw === 1 ? 0 : Math.fround(10 / 11));
  })());
  assert.equal(gate.status, 'persons0-population-gate-miss');
  assert.equal(gate.persons0Count, 11);
  assert.equal(gate.populationThreshold, Math.fround(10 / 11));
  assert.equal(game.disciples.length, 4);
});

test('advanceSeason runs each person cday before adday and keeps a fixed persons0 denominator', () => {
  const { game, caller } = eligibleRouteState();
  const nativeIdByLocalId = new Map(game.disciples.map((person, index) => [person.id, index]));
  const personReferenceFields = [
    'partnerId', 'partner0', 'masterId', 'fatherId', 'motherId', 'enemy0', 'par0',
  ];
  const personReferenceLists = [
    'friends', 'refriends', 'enemies', 'childrenIds', 'apprenticeIds',
  ];
  for (const [index, person] of game.disciples.entries()) {
    person.id = index;
    for (const field of personReferenceFields) {
      if (nativeIdByLocalId.has(person[field])) person[field] = nativeIdByLocalId.get(person[field]);
    }
    for (const field of personReferenceLists) {
      if (Array.isArray(person[field])) {
        person[field] = person[field].map((id) => nativeIdByLocalId.get(id) ?? id);
      }
    }
    if (Array.isArray(person.nativeAppearance)) person.nativeAppearance[0] = index;
  }
  game.nextDiscipleId = game.disciples.length;
  game.equipment = [];
  if (nativeIdByLocalId.has(game.sectMasterId)) {
    game.sectMasterId = nativeIdByLocalId.get(game.sectMasterId);
  }
  game.nativeImportMetadata = {
    sourceBuild: '1.368',
    equipmentCollectionKnown: true,
    persons0OrderProvenance: {
      status: 'proven',
      build: '1.368/4',
      reason: 'dense-zero-based-live-person-ids-skip-load-repair',
      importedPersonIdsInOrder: game.disciples.map(({ id }) => id),
    },
    nativePostLoadCreatedPersonIds: [],
  };
  caller.nativeLinggenFlags = [true, false, false, false, false, false, false, false];
  caller.nativeLinggenWork = Array(8).fill(0);
  const target = game.disciples[1];
  target.nativeLinggenFlags = Array(8).fill(false);
  target.nativeLinggenWork = Array(8).fill(0);

  const result = advanceSeason(game, nativeCreationRng(null, null, '0.5', true, (draw) => {
    // Inject the imported counter only at person.adday's event-branch draw,
    // after both root.createquip calls have created their items. An incomplete
    // native map earlier in the pass intentionally stops other mapped routes.
    if (draw === 57) {
      game.nativeSaveMaps = { ints: { freeequip: 0 } };
      game.nativeImportMetadata.equipmentCollectionKnown = true;
    }
  }));
  const creation = result.nativeAutoRecruitmentCreations.find(({ callerId }) => callerId === caller.id);
  const created = game.disciples.find(({ id }) => id === creation?.personId);
  assert.ok(creation, 'the scripted trigger enters the mapped adday creator route');
  assert.equal(creation.status, 'event51-pending');
  assert.deepEqual(game.pendingNativeAutoRecruitments[0], {
    eventId: 51,
    callerId: caller.id,
    newPersonId: created.id,
    nativePromptOrder: 1,
  });
  assert.equal(creation.persons0Count, 3, 'the guest and the newly created person are absent from this xun-start persons0 snapshot');
  assert.equal(caller.nativeLinggenWork[6], 30, 'the caller receives its own cday update before its adday branch');
  assert.equal(target.nativeLinggenWork[6], 0);
  assert.deepEqual(created.nativeWork, Array(8).fill(0), 'new adday people receive person..ctor\'s zero-filled _work vector');
  assert.deepEqual(created.nativeLinggenWork, Array(8).fill(0), 'new adday people are not added to the current cday pass');
  const generatedEquipment = game.equipment.filter((item) => created.nativeAutoRecruitmentEquipmentIds.includes(item.id));
  assert.equal(generatedEquipment.length, 2, 'both reached root.createquip calls create persistent records');
  assert.ok(generatedEquipment.every((item) => item.categoryId === 0));
  assert.equal(game.nativeSaveMaps.ints.freeequip, 2,
    'root.ctoday recounts the two undamaged creator items after same-xun adday creation');
  assert.equal(created.equipmentIds[0], generatedEquipment.at(-1).id, 'the later same-category setequip call overwrites only the slot');
  assert.equal(created.equipmentIds.filter((id) => id !== null).length, 1);
  assert.ok(game.nativeImportMetadata.nativePostLoadCreatedPersonIds.includes(created.id),
    'the deferred event-51 creator records its native insertion before the xun roster commit');
  assert.equal(isValidGameSave(game), true);
  const stored = new Map();
  const storage = {
    getItem: (key) => stored.get(key) ?? null,
    setItem: (key, value) => stored.set(key, value),
  };
  assert.equal(saveGame(game, storage), true);
  assert.deepEqual(loadSavedGame(storage).nativeImportMetadata.nativePostLoadCreatedPersonIds,
    game.nativeImportMetadata.nativePostLoadCreatedPersonIds,
    'local save/reload preserves insertion chronology for the next persons0 scan');
});

test('root.creatperson draws weighted linggen and lgs before its ordered tag loop', () => {
  const { game, caller, persons0 } = eligibleRouteState();
  let draw = 0;
  const rng = () => {
    draw += 1;
    if (draw <= 2) return 0;
    if (draw === 25) return 0.9; // weighted linggen selection
    if (draw === 26) return 0.5; // lgs start index
    if (draw >= 27 && draw <= 29) return 0.01; // tags 0, 1, 2
    return 0.5;
  };

  const result = createNativeAutoRecruitment(game, caller, persons0, rng);

  assert.equal(result.status, 'created-no-revenge-target');
  assert.equal(result.person.linggenId, 0);
  assert.equal(result.person.nativeFaceSaveQueued, true);
  assert.deepEqual(result.person.nativeLinggenFlags, [false, false, false, false, false, false, true, false]);
  assert.deepEqual(result.person.tags, [0, 1, 2]);
});

test('root.creatperson applies beauty only when the generated tags contain tag 0', () => {
  const makeCandidate = (includeTagZero) => {
    const { game, caller, persons0 } = eligibleRouteState();
    let draw = 0;
    const rng = () => {
      draw += 1;
      if (draw <= 2) return 0;
      if (draw === 25) return 0.9;
      if (draw === 26) return 0.5;
      if (draw === 27) return includeTagZero ? 0.01 : 0.9;
      if (draw >= 28 && draw <= (includeTagZero ? 29 : 30)) return 0.01;
      return 0.5;
    };
    return createNativeAutoRecruitment(game, caller, persons0, rng);
  };

  const withTagZero = makeCandidate(true);
  const withoutTagZero = makeCandidate(false);
  assert.deepEqual(withTagZero.person.tags, [0, 1, 2]);
  assert.deepEqual(withoutTagZero.person.tags, [1, 2, 3]);
  const expectedBeauty = [...withoutTagZero.person.nativeAppearance];
  beautifyNativePersonAppearance(expectedBeauty);
  assert.deepEqual(withTagZero.person.nativeAppearance, expectedBeauty);
  assert.notDeepEqual(withoutTagZero.person.nativeAppearance, expectedBeauty);
});

test('event51 proposal persists and acceptance applies the mapped event52 state changes', () => {
  const { game, caller, persons0 } = eligibleRouteState();
  const offer = createNativeAutoRecruitment(game, caller, persons0, event51Rng());
  assert.equal(offer.status, 'event51-pending');
  assert.deepEqual(offer.pendingEvent, {
    eventId: 51,
    callerId: caller.id,
    newPersonId: offer.person.id,
    nativePromptOrder: 1,
  });
  game.disciples.push(offer.person);
  assert.equal(offer.person.alive, false);
  assert.equal(isValidGameSave(game), true, 'the queued callback and its unresolved person survive save validation');

  const resolved = resolveNativeEvent51Proposal(game, 'accept');
  assert.equal(resolved.status, 'accepted');
  assert.equal(resolved.eventId, 52);
  assert.equal(resolved.itemToHome.status, 'applied');
  assert.equal(resolved.itemToHome.complete, true);
  assert.equal(resolved.itemToHome.effectRefresh.equipment.status, 'applied');
  assert.deepEqual(resolved.payload, [52, caller.id, offer.person.id]);
  assert.deepEqual(game.pendingNativeAutoRecruitments, []);
  assert.equal(caller.onevent, false);
  assert.equal(offer.person.onevent, false);
  assert.equal(offer.person.alive, true);
  assert.equal(offer.person.masterId, caller.id);
  assert.ok(caller.apprenticeIds.includes(offer.person.id));
  assert.deepEqual(game.nativeHistoryEvents.map(({ eventId }) => eventId), [52]);
  assert.equal(game.nativeHistoryEvents.at(-1).nativeYear, 1,
    'the sect formatter uses root.ints[year] captured at the event callback');
  assert.equal(game.nativeHistoryEvents.at(-1).nativeYearKnown, true);
  assert.deepEqual(caller.nativeHistoryEvents.at(-1), {
    eventId: 52,
    payloadOffset: 1,
    payload: [52, caller.id, offer.person.id],
    nativeInputPayload: [1, 52, caller.id, offer.person.id],
    nativeHistorySequence: 0,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: caller.nativeHistoryEvents.at(-1).season,
    nativeYear: 1,
    nativeYearKnown: true,
  });
  assert.deepEqual(offer.person.nativeHistoryEvents.at(-1), {
    eventId: 51,
    payloadOffset: 1,
    payload: [51, offer.person.age, caller.id],
    nativeInputPayload: [1, 51, offer.person.age, caller.id],
    nativeHistorySequence: 1,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: offer.person.nativeHistoryEvents.at(-1).season,
    nativeYear: 1,
    nativeYearKnown: true,
  });
  assert.equal(game.nativeHistorySequenceNext, 2,
    'the accepted event-52 then event-51 rows share one append-order sequence');
  assert.equal(isValidGameSave(game), true);

  const malformedHistorySave = structuredClone(game);
  malformedHistorySave.disciples.find(({ id }) => id === caller.id).nativeHistoryEvents.at(-1).payload[1] = -1;
  assert.equal(isValidGameSave(malformedHistorySave), false, 'invalid event-52 personal-history IDs are rejected');
});

test('native prompt order validates durable, unique FIFO metadata and legacy queue entries', () => {
  const { game, caller, persons0 } = eligibleRouteState();
  const offer = createNativeAutoRecruitment(game, caller, persons0, event51Rng());
  game.disciples.push(offer.person);
  assert.equal(isValidGameSave(game), true);

  const legacySave = structuredClone(game);
  delete legacySave.nativePromptSequence;
  delete legacySave.pendingNativeAutoRecruitments[0].nativePromptOrder;
  assert.equal(isValidGameSave(legacySave), true, 'older saves without queue-order metadata remain valid');

  const invalidOrder = structuredClone(game);
  invalidOrder.pendingNativeAutoRecruitments[0].nativePromptOrder = -1;
  assert.equal(isValidGameSave(invalidOrder), false);

  const staleSequence = structuredClone(game);
  staleSequence.nativePromptSequence = 0;
  assert.equal(isValidGameSave(staleSequence), false);

  const duplicateOrder = structuredClone(game);
  duplicateOrder.nativePromptSequence = 2;
  duplicateOrder.pendingNativeGuestRelationshipProposals.push({
    eventId: 34,
    sourceId: duplicateOrder.disciples[2].id,
    candidateId: duplicateOrder.disciples[0].id,
    nativePromptOrder: 1,
  });
  assert.equal(isValidGameSave(duplicateOrder), false);
});

test('event51 decline maps the 0.3 and 0.6 guest outcome branches', () => {
  for (const { outcomeRoll, expectedAlive, expectedFamily } of [
    { outcomeRoll: 0.2, expectedAlive: true, expectedFamily: 4 },
    { outcomeRoll: 0.4, expectedAlive: true, expectedFamily: 7 },
    { outcomeRoll: 0.8, expectedAlive: false, expectedFamily: 2 },
  ]) {
    const { game, caller, persons0 } = eligibleRouteState();
    const offer = createNativeAutoRecruitment(game, caller, persons0, event51Rng());
    game.disciples.push(offer.person);

    let draw = 0;
    const resolved = resolveNativeEvent51Proposal(game, 'decline', () => {
      draw += 1;
      if (draw === 1) return outcomeRoll;
      // Range(4, 6.99) uses Unity's reversed float interpolation, so a sample
      // near one selects the lower endpoint (family 4).
      if (draw === 2) return 0.999999;
      return 0;
    });
    assert.equal(resolved.status, expectedAlive ? 'declined-to-guest' : 'declined-not-live');
    assert.equal(resolved.eventId, 53);
    assert.deepEqual(resolved.payload, [53, caller.id, offer.person.id]);
    assert.equal(caller.onevent, false);
    assert.equal(offer.person.onevent, false);
    assert.equal(offer.person.alive, expectedAlive);
    assert.equal(offer.person.guest, true);
    assert.equal(offer.person.fami, expectedFamily);
    if (expectedAlive) assert.ok(offer.person.tags.includes(15));
    assert.equal(Object.hasOwn(resolved, 'weddingEffects'), false, 'native event 53 has no person.wedding call');
    assert.deepEqual(game.nativeHistoryEvents.map(({ eventId }) => eventId), [53]);
    const personalHistory = caller.nativeHistoryEvents.at(-1);
    assert.equal(personalHistory.nativeYear, game.nativeYearCache);
    assert.equal(personalHistory.nativeYearKnown, true);
    assert.deepEqual(personalHistory.nativeInputPayload, [game.nativeYearCache, 53, caller.id, offer.person.id]);
    assert.equal(isValidGameSave(game), true);
  }
});

test('event51 decline with unknown imported tags stops before consuming the prompt or drawing RNG', () => {
  const { game, caller, persons0 } = eligibleRouteState();
  const offer = createNativeAutoRecruitment(game, caller, persons0, event51Rng());
  game.disciples.push(offer.person);
  offer.person.nativeTagsKnown = false;
  offer.person.nativeImportedRecord = { id: offer.person.id, tags: [1, 'malformed'] };
  const before = structuredClone({
    caller,
    person: offer.person,
    pending: game.pendingNativeAutoRecruitments,
    history: game.nativeHistoryEvents,
  });
  let draws = 0;

  const result = resolveNativeEvent51Proposal(game, 'decline', () => {
    draws += 1;
    return 0.2;
  });

  assert.deepEqual(result, { ok: false, status: 'event-person-tags-unknown' });
  assert.equal(draws, 0);
  assert.deepEqual(caller, before.caller);
  assert.deepEqual(offer.person, before.person);
  assert.deepEqual(game.pendingNativeAutoRecruitments, before.pending);
  assert.deepEqual(game.nativeHistoryEvents, before.history);
});

test('event51 acceptance with an unknown apprentice list leaves the prompt untouched', () => {
  const { game, caller, persons0 } = eligibleRouteState();
  const offer = createNativeAutoRecruitment(game, caller, persons0, event51Rng());
  game.disciples.push(offer.person);
  caller.nativeRelationshipsKnown = false;
  caller.nativeApprenticesKnown = false;
  caller.nativeImportedRecord = { id: caller.id, apprentices: [2, 'malformed'] };
  const before = structuredClone({ caller, person: offer.person, pending: game.pendingNativeAutoRecruitments });

  const result = resolveNativeEvent51Proposal(game, 'accept');

  assert.deepEqual(result, { ok: false, status: 'event-master-roster-unknown' });
  assert.deepEqual(caller, before.caller);
  assert.deepEqual(offer.person, before.person);
  assert.deepEqual(game.pendingNativeAutoRecruitments, before.pending);
  assert.deepEqual(game.nativeHistoryEvents, []);
});

test('event51 acceptance with unknown age preserves the prompt instead of writing placeholder age history', () => {
  const { game, caller, persons0 } = eligibleRouteState();
  const offer = createNativeAutoRecruitment(game, caller, persons0, event51Rng());
  game.disciples.push(offer.person);
  offer.person.nativeAgeKnown = false;
  const before = structuredClone({
    caller,
    person: offer.person,
    pending: game.pendingNativeAutoRecruitments,
    history: game.nativeHistoryEvents,
  });

  const result = resolveNativeEvent51Proposal(game, 'accept');

  assert.deepEqual(result, { ok: false, status: 'event-person-age-unknown' });
  assert.deepEqual(caller, before.caller);
  assert.deepEqual(offer.person, before.person);
  assert.deepEqual(game.pendingNativeAutoRecruitments, before.pending);
  assert.deepEqual(game.nativeHistoryEvents, before.history);
});

test('event51 decision histories serialize the save-map year cache, not the display calendar', () => {
  const { game, caller, persons0 } = eligibleRouteState();
  game.year = 11;
  game.nativeYearCache = 12;
  game.nativeSaveMaps = { ints: { year: 10 } };
  const offer = createNativeAutoRecruitment(game, caller, persons0, event51Rng());
  game.disciples.push(offer.person);

  const resolved = resolveNativeEvent51Proposal(game, 'decline', () => 0.8);
  assert.equal(resolved.status, 'declined-not-live');
  const sectHistory = game.nativeHistoryEvents.at(-1);
  assert.equal(sectHistory.nativeYear, 10);
  assert.equal(sectHistory.nativeYearKnown, true);
  const personalHistory = caller.nativeHistoryEvents.at(-1);
  assert.equal(personalHistory.nativeYear, 10);
  assert.equal(personalHistory.nativeYearKnown, true);
  assert.deepEqual(personalHistory.nativeInputPayload, [10, 53, caller.id, offer.person.id]);
  assert.equal(personalHistory.nativeHistorySequence, 0,
    'the decline callback assigns an ordering token to its caller-owned event-53 row');
});

test('event164 offer can be saved and accepted with mapped master, apprentice, and history updates', () => {
  const { game, caller, target, persons0 } = eligibleRouteState();
  const resourcesBefore = structuredClone(game.resources);
  const offer = createNativeAutoRecruitment(game, caller, persons0, offerRng());
  assert.equal(offer.status, 'offer-pending');
  assert.equal(offer.targetId, target.id);
  assert.equal(offer.person.nativeOnChange, true, 'person..ctor marks a new instance as changed');
  assert.equal(offer.person.nativeType1, 0, 'type1 remains at its zero-initialized constructor value on this route');
  assert.equal(offer.person.nativeOnStar, false);
  assert.equal(offer.person.nativePetId, -1, 'person..ctor initializes _pet to -1');
  assert.equal(offer.person.nativeBorn, true);
  assert.equal(offer.person.nativeLvupTime, 0);
  const createdEquipment = game.equipment.filter((item) => offer.person.equipmentIds.includes(item.id));
  assert.equal(createdEquipment.length, 1, 'two createquip calls in the same category leave the later ID in the native slot');
  assert.equal(createdEquipment[0].categoryId, 0);
  assert.equal(createdEquipment[0].level, 0);
  assert.equal(createdEquipment[0].nativeId, 0, 'native equipment identity is scoped to category and starts at level × 10000');
  assert.equal(createdEquipment[0].nativeOwner, -1, 'creatperson writes the person slot after createquip');
  assert.equal(createdEquipment[0].name, '荒階冠·小小', 'native naming appends two soulname draws after the localized tier/subtype and dot');
  assert.equal(createdEquipment[0].nativeNameCoverage, 'verified-equip-initname-name-format');
  assert.equal(createdEquipment[0].effects.length, 11);
  assert.equal(createdEquipment[0].nativeConditionC1.length, 8);
  assert.deepEqual(createdEquipment[0].nativeConditions, {
    c0: [2, 1],
    c1: createdEquipment[0].nativeConditionC1,
    c2: Array(8).fill(1),
    c3: Array(9).fill(1),
    c4: Array(6).fill(1),
  }, 'equip.createquip preserves constructor defaults and applies the native c0 marker for subtype 0');
  assert.deepEqual(game.resources, resourcesBefore, 'automatic recruitment does not charge workshop materials');
  game.disciples.push(offer.person);
  assert.equal(isValidGameSave(game), true, 'the generated onevent person and callback payload survive save validation');

  const resolved = resolveNativeAutoRecruitment(game, 'accept');
  assert.equal(resolved.status, 'accepted');
  assert.deepEqual(game.pendingNativeAutoRecruitments, []);
  assert.equal(offer.person.alive, true);
  assert.equal(offer.person.onevent, false);
  assert.equal(offer.person.masterId, caller.id);
  assert.ok(caller.apprenticeIds.includes(offer.person.id));
  assert.equal(createdEquipment[0].nativeOwner, offer.person.id,
    'event165 calls itemtohome after assigning the new disciple to its master');
  assert.equal(createdEquipment[0].nativeOwnerKnown, true);
  assert.equal(resolved.itemToHome.status, 'applied');
  assert.equal(resolved.itemToHome.effectRefresh.equipment.status, 'applied');
  assert.equal(resolved.itemToHome.effectRefresh.equipment.complete, true);
  assert.deepEqual(offer.person.effects[1], resolved.itemToHome.effectRefresh.equipment.effectVector,
    'itemtohome clears and rebuilds the equipment effect vector from the generated equipment');
  assert.deepEqual(offer.person.effects[1].slice(0, 8), Array(8).fill(0),
    'native equipment effects only accumulate into indices 8 through 10');
  assert.deepEqual(game.nativeHistoryEvents.map(({ eventId }) => eventId), [165, 167]);
  assert.equal(isValidGameSave(game), true);
});

test('event164 decline creates a live guest and records event166 without accepting the apprenticeship', () => {
  const { game, caller, target, persons0 } = eligibleRouteState();
  const offer = createNativeAutoRecruitment(game, caller, persons0, offerRng());
  assert.equal(offer.status, 'offer-pending');
  assert.equal(offer.person.eventNum, -1, 'person..ctor leaves unscheduled candidates at eventnum -1');
  assert.equal(offer.highBranchRoll, Math.fround(0.9), 'both equip.initname draws per item precede the event branch roll');
  game.disciples.push(offer.person);

  const resolved = resolveNativeAutoRecruitment(game, 'decline', () => 0.5);
  assert.equal(resolved.status, 'declined');
  assert.equal(offer.person.alive, true);
  assert.equal(offer.person.onevent, false);
  assert.equal(offer.person.guest, true);
  assert.ok(offer.person.fami >= 4 && offer.person.fami <= 6);
  assert.ok(offer.person.friends.includes(caller.id));
  assert.ok(caller.refriends.includes(offer.person.id),
    'person.setfriends adds the caller to friends and writes the reverse edge to refriends');
  assert.equal(offer.person.masterId, -1);
  assert.deepEqual(game.nativeHistoryEvents.map(({ eventId }) => eventId), [166]);
  assert.equal(resolved.targetId, target.id);
  assert.equal(isValidGameSave(game), true);
});

test('event164 personal and sect histories reject payload values outside native Int32', () => {
  const resolveOffer = (decision) => {
    const state = eligibleRouteState();
    const offer = createNativeAutoRecruitment(state.game, state.caller, state.persons0, offerRng());
    state.game.disciples.push(offer.person);
    resolveNativeAutoRecruitment(state.game, decision, decision === 'decline' ? () => 0.5 : undefined);
    assert.equal(isValidGameSave(state.game), true);
    return { ...state, offer };
  };
  const accepted = resolveOffer('accept');
  const declined = resolveOffer('decline');
  const invalid = (source, ownerId, eventId, payloadIndex, store) => {
    const state = structuredClone(source.game);
    const owner = state.disciples.find(({ id }) => id === ownerId);
    const record = owner.nativeHistoryEvents.find(({ eventId: id }) => id === eventId);
    assert.ok(record, `personal event ${eventId} exists`);
    if (store === 'personal') record.payload[payloadIndex] = 0x80000000;
    else {
      const sectRecord = state.nativeHistoryEvents.find(({ eventId: id }) => id === eventId);
      assert.ok(sectRecord, `sect event ${eventId} exists`);
      sectRecord.payload[payloadIndex] = 0x80000000;
    }
    return state;
  };

  for (const { source, eventId, ownerId, payloadIndex, store } of [
    { source: accepted, eventId: 165, ownerId: accepted.caller.id, payloadIndex: 1, store: 'personal' },
    { source: accepted, eventId: 165, ownerId: accepted.caller.id, payloadIndex: 1, store: 'sect' },
    { source: declined, eventId: 166, ownerId: declined.caller.id, payloadIndex: 1, store: 'personal' },
    { source: declined, eventId: 166, ownerId: declined.caller.id, payloadIndex: 1, store: 'sect' },
    { source: accepted, eventId: 167, ownerId: accepted.offer.person.id, payloadIndex: 1, store: 'personal' },
    { source: accepted, eventId: 167, ownerId: accepted.offer.person.id, payloadIndex: 1, store: 'sect' },
    { source: accepted, eventId: 167, ownerId: accepted.offer.person.id, payloadIndex: 2, store: 'personal' },
    { source: accepted, eventId: 167, ownerId: accepted.offer.person.id, payloadIndex: 2, store: 'sect' },
  ]) {
    assert.equal(isValidGameSave(invalid(source, ownerId, eventId, payloadIndex, store)), false,
      `event ${eventId} ${store} payload rejects an out-of-range native Int32`);
  }
});

test('event164 acceptance with unknown age preserves the prompt instead of writing placeholder age history', () => {
  const { game, caller, persons0 } = eligibleRouteState();
  const offer = createNativeAutoRecruitment(game, caller, persons0, offerRng());
  game.disciples.push(offer.person);
  offer.person.nativeAgeKnown = false;
  const before = structuredClone({
    caller,
    person: offer.person,
    pending: game.pendingNativeAutoRecruitments,
    history: game.nativeHistoryEvents,
  });

  const result = resolveNativeAutoRecruitment(game, 'accept');

  assert.deepEqual(result, { ok: false, status: 'event-person-age-unknown' });
  assert.deepEqual(caller, before.caller);
  assert.deepEqual(offer.person, before.person);
  assert.deepEqual(game.pendingNativeAutoRecruitments, before.pending);
  assert.deepEqual(game.nativeHistoryEvents, before.history);
});
