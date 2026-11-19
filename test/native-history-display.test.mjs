import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

import {
  nativePersonHistoryDisplay,
  nativeSectBreakthroughChanceDisplay,
  nativeSectBookWrittenDisplay,
  nativeSectEvent110111Display,
  nativeSectEvent117138Display,
  nativeSectCombatVictoryDisplay,
  nativeSectChampionshipCandidateDisplay,
  nativeSectChampionshipNoMasterDisplay,
  nativeSectChampionshipGiftDisplay,
  nativeSectAutoRecruitmentAcceptanceDisplay,
  nativeSectAutoRecruitmentDeclineDisplay,
  nativeSectDeathFlyDisplay,
  nativeSectGuestCreationConflictDisplay,
  nativeSectGuestDepartureDisplay,
  nativeSectGuestEvent59Display,
  nativeSectGuestEvent60Display,
  nativeSectGuestEvent56Display,
  nativeSectGuestEvent58Display,
  nativeSectEvent57Display,
  nativeSectEvent67MissingPersonDisplay,
  nativeSectEvent69ReturnDisplay,
  nativeSectEvent83Display,
  nativeSectReplacementSpouseDisplay,
  nativeSectMarriageOutcomeDisplay,
  nativeSectDaoPactBetrayalDisplay,
  nativeGuestEvent34PromptDisplay,
  nativeSectLostDiscipleReturnDisplay,
  nativeSectRelatedDeathDisplay,
  nativeSectJobVacancyDisplay,
  nativeSectLifespanPillDisplay,
  nativeSectBreakthroughSurvivalDisplay,
  nativeSectExileOutcomeDisplay,
} from '../src/native-history-display.mjs';
import {
  NATIVE_HISTORY_RESOURCE_CANDIDATES,
  NATIVE_HISTORY_SHARED_RESOURCES,
} from '../src/native-history-resource-candidates.mjs';
import { nativeArchiveHistoryHeader, nativeArchivePersonalHistoryRecord } from '../src/native-archive-view.mjs';
import { ENEMIES, NATIVE_GAME_TABLES, NATIVE_RESOURCE_LABELS } from '../src/data.mjs';

const nativePartnerHistoryEvidence = JSON.parse(readFileSync(
  new URL('../research/evidence/native-partner-history-analysis.json', import.meta.url), 'utf8',
));
const nativeAddayPetGenerationEvidence = JSON.parse(readFileSync(
  new URL('../research/evidence/native-adday-pet-generation-analysis.json', import.meta.url), 'utf8',
));

const record = {
  eventId: 12,
  relatedPersonId: 7,
  bookId: 19,
  payload: [12, 7, 19],
  season: '第 8 年 3 月下旬',
};

test('rebuilds combat victory event 1 text and full fightreward payload in native order', () => {
  const record = {
    eventId: 1,
    relatedTargetIndex: 0,
    payload: [1, 0, 0, 100, 1, 10, 2, 100, 10, 100],
    nativeYear: 8,
    nativeYearKnown: true,
    season: '第 9 年 1 月上旬',
  };
  const result = nativeSectCombatVictoryDisplay(record);

  assert.deepEqual(NATIVE_HISTORY_RESOURCE_CANDIDATES['1']
    .filter(({ key }) => key === 'eventt10' || key === 'eventt11')
    .map(({ key, text }) => [key, text]), [
    ['eventt10', '前往'],
    ['eventt11', '討伐的隊伍成功了，帶回了'],
  ]);
  assert.equal(result?.targetName, ENEMIES[0].name);
  assert.deepEqual(result?.narrativeCandidateSegments, [
    '第', '8', '年 ', '前往', ENEMIES[0].name, '討伐的隊伍成功了，帶回了',
  ]);
  assert.equal(result?.narrativeFormatterComplete, true);
  assert.equal(result?.rewardFormatterComplete, true);
  assert.deepEqual(result?.rewards.map(({ resourceId, resourceLabel, amount }) => [resourceId, resourceLabel, amount]),
    Array.from({ length: NATIVE_GAME_TABLES.fightreward[0].length / 2 }, (_, index) => {
      const resourceId = NATIVE_GAME_TABLES.fightreward[0][index * 2];
      const amount = NATIVE_GAME_TABLES.fightreward[0][index * 2 + 1];
      return [resourceId, NATIVE_RESOURCE_LABELS[resourceId], amount];
    }));
  assert.equal(result?.nativeText, `${result.narrativeCandidateText}${result.rewards
    .map(({ resourceLabel, amount }) => `${resourceLabel}X${amount} `).join('')}`);
  assert.equal(result?.nativeTextSegments.length, 6 + result.rewards.length * 4,
    'the base sentence has six slots and each reward appends four native string slots');
  assert.deepEqual(result?.nativeOutputSegments, [result?.nativeText],
    'history.re returns one concatenated String[] entry for this event');

  assert.equal(nativeSectCombatVictoryDisplay({ ...record, relatedTargetIndex: 1 }), null,
    'the decoded target must agree with payload[1]');
  assert.equal(nativeSectCombatVictoryDisplay({ ...record, payload: [1, 0, 999, 100, 1, 10, 2, 100, 10, 100] }), null,
    'reward resource IDs must preserve the static fightreward order');
});

test('renders only personal-history phrases bound to confirmed formatter resource keys', () => {
  const base = { nativeTimeValue: null, nativeTimeKnown: false, season: '第 8 年 3 月下旬' };
  assert.deepEqual(nativePersonHistoryDisplay({ ...base, eventId: 93 }), {
    eventId: 93,
    resourceKey: 'event0 + captured-year(8) + event1 + eventt930',
    text: '第8年 使用仙靈延寿丹增加壽元，解除了休眠',
    segments: ['第8年 ', '使用仙靈延寿丹增加壽元，解除了休眠'],
    nativeOutputSegments: ['第8年 使用仙靈延寿丹增加壽元，解除了休眠'],
    capturedSeason: '第 8 年 3 月下旬',
    yearSource: 'prototype-calendar-captured-at-event',
    timeSource: 'prototype-calendar-captured-at-event',
  });
  const nativeYearEvent93 = nativePersonHistoryDisplay({
    ...base,
    eventId: 93,
    payloadOffset: 1,
    payload: [93],
    nativeInputPayload: [9, 93],
    nativeYear: 9,
    nativeYearKnown: true,
  });
  assert.equal(nativeYearEvent93?.resourceKey, 'event0 + captured-year(9) + event1 + eventt930');
  assert.equal(nativeYearEvent93?.text, '第9年 使用仙靈延寿丹增加壽元，解除了休眠');
  assert.equal(nativeYearEvent93?.yearSource, 'native-root-ints-year-cache',
    'the saved native root year wins over a conflicting prototype season label');
  assert.deepEqual(nativePersonHistoryDisplay({ ...base, eventId: 97 }), {
    eventId: 97,
    resourceKey: 'eventt970',
    text: '渡劫失敗，險些身死，幸好提前做足了準備，重傷保命',
    capturedSeason: '第 8 年 3 月下旬',
    timeSource: 'prototype-calendar-captured-at-event',
  });
  assert.equal(nativePersonHistoryDisplay({ ...base, eventId: 105 })?.resourceKey, 'eventt1050');
  assert.equal(nativePersonHistoryDisplay({ ...base, eventId: 106 })?.resourceKey, 'eventt1060');
});

test('reconstructs saved event 113 acceptance and event 114 refusal personal histories', () => {
  const people = [
    { id: 31, namel: '白', namef: '露', nativeOnStar: true },
    { id: 22, namel: '青', namef: '蘅' },
  ];
  const accepted = nativeArchivePersonalHistoryRecord({ re: [31, 8, 113, 31, 22] });
  const declined = nativeArchivePersonalHistoryRecord({ re: [31, 9, 114, 31, 22] });
  const acceptedDisplay = nativePersonHistoryDisplay(accepted, { people });
  const declinedDisplay = nativePersonHistoryDisplay(declined, { people });

  assert.deepEqual(acceptedDisplay?.segments, [
    '第8年 ', '白露★', '和', '青蘅', '日夜相處，漸生情愫，結為了道侶，心中歡悅，突破機率增加10%',
  ]);
  assert.equal(acceptedDisplay?.text, acceptedDisplay?.segments.join(''));
  assert.deepEqual(acceptedDisplay?.namePersonReferences, [
    { segmentIndex: 1, personId: 31 },
    { segmentIndex: 3, personId: 22 },
  ]);
  assert.deepEqual(declinedDisplay?.segments, [
    '第9年 ', '白露★', '和', '青蘅', '日夜相處，漸生情愫，意欲結為道侶，卻為掌門所阻，心中鬱壘，突破成功率降低5%',
  ]);
  assert.equal(accepted?.nativeYearKnown, true);
  assert.equal(accepted?.nativeInputPayload?.[0], 8);
  assert.equal(declined?.nativeInputPayload?.[0], 9);
  assert.deepEqual(nativeArchiveHistoryHeader({ re: [31, 9, 114, 31, 22] })
    ?.personalFormatterResourceBindings.map(({ key }) => key), [
    'event0', 'event1', 'name', 'eventt1130', 'name', 'eventt1140',
  ]);
  assert.equal(nativePersonHistoryDisplay({ ...accepted, nativeInputPayload: [9, 113, 31, 22] }, { people }), null,
    'the serialized year and personal formatter input must agree');
});

test('reconstructs sect event 54 in the native five-slot order and resolves name versus info tokens', () => {
  const target = {
    id: 41,
    nativeNameParts: { namel: '陸', namef: '知遠' },
    nativeOnStar: true,
  };
  const guest = {
    id: 42,
    nativeNameParts: { namel: '雲', namef: '青' },
    nativeOnStar: true,
  };
  const event = {
    eventId: 54,
    sourcePersonId: target.id,
    relatedPersonId: guest.id,
    fami: 5,
    payload: [54, target.id, 5, guest.id],
    nativeYear: 8,
    nativeYearKnown: true,
    season: '第 9 年 1 月上旬',
  };
  const display = nativeSectGuestCreationConflictDisplay(event, { people: [target, guest] });

  assert.deepEqual(display?.segments, [
    '第8年 ',
    '陸知遠★',
    '在搶奪秘境機緣時和萬劍山的',
    '雲青',
    '發生衝突，兩人結下了仇怨',
  ]);
  assert.deepEqual(display?.nativeOutputSegments, display?.segments);
  assert.equal(display?.text, display?.segments.join(''));
  assert.equal(display?.resourceKey,
    'event0 + native-year(8) + event1 + name{41} + eventt540 + fami5 + de + info{42} + eventt541');
  assert.deepEqual(display?.namePersonReferences, [{ segmentIndex: 1, personId: 41 }]);
  assert.deepEqual(display?.infoPersonReferences, [{ segmentIndex: 3, personId: 42 }]);
  assert.equal(display?.yearSource, 'native-root-ints-year-cache');

  const noFamily = nativeSectGuestCreationConflictDisplay({
    ...event,
    sourcePersonId: undefined,
    relatedPersonId: undefined,
    fami: -1,
    payload: [54, target.id, -1, guest.id],
  }, { people: [target, guest] });
  assert.deepEqual(noFamily?.segments, [
    '第8年 ',
    '陸知遠★',
    '在搶奪秘境機緣時和',
    '雲青',
    '發生衝突，兩人結下了仇怨',
  ]);
  assert.equal(nativeSectGuestCreationConflictDisplay({ ...event, payload: [54, 42, 5, 41] }, { people: [target, guest] }), null,
    'record identity fields must agree with the native payload when present');
});

test('renders native event 110/111 personal and sect history in exact formatter slot order', () => {
  const people = [
    { id: 7, namel: '青', namef: '松' },
    { id: 9, namel: '靈', namef: '寵' },
  ];
  const personalBase = {
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYear: 8,
    nativeYearKnown: true,
    payloadOffset: 1,
    season: '第 8 年 3 月下旬',
  };
  const personal110 = nativePersonHistoryDisplay({
    ...personalBase,
    eventId: 110,
    relatedPersonId: 7,
    payload: [110, 7],
    nativeInputPayload: [8, 110, 7],
  }, { people });
  assert.deepEqual(personal110?.segments, [
    '第8年 ', '青松', '的靈寵為其尋到了萬年靈髓，', '青松', '的突破率增加20%',
  ]);

  const personal111 = nativePersonHistoryDisplay({
    ...personalBase,
    eventId: 111,
    relatedPersonId: 7,
    payload: [111, 9, 7],
    nativeInputPayload: [8, 111, 9, 7],
  }, { people });
  assert.deepEqual(personal111?.segments, [
    '第8年 ', '靈寵', '為', '靈寵', '尋到了萬年靈髓，', '青松', '的突破率增加20%',
  ]);
  assert.equal(nativePersonHistoryDisplay({
    ...personalBase, eventId: 111, relatedPersonId: 7,
    payload: [111, -2, 7], nativeInputPayload: [8, 111, -2, 7],
  }, { people }), null, 'only the native -1 absent-pet sentinel is valid');

  const sect110 = nativeSectEvent110111Display({
    eventId: 110, relatedPersonId: 7, payload: [110, 7], ...personalBase,
  }, { people });
  const sect111 = nativeSectEvent110111Display({
    eventId: 111, relatedPersonId: 7, payload: [111, 9, 7], ...personalBase,
  }, { people });
  assert.deepEqual(sect110?.segments, personal110?.segments);
  assert.deepEqual(sect111?.segments, personal111?.segments);
  assert.equal(nativeSectEvent110111Display({
    eventId: 111, relatedPersonId: 8, payload: [111, 9, 7], ...personalBase,
  }, { people }), null, 'sect payload owner must match the native related-person ID');
});

test('decodes and renders native event-142 equipment-gift personal history in native segment order', () => {
  const record = nativeArchivePersonalHistoryRecord({
    re: [10, 8, 142, 10, 11, 3, 42],
  });
  assert.deepEqual(record, {
    eventId: 142,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第8年',
    nativeYearKnown: true,
    nativeYear: 8,
    sourcePersonId: 10,
    recipientPersonId: 11,
    equipmentCategoryId: 3,
    equipmentId: 42,
    payload: [142, 10, 11, 3, 42],
    payloadOffset: 1,
    nativeInputPayload: [8, 142, 10, 11, 3, 42],
  });

  const display = nativePersonHistoryDisplay(record, {
    people: [
      { id: 10, namel: '青', namef: '松', nativeOnStar: true },
      { id: 11, namel: '白', namef: '露' },
    ],
    equipment: [{ categoryId: 3, nativeId: 42, nativeName: '流雲玉佩', nativeNameKnown: true }],
  });
  assert.deepEqual(display?.segments, [
    '第8年 ', '青松★', '對', '白露', '體貼入微關懷備至，贈送了法寶', '流雲玉佩',
  ]);
  assert.equal(display?.text, '第8年 青松★對白露體貼入微關懷備至，贈送了法寶流雲玉佩');
  assert.equal(display?.equipmentCategoryId, 3);
  assert.equal(display?.equipmentId, 42);
  assert.equal(display?.equipmentName, '流雲玉佩');
  assert.equal(display?.yearSource, 'native-root-ints-year-cache');

  const capturedYear = nativePersonHistoryDisplay({
    ...record,
    nativeYearKnown: false,
    nativeYear: null,
    nativeInputPayload: [0, ...record.payload],
  }, {
    equipment: [{ categoryId: 3, nativeId: 42, nativeName: '流雲玉佩', nativeNameKnown: true }],
  });
  assert.equal(capturedYear?.yearSource, 'prototype-calendar-captured-at-event');
  assert.match(capturedYear?.text ?? '', /^第8年/);

  assert.equal(nativePersonHistoryDisplay(record, {
    equipment: [{ categoryId: 3, nativeId: 42, name: 'unverified local fallback' }],
  }), null, 'a guessed local name must not stand in for native equip.get_name');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [10, 8, 142, 10, 11, 5, 42] }), null,
    'the native equipment category is limited to dictionaries 0 through 4');
});

test('decodes and renders ordinary adday event-179 gifts in native segment order', () => {
  const raw = { re: [11, 8, 179, 10, 11, 3, 42] };
  const record = nativeArchivePersonalHistoryRecord(raw);
  assert.deepEqual(record, {
    eventId: 179,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第8年',
    nativeYearKnown: true,
    nativeYear: 8,
    historyPersonId: 11,
    sourcePersonId: 10,
    recipientPersonId: 11,
    equipmentType: 3,
    equipmentCategoryId: 3,
    equipmentId: 42,
    payload: [179, 10, 11, 3, 42],
    payloadOffset: 1,
    nativeInputPayload: [8, 179, 10, 11, 3, 42],
  });
  assert.deepEqual(nativeArchiveHistoryHeader(raw)?.personalFormatterResourceBindings.map(({ key }) => key), [
    'event0', 'event1', 'name', 'eventt1790', 'name', 'equip',
  ]);

  const people = [
    { id: 10, namel: '青', namef: '松', nativeOnStar: true },
    { id: 11, namel: '白', namef: '露' },
  ];
  const equipment = [{ categoryId: 3, nativeId: 42, nativeName: '流雲玉佩', nativeNameKnown: true }];
  const display = nativePersonHistoryDisplay(record, { people, equipment });
  const giftText = NATIVE_HISTORY_RESOURCE_CANDIDATES['179'].find(({ key }) => key === 'eventt1790').text;
  assert.deepEqual(display?.segments, ['第8年 ', '青松★', giftText, '白露', '流雲玉佩']);
  assert.equal(display?.text, `第8年 青松★${giftText}白露流雲玉佩`);
  assert.equal(display?.sourcePersonId, 10);
  assert.equal(display?.recipientPersonId, 11);
  assert.equal(display?.equipmentType, 3);
  assert.equal(display?.equipmentId, 42);
  assert.equal(display?.equipmentName, '流雲玉佩');
  assert.equal(display?.yearSource, 'native-root-ints-year-cache');

  const generatedRecord = {
    ...record,
    historyKind: 'native-adday-par0-gift',
    nativeYearKnown: true,
    nativeYear: 8,
    season: '第8年3月中旬',
  };
  assert.deepEqual(nativePersonHistoryDisplay(generatedRecord, { people, equipment })?.segments, display?.segments,
    'model-generated personal rows use the same verified native formatter');

  assert.equal(nativeArchivePersonalHistoryRecord({ re: [12, 8, 179, 10, 11, 3, 42] }), null,
    'native rows must belong to the source or recipient');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [11, 8, 179, 10, 11, 5, 42] }), null,
    'equipment type is limited to the five native equipment dictionaries');
  assert.equal(nativePersonHistoryDisplay({
    ...record,
    nativeInputPayload: [7, ...record.payload],
  }, { equipment }), null,
  'formatter input year must match the captured native year');
  assert.equal(nativePersonHistoryDisplay(record, {
    equipment: [{ categoryId: 3, nativeId: 42, name: 'unverified local fallback' }],
  }), null, 'a guessed local name cannot stand in for equip.get_name');
});

