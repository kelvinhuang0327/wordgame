import test from 'node:test';
import assert from 'node:assert/strict';

import { createNativeAddayPet as nativeCreateNativeAddayPet } from '../src/game.mjs';
import { nativePersonHistoryDisplay } from '../src/native-history-display.mjs';
import { withExplicitTestIntegerRange } from './helpers/native-rng-fixtures.mjs';

function createNativeAddayPet(game, source, rng, reservedPeople) {
  return nativeCreateNativeAddayPet(
    game, source, rng === undefined ? undefined : withExplicitTestIntegerRange(rng), reservedPeople,
  );
}

function petRouteFixture({ tags = [], nativeFlags = [0], partnerIsPet = false } = {}) {
  const source = {
    id: 1,
    alive: true,
    isPet: false,
    guest: false,
    fly: false,
    leave: false,
    onevent: false,
    nativeLiveKnown: true,
    nativeOneventKnown: true,
    sexCode: 3,
    masterId: -1,
    nativeMasterKnown: true,
    friends: [],
    nativeFriendsKnown: true,
    partnerId: 2,
    nativePartnerKnown: true,
    nativePetId: -1,
    nativePetIdKnown: true,
    nativeFlags: [...nativeFlags],
    nativeOnChange: false,
    tags: [...tags],
    nativeHistoryEvents: [],
  };
  const partner = {
    id: 2,
    alive: true,
    isPet: partnerIsPet,
    guest: false,
    fly: false,
    leave: false,
    onevent: false,
    nativeLiveKnown: true,
    nativeOneventKnown: true,
    sexCode: 3,
    masterId: -1,
    nativeMasterKnown: true,
    friends: [],
    nativeFriendsKnown: true,
    nativePartnerKnown: true,
    partnerId: 1,
  };
  return {
    game: { disciples: [source, partner], seasonCount: 0, year: 1, month: 1, xun: 1 },
    source,
    partner,
  };
}

function noPartnerPetRouteFixture(options = {}) {
  const fixture = petRouteFixture(options);
  Object.assign(fixture.source, {
    partnerId: -1,
    feel: 0,
    nativeRelationshipsKnown: true,
    apprenticeIds: [],
    nativeJob: 0,
    nativeLevelL: 2,
    age: 20,
    enemy0: -1,
    nativeEnemyListKnown: true,
  });
  return fixture;
}

function configureKnownRarePartnerRelationships({ game, source, partner }) {
  Object.assign(source, {
    nativeRelationshipsKnown: true,
    friends: [3, 3],
    refriends: [partner.id, partner.id],
    enemies: [],
    childrenIds: [],
    fatherId: -1,
    motherId: -1,
    enemy0: -1,
    fami: 0,
  });
  Object.assign(partner, {
    nativeRelationshipsKnown: true,
    friends: [source.id, source.id],
    refriends: [],
    enemies: [],
    childrenIds: [],
    fatherId: -1,
    motherId: -1,
    enemy0: -1,
    fami: 0,
    partnerId: 77,
  });
  const oldFriend = {
    id: 3,
    alive: true,
    refriends: [source.id, source.id],
    nativeRelationshipsKnown: true,
    nativeOnChange: false,
  };
  game.disciples.push(oldFriend);
  return oldFriend;
}

