import test from 'node:test';
import assert from 'node:assert/strict';
import {
  applyNativeLoadRepairs,
  createGame,
  advanceSeason as advanceNativeSeason,
  isValidGameSave,
} from '../src/game.mjs';
import { createNativeUnityRandom } from '../src/native-unity-rng.mjs';

function withExplicitTestRangeInt(rng) {
  if (typeof rng !== 'function' || typeof rng.rangeInt === 'function'
    || typeof rng.nextUint32 === 'function') return rng;
  // This fixture keeps legacy route tests deterministic while making their
  // integer Range capability explicit at the test boundary.
  rng.rangeInt = (minInclusive, maxExclusive) => {
    if (minInclusive === maxExclusive) return minInclusive;
    const sample = rng();
    if (typeof sample !== 'number' || !Number.isFinite(sample) || sample < 0 || sample > 1) {
      throw new RangeError('test integer Range sample must be a finite Random.value');
    }
    return minInclusive + Math.floor(Math.min(sample, 1 - Number.EPSILON)
      * (maxExclusive - minInclusive));
  };
  return rng;
}

function advanceSeason(game, rng) {
  return advanceNativeSeason(game, rng === undefined ? undefined : withExplicitTestRangeInt(rng));
}

function event65Fixture({ friendRoute = false, actorFamily = 2, actorTags = [] } = {}) {
  const state = createGame('event65 驗收');
  const candidates = state.disciples;
  for (const [index, person] of candidates.entries()) {
    Object.assign(person, {
      age: 17,
      alive: true,
      fly: false,
      isPet: false,
      leave: false,
      onevent: false,
      guest: false,
      fami: 2,
      sexCode: 3,
      nativeLevelL: 1,
      nativeJob: 0,
      tags: index === 0 ? [4] : index === 1 ? [9] : [1],
      friends: [],
      refriends: [],
      enemies: [],
      nativeRelationshipsKnown: true,
      nativePartnerKnown: true,
      nativePartner0Known: true,
      nativePar0Known: true,
      nativeEnemy0Known: true,
      partnerId: null,
      partner0: -1,
      fatherId: -1,
      motherId: -1,
      enemy0: -1,
      childrenIds: [],
      nativeEnemyListKnown: true,
      nativeHistoryEvents: [],
    });
  }

  const actor = structuredClone(candidates[2]);
  actor.id = 0;
  state.nextDiscipleId = candidates.length + 1;
  if (Array.isArray(actor.nativeAppearance)) actor.nativeAppearance[0] = actor.id;
  actor.name = 'event65 測試客卿';
  Object.assign(actor, {
    age: 17,
    alive: true,
    fly: false,
    isPet: false,
    leave: false,
    onevent: false,
    guest: true,
    fami: actorFamily,
    sexCode: 3,
    nativeLevelL: 1,
    nativeJob: 0,
    tags: actorTags,
    friends: friendRoute ? [candidates[0].id] : [],
    refriends: [],
    enemies: [],
    nativeRelationshipsKnown: true,
    nativePartnerKnown: true,
    nativePartner0Known: true,
    nativePar0Known: true,
    nativeEnemy0Known: true,
    partnerId: null,
    partner0: -1,
    fatherId: -1,
    motherId: -1,
    enemy0: -1,
    childrenIds: [],
    nativeEnemyListKnown: true,
    nativeFlags: [],
    eventNum: 65,
    eventTime: 1,
    nativeHistoryEvents: [],
  });
  if (friendRoute) {
    candidates[0].sexCode = 4;
    candidates[0].tags = [13];
    candidates[0].friends = [actor.id];
  }
  state.disciples = [actor, ...candidates];
  state.nativeImportMetadata = {
    sourceBuild: '1.368',
    persons0OrderProvenance: {
      status: 'proven',
      build: '1.368/4',
      reason: 'dense-zero-based-live-person-ids-skip-load-repair',
      importedPersonIdsInOrder: state.disciples.map(({ id }) => id),
    },
  };
  return { state, actor, candidates };
}

