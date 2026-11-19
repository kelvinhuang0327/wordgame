import test from 'node:test';
import assert from 'node:assert/strict';
import {
  createGame,
  createNativeAddayPartnerChild,
  isValidNativePersonHistoryRecord,
} from '../src/game.mjs';

function eligiblePartnerChildState() {
  const game = createGame('伴侶生後代測試');
  const source = game.disciples[0];
  const partner = game.disciples[1];
  Object.assign(source, {
    alive: true,
    guest: false,
    isPet: false,
    leave: false,
    fly: false,
    onevent: false,
    nativeLiveKnown: true,
    nativeOneventKnown: true,
    nativeIsPetKnown: true,
    nativeGuestKnown: true,
    nativeFlyKnown: true,
    nativeLeaveKnown: true,
    nativeLevelL: 1,
    linggenId: 4,
    sexCode: 3,
    nativeRelationshipsKnown: true,
    nativePartnerKnown: true,
    partnerId: partner.id,
    apprenticeIds: [],
    childrenIds: [],
    friends: [partner.id],
    tags: [],
  });
  Object.assign(partner, {
    alive: true,
    isPet: false,
    guest: false,
    leave: false,
    fly: false,
    onevent: false,
    nativeLiveKnown: true,
    nativeOneventKnown: true,
    nativeIsPetKnown: true,
    nativeGuestKnown: true,
    nativeFlyKnown: true,
    nativeLeaveKnown: true,
    nativeLevelL: 2,
    linggenId: 3,
    sexCode: 4,
    nativeRelationshipsKnown: true,
    nativePartnerKnown: true,
    partnerId: source.id,
    apprenticeIds: [],
    childrenIds: [],
    friends: [source.id],
    tags: [],
  });
  const faceFor = (id, sex, slot3) => {
    const face = Array(22).fill(0);
    face[0] = id;
    face[1] = sex;
    face[3] = slot3;
    return face;
  };
  const faces = new Map([
    [source.id, faceFor(source.id, 3, 5)],
    [partner.id, faceFor(partner.id, 4, 7)],
  ]);
  source.nativeAppearance = faces.get(source.id);
  partner.nativeAppearance = faces.get(partner.id);
  return { game, source, partner, faces };
}

