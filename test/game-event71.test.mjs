import test from 'node:test';
import assert from 'node:assert/strict';
import {
  applyNativeLoadRepairs,
  NATIVE_BOOK_WRITE_XUNS,
  advanceNativeLeaveEvent,
  advanceSeason as advanceNativeSeason,
  createGame,
  expelDisciple,
  isNativeCheckliveEligible,
  isValidGameSave,
  resolveNativeBirthChoice,
  scheduleNativeLeaveEvent,
} from '../src/game.mjs';
import { createNativeUnityRandom } from '../src/native-unity-rng.mjs';

function withExplicitTestRangeInt(rng) {
  if (typeof rng !== 'function' || typeof rng.rangeInt === 'function'
    || typeof rng.nextUint32 === 'function') return rng;
  // Legacy branch fixtures intentionally model the integer Range call with a
  // separate test capability. Production code must never synthesize this from
  // Random.value; native raw-word behavior is tested independently.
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

function sequence(values, fallback = 0.5) {
  const queue = [...values];
  return withExplicitTestRangeInt(() => (queue.length ? queue.shift() : fallback));
}

function event71RandomWithInvalidValueAt(drawNumber, invalidValue) {
  let draws = 0;
  const rng = () => {
    draws += 1;
    return draws === drawNumber ? invalidValue : 0.5;
  };
  rng.rangeInt = (minInclusive, maxExclusive) => (
    minInclusive < maxExclusive ? minInclusive : maxExclusive + 1
  );
  rng.rangeFloat = (minInclusive, maxInclusive) => (minInclusive + maxInclusive) / 2;
  return { rng, get draws() { return draws; } };
}

function event71Fixture() {
  const game = createGame('事件 71 測試宗門', { initialTraits: [] });
  const source = game.disciples[0];
  Object.assign(source, {
    name: '失散女修',
    age: 38,
    alive: false,
    leave: true,
    onevent: false,
    eventNum: 71,
    eventTime: 1,
    sexCode: 4,
    partner0: 1,
    nativeRelationshipsKnown: true,
    nativeLevelL: 0,
    apprenticeIds: [],
  });
  source.nativeAppearance = Array.isArray(source.nativeAppearance)
    ? [...source.nativeAppearance]
    : Array(22).fill(0);
  source.nativeAppearance[0] = source.id;
  source.nativeAppearance[1] = source.sexCode;
  const partner = structuredClone(source);
  Object.assign(partner, {
    id: 1,
    name: '道侶',
    alive: true,
    leave: false,
    onevent: false,
    eventNum: -1,
    eventTime: 0,
    sexCode: 3,
    partner0: 0,
    nativeRelationshipsKnown: true,
  });
  partner.nativeAppearance = Array.isArray(source.nativeAppearance)
    ? [...source.nativeAppearance]
    : Array(22).fill(0);
  partner.nativeAppearance[0] = partner.id;
  partner.nativeAppearance[1] = partner.sexCode;
  game.disciples.push(partner);
  return { game, source, partner };
}

function event70Fixture() {
  const game = createGame('事件 70 測試宗門', { initialTraits: [] });
  const source = game.disciples[0];
  Object.assign(source, {
    alive: false, leave: true, onevent: false, eventNum: 70, eventTime: 1,
    feel: 12, nativeLevelL: 2, enemies: [], nativeEnemyListKnown: true,
  });
  const candidate = structuredClone(source);
  Object.assign(candidate, {
    id: 1, alive: true, leave: false, onevent: false, eventNum: -1, eventTime: 0,
    feel: 0, nativeLevelL: 2, nativeJob: 0, enemies: [], nativeEnemyListKnown: true,
    nativeCreationCoverage: 'partial-test-event70-candidate',
  });
  game.disciples.push(candidate);
  return { game, source, candidate };
}

test('root.leaveevent schedule follows the event 71, 69, 70, and no-event gates', () => {
  const game = createGame('離宗事件排程', { initialTraits: [] });
  const person = game.disciples[0];
  Object.assign(person, {
    sexCode: 4,
    nativeRelationshipsKnown: true,
    nativeLevelL: 0,
    apprenticeIds: [],
    eventNum: -1,
  });

  const event71 = scheduleNativeLeaveEvent(game, person, sequence([0.25, 0.5]));
  assert.equal(event71.status, 'event71-scheduled');
  assert.equal(person.eventNum, 71);
  assert.equal(person.eventTime, 3780);

  person.sexCode = 3;
  const event69 = scheduleNativeLeaveEvent(game, person, sequence([0.55, 0]));
  assert.equal(event69.status, 'event69-scheduled-expiry-partial');
  assert.equal(person.eventNum, 69);
  assert.equal(person.eventTime, 360);

  const event70 = scheduleNativeLeaveEvent(game, person, sequence([0.6, 0]));
  assert.equal(event70.status, 'event70-scheduled-expiry-partial');
  assert.equal(person.eventNum, 70);
  assert.equal(person.eventTime, 360);

  const noEvent = scheduleNativeLeaveEvent(game, person, sequence([0.91]));
  assert.equal(noEvent.status, 'no-leave-event');
  assert.equal(person.eventTime, 0);
  assert.equal(person.eventNum, 70, 'root.leaveevent clears the timer without replacing the old event number');
});

test('root.leaveevent rejects out-of-range Random.value without changing the scheduled event', () => {
  for (const invalidSample of [-0.01, 1.01, '0.5', null, true]) {
    const game = createGame('無效離宗排程抽樣', { initialTraits: [] });
    const person = game.disciples[0];
    Object.assign(person, { eventNum: 42, eventTime: 1234, sexCode: 3 });
    let calls = 0;

    const result = scheduleNativeLeaveEvent(game, person, () => {
      calls += 1;
      return invalidSample;
    });

    assert.equal(result.status, 'invalid-random-value', `sample ${invalidSample}`);
    assert.equal(result.roll, invalidSample);
    assert.equal(calls, 1, 'invalid Random.value must stop before a delay draw');
    assert.equal(person.eventNum, 42, 'the existing event ID must be preserved');
    assert.equal(person.eventTime, 1234, 'the existing timer must be preserved');
  }
});

test('root.leaveevent fails closed when the delay source lacks Unity integer Range', () => {
  const game = createGame('缺少整數 Range 的離宗排程', { initialTraits: [] });
  const person = game.disciples[0];
  Object.assign(person, { eventNum: 42, eventTime: 1234, sexCode: 3 });
  let valueDraws = 0;
  const valueOnly = () => {
    valueDraws += 1;
    return 0.55;
  };

  const result = scheduleNativeLeaveEvent(game, person, valueOnly);

  assert.equal(result.status, 'unknown-rng');
  assert.equal(result.reason, 'leave-event-delay-raw-uint32-source-unavailable');
  assert.equal(result.eventNum, 42);
  assert.equal(result.eventTime, 1234);
  assert.equal(valueDraws, 1, 'the unsupported integer delay must not consume Random.value');
  assert.equal(person.eventNum, 42);
  assert.equal(person.eventTime, 1234);
});

test('root.leaveevent uses a raw uint32 modulo draw for its integer delay', () => {
  const game = createGame('原始 uint32 離宗排程', { initialTraits: [] });
  const person = game.disciples[0];
  Object.assign(person, { eventNum: 42, eventTime: 1234, sexCode: 3 });
  let valueDraws = 0;
  let rawDraws = 0;
  const rawOnly = () => {
    valueDraws += 1;
    return 0.55;
  };
  rawOnly.nextUint32 = () => {
    rawDraws += 1;
    return 2;
  };

  const result = scheduleNativeLeaveEvent(game, person, rawOnly);

  assert.equal(result.status, 'event69-scheduled-expiry-partial');
  assert.equal(result.eventTime, 362, '360 + (2 % (7200 - 360))');
  assert.equal(rawDraws, 1);
  assert.equal(valueDraws, 1, 'the delay does not consume Random.value');
});

test('root.guestevent does not spend a Random.value draw to invent an integer delay', () => {
  const game = createGame('缺少整數 Range 的客人排程', { initialTraits: [] });
  const person = game.disciples[0];
  person.eventNum = 42;
  person.eventTime = 123;
  const values = [0.9, 0.2, 0.099];
  let draws = 0;
  const valueOnly = () => {
    draws += 1;
    return values.shift();
  };

  const result = expelDisciple(game, person.id, valueOnly);

  assert.equal(result.guestEventResult.status, 'unknown-rng');
  assert.equal(result.guestEventResult.reason,
    'root-guestevent-delay-raw-uint32-source-unavailable');
  assert.equal(result.guestEventResult.scheduled, false);
  assert.equal(draws, 3, 'the unsupported delay stops before consuming a fourth Random.value');
  assert.equal(person.eventNum, 42);
  assert.equal(person.eventTime, 123);
});

test('event 69 expiry returns equipment and writes the mapped personal and sect histories', () => {
  const game = createGame('離宗事件到期', { initialTraits: [] });
  game.nativeSaveMaps.ints.year = 1;
  const person = game.disciples[0];
  Object.assign(person, { alive: false, leave: true, feel: 30, eventNum: 69, eventTime: 1 });

  const event69 = advanceNativeLeaveEvent(game, person, () => 0.5);
  assert.equal(event69.status, 'event69-returned');
  assert.equal(person.alive, true);
  assert.equal(person.leave, false);
  assert.equal(person.feel, -20);
  assert.equal(person.onevent, false, 'the timer does not set the onevent field');
  assert.equal(person.nativeOnChange, true);
  assert.equal(event69.itemToHome.status, 'applied');
  assert.equal(event69.itemToHome.complete, true);
  assert.deepEqual(event69.personalHistoryInput, [0, 69]);
  assert.deepEqual(event69.sectHistoryPayload, [69, person.id]);
  assert.deepEqual(person.nativeHistoryEvents.at(-1).payload, [69]);
  assert.deepEqual(person.nativeHistoryEvents.at(-1).nativeInputPayload, [1, 69]);
  assert.equal(person.nativeHistoryEvents.at(-1).nativeYear, 1);
  assert.equal(person.nativeHistoryEvents.at(-1).nativeYearKnown, true);
  assert.ok(Number.isSafeInteger(person.nativeHistoryEvents.at(-1).nativeHistorySequence),
    'event69 personal history receives a local archive-order token');
  assert.deepEqual(game.nativeHistoryEvents.at(-1).payload, [69, person.id]);
  assert.equal(game.nativeHistoryEvents.at(-1).relatedPersonId, person.id);
  assert.equal(game.nativeHistoryEvents.at(-1).nativeYearKnown, true);
  assert.equal(isValidGameSave(game), true, 'the event-69 history pair remains save-valid');

  Object.assign(person, { alive: false, leave: true, eventNum: 70, eventTime: 1 });
  delete person.nativeLevelL;
  const event70 = advanceNativeLeaveEvent(game, person, () => 0.5);
  assert.equal(event70.status, 'event70-expiry-unresolved');
  assert.equal(person.eventTime, 0);
  assert.equal(person.alive, false, 'the unresolved relationship branch does not invent an outcome');
  assert.equal(person.leave, true);
  assert.equal(person.onevent, false);
});

test('leave-event expiry stops before countdown when the local roster duplicates the source ID', () => {
  const game = createGame('離宗重複人物 ID', { initialTraits: [] });
  game.nativeSaveMaps.ints.year = 1;
  const person = game.disciples[0];
  Object.assign(person, { alive: false, leave: true, feel: 30, eventNum: 69, eventTime: 1 });
  const duplicate = structuredClone(person);
  game.disciples.push(duplicate);

  const result = advanceNativeLeaveEvent(game, person, () => 0.5);

  assert.equal(result.status, 'leave-event-source-identity-unknown');
  assert.equal(result.reason, 'duplicate-person-id');
  assert.equal(result.matchingPeople, 2);
  for (const entry of [person, duplicate]) {
    assert.equal(entry.eventTime, 1, 'ambiguous source identity must not consume the countdown');
    assert.equal(entry.alive, false, 'ambiguous source identity must not apply the return effect');
    assert.equal(entry.leave, true);
    assert.equal(entry.feel, 30);
    assert.deepEqual(entry.nativeHistoryEvents, []);
  }
  assert.deepEqual(game.nativeHistoryEvents, []);
});

test('event 69 keeps its history writers when equipment data is unknown', () => {
  const game = createGame('離宗裝備未知', { initialTraits: [] });
  game.nativeSaveMaps.ints.year = 1;
  const person = game.disciples[0];
  Object.assign(person, { alive: false, leave: true, feel: 0, eventNum: 69, eventTime: 1 });
  person.nativeEquipmentSlotsKnown = person.nativeEquipmentSlotsKnown.map(() => false);

  const result = advanceNativeLeaveEvent(game, person, () => 0.5);

  assert.equal(result.status, 'event69-returned-partial');
  assert.equal(result.itemToHome.status, 'unknown-equipment-slots');
  assert.deepEqual(person.nativeHistoryEvents.at(-1).nativeInputPayload, [1, 69]);
  assert.deepEqual(game.nativeHistoryEvents.at(-1).payload, [69, person.id]);
  assert.equal(isValidGameSave(game), true);
});

test('event 69 reports incomplete itemtohome effect refresh after preserving known ownership and histories', () => {
  const game = createGame('離宗效果刷新未知', { initialTraits: [] });
  game.nativeSaveMaps.ints.year = 1;
  game.nativeBookCollectionKnown = false;
  const person = game.disciples[0];
  Object.assign(person, { alive: false, leave: true, feel: 30, eventNum: 69, eventTime: 1 });

  const result = advanceNativeLeaveEvent(game, person, () => 0.5);

  assert.equal(result.status, 'event69-returned-partial');
  assert.equal(result.itemToHome.status, 'applied');
  assert.equal(result.itemToHome.complete, true,
    'the compatibility completion flag continues to describe the owner writes');
  assert.equal(result.itemToHome.ownershipComplete, true,
    'known item owners remain updated even when the effect refresh is incomplete');
  assert.equal(result.itemToHome.effectsComplete, false);
  assert.equal(result.itemToHome.effectRefresh.effectsComplete, false);
  assert.equal(result.itemToHome.effectRefresh.book.status, 'no-native-books');
  assert.equal(person.alive, true);
  assert.equal(person.leave, false);
  assert.equal(person.feel, -20);
  assert.deepEqual(person.nativeHistoryEvents.at(-1).nativeInputPayload, [1, 69]);
  assert.deepEqual(game.nativeHistoryEvents.at(-1).payload, [69, person.id]);
  assert.ok(result.unknowns.some((unknown) => unknown.includes('effect refresh is incomplete')));
});

test('event 70 returns on a qualifying relationship roll and records both histories', () => {
  const { game, source, candidate } = event70Fixture();
  game.nativeSaveMaps.ints.year = 10;
  game.nativeYearCache = 10;
  const event70 = advanceNativeLeaveEvent(game, source, () => 0.2, [], [candidate]);

  assert.equal(event70.status, 'event70-returned-partial');
  assert.equal(event70.candidateId, candidate.id);
  assert.equal(event70.candidateOrder, 'single candidate; dictionary slot order cannot change the result');
  assert.equal(source.eventNum, 70);
  assert.equal(source.eventTime, 0);
  assert.equal(source.alive, true);
  assert.equal(source.leave, false);
  assert.equal(source.feel, 22);
  assert.equal(source.nativeOnChange, true);
  assert.equal(source.onevent, false);
  assert.equal(event70.itemToHome.status, 'applied');
  assert.equal(event70.itemToHome.complete, true);
  const personalHistory = source.nativeHistoryEvents.at(-1);
  const sectHistory = game.nativeHistoryEvents.at(-1);
  assert.deepEqual(personalHistory.nativeInputPayload, [10, 70, candidate.id, source.id]);
  assert.deepEqual(event70.personalHistoryInput, [10, 70, candidate.id, source.id]);
  assert.equal(personalHistory.nativeYearKnown, true);
  assert.equal(personalHistory.nativeYear, 10);
  assert.equal(personalHistory.nativeHistorySequence, 0);
  assert.equal(game.nativeHistorySequenceNext, 1);
  assert.deepEqual(sectHistory.payload, [70, candidate.id, source.id]);
  assert.equal(sectHistory.relatedPersonId, candidate.id);
  assert.equal(sectHistory.sourcePersonId, source.id);
  assert.equal(sectHistory.nativeYearKnown, true);
  assert.equal(isValidGameSave(game), true, 'the verified event-70 sect-history fields remain save-valid');
  const invalidPersonalYear = structuredClone(game);
  invalidPersonalYear.disciples.find(({ id }) => id === source.id)
    .nativeHistoryEvents.at(-1).nativeInputPayload[0] = 9;
  assert.equal(isValidGameSave(invalidPersonalYear), false,
    'event-70 personal input year must match the person.addhistory-captured root year');
});

test('advanceSeason proves persons0 dictionary order for a dense imported roster prefix', () => {
  const { game, source, candidate } = event70Fixture();
  game.nativeImportMetadata = {
    sourceBuild: '1.368',
    persons0OrderProvenance: {
      status: 'proven',
      build: '1.368/4',
      reason: 'dense-zero-based-live-person-ids-skip-load-repair',
      importedPersonIdsInOrder: [source.id],
    },
    nativePostLoadCreatedPersonIds: [candidate.id],
  };

  const result = advanceSeason(game, () => 0.2);
  const event70 = result.nativeLeaveEventResolutions.find(({ eventNum, personId }) => (
    eventNum === 70 && personId === source.id
  ));

  assert.equal(event70?.status, 'event70-returned-partial');
  assert.equal(event70?.candidateId, candidate.id);
  assert.equal(event70?.nativeDictionaryOrderParityKnown, true);
  assert.equal(event70?.candidateOrder,
    'provided-persons0-array-order; native dictionary slot parity proven');
  assert.equal(event70?.unknowns.includes(
    'the supplied persons0 array order is not mapped to the per-save dns.persons0 dictionary slots',
  ), false);
});

test('advanceSeason preserves proven persons0 slot order after sparse native load repair', () => {
  const { game, source, candidate } = event70Fixture();
  Object.assign(source, { id: 0 });
  Object.assign(candidate, { id: 2 });
  source.nativeAppearance = Array(22).fill(0);
  source.nativeAppearance[0] = source.id;
  candidate.nativeAppearance = Array(22).fill(0);
  candidate.nativeAppearance[0] = candidate.id;
  const secondCandidate = structuredClone(candidate);
  Object.assign(secondCandidate, { id: 4, name: '第二候選' });
  secondCandidate.nativeAppearance[0] = secondCandidate.id;
  game.disciples = [source, candidate, secondCandidate];
  game.nextDiscipleId = 5;
  game.nativeImportMetadata = {
    sourceBuild: '1.368',
    persons0OrderProvenance: {
      status: 'unknown', build: '1.368/4', reason: 'person-ids-not-dense-zero-based',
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

  const repaired = applyNativeLoadRepairs(
    game,
    createNativeUnityRandom([11111103, 68888889, 29999997, 88888887]),
  );
  assert.equal(repaired.status, 'applied-partial');
  assert.deepEqual(repaired.game.disciples.map(({ id }) => id), [0, 2, 4, 1, 3]);
  assert.deepEqual(
    repaired.game.nativeImportMetadata.persons0OrderProvenance.expectedDictionaryIdsInOrder,
    [0, 2, 4, 1, 3],
  );

  const result = advanceSeason(repaired.game, sequence([0.4, 0.2]));
  const event70 = result.nativeLeaveEventResolutions.find(({ eventNum, personId }) => (
    eventNum === 70 && personId === source.id
  ));

  assert.equal(event70?.status, 'event70-returned-partial');
  assert.equal(event70?.candidateId, secondCandidate.id,
    'the second eligible person is selected after the first candidate fails its roll');
  assert.equal(event70?.randomDraws, 2);
  assert.equal(event70?.nativeDictionaryOrderParityKnown, true);
  assert.equal(event70?.candidateOrder,
    'provided-persons0-array-order; native dictionary slot parity proven');
});

test('advanceSeason captures event-70 histories before the annual root year-cache refresh', () => {
  const { game, source, candidate } = event70Fixture();
  game.seasonCount = 360;
  game.year = 11;
  game.nativeYearCache = 10;
  game.nativeSaveMaps = { ints: { time: 360, year: 10 } };

  const result = advanceSeason(game, () => 0.2);
  const resolution = result.nativeLeaveEventResolutions.find(({ eventNum, personId }) => (
    eventNum === 70 && personId === source.id
  ));
  const personal = source.nativeHistoryEvents.find((event) => event.eventId === 70);
  const sect = game.nativeHistoryEvents.find((event) => (
    event.eventId === 70 && event.sourcePersonId === source.id
  ));

  assert.equal(resolution?.status, 'event70-returned-partial');
  assert.equal(personal?.nativeYear, 10);
  assert.equal(personal?.nativeYearKnown, true);
  assert.equal(sect?.nativeYear, 10);
  assert.equal(game.nativeYearCache, 11, 'the annual cache refresh occurs after event processing');
  assert.equal(game.nativeSaveMaps.ints.year, 11);
  assert.equal(game.nativeSaveMaps.ints.time, 361);
  assert.equal(isValidGameSave(game), true);
});

test('event 70 applies level, enemy, and job gates before its 30 percent roll', () => {
  const { game, source, candidate } = event70Fixture();
  const lower = structuredClone(candidate);
  Object.assign(lower, { id: 2, nativeLevelL: 1 });
  const enemy = structuredClone(candidate);
  Object.assign(enemy, { id: 3 });
  const wrongJob = structuredClone(candidate);
  Object.assign(wrongJob, { id: 4, nativeJob: 10 });
  const secondMatch = structuredClone(candidate);
  Object.assign(secondMatch, { id: 5 });
  source.enemies = [enemy.id];
  game.disciples.push(lower, enemy, wrongJob, secondMatch);

  const draws = sequence([0.4, 0.2]);
  const resolution = advanceNativeLeaveEvent(
    game, source, draws, [], [candidate, lower, enemy, wrongJob, secondMatch], null, true,
  );
  assert.equal(resolution.status, 'event70-returned-partial');
  assert.equal(resolution.candidateId, secondMatch.id);
  assert.equal(resolution.randomDraws, 2);
  assert.equal(source.feel, 22);

  const thresholdFixture = event70Fixture();
  const boundary = advanceNativeLeaveEvent(
    thresholdFixture.game, thresholdFixture.source, () => 0.3, [], [thresholdFixture.candidate],
  );
  assert.equal(boundary.status, 'event70-expired-no-return-partial');
  assert.equal(boundary.randomDraws, 1);
  assert.equal(thresholdFixture.source.alive, false);
  assert.equal(thresholdFixture.source.leave, true);
});

test('event 70 stops at the first eligible candidate when an injected random value is invalid', () => {
  for (const invalidValue of [Number.NaN, Number.POSITIVE_INFINITY, -0.001, 1.001, '0.1', null, true]) {
    const { game, source, candidate } = event70Fixture();
    const secondCandidate = structuredClone(candidate);
    Object.assign(secondCandidate, { id: 2, nativeJob: 0, enemies: [] });
    game.disciples.push(secondCandidate);
    const injectedValues = [invalidValue, 0.1];
    let draws = 0;

    const result = advanceNativeLeaveEvent(
      game, source, () => injectedValues[draws++], [], [candidate, secondCandidate], null, true,
    );

    assert.equal(result?.status, 'event70-expiry-unresolved');
    assert.equal(result?.candidateId, candidate.id);
    assert.equal(result?.scanned, 1);
    assert.equal(result?.randomDraws, 1);
    assert.ok(Object.is(result?.invalidRandomValue, invalidValue));
    assert.equal(draws, 1, 'invalid input must not be treated as a rejected draw before scanning onward');
    assert.equal(source.eventTime, 0);
    assert.equal(source.alive, false);
    assert.equal(source.leave, true);
    assert.equal(candidate.alive, true);
    assert.equal(secondCandidate.alive, true);
    assert.equal(game.nativeHistoryEvents.some(({ eventId }) => eventId === 70), false);
  }
});

test('event 70 follows the supplied persons0 order and requires that ordered snapshot', () => {
  const { game, source, candidate: firstById } = event70Fixture();
  const secondById = structuredClone(firstById);
  Object.assign(secondById, { id: 2, nativeJob: 0, nativeLevelL: 2, enemies: [] });
  game.disciples.push(secondById);
  const orderedSnapshot = [secondById, firstById];
  const ordered = advanceNativeLeaveEvent(game, source, () => 0.1, [], orderedSnapshot, null, true);

  assert.equal(ordered.status, 'event70-returned-partial');
  assert.equal(ordered.candidateId, secondById.id, 'the provided dictionary-slot projection wins even when its key is larger');
  assert.equal(ordered.randomDraws, 1);

  const missingSnapshot = event70Fixture();
  let draws = 0;
  const unresolved = advanceNativeLeaveEvent(
    missingSnapshot.game, missingSnapshot.source,
    () => { draws += 1; return 0.1; },
  );
  assert.equal(unresolved.status, 'event70-expiry-unresolved');
  assert.equal(draws, 0);
  assert.match(unresolved.unknowns[0], /game\.disciples order is not a proven substitute/);
  assert.equal(missingSnapshot.source.alive, false);
});

test('event 70 keeps a multi-candidate result unresolved when dictionary order is unproven', () => {
  const { game, source, candidate } = event70Fixture();
  const secondCandidate = structuredClone(candidate);
  Object.assign(secondCandidate, { id: 2, nativeJob: 0, nativeLevelL: 2, enemies: [] });
  game.disciples.push(secondCandidate);
  let draws = 0;

  const result = advanceNativeLeaveEvent(
    game, source, () => { draws += 1; return 0.1; }, [], [candidate, secondCandidate],
  );

  assert.equal(result.status, 'event70-expiry-unresolved');
  assert.equal(result.scanned, 0);
  assert.equal(result.randomDraws, 0);
  assert.equal(result.nativeDictionaryOrderParityKnown, false);
  assert.match(result.unknowns[0], /multiple persons0 candidates/);
  assert.equal(draws, 0);
  assert.equal(source.eventTime, 0);
  assert.equal(source.alive, false);
  assert.equal(source.leave, true);
  assert.equal(game.nativeHistoryEvents.some(({ eventId }) => eventId === 70), false);
});

test('event 70 leaves outcome unresolved when enemy list or candidate native data is unknown', () => {
  const missingEnemyList = event70Fixture();
  missingEnemyList.source.nativeEnemyListKnown = false;
  let draws = 0;
  const enemyResult = advanceNativeLeaveEvent(missingEnemyList.game, missingEnemyList.source, () => { draws += 1; return 0.1; });
  assert.equal(enemyResult.status, 'event70-expiry-unresolved');
  assert.equal(draws, 0);

  const missingCandidateLevel = event70Fixture();
  delete missingCandidateLevel.candidate.nativeLevelL;
  const levelResult = advanceNativeLeaveEvent(
    missingCandidateLevel.game, missingCandidateLevel.source,
    () => { draws += 1; return 0.1; }, [], [missingCandidateLevel.candidate],
  );
  assert.equal(levelResult.status, 'event70-expiry-unresolved');
  assert.equal(draws, 0);
});

test('event 70 stops at an unknown checklive candidate before later candidate RNG', () => {
  const { game, source, candidate } = event70Fixture();
  const flyingCandidate = structuredClone(candidate);
  Object.assign(flyingCandidate, {
    id: 2,
    name: '前序飛升候選人',
    alive: true,
    fly: true,
    nativeFlyKnown: true,
    nativeOnChange: false,
  });
  const unknownCandidate = structuredClone(candidate);
  Object.assign(unknownCandidate, {
    id: 3,
    name: '生命旗標未知的候選人',
    alive: false,
    fly: false,
    nativeFlyKnown: false,
    nativeOnChange: false,
  });
  const laterEligibleCandidate = structuredClone(candidate);
  Object.assign(laterEligibleCandidate, {
    id: 4,
    name: '後續可返回候選人',
    alive: true,
    fly: false,
    nativeFlyKnown: true,
    nativeOnChange: false,
  });
  game.disciples.push(flyingCandidate, unknownCandidate, laterEligibleCandidate);
  let draws = 0;

  const result = advanceNativeLeaveEvent(
    game, source, () => { draws += 1; return draws === 1 ? 0.5 : 0.1; }, [],
    [candidate, flyingCandidate, unknownCandidate, laterEligibleCandidate], null, true,
  );

  assert.equal(result.status, 'event70-expiry-unresolved');
  assert.equal(result.candidateId, unknownCandidate.id);
  assert.equal(result.scanned, 1);
  assert.equal(result.randomDraws, 1);
  assert.deepEqual(result.unresolvedEligibility, {
    personId: unknownCandidate.id,
    field: 'fly',
  });
  assert.equal(candidate.alive, true);
  assert.equal(flyingCandidate.alive, false,
    'root.checklive preserves the earlier known flying-candidate side effect');
  assert.equal(flyingCandidate.nativeOnChange, true);
  assert.equal(unknownCandidate.alive, false);
  assert.equal(unknownCandidate.nativeOnChange, false);
  assert.equal(laterEligibleCandidate.alive, true);
  assert.equal(laterEligibleCandidate.nativeOnChange, false);
  assert.equal(draws, 1, 'later eligible candidates do not consume RNG after unknown checklive');
  assert.equal(source.alive, false);
  assert.equal(source.leave, true);
  assert.equal(game.nativeHistoryEvents.some(({ eventId }) => eventId === 70), false);
});

test('event 70 reuses the xun-start snapshot so newly returned people are not candidates', () => {
  const game = createGame('事件 70 快照');
  const [firstSource, secondSource, candidate] = game.disciples;
  Object.assign(firstSource, {
    alive: false, leave: true, eventNum: 70, eventTime: 1, feel: 0,
    nativeLevelL: 1, enemies: [], nativeEnemyListKnown: true,
  });
  Object.assign(secondSource, {
    alive: false, leave: true, eventNum: 70, eventTime: 1, feel: 0,
    nativeLevelL: 1, enemies: [candidate.id], nativeEnemyListKnown: true,
  });
  Object.assign(candidate, {
    alive: true, leave: false, guest: false, isPet: false, onevent: false,
    nativeJob: 0, nativeLevelL: 1,
  });
  const persons0 = [candidate];

  const first = advanceNativeLeaveEvent(game, firstSource, () => 0.1, [], persons0);
  const second = advanceNativeLeaveEvent(game, secondSource, () => 0.1, [], persons0);
  assert.equal(first.status, 'event70-returned-partial');
  assert.equal(firstSource.alive, true);
  assert.equal(second.status, 'event70-expired-no-return-partial');
  assert.equal(second.randomDraws, 0);
  assert.equal(secondSource.alive, false);
});

test('checklive marks flying people changed when it sets them not live', () => {
  const person = { id: 99, alive: true, fly: true, nativeOnChange: false };
  const game = { nativeDeadPersonIds: [] };
  assert.equal(isNativeCheckliveEligible(person, game), false);
  assert.equal(person.alive, false);
  assert.equal(person.nativeOnChange, true);
  assert.deepEqual(game.nativeDeadPersonIds, [99]);
});

test('advanceSeason runs the native non-guest leave-event timer path', () => {
  const game = createGame('離宗事件季推進', { initialTraits: [] });
  const person = game.disciples[0];
  Object.assign(person, {
    alive: false,
    leave: true,
    feel: 12,
    nativeOnChange: false,
    eventNum: 69,
    eventTime: 1,
  });

  const result = advanceSeason(game, () => 0.99);
  assert.ok(result.nativeLeaveEventResolutions.some(({ eventNum, status }) => (
    eventNum === 69 && status === 'event69-returned'
  )));
  assert.equal(person.alive, true);
  assert.equal(person.leave, false);
  assert.equal(person.feel, -38);
  assert.equal(person.nativeOnChange, true);
  assert.equal(person.onevent, false);
});

test('event 71 expiry creates a save-valid pending child and the accept callback enrolls them', () => {
  const { game, source } = event71Fixture();
  const resolution = advanceNativeLeaveEvent(game, source, sequence([0.1]));
  assert.equal(resolution.status, 'event71-choice-pending');
  assert.deepEqual(game.pendingNativeBirths, [{
    eventId: 71, sourceId: source.id, childId: resolution.childId, nativePromptOrder: 1,
  }]);

  const child = game.disciples.find(({ id }) => id === resolution.childId);
  assert.equal(child.motherId, -1);
  assert.equal(child.age, 0);
  assert.equal(child.alive, false);
  assert.equal(child.guest, true);
  assert.equal(child.nativeFaceSaveQueued, true);
  assert.equal(isValidGameSave(JSON.parse(JSON.stringify(game))), true);

  game.nativeSaveMaps.ints.year = 1;
  const accepted = resolveNativeBirthChoice(game, 'accept');
  assert.equal(accepted.status, 'accepted');
  assert.equal(accepted.sourceItemsToHome.status, 'applied');
  assert.equal(accepted.childItemsToHome.status, 'applied');
  assert.equal(accepted.sourceItemsToHome.effectRefresh.equipment.status, 'applied');
  assert.equal(accepted.childItemsToHome.effectRefresh.equipment.status, 'applied');
  assert.equal(source.onevent, false);
  assert.equal(source.alive, true);
  assert.equal(source.leave, false);
  assert.equal(child.alive, true);
  assert.equal(child.guest, false);
  assert.equal(child.masterId, source.id);
  assert.ok(source.apprenticeIds.includes(child.id));
  assert.deepEqual(game.pendingNativeBirths, []);
  const sourceHistory = source.nativeHistoryEvents.at(-1);
  const childHistory = child.nativeHistoryEvents.at(-1);
  assert.deepEqual(sourceHistory.nativeInputPayload, [1, 71, source.id, child.id]);
  assert.equal(sourceHistory.nativeHistorySequence, 0);
  assert.deepEqual(childHistory.nativeInputPayload, [1, 87, 2, source.id]);
  assert.equal(childHistory.nativeHistorySequence, 1);
  assert.equal(accepted.personalHistories.event87Formatter, 'confirmed-single-segment');
  assert.equal(isValidGameSave(JSON.parse(JSON.stringify(game))), true);
});

test('event 71 rejects malformed child RNG draws before committing child or relationship state', () => {
  const invalidSamples = ['0.5', null, true, -0.01, 1.00000001];
  const cases = [
    { stage: 'event71-child-sex', draw: 1, inheritedTag: false },
    { stage: 'event71-inherited-tag-22', draw: 19, inheritedTag: true },
    { stage: 'event71-child-tag', draw: 19, inheritedTag: false },
  ];

  for (const { stage, draw, inheritedTag } of cases) {
    for (const invalidSample of invalidSamples) {
      const { game, source, partner } = event71Fixture();
      source.tags = inheritedTag ? [22] : [];
      partner.tags = [];
      const priorDisciples = game.disciples.length;
      const priorNextId = game.nextDiscipleId;
      const rngState = event71RandomWithInvalidValueAt(draw, invalidSample);

      const result = advanceNativeLeaveEvent(game, source, rngState.rng);

      assert.equal(result.status, 'unknown-rng', `${stage}: ${String(invalidSample)}`);
      assert.equal(result.randomStage, stage, `${stage}: ${String(invalidSample)}`);
      assert.equal(result.invalidSample, invalidSample, `${stage}: ${String(invalidSample)}`);
      assert.equal(rngState.draws, draw, `${stage}: stop at the invalid draw`);
      assert.equal(game.disciples.length, priorDisciples, `${stage}: no child is committed`);
      assert.equal(game.nextDiscipleId, priorNextId, `${stage}: no ID is consumed`);
      assert.equal(source.partner0, partner.id, `${stage}: source partner remains intact`);
      assert.equal(source.onevent, false, `${stage}: no decision prompt state is committed`);
      assert.deepEqual(source.apprenticeIds, [], `${stage}: no relationship is committed`);
      assert.deepEqual(game.pendingNativeBirths, [], `${stage}: no prompt is queued`);
      assert.equal(source.eventTime, 0, `${stage}: the expired timer remains expired`);
    }
  }
});

test('event 71 leaves expiry unresolved when its _partner0 input is missing', () => {
  const { game, source } = event71Fixture();
  source.nativeRelationshipsKnown = true;
  source.nativePartner0Known = false;
  source.partner0 = -1;
  const discipleCount = game.disciples.length;

  const resolution = advanceNativeLeaveEvent(game, source, sequence([0.1]));

  assert.equal(resolution.status, 'event71-eligibility-unknown-partner0');
  assert.deepEqual(game.pendingNativeBirths, []);
  assert.equal(game.disciples.length, discipleCount);
});

test('event 71 checks a known partner key before drawing sex or creating a person', () => {
  const { game, source } = event71Fixture();
  source.nativePartner0Known = true;
  source.partner0 = 99;
  game.disciples.splice(1, 1);
  let draws = 0;

  const resolution = advanceNativeLeaveEvent(game, source, () => {
    draws += 1;
    return 0.1;
  });

  assert.equal(resolution.status, 'expiry-partner-missing');
  assert.equal(resolution.partner0Id, 99);
  assert.equal(draws, 0, 'a missing partner key exits before the event-71 sex draw');
  assert.deepEqual(game.disciples.map(({ id }) => id), [source.id],
    'a missing partner key exits before root.creatperson is called');
  assert.deepEqual(game.pendingNativeBirths, []);
  assert.equal(source.partner0, 99);
  assert.equal(source.eventTime, 0);
});

test('advanceSeason dispatches an expired event-71 birth into the persistent decision queue', () => {
  const { game, source } = event71Fixture();
  game.nativeImportMetadata = {
    sourceBuild: '1.368',
    persons0OrderProvenance: {
      status: 'proven',
      build: '1.368/4',
      reason: 'dense-zero-based-live-person-ids-skip-load-repair',
      importedPersonIdsInOrder: game.disciples.map(({ id }) => id),
    },
    nativePostLoadCreatedPersonIds: [],
  };
  const result = advanceSeason(game, () => 0.99);

  assert.ok(result.nativeLeaveEventResolutions.some(({ status }) => status === 'event71-choice-pending'));
  assert.equal(game.pendingNativeBirths.length, 1);
  assert.deepEqual(game.nativeImportMetadata.nativePostLoadCreatedPersonIds, [game.pendingNativeBirths[0].childId],
    'the event-71 creator records its actual Dictionary insertion ID');
  const event = game.pendingNativeBirths[0];
  assert.equal(event.eventId, 71);
  assert.equal(event.sourceId, source.id);
  assert.equal(source.onevent, true);
  assert.equal(isValidGameSave(JSON.parse(JSON.stringify(game))), true);
});

test('ctoday completes event 12 before an event-71 person.addday callback consumes Unity RNG', () => {
  const { game, source, partner } = event71Fixture();
  source.nativeBookWriteProgress = NATIVE_BOOK_WRITE_XUNS - 1;
  source.nativeLevelL = 3;
  source.linggenId = 1;
  source.nativeLinggenFlags = [true, true, false, false, false, false, false, false];
  source.nativeBookIds = [];
  game.bookWriterId = source.id;
  partner.alive = false;
  partner.leave = true;

  const sawEvent12AtDraw = [];
  const result = advanceSeason(game, () => {
    sawEvent12AtDraw.push(game.nativeHistoryEvents.some(({ eventId }) => eventId === 12));
    return 0.99;
  });

  assert.equal(result.nativeBookWriting.status, 'completed');
  assert.ok(result.nativeLeaveEventResolutions.some(({ status }) => status === 'event71-choice-pending'));
  assert.ok(sawEvent12AtDraw.includes(false), 'book generation consumes RNG before the event-12 record is appended');
  assert.ok(sawEvent12AtDraw.includes(true), 'the later event-71 callback consumes RNG after event 12');
});

test('event 72 guest and departure outcomes both apply the shared child guest tail', () => {
  for (const sourceRoll of [0.1, 0.5]) {
    const { game, source } = event71Fixture();
    const resolution = advanceNativeLeaveEvent(game, source, sequence([0.1]));
    const child = game.disciples.find(({ id }) => id === resolution.childId);
    const priorSectHistoryCount = game.nativeHistoryEvents.length;
    const randomValues = sourceRoll < 0.2
      ? [sourceRoll, 0.5, 0.5, 0.5, 0.5]
      : [sourceRoll, 0.5, 0.5];
    const draws = [];
    const rng = () => {
      const value = randomValues[draws.length];
      draws.push(value);
      return value;
    };
    withExplicitTestRangeInt(rng);

    const declined = resolveNativeBirthChoice(game, 'decline', rng);
    const sourceBecameGuest = sourceRoll < 0.2;
    assert.equal(declined.status, sourceBecameGuest
      ? 'declined-source-became-guest'
      : 'declined-source-departed');
    assert.equal(declined.eventId, 72);
    assert.equal(source.alive, sourceBecameGuest);
    assert.equal(source.leave, true);
    assert.equal(source.onevent, !sourceBecameGuest,
      'only the source guest branch writes onevent=false');
    assert.equal(sourceBecameGuest ? declined.guestEvent.status : declined.guestEvent, sourceBecameGuest
      ? 'scheduled-no-event'
      : null);
    assert.equal(child.onevent, false);
    assert.equal(child.alive, true);
    assert.equal(child.guest, true);
    assert.equal(child.fami, 7);
    assert.ok(child.tags.includes(15));
    assert.equal(child.nativeOnChange, true);
    assert.equal(declined.childGuestEvent.status, 'scheduled-no-event');
    assert.equal(draws.length, randomValues.length,
      'the source guestevent draws precede the child guestevent draws');
    assert.equal(game.nativeHistoryEvents.length, priorSectHistoryCount + 2);
    assert.deepEqual(game.nativeHistoryEvents.slice(-2).map(({ payload }) => payload), [
      [72, source.id, child.id],
      [72, source.id, child.id],
    ]);
    assert.deepEqual(game.pendingNativeBirths, []);
    assert.equal(isValidGameSave(JSON.parse(JSON.stringify(game))), true);
  }
});
