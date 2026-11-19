import test from 'node:test';
import assert from 'node:assert/strict';
import { advanceSeason, createGame, isValidGameSave, migrateGameSave } from '../src/game.mjs';
import { withExplicitTestIntegerRange } from './helpers/native-rng-fixtures.mjs';

function event67Fixture({ sourceTags = [], candidateSex = 4, candidateLevel = 1 } = {}) {
  const state = createGame('event67 驗收');
  const [, candidate, ...others] = state.disciples;
  for (const person of state.disciples) {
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
      nativeLevelS: 0,
      tags: [],
      friends: [],
      refriends: [],
      enemies: [],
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
      partnerId: null,
      partner0: -1,
      masterId: -1,
      fatherId: -1,
      motherId: -1,
      enemy0: -1,
      childrenIds: [],
      apprenticeIds: [],
      nativeEnemyListKnown: true,
      nativeHistoryEvents: [],
    });
  }

  Object.assign(candidate, {
    name: '首位朋友',
    sexCode: candidateSex,
    nativeLevelL: candidateLevel,
    nativeJob: 20,
    nativeEquipmentSlotsKnown: Array(5).fill(true),
    equipmentIds: Array(5).fill(null),
  });
  state.equipment = [];

  const actor = structuredClone(others[0]);
  actor.id = state.nextDiscipleId;
  state.nextDiscipleId += 1;
  actor.name = '事件67客卿';
  Object.assign(actor, {
    age: 18,
    alive: true,
    fly: false,
    isPet: false,
    leave: false,
    onevent: false,
    guest: true,
    fami: 2,
    nativeFlags: [],
    sexCode: 3,
    nativeLevelL: 2,
    nativeLevelS: 0,
    nativeJob: 0,
    tags: sourceTags,
    friends: [candidate.id],
    refriends: [],
    enemies: [],
    nativeRelationshipsKnown: true,
    nativePartnerKnown: true,
    nativePartner0Known: true,
    partnerId: null,
    partner0: -1,
    masterId: -1,
    fatherId: -1,
    motherId: -1,
    enemy0: -1,
    childrenIds: [],
    apprenticeIds: [],
    nativeEnemyListKnown: true,
    eventNum: 67,
    eventTime: 1,
    nativeHistoryEvents: [],
  });
  state.disciples.push(actor);
  return { state, actor, candidate };
}

test('event 67 expiry departs the eligible first friend and records native state and histories', () => {
  const { state, actor, candidate } = event67Fixture();
  const result = advanceSeason(state, withExplicitTestIntegerRange(() => 0.99));
  const [expiry] = result.nativeGuestEvent67Resolutions;

  assert.ok(expiry, JSON.stringify(result.nativeGuestUnresolvedEventExpirations));
  assert.equal(expiry.status, 'applied');
  assert.equal(expiry.candidateResolution.status, 'candidate-departed');
  assert.equal(expiry.candidateResolution.candidateId, candidate.id);
  assert.equal(expiry.candidateResolution.normalizedJob, 2);
  assert.equal(candidate.alive, false);
  assert.equal(candidate.leave, true);
  assert.equal(candidate.partner0, actor.id);
  assert.equal(candidate.nativePartner0Known, true);
  assert.equal(candidate.nativeJob, 0, 'leaving clears a native manager job');
  assert.equal(candidate.job, 'cultivate');
  const personalEvent67 = candidate.nativeHistoryEvents.find(({ eventId }) => eventId === 67);
  const sectEvent67 = state.nativeHistoryEvents.find(({ eventId }) => eventId === 67);
  assert.deepEqual(personalEvent67?.payload, [67]);
  assert.ok(Number.isSafeInteger(personalEvent67?.nativeHistorySequence),
    'the native personal row needs an order token for archive export');
  assert.deepEqual(personalEvent67?.nativeInputPayload, [personalEvent67?.nativeYear, 67],
    'person.addhistory prefixes the captured native year to event 67');
  assert.deepEqual(sectEvent67?.payload, [67, candidate.id]);
  assert.ok(state.nativeHistoryEvents.findIndex(({ eventId }) => eventId === 67)
    < state.nativeHistoryEvents.findIndex(({ eventId }) => eventId === 74),
  'event-67 history precedes the leavec0 job-vacancy history');
  assert.equal(expiry.candidateResolution.leavec0.status, 'applied-known-leavec0');
  assert.deepEqual(expiry.guestEventFollowup, {
    status: 'scheduled-no-event',
    scheduled: false,
    fallbackRoll: Math.fround(0.99),
    selectorRoll: Math.fround(0.99),
    eventTime: 7131,
    eventNum: 0,
    remainingGuestEventUnknown: false,
  });
  assert.equal(actor.eventNum, 0);
  assert.equal(actor.eventTime, 7131);
  assert.equal(isValidGameSave(state), true);

  const reloaded = migrateGameSave(JSON.parse(JSON.stringify(state)));
  assert.equal(isValidGameSave(reloaded), true);
  assert.deepEqual(reloaded.disciples.find(({ id }) => id === candidate.id)
    .nativeHistoryEvents.find(({ eventId }) => eventId === 67).payload, [67]);

  const malformedPersonal = structuredClone(state);
  malformedPersonal.disciples.find(({ id }) => id === candidate.id)
    .nativeHistoryEvents.find(({ eventId }) => eventId === 67).payload.push(0);
  assert.equal(isValidGameSave(malformedPersonal), false,
    'personal event 67 accepts only its one-value native payload');

  const malformedSect = structuredClone(state);
  malformedSect.nativeHistoryEvents.find(({ eventId }) => eventId === 67).payload[1] = actor.id;
  assert.equal(isValidGameSave(malformedSect), false,
    'sect event 67 must point to the same person as its payload');
});