test('event 65 persons0 fallback applies strict 0.3 and 0.1 gates, history order, and expiry dispatch', () => {
  const { state, actor, candidates } = event65Fixture();
  const draws = [Math.fround(0.3), Math.fround(0.1), Math.fround(0.099)];
  const observedDraws = [];
  const result = advanceSeason(state, () => {
    const value = draws.shift() ?? 0.99;
    observedDraws.push(value);
    return value;
  });

  const [expiry] = result.nativeGuestEvent65Resolutions;
  assert.ok(expiry, JSON.stringify(result.nativeGuestEvent65Resolutions));
  assert.equal(expiry.status, 'applied');
  assert.equal(expiry.route, 'persons0-fallback-selected');
  assert.equal(expiry.candidateId, candidates[2].id,
    'values equal to either threshold reject; the third value is below its threshold');
  assert.deepEqual(expiry.randomDraws, [
    { candidateId: candidates[0].id, threshold: Math.fround(0.3), roll: Math.fround(0.3) },
    { candidateId: candidates[1].id, threshold: Math.fround(0.1), roll: Math.fround(0.1) },
    { candidateId: candidates[2].id, threshold: Math.fround(0.1), roll: Math.fround(0.099) },
  ]);
  assert.deepEqual(expiry.histories.personalPayload, [65, actor.fami, actor.id]);
  assert.deepEqual(expiry.histories.sectPayload, [65, candidates[2].id, actor.fami, actor.id]);
  assert.deepEqual(candidates[2].nativeHistoryEvents.at(-1).payload, [65, actor.fami, actor.id]);
  assert.ok(Number.isSafeInteger(candidates[2].nativeHistoryEvents.at(-1).nativeHistorySequence),
    'personal event 65 receives the shared sequence used by native persons_log export');
  assert.equal(state.nativeHistoryEvents.at(-1).eventId, 65);
  assert.equal(state.nativeHistoryEvents.at(-1).relatedPersonId, candidates[2].id);
  assert.equal(expiry.candidateEnumerationOrderParity, true,
    'the fixture proves the dense imported dictionary order before accepting a candidate result');
  assert.equal(expiry.guestEventFollowup.status, 'scheduled-no-event');
  assert.equal(expiry.guestEventFollowup.eventNum, 0);
  assert.equal(expiry.guestEventFollowup.eventTime, actor.eventTime);
  assert.equal(actor.eventNum, 0);
  assert.ok(actor.eventTime >= 360);
  assert.equal(isValidGameSave(state), true);

  const invalidPersonalHistory = structuredClone(state);
  const invalidPersonalRecord = invalidPersonalHistory.disciples
    .find(({ id }) => id === candidates[2].id).nativeHistoryEvents.at(-1);
  invalidPersonalRecord.payload[1] = 99;
  invalidPersonalRecord.nativeInputPayload[2] = 99;
  assert.equal(isValidGameSave(invalidPersonalHistory), false,
    'personal event-65 family values outside the native family table are rejected');

  const invalidSectHistory = structuredClone(state);
  const invalidSectRecord = invalidSectHistory.nativeHistoryEvents.at(-1);
  invalidSectRecord.fami = 99;
  invalidSectRecord.payload[2] = 99;
  assert.equal(isValidGameSave(invalidSectHistory), false,
    'sect event-65 family values outside the native family table are rejected');
  assert.ok(observedDraws.length >= 3);
});

test('event 65 proves candidate order for a dense imported live-person roster', () => {
  const { state, actor, candidates } = event65Fixture();
  const draws = [Math.fround(0.3), Math.fround(0.1), Math.fround(0.099)];

  const result = advanceSeason(state, () => draws.shift() ?? 0.99);
  const expiry = result.nativeGuestEvent65Resolutions.find(({ eventNum }) => eventNum === 65);

  assert.equal(expiry?.route, 'persons0-fallback-selected');
  assert.equal(expiry?.candidateEnumerationOrderParity, true);
  assert.deepEqual(state.nativeImportMetadata.persons0OrderProvenance.importedPersonIdsInOrder,
    [actor.id, ...candidates.map(({ id }) => id)]);
});

test('event 65 scans proven sparse-load persons0 slots before the repaired placeholders', () => {
  const { state, actor, candidates } = event65Fixture();
  const firstImportedCandidate = candidates[1];
  const secondImportedCandidate = candidates[3];
  Object.assign(firstImportedCandidate, { tags: [4], nativeLevelL: 1 });
  Object.assign(secondImportedCandidate, { tags: [1], nativeLevelL: 1 });
  Object.assign(actor, {
    id: 0,
    guest: true,
    sexCode: 3,
    fami: 2,
    nativeLevelL: 1,
    friends: [],
    refriends: [],
    enemies: [],
    eventNum: 65,
    eventTime: 1,
  });
  state.disciples = [actor, firstImportedCandidate, secondImportedCandidate];
  state.nextDiscipleId = 5;
  state.nativeImportMetadata = {
    sourceBuild: '1.368',
    persons0OrderProvenance: {
      status: 'unknown',
      build: '1.368/4',
      reason: 'person-ids-not-dense-zero-based',
    },
    nativeLoadRepairPlan: {
      status: 'pending',
      build: '1.368/4',
      allSourceRowsLive: true,
      sourcePersonIdsInOrder: [0, 2, 4],
      maxExistingPersonId: 4,
      missingTargetIds: [1, 3],
      creatorIdsInOrder: [3, 5],
      expectedDictionaryIdsInOrder: [0, 2, 4, 1, 3],
    },
  };

  const repair = applyNativeLoadRepairs(
    state,
    createNativeUnityRandom([11111103, 68888889, 29999997, 88888887]),
  );
  assert.equal(repair.status, 'applied-partial');
  assert.deepEqual(repair.game.disciples.map(({ id }) => id), [0, 2, 4, 1, 3]);

  const values = [Math.fround(0.3), Math.fround(0.099)];
  const result = advanceSeason(repair.game, () => values.shift() ?? 0.99);
  const expiry = result.nativeGuestEvent65Resolutions.find(({ eventNum }) => eventNum === 65);

  assert.equal(expiry?.route, 'persons0-fallback-selected');
  assert.equal(expiry?.candidateId, secondImportedCandidate.id,
    'the slot-2 candidate fails at the strict 0.3 boundary; slot 4 is then selected');
  assert.deepEqual(expiry?.randomDraws, [
    { candidateId: firstImportedCandidate.id, threshold: Math.fround(0.3), roll: Math.fround(0.3) },
    { candidateId: secondImportedCandidate.id, threshold: Math.fround(0.1), roll: Math.fround(0.099) },
  ]);
  assert.equal(expiry?.candidateEnumerationOrderParity, true);
  assert.deepEqual(
    repair.game.nativeImportMetadata.persons0OrderProvenance.expectedDictionaryIdsInOrder,
    [0, 2, 4, 1, 3],
  );
  assert.equal(isValidGameSave(repair.game), true);
});