test('native adday pet success consumes verified gates and applies pet/source effects', () => {
  const { game, source } = petRouteFixture();
  const values = [0.5, 0.5, 0.5, 0, 0, ...Array(18).fill(0.5), 0.25, 0, 1];
  let drawIndex = 0;
  const result = createNativeAddayPet(game, source, () => values[drawIndex++]);

  assert.equal(result.status, 'created');
  assert.equal(result.randomDraws, 26);
  assert.equal(drawIndex, 26);
  assert.equal(result.person.isPet, true);
  assert.equal(result.person.age, 0);
  assert.equal(result.person.masterId, source.id);
  assert.deepEqual(result.person.nativeWork, Array(8).fill(0), 'person..ctor gives the pet its zero-filled _work vector');
  assert.deepEqual(result.person.nativeLinggenWork, Array(8).fill(0), 'person..ctor gives the pet its zero-filled _lg_work vector');
  assert.equal(result.person.nativeAppearance[0], result.person.id);
  assert.equal(result.person.nativeAppearance[3], 2);
  assert.equal(result.person.nativeAppearance[10], 0);
  assert.equal(result.person.nativeAppearance[11], 80);
  assert.equal(result.person.nativeAppearance[12], 110);
  assert.equal(result.person.nativeAppearance[16], 15);
  assert.equal(result.person.nativeAppearance[17], 200);
  assert.equal(result.person.nativeAppearance[18], 133);
  assert.equal(result.person.tags.includes(22), true);
  assert.equal(source.tags.includes(20), true);
  assert.deepEqual(source.nativeFlags, []);
  assert.equal(source.nativePetId, result.person.id);
  assert.equal(source.nativeHistoryEvents.at(-1).eventId, 108);
  assert.deepEqual(source.nativeHistoryEvents.at(-1).payload, [108, source.id]);
  assert.deepEqual(source.nativeHistoryEvents.at(-1).nativeInputPayload, [1, 108, source.id]);
  assert.equal(game.disciples.length, 2, 'the caller commits newly created people after xun processing');
});

test('native adday pet rejects invalid raw Random.value before applying any pet-route effects', () => {
  const invalidProviders = [
    ...['0.5', null, true, Number.NaN, Number.POSITIVE_INFINITY, -0.01, 1.0000001]
      .map((sample) => () => sample),
    () => { throw new Error('random source unavailable'); },
  ];

  for (const rng of invalidProviders) {
    const { game, source, partner } = petRouteFixture();
    const sourceBefore = structuredClone(source);
    const partnerBefore = structuredClone(partner);
    let draws = 0;
    const countedRng = () => {
      draws += 1;
      return rng();
    };
    const result = createNativeAddayPet(game, source, countedRng);

    assert.equal(result.status, 'unknown-native-adday-pet-inputs');
    assert.equal(result.reason, 'rng-result');
    assert.equal(result.randomDraws, 1);
    assert.equal(draws, 1, 'the invalid first Random.value is consumed once');
    assert.deepEqual(source, sourceBefore, 'invalid input does not mutate the source pet gate state');
    assert.deepEqual(partner, partnerBefore, 'invalid input does not mutate the partner');
    assert.equal(game.disciples.length, 2, 'invalid input does not create or commit a pet');
  }
});

test('native adday pet gate miss preserves flag zero and continues toward the guest route', () => {
  const { game, source } = petRouteFixture();
  const values = [0.5, 0.5, 0.5, 0.9, 0.9];
  let drawIndex = 0;
  const result = createNativeAddayPet(game, source, () => values[drawIndex++]);

  assert.equal(result.status, 'pet-gate-miss');
  assert.equal(result.randomDraws, 5);
  assert.deepEqual(source.nativeFlags, [0]);
  assert.equal(source.nativePetId, -1);
  assert.equal(drawIndex, 5);
});

test('native adday first-gate alternate writes event 107 and marks early return', () => {
  const { game, source } = petRouteFixture({ nativeFlags: [] });
  const values = [0.5, 0.5, 0.5, 0];
  let drawIndex = 0;
  const result = createNativeAddayPet(game, source, () => values[drawIndex++]);

  assert.equal(result.status, 'event107-early-return');
  assert.equal(result.randomDraws, 4);
  assert.equal(source.nativeHistoryEvents.at(-1).eventId, 107);
  assert.deepEqual(source.nativeHistoryEvents.at(-1).payload, [107]);
  assert.deepEqual(source.nativeHistoryEvents.at(-1).nativeInputPayload, [1, 107]);
  assert.equal(drawIndex, 4);
});

