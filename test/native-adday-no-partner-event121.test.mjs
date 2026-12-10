import test from 'node:test';
import assert from 'node:assert/strict';

import { advanceSeason, createGame, createNativeAddayPet } from '../src/game.mjs';
import { nativePersonHistoryDisplay } from '../src/native-history-display.mjs';

function noPartnerEventFixture({ trigger = true, sexCode = 1 } = {}) {
  const source = {
    id: 1,
    name: '掌門',
    alive: true,
    isPet: false,
    guest: false,
    fly: false,
    leave: false,
    onevent: false,
    sexCode,
    partnerId: -1,
    nativePartnerKnown: true,
    nativeRelationshipsKnown: true,
    apprenticeIds: trigger ? [2] : [],
    friends: trigger ? [2] : [],
    feel: 50,
    nativeHistoryEvents: [],
  };
  const apprentice = {
    id: 2,
    name: '弟子',
    alive: true,
    isPet: false,
    guest: false,
    fly: false,
    leave: false,
    onevent: false,
  };
  return {
    game: {
      disciples: [source, apprentice],
      nativeHistoryEvents: [],
      year: 8,
      month: 1,
      xun: 1,
      seasonCount: 0,
      nativeYearCache: 8,
    },
    source,
    apprentice,
  };
}

function nativeFace(person, sexCode = person.sexCode) {
  return [person.id, sexCode, ...Array(20).fill(0)];
}

test('native no-partner event 121 applies its feel and history effects before any RNG draw', () => {
  const { game, source, apprentice } = noPartnerEventFixture();
  const result = createNativeAddayPet(game, source, () => {
    throw new Error('event 121 must return before drawing RNG');
  });

  assert.equal(result.status, 'applied-event-121');
  assert.equal(result.randomDraws, 0);
  assert.equal(source.sexCode, 1, 'the no-partner event is evaluated before the later pet-route sex gate');
  assert.equal(source.feel, 40);
  assert.equal(source.nativeOnChange, true);
  assert.deepEqual(source.nativeHistoryEvents[0].payload, [121, source.id, apprentice.id]);
  assert.deepEqual(source.nativeHistoryEvents[0].nativeInputPayload, [8, 121, source.id, apprentice.id]);
  assert.deepEqual(game.nativeHistoryEvents[0].payload, [121, source.id, apprentice.id]);
  assert.equal(game.nativeHistoryEvents[0].nativeYear, 8);

  const display = nativePersonHistoryDisplay(source.nativeHistoryEvents[0], {
    people: game.disciples,
  });
  assert.deepEqual(display?.segments, [
    '第8年 ',
    '掌門',
    '一廂情願的愛上了自己的弟子',
    '弟子',
    '，這般禁忌感情卻無法宣之於口，內心苦痛，突破機率-10%',
  ]);
});

test('event 121 accepts independently known apprentice and friend lists when other relations are unknown', () => {
  const { game, source, apprentice } = noPartnerEventFixture();
  source.nativeRelationshipsKnown = false;
  source.nativeApprenticesKnown = true;
  source.nativeFriendsKnown = true;

  const result = createNativeAddayPet(game, source, () => {
    throw new Error('event 121 returns before later random draws');
  });

  assert.equal(result.status, 'applied-event-121');
  assert.equal(result.randomDraws, 0);
  assert.equal(source.feel, 40);
  assert.deepEqual(source.nativeHistoryEvents[0].payload, [121, source.id, apprentice.id]);
});

test('no-partner route stops before the guest when the pet-gate flag input is unknown', () => {
  const game = createGame('未知分支', { initialTraits: [] });
  const source = game.disciples[0];
  source.partnerId = -1;
  source.nativePartnerKnown = true;
  source.nativeRelationshipsKnown = true;
  Object.assign(source, {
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
    nativeLevelL: 2,
    nativeJob: 1,
    linggenId: 0,
    sexCode: 3,
    tags: [],
    nativeTagsKnown: true,
    nativeFlags: undefined,
    partner0: -1,
    par0: -1,
    masterId: -1,
    fatherId: -1,
    motherId: -1,
    enemy0: -1,
    friends: [],
    refriends: [],
    enemies: [],
    childrenIds: [],
    apprenticeIds: [],
  });
  source.nativeAppearance = nativeFace(source, 3);
  for (const person of game.disciples) {
    if (person.id !== source.id && [3, 4].includes(person.sexCode)) {
      person.nativeAppearance = nativeFace(person);
    }
  }

  const result = advanceSeason(game, () => 0.99);

  assert.equal(result.nativeAddayPetUnknowns.some((entry) => (
    entry.personId === source.id && entry.status === 'unknown-native-adday-pet-inputs'
      && entry.reason === 'source-flags' && entry.randomDraws === 8
  )), true);
  assert.equal(result.nativeGuestCreations.some((entry) => entry.sourcePersonId === source.id), false);
});

test('advanceSeason applies event 121 and returns before the per-person adday remainder', () => {
  const state = createGame('事件121整合測試', { initialTraits: [] });
  const source = state.disciples[0];
  const apprentice = structuredClone(source);
  Object.assign(apprentice, {
    id: 2,
    name: '弟子',
    nativeHistoryEvents: [],
    friends: [],
    apprenticeIds: [],
  });
  state.disciples.push(apprentice);
  Object.assign(source, {
    nativeRelationshipsKnown: true,
    nativePartnerKnown: true,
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
    partnerId: -1,
    partner0: -1,
    feel: 50,
    apprenticeIds: [apprentice.id],
    friends: [apprentice.id],
    refriends: [],
    enemies: [],
    childrenIds: [],
    tags: [],
    nativeTagsKnown: true,
    nativeLevelL: 2,
    nativeJob: 1,
    linggenId: 0,
    sexCode: 3,
    par0: -1,
    masterId: -1,
    fatherId: -1,
    motherId: -1,
    enemy0: -1,
    exp: 17,
    nativeHistoryEvents: [],
  });
  source.nativeAppearance = nativeFace(source, 3);
  // Native friends are opposite-sex only: clearfriends prunes same-sex
  // entries before event 121, so the friend-apprentice must be sexCode 4.
  apprentice.sexCode = 4;
  apprentice.nativeAppearance = nativeFace(apprentice, 4);
  const expBefore = source.exp;

  const result = advanceSeason(state, () => 0.99);

  assert.equal(source.feel, 40);
  assert.ok(source.exp > expBefore,
    'cday experience applies before event 121 returns from the later adday callbacks');
  assert.equal(source.nativeHistoryEvents.some(({ eventId }) => eventId === 121), true);
  assert.equal(result.nativeAddayNoPartnerEvents.some(({ personId }) => personId === source.id), true);
  assert.equal(result.nativeGuestCreations.some(({ sourcePersonId }) => sourcePersonId === source.id), false);
});