test('event 65 leaves a multi-candidate fallback unresolved when dictionary order is unproven', () => {
  const { state, actor, candidates } = event65Fixture();
  delete state.nativeImportMetadata;
  const result = advanceSeason(state, () => 0.05);
  const expiry = result.nativeGuestUnresolvedEventExpirations.find(({ personId }) => personId === actor.id);

  assert.ok(expiry, JSON.stringify(result.nativeGuestUnresolvedEventExpirations));
  assert.equal(expiry.reason, 'event65-persons0-dictionary-order-unknown');
  assert.equal(expiry.candidateCount, candidates.length);
  assert.deepEqual(expiry.randomDraws, []);
  assert.equal(expiry.relationshipCleanup.status, 'applied-known-inputs');
  assert.equal(actor.eventNum, 65);
  assert.equal(actor.eventTime, 0);
  assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 65), false);
  assert.equal(expiry.guestEventFollowup, undefined,
    'an unresolved selector does not schedule a guessed guest follow-up');
  assert.equal(isValidGameSave(state), true);
});

function denseGuestExpiryFixture(firstEvent) {
  const { state, actor } = event65Fixture();
  state.disciples.pop();
  const [, first, second, sponsor] = state.disciples;
  state.nativeImportMetadata.persons0OrderProvenance.importedPersonIdsInOrder = [0, 1, 2, 3];
  state.nativeImportMetadata.nativePostLoadCreatedPersonIds = [];
  Object.assign(actor, { eventNum: firstEvent, par0: sponsor.id });
  for (const candidate of [first, second]) {
    candidate.sexCode = firstEvent === 55 ? 4 : 3;
    candidate.equipmentIds = Array(5).fill(null);
    candidate.nativeFlags = [];
    candidate.tags = [0];
  }
  return { state, actor, first, second, sponsor };
}

for (const eventNum of [55, 65]) {
  test(`event ${eventNum} distinguishes display order, native slot reuse and incomplete key history`, () => {
    // Controlled Dictionary transitions. A production UI key-removal path is unverified.
    const operations = [
      { operation: 'remove', id: 1 }, { operation: 'remove', id: 2 },
      { operation: 'insert', id: 1 }, { operation: 'insert', id: 2 },
    ];
    for (const scenario of ['display', 'reinsert', 'incomplete', 'missing-insert']) {
      const { state, actor, first, second, sponsor } = denseGuestExpiryFixture(eventNum);
      const provenance = state.nativeImportMetadata.persons0OrderProvenance;
      if (scenario === 'display') {
        state.disciples = [actor, second, first, sponsor];
      } else {
        provenance.postLoadKeyHistory = {
          complete: scenario !== 'incomplete',
          afterCreatorCount: 0,
          operations: scenario === 'missing-insert' ? operations.slice(0, -1) : operations,
        };
        assert.deepEqual(state.disciples.map(({ id }) => id), [0, 1, 2, 3]);
      }
      const result = advanceSeason(state, () => 0.05);
      if (scenario === 'incomplete' || scenario === 'missing-insert') {
        const [expiry] = result.nativeGuestUnresolvedEventExpirations;
        assert.match(expiry?.reason ?? '', /dictionary-(?:slot-)?order-unknown/, scenario);
        assert.deepEqual(expiry.candidateSearch?.candidateDraws ?? expiry.randomDraws, []);
      } else {
        const [expiry] = result[`nativeGuestEvent${eventNum}Resolutions`];
        const expectedId = scenario === 'display' ? 1 : 2;
        assert.equal(expiry?.targetPersonId ?? expiry?.candidateId, expectedId, scenario);
        assert.equal(expiry.candidateSearch?.nativeDictionaryOrderParityKnown
          ?? expiry.candidateEnumerationOrderParity, true);
        assert.deepEqual((expiry.candidateSearch?.candidateDraws ?? expiry.randomDraws)
          .map(({ candidateId }) => candidateId), [expectedId]);
      }
    }
  });
}

test('observing a membership gap at xun start revokes the proof after the same keys reappear', () => {
  const { state, actor, first, second, sponsor } = denseGuestExpiryFixture(65);
  actor.eventTime = 2;
  // This controlled removal crosses an observation boundary with no key history.
  state.disciples = [actor, sponsor];
  advanceSeason(state, () => 0.99);
  assert.equal(state.nativeImportMetadata.persons0OrderProvenance.status, 'unknown');
  state.disciples = [actor, first, second, sponsor];
  const result = advanceSeason(state, () => 0.05);
  const [expiry] = result.nativeGuestUnresolvedEventExpirations;
  assert.equal(expiry?.reason, 'event65-persons0-dictionary-order-unknown');
  assert.deepEqual(expiry.randomDraws, []);
});