function sequence(values, fallback = 0) {
  let index = 0;
  const rng = () => values[index++] ?? fallback;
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

function partnerChildSequence(rollsByIndex = {}, fallback = 0.75) {
  let index = 0;
  const rng = () => {
    index += 1;
    if (Object.hasOwn(rollsByIndex, index)) return rollsByIndex[index];
    if (index === 1) return 0.5; // avoid the preceding 1/7200 alternate route
    if (index === 2) return 0; // pass the level-scaled partner-child chance
    return fallback;
  };
  rng.rangeInt = (minInclusive, maxExclusive) => {
    if (minInclusive === maxExclusive) return minInclusive;
    const sample = rng();
    return minInclusive + Math.floor(Math.min(sample, 1 - Number.EPSILON)
      * (maxExclusive - minInclusive));
  };
  return rng;
}

test('person.addday partner-child branch gates and links a partial newborn to both parents and its master', () => {
  const { game, source, partner, faces } = eligiblePartnerChildState();
  const result = createNativeAddayPartnerChild(game, source, faces, sequence([0.5, 0]));

  assert.equal(result.status, 'created-partial-native-partner-child');
  assert.equal(result.callSite, '0x00B15F08');
  assert.equal(result.beanfaceCallSite, '0x00B15F30');
  assert.equal(result.creatorLevel, 2, 'non-pet children use max(0, min(parent linggen) - 1)');
  assert.equal(result.apprenticeLimit, 1);
  assert.equal(result.person.age, 0);
  assert.equal(result.person.fami, -1);
  assert.equal(result.person.nativeLevelL, 0);
  assert.equal(result.person.nativeLevelS, 0);
  assert.equal(result.person.alive, true, 'creatperson constructor leaves the newborn live');
  assert.equal(result.person.masterId, source.id);
  assert.equal(result.person.fatherId, source.id);
  assert.equal(result.person.motherId, partner.id);
  assert.equal(result.person.name, partner.name, 'non-pet children inherit the higher-level parent name');
  assert.ok(source.apprenticeIds.includes(result.person.id));
  assert.ok(source.childrenIds.includes(result.person.id));
  assert.ok(partner.childrenIds.includes(result.person.id));
  assert.equal(result.person.nativeAppearance[0], result.person.id);
  assert.equal(faces.get(result.person.id), result.person.nativeAppearance);
  assert.equal(result.person.nativeFaceSaveQueued, true);
  assert.ok(game.disciples.includes(result.person));

  const personalHistories = [
    source.nativeHistoryEvents.at(-1),
    partner.nativeHistoryEvents.at(-1),
    result.person.nativeHistoryEvents.at(-1),
  ];
  assert.deepEqual(personalHistories.map(({ payload }) => payload), [
    [88, partner.id, result.person.id],
    [88, source.id, result.person.id],
    [87],
  ]);
  assert.ok(personalHistories.every(isValidNativePersonHistoryRecord),
    'the two event-88 parent rows and compact event-87 child row must validate for local saves');
});

test('partner-child chance and child-count gates stop before creating records', () => {
  const { game, source, faces } = eligiblePartnerChildState();
  const initialPeopleCount = game.disciples.length;
  source.nativeJob = 0;
  const precedingSideRoute = createNativeAddayPartnerChild(game, source, faces, () => 0);
  assert.equal(precedingSideRoute.status, 'preceding-one-in-7200-alternate-route');
  assert.equal(precedingSideRoute.randomDraws, 1);
  source.nativeJob = 1;

  const thresholdMiss = createNativeAddayPartnerChild(
    game, source, faces, sequence([0.5, Math.fround(1 / 7200)]),
  );
  assert.equal(thresholdMiss.status, 'one-in-3600-times-level-plus-one-gate-miss');
  assert.equal(thresholdMiss.randomDraws, 2);
  assert.equal(game.disciples.length, initialPeopleCount);

  source.childrenIds = [10, 11, 12, 13, 14];
  const childCap = createNativeAddayPartnerChild(game, source, faces, sequence([0.5, 0]));
  assert.equal(childCap.status, 'source-child-count-gate-miss');
  assert.equal(childCap.childCount, 5);
  assert.equal(game.disciples.length, initialPeopleCount);
});

test('partner-child refuses source or partner child lists with unknown imported completeness', () => {
  for (const role of ['source', 'partner']) {
    const state = eligiblePartnerChildState();
    const parent = state[role];
    parent.nativeChildrenKnown = false;
    parent.nativeImportedRecord = { id: parent.id, apprentices: [] };
    const sourceBefore = structuredClone(state.source);
    const partnerBefore = structuredClone(state.partner);
    const initialPeopleCount = state.game.disciples.length;

    const result = createNativeAddayPartnerChild(
      state.game, state.source, state.faces, sequence([0.5, 0]),
    );

    assert.equal(result.status, 'unknown-native-adday-partner-child-inputs');
    assert.equal(result.reason, role === 'source' ? 'source-children-list' : 'partner-children-list');
    assert.equal(result.randomDraws, 2);
    assert.deepEqual(state.source, sourceBefore);
    assert.deepEqual(state.partner, partnerBefore);
    assert.equal(state.game.disciples.length, initialPeopleCount);
    assert.equal(state.faces.size, 2);
  }
});

test('partner-child rejects invalid raw Random.value at its preceding, chance, and creator-type gates', () => {
  const cases = [
    { stage: 'preceding-roll', drawIndex: 1, invalid: '0.5', expectedDraws: 1 },
    { stage: 'chance-roll', drawIndex: 2, invalid: null, expectedDraws: 2 },
    { stage: 'creator-type-roll', drawIndex: 3, invalid: true, expectedDraws: 3 },
  ];

  for (const { stage, drawIndex, invalid, expectedDraws } of cases) {
    const { game, source, partner, faces } = eligiblePartnerChildState();
    const sourceBefore = structuredClone(source);
    const partnerBefore = structuredClone(partner);
    const initialDiscipleCount = game.disciples.length;
    const result = createNativeAddayPartnerChild(
      game,
      source,
      faces,
      partnerChildSequence({ [drawIndex]: invalid }),
    );

    assert.equal(result.status, 'unknown-native-adday-partner-child-inputs', stage);
    assert.equal(result.reason, 'rng-result', stage);
    assert.equal(result.stage, stage);
    assert.equal(result.randomDraws, expectedDraws);
    assert.deepEqual(source, sourceBefore, `${stage} does not mutate the source`);
    assert.deepEqual(partner, partnerBefore, `${stage} does not mutate the partner`);
    assert.equal(game.disciples.length, initialDiscipleCount, `${stage} does not create a child`);
    assert.equal(faces.size, 2, `${stage} does not enqueue a child face`);
  }
});

test('partner-child forwards raw uint32 integer Range through its draw-count wrapper', () => {
  const { game, source, faces } = eligiblePartnerChildState();
  let valueDraws = 0;
  let rawDraws = 0;
  const rawOnly = () => {
    valueDraws += 1;
    return valueDraws === 1 ? 0.5 : valueDraws === 2 ? 0 : 0.5;
  };
  rawOnly.nextUint32 = () => {
    rawDraws += 1;
    return 0;
  };

  const result = createNativeAddayPartnerChild(game, source, faces, rawOnly);

  assert.equal(result.status, 'created-partial-native-partner-child');
  assert.ok(rawDraws > 0, 'appearance/name generation must use the supplied raw integer stream');
  assert.equal(result.randomDraws, valueDraws + rawDraws,
    'the wrapper counts both Random.value and raw integer Range draws');
});

test('pet partners bypass the source friend-list gate and can donate face slot three', () => {
  const { game, source, partner, faces } = eligiblePartnerChildState();
  partner.isPet = true;
  partner.alive = false;
  source.friends = [];

  const result = createNativeAddayPartnerChild(game, source, faces, sequence([0.5, 0]));

  assert.equal(result.status, 'created-partial-native-partner-child');
  assert.equal(result.petAppearanceRoll, 0);
  assert.equal(result.person.name, source.name);
  assert.equal(result.person.nativeAppearance[3], faces.get(partner.id)[3]);
  assert.equal(result.person.fatherId, source.id);
  assert.equal(result.person.motherId, partner.id);
});

test('partner-child rejects invalid pet-face and inherited-tag rolls before mutating parents', () => {
  const petBaselineState = eligiblePartnerChildState();
  petBaselineState.partner.isPet = true;
  const petBaseline = createNativeAddayPartnerChild(
    petBaselineState.game,
    petBaselineState.source,
    petBaselineState.faces,
    partnerChildSequence(),
  );
  assert.equal(petBaseline.status, 'created-partial-native-partner-child');
  assert.notEqual(petBaseline.petAppearanceRoll, null);

  const petState = eligiblePartnerChildState();
  petState.partner.isPet = true;
  const petSourceBefore = structuredClone(petState.source);
  const petPartnerBefore = structuredClone(petState.partner);
  const petInitialDiscipleCount = petState.game.disciples.length;
  const invalidPetRoll = createNativeAddayPartnerChild(
    petState.game,
    petState.source,
    petState.faces,
    partnerChildSequence({ [petBaseline.randomDraws]: '0.5' }),
  );
  assert.equal(invalidPetRoll.status, 'unknown-native-adday-partner-child-inputs');
  assert.equal(invalidPetRoll.reason, 'rng-result');
  assert.equal(invalidPetRoll.stage, 'pet-appearance-roll');
  assert.deepEqual(petState.source, petSourceBefore);
  assert.deepEqual(petState.partner, petPartnerBefore);
  assert.equal(petState.game.disciples.length, petInitialDiscipleCount);
  assert.equal(petState.faces.size, 2);

  const tagBaselineState = eligiblePartnerChildState();
  tagBaselineState.source.tags = [22];
  const tagBaseline = createNativeAddayPartnerChild(
    tagBaselineState.game,
    tagBaselineState.source,
    tagBaselineState.faces,
    partnerChildSequence(),
  );
  assert.equal(tagBaseline.status, 'created-partial-native-partner-child');
  assert.equal(tagBaseline.sourceTagRolls.length, 1);

  const tagState = eligiblePartnerChildState();
  tagState.source.tags = [22];
  const tagSourceBefore = structuredClone(tagState.source);
  const tagPartnerBefore = structuredClone(tagState.partner);
  const tagInitialDiscipleCount = tagState.game.disciples.length;
  const invalidTagRoll = createNativeAddayPartnerChild(
    tagState.game,
    tagState.source,
    tagState.faces,
    partnerChildSequence({ [tagBaseline.randomDraws]: '0.5' }),
  );
  assert.equal(invalidTagRoll.status, 'unknown-native-adday-partner-child-inputs');
  assert.equal(invalidTagRoll.reason, 'rng-result');
  assert.equal(invalidTagRoll.stage, 'source-tag-roll');
  assert.deepEqual(tagState.source, tagSourceBefore);
  assert.deepEqual(tagState.partner, tagPartnerBefore);
  assert.equal(tagState.game.disciples.length, tagInitialDiscipleCount);
  assert.equal(tagState.faces.size, 2);
});

test('partner-child ancestral tags inherit before source tag rolls and preserve native face-slot order', () => {
  const baselineState = eligiblePartnerChildState();
  const baseline = createNativeAddayPartnerChild(
    baselineState.game,
    baselineState.source,
    baselineState.faces,
    partnerChildSequence(),
  );
  assert.equal(baseline.status, 'created-partial-native-partner-child');

  for (const [tagId, faceValue] of [[22, 2], [23, 3]]) {
    const { game, source, partner, faces } = eligiblePartnerChildState();
    source.tags = [tagId];
    const tagRollIndex = baseline.randomDraws + 1;
    const result = createNativeAddayPartnerChild(
      game,
      source,
      faces,
      partnerChildSequence({ [tagRollIndex]: 0.25 }),
    );

    assert.equal(result.status, 'created-partial-native-partner-child');
    assert.deepEqual(result.sourceTagRolls.map(({ tagId: rolledTag }) => rolledTag), [tagId]);
    assert.equal(result.sourceTagRolls[0].tagRoll, 0.25);
    assert.equal(result.person.tags.includes(tagId), true);
    assert.equal(result.person.nativeAppearance[3], faceValue);

    // Inheriting the partner's tag is an addtag path and consumes no extra
    // roll; it also suppresses the same tag's source-side face rewrite.
    const inheritedState = eligiblePartnerChildState();
    inheritedState.partner.tags = [tagId];
    inheritedState.source.tags = [tagId];
    const inherited = createNativeAddayPartnerChild(
      inheritedState.game,
      inheritedState.source,
      inheritedState.faces,
      partnerChildSequence(),
    );
    assert.equal(inherited.status, 'created-partial-native-partner-child');
    assert.deepEqual(inherited.sourceTagRolls, []);
    assert.equal(inherited.randomDraws, baseline.randomDraws);
    assert.equal(inherited.person.tags.includes(tagId), true);
    assert.equal(inherited.person.nativeAppearance[3], baseline.person.nativeAppearance[3]);
  }

  const { game, source, faces } = eligiblePartnerChildState();
  source.tags = [22, 23];
  const firstRollIndex = baseline.randomDraws + 1;
  const result = createNativeAddayPartnerChild(
    game,
    source,
    faces,
    partnerChildSequence({ [firstRollIndex]: 0.25, [firstRollIndex + 1]: 0.25 }),
  );
  assert.deepEqual(result.sourceTagRolls.map(({ tagId }) => tagId), [22, 23]);
  assert.equal(result.person.tags.includes(22), true);
  assert.equal(result.person.tags.includes(23), true);
  assert.equal(result.person.nativeAppearance[3], 3, 'the later tag-23 edit wins slot 3');
});
