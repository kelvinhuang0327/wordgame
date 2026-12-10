import test from 'node:test';
import assert from 'node:assert/strict';
import {
  advanceNativeEvent113Proposal,
  createGame,
  isValidGameSave,
} from '../src/game.mjs';

function setup() {
  const game = createGame('event113 測試');
  const [source, candidate, friend1, friend2] = game.disciples;
  Object.assign(source, {
    age: 25,
    onevent: false,
    leave: false,
    nativeFlags: [1],
    nativePartnerKnown: true,
    partnerId: null,
    nativePetId: candidate.id,
    nativePetIdKnown: true,
    friends: [candidate.id, friend1.id, friend2.id],
    refriends: [],
    tags: [],
  });
  candidate.age = 14;
  for (const friend of [candidate, friend1, friend2]) {
    friend.refriends = [source.id];
  }
  game.pendingNativeRelationshipProposals = [];
  return { game, source, candidate, friend1, friend2 };
}

function sequence(...values) {
  let draws = 0;
  const rng = () => {
    const value = values[Math.min(draws, values.length - 1)];
    draws += 1;
    return value;
  };
  rng.draws = () => draws;
  return rng;
}

test('event113 schedules the mapped pet proposal and matches blankfriends list-removal traversal', () => {
  const { game, source, candidate, friend1, friend2 } = setup();
  const rng = sequence(0, 0);

  const result = advanceNativeEvent113Proposal(game, source, rng);

  assert.equal(result.status, 'scheduled');
  assert.deepEqual(result.payload, [113, source.id, candidate.id]);
  assert.equal(source.onevent, true);
  assert.deepEqual(source.friends, [friend1.id], 'blankfriends increments after removing and skips the shifted entry');
  assert.deepEqual(candidate.refriends, []);
  assert.deepEqual(friend1.refriends, [source.id]);
  assert.deepEqual(friend2.refriends, []);
  assert.equal(result.friendsRemoved, 2);
  assert.equal(result.preselectorThreshold, 1 / 36000);
  assert.equal(result.randomDraws, 2);
  assert.equal(rng.draws(), 2);
  assert.deepEqual(game.pendingNativeRelationshipProposals, [
    { eventId: 113, sourceId: source.id, candidateId: candidate.id, nativePromptOrder: 1 },
  ]);
  assert.equal(isValidGameSave(game), true);
});

test('event113 blankfriends removes one duplicate at a time and follows the shifted index', () => {
  const { game, source, friend1, friend2 } = setup();
  source.friends = [friend1.id, friend1.id, friend2.id];
  friend1.refriends = [source.id, source.id];
  friend2.refriends = [source.id];
  const rng = sequence(0, 0);

  const result = advanceNativeEvent113Proposal(game, source, rng);

  assert.equal(result.status, 'scheduled');
  assert.equal(result.friendsRemoved, 2, 'the native loop processes the first and third original entries');
  assert.deepEqual(source.friends, [friend1.id], 'one shifted duplicate remains after List.Remove');
  assert.deepEqual(friend1.refriends, [source.id], 'defriends removes only one reciprocal occurrence');
  assert.deepEqual(friend2.refriends, [], 'the next original friend is visited after the index increments');
  assert.equal(rng.draws(), 2, 'blankfriends itself consumes no additional random draws');
  assert.equal(isValidGameSave(game), true);
});

test('event113 rarity threshold is strict after its preceding preselector draw', () => {
  const { game, source } = setup();
  const rng = sequence(0, 1 / 36000);

  const result = advanceNativeEvent113Proposal(game, source, rng);

  assert.equal(result.status, 'event113-rarity-gate-miss');
  assert.equal(result.randomDraws, 2);
  assert.equal(rng.draws(), 2);
  assert.equal(source.onevent, false);
});

test('event113 tag 4 raises only the preselector threshold to 1/3600', () => {
  const { game, source } = setup();
  source.tags = [4];
  const rng = sequence(1 / 36000, 1 / 36000);

  const result = advanceNativeEvent113Proposal(game, source, rng);

  assert.equal(result.status, 'event113-rarity-gate-miss');
  assert.equal(result.preselectorThreshold, 1 / 3600);
  assert.equal(result.randomDraws, 2);
  assert.equal(rng.draws(), 2);
});

test('event113 preselector age branch skips the rarity draw for an unflagged pet age 15+', () => {
  const { game, source, candidate } = setup();
  source.nativeFlags = [];
  candidate.age = 15;
  const rng = sequence(0, 0);

  const result = advanceNativeEvent113Proposal(game, source, rng);

  assert.equal(result.status, 'applied-event112-pet-transformation');
  assert.equal(result.randomDraws, 1);
  assert.equal(rng.draws(), 1);
  assert.equal(source.onevent, false);
  assert.deepEqual(source.nativeFlags, [1]);
  assert.deepEqual(source.nativeHistoryEvents.at(-1).payload, [112, source.id, candidate.id]);
  assert.ok(Number.isSafeInteger(source.nativeHistoryEvents.at(-1).nativeHistorySequence),
    'the mapped personal writer receives a save-export ordering token');
  assert.deepEqual(game.nativeHistoryEvents.at(-1).payload, [112, source.id, candidate.id]);
  assert.deepEqual(game.pendingNativeRelationshipProposals, []);
  assert.equal(isValidGameSave(game), true);
});

test('event113 preselector bypasses the pet-age lookup when flags contain 1', () => {
  const { game, source, candidate } = setup();
  candidate.age = 15;
  const rng = sequence(0, 0);

  const result = advanceNativeEvent113Proposal(game, source, rng);

  assert.equal(result.status, 'scheduled');
  assert.equal(result.randomDraws, 2);
  assert.equal(rng.draws(), 2);
  assert.equal(source.onevent, true);
});

test('event113 with pet sentinel applies producer effects but skips the missing-key prompt', () => {
  const { game, source, candidate, friend1, friend2 } = setup();
  source.nativePetId = -1;
  const rng = sequence(0, 0);

  const result = advanceNativeEvent113Proposal(game, source, rng);

  assert.equal(result.status, 'scheduled-prompt-skipped-missing-pet');
  assert.deepEqual(result.payload, [113, source.id, -1]);
  assert.equal(result.promptDisposition, 'native-dispatch-removes-event-when-pet-id-is-absent');
  assert.equal(result.randomDraws, 2);
  assert.equal(result.friendsRemoved, 2);
  assert.equal(source.onevent, true);
  assert.deepEqual(source.friends, [friend1.id]);
  assert.deepEqual(candidate.refriends, []);
  assert.deepEqual(friend2.refriends, []);
  assert.deepEqual(game.pendingNativeRelationshipProposals, []);
  assert.equal(rng.draws(), 2);
  assert.equal(isValidGameSave(game), true);
});

test('event113 fails closed when the saved flags or pet reference is unknown', () => {
  const { game, source } = setup();
  source.nativeFlags = undefined;
  const missingFlags = advanceNativeEvent113Proposal(game, source, sequence(0));
  assert.equal(missingFlags.status, 'unknown-event113-preselector-flags');
  assert.equal(missingFlags.randomDraws, 1);

  source.nativeFlags = [1];
  source.nativePetIdKnown = false;
  const missingPet = advanceNativeEvent113Proposal(game, source, sequence(0));
  assert.equal(missingPet.status, 'unknown-event113-preselector-pet-reference');
  assert.equal(missingPet.randomDraws, 1);
  assert.deepEqual(game.pendingNativeRelationshipProposals, []);
});