test('native tag 4 selects the 1/36000 and 1/3600 pet gates', () => {
  const tagged = petRouteFixture({ tags: [4] });
  const taggedValues = [0.5, 0.5, 0.5, 0.00002, 0.0002, ...Array(18).fill(0.5), 0.75, 0, 1];
  let taggedDrawIndex = 0;
  const taggedResult = createNativeAddayPet(tagged.game, tagged.source, () => taggedValues[taggedDrawIndex++]);
  assert.equal(taggedResult.status, 'created');
  assert.equal(taggedResult.person.nativeAppearance[3], 3);

  const untagged = petRouteFixture();
  const untaggedValues = [0.5, 0.5, 0.5, 0.00002, 0.0002];
  let untaggedDrawIndex = 0;
  const untaggedResult = createNativeAddayPet(untagged.game, untagged.source, () => untaggedValues[untaggedDrawIndex++]);
  assert.equal(untaggedResult.status, 'pet-gate-miss');
  assert.equal(untaggedResult.randomDraws, 5);
  assert.equal(untaggedDrawIndex, 5);
});

test('native adday pet rare partner gate continues when a direct check fails', () => {
  const { game, source } = petRouteFixture();
  const values = [0.5, 0.5, 0, 0.9, 0.9];
  let drawIndex = 0;
  const result = createNativeAddayPet(game, source, () => values[drawIndex++]);

  assert.equal(result.status, 'pet-gate-miss');
  assert.equal(result.randomDraws, 5);
  assert.deepEqual(source.nativeFlags, [0]);
  assert.equal(source.nativeHistoryEvents.length, 0);
  assert.equal(drawIndex, 5);
});

test('native adday rare partner direct checks route failed live, friend and master predicates to pet gates', () => {
  const cases = [
    ['checklive0 false', ({ partner }) => { partner.alive = false; }],
    ['checklive0 onevent', ({ partner }) => { partner.onevent = true; }],
    ['source already has partner as friend', ({ source, partner }) => { source.friends.push(partner.id); }],
    ['source has no master', ({ source }) => { source.masterId = -1; }],
    ['partner has no master', ({ partner }) => { partner.masterId = -1; }],
  ];

  for (const [label, mutate] of cases) {
    const fixture = petRouteFixture();
    fixture.source.masterId = 10;
    fixture.partner.masterId = 11;
    mutate(fixture);
    const values = [0.5, 0.5, 0, 0.9, 0.9];
    let drawIndex = 0;
    const result = createNativeAddayPet(fixture.game, fixture.source, () => values[drawIndex++]);

    assert.equal(result.status, 'pet-gate-miss', label);
    assert.equal(result.randomDraws, 5, label);
    assert.equal(drawIndex, 5, label);
  }
});

test('native adday rare partner route stays unknown when required master inputs are absent', () => {
  const { game, source, partner } = petRouteFixture();
  source.masterId = 10;
  partner.masterId = 11;
  partner.nativeMasterKnown = false;
  const values = [0.5, 0.5, 0];
  let drawIndex = 0;
  const result = createNativeAddayPet(game, source, () => values[drawIndex++]);

  assert.equal(result.status, 'unknown-native-adday-pet-inputs');
  assert.equal(result.reason, 'rare-partner-master-inputs');
  assert.equal(result.randomDraws, 3);
  assert.equal(source.partnerId, partner.id);
  assert.equal(drawIndex, 3);
});

test('native adday rare partner breakup does not mutate relationships when breakup inputs are unknown', () => {
  const { game, source, partner } = petRouteFixture();
  source.masterId = 10;
  partner.masterId = 11;
  configureKnownRarePartnerRelationships({ game, source, partner });
  source.refriends = null;
  const sourceBefore = structuredClone(source);
  const partnerBefore = structuredClone(partner);
  const values = [0.5, 0.5, 0];
  let drawIndex = 0;
  const result = createNativeAddayPet(game, source, () => values[drawIndex++]);

  assert.equal(result.status, 'unknown-native-adday-pet-inputs');
  assert.equal(result.reason, 'rare-partner-relationship-inputs');
  assert.equal(result.randomDraws, 3);
  assert.equal(source.partnerId, sourceBefore.partnerId);
  assert.deepEqual(source.friends, sourceBefore.friends);
  assert.equal(partner.partnerId, partnerBefore.partnerId);
  assert.deepEqual(partner.friends, partnerBefore.friends);
  assert.equal(drawIndex, 3, 'the breakup roll is not consumed when relationship inputs are incomplete');
});

