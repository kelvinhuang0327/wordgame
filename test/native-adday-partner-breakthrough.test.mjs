import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {
  advanceNativeAddayPartnerBreakthrough,
  advanceSeason,
  attemptBreakthrough,
  createGame,
  isValidGameSave,
} from '../src/game.mjs';
import { nativePersonHistoryDisplay, nativePersonName } from '../src/native-history-display.mjs';
import { withExplicitTestIntegerRange } from './helpers/native-rng-fixtures.mjs';

const nativeSecondLvupEvidence = JSON.parse(readFileSync(
  new URL('../research/evidence/native-person-adday-second-lvup-analysis.json', import.meta.url), 'utf8',
));

function preparePair() {
  const game = createGame('道侶證道測試');
  const [source, partner] = game.disciples;
  for (const person of [source, partner]) {
    Object.assign(person, {
      alive: true,
      guest: false,
      isPet: false,
      leave: false,
      onevent: false,
      nativeJob: 0,
      linggenId: 0,
      exp: 0,
      nativeLevelL: 0,
      nativeLevelS: 0,
      sexCode: 3,
      tags: [],
      nativeTagsKnown: true,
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
      par0: -1,
      partner0: -1,
      partnerId: null,
      masterId: -1,
      fatherId: -1,
      motherId: -1,
      enemy0: -1,
      childrenIds: [],
      friends: [],
      refriends: [],
      enemies: [],
      apprenticeIds: [],
      nativeLegacyId: -1,
    });
  }
  Object.assign(source, {
    sexCode: 4,
    age: 41,
    nativeLvupsrate: 46.25,
    nativeImportedRecord: { id: source.id, _lvupsrate: 46.25, tags: [], apprentices: [] },
    partner0: partner.id,
    partnerId: partner.id,
  });
  Object.assign(partner, {
    partner0: source.id,
    partnerId: source.id,
  });
  return { game, source, partner };
}

function sequence(values) {
  let index = 0;
  const rng = () => values[index++] ?? 0.99;
  rng.drawCount = () => index;
  return rng;
}

test('event 91/92 partner lookup uses partnerId and leaves partner0 independent', () => {
  assert.equal(nativeSecondLvupEvidence.special_branch.history_payloads.partner_field_offset,
    'person.partner at +0xA4');
  const { game, source, partner } = preparePair();
  source.partner0 = -1;
  const partnerIdRoll = sequence([Number.NaN]);
  const resolvedByPartnerId = advanceNativeAddayPartnerBreakthrough(game, source, partnerIdRoll);
  assert.equal(resolvedByPartnerId.reason, 'event-91-random-value');
  assert.equal(resolvedByPartnerId.partnerId, partner.id);
  assert.equal(partnerIdRoll.drawCount(), 1, 'the valid partnerId reaches the native event roll despite partner0=-1');
  assert.deepEqual(source.tags, [18]);

  const noPartner = preparePair();
  noPartner.source.partnerId = null;
  noPartner.source.partner0 = noPartner.partner.id;
  const noPartnerRoll = sequence([0]);
  const rejectedByPartnerId = advanceNativeAddayPartnerBreakthrough(noPartner.game, noPartner.source, noPartnerRoll);
  assert.equal(rejectedByPartnerId.status, 'source-has-no-partner');
  assert.equal(noPartnerRoll.drawCount(), 0, 'partner0 alone does not make this native person.partner gate pass');
  assert.deepEqual(noPartner.source.tags, []);
});