test('event 67 preserves relationship effects before invalid master RNG and leaves follow-up unresolved', () => {
  const { state, actor, candidate } = event67Fixture();
  const [partner, , master] = state.disciples;
  candidate.partnerId = partner.id;
  candidate.masterId = master.id;
  master.apprenticeIds = [candidate.id];
  let draws = 0;

  const result = advanceSeason(state, () => {
    draws += 1;
    return draws === 32 ? null : 0.99;
  });
  const [expiry] = result.nativeGuestEvent67Resolutions;

  assert.equal(draws, 32, 'the invalid value reaches the leavec master-probability draw');
  assert.equal(candidate.alive, false, 'event-67 departure state written before leavec remains applied');
  assert.equal(partner.feel, -10, 'the relation visited before the invalid master draw remains applied');
  assert.equal(master.feel, 0, 'null is not coerced into a low sample that applies the master penalty');
  assert.deepEqual(state.nativeHistoryEvents.filter(({ eventId }) => eventId === 68).map(({ payload }) => payload), [
    [68, candidate.id, 3, partner.id],
  ]);
  assert.equal(expiry.status, 'effects-applied-schedule-unknown');
  assert.equal(expiry.candidateResolution.relationshipEffects.status, 'unknown-rng');
  assert.equal(expiry.candidateResolution.relationshipEffects.randomStage, 'master-relationship');
  assert.deepEqual(expiry.candidateResolution.relationshipEffects.unresolvedRelationshipIds, [master.id]);
  assert.ok(expiry.candidateResolution.unresolvedEffects.includes('leavec-master-relationship-rng-unknown'));
  assert.equal(expiry.guestEventFollowup.status, 'not-scheduled-rng-order-unknown');
  assert.equal(isValidGameSave(state), true);
});

test('event 67 preserves leavec effects before unknown checklive and stops follow-up RNG', () => {
  const { state, candidate } = event67Fixture();
  const [knownChild, , laterApprentice] = state.disciples;
  const unknownChild = structuredClone(laterApprentice);
  unknownChild.id = state.nextDiscipleId++;
  unknownChild.name = '未知生死欄位的子女';
  state.disciples.push(unknownChild);
  knownChild.fatherId = candidate.id;
  candidate.childrenIds = [knownChild.id, unknownChild.id];
  candidate.apprenticeIds = [laterApprentice.id];
  unknownChild.nativeFlyKnown = false;

  const result = advanceSeason(state, () => 0.99);
  const [expiry] = result.nativeGuestEvent67Resolutions;
  assert.ok(expiry, JSON.stringify(result));
  const relationshipEffects = expiry.candidateResolution.relationshipEffects;

  assert.equal(knownChild.feel, -10, 'the known child relation before the unknown child is preserved');
  assert.equal(laterApprentice.feel, 0, 'leavec stops before later apprentice relations');
  assert.equal(relationshipEffects.status, 'unknown-checklive');
  assert.deepEqual(relationshipEffects.unresolvedEligibility, {
    personId: unknownChild.id,
    field: 'fly',
  });
  assert.equal(expiry.status, 'effects-applied-schedule-unknown');
  assert.equal(expiry.guestEventFollowup.status, 'not-scheduled-rng-order-unknown');
  assert.ok(expiry.candidateResolution.unresolvedEffects.includes('leavec-or-leaveevent-rng-order-unknown'));
  assert.equal(isValidGameSave(state), true);
});

test('event 67 expiry stops at the native no-candidate result after clearfriends', () => {
  const { state, actor, candidate } = event67Fixture({ candidateSex: 3 });
  const result = advanceSeason(state, withExplicitTestIntegerRange(() => 0.99));

  assert.deepEqual(actor.friends, [], 'clearfriends removes a same-sex friend before event selection');
  assert.equal(candidate.alive, true);
  assert.equal(candidate.leave, false);
  assert.ok(result.nativeGuestKnownNoopEventExpirations.some((expiry) => (
    expiry.eventNum === 67 && expiry.candidateResolution.status === 'no-friend-after-clearfriends'
  )));
  assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 67), false);
  assert.equal(isValidGameSave(state), true);
});