test('two expiring guests share a stopped stream after an unknown event 55 or 65 selector', () => {
  for (const firstEvent of [55, 65]) {
    for (const orderKnown of [false, true]) {
      const { state, actor, first, second } = denseGuestExpiryFixture(firstEvent);
      Object.assign(first, { guest: true, eventNum: 65, eventTime: 1, friends: [second.id], nativeFlags: [] });
      Object.assign(second, { friends: [first.id], sexCode: first.sexCode === 3 ? 4 : 3, tags: [13] });
      if (!orderKnown) delete state.nativeImportMetadata;
      let calls = 0;
      const result = advanceSeason(state, () => { calls += 1; return 0.99; });
      if (orderKnown) {
        const expiry = result.nativeGuestEvent65Resolutions.find(({ personId }) => personId === first.id);
        assert.equal(expiry?.status, 'applied', `event ${firstEvent} should allow the second guest to resolve`);
        assert.equal(expiry.candidateId, second.id);
        assert.equal(first.eventTime, expiry.guestEventFollowup.eventTime);
        assert.ok(first.eventTime > 1);
        assert.ok(calls > 1);
        assert.deepEqual(state.nativeHistoryEvents.find(({ eventId }) => eventId === 65)?.payload,
          [65, second.id, first.fami, first.id]);
      } else {
        const [expiry] = result.nativeGuestUnresolvedEventExpirations;
        assert.match(expiry?.reason ?? '', /dictionary-(?:slot-)?order-unknown/);
        assert.equal(result.nativeAddayRngOrderStop?.sourcePersonId, actor.id);
        assert.equal(result.nativeAddayRngOrderStop.callSite, `guest-event-${firstEvent}-expiry-prefix`);
        assert.ok(result.nativeAddayRngOrderSkippedPeople.some(({ personId }) => personId === first.id));
        assert.deepEqual([first.eventNum, first.eventTime], [65, 1]);
        assert.deepEqual(result.nativeGuestEvent65Resolutions, []);
        assert.deepEqual(state.nativeHistoryEvents, []);
        assert.deepEqual(second.nativeHistoryEvents, []);
        assert.equal(calls, firstEvent === 55 ? 1 : 0);
      }
    }
  }
});

test('event 55 success gives the item to ID 1 and reschedules source ID 0', () => {
  const { state, actor, first, sponsor } = denseGuestExpiryFixture(55);
  assert.deepEqual([actor.id, first.id, sponsor.id], [0, 1, 3]);
  const previousTimer = [first.eventNum, first.eventTime];
  const result = advanceSeason(state, () => 0.05);
  const [expiry] = result.nativeGuestEvent55Resolutions;
  assert.equal(expiry?.status, 'applied');
  assert.equal(expiry.targetPersonId, first.id);
  const item = state.equipment.find(({ id }) => id === expiry.equipment.id);
  assert.equal(item.nativeOwner, first.id);
  assert.equal(first.equipmentIds[item.categoryId], item.id);
  assert.deepEqual([actor.eventNum, actor.eventTime],
    [expiry.guestEventFollowup.eventNum, expiry.guestEventFollowup.eventTime]);
  assert.ok(actor.eventTime > 0);
  assert.deepEqual([first.eventNum, first.eventTime], previousTimer);
  const expected = [55, actor.fami, actor.id, first.id, item.categoryId, item.id];
  assert.deepEqual(state.nativeHistoryEvents.find(({ eventId }) => eventId === 55)?.payload, expected);
  assert.deepEqual(first.nativeHistoryEvents.find(({ eventId }) => eventId === 55)?.payload, expected);
  assert.equal(actor.nativeHistoryEvents.some(({ eventId }) => eventId === 55), false);
});

test('event 65 preserves an invalid guest follow-up gate as unresolved without scheduling', () => {
  const { state, actor, candidates } = event65Fixture();
  actor.nativeFlags = [30];
  actor.par0 = candidates[0].id;
  const draws = [];
  const values = [...Array(candidates.length).fill(0.99), -0.01];

  const result = advanceSeason(state, () => {
    const value = values.shift() ?? 0.99;
    draws.push(value);
    return value;
  });

  const [expiry] = result.nativeGuestEvent65Resolutions;
  assert.ok(expiry, JSON.stringify({
    resolutions: result.nativeGuestEvent65Resolutions,
    unresolved: result.nativeGuestUnresolvedEventExpirations,
    knownNoop: result.nativeGuestKnownNoopEventExpirations,
  }));
  assert.equal(draws[candidates.length], -0.01,
    'the invalid value follows the rejected event-65 candidate draws and reaches the adday guest gate');
  assert.equal(expiry.status, 'known-prefix-applied-schedule-unknown');
  assert.equal(expiry.guestEventFollowup.status, 'unknown-rng');
  assert.equal(expiry.guestEventFollowup.gateRoll, -0.01);
  assert.equal(expiry.guestEventFollowup.scheduled, false);
  assert.deepEqual(result.nativeAddayRngOrderStop, {
    sourcePersonId: actor.id,
    callSite: 'guest-event-65-expiry-followup',
    unresolvedStatus: 'unknown-rng',
    consumedDraws: null,
    drawCountUnknown: true,
  }, 'a known-prefix event-65 expiry must stop later roster projections at its unknown follow-up');
  assert.deepEqual(result.nativeAddayRngOrderSkippedPeople.map(({ personId }) => personId),
    candidates.map(({ id }) => id));
  assert.equal(values.length, 0, 'later people must not consume a fabricated shared RNG continuation');
  assert.equal(actor.eventNum, 65, 'the invalid gate must not replace the event ID');
  assert.equal(actor.eventTime, 0, 'only the countdown to expiry is applied');
  assert.equal(expiry.randomDraws.length, candidates.length,
    'the invalid gate is not reused as another event-65 candidate sample');
  assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 65), false);
  assert.equal(isValidGameSave(state), true);
});