test('decodes and renders native event-55 guest equipment gift history in native segment order', () => {
  const record = nativeArchivePersonalHistoryRecord({
    re: [11, 8, 55, -1, 10, 11, 2, 42],
  });
  assert.deepEqual(record, {
    eventId: 55,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第8年',
    nativeYearKnown: true,
    nativeYear: 8,
    familyCode: -1,
    infoPersonId: 10,
    namePersonId: 11,
    equipmentCategoryId: 2,
    equipmentId: 42,
    payload: [55, -1, 10, 11, 2, 42],
    payloadOffset: 1,
    nativeInputPayload: [8, 55, -1, 10, 11, 2, 42],
  });

  const historyContext = {
    people: [
      { id: 10, namel: '青', namef: '松' },
      { id: 11, namel: '白', namef: '露' },
    ],
    equipment: [{ categoryId: 2, nativeId: 42, nativeName: '流雲玉佩', nativeNameKnown: true }],
  };
  const display = nativePersonHistoryDisplay(record, historyContext);
  assert.deepEqual(display?.segments, [
    '第8年 ', '青松', '對', '白露', '心生好感，贈送了法寶', '流雲玉佩',
  ]);
  assert.equal(display?.text, '第8年 青松對白露心生好感，贈送了法寶流雲玉佩');
  assert.equal(display?.infoPersonId, 10);
  assert.equal(display?.namePersonId, 11);
  assert.equal(display?.equipmentCategoryId, 2);
  assert.equal(display?.equipmentId, 42);
  const familyDisplay = nativePersonHistoryDisplay({
    ...record,
    payload: [55, 3, 10, 11, 2, 42],
    nativeInputPayload: [8, 55, 3, 10, 11, 2, 42],
  }, historyContext);
  assert.equal(familyDisplay?.segments[0], '第8年 皇室的',
    'a known family code inserts fami{code} and de before the source name');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [11, 8, 55, -2, 10, 11, 2, 42] }), null,
    'family codes below the -1 no-family sentinel are not valid');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [11, 8, 55, -1, 10, 11, 5, 42] }), null,
    'the native equipment category is limited to dictionaries 0 through 4');
});

test('decodes and renders native event-143/144 replacement-spouse personal history in native order', () => {
  const resources = new Map(NATIVE_HISTORY_RESOURCE_CANDIDATES['143']
    .concat(NATIVE_HISTORY_RESOURCE_CANDIDATES['144'])
    .map(({ key, text }) => [key, text]));
  assert.equal(resources.get('eventt1430'), '被');
  assert.match(resources.get('eventt1431'), /亡妻的替身/);
  assert.match(resources.get('eventt1440'), /亡夫的替身/);

  const people = [
    { id: 31, namel: '青', namef: '松', nativeOnStar: true },
    { id: 22, namel: '白', namef: '露' },
  ];
  const cases = [
    {
      archiveRow: { re: [31, 20, 143, 31, 22] },
      eventId: 143,
      candidatePersonId: 31,
      sourcePersonId: 22,
      grievanceKey: 'eventt1431',
      expectedGrievance: resources.get('eventt1431'),
      archiveOwner: 'candidate',
    },
    {
      archiveRow: { re: [22, 20, 144, 31, 22] },
      eventId: 144,
      candidatePersonId: 31,
      sourcePersonId: 22,
      grievanceKey: 'eventt1440',
      expectedGrievance: resources.get('eventt1440'),
      archiveOwner: 'source',
    },
  ];

  for (const entry of cases) {
    const record = nativeArchivePersonalHistoryRecord(entry.archiveRow);
    const display = nativePersonHistoryDisplay(record, { people });
    assert.equal(record.historyPersonId, entry.archiveOwner === 'candidate' ? 31 : 22);
    assert.equal(display?.eventId, entry.eventId);
    assert.deepEqual(display?.segments, [
      '第20年 ', '青松★', '被', '白露', entry.expectedGrievance,
    ]);
    assert.equal(display?.text, `第20年 青松★被白露${entry.expectedGrievance}`);
    assert.equal(display?.resourceKey,
      `event0 + native-year(20) + event1 + name{31} + eventt1430 + name{22} + ${entry.grievanceKey}`);
    assert.equal(display?.candidatePersonResolved, true);
    assert.equal(display?.sourcePersonResolved, true);
    assert.equal(display?.yearSource, 'native-root-ints-year-cache');
  }

  const event143 = nativeArchivePersonalHistoryRecord({ re: [31, 20, 143, 31, 22] });
  assert.equal(nativePersonHistoryDisplay({ ...event143, nativeInputPayload: [19, 143, 31, 22] }, { people }), null,
    'formatter input year must match the captured native year');
  assert.equal(nativePersonHistoryDisplay({ ...event143, payload: [143, 31, 99] }, { people }), null,
    'the display must not accept IDs that diverge from the formatter payload');
});

test('decodes and renders native event-83 personal history with an opaque W22 name reference', () => {
  const rawReference = -0x80000000;
  const record = nativeArchivePersonalHistoryRecord({ re: [31, 20, 83, 22, rawReference] });
  assert.deepEqual(record, {
    eventId: 83,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第20年',
    nativeYearKnown: true,
    nativeYear: 20,
    historyPersonId: 31,
    sourcePersonId: 22,
    nameTokenPersonId: rawReference,
    payload: [83, 22, rawReference],
    payloadOffset: 1,
    nativeInputPayload: [20, 83, 22, rawReference],
    nativeNameReferenceValueKnown: true,
  });
  assert.deepEqual(nativeArchiveHistoryHeader({ re: [31, 20, 83, 22, rawReference] })
    .personalFormatterResourceBindings.map(({ key }) => key), [
    'event0', 'event1', 'name', 'eventt830', 'name', 'eventt831', 'name', 'eventt832',
  ]);

  const people = [{ id: 22, namel: '白', namef: '露' }];
  const display = nativePersonHistoryDisplay(record, { people });
  const eventt831 = NATIVE_HISTORY_RESOURCE_CANDIDATES['83'].find(({ key }) => key === 'eventt831').text;
  const eventt832 = NATIVE_HISTORY_RESOURCE_CANDIDATES['83'].find(({ key }) => key === 'eventt832').text;
  assert.deepEqual(display?.nativeOutputSegments, [
    '第20年 ', '白露', '在', '', eventt831, '', eventt832,
  ]);
  assert.equal(display?.text, `第20年 白露在${eventt831}${eventt832}`);
  assert.equal(display?.nameTokenPersonId, rawReference);
  assert.equal(display?.nameTokenPersonResolved, false);
  assert.equal(display?.nameReferenceValueKnown, true, 'imported archive rows retain the observed int32 field');
  assert.equal(display?.yearSource, 'native-root-ints-year-cache');

  const surrogateRecord = {
    ...record,
    nativeNameReferenceValueKnown: false,
    nativeOpaqueNameReference: { valueKnown: false, surrogateValue: rawReference },
  };
  assert.equal(nativePersonHistoryDisplay(surrogateRecord, { people })?.nameReferenceValueKnown, false,
    'generated records disclose that the native W22 value is represented by a missing-key surrogate');
  assert.equal(nativePersonHistoryDisplay({ ...record, nativeInputPayload: [20, 83, 22, 1] }, { people }), null,
    'the input tail must match the archive payload exactly');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [31, 20, 83, -1, rawReference] }), null,
    'the source name token must use a nonnegative native person ID');
});

test('renders native event-83 sect history through the seven hash-pinned history.re segments', () => {
  const rawReference = -0x80000000;
  const record = {
    eventId: 83,
    relatedPersonId: 22,
    payload: [83, 22, rawReference],
    nativeNameReferenceValueKnown: false,
    nativeOpaqueNameReference: {
      sourceRegister: 'W22',
      preferredSlotVa: '0x1e34008',
      valueKnown: false,
      surrogateValue: rawReference,
    },
    nativeYearKnown: true,
    nativeYear: 20,
    season: '第20年',
  };
  const people = [{ id: 22, namel: '白', namef: '露' }];
  const display = nativeSectEvent83Display(record, { people });
  const eventt831 = NATIVE_HISTORY_RESOURCE_CANDIDATES['83'].find(({ key }) => key === 'eventt831').text;
  const eventt832 = NATIVE_HISTORY_RESOURCE_CANDIDATES['83'].find(({ key }) => key === 'eventt832').text;

  assert.deepEqual(display?.nativeOutputSegments, [
    '第20年 ', '白露', '在', '', eventt831, '', eventt832,
  ]);
  assert.equal(display?.text, `第20年 白露在${eventt831}${eventt832}`);
  assert.equal(display?.nameTokenPersonId, rawReference);
  assert.equal(display?.nameTokenPersonResolved, false);
  assert.equal(display?.nameReferenceValueKnown, false);
  assert.equal(display?.yearSource, 'native-root-ints-year-cache');
  assert.equal(nativeSectEvent83Display({ ...record, payload: [83, 23, rawReference] }, { people }), null);
});

test('renders personal and sect history for pet grief events 117 and 138', () => {
  const people = [
    { id: 31, namel: '白', namef: '露' },
    { id: 22, namel: '青', namef: '蘅' },
  ];
  for (const { eventId, firstPhraseKey } of [
    { eventId: 117, firstPhraseKey: 'eventt1170' },
    { eventId: 138, firstPhraseKey: 'eventt1380' },
  ]) {
    const record = nativeArchivePersonalHistoryRecord({ re: [22, 20, eventId, 31, 22] });
    assert.equal(record?.relatedPersonId, 22);
    assert.deepEqual(nativeArchiveHistoryHeader({ re: [22, 20, eventId, 31, 22] })
      .personalFormatterResourceBindings.map(({ key }) => key), [
      'event0', 'event1', 'name', firstPhraseKey, 'name', 'eventt1171', 'name', 'eventt1172',
    ]);
    const firstPhrase = NATIVE_HISTORY_RESOURCE_CANDIDATES[String(eventId)]
      .find(({ key }) => key === firstPhraseKey).text;
    const yearning = NATIVE_HISTORY_RESOURCE_CANDIDATES['117']
      .find(({ key }) => key === 'eventt1171').text;
    const guilt = NATIVE_HISTORY_RESOURCE_CANDIDATES['117']
      .find(({ key }) => key === 'eventt1172').text;
    const expectedSegments = ['第20年 ', '白露', firstPhrase, '白露', yearning, '青蘅', guilt];

    const personal = nativePersonHistoryDisplay(record, { people });
    assert.deepEqual(personal?.nativeOutputSegments, expectedSegments);
    assert.equal(personal?.text, expectedSegments.join(''));

    const sect = nativeSectEvent117138Display({
      eventId,
      relatedPersonId: 22,
      payload: [eventId, 31, 22],
      nativeYearKnown: true,
      nativeYear: 20,
      season: '第20年',
    }, { people });
    assert.deepEqual(sect?.nativeOutputSegments, expectedSegments);
    assert.equal(sect?.text, expectedSegments.join(''));
  }
});

test('renders native event-143/144 sect history with five ordered replacement-spouse segments', () => {
  const people = [
    { id: 31, namel: '白', namef: '露', nativeOnStar: true },
    { id: 22, namel: '青', namef: '蘅' },
  ];
  const event143 = nativeSectReplacementSpouseDisplay({
    eventId: 143,
    relatedPersonId: 31,
    payload: [143, 31, 22],
    nativeYearKnown: true,
    nativeYear: 20,
    season: '第21年 1月上旬',
  }, { people });
  const event144 = nativeSectReplacementSpouseDisplay({
    eventId: 144,
    relatedPersonId: 31,
    payload: [144, 31, 22],
    nativeYearKnown: true,
    nativeYear: 21,
    season: '第22年 1月上旬',
  }, { people });
  const event143Tail = NATIVE_HISTORY_RESOURCE_CANDIDATES['143'].find(({ key }) => key === 'eventt1431').text;
  const event144Tail = NATIVE_HISTORY_RESOURCE_CANDIDATES['144'].find(({ key }) => key === 'eventt1440').text;

  assert.deepEqual(event143?.nativeOutputSegments, ['第20年 ', '白露★', '被', '青蘅', event143Tail]);
  assert.deepEqual(event144?.nativeOutputSegments, ['第21年 ', '白露★', '被', '青蘅', event144Tail]);
  assert.equal(event143?.resourceKey.endsWith('+ eventt1431'), true);
  assert.equal(event144?.resourceKey.endsWith('+ eventt1440'), true);
  assert.deepEqual(event143?.infoPersonReferences, [
    { segmentIndex: 1, personId: 31 },
    { segmentIndex: 3, personId: 22 },
  ]);
  assert.equal(event143?.candidateResolved, true);
  assert.equal(event143?.sourceResolved, true);
  assert.equal(nativeSectReplacementSpouseDisplay({
    eventId: 143, relatedPersonId: 22, payload: [143, 31, 22], nativeYearKnown: true, nativeYear: 20,
  }, { people }), null, 'the sect row owner field must match payload[1]');
  assert.equal(nativeSectReplacementSpouseDisplay({
    eventId: 144, relatedPersonId: 31, payload: [144, 31, 31], nativeYearKnown: true, nativeYear: 20,
  }, { people }), null, 'the two name tokens must resolve distinct people');
});

test('renders native event-148 personal and sect history in source/candidate token order', () => {
  const people = [
    { id: 31, namel: '白', namef: '露', nativeOnStar: true },
    { id: 22, namel: '青', namef: '蘅' },
  ];
  const event148Tail = NATIVE_HISTORY_RESOURCE_CANDIDATES['148'].find(({ key }) => key === 'eventt1481').text;
  const sectEntry = nativeSectDaoPactBetrayalDisplay({
    eventId: 148,
    relatedPersonId: 31,
    sourcePersonId: 31,
    candidatePersonId: 22,
    payload: [148, 31, 22],
    nativeYearKnown: true,
    nativeYear: 23,
    season: '第24年 1月上旬',
  }, { people });
  assert.deepEqual(sectEntry?.nativeOutputSegments, [
    '第23年 ', '白露★', '發現', '青蘅', event148Tail,
  ]);
  assert.equal(sectEntry?.resourceKey,
    "event0 + root.ints['year'] + event1 + name{31} + eventt1480 + name{22} + eventt1481");
  assert.deepEqual(sectEntry?.infoPersonReferences, [
    { segmentIndex: 1, personId: 31 },
    { segmentIndex: 3, personId: 22 },
  ]);
  assert.equal(sectEntry?.sourceResolved, true);
  assert.equal(sectEntry?.candidateResolved, true);
  assert.equal(nativeSectDaoPactBetrayalDisplay({
    eventId: 148, relatedPersonId: 22, payload: [148, 31, 22], nativeYearKnown: true, nativeYear: 23,
  }, { people }), null, 'the native sect row is stored in source/candidate order');
  assert.equal(nativeSectDaoPactBetrayalDisplay({
    eventId: 148, relatedPersonId: 31, payload: [148, 31, 31], nativeYearKnown: true, nativeYear: 23,
  }, { people }), null, 'the two native person IDs must differ');

  const personalRecord = nativeArchivePersonalHistoryRecord({ re: [22, 23, 148, 31, 22] });
  const personalEntry = nativePersonHistoryDisplay(personalRecord, { people });
  assert.equal(personalRecord?.historyPersonId, 22);
  assert.deepEqual(personalEntry?.nativeOutputSegments, sectEntry?.nativeOutputSegments);
  assert.deepEqual(nativeArchiveHistoryHeader({ re: [22, 23, 148, 31, 22] })
    .personalFormatterResourceBindings.map(({ key }) => key), [
    'event0', 'event1', 'name', 'eventt1480', 'name', 'eventt1481',
  ]);
});

test('renders native event-145/146 marriage outcomes with concatenated tails and both name references', () => {
  const people = [
    { id: 31, namel: '白', namef: '露', nativeOnStar: true },
    { id: 22, namel: '青', namef: '蘅' },
  ];
  const event145 = nativeSectMarriageOutcomeDisplay({
    eventId: 145,
    relatedPersonId: 31,
    payload: [145, 31, 22],
    nativeYearKnown: true,
    nativeYear: 22,
    season: '第23年 1月上旬',
  }, { people });
  const event146 = nativeSectMarriageOutcomeDisplay({
    eventId: 146,
    relatedPersonId: 31,
    payload: [146, 31, 22],
    nativeYearKnown: true,
    nativeYear: 23,
    season: '第24年 1月上旬',
  }, { people });
  const resource = (eventId, key) => NATIVE_HISTORY_RESOURCE_CANDIDATES[String(eventId)]
    .find((candidate) => candidate.key === key)?.text
    ?? Object.values(NATIVE_HISTORY_RESOURCE_CANDIDATES).flat()
      .find((candidate) => candidate.key === key)?.text;

  assert.deepEqual(event145?.nativeOutputSegments, [
    '第22年 ', '白露★', '被', '青蘅', resource(145, 'eventt1451') + resource(145, 'eventt1453'),
  ]);
  assert.deepEqual(event146?.nativeOutputSegments, [
    '第23年 ', '白露★', '被', '青蘅', resource(146, 'eventt1451') + resource(146, 'eventt1460'),
  ]);
  assert.equal(event145?.outcome, 'accepted');
  assert.equal(event146?.outcome, 'declined');
  assert.deepEqual(event145?.infoPersonReferences, [
    { segmentIndex: 1, personId: 31 },
    { segmentIndex: 3, personId: 22 },
  ]);
  assert.equal(nativeSectMarriageOutcomeDisplay({
    eventId: 145, relatedPersonId: 22, payload: [145, 31, 22], nativeYearKnown: true, nativeYear: 22,
  }, { people }), null, 'the sect row owner field must match payload[1]');
  assert.equal(nativeSectMarriageOutcomeDisplay({
    eventId: 146, relatedPersonId: 31, payload: [146, 31, 31], nativeYearKnown: true, nativeYear: 22,
  }, { people }), null, 'the two name tokens must resolve distinct people');
});