test('event 91 tags by sex, forces lvup rate to 100, then follows the native partner-death path', () => {
  const { game, source, partner } = preparePair();
  source.exp = 0;
  const previousLayer = source.layer;
  const rng = withExplicitTestIntegerRange(sequence([0.29, 0, 0.99, 0.5]));

  const result = advanceNativeAddayPartnerBreakthrough(game, source, rng);

  assert.equal(result.status, 'applied');
  assert.equal(result.eventId, 91);
  assert.equal(result.tagId, 18);
  assert.equal(source.tags.includes(18), true);
  assert.equal(result.levelUp.success, true);
  assert.equal(result.levelUp.nativeLevelUpRate.value, 100);
  assert.equal(result.levelUp.nativeLevelUpRate.source, 'person.adday-forced-_lvupsrate-100');
  assert.equal(source.nativeLvupsrate, 100, 'event 91 keeps the exact native cache write on the person');
  assert.equal(source.nativeImportedRecord._lvupsrate, 46.25, 'the imported source archive row stays immutable');
  assert.equal(source.layer, previousLayer + 1, 'the forced native lvup bypasses the prototype exp threshold');
  assert.equal(source.alive, false);
  assert.equal(partner.alive, false);
  assert.equal(source.nativeOnChange, true);
  assert.equal(partner.nativeOnChange, true);
  assert.equal(result.sourceDeathSideEffects, null, 'event 91 does not call source.dead(-1) after the shared live-flag writes');
  assert.equal(result.historyStatus, 'native-event-91-92-formatter-mapped');
  assert.deepEqual(result.histories.payload, [91, source.id, 18, partner.id]);
  assert.deepEqual(result.histories.nativeInputPayload, [game.nativeYearCache, 91, source.id, 18, partner.id]);
  for (const person of [source, partner]) {
    const history = person.nativeHistoryEvents.find(({ eventId }) => eventId === 91);
    assert.deepEqual(history.payload, [91, source.id, 18, partner.id]);
    assert.deepEqual(history.nativeInputPayload,
      [game.nativeYearCache, 91, source.id, 18, partner.id]);
    assert.equal(history.sourcePersonId, source.id);
    assert.equal(history.partnerPersonId, partner.id);
    assert.equal(Object.hasOwn(history, 'age'), false);
  }
  assert.deepEqual(game.nativeHistoryEvents.find(({ eventId }) => eventId === 91), {
    eventId: 91,
    relatedPersonId: source.id,
    sourcePersonId: source.id,
    partnerPersonId: partner.id,
    tagId: 18,
    payload: [91, source.id, 18, partner.id],
    nativeYear: game.nativeYearCache,
    nativeYearKnown: true,
    season: '第 1 年 1 月上旬',
  });
  assert.equal(isValidGameSave(game), true, 'the native personal and sect histories survive save validation');
  const invalidPersonalHistory = structuredClone(game);
  invalidPersonalHistory.disciples[0].nativeHistoryEvents.find(({ eventId }) => eventId === 91).payload[3] = source.age;
  assert.equal(isValidGameSave(invalidPersonalHistory), false, 'the old age-shaped payload is rejected');
  const invalidSectHistory = structuredClone(game);
  invalidSectHistory.nativeHistoryEvents.find(({ eventId }) => eventId === 91).payload[3] = source.age;
  assert.equal(isValidGameSave(invalidSectHistory), false, 'sect history also requires the partner ID');
  const personal = source.nativeHistoryEvents.find(({ eventId }) => eventId === 91);
  const rendered = nativePersonHistoryDisplay(personal, { people: [source, partner] });
  assert.deepEqual(rendered.nativeOutputSegments, [
    '第1年 ',
    nativePersonName(source),
    '百年不得突破，心魔橫生，竟意圖殺夫證道，在殺死了自己的道侶',
    nativePersonName(partner),
    '後，強行突破了一個境界',
  ]);
  assert.equal(rendered.text, rendered.nativeOutputSegments.join(''));
  assert.equal(source.age, 41);
  assert.notEqual(source.age, partner.id, 'the writer stores partner ID, not the source age');
  assert.equal(result.nativeRelasetenemyStatus, 'applied-known-native-enemy-cleanup');
  assert.deepEqual(result.relasetenemy, {
    status: 'applied-known-native-enemy-cleanup',
    deceasedPersonId: partner.id,
    skippedPersonId: source.id,
    affectedPersonIds: [],
    unresolvedPersonIds: [],
    stoppedAtUnknownEnemyList: false,
  });
  assert.deepEqual(source.enemies, [], 'relasetenemy does not fabricate a reciprocal enemy relationship');
  assert.deepEqual(partner.enemies, []);
  assert.equal(rng.drawCount(), 3,
    'the accepted native lvup path skips its rejection-only death-risk sample');
});