test('native adday stops before no-partner gates when event-121 inputs are unknown', () => {
  const { game, source } = petRouteFixture();
  source.partnerId = -1;
  const values = [0.5, 0.5, 0, 0.9, 0.9];
  let drawIndex = 0;
  const result = createNativeAddayPet(game, source, () => values[drawIndex++]);

  assert.equal(result.status, 'pet-route-not-reached');
  assert.equal(result.reason, 'no-partner-id');
  assert.equal(result.randomDraws, 0);
  assert.equal(drawIndex, 0);
});

test('native adday no-partner route reaches pet gates after mapped entry and shared rolls', () => {
  const { game, source } = noPartnerPetRouteFixture();
  const values = Array(6).fill(0.5).concat([0.9, 0.9]);
  let drawIndex = 0;
  const result = createNativeAddayPet(game, source, () => values[drawIndex++]);

  assert.equal(result.status, 'pet-gate-miss');
  assert.equal(result.partnerId, -1);
  assert.equal(result.randomDraws, 8);
  assert.equal(drawIndex, 8);
  assert.equal(source.nativeFlags.includes(0), true);
});

test('native adday no-partner route creates a pet after all eight known gates pass', () => {
  const { game, source } = noPartnerPetRouteFixture();
  const values = Array(6).fill(0.5).concat([0, 0], Array(18).fill(0.5), [0.25, 0, 1]);
  let drawIndex = 0;
  const result = createNativeAddayPet(game, source, () => values[drawIndex++]);

  assert.equal(result.status, 'created');
  assert.equal(result.partnerId, -1);
  assert.equal(result.randomDraws, 29);
  assert.equal(drawIndex, 29);
  assert.equal(result.person.masterId, source.id);
  assert.equal(source.nativePetId, result.person.id);
});

test('native adday no-partner first rare roll applies family-7 event 122 below 0.9', () => {
  const { game, source, partner } = noPartnerPetRouteFixture();
  source.name = '掌門';
  source.nativeOnStar = true;
  source.friends.push(2);
  source.enemy0 = 3;
  partner.fami = 7;
  partner.name = '魔修';
  partner.nativeOnStar = true;
  const values = [0, 0.5];
  let drawIndex = 0;
  const result = createNativeAddayPet(game, source, () => values[drawIndex++]);

  assert.equal(result.status, 'applied-event-122');
  assert.equal(result.eventId, 122);
  assert.equal(result.callSite, '0x00B18C54');
  assert.equal(result.familySevenFriendId, 2);
  assert.equal(source.feel, -5);
  assert.equal(result.randomDraws, 2);
  assert.equal(drawIndex, 2);
  assert.deepEqual(source.nativeHistoryEvents[0].payload, [122, source.id, partner.id]);
  assert.deepEqual(source.nativeHistoryEvents[0].nativeInputPayload, [1, 122, source.id, partner.id]);
  assert.deepEqual(game.nativeHistoryEvents[0].payload, [122, source.id, partner.id]);
  const display = nativePersonHistoryDisplay(source.nativeHistoryEvents[0], { people: game.disciples });
  assert.deepEqual(display?.segments, [
    '第1年 ', '掌門★', '對魔域的', '魔修', '心懷愛慕，奈何正邪有別，心中黯然，突破機率減少5%',
  ]);
});