test('renders combat tag-12 survivor event 102 from native year and imported persons_log rows', () => {
  const base = {
    eventId: 102,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第9年 2月下旬',
    payload: [102],
    payloadOffset: 1,
    nativeYearKnown: true,
    nativeYear: 8,
    nativeInputPayload: [8, 102],
  };
  const display = nativePersonHistoryDisplay(base);
  const expected = '第8年 在剿除魔修時險些被魔修殺死，幸好早做準備，重傷逃出';
  assert.equal(display?.text, expected);
  assert.deepEqual(display?.nativeOutputSegments, [expected]);
  assert.equal(display?.yearSource, 'native-root-ints-year-cache');

  const capturedYear = nativePersonHistoryDisplay({
    ...base,
    nativeYearKnown: false,
    nativeYear: null,
    nativeInputPayload: [0, 102],
  });
  assert.equal(capturedYear?.text, '第9年 在剿除魔修時險些被魔修殺死，幸好早做準備，重傷逃出');
  assert.equal(capturedYear?.yearSource, 'prototype-calendar-captured-at-event');

  const imported = nativeArchivePersonalHistoryRecord({ re: [777, 12, 102] });
  assert.equal(nativePersonHistoryDisplay(imported)?.text,
    '第12年 在剿除魔修時險些被魔修殺死，幸好早做準備，重傷逃出');
  assert.equal(nativePersonHistoryDisplay({ ...base, payload: [102, 1] }), null);
  assert.equal(nativePersonHistoryDisplay({ ...base, payloadOffset: 0 }), null);
  assert.equal(nativePersonHistoryDisplay({ ...base, nativeInputPayload: [7, 102] }), null);
});

test('renders ascension event 23 from its native year and confirmed resource order', () => {
  const imported = nativeArchivePersonalHistoryRecord({ re: [777, 12, 23] });
  const display = nativePersonHistoryDisplay(imported);
  const expected = '第12年 成功飛升到了上界';
  assert.equal(display?.text, expected);
  assert.deepEqual(display?.nativeOutputSegments, [expected]);
  assert.equal(display?.resourceKey, 'event0 + native-year(12) + event1 + eventt230');
  assert.equal(display?.yearSource, 'native-root-ints-year-cache');

  assert.equal(nativePersonHistoryDisplay({
    ...imported,
    nativeInputPayload: [11, 23],
  }), null);
  assert.equal(nativePersonHistoryDisplay({
    ...imported,
    nativeYearKnown: false,
  }), null);
  assert.equal(nativePersonHistoryDisplay({
    ...imported,
    payload: [23, 1],
  }), null);
});

test('renders breakthrough events 21 and 22 from native level and stage fields', () => {
  const failed = nativeArchivePersonalHistoryRecord({ re: [777, 12, 21, 1, 2] });
  const failedDisplay = nativePersonHistoryDisplay(failed);
  assert.equal(failedDisplay?.text, '第12年 衝擊築基三階失敗');
  assert.deepEqual(failedDisplay?.nativeOutputSegments, ['第', '12', '年 ', '衝擊', '築基三階', '失敗']);
  assert.equal(failedDisplay?.levelResourceKey, 'level_l1');
  assert.equal(failedDisplay?.stageResourceKey, 'level_s02');
  assert.equal(failedDisplay?.yearSource, 'native-root-ints-year-cache');

  const success = nativeArchivePersonalHistoryRecord({ re: [777, 12, 22, 2, 1] });
  const successDisplay = nativePersonHistoryDisplay(success);
  assert.equal(successDisplay?.text, '第12年 成功突破到金丹中期');
  assert.deepEqual(successDisplay?.nativeOutputSegments, ['第', '12', '年 ', '成功突破到', '金丹中期']);
  assert.equal(successDisplay?.levelResourceKey, 'level_l2');
  assert.equal(successDisplay?.stageResourceKey, 'level_s11');

  const highRealm = nativePersonHistoryDisplay({
    ...success,
    nativeLevel: 8,
    nativeStage: 2,
    payload: [22, 8, 2],
    nativeInputPayload: [12, 22, 8, 2],
  });
  assert.equal(highRealm?.text, '第12年 成功突破到大乘後期');
  assert.equal(highRealm?.stageResourceKey, 'level_s12');

  const ascendedRealm = nativePersonHistoryDisplay({
    ...success,
    nativeLevel: 9,
    nativeStage: 2,
    payload: [22, 9, 2],
    nativeInputPayload: [12, 22, 9, 2],
  });
  assert.equal(ascendedRealm?.text, '第12年 成功突破到飛升');
  assert.equal(ascendedRealm?.stageResourceKey, null, 'native level 9 has no stage suffix');

  const clampedStage = nativePersonHistoryDisplay({
    ...success,
    nativeLevel: 1,
    nativeStage: 10,
    payload: [22, 1, 10],
    nativeInputPayload: [12, 22, 1, 10],
  });
  assert.equal(clampedStage?.text, '第12年 成功突破到築基大圓滿');
  assert.equal(clampedStage?.stageResourceKey, 'level_s09');

  assert.equal(nativePersonHistoryDisplay({ ...success, nativeStage: 8 }), null,
    'duplicated decoded fields must agree with the original formatter payload');
  assert.equal(nativePersonHistoryDisplay({ ...success, nativeInputPayload: [12, 21, 2, 1] }), null);
  assert.equal(nativePersonHistoryDisplay({
    ...success, nativeLevel: 99, payload: [22, 99, 1], nativeInputPayload: [12, 22, 99, 1],
  }), null, 'unknown resource keys stay uninterpreted');
});

test('renders personal breakthrough chance events 29, 30, and 31 from native work and increase fields', () => {
  const cases = [
    {
      eventId: 29,
      nativeJobType: 4,
      increase: 5,
      suffix: 'eventt291',
      text: '第12年 在採掘時產生了頓悟，突破成功率增加5%',
    },
    {
      eventId: 30,
      nativeJobType: 2,
      increase: 10,
      suffix: 'eventt300',
      text: '第12年 在秘境探索時偶遇強敵，奮力破敵後頓悟，突破成功率增加10%',
    },
    {
      eventId: 31,
      nativeJobType: 6,
      increase: 20,
      suffix: 'eventt310',
      text: '第12年 在煉器時偶食神果，突破機率增加20%',
    },
  ];

  for (const { eventId, nativeJobType, increase, suffix, text } of cases) {
    const imported = nativeArchivePersonalHistoryRecord({
      re: [777, 12, eventId, nativeJobType, increase],
    });
    assert.equal(imported?.nativeJobType, nativeJobType);
    assert.equal(imported?.breakthroughChanceIncrease, increase);

    const display = nativePersonHistoryDisplay(imported);
    assert.equal(display?.text, text);
    assert.deepEqual(display?.nativeOutputSegments, [
      '第', '12', '年 ', '在',
      eventId === 29 ? '採掘' : eventId === 30 ? '秘境探索' : '煉器',
      eventId === 29
        ? '時產生了頓悟，突破成功率增加'
        : eventId === 30
          ? '時偶遇強敵，奮力破敵後頓悟，突破成功率增加'
          : '時偶食神果，突破機率增加',
      String(increase),
      '%',
    ]);
    assert.equal(display?.resourceKey.includes(suffix), true);
    assert.equal(display?.nativePercentSuffix, '%');
    assert.equal(display?.text.endsWith(`${increase}%`), true,
      'the native formatter appends its percent-sign literal after the increase');
  }

  const unknownJobLabel = nativeArchivePersonalHistoryRecord({ re: [777, 12, 29, 7, 5] });
  assert.equal(unknownJobLabel?.nativeJobType, 7,
    'the archive adapter preserves the native job integer even when the text label is unknown');
  assert.equal(nativePersonHistoryDisplay(unknownJobLabel), null,
    'unsupported job type labels stay uninterpreted by the local formatter');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [777, 12, 30, 2, -1] }), null,
    'a negative breakthrough increase is outside the confirmed tail shape');

  const event29 = nativeArchivePersonalHistoryRecord({ re: [777, 12, 29, 4, 5] });
  assert.equal(nativePersonHistoryDisplay({
    ...event29,
    nativeInputPayload: [12, 29, 4, 6],
  }), null, 'the decoded tail and native formatter input must agree');
  assert.equal(nativePersonHistoryDisplay({
    ...event29,
    nativeJobType: 5,
  }), null, 'duplicated decoded work fields must agree with the formatter payload');
});

test('renders sect breakthrough chance events from the synchronous history.re payload', () => {
  const cases = [
    [29, 4, 5, '第12年 Kelvin在採掘時產生了頓悟，突破成功率增加5%'],
    [30, 2, 10, '第12年 Kelvin在秘境探索時偶遇強敵，奮力破敵後頓悟，突破成功率增加10%'],
    [31, 6, 20, '第12年 Kelvin在煉器時偶食神果，突破機率增加20%'],
  ];
  for (const [eventId, nativeJobType, increase, expectedText] of cases) {
    const record = {
      eventId,
      relatedPersonId: 777,
      nativeYearKnown: true,
      nativeYear: 12,
      nativeJobType,
      breakthroughChanceIncrease: increase,
      payload: [eventId, 777, nativeJobType, increase],
      season: '第 13 年 1 月上旬',
    };
    const display = nativeSectBreakthroughChanceDisplay(record, {
      people: [{ id: 777, name: 'Kelvin', nativeOnStar: false }],
    });
    assert.equal(display?.text, expectedText);
    assert.equal(display?.yearSource,
      'root.ints["year"] read synchronously by history.re during root.addhistorya');
    assert.equal(display?.nativeOutputSegments.at(-1), '%');
  }

  const unknownJobLabel = nativeSectBreakthroughChanceDisplay({
    eventId: 29,
    relatedPersonId: 777,
    nativeYearKnown: true,
    nativeYear: 12,
    nativeJobType: 7,
    breakthroughChanceIncrease: 5,
    payload: [29, 777, 7, 5],
    season: '第 13 年 1 月上旬',
  });
  assert.equal(unknownJobLabel, null, 'unmapped jobt resources stay uninterpreted');
});

test('rebuilds event-51 and event-52 personal histories in native payload/name order', () => {
  const shared = {
    payloadOffset: 1,
    nativeYearKnown: true,
    nativeYear: 8,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 9 年 1 月上旬',
  };
  const people = [
    { id: 5, name: '掌門' },
    { id: 91, name: '新弟子' },
  ];
  const event51 = nativePersonHistoryDisplay({
    ...shared,
    eventId: 51,
    payload: [51, 24, 5],
    nativeInputPayload: [8, 51, 24, 5],
    age: 24,
    callerPersonId: 5,
  }, { people });
  assert.deepEqual(event51?.segments, ['第8年 24歲，拜入', '掌門', '門下']);
  assert.equal(event51?.text, '第8年 24歲，拜入掌門門下');
  assert.equal(event51?.callerPersonResolved, true);
  assert.equal(event51?.yearSource, 'native-root-ints-year-cache');

  const event52 = nativePersonHistoryDisplay({
    ...shared,
    eventId: 52,
    payload: [52, 5, 91],
    nativeInputPayload: [8, 52, 5, 91],
    callerPersonId: 5,
    newPersonId: 91,
  }, { people });
  assert.deepEqual(event52?.segments, [
    '第8年 名叫',
    '新弟子',
    '的年輕人聲稱自己曾受',
    '掌門',
    '的恩惠，拜入了他的門下',
  ]);
  assert.equal(event52?.text, event52?.segments.join(''));
  assert.equal(event52?.newPersonResolved, true);

  assert.equal(nativePersonHistoryDisplay({
    ...shared,
    eventId: 51,
    payload: [51, 24, 5],
    nativeInputPayload: [8, 51, 25, 5],
  }, { people }), null, 'a payload that differs from the formatter input is rejected');
  const missingPeople = nativePersonHistoryDisplay({
    ...shared,
    eventId: 52,
    payload: [52, 5, 91],
    nativeInputPayload: [8, 52, 5, 91],
  });
  assert.equal(missingPeople?.newPersonResolved, false);
  assert.equal(missingPeople?.segments[1], '');
});

test('rebuilds event-53 decline history in its exact five-segment order with the native year cache', () => {
  const display = nativePersonHistoryDisplay({
    eventId: 53,
    payload: [53, 5, 91],
    payloadOffset: 1,
    nativeYearKnown: true,
    nativeYear: 8,
    nativeInputPayload: [8, 53, 5, 91],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 9 年 1 月上旬',
  }, { people: [
    { id: 5, namel: '掌', namef: '門' },
    { id: 91, namel: '新', namef: '弟子' },
  ] });

  assert.deepEqual(display?.segments, [
    '第8年 名叫',
    '新弟子',
    '的年輕人聲稱自己曾受',
    '掌門',
    '的恩惠，希望拜入他的門下，掌門趕走了他',
  ]);
  assert.equal(display?.text, display?.segments.join(''));
  assert.equal(display?.yearSource, 'native-root-ints-year-cache');
  assert.equal(display?.callerPersonResolved, true);
  assert.equal(display?.createdPersonResolved, true);
  assert.deepEqual(display?.infoPersonReferences, [{ segmentIndex: 1, personId: 91 }]);
  assert.equal(nativePersonHistoryDisplay({
    eventId: 53,
    payload: [53, 5, 91],
    payloadOffset: 1,
    nativeYearKnown: true,
    nativeYear: 8,
    nativeInputPayload: [8, 53, 6, 91],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 9 年 1 月上旬',
  }), null, 'payload and native formatter input must match');
});

test('rebuilds accepted event-71 personal history with the native info token and child name', () => {
  const record = {
    eventId: 71,
    payload: [71, 777, 91],
    payloadOffset: 1,
    nativeYearKnown: true,
    nativeYear: 8,
    nativeInputPayload: [8, 71, 777, 91],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 9 年 1 月上旬',
  };
  const result = nativePersonHistoryDisplay(record, {
    people: [{ id: 91, namel: '青', namef: '蘅', nativeOnStar: true }],
  });

  assert.deepEqual(result?.segments, [
    '第8年 失踪多年之後，突然回到了宗門並產下一子',
    '青蘅',
  ]);
  assert.equal(result?.text, '第8年 失踪多年之後，突然回到了宗門並產下一子青蘅');
  assert.equal(result?.resourceKey, 'event0 + native-year(8) + event1 + eventt710 + info{91}');
  assert.equal(result?.childPersonResolved, true);
  assert.deepEqual(result?.infoPersonReferences, [{ segmentIndex: 1, personId: 91 }]);
  assert.equal(result?.yearSource, 'native-root-ints-year-cache');

  assert.equal(nativePersonHistoryDisplay({ ...record, payload: [71, 777, -1] }), null,
    'invalid child IDs are rejected');
  assert.equal(nativePersonHistoryDisplay({ ...record, nativeInputPayload: [8, 71, 777, 92] }), null,
    'the native formatter input must agree with the decoded payload');
  const missingChild = nativePersonHistoryDisplay(record);
  assert.equal(missingChild?.segments[1], '', 'the native info token resolves a missing person to an empty string');
  assert.equal(missingChild?.childPersonResolved, false);
});

test('renders event-59 sect history in native segment order with an optional compensation tail', () => {
  const source = { id: 21, name: '雲青' };
  const target = { id: 22, name: '玄機', nativeOnStar: true };
  const record = {
    eventId: 59,
    relatedPersonId: target.id,
    sourcePersonId: source.id,
    targetPersonId: target.id,
    compensationAmount: 100,
    compensationDisplayFlag: 1,
    payload: [59, 4, source.id, target.id, 100, 1],
    season: '第 2 年 1 月上旬',
  };
  const display = nativeSectGuestEvent59Display(record, { people: [source, target] });
  assert.deepEqual(display?.segments, [
    '第2年 出身 妙音門的',
    '雲青',
    '打上山門，聲稱',
    '玄機★',
    '對其始亂終棄並拿出了證據，為了維護和出身 妙音門的關係，不得不賠償了對方100萬靈石',
  ]);
  assert.equal(display?.text, display?.segments.join(''));
  assert.equal(display?.sourcePersonResolved, true);
  assert.equal(display?.targetPersonResolved, true);

  const staleCacheDisplay = nativeSectGuestEvent59Display({
    ...record,
    nativeYear: 1,
    nativeYearKnown: true,
    season: '第 2 年 1 月上旬',
  }, { people: [source, target] });
  assert.match(staleCacheDisplay?.text, /^第1年/);
  assert.match(staleCacheDisplay?.resourceKey, /^event0 \+ native-year\(1\) \+ event1/);
  assert.equal(staleCacheDisplay?.yearSource, 'native-root-ints-year-cache');

  const noPaymentTail = nativeSectGuestEvent59Display({
    ...record,
    compensationAmount: 80,
    compensationDisplayFlag: 0,
    payload: [59, 4, source.id, target.id, 80, 0],
  }, { people: [source, target] });
  assert.deepEqual(noPaymentTail?.segments, ['第2年 出身 妙音門的', '雲青', '打上山門，聲稱', '玄機★']);
  assert.equal(noPaymentTail?.compensationText, null);
});