test('event 65 rejects a raw fallback sample above one even when float32 rounds it to one', () => {
  const { state, actor, candidates } = event65Fixture();
  const values = [1.00000001, ...Array(candidates.length + 2).fill(0.99)];
  const observed = [];

  const result = advanceSeason(state, () => {
    const value = values.shift() ?? 0.99;
    observed.push(value);
    return value;
  });

  const expiry = result.nativeGuestUnresolvedEventExpirations.find(({ personId }) => personId === actor.id);
  assert.ok(expiry, JSON.stringify({
    unresolved: result.nativeGuestUnresolvedEventExpirations,
    knownNoop: result.nativeGuestKnownNoopEventExpirations,
    resolved: result.nativeGuestEvent65Resolutions,
  }));
  assert.equal(expiry.reason, 'event65-invalid-fallback-roll');
  assert.equal(expiry.randomDraws.length, 1, 'the invalid raw sample stops candidate enumeration immediately');
  assert.equal(expiry.randomDraws[0].sample, 1.00000001);
  assert.equal(Math.fround(expiry.randomDraws[0].sample), 1, 'the raw invalid value would round to a valid-looking float32 endpoint');
  assert.equal(Object.hasOwn(expiry.randomDraws[0], 'roll'), false,
    'invalid raw input is rejected before float32 conversion');
  assert.equal(expiry.guestEventFollowup, undefined, 'invalid candidate input must not continue to root.guestevent');
  assert.equal(actor.eventNum, 65);
  assert.equal(actor.eventTime, 0);
  assert.equal(observed[0], 1.00000001);
  assert.equal(isValidGameSave(state), true);
});

test('event 65 rejects non-number fallback samples without coercing them', () => {
  for (const sample of ['0.1', null, true]) {
    const { state, actor, candidates } = event65Fixture();
    const values = [sample, ...Array(candidates.length + 2).fill(0.99)];
    const observed = [];

    const result = advanceSeason(state, () => {
      const value = values.shift();
      observed.push(value);
      return value;
    });

    const expiry = result.nativeGuestUnresolvedEventExpirations.find(({ personId }) => personId === actor.id);
    assert.ok(expiry, `sample ${String(sample)} must remain unresolved`);
    assert.equal(expiry.reason, 'event65-invalid-fallback-roll');
    assert.equal(expiry.randomDraws.length, 1, 'a non-number raw sample stops candidate enumeration');
    assert.equal(expiry.guestEventFollowup, undefined, 'invalid input must not schedule a guest follow-up');
    assert.equal(actor.eventNum, 65);
    assert.equal(actor.eventTime, 0);
    assert.equal(observed[0], sample);
    assert.equal(isValidGameSave(state), true);
  }
});

test('event 65 fami -1 history shape remains valid for the unresolved-name formatter branch', () => {
  const { state, actor, candidates } = event65Fixture({ actorFamily: -1 });
  const draws = [0.099, 0.99, 0.99];

  const result = advanceSeason(state, () => draws.shift() ?? 0.99);
  const [expiry] = result.nativeGuestEvent65Resolutions;

  assert.ok(expiry, JSON.stringify(result.nativeGuestEvent65Resolutions));
  assert.equal(expiry.status, 'applied');
  assert.equal(expiry.candidateId, candidates[0].id);
  assert.deepEqual(expiry.histories.personalPayload, [65, -1, actor.id]);
  assert.deepEqual(expiry.histories.sectPayload, [65, candidates[0].id, -1, actor.id]);
  assert.equal(isValidGameSave(state), true);
});