test('event 67 follow-up keeps an unknown flag-30 par0 check unresolved', () => {
  const { state, actor } = event67Fixture({ candidateSex: 3 });
  actor.nativeFlags = [30];
  actor.par0 = 999;
  actor.nativePar0Known = false;
  actor.nativeRelationshipsKnown = false;

  const result = advanceSeason(state, withExplicitTestIntegerRange(() => 0.99));
  const [expiry] = result.nativeGuestEvent67Resolutions;

  assert.equal(expiry.status, 'effects-applied-schedule-unknown');
  assert.equal(expiry.guestEventFollowup.status, 'unknown-par0');
  assert.equal(actor.eventNum, 67, 'an unresolved checklive gate does not invent a selector result');
  assert.equal(actor.eventTime, 0);
  assert.equal(isValidGameSave(state), true);
});

test('event 67 does not treat a missing par0 target as dead without complete roster evidence', () => {
  const { state, actor } = event67Fixture({ candidateSex: 3 });
  state.nativeImportMetadata = {
    sourceBuild: '1.368',
    persons0OrderProvenance: { build: '1.368/4', status: 'unknown' },
  };
  actor.nativeFlags = [30];
  actor.par0 = 0x7ffffffe;
  actor.nativePar0Known = true;

  const result = advanceSeason(state, withExplicitTestIntegerRange(() => 0.99));
  const [expiry] = result.nativeGuestEvent67Resolutions;

  assert.equal(expiry.status, 'effects-applied-schedule-unknown');
  assert.equal(expiry.guestEventFollowup.status, 'unknown-par0-target');
  assert.equal(actor.eventNum, 67, 'an incomplete dictionary projection cannot prove a missing par0 is absent');
  assert.equal(isValidGameSave(state), true);
});

test('event 67 treats a known par0 sentinel as checklive false and proceeds to the selector', () => {
  const { state, actor } = event67Fixture({ candidateSex: 3 });
  actor.nativeFlags = [30];
  actor.par0 = -1;
  actor.nativePar0Known = true;

  const result = advanceSeason(state, withExplicitTestIntegerRange(() => 0.99));
  const [expiry] = result.nativeGuestKnownNoopEventExpirations;

  assert.equal(expiry.eventNum, 67);
  assert.equal(expiry.guestEventFollowup.status, 'scheduled-no-event');
  assert.equal(actor.eventNum, 0);
  assert.equal(isValidGameSave(state), true);
});

test('event 67 expiry fails closed without mutating when the first friend record is missing', () => {
  const { state, actor } = event67Fixture();
  actor.friends = [0x7ffffffe];
  const result = advanceSeason(state, () => 0.99);

  assert.deepEqual(actor.friends, [0x7ffffffe]);
  assert.ok(result.nativeGuestUnresolvedEventExpirations.some((expiry) => (
    expiry.eventNum === 67
      && expiry.status === 'expiry-effect-unresolved'
      && expiry.reason === 'event67-clearfriends-inputs-unknown'
  )));
  assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 67), false);
  assert.equal(isValidGameSave(state), true);
});

test('event 67 keeps a first friend with unknown checklive provenance unresolved', () => {
  const { state, actor, candidate } = event67Fixture();
  const unresolvedFriend = structuredClone(candidate);
  unresolvedFriend.id = state.nextDiscipleId++;
  unresolvedFriend.name = '首位朋友的生死欄位未知';
  unresolvedFriend.nativeFlyKnown = false;
  state.disciples.push(unresolvedFriend);
  actor.friends = [unresolvedFriend.id];

  const result = advanceSeason(state, withExplicitTestIntegerRange(() => 0.99));
  const expiry = result.nativeGuestUnresolvedEventExpirations.find(({ eventNum }) => eventNum === 67);

  assert.equal(expiry?.reason, 'event67-first-friend-checklive-unknown');
  assert.equal(expiry?.candidateId, unresolvedFriend.id);
  assert.equal(expiry?.unknownField, 'fly');
  assert.equal(unresolvedFriend.alive, true, 'unknown fly provenance does not invent a departure');
  assert.equal(unresolvedFriend.leave, false);
  assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 67), false);
  assert.equal(expiry?.guestEventFollowup, undefined, 'the unknown gate stops before follow-up scheduling');
  assert.equal(isValidGameSave(state), true);
});

test('event 67 preserves clearfriends removals before a later missing friend key', () => {
  const { state, actor, candidate } = event67Fixture({ candidateSex: 3 });
  actor.friends = [candidate.id, 0x7ffffffe];

  const result = advanceSeason(state, () => 0.99);

  assert.deepEqual(actor.friends, [0x7ffffffe],
    'clearfriends removes the known same-sex entry before resolving the later ID');
  assert.ok(result.nativeGuestUnresolvedEventExpirations.some((expiry) => (
    expiry.eventNum === 67
      && expiry.status === 'expiry-effect-unresolved'
      && expiry.reason === 'event67-clearfriends-inputs-unknown'
      && expiry.relationshipCleanup.status === 'partial-known-prefix'
      && expiry.relationshipCleanup.friendsRemoved === 1
      && expiry.missingPersonId === 0x7ffffffe
  )));
  assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 67), false);
  assert.equal(isValidGameSave(state), true);
});