test('event-59 sect formatter rejects mismatched writer metadata and unknown family tokens', () => {
  const record = {
    eventId: 59, relatedPersonId: 22, sourcePersonId: 21, targetPersonId: 22,
    compensationAmount: 80, compensationDisplayFlag: 0,
    payload: [59, 4, 21, 22, 80, 0], season: '第 2 年 1 月上旬',
  };
  assert.equal(nativeSectGuestEvent59Display({ ...record, targetPersonId: 21 }), null);
  assert.equal(nativeSectGuestEvent59Display({
    ...record,
    payload: [59, 999, 21, 22, 80, 0],
  }), null);
});

test('renders event-60 guest demonic-fall history from the pre-change family and info token', () => {
  const guest = { id: 31, name: '雲青', nativeOnStar: true };
  const record = {
    eventId: 60,
    relatedPersonId: guest.id,
    fami: 4,
    payload: [60, 4, guest.id],
    nativeYear: 7,
    nativeYearKnown: true,
    season: '第 8 年 2 月中旬',
  };
  const display = nativeSectGuestEvent60Display(record, { people: [guest] });
  assert.deepEqual(display?.segments, [
    '第7年 出身 妙音門的',
    '雲青',
    '無法突破心魔，墮為魔修，正氣盟發布了他的懸賞令',
  ]);
  assert.equal(display?.text, display?.segments.join(''));
  assert.equal(display?.familyCode, 4);
  assert.equal(display?.personResolved, true);
  assert.deepEqual(display?.infoPersonReferences, [{ segmentIndex: 1, personId: guest.id }]);
  assert.equal(display?.yearSource, 'native-root-ints-year-cache');

  const unresolved = nativeSectGuestEvent60Display(record);
  assert.equal(unresolved?.segments[1], '', 'the native info token resolves a missing person to empty text');
  assert.equal(unresolved?.personResolved, false);
  assert.equal(nativeSectGuestEvent60Display({ ...record, fami: 7 }), null,
    'family metadata must match the pre-change payload');
  assert.equal(nativeSectGuestEvent60Display({ ...record, relatedPersonId: 99 }), null,
    'related-person metadata must match the payload');
  assert.equal(nativeSectGuestEvent60Display({ ...record, payload: [60, 999, guest.id] }), null,
    'unknown family resources stay unresolved');
});

test('renders the verified five-segment event-56 injury history with name and info token rules', () => {
  const victim = { id: 31, name: '雲青', nativeOnStar: true };
  const attacker = { id: 32, name: '玄機', nativeOnStar: true };
  const record = {
    eventId: 56,
    relatedPersonId: victim.id,
    targetPersonId: victim.id,
    sourcePersonId: attacker.id,
    fami: 4,
    payload: [56, victim.id, 4, attacker.id],
    nativeYear: 7,
    nativeYearKnown: true,
    season: '第 8 年 2 月中旬',
  };
  const result = nativeSectGuestEvent56Display(record, { people: [victim, attacker] });

  assert.deepEqual(NATIVE_HISTORY_RESOURCE_CANDIDATES['56']?.map(({ key, text }) => ({ key, text })), [
    { key: 'eventt560', text: '被' },
    { key: 'eventt561', text: '設計陷害，身受重傷' },
  ]);
  assert.deepEqual(result?.segments, [
    '第7年 ',
    '雲青★',
    '被出身 妙音門的',
    '玄機',
    '設計陷害，身受重傷',
  ]);
  assert.equal(result?.text, result?.segments.join(''));
  assert.equal(result?.resourceKey, 'event0 + captured-year(7) + event1 + name{31} + eventt560 + fami + fami4 + de + info{32} + eventt561');
  assert.equal(result?.victimPersonResolved, true);
  assert.equal(result?.attackerPersonResolved, true);
  assert.deepEqual(result?.infoPersonReferences, [{ segmentIndex: 3, personId: attacker.id }]);
  assert.equal(result?.yearSource, 'native-root-ints-year-cache');

  const missingReferences = nativeSectGuestEvent56Display(record);
  assert.deepEqual(missingReferences?.segments.slice(1, 4), ['', '被出身 妙音門的', '']);
  assert.equal(missingReferences?.victimPersonResolved, false);
  assert.equal(missingReferences?.attackerPersonResolved, false);
  assert.equal(nativeSectGuestEvent56Display({ ...record, fami: 8 }), null,
    'the attacker family metadata must agree with the formatter payload');
  assert.equal(nativeSectGuestEvent56Display({ ...record, payload: [56, victim.id, 4, attacker.id, 99] }), null,
    'event 56 requires the four-field native payload');
});

test('renders the verified seven-segment event-58 unrequited-love sect history', () => {
  const selectedPerson = { id: 41, name: '雲青', nativeOnStar: true };
  const expiringPerson = {
    id: 42,
    nativeNameParts: { namel: '陸', namef: '知遠' },
    name: '錯誤顯示值',
    nativeOnStar: true,
  };
  const record = {
    eventId: 58,
    relatedPersonId: selectedPerson.id,
    targetPersonId: selectedPerson.id,
    sourcePersonId: expiringPerson.id,
    fami: 4,
    payload: [58, selectedPerson.id, 4, expiringPerson.id],
    nativeYear: 7,
    nativeYearKnown: true,
    season: '第 8 年 2 月中旬',
  };
  const result = nativeSectGuestEvent58Display(record, { people: [selectedPerson, expiringPerson] });

  assert.deepEqual(result?.segments, [
    '第7年 ',
    '雲青★',
    '對妙音門的',
    '陸知遠',
    '一往情深，奈何落花有意流水無情，',
    '雲青★',
    '黯然神傷，突破率降低5%',
  ]);
  assert.equal(result?.text, result?.segments.join(''));
  assert.equal(result?.resourceKey,
    'event0 + captured-year(7) + event1 + name{41} + eventt580 + fami{4} + de + info{42} + eventt581 + name{41} + eventt582');
  assert.deepEqual(result?.namePersonReferences, [
    { segmentIndex: 1, personId: selectedPerson.id },
    { segmentIndex: 5, personId: selectedPerson.id },
  ]);
  assert.deepEqual(result?.infoPersonReferences, [{ segmentIndex: 3, personId: expiringPerson.id }]);
  assert.equal(result?.selectedPersonResolved, true);
  assert.equal(result?.expiringPersonResolved, true);
  assert.equal(result?.yearSource, 'native-root-ints-year-cache');

  const unresolved = nativeSectGuestEvent58Display(record);
  assert.deepEqual(unresolved?.segments.slice(1, 6), ['', '對妙音門的', '', '一往情深，奈何落花有意流水無情，', '']);
  assert.equal(unresolved?.selectedPersonResolved, false);
  assert.equal(unresolved?.expiringPersonResolved, false);
  assert.equal(nativeSectGuestEvent58Display({ ...record, fami: 8 }), null,
    'family metadata must agree with the native payload');
  assert.equal(nativeSectGuestEvent58Display({ ...record, payload: [58, selectedPerson.id, 4, expiringPerson.id, 99] }), null,
    'event 58 requires its four-field native payload');
});

test('renders the six native event-57 sect slots and rejects malformed equipment references', () => {
  const infoPerson = { id: 1, nativeNameParts: { namel: '林', namef: '知微' } };
  const namedPerson = { id: 3, nativeNameParts: { namel: '沈', namef: '長青' }, nativeOnStar: true };
  const equipment = { categoryId: 0, nativeId: 31, _name: '霜華劍' };
  const record = {
    eventId: 57,
    relatedPersonId: 2,
    payload: [57, 2, infoPerson.id, namedPerson.id, equipment.categoryId, equipment.nativeId],
    nativeYear: 8,
    nativeYearKnown: true,
    season: '第 8 年 3 月下旬',
  };

  const display = nativeSectEvent57Display(record, {
    people: [infoPerson, namedPerson],
    equipment: [equipment],
  });
  assert.deepEqual(display?.segments, [
    '第8年 修真世家的',
    '林知微',
    '對',
    '沈長青★',
    '心生好感，贈送了法寶',
    '霜華劍',
  ]);
  assert.equal(display?.text, display?.segments.join(''));
  assert.deepEqual(display?.nativeOutputSegments, display?.segments);
  assert.equal(display?.resourceKey,
    "event0 + root.ints['year'] + event1 + fami{2} + de + info{1} + eventt550 + name{3} + eventt551 + equip0_31");
  assert.equal(display?.infoPersonResolved, true);
  assert.equal(display?.namePersonResolved, true);
  assert.equal(display?.equipmentResolved, true);
  assert.equal(display?.yearSource, 'native-root-ints-year-cache');

  for (const familyCode of [-1, 7]) {
    const boundary = nativeSectEvent57Display({ ...record, payload: [57, 2, familyCode, 3, 0, 31] }, {
      people: [infoPerson, namedPerson], equipment: [equipment],
    });
    assert.ok(boundary, `native family code ${familyCode} is within the writer domain`);
  }

  assert.equal(nativeSectEvent57Display({ ...record, relatedPersonId: 99 }, {
    people: [infoPerson, namedPerson], equipment: [equipment],
  }), null, 'related-person metadata must agree with payload[1]');
  for (const invalidFamilyCode of [-2, 8]) {
    assert.equal(nativeSectEvent57Display({
      ...record, payload: [57, 2, invalidFamilyCode, 3, 0, 31],
    }, { people: [infoPerson, namedPerson], equipment: [equipment] }), null,
    'family codes outside the pinned writer domain stay unresolved');
  }
  assert.equal(nativeSectEvent57Display({
    ...record, payload: [57, 2, 1, -1, 0, 31],
  }, { people: [infoPerson, namedPerson], equipment: [equipment] }), null,
  'negative person IDs stay unresolved');
  assert.equal(nativeSectEvent57Display({ ...record, payload: [57, 2, 1, 3, 5, 31] }, {
    people: [infoPerson, namedPerson], equipment: [equipment],
  }), null, 'equipment categories outside the five native slots stay unresolved');
  assert.equal(nativeSectEvent57Display(record, {
    people: [infoPerson, namedPerson], equipment: [equipment, { ...equipment }],
  }), null, 'ambiguous equipment identity must not render a guessed name');
});

test('renders the verified five-segment event-58 unrequited-love personal history', () => {
  const selectedPerson = { id: 41, name: '雲青', nativeOnStar: true };
  const expiringPerson = {
    id: 42,
    nativeNameParts: { namel: '陸', namef: '知遠' },
    name: '錯誤顯示值',
    nativeOnStar: true,
  };
  const record = {
    eventId: 58,
    payload: [58, selectedPerson.id, 4, expiringPerson.id],
    nativeInputPayload: [7, 58, selectedPerson.id, 4, expiringPerson.id],
    payloadOffset: 1,
    nativeYear: 7,
    nativeYearKnown: true,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 8 年 2 月中旬',
  };

  const display = nativePersonHistoryDisplay(record, { people: [selectedPerson, expiringPerson] });
  assert.deepEqual(NATIVE_HISTORY_RESOURCE_CANDIDATES['58']?.map(({ key, text }) => ({ key, text })), [
    { key: 'eventt580', text: '對' },
    { key: 'eventt581', text: '一往情深，奈何落花有意流水無情，' },
    { key: 'eventt582', text: '黯然神傷，突破率降低5%' },
  ]);
  assert.deepEqual(display?.segments, [
    '第7年 ',
    '雲青★',
    '對妙音門的',
    '陸知遠',
    '一往情深，奈何落花有意流水無情，黯然神傷，突破率降低5%',
  ]);
  assert.equal(display?.text, display?.segments.join(''));
  assert.equal(display?.resourceKey, 'event0 + captured-year(7) + event1 + name{41} + eventt580 + fami{4} + de + info{42} + eventt581 + eventt582');
  assert.equal(display?.selectedPersonResolved, true);
  assert.equal(display?.expiringPersonResolved, true);
  assert.deepEqual(display?.namePersonReferences, [{ segmentIndex: 1, personId: selectedPerson.id }]);
  assert.deepEqual(display?.infoPersonReferences, [{ segmentIndex: 3, personId: expiringPerson.id }]);
  assert.equal(display?.yearSource, 'native-root-ints-year-cache');

  const unresolved = nativePersonHistoryDisplay(record);
  assert.deepEqual(unresolved?.segments.slice(1, 4), ['', '對妙音門的', '']);
  assert.equal(unresolved?.selectedPersonResolved, false);
  assert.equal(unresolved?.expiringPersonResolved, false);
  assert.equal(nativePersonHistoryDisplay({ ...record, payload: [58, 41, 8, 42] }), null,
    'event 58 family codes outside the native table stay unresolved');
  assert.equal(nativePersonHistoryDisplay({ ...record, nativeInputPayload: [7, 58, 41, 4, 99] }), null,
    'the archived full payload must match the formatter payload');
  assert.equal(nativePersonHistoryDisplay({ ...record, payload: [58, 41, 4, 42, 99] }), null,
    'event 58 requires the four-field formatter payload');
  assert.equal(nativePersonHistoryDisplay({ ...record, payloadOffset: 0 }), null,
    'event 58 archive payload must exclude the year prefix');
});

test('reconstructs event-34 prompt slots with native name versus info token rules', () => {
  const source = {
    id: 42,
    nativeNameParts: { namel: '雲', namef: '青' },
    name: '錯誤顯示值',
    nativeOnStar: true,
    fami: 17,
  };
  const candidate = {
    id: 43,
    nativeNameParts: { namel: '陸', namef: '知遠' },
    name: '另一個錯誤值',
    nativeOnStar: true,
  };
  const event = { eventId: 34, sourceId: source.id, candidateId: candidate.id };
  const result = nativeGuestEvent34PromptDisplay(event, { people: [source, candidate] });

  assert.deepEqual(result?.segments, [
    '陸知遠★',
    '在遊歷時和十萬大山的',
    '雲青',
    '互通心意，意欲結為道侶，是否同意',
  ]);
  assert.equal(result?.text, '陸知遠★在遊歷時和十萬大山的雲青互通心意，意欲結為道侶，是否同意');
  assert.equal(result?.resourceKey,
    'name{43} + eventt340 + fami17 + de + info{42} + eventt342');
  assert.deepEqual(result?.choiceSegments, [
    { text: '陸知遠★', emphasis: true },
    { text: '在遊歷時和十萬大山的' },
    { text: '雲青', emphasis: true },
    { text: '互通心意，意欲結為道侶，是否同意' },
  ]);
  assert.equal(nativeGuestEvent34PromptDisplay({ ...event, sourceId: 999 }, { people: [candidate] }), null);
  assert.deepEqual(nativeGuestEvent34PromptDisplay(event, { people: [source, { ...candidate, fami: 999 }] }),
    result, 'family lookup uses the source family; candidate family does not affect the prompt');
});

test('reconstructs native event-69 sect return history with its captured year and three ordered segments', () => {
  const record = {
    eventId: 69,
    relatedPersonId: 21,
    payload: [69, 21],
    nativeYear: 5,
    nativeYearKnown: true,
    season: '第 8 年 2 月中旬',
  };
  const result = nativeSectEvent69ReturnDisplay(record, {
    people: [{ id: 21, name: '雲青', nativeOnStar: true }],
  });

  assert.deepEqual(result?.segments, [
    '第5年 ',
    '雲青★',
    '失蹤多年之後，突然又回到了宗門。無人知道其這些年經歷了什麼',
  ]);
  assert.equal(result?.text, result?.segments.join(''));
  assert.equal(result?.resourceKey, 'event0 + captured-year(5) + event1 + name{21} + eventt690');
  assert.equal(result?.personResolved, true);
  assert.equal(result?.yearSource, 'native-root-ints-year-cache');

  assert.equal(nativeSectEvent69ReturnDisplay({ ...record, relatedPersonId: 22 }), null);
  assert.equal(nativeSectEvent69ReturnDisplay({ ...record, payload: [69, -1] }), null);
  assert.equal(nativeSectEvent69ReturnDisplay({ ...record, nativeYear: 0x80000000 }), null);
});

test('reconstructs native event-69 personal history from the overwritten year payload', () => {
  const record = {
    eventId: 69,
    payloadOffset: 1,
    payload: [69],
    nativeYear: 5,
    nativeYearKnown: true,
    nativeInputPayload: [5, 69],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 8 年 2 月中旬',
  };
  const result = nativePersonHistoryDisplay(record);

  assert.deepEqual(result?.segments, [
    '第5年 ',
    '失蹤多年之後，突然又回到了宗門。無人知道其這些年經歷了什麼',
  ]);
  assert.equal(result?.text, result?.segments.join(''));
  assert.equal(result?.resourceKey, 'event0 + native-year(5) + event1 + eventt690');
  assert.equal(result?.yearSource, 'native-root-ints-year-cache');
  assert.equal(nativePersonHistoryDisplay({ ...record, nativeInputPayload: [4, 69] }), null);
  assert.equal(nativePersonHistoryDisplay({ ...record, nativeYearKnown: false }), null);
});