test('event 65 primary-friend route keeps the friend, applies the sex-mismatch relation gate, then records histories', () => {
  const { state, actor, candidates } = event65Fixture({ friendRoute: true });
  const draws = [0.5, 0.099];
  const result = advanceSeason(state, () => draws.shift() ?? 0.99);

  const [expiry] = result.nativeGuestEvent65Resolutions;
  assert.ok(expiry, JSON.stringify(result.nativeGuestEvent65Resolutions));
  assert.equal(expiry.status, 'applied');
  assert.equal(expiry.route, 'primary-friend');
  assert.equal(expiry.candidateId, candidates[0].id);
  assert.deepEqual(expiry.randomDraws, [
    { draw: 'primary-friend-route', roll: Math.fround(0.5) },
    {
      draw: 'sex-mismatch-candidate-tag13-gate',
      candidateId: candidates[0].id,
      threshold: Math.fround(0.1),
      roll: Math.fround(0.099),
    },
  ]);
  assert.equal(expiry.relationshipMutation.method, 'setfriends');
  assert.ok(actor.friends.includes(candidates[0].id));
  assert.ok(candidates[0].friends.includes(actor.id));
  assert.equal(expiry.guestEventFollowup.status, 'scheduled-no-event');
  assert.equal(expiry.guestEventFollowup.eventNum, 0);
  assert.equal(expiry.guestEventFollowup.eventTime, actor.eventTime);
  assert.deepEqual(candidates[0].nativeHistoryEvents.at(-1).payload, [65, actor.fami, actor.id]);
  assert.deepEqual(state.nativeHistoryEvents.at(-1).payload, [65, candidates[0].id, actor.fami, actor.id]);
  assert.equal(isValidGameSave(state), true);
});

test('event 65 persons0 fallback checks root.checklive before later lifecycle fields', () => {
  const { state, candidates } = event65Fixture();
  Object.assign(candidates[0], {
    isPet: true,
    nativeIsPetKnown: true,
    nativeLeaveKnown: false,
  });
  delete candidates[0].leave;
  candidates[1].tags = [9];
  for (const person of candidates.slice(2)) person.leave = true;
  const draws = [0.05, 0.99, 0.99];

  const result = advanceSeason(state, () => draws.shift() ?? 0.99);
  const expiry = result.nativeGuestEvent65Resolutions.find(({ personId }) => personId === 0);

  assert.ok(expiry, JSON.stringify({
    resolved: result.nativeGuestEvent65Resolutions,
    unresolved: result.nativeGuestUnresolvedEventExpirations,
  }));
  assert.equal(expiry.status, 'applied');
  assert.equal(expiry.candidateId, candidates[1].id,
    'root.checklive rejects the known pet before reading its unknown leave flag');
  assert.equal(isValidGameSave(state), true);
});

test('event 65 family-seven mismatch does not trust an unknown source enemy0 placeholder', () => {
  const { state, actor, candidates } = event65Fixture({ actorFamily: 7 });
  candidates[0].sexCode = 4;
  candidates[0].tags = [4];
  actor.nativeEnemy0Known = false;
  const draws = [0.05];

  const result = advanceSeason(state, () => draws.shift() ?? 0.99);
  const expiry = result.nativeGuestUnresolvedEventExpirations.find(({ personId }) => personId === actor.id);

  assert.ok(expiry, JSON.stringify(result.nativeGuestEvent65Resolutions));
  assert.equal(expiry.reason, 'event65-sex-mismatch-source-enemy0-unknown');
  assert.deepEqual(actor.friends, []);
  assert.deepEqual(state.nativeHistoryEvents, []);
  assert.equal(draws.length, 0, 'the native candidate draw is consumed before this mapped enemy0 gate');
});

test('event 65 non-family mismatch does not trust an unknown candidate enemy0 placeholder', () => {
  const { state, actor, candidates } = event65Fixture();
  const candidate = candidates[0];
  candidate.sexCode = 4;
  candidate.tags = [];
  candidate.nativeEnemy0Known = false;
  const draws = [0.05, 0.05];

  const result = advanceSeason(state, () => draws.shift() ?? 0.99);
  const expiry = result.nativeGuestUnresolvedEventExpirations.find(({ personId }) => personId === actor.id);

  assert.ok(expiry, JSON.stringify(result.nativeGuestEvent65Resolutions));
  assert.equal(expiry.reason, 'event65-sex-mismatch-candidate-enemy0-unknown');
  assert.deepEqual(candidate.friends, []);
  assert.deepEqual(state.nativeHistoryEvents, []);
  assert.equal(draws.length, 0, 'candidate selection and first mismatch roll precede enemy0 access');
});

test('event 65 does not infer an empty candidate friend list from an unknown imported projection', () => {
  const { state, actor, candidates } = event65Fixture();
  const candidate = candidates[1];
  Object.assign(candidates[0], { isPet: true, nativeIsPetKnown: true });
  candidate.sexCode = 4;
  candidate.tags = [9];
  candidate.nativeRelationshipsKnown = false;
  candidate.nativeConstructorListsKnown = false;
  candidate.nativeFriendsKnown = false;
  candidate.nativeTagsKnown = true;

  const draws = [0.05, 0.05];
  const result = advanceSeason(state, () => draws.shift() ?? 0.99);
  const expiry = result.nativeGuestUnresolvedEventExpirations.find(({ personId }) => personId === actor.id);

  assert.ok(expiry, JSON.stringify({
    resolved: result.nativeGuestEvent65Resolutions,
    unresolved: result.nativeGuestUnresolvedEventExpirations,
  }));
  assert.equal(expiry.reason, 'event65-sex-mismatch-candidate-friends-unknown');
  assert.equal(expiry.candidateId, candidate.id);
  assert.deepEqual(candidate.friends, []);
  assert.deepEqual(state.nativeHistoryEvents, []);
  assert.equal(draws.length, 0, 'candidate selection and the mismatch gate precede the friend-list read');
});