test('native adday no-partner first rare roll applies family-7 event 123 at or above 0.9', () => {
  const { game, source, partner } = noPartnerPetRouteFixture();
  source.name = '掌門';
  source.nativeOnStar = true;
  source.feel = 12;
  source.friends.push(partner.id);
  source.enemy0 = 3;
  partner.fami = 7;
  partner.name = '魔修';
  partner.nativeOnStar = true;
  partner.nativeRelationshipsKnown = true;
  partner.refriends = [source.id, 9];
  const values = [0, 0.95];
  let drawIndex = 0;
  const result = createNativeAddayPet(game, source, () => values[drawIndex++]);

  assert.equal(result.status, 'applied-event-123');
  assert.equal(result.eventId, 123);
  assert.equal(result.callSite, '0x00B18DF0');
  assert.equal(source.feel, 42);
  assert.deepEqual(source.friends, []);
  assert.deepEqual(partner.refriends, [9]);
  assert.equal(source.nativeOnChange, true);
  assert.equal(partner.nativeOnChange, true);
  assert.deepEqual(source.nativeHistoryEvents[0].payload, [123, source.id, partner.id]);
  assert.deepEqual(game.nativeHistoryEvents[0].payload, [123, source.id, partner.id]);
  assert.equal(result.randomDraws, 2);
  assert.equal(drawIndex, 2);
  const display = nativePersonHistoryDisplay(source.nativeHistoryEvents[0], { people: game.disciples });
  assert.deepEqual(display?.segments, [
    '第1年 ', '掌門★', '本對魔域的', '魔修',
    '心懷愛慕，一日在山下見到魔修殘害無辜，殺盡這些魔修之後，當年拜入宗門時定要一生剷除妖邪的誓言仿若洪鐘大呂在耳邊響起，',
    '掌門★', '立時迷途知返，放下了這本不該存在的感情，胸中豁然，突破機率增加30%',
  ]);
});

test('native adday no-partner first rare scan continues when no friend has family 7', () => {
  const { game, source, partner } = noPartnerPetRouteFixture();
  source.friends.push(2);
  source.enemy0 = 3;
  partner.fami = 0;
  const values = [0, 0.5, 0.5, 0.5, 0.5, 0.5, 0.9, 0.9];
  let drawIndex = 0;
  const result = createNativeAddayPet(game, source, () => values[drawIndex++]);

  assert.equal(result.status, 'pet-gate-miss');
  assert.equal(result.randomDraws, 8);
  assert.equal(drawIndex, 8);
});

test('native adday no-partner tag 13 stops after the D9-selected threshold draw', () => {
  const { game, source, partner } = noPartnerPetRouteFixture({ tags: [13] });
  source.friends.push(partner.id);
  let drawIndex = 0;
  const result = createNativeAddayPet(game, source, () => [0.5, 0.5][drawIndex++]);

  assert.equal(result.status, 'pet-route-not-reached');
  assert.equal(result.noPartnerGate.reason, 'D9-threshold-unresolved');
  assert.equal(result.noPartnerGate.thresholdRegister, 'D9');
  assert.equal(result.randomDraws, 2);
  assert.equal(drawIndex, 2);
});

test('native adday no-partner second rare gate stops only when its side-route predicates match', () => {
  const { game, source } = noPartnerPetRouteFixture();
  source.friends.push(2);
  const values = [0.5, 0];
  let drawIndex = 0;
  const result = createNativeAddayPet(game, source, () => values[drawIndex++]);

  assert.equal(result.status, 'pet-route-not-reached');
  assert.equal(result.noPartnerGate.reason, 'second-gate-side-route');
  assert.equal(result.noPartnerGate.branch, '0x00B19110');
  assert.equal(result.randomDraws, 2);
  assert.equal(drawIndex, 2);
});