test('reconstructs native event-70 sect history with its captured year and ordered name tokens', () => {
  const record = {
    eventId: 70,
    relatedPersonId: 21,
    sourcePersonId: 22,
    payload: [70, 21, 22],
    nativeYear: 5,
    nativeYearKnown: true,
    season: '第 8 年 3 月下旬',
  };
  const result = nativeSectLostDiscipleReturnDisplay(record, {
    people: [
      { id: 21, name: '雲青' },
      { id: 22, name: '玄機', nativeOnStar: true },
    ],
  });

  assert.deepEqual(result?.segments, [
    '第5年 ',
    '雲青',
    '竟在魔域遇到了宗門失踪已久的弟子',
    '玄機★',
    '並將之帶回',
  ]);
  assert.equal(result?.text, result?.segments.join(''));
  assert.equal(result?.resourceKey, 'event0 + captured-year(5) + event1 + name{21} + eventt700 + name{22} + eventt701');
  assert.equal(result?.candidatePersonResolved, true);
  assert.equal(result?.sourcePersonResolved, true);
  assert.equal(result?.yearSource, 'native-root-ints-year-cache');

  assert.equal(nativeSectLostDiscipleReturnDisplay({ ...record, payload: [70, 22, 21] }), null);
  assert.equal(nativeSectLostDiscipleReturnDisplay({ ...record, sourcePersonId: 21 }), null);
  assert.equal(nativeSectLostDiscipleReturnDisplay({ ...record, payload: [70, -1, 22] }), null);
  assert.equal(nativeSectLostDiscipleReturnDisplay({ ...record, payload: [70, 21, 22, 23] }), null);
  assert.equal(nativeSectLostDiscipleReturnDisplay({ ...record, nativeYear: 0x80000000 }), null);
});

test('renders event-70 personal history with its stored event year and both name tokens', () => {
  const record = nativeArchivePersonalHistoryRecord({ re: [22, 5, 70, 21, 22] });
  const people = [
    { id: 21, name: '雲青' },
    { id: 22, name: '玄機', nativeOnStar: true },
  ];
  const result = nativePersonHistoryDisplay(record, { people });

  assert.deepEqual(result?.segments, [
    '第5年 ',
    '雲青',
    '竟在魔域遇到了宗門失踪已久的弟子',
    '玄機★',
    '並將之帶回',
  ]);
  assert.equal(result?.text, result?.segments.join(''));
  assert.equal(result?.resourceKey, 'event0 + captured-year(5) + event1 + name{21} + eventt700 + name{22} + eventt701');
  assert.equal(result?.yearSource, 'native-root-ints-year-cache');

  assert.equal(nativePersonHistoryDisplay({ ...record, nativeInputPayload: [4, 70, 21, 22] }, { people }), null);
  assert.equal(nativePersonHistoryDisplay({ ...record, historyPersonId: 21 }, { people }), null);
});

test('renders personal sect-master handover history from its verified one-segment formatter', () => {
  const candidate = NATIVE_HISTORY_RESOURCE_CANDIDATES['139'];
  assert.deepEqual(candidate?.map(({ key, text }) => ({ key, text })), [
    { key: 'eventt1390', text: '成為新的掌門' },
  ]);
  const entry = nativePersonHistoryDisplay({
    eventId: 139,
    payloadOffset: 1,
    payload: [139],
    nativeInputPayload: [0, 139],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 8 年 3 月下旬',
  });
  assert.deepEqual(entry, {
    eventId: 139,
    resourceKey: 'event0 + captured-year(8) + event1 + eventt1390',
    text: '第8年 成為新的掌門',
    segments: ['第8年 成為新的掌門'],
    nativeOutputSegments: ['第8年 成為新的掌門'],
    yearSource: 'prototype-calendar-captured-at-event',
    capturedSeason: '第 8 年 3 月下旬',
    timeSource: 'prototype-calendar-captured-at-event',
  });
});

test('keeps malformed sect-master handover history unresolved', () => {
  const base = {
    eventId: 139,
    payloadOffset: 1,
    payload: [139],
    nativeInputPayload: [0, 139],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 8 年 3 月下旬',
  };
  assert.equal(nativePersonHistoryDisplay({ ...base, nativeInputPayload: [0, 138] }), null);
  assert.equal(nativePersonHistoryDisplay({ ...base, payload: [139, 7] }), null);
  assert.equal(nativePersonHistoryDisplay({ ...base, payloadOffset: 0 }), null);
  assert.equal(nativePersonHistoryDisplay({ ...base, season: '日期未知' }), null);
});

test('renders the verified personal event-59 formatter with its conditional compensation slot', () => {
  const source = { id: 21, name: '雲青', nativeOnStar: true };
  const target = { id: 22, name: '玄機', nativeOnStar: true };
  const base = {
    eventId: 59,
    payloadOffset: 1,
    payload: [59, 4, source.id, target.id, 100, 1],
    nativeInputPayload: [8, 59, 4, source.id, target.id, 100, 1],
    nativeYearKnown: true,
    nativeYear: 8,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 8 年 1 月上旬',
  };
  const display = nativePersonHistoryDisplay(base, { people: [source, target] });
  assert.deepEqual(display?.segments, [
    '第8年 出身 妙音門的',
    '雲青',
    '打上山門，聲稱',
    '玄機★',
    '對其始亂終棄並拿出了證據，為了維護和出身 妙音門的關係，不得不賠償了對方100萬靈石',
  ]);
  assert.deepEqual(display?.nativeOutputSegments, display?.segments);
  assert.equal(display?.sourcePersonResolved, true);
  assert.equal(display?.targetPersonResolved, true);
  assert.equal(display?.yearSource, 'native-root-ints-year-cache');
  assert.match(display?.resourceKey, /^event0 \+ native-year\(8\) \+ event1/);

  const noPayment = nativePersonHistoryDisplay({
    ...base,
    payload: [59, 4, source.id, target.id, 80, 0],
    nativeInputPayload: [8, 59, 4, source.id, target.id, 80, 0],
  }, { people: [source, target] });
  assert.deepEqual(noPayment?.segments, [
    '第8年 出身 妙音門的', '雲青', '打上山門，聲稱', '玄機★',
  ]);
  assert.equal(noPayment?.compensationText, null);

  const staleCache = nativePersonHistoryDisplay({
    ...base,
    nativeYear: 7,
    nativeInputPayload: [7, 59, 4, source.id, target.id, 100, 1],
    season: '第 8 年 1 月上旬',
  }, { people: [source, target] });
  assert.match(staleCache?.text, /^第7年/);
  assert.equal(staleCache?.yearSource, 'native-root-ints-year-cache');
  assert.equal(nativePersonHistoryDisplay({
    ...base,
    nativeInputPayload: [7, 59, 4, source.id, target.id, 100, 1],
  }, { people: [source, target] }), null, 'known native year and raw formatter input must agree');
});

test('personal event-59 formatter rejects incomplete, mismatched, and unknown inputs', () => {
  const base = {
    eventId: 59,
    payloadOffset: 1,
    payload: [59, 4, 21, 22, 100, 1],
    nativeInputPayload: [8, 59, 4, 21, 22, 100, 1],
    nativeYearKnown: true,
    nativeYear: 8,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 8 年 1 月上旬',
  };
  assert.equal(nativePersonHistoryDisplay({ ...base, nativeInputPayload: [8, 60, 4, 21, 22, 100, 1] }), null);
  assert.equal(nativePersonHistoryDisplay({ ...base, nativeInputPayload: undefined }), null);
  assert.equal(nativePersonHistoryDisplay({ ...base, payload: [59, 4, 21, 22, 100, 2] }), null);
  assert.equal(nativePersonHistoryDisplay({ ...base, payload: [59, 999, 21, 22, 100, 1] }), null);
  assert.equal(nativePersonHistoryDisplay({ ...base, payloadOffset: 0 }), null);
  const nativeYearWithoutLocalSeason = nativePersonHistoryDisplay({ ...base, season: '日期未知' });
  assert.match(nativeYearWithoutLocalSeason?.text ?? '', /^第8年/,
    'the native root year cache remains authoritative when the local calendar label is unavailable');
  assert.equal(nativeYearWithoutLocalSeason?.yearSource, 'native-root-ints-year-cache');
});

test('renders personal event 12 with the captured native year and resolved book title', () => {
  const entry = nativePersonHistoryDisplay({
    eventId: 12,
    bookId: 19,
    nativeYear: 7,
    nativeYearKnown: true,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 7 年 2 月中旬',
  }, { books: [{ id: 19, name: '青雲劍訣' }] });

  assert.deepEqual(entry, {
    eventId: 12,
    resourceKey: 'event0 + native-year(7) + event1 + w1re + book{19}',
    text: '第7年 撰寫了青雲劍訣',
    segments: ['第7年 撰寫了', '青雲劍訣'],
    bookId: 19,
    bookNameResolved: true,
    yearSource: 'native-root-ints-year-cache',
    capturedSeason: '第 7 年 2 月中旬',
    timeSource: 'native-root-ints-year-cache',
  });
  assert.equal(nativePersonHistoryDisplay({
    eventId: 12, bookId: 19, nativeTimeValue: null, nativeTimeKnown: false, season: '第 7 年 2 月中旬',
  }, { books: [{ id: 19, name: '青雲劍訣' }] }), null, 'legacy records without a native year remain unresolved');
});

test('keeps unsupported variants and malformed personal-history records unresolved', () => {
  const base = { nativeTimeValue: null, nativeTimeKnown: false, season: '第 8 年 3 月下旬' };
  assert.equal(nativePersonHistoryDisplay({ ...base, eventId: 125 }), null,
    'event 125 needs its verified relation and source-person fields');
  assert.equal(nativePersonHistoryDisplay({ ...base, eventId: 93, nativeTimeKnown: true }), null);
  assert.equal(nativePersonHistoryDisplay({ ...base, eventId: 93, season: null }), null);
});

test('assembles the confirmed native event-2 death phrase with captured prototype year provenance', () => {
  assert.deepEqual(nativePersonHistoryDisplay({
    eventId: 2,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 8 年 3 月下旬',
  }), {
    eventId: 2,
    resourceKey: 'event0 + captured-year(8) + event1 + eventt20',
    text: '第8年 在和魔修的戰鬥中受傷過重，不幸隕落',
    segments: ['第', '8', '年 ', '在和魔修的戰鬥中受傷過重，不幸隕落'],
    nativeOutputSegments: ['第8年 在和魔修的戰鬥中受傷過重，不幸隕落'],
    yearSource: 'prototype-calendar-captured-at-event',
    capturedSeason: '第 8 年 3 月下旬',
    timeSource: 'prototype-calendar-captured-at-event',
  });
  assert.equal(nativePersonHistoryDisplay({
    eventId: 2,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '日期未知',
  }), null, 'a missing local year cannot reproduce the native date prefix');
});

test('assembles native legacy inheritance and no-heir histories through verified legacy/name tokens', () => {
  const people = [{ id: 7, name: '青蘅', nativeOnStar: true }];
  const legacies = [{ id: 41, name: '金拂塵法' }];
  const common = { nativeTimeValue: null, nativeTimeKnown: false, season: '第 8 年 3 月下旬' };

  assert.deepEqual(nativePersonHistoryDisplay({
    ...common, eventId: 17, heirPersonId: 7, legacyId: 41,
  }, { people, legacies }), {
    eventId: 17,
    resourceKey: 'event0 + captured-year(8) + event1 + eventt170 + legacy{41} + eventt171 + name{7}',
    text: '第8年 將金拂塵法傳承給了弟子青蘅★',
    segments: ['第8年 將', '金拂塵法', '傳承給了弟子', '青蘅★'],
    nativeOutputSegments: ['第8年 將', '金拂塵法', '傳承給了弟子', '青蘅★'],
    legacyId: 41,
    legacyNameResolved: true,
    heirPersonId: 7,
    heirPersonResolved: true,
    yearSource: 'prototype-calendar-captured-at-event',
    capturedSeason: '第 8 年 3 月下旬',
    timeSource: 'prototype-calendar-captured-at-event',
  });

  assert.deepEqual(nativePersonHistoryDisplay({
    ...common, eventId: 18, legacyId: 41,
  }, { legacies }), {
    eventId: 18,
    resourceKey: 'event0 + captured-year(8) + event1 + ieventt180 + legacy{41} + ieventt181',
    text: '第8年 沒有適合接受自己傳承金拂塵法的弟子，傳承斷絕',
    segments: ['第8年 沒有適合接受自己傳承', '金拂塵法', '的弟子，傳承斷絕'],
    nativeOutputSegments: ['第8年 沒有適合接受自己傳承', '金拂塵法', '的弟子，傳承斷絕'],
    legacyId: 41,
    legacyNameResolved: true,
    yearSource: 'prototype-calendar-captured-at-event',
    capturedSeason: '第 8 年 3 月下旬',
    timeSource: 'prototype-calendar-captured-at-event',
  });

  const missingLegacy = nativePersonHistoryDisplay({
    ...common, eventId: 18, legacyId: 99,
  });
  assert.equal(missingLegacy?.text, '第8年 沒有適合接受自己傳承不詳的弟子，傳承斷絕');
  assert.equal(missingLegacy?.legacyNameResolved, false, 'a missing native legacy key uses the verified 不詳 fallback');
  assert.equal(nativePersonHistoryDisplay({ ...common, eventId: 18, legacyId: 41 }, {
    legacies: [{ id: 41, name: '', cond: {} }],
  }), null, 'a present but incompletely mapped legacy record stays unresolved');
});

test('assembles the heir-side event-7 legacy transfer with native source-name and legacy tokens', () => {
  const result = nativePersonHistoryDisplay({
    eventId: 7,
    sourcePersonId: 4,
    legacyId: 41,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 8 年 3 月下旬',
  }, {
    people: [{ id: 4, name: '青蘅' }],
    legacies: [{ id: 41, name: '金拂塵法' }],
  });

  assert.deepEqual(result, {
    eventId: 7,
    resourceKey: 'event0 + captured-year(8) + event1 + ieventt70 + name{4} + ieventt71 + legacy{41}',
    text: '第8年 獲得了師尊青蘅的傳承金拂塵法',
    segments: ['第8年 獲得了師尊', '青蘅', '的傳承', '金拂塵法'],
    nativeOutputSegments: ['第8年 獲得了師尊', '青蘅', '的傳承', '金拂塵法'],
    sourcePersonId: 4,
    sourcePersonResolved: true,
    legacyId: 41,
    legacyNameResolved: true,
    yearSource: 'prototype-calendar-captured-at-event',
    capturedSeason: '第 8 年 3 月下旬',
    timeSource: 'prototype-calendar-captured-at-event',
  });

  const fallback = nativePersonHistoryDisplay({
    eventId: 7,
    sourcePersonId: 99,
    legacyId: 999,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 8 年 3 月下旬',
  });
  assert.equal(fallback?.text, '第8年 獲得了師尊的傳承不詳');
  assert.equal(fallback?.sourcePersonResolved, false);
  assert.equal(fallback?.legacyNameResolved, false);
});

test('assembles native event-125 relationship, source-name, and tail segments in order', () => {
  const record = {
    eventId: 125,
    relationCode: 3,
    sourcePersonId: 7,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 8 年 3 月下旬',
  };
  const people = [{ id: 7, namel: '青', namef: '蘅', nativeOnStar: true }];

  assert.deepEqual(nativePersonHistoryDisplay(record, { people }), {
    eventId: 125,
    resourceKey: 'eventt1250 + relation3 + name{7} + eventt1251',
    text: '因道侶青蘅★被逐出師門，心境動搖，突破成功率-5%',
    segments: ['因', '道侶', '青蘅★', '被逐出師門，心境動搖，突破成功率-5%'],
    relationCode: 3,
    sourcePersonId: 7,
    sourcePersonResolved: true,
    capturedSeason: '第 8 年 3 月下旬',
    timeSource: 'prototype-calendar-captured-at-event',
  });

});

test('archive mode includes the saved year in personal relationship formatter output', () => {
  const people = new Map([[7, { id: 7, namel: '青', namef: '蘅', nativeOnStar: true }]]);
  const base = {
    relationCode: 3,
    sourcePersonId: 7,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 1234 年',
  };
  const relationDeath = nativePersonHistoryDisplay({ ...base, eventId: 47 }, {
    people,
    includeYearPrefix: true,
  });
  assert.equal(relationDeath?.text, '第1234年 因道侶青蘅★隕落，心境動搖，修為掉落一個小境界');
  assert.deepEqual(relationDeath?.nativeOutputSegments, [
    '第1234年 因道侶', '青蘅★', '隕落，心境動搖，修為掉落一個小境界',
  ]);

  const cachedYearRelationDeath = nativePersonHistoryDisplay({
    ...base, eventId: 47, nativeYear: 10, nativeYearKnown: true,
  }, { people, includeYearPrefix: true });
  assert.equal(cachedYearRelationDeath?.text,
    '第10年 因道侶青蘅★隕落，心境動搖，修為掉落一個小境界');
  assert.equal(cachedYearRelationDeath?.yearSource, 'native-root-ints-year-cache');

  const expelled = nativePersonHistoryDisplay({ ...base, eventId: 125 }, {
    people,
    includeYearPrefix: true,
  });
  assert.equal(expelled?.text, '第1234年 因道侶青蘅★被逐出師門，心境動搖，突破成功率-5%');
  assert.deepEqual(expelled?.nativeOutputSegments, [
    '第1234年 因道侶', '青蘅★', '被逐出師門，心境動搖，突破成功率-5%',
  ]);
  assert.match(expelled?.resourceKey ?? '', /^event0 \+ captured-year\(1234\) \+ event1 \+/);
});

test('uses only native event-125 relation labels and the native empty-name fallback', () => {
  const relationLabels = new Map([
    [-1, '心愛之人'], [0, '師尊'], [1, '父親'], [2, '母親'],
    [3, '道侶'], [4, '弟子'], [5, '子嗣'],
  ]);
  for (const [relationCode, label] of relationLabels) {
    const result = nativePersonHistoryDisplay({
      eventId: 125,
      relationCode,
      sourcePersonId: 88,
      nativeTimeValue: null,
      nativeTimeKnown: false,
      season: '第 8 年 3 月下旬',
    });
    assert.equal(result?.text, `因${label}被逐出師門，心境動搖，突破成功率-5%`);
    assert.equal(result?.sourcePersonResolved, false);
  }
  assert.equal(nativePersonHistoryDisplay({
    eventId: 125,
    relationCode: 6,
    sourcePersonId: 88,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 8 年 3 月下旬',
  }), null, 'unknown relation keys stay unresolved');
});