test('event 65 clearfriends stops when source enemy0 is explicitly unknown', () => {
  const { state, actor, candidates } = event65Fixture({ friendRoute: true, actorFamily: 7 });
  actor.nativeEnemy0Known = false;
  const candidateId = candidates[0].id;

  const result = advanceSeason(state, () => 0.99);
  const expiry = result.nativeGuestUnresolvedEventExpirations.find(({ personId }) => personId === actor.id);

  assert.ok(expiry, JSON.stringify({
    resolved: result.nativeGuestEvent65Resolutions,
    unresolved: result.nativeGuestUnresolvedEventExpirations,
  }));
  assert.equal(expiry.reason, 'event65-clearfriends-inputs-unknown');
  assert.deepEqual(expiry.relationshipCleanup, {
    status: 'unknown-inputs',
    reason: 'source-enemy0-unknown',
  });
  assert.deepEqual(actor.friends, [candidateId]);
  assert.deepEqual(state.nativeHistoryEvents, []);
});

test('event 65 stops before effects when its source ID is duplicated in the local roster', () => {
  const { state, actor, candidates } = event65Fixture({ friendRoute: true });
  for (const candidate of candidates) candidate.isPet = true;
  const duplicate = {
    ...structuredClone(actor),
    guest: false,
    isPet: true,
    eventNum: 0,
    eventTime: 0,
    nativeHistoryEvents: [],
  };
  state.disciples.push(duplicate);
  let draws = 0;

  const result = advanceSeason(state, () => { draws += 1; return 0.99; });
  assert.equal(result.status, 'unknown-person-roster');
  assert.equal(result.reason, 'duplicate-or-invalid-native-person-ids');
  assert.equal(actor.eventNum, 65);
  assert.equal(actor.eventTime, 1,
    'the global person-ID preflight stops before the guest timer decrement');
  assert.equal(Array.isArray(result.nativeGuestUnresolvedEventExpirations), false,
    'the global roster preflight returns before guest-event result arrays are initialized');
  assert.deepEqual(actor.friends, [candidates[0].id]);
  assert.deepEqual(candidates[0].nativeHistoryEvents, []);
  assert.deepEqual(state.nativeHistoryEvents, []);
  assert.equal(draws, 0, 'ambiguous person identity stops before all xun RNG');
});

test('event 65 fallback applies the non-family empty-friend setfriends route', () => {
  const { state, actor, candidates } = event65Fixture();
  candidates[0].sexCode = 4;
  candidates[0].tags = [4];
  const draws = [0.1, 0.05, 0.99, 0.99];

  const result = advanceSeason(state, () => draws.shift() ?? 0.99);
  const [expiry] = result.nativeGuestEvent65Resolutions;

  assert.ok(expiry, JSON.stringify(result.nativeGuestEvent65Resolutions));
  assert.equal(expiry.status, 'applied');
  assert.equal(expiry.route, 'persons0-fallback-selected');
  assert.equal(expiry.candidateId, candidates[0].id);
  assert.equal(expiry.relationshipMutation.method, 'setfriends');
  assert.equal(expiry.randomDraws[1].draw, 'sex-mismatch-candidate-tag13-gate');
  assert.equal(expiry.randomDraws[1].roll, Math.fround(0.05));
  assert.ok(candidates[0].friends.includes(actor.id));
  assert.ok(actor.refriends.includes(candidates[0].id));
  assert.equal(isValidGameSave(state), true);
});

test('event 65 family-seven primary-friend route uses the source tag gate without an extra relationship draw', () => {
  const { state, actor, candidates } = event65Fixture({
    friendRoute: true,
    actorFamily: 7,
    actorTags: [13],
  });
  const draws = [0.5, 0.99, 0.99];

  const result = advanceSeason(state, () => draws.shift() ?? 0.99);
  const [expiry] = result.nativeGuestEvent65Resolutions;

  assert.ok(expiry, JSON.stringify(result.nativeGuestEvent65Resolutions));
  assert.equal(expiry.status, 'applied');
  assert.equal(expiry.route, 'primary-friend');
  assert.equal(expiry.relationshipMutation.method, 'setfriends');
  assert.deepEqual(expiry.randomDraws, [{ draw: 'primary-friend-route', roll: Math.fround(0.5) }]);
  assert.deepEqual(expiry.histories.sectPayload, [65, candidates[0].id, 7, actor.id]);
  assert.equal(isValidGameSave(state), true);
});

test('event 65 does not use constructor-default parent IDs when setfriends parent provenance is unknown', () => {
  const { state, actor, candidates } = event65Fixture({
    friendRoute: true,
    actorFamily: 7,
    actorTags: [13],
  });
  const candidate = candidates[0];
  candidate.nativeRelationshipsKnown = false;
  candidate.nativeConstructorListsKnown = false;
  candidate.nativeFatherKnown = false;
  candidate.nativeMotherKnown = true;
  candidate.nativeFamiKnown = true;
  candidate.nativeRefriendsKnown = true;

  const draws = [0.5];
  const result = advanceSeason(state, () => draws.shift() ?? 0.99);
  const expiry = result.nativeGuestUnresolvedEventExpirations.find(({ personId }) => personId === actor.id);

  assert.ok(expiry, JSON.stringify({
    resolved: result.nativeGuestEvent65Resolutions,
    unresolved: result.nativeGuestUnresolvedEventExpirations,
  }));
  assert.equal(expiry.reason, 'event65-sex-mismatch-setfriends-inputs-unknown');
  assert.equal(expiry.candidateId, candidate.id);
  assert.deepEqual(candidate.refriends, []);
  assert.deepEqual(state.nativeHistoryEvents, []);
  assert.equal(draws.length, 0, 'the known primary-friend route draws once before its relation-field check');
});