test('native adday no-partner tag 10 selects the larger divisor at the third gate', () => {
  const tagged = noPartnerPetRouteFixture({ tags: [10] });
  const taggedValues = [0.5, 0.5, 0.00001, 0.5, 0.5, 0.5, 0.9, 0.9];
  let taggedDrawIndex = 0;
  const taggedResult = createNativeAddayPet(tagged.game, tagged.source, () => taggedValues[taggedDrawIndex++]);
  assert.equal(taggedResult.status, 'pet-gate-miss');
  assert.equal(taggedResult.randomDraws, 8);

  const untagged = noPartnerPetRouteFixture();
  const untaggedValues = [0.5, 0.5, 0.00001, 0.5];
  let untaggedDrawIndex = 0;
  const untaggedResult = createNativeAddayPet(untagged.game, untagged.source, () => untaggedValues[untaggedDrawIndex++]);
  assert.equal(untaggedResult.status, 'pet-route-not-reached');
  assert.equal(untaggedResult.noPartnerGate.reason, 'third-gate-side-route');
  assert.equal(untaggedResult.randomDraws, 4);
});

test('native adday no-partner third rare gate records the modeled 0.7 side-route roll', () => {
  const { game, source } = noPartnerPetRouteFixture();
  const values = [0.5, 0.5, 0, 0.8];
  let drawIndex = 0;
  const result = createNativeAddayPet(game, source, () => values[drawIndex++]);

  assert.equal(result.status, 'pet-route-not-reached');
  assert.equal(result.noPartnerGate.reason, 'third-gate-side-route');
  assert.equal(result.noPartnerGate.branch, '0x00B188E4');
  assert.equal(result.randomDraws, 4);
  assert.equal(drawIndex, 4);
});

test('native adday no-partner shared first rare gate stops at its alternate route', () => {
  const { game, source } = noPartnerPetRouteFixture();
  const values = [0.5, 0.5, 0.5, 0];
  let drawIndex = 0;
  const result = createNativeAddayPet(game, source, () => values[drawIndex++]);

  assert.equal(result.status, 'pet-route-not-reached');
  assert.equal(result.noPartnerGate.reason, 'shared-first-gate-side-route');
  assert.equal(result.noPartnerGate.branch, '0x00B1DE94');
  assert.equal(result.randomDraws, 4);
  assert.equal(drawIndex, 4);
});

test('native adday no-partner shared second rare gate stops at its alternate route', () => {
  const { game, source } = noPartnerPetRouteFixture();
  const values = [0.5, 0.5, 0.5, 0.5, 0];
  let drawIndex = 0;
  const result = createNativeAddayPet(game, source, () => values[drawIndex++]);

  assert.equal(result.status, 'pet-route-not-reached');
  assert.equal(result.noPartnerGate.reason, 'shared-second-gate-side-route');
  assert.equal(result.noPartnerGate.branch, '0x00B1E838');
  assert.equal(result.randomDraws, 5);
  assert.equal(drawIndex, 5);
});

test('native adday rare partner breakthrough applies event 103 and early return', () => {
  const { game, source, partner } = petRouteFixture();
  source.masterId = 10;
  partner.masterId = 11;
  const oldFriend = configureKnownRarePartnerRelationships({ game, source, partner });
  const values = [0.5, 0.5, 0, 0.5];
  let drawIndex = 0;
  const result = createNativeAddayPet(game, source, () => values[drawIndex++]);

  assert.equal(result.status, 'event103-early-return');
  assert.deepEqual(result.payload, [103, source.id, partner.id]);
  assert.equal(result.randomDraws, 4);
  assert.equal(source.partnerId, -1);
  assert.equal(partner.partnerId, -1);
  assert.deepEqual(partner.friends, [source.id], 'defriends removes one duplicate only');
  assert.deepEqual(source.refriends, [partner.id], 'defriends removes one reciprocal duplicate only');
  assert.deepEqual(source.friends, [3, 3], 'event 103 does not run setfriends0');
  assert.deepEqual(oldFriend.refriends, [source.id, source.id], 'event 103 leaves the source first friend untouched');
  assert.equal(source.nativeOnChange, true);
  assert.equal(partner.nativeOnChange, true);
  assert.deepEqual(source.nativeHistoryEvents.map((event) => event.eventId), [103]);
  assert.deepEqual(partner.nativeHistoryEvents.map((event) => event.eventId), [103]);
  assert.deepEqual(game.nativeHistoryEvents.map((event) => event.eventId), [103]);
  assert.deepEqual(game.nativeHistoryEvents[0].payload, [103, source.id, partner.id]);
  assert.ok(partner.nativeHistoryEvents[0].nativeHistorySequence < source.nativeHistoryEvents[0].nativeHistorySequence);
  assert.equal(drawIndex, 4);
});