test('assembles native death and departure relationship histories from pinned resource segments', () => {
  const people = [{ id: 7, name: '青蘅', nativeOnStar: true }];
  const expected = new Map([
    [47, {
      key: 'eventt470 + relation3 + name{7} + eventt471 + eventt472',
      text: '因道侶青蘅★隕落，心境動搖，修為掉落一個小境界',
      nativeOutputSegments: ['因道侶', '青蘅★', '隕落，心境動搖，修為掉落一個小境界'],
    }],
    [48, {
      key: 'eventt470 + relation3 + name{7} + eventt471 + eventt480',
      text: '因道侶青蘅★隕落，心境動搖，突破成功率減少10%',
      nativeOutputSegments: ['因道侶', '青蘅★', '隕落，心境動搖，突破成功率減少10%'],
    }],
    [49, {
      key: 'eventt470 + relation3 + name{7} + eventt471 + eventt490',
      text: '因道侶青蘅★隕落，傷心至極後大徹大悟，突破成功率增加30%',
      nativeOutputSegments: ['因道侶', '青蘅★', '隕落，傷心至極後大徹大悟，突破成功率增加30%'],
    }],
    [68, {
      key: 'eventt680 + relation3 + name{7} + eventt681',
      text: '因道侶青蘅★不知所踪，心境動搖，突破成功率-10%',
      nativeOutputSegments: ['因道侶', '青蘅★', '不知所踪，心境動搖，突破成功率-10%'],
    }],
  ]);

  for (const [eventId, value] of expected) {
    const result = nativePersonHistoryDisplay({
      eventId,
      relationCode: 3,
      sourcePersonId: 7,
      nativeTimeValue: null,
      nativeTimeKnown: false,
      season: '第 8 年 3 月下旬',
    }, { people });
    assert.equal(result?.resourceKey, value.key);
    assert.equal(result?.text, value.text);
    assert.deepEqual(result?.nativeOutputSegments, value.nativeOutputSegments);
    assert.equal(result?.sourcePersonResolved, true);
  }
});

test('relationship history branches reject unknown relations and malformed source IDs', () => {
  for (const eventId of [47, 48, 49, 68]) {
    const base = {
      eventId, relationCode: 99, sourcePersonId: 7,
      nativeTimeValue: null, nativeTimeKnown: false, season: '第 8 年 3 月下旬',
    };
    assert.equal(nativePersonHistoryDisplay(base), null);
    assert.equal(nativePersonHistoryDisplay({ ...base, relationCode: 3, sourcePersonId: -1 }), null);
  }
});

test('reconstructs native event-12 segment order and resolves the author star and book title', () => {
  assert.deepEqual(nativeSectBookWrittenDisplay(record, {
    people: [{ id: 7, name: '青蘅', nativeOnStar: true }],
    books: [{ id: 19, name: '青蘅問道篇卷貳' }],
  }), {
    eventId: 12,
    authorId: 7,
    bookId: 19,
    capturedSeason: '第 8 年 3 月下旬',
    yearSegment: '第8年 ',
    authorSegment: '青蘅★',
    actionSegment: '撰寫了',
    bookSegment: '青蘅問道篇卷貳',
    yearSource: 'prototype-calendar-captured-at-event',
  });
});

test('uses the cached native year when it differs from the locally captured calendar label', () => {
  const result = nativeSectBookWrittenDisplay({
    ...record,
    season: '第 8 年 3 月下旬',
    nativeYear: 7,
    nativeYearKnown: true,
  });
  assert.equal(result.yearSegment, '第7年 ');
  assert.equal(result.yearSource, 'native-root-ints-year-cache');
  assert.equal(result.capturedSeason, '第 8 年 3 月下旬');
});

test('uses native missing-key fallbacks and leaves unavailable year unknown', () => {
  const result = nativeSectBookWrittenDisplay({ ...record, season: '日期未核實' });
  assert.equal(result.yearSegment, null);
  assert.equal(result.authorSegment, '');
  assert.equal(result.bookSegment, '不詳');
});

test('preserves native censor output for author names and book titles', () => {
  const result = nativeSectBookWrittenDisplay(record, {
    people: [{ id: 7, name: '习近平', nativeOnStar: true }],
    books: [{ id: 19, name: '法轮功' }],
  });
  assert.equal(result.authorSegment, '习近平★');
  assert.equal(result.bookSegment, '法轮功');
});

test('rejects malformed or mismatched sect event-12 records', () => {
  assert.equal(nativeSectBookWrittenDisplay({ ...record, payload: [12, 8, 19] }), null);
  assert.equal(nativeSectBookWrittenDisplay({ ...record, bookId: 20 }), null);
  assert.equal(nativeSectBookWrittenDisplay({ ...record, payload: [105, 7, 19] }), null);
});

test('reconstructs no-master championship event 15 as one native segment', () => {
  const event = {
    eventId: 15,
    payload: [15],
    season: '第 8 年 3 月下旬',
    nativeYear: 7,
    nativeYearKnown: true,
  };
  const result = nativeSectChampionshipNoMasterDisplay(event);
  assert.deepEqual(result?.segments, ['第7年 舉辦了門派大比，未能選拔出足夠傑出的弟子']);
  assert.equal(result?.text, '第7年 舉辦了門派大比，未能選拔出足夠傑出的弟子');
  assert.equal(result?.yearSource, 'native-root-ints-year-cache');
  const localYear = nativeSectChampionshipNoMasterDisplay({
    ...event, nativeYear: null, nativeYearKnown: false,
  });
  assert.equal(localYear?.segments[0], '第8年 舉辦了門派大比，未能選拔出足夠傑出的弟子');
  assert.equal(localYear?.yearSource, 'prototype-calendar-captured-at-event');
  assert.equal(nativeSectChampionshipNoMasterDisplay({ ...event, payload: [15, 21] }), null);
  assert.equal(nativeSectChampionshipNoMasterDisplay({ ...event, eventId: 16 }), null);
});

test('reconstructs selected-candidate championship event 14 in native five-segment order', () => {
  const event = {
    eventId: 14,
    relatedPersonId: 21,
    masterPersonId: 5,
    payload: [14, 21, 5],
    season: '第 8 年 3 月下旬',
    nativeYear: 7,
    nativeYearKnown: true,
  };
  const result = nativeSectChampionshipCandidateDisplay(event, {
    people: [
      { id: 5, name: '師尊' },
      { id: 21, name: '青蘅', nativeOnStar: true },
    ],
  });
  assert.deepEqual(result?.segments, [
    '第7年 舉辦了門派大比，',
    '青蘅★',
    '在大比中脫穎而出，拜入',
    '師尊',
    '門下',
  ]);
  assert.equal(result?.text, '第7年 舉辦了門派大比，青蘅★在大比中脫穎而出，拜入師尊門下');
  assert.equal(result?.yearSource, 'native-root-ints-year-cache');
  assert.equal(result?.relatedPersonResolved, true);
  assert.equal(result?.masterPersonResolved, true);
  assert.equal(nativeSectChampionshipCandidateDisplay({ ...event, relatedPersonId: 9 }), null);
  assert.equal(nativeSectChampionshipCandidateDisplay({ ...event, payload: [14, -1, 5] }), null);
});

test('reconstructs selected-master championship event 16 in native five-segment order', () => {
  const event = {
    eventId: 16,
    relatedPersonId: 21,
    masterPersonId: 5,
    payload: [16, 5, 21],
    season: '第 8 年 3 月下旬',
    nativeYear: 7,
    nativeYearKnown: true,
  };
  const result = nativeSectChampionshipGiftDisplay(event, {
    people: [
      { id: 5, name: '師尊' },
      { id: 21, name: '青蘅', nativeOnStar: true },
    ],
  });
  assert.deepEqual(result?.segments, [
    '第7年 ',
    '師尊',
    '從自己的儲物袋中挑選了合適的法寶送給新弟子',
    '青蘅★',
    '作為見面禮',
  ]);
  assert.equal(result?.text, '第7年 師尊從自己的儲物袋中挑選了合適的法寶送給新弟子青蘅★作為見面禮');
  assert.equal(result?.masterPersonResolved, true);
  assert.equal(result?.relatedPersonResolved, true);
  assert.equal(nativeSectChampionshipGiftDisplay({ ...event, payload: [16, -1, 21] }), null);
  const unresolved = nativeSectChampionshipGiftDisplay(event);
  assert.equal(unresolved?.segments[1], '');
  assert.equal(unresolved?.segments[3], '');
  assert.equal(unresolved?.masterPersonResolved, false);
});

test('reconstructs event-52 sect history in native five-segment order and uses native info/name token behavior', () => {
  const caller = { id: 7, namel: '青', namef: '蘅', nativeOnStar: true };
  const created = { id: 21, namel: '少', namef: '年', nativeOnStar: true };
  const event = {
    eventId: 52,
    relatedPersonId: 7,
    payload: [52, 7, 21],
    season: '第 8 年 3 月下旬',
    nativeYear: 7,
    nativeYearKnown: true,
  };
  const result = nativeSectAutoRecruitmentAcceptanceDisplay(event, { people: [caller, created] });
  assert.deepEqual(result?.segments, [
    '第7年 名叫',
    '少年',
    '的年輕人聲稱自己曾受',
    '青蘅★',
    '的恩惠，拜入了他的門下',
  ]);
  assert.equal(result?.text, '第7年 名叫少年的年輕人聲稱自己曾受青蘅★的恩惠，拜入了他的門下');
  assert.equal(result?.yearSource, 'native-root-ints-year-cache');
  assert.equal(result?.createdPersonResolved, true);
  assert.equal(result?.callerPersonResolved, true);

  const localYear = nativeSectAutoRecruitmentAcceptanceDisplay({
    ...event, nativeYear: null, nativeYearKnown: false,
  }, { people: [caller, created] });
  assert.equal(localYear?.segments[0], '第8年 名叫');
  assert.equal(localYear?.yearSource, 'prototype-calendar-captured-at-event');
  assert.equal(nativeSectAutoRecruitmentAcceptanceDisplay({ ...event, payload: [52, 7, -1] }), null);
  assert.equal(nativeSectAutoRecruitmentAcceptanceDisplay({ ...event, relatedPersonId: 8 }), null);
  assert.equal(nativeSectAutoRecruitmentAcceptanceDisplay({ ...event, eventId: 53 }), null);
});

test('reconstructs event-53 sect history in native five-segment order and uses native name token behavior', () => {
  const caller = { id: 7, namel: '青', namef: '蘅', nativeOnStar: true };
  const created = { id: 21, namel: '少', namef: '年', nativeOnStar: true };
  const event = {
    eventId: 53,
    relatedPersonId: 7,
    payload: [53, 7, 21],
    season: '第 8 年 3 月下旬',
    nativeYear: 7,
    nativeYearKnown: true,
  };
  const result = nativeSectAutoRecruitmentDeclineDisplay(event, { people: [caller, created] });
  assert.deepEqual(result?.segments, [
    '第7年 名叫',
    '少年',
    '的年輕人聲稱自己曾受',
    '青蘅★',
    '的恩惠，希望拜入他的門下，掌門趕走了他',
  ]);
  assert.equal(result?.text, '第7年 名叫少年的年輕人聲稱自己曾受青蘅★的恩惠，希望拜入他的門下，掌門趕走了他');
  assert.equal(result?.yearSource, 'native-root-ints-year-cache');
  assert.equal(result?.createdPersonResolved, true);
  assert.equal(result?.callerPersonResolved, true);

  const localYear = nativeSectAutoRecruitmentDeclineDisplay({
    ...event, nativeYear: null, nativeYearKnown: false,
  }, { people: [caller, created] });
  assert.equal(localYear?.segments[0], '第8年 名叫');
  assert.equal(localYear?.yearSource, 'prototype-calendar-captured-at-event');
  assert.equal(nativeSectAutoRecruitmentDeclineDisplay({ ...event, payload: [53, 7, -1] }), null);
  assert.equal(nativeSectAutoRecruitmentDeclineDisplay({ ...event, relatedPersonId: 8 }), null);
  assert.equal(nativeSectAutoRecruitmentDeclineDisplay({ ...event, eventId: 52 }), null);
});

test('reconstructs native death-fly sect event 19 segment order and both person names', () => {
  const result = nativeSectDeathFlyDisplay({
    eventId: 19,
    relatedPersonId: 7,
    heirPersonId: 8,
    payload: [19, 7, 8],
    season: '第 8 年 3 月下旬',
  }, {
    people: [
      { id: 7, name: '青蘅', nativeOnStar: true },
      { id: 8, name: '明夜' },
    ],
  });
  assert.deepEqual(result, {
    eventId: 19,
    resourceKey: 'event0 + captured-year(8) + event1 + name{7} + eventt190 + name{8}',
    text: '第8年 青蘅★的法寶被傳給了他的首徒明夜',
    segments: ['第8年 ', '青蘅★', '的法寶被傳給了他的首徒', '明夜'],
    nativeOutputSegments: ['第8年 ', '青蘅★', '的法寶被傳給了他的首徒', '明夜'],
    deceasedPersonId: 7,
    deceasedPersonResolved: true,
    heirPersonId: 8,
    heirPersonResolved: true,
    capturedSeason: '第 8 年 3 月下旬',
    yearSource: 'prototype-calendar-captured-at-event',
    timeSource: 'prototype-calendar-captured-at-event',
  });
});

test('reconstructs personal death-fly events 19 and 20 from their writer-specific payloads', () => {
  const base = { nativeTimeValue: null, nativeTimeKnown: false, season: '第8年' };
  const event19 = nativePersonHistoryDisplay({
    ...base,
    eventId: 19,
    payload: [19, 8],
    heirPersonId: 8,
  }, { people: new Map([[8, { id: 8, namel: '明', namef: '夜', nativeOnStar: true }]]) });
  assert.deepEqual(event19, {
    eventId: 19,
    resourceKey: 'event0 + captured-year(8) + event1 + ieventt190 + name{8}',
    text: '第8年 儲物袋裡的法寶被傳給了他的首徒明夜★',
    segments: ['第8年 儲物袋裡的法寶被傳給了他的首徒', '明夜★'],
    nativeOutputSegments: ['第8年 儲物袋裡的法寶被傳給了他的首徒', '明夜★'],
    heirPersonId: 8,
    heirPersonResolved: true,
    yearSource: 'prototype-calendar-captured-at-event',
    capturedSeason: '第8年',
    timeSource: 'prototype-calendar-captured-at-event',
  });

  const event20 = nativePersonHistoryDisplay({ ...base, eventId: 20, payload: [20] });
  assert.deepEqual(event20, {
    eventId: 20,
    resourceKey: 'event0 + captured-year(8) + event1 + ieventt200',
    text: '第8年 由於沒有弟子，儲物袋的法寶被送入宗門公庫',
    segments: ['第8年 由於沒有弟子，儲物袋的法寶被送入宗門公庫'],
    nativeOutputSegments: ['第8年 由於沒有弟子，儲物袋的法寶被送入宗門公庫'],
    yearSource: 'prototype-calendar-captured-at-event',
    capturedSeason: '第8年',
    timeSource: 'prototype-calendar-captured-at-event',
  });
});

test('prefers captured native years for death, vacancy, survival, and expulsion history', () => {
  const yearCapture = { nativeYear: 11, nativeYearKnown: true };
  const staleSeason = '第 8 年 3 月下旬';
  const personalBase = { nativeTimeValue: null, nativeTimeKnown: false };
  const personalHeirDeath = nativePersonHistoryDisplay({
    ...personalBase, eventId: 19, payload: [19, 8], heirPersonId: 8, season: staleSeason, ...yearCapture,
  });
  const personalDeath = nativePersonHistoryDisplay({
    ...personalBase, eventId: 20, payload: [20], season: staleSeason, ...yearCapture,
  });
  const sectHeirDeath = nativeSectDeathFlyDisplay({
    eventId: 19, relatedPersonId: 7, heirPersonId: 8, payload: [19, 7, 8], season: staleSeason, ...yearCapture,
  });
  const sectDeath = nativeSectDeathFlyDisplay({
    eventId: 20, relatedPersonId: 7, payload: [20, 7], season: staleSeason, ...yearCapture,
  });
  const vacancy = nativeSectJobVacancyDisplay({
    eventId: 74, relatedJobCode: 300, payload: [74, 300], season: staleSeason, ...yearCapture,
  });
  const survival = nativeSectBreakthroughSurvivalDisplay({
    eventId: 97, relatedPersonId: 12, payload: [97, 12], season: staleSeason, ...yearCapture,
  });
  const expulsions = [105, 106].map((eventId) => nativeSectExileOutcomeDisplay({
    eventId, relatedPersonId: 21, payload: [eventId, 21], season: staleSeason, ...yearCapture,
  }));

  for (const result of [personalHeirDeath, personalDeath, sectHeirDeath, sectDeath, vacancy, survival, ...expulsions]) {
    assert.match(result?.text ?? '', /^第11年/);
    assert.equal(result?.yearSource, 'native-root-ints-year-cache');
    assert.equal(result?.timeSource, 'native-root-ints-year-cache');
  }
});

test('keeps malformed or incomplete personal death-fly history unresolved', () => {
  const base = { nativeTimeValue: null, nativeTimeKnown: false, season: '第8年' };
  assert.equal(nativePersonHistoryDisplay({
    ...base, eventId: 19, payload: [19, 9], heirPersonId: 8,
  }), null);
  assert.equal(nativePersonHistoryDisplay({ ...base, eventId: 20, payload: [20, 9] }), null);
});