test('event 65 non-family setfriends0 route removes one old friend and stores both histories', () => {
  const { state, actor, candidates } = event65Fixture({ friendRoute: true });
  const candidate = candidates[0];
  const oldFriend = candidates[1];
  candidate.tags = [];
  candidate.friends = [oldFriend.id];
  oldFriend.refriends = [candidate.id];
  const draws = [0.5, 0.1, 0.009, 0.99, 0.99];

  const result = advanceSeason(state, () => draws.shift() ?? 0.99);
  const [expiry] = result.nativeGuestEvent65Resolutions;

  assert.ok(expiry, JSON.stringify(result.nativeGuestEvent65Resolutions));
  assert.equal(expiry.status, 'applied');
  assert.equal(expiry.relationshipMutation.method, 'setfriends0');
  assert.equal(expiry.relationshipMutation.removedFriendId, oldFriend.id);
  assert.deepEqual(candidate.friends, [actor.id]);
  assert.deepEqual(oldFriend.refriends, []);
  assert.deepEqual(candidate.nativeHistoryEvents.at(-1).payload, [65, actor.fami, actor.id]);
  assert.deepEqual(state.nativeHistoryEvents.at(-1).payload, [65, candidate.id, actor.fami, actor.id]);
  assert.equal(isValidGameSave(state), true);
});

test('event 65 setfriends0 stops before removing an old friend with unknown refriends provenance', () => {
  const { state, actor, candidates } = event65Fixture({ friendRoute: true });
  const candidate = candidates[0];
  const oldFriend = candidates[1];
  candidate.tags = [];
  candidate.friends = [oldFriend.id];
  oldFriend.refriends = [];
  oldFriend.nativeRefriendsKnown = false;
  const draws = [0.5, 0.05, 0.009];

  const result = advanceSeason(state, () => draws.shift() ?? 0.99);
  const expiry = result.nativeGuestUnresolvedEventExpirations.find(({ personId }) => personId === actor.id);

  assert.ok(expiry, JSON.stringify({
    resolved: result.nativeGuestEvent65Resolutions,
    unresolved: result.nativeGuestUnresolvedEventExpirations,
  }));
  assert.equal(expiry.reason, 'event65-sex-mismatch-setfriends0-inputs-unknown');
  assert.deepEqual(expiry.relationshipMutation, {
    method: 'setfriends0',
    status: 'old-friend-refriends-unknown',
  });
  assert.deepEqual(candidate.friends, [oldFriend.id]);
  assert.deepEqual(oldFriend.refriends, []);
  assert.deepEqual(state.nativeHistoryEvents, []);
  assert.equal(draws.length, 0, 'the missing reciprocal list is discovered after the native replacement gates');
});

test('event 65 leaves a first missing friend reference unresolved without relation mutations', () => {
  const { state, actor } = event65Fixture({ friendRoute: true });
  actor.friends = [0x7ffffffe];

  const result = advanceSeason(state, () => 0.99);

  assert.deepEqual(result.nativeGuestUnresolvedEventExpirations, [{
    personId: actor.id,
    eventNum: 65,
    eventTime: 0,
    status: 'expiry-effect-unresolved',
    knownPrefix: 'person.clearfriends',
    otherEvent65BranchesUnresolved: true,
    reason: 'event65-clearfriends-inputs-unknown',
    relationshipCleanup: { status: 'unknown-inputs', reason: 'referenced-person-missing' },
  }]);
  assert.deepEqual(actor.friends, [0x7ffffffe]);
  assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 65), false);
  assert.equal(isValidGameSave(state), true);
});

test('event 65 preserves known clearfriends removals before a later missing friend key', () => {
  const { state, actor, candidates } = event65Fixture({ friendRoute: true });
  const deadFriend = candidates[0];
  deadFriend.alive = false;
  actor.friends = [deadFriend.id, 0x7ffffffe];

  const result = advanceSeason(state, () => 0.99);
  const [expiry] = result.nativeGuestUnresolvedEventExpirations;

  assert.deepEqual(expiry, {
    personId: actor.id,
    eventNum: 65,
    eventTime: 0,
    status: 'expiry-effect-unresolved',
    knownPrefix: 'person.clearfriends',
    otherEvent65BranchesUnresolved: true,
    reason: 'event65-clearfriends-inputs-unknown',
    relationshipCleanup: {
      status: 'partial-known-prefix',
      reason: 'referenced-person-missing',
      friendsRemoved: 1,
    },
  });
  assert.deepEqual(actor.friends, [0x7ffffffe]);
  assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 65), false);
  assert.equal(isValidGameSave(state), true);
});