test('relasetenemy removes the killer from the dead partner’s live relatives in native traversal order', () => {
  const { game, source, partner } = preparePair();
  const makeRelative = (name) => {
    const relative = structuredClone(source);
    relative.id = Math.max(...game.disciples.map(({ id }) => id)) + 1;
    relative.name = name;
    relative.alive = true;
    relative.guest = false;
    relative.isPet = false;
    relative.leave = false;
    relative.onevent = false;
    relative.fly = false;
    relative.nativeOnChange = false;
    relative.nativeRelationshipsKnown = true;
    relative.nativeEnemyListKnown = true;
    relative.masterId = -1;
    relative.fatherId = -1;
    relative.motherId = -1;
    relative.partnerId = null;
    relative.childrenIds = [];
    relative.apprenticeIds = [];
    relative.enemies = [source.id, 999999];
    relative.friends = [];
    relative.refriends = [];
    relative.nativeHistoryEvents = [];
    game.disciples.push(relative);
    return relative;
  };
  const master = makeRelative('師父');
  const father = makeRelative('父親');
  const mother = makeRelative('母親');
  const apprentice = makeRelative('弟子');
  const child = makeRelative('子女');
  partner.masterId = master.id;
  partner.fatherId = father.id;
  partner.motherId = mother.id;
  partner.apprenticeIds = [apprentice.id];
  partner.childrenIds = [child.id];
  master.apprenticeIds = [partner.id];

  const result = advanceNativeAddayPartnerBreakthrough(game, source, sequence([0.3]));

  assert.equal(result.eventId, 92);
  assert.equal(result.nativeRelasetenemyStatus, 'applied-known-native-enemy-cleanup');
  assert.deepEqual(result.relasetenemy.affectedPersonIds,
    [master.id, father.id, mother.id, apprentice.id, child.id]);
  for (const relative of [master, father, mother, apprentice, child]) {
    assert.deepEqual(relative.enemies, [999999], `${relative.name} loses only the passed person ID`);
    assert.equal(relative.nativeOnChange, true);
  }
  assert.deepEqual(source.enemies, [], 'the native method mutates relatives’ enemy lists, not the killer’s');
  assert.deepEqual(partner.enemies, []);
});

test('event 92 begins at the strict 0.3 boundary, skips lvup, and calls dead(-1) for both people', () => {
  const { game, source, partner } = preparePair();
  source.sexCode = 3;
  const previousLayer = source.layer;
  const rng = sequence([Math.fround(0.3)]);

  const result = advanceNativeAddayPartnerBreakthrough(game, source, rng);

  assert.equal(result.status, 'applied');
  assert.equal(result.eventId, 92);
  assert.equal(result.levelUp, null);
  assert.equal(result.tagId, 17);
  assert.equal(source.tags.includes(17), true);
  assert.equal(source.layer, previousLayer);
  assert.equal(source.alive, false);
  assert.equal(partner.alive, false);
  assert.equal(source.nativeOnChange, true);
  assert.equal(partner.nativeOnChange, true);
  assert.equal(result.sourceDeathSideEffects.status, 'applied-known-death-side-effects');
  assert.deepEqual(source.nativeHistoryEvents.find(({ eventId }) => eventId === 92).payload,
    [92, source.id, 17, partner.id]);
  assert.deepEqual(partner.nativeHistoryEvents.find(({ eventId }) => eventId === 92).payload,
    [92, source.id, 17, partner.id]);
  assert.deepEqual(game.nativeHistoryEvents.find(({ eventId }) => eventId === 92).payload,
    [92, source.id, 17, partner.id]);
  const personal = source.nativeHistoryEvents.find(({ eventId }) => eventId === 92);
  assert.deepEqual(nativePersonHistoryDisplay(personal, { people: [source, partner] }).nativeOutputSegments.slice(2), [
    '百年不得突破，心魔橫生，竟意圖殺妻證道，在殺死了自己的道侶',
    nativePersonName(partner),
    '後，神志漸回，舉目而望，萬念俱灰，自斷心脈而死',
  ]);
  assert.equal(isValidGameSave(game), true);
  assert.equal(rng.drawCount(), 1, 'the event-92 branch does not call person.lvup');
});