test('native adday event 103 does not require the event-104-only setfriends0 target', () => {
  const { game, source, partner } = petRouteFixture();
  source.masterId = 10;
  partner.masterId = 11;
  configureKnownRarePartnerRelationships({ game, source, partner });
  source.friends = [999];
  const values = [0.5, 0.5, 0, 0.5];
  let drawIndex = 0;
  const result = createNativeAddayPet(game, source, () => values[drawIndex++]);

  assert.equal(result.status, 'event103-early-return');
  assert.equal(source.partnerId, -1);
  assert.equal(partner.partnerId, -1);
  assert.deepEqual(source.friends, [999], 'event 103 does not inspect or rewrite the source friend head');
  assert.equal(result.randomDraws, 4);
  assert.equal(drawIndex, 4);
});

test('native adday rare partner breakthrough applies event 104 at the lower roll range', () => {
  const { game, source, partner } = petRouteFixture();
  source.masterId = 10;
  partner.masterId = 11;
  const oldFriend = configureKnownRarePartnerRelationships({ game, source, partner });
  const values = [0.5, 0.5, 0, 0.2];
  let drawIndex = 0;
  const result = createNativeAddayPet(game, source, () => values[drawIndex++]);

  assert.equal(result.status, 'event104-early-return');
  assert.deepEqual(result.payload, [104, source.id, partner.id]);
  assert.equal(result.randomDraws, 4);
  assert.equal(source.partnerId, -1);
  assert.equal(partner.partnerId, -1, 'departner clears the resolved partner regardless of its previous value');
  assert.deepEqual(partner.friends, [source.id], 'the common defriends call removes only one duplicate');
  assert.deepEqual(source.refriends, [partner.id], 'the common defriends call removes one reciprocal duplicate');
  assert.deepEqual(source.friends, [3, partner.id], 'event 104 runs setfriends0 and then adds the partner');
  assert.deepEqual(partner.refriends, [source.id], 'setfriends0 independently updates partner.refriends');
  assert.deepEqual(oldFriend.refriends, [source.id], 'setfriends0 defriends the source first friend once');
  assert.equal(oldFriend.nativeOnChange, true);
  assert.equal(source.nativeOnChange, true);
  assert.equal(partner.nativeOnChange, true);
  assert.deepEqual(source.nativeHistoryEvents.map((event) => event.eventId), [104]);
  assert.deepEqual(partner.nativeHistoryEvents.map((event) => event.eventId), [104]);
  assert.deepEqual(game.nativeHistoryEvents.map((event) => event.eventId), [104]);
  assert.deepEqual(game.nativeHistoryEvents[0].payload, [104, source.id, partner.id]);
  assert.ok(partner.nativeHistoryEvents[0].nativeHistorySequence < source.nativeHistoryEvents[0].nativeHistorySequence);
  assert.equal(drawIndex, 4);
});

test('native adday pet partner-is-pet branch directly reaches the shared pet gate', () => {
  const { game, source } = petRouteFixture({ partnerIsPet: true });
  const values = [0.5, 0.5, 0, 0, 0, ...Array(18).fill(0.5), 0.75, 0, 1];
  let drawIndex = 0;
  const result = createNativeAddayPet(game, source, () => values[drawIndex++]);

  assert.equal(result.status, 'created');
  assert.equal(result.randomDraws, 26);
  assert.equal(drawIndex, 26);
});