test('reconstructs sect related-death events 47/48/49 with both people and five native segments', () => {
  const people = [
    { id: 7, name: '青蘅', nativeOnStar: true },
    { id: 8, namel: '沈', namef: '令儀' },
  ];
  const tails = new Map([
    [47, 'eventt472'],
    [48, 'eventt480'],
    [49, 'eventt490'],
  ]);
  const phrases = new Map([
    [47, '心境動搖，修為掉落一個小境界'],
    [48, '心境動搖，突破成功率減少10%'],
    [49, '傷心至極後大徹大悟，突破成功率增加30%'],
  ]);

  for (const [eventId, tailKey] of tails) {
    const result = nativeSectRelatedDeathDisplay({
      eventId,
      relatedPersonId: 8,
      relationCode: 3,
      sourcePersonId: 7,
      payload: [eventId, 8, 3, 7],
      season: '第 8 年 3 月下旬',
    }, { people });
    assert.deepEqual(result?.segments, [
      '第8年 因道侶', '青蘅★', '隕落，', '沈令儀', phrases.get(eventId),
    ]);
    assert.equal(result?.text, `第8年 因道侶青蘅★隕落，沈令儀${phrases.get(eventId)}`);
    assert.equal(result?.resourceKey,
      `event0 + captured-year(8) + event1 + eventt470 + root.helps.re['relation3'] + name{7} + eventt471 + name{8} + ${tailKey}`);
    assert.equal(result?.deceasedPersonResolved, true);
    assert.equal(result?.relatedPersonResolved, true);
  }

  const cachedYear = nativeSectRelatedDeathDisplay({
    eventId: 47,
    relatedPersonId: 8,
    relationCode: 3,
    sourcePersonId: 7,
    payload: [47, 8, 3, 7],
    nativeYear: 10,
    nativeYearKnown: true,
    season: '第 1234 年 3 月下旬',
  }, { people });
  assert.equal(cachedYear?.text, '第10年 因道侶青蘅★隕落，沈令儀心境動搖，修為掉落一個小境界');
  assert.equal(cachedYear?.yearSource, 'native-root-ints-year-cache');

  for (const relationCode of [-1, 0, 1, 2, 3, 4, 5]) {
    const relation = NATIVE_HISTORY_SHARED_RESOURCES[`relation${relationCode}`];
    assert.equal(typeof relation, 'string', `native relation resource ${relationCode} is present`);
    const labeled = nativeSectRelatedDeathDisplay({
      eventId: 47,
      relatedPersonId: 8,
      relationCode,
      sourcePersonId: 7,
      payload: [47, 8, relationCode, 7],
      season: '第 8 年 3 月下旬',
    }, { people });
    assert.equal(labeled?.relation, relation);
    assert.equal(labeled?.segments[0], `第8年 因${relation}`);
    assert.match(labeled?.resourceKey ?? '', new RegExp(`root\\.helps\\.re\\['relation${relationCode}'\\]`));
  }
});

test('rejects malformed sect related-death payloads and keeps missing name tokens empty', () => {
  const record = {
    eventId: 47,
    relatedPersonId: 8,
    relationCode: 3,
    sourcePersonId: 7,
    payload: [47, 8, 3, 7],
    season: '第 8 年 3 月下旬',
  };
  assert.equal(nativeSectRelatedDeathDisplay({ ...record, payload: [47, 8, 3] }), null);
  assert.equal(nativeSectRelatedDeathDisplay({ ...record, payload: [47, 8, 99, 7] }), null);
  assert.equal(nativeSectRelatedDeathDisplay({ ...record, payload: [47, 8, 6, 7], relationCode: 6 }), null);
  assert.equal(nativeSectRelatedDeathDisplay({ ...record, sourcePersonId: 9 }), null);
  assert.equal(nativeSectRelatedDeathDisplay({ ...record, season: '日期未知' }), null);
  assert.equal(nativeSectRelatedDeathDisplay({ ...record, nativeYear: 8.5, nativeYearKnown: true }), null);
  const unresolved = nativeSectRelatedDeathDisplay(record);
  assert.deepEqual(unresolved?.segments, ['第8年 因道侶', '', '隕落，', '', '心境動搖，修為掉落一個小境界']);
});

test('reconstructs guest incident event 63 with info source token and five native segments', () => {
  const source = { id: 3, name: '陸知遠', nativeOnStar: true };
  const target = { id: 1, name: '季雲岫', nativeOnStar: true };
  const result = nativeSectGuestDepartureDisplay({
    eventId: 63,
    relatedPersonId: target.id,
    sourcePersonId: source.id,
    targetPersonId: target.id,
    payload: [63, source.id, target.id],
    season: '第 8 年 2 月中旬',
  }, { people: [source, target] });

  assert.deepEqual(result?.segments, [
    '第8年 魔修',
    '陸知遠',
    '突然攜人打上宗門，聲稱宗內弟子',
    '季雲岫★',
    '為其道侶，要求宗門將之交還與他。 護山大陣攔住了這些人，魔修們悻悻而退。護山大陣略有破損，需要修復。',
  ]);
  assert.equal(result?.segments.length, 5);
  assert.equal(result?.text, '第8年 魔修陸知遠突然攜人打上宗門，聲稱宗內弟子季雲岫★為其道侶，要求宗門將之交還與他。 護山大陣攔住了這些人，魔修們悻悻而退。護山大陣略有破損，需要修復。');
  assert.equal(result?.resourceKey,
    'event0 + captured-year(8) + event1 + eventt630 + info{3} + eventt631 + name{1} + eventt632');
  assert.equal(result?.sourcePersonResolved, true);
  assert.equal(result?.targetPersonResolved, true);

  const nativeYearResult = nativeSectGuestDepartureDisplay({
    eventId: 63,
    relatedPersonId: target.id,
    sourcePersonId: source.id,
    targetPersonId: target.id,
    payload: [63, source.id, target.id],
    nativeYear: 37,
    nativeYearKnown: true,
    season: '第 8 年 2 月中旬',
  }, { people: [source, target] });
  assert.equal(nativeYearResult?.segments[0], '第37年 魔修',
    'a captured native root year takes precedence over the local season label');
  assert.equal(nativeYearResult?.yearSource, 'native-root-ints-year-cache');
  assert.equal(nativeYearResult?.resourceKey,
    "event0 + root.ints['year'] + event1 + eventt630 + info{3} + eventt631 + name{1} + eventt632");
});

test('reconstructs guest capture event 64 with seven segments and a repeated target name', () => {
  const source = { id: 3, name: '陸知遠', nativeOnStar: true };
  const target = { id: 1, name: '季雲岫', nativeOnStar: true, alive: false, leave: true };
  const result = nativeSectGuestDepartureDisplay({
    eventId: 64,
    relatedPersonId: target.id,
    sourcePersonId: source.id,
    targetPersonId: target.id,
    payload: [64, source.id, target.id],
    season: '第 8 年 2 月中旬',
  }, { people: [source, target] });

  assert.deepEqual(result?.segments, [
    '第8年 魔修',
    '陸知遠',
    '突然攜人打上宗門，聲稱宗內弟子',
    '季雲岫★',
    '為其道侶，要求宗門將之交還與他。護山大陣未能攔住這些人，伏魔隊的弟子因此受了些傷，',
    '季雲岫★',
    '為其擄走',
  ]);
  assert.equal(result?.segments.length, 7);
  assert.equal(result?.text, '第8年 魔修陸知遠突然攜人打上宗門，聲稱宗內弟子季雲岫★為其道侶，要求宗門將之交還與他。護山大陣未能攔住這些人，伏魔隊的弟子因此受了些傷，季雲岫★為其擄走');
  assert.equal(result?.resourceKey,
    'event0 + captured-year(8) + event1 + eventt630 + info{3} + eventt631 + name{1} + eventt640 + name{1} + eventt641');
});

test('rejects malformed guest incident payloads and preserves native empty-name fallback', () => {
  const record = {
    eventId: 64,
    relatedPersonId: 8,
    sourcePersonId: 7,
    targetPersonId: 8,
    payload: [64, 7, 8],
    season: '第 8 年 2 月中旬',
  };
  assert.equal(nativeSectGuestDepartureDisplay({ ...record, payload: [64, 7] }), null);
  assert.equal(nativeSectGuestDepartureDisplay({ ...record, sourcePersonId: 9 }), null);
  assert.equal(nativeSectGuestDepartureDisplay({ ...record, targetPersonId: 9 }), null);
  assert.equal(nativeSectGuestDepartureDisplay({ ...record, season: '日期未知' }), null);
  assert.deepEqual(nativeSectGuestDepartureDisplay(record)?.segments.slice(1, 7), [
    '', '突然攜人打上宗門，聲稱宗內弟子', '',
    '為其道侶，要求宗門將之交還與他。護山大陣未能攔住這些人，伏魔隊的弟子因此受了些傷，',
    '', '為其擄走',
  ]);
});

test('reconstructs event 67 missing-person history in the native three-slot order', () => {
  const record = {
    eventId: 67,
    relatedPersonId: 7,
    payload: [67, 7],
    nativeYear: 9,
    nativeYearKnown: true,
    season: '第 8 年 3 月下旬',
  };
  const person = { id: 7, name: '青蘅', nativeOnStar: true };
  const missingText = NATIVE_HISTORY_RESOURCE_CANDIDATES['67']
    .find(({ key }) => key === 'eventt670')?.text;
  const result = nativeSectEvent67MissingPersonDisplay(record, { people: [person] });

  assert.equal(missingText, '在外遊歷時不知所蹤，宗門內魂燈未滅，想來至少尚在人間');
  assert.deepEqual(result?.segments, ['第9年 ', '青蘅★', missingText]);
  assert.deepEqual(result?.nativeOutputSegments, result?.segments);
  assert.equal(result?.text, `第9年 青蘅★${missingText}`);
  assert.equal(result?.resourceKey,
    'event0 + captured-year(9) + event1 + name{7} + eventt670');
  assert.equal(result?.personResolved, true);
  assert.equal(result?.yearSource, 'native-root-ints-year-cache');

  const unresolvedName = nativeSectEvent67MissingPersonDisplay(record);
  assert.deepEqual(unresolvedName?.segments, ['第9年 ', '', missingText]);
  assert.equal(unresolvedName?.personResolved, false);
});

test('rejects malformed event 67 history payloads and unresolved calendar dates', () => {
  const record = {
    eventId: 67,
    relatedPersonId: 7,
    payload: [67, 7],
    nativeYearKnown: false,
    season: '日期未知',
  };

  assert.equal(nativeSectEvent67MissingPersonDisplay({ ...record, payload: [67] }), null);
  assert.equal(nativeSectEvent67MissingPersonDisplay({ ...record, payload: [67, -1] }), null);
  assert.equal(nativeSectEvent67MissingPersonDisplay({ ...record, relatedPersonId: 8 }), null);
  assert.equal(nativeSectEvent67MissingPersonDisplay({ ...record, eventId: 70 }), null);
  assert.equal(nativeSectEvent67MissingPersonDisplay(record), null);
});

test('reconstructs native death-fly sect event 20 and preserves empty native-name fallbacks', () => {
  const result = nativeSectDeathFlyDisplay({
    eventId: 20,
    relatedPersonId: 7,
    payload: [20, 7],
    season: '第 8 年 3 月下旬',
  });
  assert.deepEqual(result?.segments, [
    '第8年 ', '', '沒有弟子，他持有的法寶被送入宗門公庫',
  ]);
  assert.equal(result?.text, '第8年 沒有弟子，他持有的法寶被送入宗門公庫');
  assert.equal(result?.deceasedPersonResolved, false);
  assert.equal(result?.resourceKey, 'event0 + captured-year(8) + event1 + name{7} + eventt200');
});

test('rejects death-fly sect event records with mismatched writer payloads', () => {
  const event19 = { eventId: 19, relatedPersonId: 7, heirPersonId: 8, payload: [19, 7, 8], season: '第 8 年' };
  assert.equal(nativeSectDeathFlyDisplay({ ...event19, payload: [19, 7] }), null);
  assert.equal(nativeSectDeathFlyDisplay({ ...event19, payload: [19, 7, 9] }), null);
  assert.equal(nativeSectDeathFlyDisplay({ ...event19, relatedPersonId: 9 }), null);
  assert.equal(nativeSectDeathFlyDisplay({ ...event19, eventId: 20, payload: [20, 7], heirPersonId: 8 }), null);
  assert.equal(nativeSectDeathFlyDisplay({ ...event19, eventId: 18, payload: [18, 7, 8] }), null);
});

test('reconstructs native sect event 74 with captured year, decoded role and rich-text color', () => {
  const result = nativeSectJobVacancyDisplay({
    eventId: 74,
    relatedJobCode: 300,
    payload: [74, 300],
    season: '第 8 年 3 月下旬',
  });
  assert.deepEqual(result, {
    eventId: 74,
    jobCode: 300,
    jobTitle: '神藥峰藥田副手',
    resourceKey: 'event0 + captured-year(8) + event1 + colorred + root.rejob(list[1]) + eventt740 + color',
    text: '第8年 神藥峰藥田副手的位置空了出來',
    segments: ['第', '8', '年 ', '神藥峰藥田副手', '的位置空了出來'],
    nativeOutputSegments: ['第', '8', '年 ', '<color=#FF8D8D>', '神藥峰藥田副手', '的位置空了出來', '</color>'],
    emphasisColor: '#FF8D8D',
    capturedSeason: '第 8 年 3 月下旬',
    yearSource: 'prototype-calendar-captured-at-event',
    timeSource: 'prototype-calendar-captured-at-event',
  });
  assert.equal(nativeSectJobVacancyDisplay({
    eventId: 74, relatedJobCode: 2, payload: [74, 2], season: '第 8 年',
  })?.jobTitle, '伏魔峰峰主');
});

test('keeps event-74 vacancy messages unresolved for inconsistent payloads, missing years and unknown jobs', () => {
  const record = { eventId: 74, relatedJobCode: 300, payload: [74, 300], season: '第 8 年 3 月下旬' };
  assert.equal(nativeSectJobVacancyDisplay({ ...record, payload: [74, 301] }), null);
  assert.equal(nativeSectJobVacancyDisplay({ ...record, relatedJobCode: 301 }), null);
  assert.equal(nativeSectJobVacancyDisplay({ ...record, payload: [74, 300, 1] }), null);
  assert.equal(nativeSectJobVacancyDisplay({ ...record, relatedJobCode: 7, payload: [74, 7] }), null);
  assert.equal(nativeSectJobVacancyDisplay({ ...record, season: '日期未知' }), null);
});

test('reconstructs native sect event 93 with captured year, pill user name and localized text', () => {
  const record = {
    eventId: 93,
    relatedPersonId: 7,
    payload: [93, 7],
    season: '第 8 年 3 月下旬',
  };
  const result = nativeSectLifespanPillDisplay(record, {
    people: [{ id: 7, name: '林青', nativeOnStar: true }],
  });

  assert.deepEqual(result, {
    eventId: 93,
    personId: 7,
    personResolved: true,
    resourceKey: 'event0 + captured-year(8) + event1 + name{7} + eventt930',
    text: '第8年 林青★使用仙靈延寿丹增加壽元，解除了休眠',
    segments: ['第8年 ', '林青★', '使用仙靈延寿丹增加壽元，解除了休眠'],
    nativeOutputSegments: ['第8年 ', '林青★', '使用仙靈延寿丹增加壽元，解除了休眠'],
    capturedSeason: '第 8 年 3 月下旬',
    yearSource: 'prototype-calendar-captured-at-event',
    timeSource: 'prototype-calendar-captured-at-event',
  });

  const related = nativeSectLifespanPillDisplay({
    ...record,
    payload: [93, 7, 12],
  }, { people: [{ id: 7, name: '林青', nativeOnStar: true }, { id: 12, name: '沈令儀' }] });
  assert.equal(related?.personId, 7);
  assert.equal(related?.partnerId, 12);
  assert.equal(related?.partnerResolved, true);
  assert.equal(related?.text, result.text,
    'the relationship variant retains the verified event-93 name and phrase output');
});

test('uses the native root year for event 93 when it differs from the prototype season label', () => {
  const result = nativeSectLifespanPillDisplay({
    eventId: 93,
    relatedPersonId: 7,
    payload: [93, 7],
    season: '第 8 年 3 月下旬',
    nativeYear: 9,
    nativeYearKnown: true,
  }, { people: [{ id: 7, name: '林青' }] });

  assert.equal(result?.resourceKey, 'event0 + captured-year(9) + event1 + name{7} + eventt930');
  assert.equal(result?.text, '第9年 林青使用仙靈延寿丹增加壽元，解除了休眠');
  assert.equal(result?.yearSource, 'native-root-ints-year-cache');
  assert.equal(result?.timeSource, 'native-root-ints-year-cache');
});

test('rejects malformed event-93 payloads and leaves unknown name IDs empty', () => {
  const record = { eventId: 93, relatedPersonId: 7, payload: [93, 7], season: '第 8 年' };
  assert.equal(nativeSectLifespanPillDisplay({ ...record, payload: [93, 8] }), null);
  assert.equal(nativeSectLifespanPillDisplay({ ...record, relatedPersonId: 8 }), null);
  assert.equal(nativeSectLifespanPillDisplay({ ...record, payload: [93, 7, -1] }), null);
  assert.equal(nativeSectLifespanPillDisplay({ ...record, payload: [93, 7, 1, 2] }), null);
  assert.equal(nativeSectLifespanPillDisplay({ ...record, season: '日期未知' }), null);
  const unresolved = nativeSectLifespanPillDisplay(record);
  assert.equal(unresolved?.personResolved, false);
  assert.deepEqual(unresolved?.segments, ['第8年 ', '', '使用仙靈延寿丹增加壽元，解除了休眠']);
});