test('advanceSeason interleaves a source adday before the next person cday', () => {
  const { game, source, partner } = preparePair();
  game.disciples = [source, partner];
  source.nativeJob = 30;
  let drawCount = 0;
  const rolls = [0.99, 0.99, 0.99, 0.3, 0.3];
  const rng = () => {
    drawCount += 1;
    return Math.fround(rolls.shift() ?? 0.3);
  };

  const result = advanceSeason(game, rng);

  const event92 = result.nativeAddayPartnerBreakthroughEvents.find(({ personId }) => personId === source.id);
  assert.equal(event92?.eventId, 92, 'the first person reaches the mapped adday partner-breakthrough branch');
  assert.equal(source.alive, false);
  assert.equal(partner.alive, false);
  const cdayPersonIds = result.nativeCdayPathResults.map(({ personId }) => personId);
  assert.ok(cdayPersonIds.includes(source.id), 'the source cday runs before its adday branch');
  assert.equal(cdayPersonIds.includes(partner.id), false,
    'source adday kills the next roster member before its cday; a roster-wide cday pass would include it');
  assert.ok(drawCount > 0, 'the shared RNG stream advances through the native cday/adday route');
});

test('the 100 percent native rate still uses a strict roll comparison', () => {
  const { game, source, partner } = preparePair();
  const rng = sequence([0.1, 1]);

  const result = advanceNativeAddayPartnerBreakthrough(game, source, rng);

  assert.equal(result.status, 'applied');
  assert.equal(result.eventId, 91);
  assert.equal(result.forcedLvupsRate, 100);
  assert.equal(result.levelUp.success, false, 'a Unity Random.value endpoint of 1 gives roll 100, which is not below rate 100');
  assert.equal(source.layer, 2);
  assert.equal(source.alive, false);
  assert.equal(partner.alive, false);
  assert.equal(result.levelUp.deathRisk.roll, 99, 'native lvup consumes the failure death-risk sample after the strict rate check');
  assert.equal(rng.drawCount(), 3);
});

test('unknown sex data does not invent a tag or consume the event roll', () => {
  const { game, source } = preparePair();
  source.sexCode = null;
  const rng = sequence([0]);

  const result = advanceNativeAddayPartnerBreakthrough(game, source, rng);

  assert.equal(result.status, 'unknown-native-adday-partner-breakthrough-inputs');
  assert.equal(result.reason, 'source-sex-code');
  assert.deepEqual(source.tags, []);
  assert.equal(rng.drawCount(), 0);
});

test('native job, tag, live, and relative-level gates miss without drawing RNG', () => {
  const blockedCases = [
    ['source-job-gate-failed', ({ source }) => { source.nativeJob = 1; }],
    ['source-tag-gate-failed', ({ source }) => { source.tags = [13]; }],
    ['partner-tag-gate-failed', ({ partner }) => { partner.tags = [4]; }],
    ['partner-job-gate-failed', ({ partner }) => { partner.nativeJob = 1; }],
    ['partner-level-gate-failed', ({ source, partner }) => { partner.nativeLevelL = source.nativeLevelL + 1; }],
    ['partner-checklive-gate-failed', ({ partner }) => { partner.onevent = true; }],
  ];
  for (const [expectedStatus, mutate] of blockedCases) {
    const pair = preparePair();
    mutate(pair);
    const rng = sequence([0]);
    assert.equal(advanceNativeAddayPartnerBreakthrough(pair.game, pair.source, rng).status, expectedStatus);
    assert.deepEqual(pair.source.tags, expectedStatus === 'source-tag-gate-failed' ? [13] : []);
    assert.equal(rng.drawCount(), 0, expectedStatus);
  }
});

test('advanceSeason wires the eligible partner event after the mapped proposal-event pass', () => {
  const { game, source, partner } = preparePair();
  game.disciples = [source, partner];
  source.nativeJob = 30;

  const result = advanceSeason(game, () => 0.99);

  assert.equal(result.nativeAddayPartnerBreakthroughEvents.length, 1);
  assert.equal(result.nativeAddayPartnerBreakthroughEvents[0].eventId, 92);
  assert.equal(source.alive, false);
  assert.equal(partner.alive, false);
  assert.equal(game.log.some(({ title }) => title === '神志漸回自斷心脈'), true);
});

test('the special rate override does not relax ordinary breakthrough eligibility', () => {
  const { game, source } = preparePair();

  const result = attemptBreakthrough(game, source.id, 0, () => 0.5, { nativeLevelUp: true });

  assert.equal(result.success, false);
  assert.match(result.message, /修為尚未達到/);
});