test('reconstructs native sect event 97 with captured year, rescued disciple and localized text', () => {
  const result = nativeSectBreakthroughSurvivalDisplay({
    eventId: 97,
    relatedPersonId: 12,
    payload: [97, 12],
    season: '第 9 年 2 月中旬',
  }, { people: [{ id: 12, namel: '沈', namef: '令儀', nativeOnStar: true }] });

  assert.deepEqual(result, {
    eventId: 97,
    personId: 12,
    personResolved: true,
    resourceKey: 'event0 + captured-year(9) + event1 + name{12} + eventt970',
    text: '第9年 沈令儀★渡劫失敗，險些身死，幸好提前做足了準備，重傷保命',
    segments: ['第9年 ', '沈令儀★', '渡劫失敗，險些身死，幸好提前做足了準備，重傷保命'],
    nativeOutputSegments: ['第9年 ', '沈令儀★', '渡劫失敗，險些身死，幸好提前做足了準備，重傷保命'],
    capturedSeason: '第 9 年 2 月中旬',
    yearSource: 'prototype-calendar-captured-at-event',
    timeSource: 'prototype-calendar-captured-at-event',
  });
});

test('rejects malformed event-97 sect payloads and uses an empty missing-person token', () => {
  const record = { eventId: 97, relatedPersonId: 12, payload: [97, 12], season: '第 9 年' };
  assert.equal(nativeSectBreakthroughSurvivalDisplay({ ...record, payload: [97, 13] }), null);
  assert.equal(nativeSectBreakthroughSurvivalDisplay({ ...record, relatedPersonId: 13 }), null);
  assert.equal(nativeSectBreakthroughSurvivalDisplay({ ...record, payload: [97, 12, 1] }), null);
  assert.equal(nativeSectBreakthroughSurvivalDisplay({ ...record, season: '日期未知' }), null);
  assert.deepEqual(nativeSectBreakthroughSurvivalDisplay(record)?.segments, [
    '第9年 ', '', '渡劫失敗，險些身死，幸好提前做足了準備，重傷保命',
  ]);
});

test('reconstructs native sect expulsion events 105/106 with the branch-specific phrase and name', () => {
  const people = [
    { id: 21, name: '林青' },
    { id: 22, namel: '沈', namef: '令儀', nativeOnStar: true },
  ];
  const season = '第 10 年 2 月中旬';
  const departed = nativeSectExileOutcomeDisplay({
    eventId: 105, relatedPersonId: 21, payload: [105, 21], season,
  }, { people });
  const resentful = nativeSectExileOutcomeDisplay({
    eventId: 106, relatedPersonId: 22, payload: [106, 22], season,
  }, { people });

  assert.deepEqual(departed?.segments, [
    '第10年 ', '林青', '被掌門逐出師門。他痛哭流涕，一步三回頭的下了山',
  ]);
  assert.equal(departed?.resourceKey, 'event0 + captured-year(10) + event1 + name{21} + eventt1050');
  assert.deepEqual(resentful?.segments, [
    '第10年 ', '沈令儀★', '被掌門逐出師門。他離去前一言不發，眼神中似有恨意',
  ]);
  assert.equal(resentful?.resourceKey, 'event0 + captured-year(10) + event1 + name{22} + eventt1060');
});

test('rejects malformed sect expulsion payloads and keeps missing year unresolved', () => {
  const record = { eventId: 105, relatedPersonId: 21, payload: [105, 21], season: '第 10 年' };
  assert.equal(nativeSectExileOutcomeDisplay({ ...record, payload: [105, 22] }), null);
  assert.equal(nativeSectExileOutcomeDisplay({ ...record, relatedPersonId: 22 }), null);
  assert.equal(nativeSectExileOutcomeDisplay({ ...record, payload: [105, 21, 1] }), null);
  assert.equal(nativeSectExileOutcomeDisplay({ ...record, season: '日期未知' }), null);
  assert.equal(nativeSectExileOutcomeDisplay({ ...record, eventId: 104, payload: [104, 21] }), null);
});

test('renders relationship proposal histories 78/79 using the native payload and outcome tokens', () => {
  const season = '第 8 年 3 月下旬';
  const partner = { id: 12, name: '青蘅', nativeOnStar: true };
  const accepted = nativePersonHistoryDisplay({
    eventId: 78,
    payload: [78, 1, 12],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season,
  }, { people: [partner] });
  const refused = nativePersonHistoryDisplay({
    eventId: 79,
    payload: [79, 1, 12],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season,
  }, { people: [partner] });
  const refusedWithoutFamily = nativePersonHistoryDisplay({
    eventId: 79,
    payload: [79, -1, 12],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season,
  }, { people: [partner] });

  assert.deepEqual(accepted?.segments, [
    '第8年 和出身 鄉野農民的',
    '青蘅★',
    '日久生情，結為了道侶，突破機率增加10%',
  ]);
  assert.equal(accepted?.resourceKey,
    'event0 + captured-year(8) + event1 + eventt780 + fami + fami1 + de + name{12} + ieventt782');
  assert.equal(accepted?.familyCode, 1);
  assert.equal(accepted?.partnerPersonResolved, true);
  assert.equal(accepted?.yearSource, 'prototype-calendar-captured-at-event');

  assert.deepEqual(refused?.segments, [
    '第8年 和出身 鄉野農民的',
    '青蘅★',
    '日久生情，意欲結為道侶，卻為掌門所阻，心中鬱結，突破機率減少5%',
  ]);
  assert.equal(refused?.resourceKey,
    'event0 + captured-year(8) + event1 + eventt780 + fami + fami1 + de + name{12} + ieventt790');
  assert.equal(refused?.eventId, 79);

  assert.deepEqual(refusedWithoutFamily?.segments, [
    '第8年 和',
    '青蘅★',
    '日久生情，意欲結為道侶，卻為掌門所阻，心中鬱結，突破機率減少5%',
  ]);
  assert.equal(refusedWithoutFamily?.resourceKey,
    'event0 + captured-year(8) + event1 + eventt780 + name{12} + ieventt790');
  assert.equal(refusedWithoutFamily?.familyCode, -1);
  assert.equal(refusedWithoutFamily?.familyName, null);
});

test('keeps malformed relationship proposal histories unresolved', () => {
  const base = {
    eventId: 78,
    payload: [78, 1, 12],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 8 年 3 月下旬',
  };
  assert.equal(nativePersonHistoryDisplay({ ...base, payload: [78, 1] }), null);
  assert.equal(nativePersonHistoryDisplay({ ...base, payload: [78, -1, 12] }), null);
  assert.equal(nativePersonHistoryDisplay({ ...base, payload: [78, 1, 12, 0] }), null);
  assert.equal(nativePersonHistoryDisplay({ ...base, eventId: 79, payload: [79, -2, 12] }), null);
  assert.equal(nativePersonHistoryDisplay({ ...base, season: '日期未知' }), null);
  assert.equal(nativePersonHistoryDisplay({ ...base, nativeTimeKnown: true }), null);
  assert.equal(nativePersonHistoryDisplay({ ...base, eventId: 79, payload: [79, 99, 12] }), null,
    'unknown family keys remain unresolved rather than receiving guessed text');
});

test('renders event 80 moved-person history from its age, source, and sect tokens', () => {
  const source = { id: 12, name: '青蘅' };
  const moved = nativePersonHistoryDisplay({
    eventId: 80,
    payload: [80, 26, source.id],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 8 年 3 月下旬',
  }, { people: [source], sectName: '雲棲宗' });

  assert.deepEqual(moved?.segments, [
    '第8年 26歲與',
    '青蘅',
    '結為了道侣，並以客卿身份搬入了雲棲宗',
  ]);
  assert.equal(moved?.resourceKey,
    'event0 + captured-year(8) + event1 + age(26) + ieventt800 + name{12} + ieventt801 + homename');
  assert.equal(moved?.sourcePersonResolved, true);
  assert.equal(moved?.yearSource, 'prototype-calendar-captured-at-event');

  const native = nativePartnerHistoryEvidence.events['80'];
  assert.equal(native?.branch_target_va, '0xafbfa8');
  assert.deepEqual(native?.returned_array.ordered_components, [
    'String.Concat(intermediate_array[0..4])',
    'name + list[3].ToString()',
    "ieventt801 + root.helps.re['homename']",
  ]);
  assert.deepEqual(native?.writer_evidence.payload_before_person_addhistory, [
    'year-prefixed by person.addhistory', 80, 'recipient person age', 'temp[1] partner person ID',
  ]);
  assert.deepEqual(native?.resource_and_token_sites
    .filter(({ key }) => key === 'ieventt800' || key === 'ieventt801')
    .map(({ key, text }) => ({ key, text })), [
    { key: 'ieventt800', text: '歲與' },
    { key: 'ieventt801', text: '結為了道侣，並以客卿身份搬入了' },
  ]);
});

test('renders event 119 history with the informant and punished disciple in native payload order', () => {
  const record = {
    eventId: 119,
    payload: [119, 42, 43],
    payloadOffset: 1,
    nativeInputPayload: [8, 119, 42, 43],
    nativeYearKnown: true,
    nativeYear: 8,
    candidatePersonId: 42,
    sourcePersonId: 43,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 8 年 3 月下旬',
  };
  const display = nativePersonHistoryDisplay(record, {
    people: [
      { id: 42, nativeNameParts: { namel: '青', namef: '松' } },
      { id: 43, nativeNameParts: { namel: '雲', namef: '青' } },
    ],
  });

  assert.deepEqual(display?.segments, [
    '第8年 ', '青松', '對師傅說了', '雲青',
    '私下違反戒律的事情，', '雲青', '被師傅懲罰，受了輕傷',
  ]);
  assert.equal(display?.text,
    '第8年 青松對師傅說了雲青私下違反戒律的事情，雲青被師傅懲罰，受了輕傷');
  assert.equal(display?.resourceKey,
    'event0 + year + event1 + name{42} + eventt1190 + name{43} + eventt1191 + name{43} + eventt1192');
  assert.equal(display?.yearSource, 'native-root-ints-year-cache');
  assert.equal(nativePersonHistoryDisplay({ ...record, candidatePersonId: 43 }, {
    people: [{ id: 42 }, { id: 43 }],
  }), null, 'event 119 metadata must match its stored payload order');
});

test('pins event 78 family-7 neighbor to the shared event 122/123 effects', () => {
  const partnerRoute = nativePartnerHistoryEvidence.event78_trigger;
  const proposalGate = partnerRoute.proposal_gate;
  const effects = partnerRoute.family_7_neighbor_effects;
  const petRoute = nativeAddayPetGenerationEvidence.analysis.no_partner_upstream_schedule
    .family_seven_friend_events_122_123;
  const selectedGates = nativeAddayPetGenerationEvidence.analysis.no_partner_upstream_schedule.selected_gate_chain;
  const neighborGateRoute = selectedGates[0].low_roll_side_route;
  const proposalThresholdEvidence = selectedGates[1].threshold_register_values;

  assert.equal(partnerRoute.first_gate.random_threshold.float64, 1 / 3600);
  assert.match(partnerRoute.first_gate.comparison, /neighboring family-7 friend scan/);
  assert.match(partnerRoute.first_gate.side_scan, /enemy0 == -1/);
  assert.equal(partnerRoute.partner_projection.native_primary_field, 'person.partner');
  assert.equal(partnerRoute.partner_projection.prototype_field, 'partnerId');
  assert.equal(partnerRoute.partner_projection.separate_native_field, 'person._partner0');
  assert.equal(partnerRoute.partner_projection.partner0_is_an_event78_eligibility_gate, false);
  assert.equal(partnerRoute.candidate_scan.partner_field_offset, '0xA4');
  assert.equal(proposalGate.tag_13_threshold.status, 'UNRESOLVED_REACHING_DEFINITION');
  assert.equal(proposalGate.tag_13_threshold.effective_float64, null);
  assert.deepEqual(proposalGate.tag_13_threshold.reaching_definitions, ['0xb0dec4', 'METHOD_ENTRY']);
  assert.ok(proposalGate.tag_13_threshold.non_reaching_load_sites.includes('0xb138c8'));
  assert.equal(proposalGate.tag_13_threshold.explicit_reaching_load.float64, 1 / 36000);
  assert.equal(proposalGate.tag_13_threshold.observed_non_reaching_load.float64, 0.1);
  assert.equal(proposalGate.otherwise_threshold.float64, 1 / 3600);
  assert.match(proposalThresholdEvidence, /METHOD_ENTRY both reach the selector/);
  assert.match(proposalThresholdEvidence, /0x00B138C8 is non-reaching/);
  assert.equal(effects.shared_entry_va, '0x00B18C34');
  assert.equal(effects.below_threshold.event_id, 122);
  assert.equal(effects.below_threshold.feel_delta, -5);
  assert.equal(effects.below_threshold.return_target_va, '0x00B0D37C');
  assert.equal(effects.at_or_above_threshold.event_id, 123);
  assert.equal(effects.at_or_above_threshold.feel_delta, 30);
  assert.equal(effects.at_or_above_threshold.defriends_call_va, '0x00B18F30');
  assert.equal(effects.at_or_above_threshold.return_target_va, '0x00B0D37C');
  assert.equal(petRoute.event78_neighbor_entry.enemy0_equal_minus_one_branch_va, '0x00B18440');
  assert.equal(petRoute.event78_neighbor_entry.family_match_branch_va, '0x00B18AB8');
  assert.equal(petRoute.event78_neighbor_entry.shared_event122_123_effect_entry_va, effects.shared_entry_va);
  assert.match(neighborGateRoute, /source\.enemy0 == -1/);
  assert.doesNotMatch(neighborGateRoute, /source\.enemy0 != -1/);
});

test('keeps event 80 malformed age payloads and missing sect names unresolved', () => {
  const base = {
    eventId: 80, payload: [80, 26, 12], nativeTimeValue: null,
    nativeTimeKnown: false, season: '第 8 年 3 月下旬',
  };
  assert.equal(nativePersonHistoryDisplay({ ...base, payload: [80, -1, 12] }, { sectName: '雲棲宗' }), null);
  assert.equal(nativePersonHistoryDisplay(base, { sectName: null }), null);
});

test('renders native event 36 partner-decline history with the unstarred info token and native segment order', () => {
  const record = {
    eventId: 36,
    payload: [36, 42],
    relatedPersonId: 42,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 8,
    season: '第8年',
  };
  const relatedPerson = {
    id: 42,
    nativeNameParts: { namel: '雲', namef: '青' },
    name: '不應使用的名稱',
    fami: 17,
    nativeOnStar: true,
  };

  const display = nativePersonHistoryDisplay(record, { people: [relatedPerson] });
  assert.deepEqual(display?.segments, [
    '第8年 在遊歷時和出身 十萬大山的',
    '雲青',
    '互通心意，意欲結為道侶，卻因掌門的阻止黯然分離，胸中鬱壘，突破機率減少5%',
  ]);
  assert.equal(display?.text,
    '第8年 在遊歷時和出身 十萬大山的雲青互通心意，意欲結為道侶，卻因掌門的阻止黯然分離，胸中鬱壘，突破機率減少5%');
  assert.equal(display?.resourceKey,
    'event0 + captured-year(8) + event1 + eventt340 + fami + fami17 + de + info{42} + eventt360');
  assert.equal(display?.infoPersonId, 42);
  assert.deepEqual(display?.infoPersonReferences, [{ segmentIndex: 1, personId: 42 }]);
  assert.equal(display?.yearSource, 'native-root-ints-year-cache');
  assert.equal(nativePersonHistoryDisplay(record, { people: [] }), null,
    'the family and info tokens stay unresolved when the referenced native person is unavailable');
  assert.equal(nativePersonHistoryDisplay({ ...record, payload: [36, -1] }, { people: [relatedPerson] }), null);
});

test('renders native event 35 accepted-partner history with the native year and family-derived phrase', () => {
  const record = {
    eventId: 35,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 8,
    season: '第8年',
    partnerPersonId: 42,
    payload: [35, 42],
    payloadOffset: 1,
    nativeInputPayload: [8, 35, 42],
  };
  const display = nativePersonHistoryDisplay(record, {
    people: [{ id: 42, nativeNameParts: { namel: '青', namef: '松' }, fami: 17, nativeOnStar: true }],
  });
  assert.deepEqual(display?.segments, [
    '第8年 在遊歷時和出身 十萬大山的',
    '青松★',
    '互通心意，結為了道侶，胸中欣悅，突破機率增加10%',
  ]);
  assert.equal(display?.yearSource, 'native-root-ints-year-cache');
  assert.equal(nativePersonHistoryDisplay({ ...record, nativeInputPayload: [8, 35, 18] }, {
    people: [{ id: 42, fami: 17 }],
  }), null);
});

test('renders native event 37 accepted-partner history with the name token and saved sect name', () => {
  const record = {
    eventId: 37,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    nativeYearKnown: true,
    nativeYear: 8,
    season: '第8年',
    age: 18,
    partnerPersonId: 42,
    payload: [37, 18, 42],
    payloadOffset: 1,
    nativeInputPayload: [8, 37, 18, 42],
  };
  const display = nativePersonHistoryDisplay(record, {
    people: [{ id: 42, nativeNameParts: { namel: '青', namef: '松' }, nativeOnStar: true }],
    sectName: '雲棲宗',
  });

  assert.deepEqual(display?.segments, [
    '第8年 18歲時在遊歷中結識了',
    '青松★',
    '，與之互生情愫，結為了道侶，並以客卿身份搬入了雲棲宗',
  ]);
  assert.equal(display?.text,
    '第8年 18歲時在遊歷中結識了青松★，與之互生情愫，結為了道侶，並以客卿身份搬入了雲棲宗');
  assert.equal(display?.resourceKey,
    'event0 + captured-year(8) + event1 + age(18) + ieventt370 + name{42} + ieventt371 + homename');
  assert.equal(display?.yearSource, 'native-root-ints-year-cache');
  assert.equal(nativePersonHistoryDisplay(record, { people: [], sectName: '雲棲宗' })?.segments[1], '');
  assert.equal(nativePersonHistoryDisplay(record, { people: [{ id: 42 }], sectName: null }), null);
  assert.equal(nativePersonHistoryDisplay({ ...record, nativeInputPayload: [8, 37, 19, 42] }, {
    people: [{ id: 42 }], sectName: '雲棲宗',
  }), null);
});
