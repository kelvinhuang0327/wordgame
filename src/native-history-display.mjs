import { nativeCensorModel } from './native-censor.mjs';
import { confirmedPersonalHistoryText } from './native-archive-view.mjs';
import {
  ENEMIES,
  EQUIPMENT_CATEGORIES,
  EQUIPMENT_TIERS,
  NATIVE_EQUIPMENT_NAME_SUFFIX_POOL,
  NATIVE_GAME_TABLES,
  NATIVE_RESOURCE_LABELS,
} from './data.mjs';
import {
  NATIVE_HISTORY_RESOURCE_CANDIDATES,
  NATIVE_HISTORY_SHARED_RESOURCES,
} from './native-history-resource-candidates.mjs';
import { resolveNativeLegacyName } from './native-legacy-name.mjs';
import { getNativeJobRole } from './native-roles.mjs';

export const NATIVE_SECT_BOOK_WRITTEN_EVENT = 12;
export const NATIVE_SECT_COMBAT_VICTORY_EVENT = 1;

// StringLiteral indexes 7905 and 91 from native-combat-settlement-analysis.json.
const NATIVE_COMBAT_REWARD_SEPARATOR = 'X';
const NATIVE_COMBAT_REWARD_SUFFIX = ' ';

// dns..cctor's hash-pinned Color32 values used by relvcolors(level), RGB order.
const NATIVE_EQUIPMENT_LEVEL_COLORS = Object.freeze([
  '#FAFFD1', '#E3FFD1', '#D0FFDD', '#D0FFFF', '#D0DFFF',
  '#DFD0FF', '#FFD0FC', '#FFD1D0', '#FFD1D0',
]);

const EVENT_125_RELATION_LABELS = Object.freeze({
  '-1': '心愛之人',
  0: '師尊',
  1: '父親',
  2: '母親',
  3: '道侶',
  4: '弟子',
  5: '子嗣',
});

const NATIVE_ADDAY_PARTNER_BREAKTHROUGH_TAGS = Object.freeze({
  17: '殺妻證道',
  18: '殺夫證道',
});

const NATIVE_RELATION_HISTORY_EVENTS = Object.freeze({
  47: Object.freeze({ prefixKey: 'eventt470', tailKeys: Object.freeze(['eventt471', 'eventt472']) }),
  48: Object.freeze({ prefixKey: 'eventt470', tailKeys: Object.freeze(['eventt471', 'eventt480']) }),
  49: Object.freeze({ prefixKey: 'eventt470', tailKeys: Object.freeze(['eventt471', 'eventt490']) }),
  68: Object.freeze({ prefixKey: 'eventt680', tailKeys: Object.freeze(['eventt681']) }),
});

const NATIVE_LEGACY_MISSING_LABEL = '不詳';

function personalHistoryResourceText(eventId, key) {
  const eventRows = NATIVE_HISTORY_RESOURCE_CANDIDATES[String(eventId)] ?? [];
  const sharedRows = Object.values(NATIVE_HISTORY_RESOURCE_CANDIDATES).flat();
  return NATIVE_HISTORY_SHARED_RESOURCES[key]
    ?? [...eventRows, ...sharedRows].find((candidate) => candidate.key === key)?.text
    ?? null;
}

function nativeSectRelationLabel(relationCode) {
  const label = NATIVE_HISTORY_SHARED_RESOURCES[`relation${relationCode}`];
  return typeof label === 'string' ? label : null;
}

function nativePersonBaseName(person) {
  if (!person) return '';
  const parts = person.nativeNameParts && typeof person.nativeNameParts === 'object'
    ? person.nativeNameParts
    : person;
  if (typeof parts.namel === 'string' || typeof parts.namef === 'string') {
    return `${parts.namel ?? ''}${parts.namef ?? ''}`;
  }
  return typeof person.name === 'string' ? person.name : '';
}

export function nativePersonName(person) {
  if (!person) return '';
  return `${nativeCensorModel(nativePersonBaseName(person))}${person.nativeOnStar ? '★' : ''}`;
}

function nativeAddayFamilySevenHistory(record, people) {
  const eventId = record?.eventId;
  const payload = record?.payload;
  const nativeInputPayload = record?.nativeInputPayload;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  if (![122, 123].includes(eventId) || record.payloadOffset !== 1
    || !Array.isArray(payload) || payload.length !== 3
    || !payload.every(validInt32) || payload[0] !== eventId
    || payload[1] < 0 || payload[2] < 0
    || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 4
    || !nativeInputPayload.every(validInt32)
    || nativeInputPayload[0] !== (record.nativeYearKnown === true ? record.nativeYear : 0)
    || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

  const date = capturedYearSegments(record, eventId);
  if (!date) return null;
  const sourceId = payload[1];
  const friendId = payload[2];
  const source = nativeHistoryPersonById(people, sourceId);
  const familySevenFriend = nativeHistoryPersonById(people, friendId);
  const sourceName = nativePersonName(source);
  if (eventId === 122) {
    const first = personalHistoryResourceText(122, 'eventt1220');
    const last = personalHistoryResourceText(122, 'eventt1221');
    if (!first || !last) return null;
    const segments = [date.text, sourceName, nativeCensorModel(first), nativeInfoPersonName(familySevenFriend), nativeCensorModel(last)];
    return { eventId, year: date.year, sourceId, friendId, segments, text: segments.join(''), yearSource: date.yearSource };
  }

  const opening = personalHistoryResourceText(123, 'eventt1230');
  const middle = personalHistoryResourceText(123, 'eventt1231');
  const ending = personalHistoryResourceText(123, 'eventt1232');
  if (!opening || !middle || !ending) return null;
  // The pinned formatter creates seven output slots. It inserts info{list[3]}
  // after the opening text, then name{list[2]} after the long middle text.
  const segments = [
    date.text,
    sourceName,
    nativeCensorModel(opening),
    nativeInfoPersonName(familySevenFriend),
    nativeCensorModel(middle),
    sourceName,
    nativeCensorModel(ending),
  ];
  return { eventId, year: date.year, sourceId, friendId, segments, text: segments.join(''), yearSource: date.yearSource };
}

function nativeEvent118119PersonalHistory(record, people) {
  const eventId = record?.eventId;
  const payload = record?.payload;
  const nativeInputPayload = record?.nativeInputPayload;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  const nativeYearIsValid = (record?.nativeYear === undefined && record?.nativeYearKnown === undefined)
    || (record?.nativeYearKnown === false && (record.nativeYear === undefined || record.nativeYear === null))
    || (record?.nativeYearKnown === true && validInt32(record.nativeYear));
  const payloadLength = eventId === 118 ? 4 : 3;
  if (![118, 119].includes(eventId) || !nativeYearIsValid
    || record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== payloadLength
    || !payload.every(validInt32) || payload[0] !== eventId
    || payload.slice(1).some((personId) => personId < 0)
    || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== payload.length + 1
    || !nativeInputPayload.every(validInt32)
    || nativeInputPayload[0] !== (record.nativeYearKnown === true ? record.nativeYear : 0)
    || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

  if (eventId === 118) {
    if (!Number.isSafeInteger(record.relatedPersonId) || record.relatedPersonId < 0
      || ![payload[1], payload[3]].includes(record.relatedPersonId)) return null;
  } else if (payload[1] === payload[2]
    || record.candidatePersonId !== payload[1] || record.sourcePersonId !== payload[2]) return null;

  const date = capturedYearSegments(record, eventId);
  if (!date) return null;
  const nameFor = (personId) => nativePersonName(nativeHistoryPersonById(people, personId));
  let segments;
  let resourceKey;
  if (eventId === 118) {
    const opening = personalHistoryResourceText(118, 'eventt1180');
    const middle = personalHistoryResourceText(118, 'eventt1181');
    const ending = personalHistoryResourceText(118, 'eventt1182');
    if (!opening || !middle || !ending) return null;
    segments = [
      date.text,
      nameFor(payload[1]),
      nativeCensorModel(opening),
      nameFor(payload[2]),
      nativeCensorModel(middle),
      nameFor(payload[3]),
      nativeCensorModel(ending),
    ];
    resourceKey = `event0 + year + event1 + name{${payload[1]}} + eventt1180 + name{${payload[2]}} + eventt1181 + name{${payload[3]}} + eventt1182`;
  } else {
    const toldMaster = personalHistoryResourceText(119, 'eventt1190');
    const violation = personalHistoryResourceText(119, 'eventt1191');
    const punishment = personalHistoryResourceText(119, 'eventt1192');
    if (!toldMaster || !violation || !punishment) return null;
    segments = [
      date.text,
      nameFor(payload[1]),
      nativeCensorModel(toldMaster),
      nameFor(payload[2]),
      nativeCensorModel(violation),
      nameFor(payload[2]),
      nativeCensorModel(punishment),
    ];
    resourceKey = `event0 + year + event1 + name{${payload[1]}} + eventt1190 + name{${payload[2]}} + eventt1191 + name{${payload[2]}} + eventt1192`;
  }

  return {
    eventId,
    ...(eventId === 118
      ? { firstPersonId: payload[1], sourcePersonId: payload[2], secondPersonId: payload[3] }
      : { candidatePersonId: payload[1], sourcePersonId: payload[2] }),
    resourceKey,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    year: date.year,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

// infohistory.re branches 0xB0634C/0xB064FC; StringLiteral global slots and
// ordered output arrays are recorded in native-event119-branch-analysis.json.
function nativeAddayGuestPersonalHistory(record, people) {
  const eventId = record?.eventId;
  const payload = record?.payload;
  const nativeInputPayload = record?.nativeInputPayload;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  const nativeYearIsValid = (record?.nativeYear === undefined && record?.nativeYearKnown === undefined)
    || (record?.nativeYearKnown === false && (record.nativeYear === undefined || record.nativeYear === null))
    || (record?.nativeYearKnown === true && validInt32(record.nativeYear));
  if (![566, 568].includes(eventId) || !nativeYearIsValid
    || record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 3
    || !payload.every(validInt32) || payload[0] !== eventId
    || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 4
    || !nativeInputPayload.every(validInt32)
    || nativeInputPayload[0] !== (record.nativeYearKnown === true ? record.nativeYear : 0)
    || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

  const nativeType1 = eventId === 566 ? payload[2] : payload[1];
  const sourcePersonId = eventId === 566 ? payload[1] : payload[2];
  if (nativeType1 < 0 || nativeType1 > 8 || sourcePersonId < 0) return null;

  const date = capturedYearSegments(record, eventId);
  if (!date) return null;
  const species = personalHistoryResourceText(eventId, `stype7${nativeType1}`);
  if (!species) return null;
  const speciesText = nativeCensorModel(species);
  const sourceName = nativePersonName(nativeHistoryPersonById(people, sourcePersonId));
  let segments;
  let resourceKey;

  if (eventId === 566) {
    const rescued = personalHistoryResourceText(eventId, 'eventt5630');
    if (!rescued) return null;
    const finalSegment = `${nativeCensorModel(rescued)}${speciesText}`;
    segments = [date.text, sourceName, finalSegment];
    resourceKey = `event0 + captured-year(${date.year}) + event1 + name{${sourcePersonId}} + eventt5630 + stype7${nativeType1}`;
  } else {
    const opening = personalHistoryResourceText(eventId, 'eventt5650');
    const middle = personalHistoryResourceText(eventId, 'eventt5651');
    const ending = personalHistoryResourceText(eventId, 'eventt5652');
    if (!opening || !middle || !ending) return null;
    const firstSegment = `${date.text}${nativeCensorModel(opening)}${speciesText}${nativeCensorModel(middle)}`;
    segments = [firstSegment, sourceName, nativeCensorModel(ending)];
    resourceKey = `event0 + captured-year(${date.year}) + event1 + eventt5650 + stype7${nativeType1} + eventt5651 + name{${sourcePersonId}} + eventt5652`;
  }

  return {
    eventId,
    sourcePersonId,
    sourcePersonResolved: Boolean(nativeHistoryPersonById(people, sourcePersonId)),
    nativeType1,
    speciesText,
    resourceKey,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    year: date.year,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

function nativeEvent110111PersonalHistory(record, people) {
  const eventId = record?.eventId;
  const payload = record?.payload;
  const nativeInputPayload = record?.nativeInputPayload;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  const nativeYearIsKnown = record?.nativeYearKnown === true && validInt32(record.nativeYear);
  if (![110, 111].includes(eventId)
    || (record.nativeYearKnown === true && !nativeYearIsKnown)
    || (record.nativeYearKnown === false && record.nativeYear !== undefined && record.nativeYear !== null)
    || record.payloadOffset !== 1 || !Array.isArray(payload)
    || payload.length !== (eventId === 110 ? 2 : 3)
    || !payload.every(validInt32) || payload[0] !== eventId
    || (eventId === 110 && payload[1] < 0)
    || (eventId === 111 && (payload[1] < -1 || payload[2] < 0))
    || (record.relatedPersonId !== undefined && record.relatedPersonId !== payload.at(-1))
    || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== payload.length + 1
    || !nativeInputPayload.every(validInt32)
    || nativeInputPayload[0] !== (nativeYearIsKnown ? record.nativeYear : 0)
    || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

  const date = capturedYearSegments(record, eventId);
  const ownerId = payload.at(-1);
  const owner = nativeHistoryPersonById(people, ownerId);
  const ownerName = nativePersonName(owner);
  const ending = personalHistoryResourceText(eventId, 'eventt1101');
  if (!date || !ending) return null;

  let segments;
  if (eventId === 110) {
    const found = personalHistoryResourceText(110, 'eventt1100');
    if (!found) return null;
    segments = [date.text, ownerName, nativeCensorModel(found), ownerName, nativeCensorModel(ending)];
  } else {
    const petId = payload[1];
    const pet = nativeHistoryPersonById(people, petId);
    const petName = nativePersonName(pet);
    const forPet = personalHistoryResourceText(111, 'eventt1110');
    const found = personalHistoryResourceText(111, 'eventt1111');
    if (!forPet || !found) return null;
    segments = [date.text, petName, nativeCensorModel(forPet), petName, nativeCensorModel(found), ownerName, nativeCensorModel(ending)];
  }
  return {
    eventId,
    ownerId,
    ownerResolved: Boolean(owner),
    ...(eventId === 111 ? { petId: payload[1], petResolved: Boolean(nativeHistoryPersonById(people, payload[1])) } : {}),
    resourceKey: eventId === 110
      ? `event0 + native-year(${date.year}) + event1 + name{${ownerId}} + eventt1100 + name{${ownerId}} + eventt1101`
      : `event0 + native-year(${date.year}) + event1 + name{${payload[1]}} + eventt1110 + name{${payload[1]}} + eventt1111 + name{${ownerId}} + eventt1101`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

function nativeEvent112PetTransformationHistory(record, people) {
  const payload = record?.payload;
  const nativeInputPayload = record?.nativeInputPayload;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  const nativeYearIsKnown = record?.nativeYearKnown === true && validInt32(record.nativeYear);
  if (record?.eventId !== 112
    || (record.nativeYearKnown === true && !nativeYearIsKnown)
    || (record.nativeYearKnown === false && record.nativeYear !== undefined && record.nativeYear !== null)
    || record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 3
    || !payload.every(validInt32) || payload[0] !== 112 || payload[1] < 0 || payload[2] < 0
    || (record.relatedPersonId !== undefined && record.relatedPersonId !== payload[1])
    || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 4
    || !nativeInputPayload.every(validInt32)
    || nativeInputPayload[0] !== (nativeYearIsKnown ? record.nativeYear : 0)
    || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

  const date = capturedYearSegments(record, 112);
  const text = personalHistoryResourceText(112, 'eventt1120');
  if (!date || !text) return null;

  const ownerId = payload[1];
  const petId = payload[2];
  const owner = nativeHistoryPersonById(people, ownerId);
  const pet = nativeHistoryPersonById(people, petId);
  const segments = [date.text, nativePersonName(owner), nativeCensorModel(text), nativePersonName(pet)];
  return {
    eventId: 112,
    ownerId,
    ownerResolved: Boolean(owner),
    petId,
    petResolved: Boolean(pet),
    resourceKey: `event0 + native-year(${date.year}) + event1 + name{${ownerId}} + eventt1120 + name{${petId}}`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
  };
}

function nativeEvent115PersonalHistory(record, people) {
  const payload = record?.payload;
  const nativeInputPayload = record?.nativeInputPayload;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  const nativeYearIsKnown = record?.nativeYearKnown === true && validInt32(record.nativeYear);
  if (record?.eventId !== 115
    || (record.nativeYearKnown === true && !nativeYearIsKnown)
    || (record.nativeYearKnown === false && record.nativeYear !== undefined && record.nativeYear !== null)
    || record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 3
    || !payload.every(validInt32) || payload[0] !== 115 || payload[1] < -1 || payload[2] < 0
    || (record.relatedPersonId !== undefined && record.relatedPersonId !== payload[2])
    || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 4
    || !nativeInputPayload.every(validInt32)
    || nativeInputPayload[0] !== (nativeYearIsKnown ? record.nativeYear : 0)
    || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

  const date = capturedYearSegments(record, 115);
  const jealousy = personalHistoryResourceText(115, 'eventt1150');
  const because = personalHistoryResourceText(115, 'eventt1151');
  const injury = personalHistoryResourceText(115, 'eventt1152');
  if (!date || !jealousy || !because || !injury) return null;

  const petId = payload[1];
  const partnerPersonId = payload[2];
  const petName = nativePersonName(nativeHistoryPersonById(people, petId));
  const partnerName = nativePersonName(nativeHistoryPersonById(people, partnerPersonId));
  const segments = [
    date.text,
    petName,
    nativeCensorModel(jealousy),
    partnerName,
    nativeCensorModel(because),
    petName,
    nativeCensorModel(injury),
  ];
  return {
    eventId: 115,
    petId,
    petResolved: Boolean(nativeHistoryPersonById(people, petId)),
    partnerPersonId,
    partnerResolved: Boolean(nativeHistoryPersonById(people, partnerPersonId)),
    relatedPersonId: partnerPersonId,
    resourceKey: `event0 + native-year(${date.year}) + event1 + name{${petId}} + eventt1150 + name{${partnerPersonId}} + eventt1151 + name{${petId}} + eventt1152`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstruct the paired relationship-history rows written by callbacks 113/114. */
function nativeEvent113114PersonalHistory(record, people) {
  const eventId = record?.eventId;
  const payload = record?.payload;
  const nativeInputPayload = record?.nativeInputPayload;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  const nativeYearIsKnown = record?.nativeYearKnown === true && validInt32(record.nativeYear);
  if (![113, 114].includes(eventId)
    || (record.nativeYearKnown === true && !nativeYearIsKnown)
    || (record.nativeYearKnown === false && record.nativeYear !== undefined && record.nativeYear !== null)
    || record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 3
    || !payload.every(validInt32) || payload[0] !== eventId
    || payload[1] < 0 || payload[2] < 0 || payload[1] === payload[2]
    || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 4
    || !nativeInputPayload.every(validInt32)
    || nativeInputPayload[0] !== (nativeYearIsKnown ? record.nativeYear : 0)
    || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

  const date = capturedYearSegments(record, eventId);
  const conjunction = personalHistoryResourceText(113, 'eventt1130');
  const outcomeKey = eventId === 113 ? 'eventt1132' : 'eventt1140';
  const outcome = personalHistoryResourceText(eventId, outcomeKey);
  if (!date || !conjunction || !outcome) return null;

  const sourcePersonId = payload[1];
  const candidatePersonId = payload[2];
  const source = nativeHistoryPersonById(people, sourcePersonId);
  const candidate = nativeHistoryPersonById(people, candidatePersonId);
  const segments = [
    date.text,
    nativePersonName(source),
    nativeCensorModel(conjunction),
    nativePersonName(candidate),
    nativeCensorModel(outcome),
  ];
  return {
    eventId,
    sourcePersonId,
    sourcePersonResolved: Boolean(source),
    candidatePersonId,
    candidatePersonResolved: Boolean(candidate),
    namePersonReferences: [
      { segmentIndex: 1, personId: sourcePersonId },
      { segmentIndex: 3, personId: candidatePersonId },
    ],
    resourceKey: `event0 + native-year(${date.year}) + event1 + name{${sourcePersonId}} + eventt1130 + name{${candidatePersonId}} + ${outcomeKey}`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

function nativeEvent117138PersonalHistory(record, people) {
  const payload = record?.payload;
  const nativeInputPayload = record?.nativeInputPayload;
  const eventId = record?.eventId;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  const nativeYearIsKnown = record?.nativeYearKnown === true && validInt32(record.nativeYear);
  if (![117, 138].includes(eventId)
    || (record.nativeYearKnown === true && !nativeYearIsKnown)
    || (record.nativeYearKnown === false && record.nativeYear !== undefined && record.nativeYear !== null)
    || record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 3
    || !payload.every(validInt32) || payload[0] !== eventId || payload[1] < -1 || payload[2] < 0
    || (record.relatedPersonId !== undefined && record.relatedPersonId !== payload[2])
    || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 4
    || !nativeInputPayload.every(validInt32)
    || nativeInputPayload[0] !== (nativeYearIsKnown ? record.nativeYear : 0)
    || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

  const date = capturedYearSegments(record, eventId);
  const loss = personalHistoryResourceText(eventId, eventId === 117 ? 'eventt1170' : 'eventt1380');
  const yearning = personalHistoryResourceText(117, 'eventt1171');
  const guilt = personalHistoryResourceText(117, 'eventt1172');
  if (!date || !loss || !yearning || !guilt) return null;

  const petId = payload[1];
  const ownerPersonId = payload[2];
  const petName = nativePersonName(nativeHistoryPersonById(people, petId));
  const ownerName = nativePersonName(nativeHistoryPersonById(people, ownerPersonId));
  const segments = [
    date.text,
    petName,
    nativeCensorModel(loss),
    petName,
    nativeCensorModel(yearning),
    ownerName,
    nativeCensorModel(guilt),
  ];
  return {
    eventId,
    petId,
    petResolved: Boolean(nativeHistoryPersonById(people, petId)),
    ownerPersonId,
    ownerResolved: Boolean(nativeHistoryPersonById(people, ownerPersonId)),
    relatedPersonId: ownerPersonId,
    resourceKey: `event0 + native-year(${date.year}) + event1 + name{${petId}} + ${eventId === 117 ? 'eventt1170' : 'eventt1380'} + name{${petId}} + eventt1171 + name{${ownerPersonId}} + eventt1172`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

export function nativeInfoPersonName(person) {
  return nativePersonBaseName(person);
}

function nativeHistoryPersonById(people, personId) {
  return people instanceof Map
    ? people.get(personId)
    : people.find((candidate) => candidate?.id === personId);
}

function nativeHistoryEquipmentById(equipment, categoryId, nativeId, rng = null) {
  const records = equipment instanceof Map ? [...equipment.values()] : equipment;
  if (!Array.isArray(records)) return null;
  const matches = records.filter((candidate) => candidate?.categoryId === categoryId
    && candidate?.nativeId === nativeId);
  if (matches.length !== 1) return null;
  const record = matches[0];
  const colorLevel = Number.isSafeInteger(record.nativeColorLevel)
    ? record.nativeColorLevel
    : Number.isSafeInteger(record.level) ? record.level : null;
  let name = typeof record._name === 'string'
    ? record._name
    : typeof record.nativeName === 'string'
      ? record.nativeName
      : record.nativeNameKnown === true
        || record.nativeNameCoverage === 'verified-equip-initname-name-format'
        || record.nativeSaveRecordProjectable === true
        ? record.name
        : null;
  let nameSource = 'native-equip-_name';
  if (name === '') {
    const category = EQUIPMENT_CATEGORIES[categoryId];
    const subtypeId = Number.isSafeInteger(record.nativeType1) ? record.nativeType1 : record.subtypeId;
    const suffixes = NATIVE_EQUIPMENT_NAME_SUFFIX_POOL;
    if (!category || !Number.isSafeInteger(colorLevel) || colorLevel < 0
      || colorLevel >= EQUIPMENT_TIERS.length || !Number.isSafeInteger(subtypeId)
      || subtypeId < 0 || subtypeId >= category.subtypes.length
      || (record.nativeArchiveManaged === true && !record.nativeRecord)
      || typeof rng?.rangeInt !== 'function' || !suffixes.length) return null;
    const firstIndex = rng.rangeInt(0, suffixes.length);
    if (!Number.isSafeInteger(firstIndex) || firstIndex < 0 || firstIndex >= suffixes.length) return null;
    const secondIndex = rng.rangeInt(0, suffixes.length);
    if (!Number.isSafeInteger(secondIndex) || secondIndex < 0 || secondIndex >= suffixes.length) return null;
    const firstSuffix = suffixes[firstIndex];
    const secondSuffix = suffixes[secondIndex];
    name = `${EQUIPMENT_TIERS[colorLevel]}${category.subtypes[subtypeId]}·${firstSuffix}${secondSuffix}`;
    record._name = name;
    record.nativeName = name;
    record.nativeNameKnown = true;
    record.name = name;
    const nativeRecord = record.nativeRecord ?? record;
    nativeRecord._name = name;
    if (colorLevel >= 6) {
      record.soulname = secondSuffix;
      nativeRecord.soulname = secondSuffix;
    }
    nameSource = 'native-equip-initname';
  }
  return typeof name === 'string' && name.length > 0
    ? { record, name, colorLevel, nameSource }
    : null;
}

function capturedYearSegments(record, eventId) {
  const hasNativeYear = record?.nativeYearKnown === true && Number.isSafeInteger(record.nativeYear)
    && record.nativeYear >= -0x80000000 && record.nativeYear <= 0x7fffffff;
  if ((record?.nativeYearKnown === true && !hasNativeYear)
    || (record?.nativeYearKnown === false && record.nativeYear !== undefined && record.nativeYear !== null)
    || (record?.nativeYearKnown === undefined && record.nativeYear !== undefined)
    || (record?.nativeYearKnown !== undefined && record.nativeYearKnown !== true && record.nativeYearKnown !== false)) return null;
  const year = hasNativeYear
    ? String(record.nativeYear)
    : record?.season?.match(/^\s*第\s*(\d+)\s*年/)?.[1] ?? null;
  const prefix = personalHistoryResourceText(eventId, 'event0');
  const unit = personalHistoryResourceText(eventId, 'event1');
  if (!year || !prefix || !unit) return null;
  const segments = [prefix, year, unit];
  return {
    year,
    segments,
    text: segments.join(''),
    yearSource: hasNativeYear ? 'native-root-ints-year-cache' : 'prototype-calendar-captured-at-event',
  };
}

function nativeRelevelText(eventId, level, stage) {
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  if (!validInt32(level) || !validInt32(stage)) return null;

  const levelKey = `level_l${level}`;
  const levelText = personalHistoryResourceText(eventId, levelKey);
  if (!levelText) return null;
  if (level === 9) return { text: levelText, levelKey, stageKey: null };

  let stageValue = stage;
  let stagePrefix;
  if (level <= 1) {
    if (stageValue >= 10) stageValue = 9;
    stagePrefix = 'level_s0';
  } else {
    stagePrefix = 'level_s1';
  }
  const stageKey = `${stagePrefix}${stageValue}`;
  const stageText = personalHistoryResourceText(eventId, stageKey);
  if (!stageText) return null;
  return { text: `${levelText}${stageText}`, levelKey, stageKey };
}

const NATIVE_BREAKTHROUGH_CHANCE_EVENT_SUFFIX_KEYS = Object.freeze({
  29: 'eventt291',
  30: 'eventt300',
  31: 'eventt310',
});

function nativeBreakthroughChanceHistory(record) {
  const eventId = record?.eventId;
  const suffixKey = NATIVE_BREAKTHROUGH_CHANCE_EVENT_SUFFIX_KEYS[eventId];
  if (!suffixKey) return null;

  const payload = record.payload;
  const nativeInputPayload = record.nativeInputPayload;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  const nativeJobType = payload?.[1];
  const breakthroughChanceIncrease = payload?.[2];
  if (record.nativeYearKnown !== true || !validInt32(record.nativeYear)
    || !Array.isArray(payload) || payload.length !== 3 || payload[0] !== eventId
    || !payload.every(validInt32)
    || nativeJobType < 0 || nativeJobType > 6 || breakthroughChanceIncrease < 0
    || record.nativeJobType !== nativeJobType
    || record.breakthroughChanceIncrease !== breakthroughChanceIncrease
    || record.payloadOffset !== 1
    || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 4
    || !nativeInputPayload.every(validInt32)
    || nativeInputPayload[0] !== record.nativeYear
    || nativeInputPayload[1] !== eventId
    || nativeInputPayload[2] !== nativeJobType
    || nativeInputPayload[3] !== breakthroughChanceIncrease) return null;

  const date = capturedYearSegments(record, eventId);
  const lead = personalHistoryResourceText(eventId, 'eventt290');
  const jobTypeKey = `jobt${nativeJobType}`;
  const jobTypeText = personalHistoryResourceText(eventId, jobTypeKey);
  const suffix = personalHistoryResourceText(eventId, suffixKey);
  if (!date || !lead || !jobTypeText || !suffix) return null;

  const nativeOutputSegments = [
    ...date.segments,
    lead,
    jobTypeText,
    suffix,
    String(breakthroughChanceIncrease),
    '%',
  ];
  return {
    eventId,
    resourceKey: `event0 + native-year(${date.year}) + event1 + eventt290 + ${jobTypeKey} + ${suffixKey} + breakthroughChanceIncrease.ToString() + %`,
    text: nativeOutputSegments.join(''),
    segments: nativeOutputSegments,
    nativeOutputSegments,
    nativeJobType,
    jobTypeResourceKey: jobTypeKey,
    breakthroughChanceIncrease,
    breakthroughChanceResourceKey: suffixKey,
    nativePercentSuffix: '%',
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

function nativeRelationshipProposalPersonalHistory(record, people, eventId, outcomeKey) {
  const payload = record?.payload;
  const familyCode = payload?.[1];
  const partnerPersonId = payload?.[2];
  const date = capturedYearSegments(record, eventId);
  const prefix = personalHistoryResourceText(eventId, 'eventt780');
  const noFamily = eventId === 79 && familyCode === -1;
  const familyPrefix = noFamily ? null : personalHistoryResourceText(eventId, 'fami');
  const possessive = noFamily ? null : personalHistoryResourceText(eventId, 'de');
  const suffix = personalHistoryResourceText(eventId, outcomeKey);
  if (!date || !prefix || (!noFamily && (!familyPrefix || !possessive)) || !suffix
    || !Array.isArray(payload) || payload.length !== 3 || payload[0] !== eventId
    || !Number.isSafeInteger(familyCode) || (familyCode < 0 && !noFamily)
    || !Number.isSafeInteger(partnerPersonId) || partnerPersonId < 0) return null;

  const familyName = noFamily ? null : personalHistoryResourceText(eventId, `fami${familyCode}`);
  if (!noFamily && !familyName) return null;
  const partner = nativeHistoryPersonById(people, partnerPersonId);
  const nativeOutputSegments = [
    noFamily
      ? `${date.text}${prefix}`
      : `${date.text}${prefix}${familyPrefix}${familyName}${possessive}`,
    nativePersonName(partner),
    suffix,
  ];
  return {
    eventId,
    resourceKey: `event0 + captured-year(${date.year}) + event1 + eventt780${noFamily ? '' : ` + fami + fami${familyCode} + de`} + name{${partnerPersonId}} + ${outcomeKey}`,
    text: nativeOutputSegments.join(''),
    segments: nativeOutputSegments,
    nativeOutputSegments,
    familyCode,
    familyName,
    partnerPersonId,
    partnerPersonResolved: Boolean(partner),
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

function nativeLegacyNameForHistory(legacyId, legacies) {
  if (!Number.isInteger(legacyId) || legacyId < 0) return null;
  const legacy = legacies.find((candidate) => candidate?.id === legacyId);
  if (!legacy) return { text: NATIVE_LEGACY_MISSING_LABEL, resolved: false };
  const result = resolveNativeLegacyName(legacy);
  if (typeof result.name !== 'string') return null;
  return { text: nativeCensorModel(result.name), resolved: true };
}

function nativeAddayPersonalHistory(record, people) {
  const eventId = record?.eventId;
  if (![103, 104, 107, 108, 109].includes(eventId)) return null;

  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  const payload = record.payload;
  const expectedLength = eventId === 103 || eventId === 104 ? 3 : eventId === 107 ? 1 : 2;
  if (record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== expectedLength
    || !payload.every(validInt32) || payload[0] !== eventId
    || payload.slice(1).some((personId) => personId < 0)) return null;

  const nativeInputPayload = record.nativeInputPayload;
  const expectedInputYear = record.nativeYearKnown === true ? record.nativeYear : 0;
  if ((record.nativeYearKnown === true && !validInt32(record.nativeYear))
    || (record.nativeYearKnown === false && record.nativeYear !== undefined && record.nativeYear !== null)
    || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== payload.length + 1
    || !nativeInputPayload.every(validInt32) || nativeInputPayload[0] !== expectedInputYear
    || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

  const date = capturedYearSegments(record, eventId);
  if (!date) return null;
  const nameFor = (personId) => nativePersonName(nativeHistoryPersonById(people, personId));
  let nativeOutputSegments;
  let resourceKey;

  if (eventId === 103 || eventId === 104) {
    const [sourcePersonId, partnerPersonId] = payload.slice(1);
    const source = nameFor(sourcePersonId);
    const partner = nameFor(partnerPersonId);
    const neglect = personalHistoryResourceText(eventId, 'eventt1030');
    const asksToBreakUp = personalHistoryResourceText(eventId, 'eventt1031');
    // The pinned native formatter emits this comma as a literal array segment;
    // it is not a localized resource key.
    const comma = '，';
    if (!neglect || !asksToBreakUp) return null;
    nativeOutputSegments = [date.text, source, neglect, partner, comma, partner, asksToBreakUp];
    resourceKey = `event0 + year + event1 + name{${sourcePersonId}} + eventt1030 + name{${partnerPersonId}} + ， + name{${partnerPersonId}} + eventt1031`;
    if (eventId === 104) {
      const regret = personalHistoryResourceText(eventId, 'eventt1040');
      if (!regret) return null;
      nativeOutputSegments.push(source, regret);
      resourceKey += ` + name{${sourcePersonId}} + eventt1040`;
    }
    return {
      eventId,
      sourcePersonId,
      sourcePersonResolved: Boolean(nativeHistoryPersonById(people, sourcePersonId)),
      partnerPersonId,
      partnerPersonResolved: Boolean(nativeHistoryPersonById(people, partnerPersonId)),
      resourceKey,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (eventId === 107) {
    const eventText = personalHistoryResourceText(107, 'eventt1070');
    if (!eventText) return null;
    nativeOutputSegments = [`${date.text}${nativeCensorModel(eventText)}`];
    resourceKey = `event0 + year + event1 + eventt1070`;
  } else {
    const sourcePersonId = payload[1];
    const source = nameFor(sourcePersonId);
    const openingKey = eventId === 108 ? 'eventt1080' : 'eventt1090';
    const opening = personalHistoryResourceText(eventId, openingKey);
    const ending = personalHistoryResourceText(eventId, 'eventt1081');
    if (!opening || !ending) return null;
    nativeOutputSegments = [date.text, source, nativeCensorModel(opening), source, nativeCensorModel(ending)];
    resourceKey = `event0 + year + event1 + name{${sourcePersonId}} + ${openingKey} + name{${sourcePersonId}} + eventt1081`;
  }

  return {
    eventId,
    ...(eventId === 107 ? {} : {
      sourcePersonId: payload[1],
      sourcePersonResolved: Boolean(nativeHistoryPersonById(people, payload[1])),
    }),
    resourceKey,
    text: nativeOutputSegments.join(''),
    segments: nativeOutputSegments,
    nativeOutputSegments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

function nativeAddayPartnerChildHistory(record, people) {
  const payload = record?.payload;
  const nativeInputPayload = record?.nativeInputPayload;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  if (record?.eventId !== 88 || record.nativeYearKnown !== true
    || !validInt32(record.nativeYear) || record.payloadOffset !== 1
    || !Array.isArray(payload) || payload.length !== 3
    || !payload.every(validInt32) || payload[0] !== 88
    || payload[1] < 0 || payload[2] < 0
    || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 4
    || !nativeInputPayload.every(validInt32)
    || nativeInputPayload[0] !== record.nativeYear
    || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

  const date = capturedYearSegments(record, 88);
  const conjunction = personalHistoryResourceText(88, 'eventt880');
  const birthText = personalHistoryResourceText(88, 'eventt881');
  if (!date || !conjunction || !birthText) return null;

  const partnerPersonId = payload[1];
  const childPersonId = payload[2];
  const partner = nativeHistoryPersonById(people, partnerPersonId);
  const child = nativeHistoryPersonById(people, childPersonId);
  const nativeOutputSegments = [
    `${date.text}${nativeCensorModel(conjunction)}`,
    nativePersonName(partner),
    nativeCensorModel(birthText),
    nativePersonName(child),
  ];
  return {
    eventId: 88,
    resourceKey: `event0 + native-year(${date.year}) + event1 + eventt880 + name{${partnerPersonId}} + eventt881 + name{${childPersonId}}`,
    partnerPersonId,
    partnerPersonResolved: Boolean(partner),
    childPersonId,
    childPersonResolved: Boolean(child),
    text: nativeOutputSegments.join(''),
    segments: nativeOutputSegments,
    nativeOutputSegments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

function nativeAddayPar0GiftPersonalHistory(record, people, equipment) {
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  const nativeYearIsKnown = record?.nativeYearKnown === true && validInt32(record.nativeYear);
  const payload = record?.payload;
  const nativeInputPayload = record?.nativeInputPayload;
  if ((record?.nativeYearKnown === true && !nativeYearIsKnown)
    || (record?.nativeYearKnown === false && record.nativeYear !== undefined && record.nativeYear !== null)
    || (record?.nativeYearKnown !== true && record?.nativeYearKnown !== false)
    || (record.historyKind !== undefined && record.historyKind !== 'native-adday-par0-gift')
    || record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 5
    || !payload.every(validInt32) || payload[0] !== 179
    || payload[1] < 0 || payload[2] < 0 || payload[1] === payload[2]
    || payload[3] < 0 || payload[3] > 4 || payload[4] < 0
    || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 6
    || !nativeInputPayload.every(validInt32)
    || nativeInputPayload[0] !== (nativeYearIsKnown ? record.nativeYear : 0)
    || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])
    || record.sourcePersonId !== payload[1]
    || record.recipientPersonId !== payload[2]
    || record.equipmentType !== payload[3]
    || record.equipmentId !== payload[4]
    || (record.equipmentCategoryId !== undefined && record.equipmentCategoryId !== payload[3])
    || (record.historyPersonId !== undefined
      && record.historyPersonId !== payload[1] && record.historyPersonId !== payload[2])) return null;

  const date = capturedYearSegments(record, 179);
  const giftText = personalHistoryResourceText(179, 'eventt1790');
  const sourcePersonId = payload[1];
  const recipientPersonId = payload[2];
  const equipmentCategoryId = payload[3];
  const equipmentId = payload[4];
  const source = nativeHistoryPersonById(people, sourcePersonId);
  const recipient = nativeHistoryPersonById(people, recipientPersonId);
  const item = nativeHistoryEquipmentById(equipment, equipmentCategoryId, equipmentId);
  if (!date || !giftText || !item) return null;

  const nativeOutputSegments = [
    date.text,
    nativePersonName(source),
    nativeCensorModel(giftText),
    nativePersonName(recipient),
    item.name,
  ];
  return {
    eventId: 179,
    sourcePersonId,
    sourcePersonResolved: Boolean(source),
    recipientPersonId,
    recipientPersonResolved: Boolean(recipient),
    equipmentType: equipmentCategoryId,
    equipmentCategoryId,
    equipmentId,
    equipmentResolved: true,
    equipmentName: item.name,
    equipmentNameSource: item.nameSource,
    resourceKey: `event0 + ${date.yearSource === 'native-root-ints-year-cache' ? 'native' : 'captured'}-year(${date.year}) + event1 + name{${sourcePersonId}} + eventt1790 + name{${recipientPersonId}} + equip${equipmentCategoryId}_${equipmentId}`,
    text: nativeOutputSegments.join(''),
    segments: nativeOutputSegments,
    nativeOutputSegments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Render only personal-history text whose native formatter key is confirmed. */
export function nativePersonHistoryDisplay(record, {
  people = [], legacies = [], books = [], equipment = [], sectName = null, includeYearPrefix = false, rng = null,
} = {}) {
  const resource = confirmedPersonalHistoryText(record?.eventId);
  if (record?.nativeTimeValue !== null || record?.nativeTimeKnown !== false
    || typeof record?.season !== 'string') return null;

  if (Object.hasOwn(NATIVE_BREAKTHROUGH_CHANCE_EVENT_SUFFIX_KEYS, record.eventId)) {
    return nativeBreakthroughChanceHistory(record);
  }

  if ([103, 104, 107, 108, 109].includes(record?.eventId)) {
    return nativeAddayPersonalHistory(record, people);
  }

  if (record?.eventId === 88) {
    return nativeAddayPartnerChildHistory(record, people);
  }

  if ([122, 123].includes(record?.eventId)) {
    return nativeAddayFamilySevenHistory(record, people);
  }

  if ([118, 119].includes(record?.eventId)) {
    return nativeEvent118119PersonalHistory(record, people);
  }

  if (record?.eventId === 179) {
    return nativeAddayPar0GiftPersonalHistory(record, people, equipment);
  }

  if ([566, 568].includes(record?.eventId)) {
    return nativeAddayGuestPersonalHistory(record, people);
  }

  if ([110, 111].includes(record?.eventId)) {
    return nativeEvent110111PersonalHistory(record, people);
  }

  if (record?.eventId === 112) {
    return nativeEvent112PetTransformationHistory(record, people);
  }

  if (record?.eventId === 113 || record?.eventId === 114) {
    return nativeEvent113114PersonalHistory(record, people);
  }

  if (record?.eventId === 115) {
    return nativeEvent115PersonalHistory(record, people);
  }

  if (record?.eventId === 117 || record?.eventId === 138) {
    return nativeEvent117138PersonalHistory(record, people);
  }

  if (record?.eventId === 14) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    const nativeYearIsKnown = record.nativeYearKnown === true && validInt32(record.nativeYear);
    const [eventId, equipmentCategoryId, equipmentId, masterPersonId, candidateAge] = payload ?? [];
    if ((record.nativeYearKnown === true && !nativeYearIsKnown)
      || (record.nativeYearKnown === false && record.nativeYear !== undefined && record.nativeYear !== null)
      || (record.nativeYearKnown !== true && record.nativeYearKnown !== false)
      || record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 5
      || !payload.every(validInt32) || eventId !== 14
      || equipmentCategoryId < 0 || equipmentCategoryId > 4 || equipmentId < 0
      || masterPersonId < 0 || candidateAge < 0
      || (record.equipmentCategoryId !== undefined && record.equipmentCategoryId !== equipmentCategoryId)
      || (record.equipmentId !== undefined && record.equipmentId !== equipmentId)
      || (record.masterPersonId !== undefined && record.masterPersonId !== masterPersonId)
      || (record.candidateAge !== undefined && record.candidateAge !== candidateAge)
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 6
      || !nativeInputPayload.every(validInt32)
      || nativeInputPayload[0] !== (nativeYearIsKnown ? record.nativeYear : 0)
      || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

    const date = capturedYearSegments(record, 14);
    const opening = personalHistoryResourceText(14, 'ieventt140');
    const closing = personalHistoryResourceText(14, 'color');
    const ending = personalHistoryResourceText(14, 'ieventt141');
    const item = nativeHistoryEquipmentById(equipment, equipmentCategoryId, equipmentId, rng);
    if (!date || !opening || !closing || !ending || !item
      || !Number.isSafeInteger(item.colorLevel)
      || item.colorLevel < 0 || item.colorLevel >= NATIVE_EQUIPMENT_LEVEL_COLORS.length) return null;

    // Native infohistory.re reads only year, category and equipment ID for this
    // formatter; its writer's master-ID and age tail fields are not shown. Its
    // get_name lazily fills an empty _name using two int Range calls. This path
    // accepts only an explicitly injected native RNG; it never draws from an
    // unaligned process-global stream while rendering or replaying an archive.
    const color = NATIVE_EQUIPMENT_LEVEL_COLORS[item.colorLevel];
    // The native inner String[] slots are event0, year, event1, ieventt140,
    // relvcolors, equip.get_name, color, ieventt141; the joined text occupies
    // outer slot 0 while outer slots 1 and 2 remain null.
    const text = `${date.text}${nativeCensorModel(opening)}<color=${color}>${item.name}${closing}${nativeCensorModel(ending)}`;
    return {
      eventId: 14,
      equipmentCategoryId,
      equipmentId,
      equipmentName: item.name,
      equipmentNameSource: item.nameSource,
      equipmentLevel: item.colorLevel,
      equipmentColor: color,
      masterPersonId,
      candidateAge,
      resourceKey: `event0 + ${date.yearSource === 'native-root-ints-year-cache' ? 'native' : 'captured'}-year(${date.year}) + event1 + ieventt140 + relvcolors(level=${item.colorLevel}) + equip.get_name(_name) + color + ieventt141`,
      text,
      segments: [text],
      nativeOutputSegments: [text, null, null],
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record?.eventId === 15) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    const nativeYearIsKnown = record.nativeYearKnown === true && validInt32(record.nativeYear);
    const candidatePersonId = payload?.[1];
    if ((record.nativeYearKnown === true && !nativeYearIsKnown)
      || (record.nativeYearKnown === false && record.nativeYear !== undefined && record.nativeYear !== null)
      || (record.nativeYearKnown !== true && record.nativeYearKnown !== false)
      || record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 2
      || !payload.every(validInt32) || payload[0] !== 15 || candidatePersonId < 0
      || (record.candidatePersonId !== undefined && record.candidatePersonId !== candidatePersonId)
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 3
      || !nativeInputPayload.every(validInt32)
      || nativeInputPayload[0] !== (nativeYearIsKnown ? record.nativeYear : 0)
      || nativeInputPayload[1] !== 15 || nativeInputPayload[2] !== candidatePersonId) return null;

    const date = capturedYearSegments(record, 15);
    const opening = personalHistoryResourceText(15, 'ieventt150');
    const ending = personalHistoryResourceText(15, 'ieventt151');
    if (!date || !opening || !ending) return null;
    const candidate = nativeHistoryPersonById(people, candidatePersonId);
    // Branch 0xaf5f28 creates a three-slot String[]: slot 0 concatenates
    // date + ieventt150, slot 1 resolves name{list[2]}, and slot 2 is ieventt151.
    const segments = [
      `${date.text}${nativeCensorModel(opening)}`,
      nativePersonName(candidate),
      nativeCensorModel(ending),
    ];
    return {
      eventId: 15,
      candidatePersonId,
      candidatePersonResolved: Boolean(candidate),
      resourceKey: `event0 + ${date.yearSource === 'native-root-ints-year-cache' ? 'native' : 'captured'}-year(${date.year}) + event1 + ieventt150 + name{${candidatePersonId}} + ieventt151`,
      text: segments.join(''),
      segments,
      nativeOutputSegments: segments,
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record?.eventId === 121) {
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    if (record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 3
      || !payload.every(validInt32) || payload[0] !== 121 || payload[1] < 0 || payload[2] < 0
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 4
      || !nativeInputPayload.every(validInt32)
      || nativeInputPayload[0] !== (record.nativeYearKnown === true ? record.nativeYear : 0)
      || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

    const date = capturedYearSegments(record, 121);
    const sourcePersonId = payload[1];
    const apprenticePersonId = payload[2];
    const source = nativeHistoryPersonById(people, sourcePersonId);
    const apprentice = nativeHistoryPersonById(people, apprenticePersonId);
    const eventText = personalHistoryResourceText(121, 'eventt1210');
    const ending = personalHistoryResourceText(121, 'eventt1201');
    if (!date || !eventText || !ending) return null;

    const segments = [
      date.text,
      nativePersonName(source),
      nativeCensorModel(eventText),
      nativePersonName(apprentice),
      nativeCensorModel(ending),
    ];
    return {
      eventId: 121,
      sourcePersonId,
      sourcePersonResolved: Boolean(source),
      apprenticePersonId,
      apprenticePersonResolved: Boolean(apprentice),
      resourceKey: `event0 + ${date.yearSource === 'native-root-ints-year-cache' ? 'native' : 'captured'}-year(${date.year}) + event1 + name{${sourcePersonId}} + eventt1210 + name{${apprenticePersonId}} + eventt1201`,
      text: segments.join(''),
      segments,
      nativeOutputSegments: segments,
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record.eventId === 102) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    if ((payload !== undefined && (!Array.isArray(payload) || payload.length !== 1 || payload[0] !== 102))
      || (record.payloadOffset !== undefined && record.payloadOffset !== 1)
      || (record.nativeYearKnown === true && (!Number.isSafeInteger(record.nativeYear)
        || record.nativeYear < -0x80000000 || record.nativeYear > 0x7fffffff))
      || (record.nativeYearKnown === false && record.nativeYear !== undefined && record.nativeYear !== null)
      || (nativeInputPayload !== undefined && (!Array.isArray(nativeInputPayload)
        || nativeInputPayload.length !== 2
        || !nativeInputPayload.every((value) => Number.isSafeInteger(value)
          && value >= -0x80000000 && value <= 0x7fffffff)
        || nativeInputPayload[0] !== (record.nativeYearKnown === true ? record.nativeYear : 0)
        || nativeInputPayload[1] !== 102))) return null;

    const date = capturedYearSegments(record, 102);
    const eventText = personalHistoryResourceText(102, 'ieventt1020');
    if (!date || !eventText) return null;
    const text = `${date.text}${nativeCensorModel(eventText)}`;
    return {
      eventId: 102,
      resourceKey: `event0 + ${date.yearSource === 'native-root-ints-year-cache' ? 'native' : 'captured'}-year(${date.year}) + event1 + ieventt1020`,
      text,
      segments: [text],
      nativeOutputSegments: [text],
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record.eventId === 69) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    if (record.nativeYearKnown !== true || !validInt32(record.nativeYear)
      || !Array.isArray(payload) || payload.length !== 1 || payload[0] !== 69
      || record.payloadOffset !== 1
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 2
      || !nativeInputPayload.every(validInt32)
      || nativeInputPayload[0] !== record.nativeYear || nativeInputPayload[1] !== 69) return null;

    const date = capturedYearSegments(record, 69);
    const returnText = personalHistoryResourceText(69, 'eventt690');
    if (!date || !returnText) return null;
    const nativeOutputSegments = [date.text, returnText];
    return {
      eventId: 69,
      resourceKey: `event0 + native-year(${date.year}) + event1 + eventt690`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record.eventId === 67) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    const nativeYearIsKnown = record.nativeYearKnown === true && validInt32(record.nativeYear);
    if ((record.nativeYearKnown === true && !nativeYearIsKnown)
      || (record.nativeYearKnown === false && record.nativeYear !== undefined && record.nativeYear !== null)
      || (record.nativeYearKnown !== true && record.nativeYearKnown !== false)
      || record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 1
      || !payload.every(validInt32) || payload[0] !== 67
      || (record.historyPersonId !== undefined
        && (!validInt32(record.historyPersonId) || record.historyPersonId < 0))
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 2
      || !nativeInputPayload.every(validInt32)
      || nativeInputPayload[0] !== (nativeYearIsKnown ? record.nativeYear : 0)
      || nativeInputPayload[1] !== 67) return null;

    const date = capturedYearSegments(record, 67);
    const eventText = personalHistoryResourceText(67, 'eventt670');
    if (!date || !eventText) return null;
    const nativeOutputSegments = [`${date.text}${nativeCensorModel(eventText)}`];
    return {
      eventId: 67,
      historyPersonId: record.historyPersonId,
      resourceKey: `event0 + ${date.yearSource === 'native-root-ints-year-cache' ? 'native' : 'captured'}-year(${date.year}) + event1 + eventt670`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record.eventId === 70) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    const candidatePersonId = payload?.[1];
    const sourcePersonId = payload?.[2];
    if (record.nativeYearKnown !== true || !validInt32(record.nativeYear)
      || record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 3
      || !payload.every(validInt32) || payload[0] !== 70
      || candidatePersonId < 0 || sourcePersonId < 0 || candidatePersonId === sourcePersonId
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 4
      || !nativeInputPayload.every(validInt32) || nativeInputPayload[0] !== record.nativeYear
      || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])
      || record.historyPersonId !== sourcePersonId || record.sourcePersonId !== sourcePersonId
      || record.candidatePersonId !== candidatePersonId
      || record.relatedPersonId !== candidatePersonId) return null;
    return nativeSectLostDiscipleReturnDisplay(record, { people });
  }

  if (record.eventId === 142) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    const nativeYearIsKnown = record.nativeYearKnown === true && validInt32(record.nativeYear);
    if ((record.nativeYearKnown === true && !nativeYearIsKnown)
      || (record.nativeYearKnown === false && record.nativeYear !== undefined && record.nativeYear !== null)
      || (record.nativeYearKnown !== true && record.nativeYearKnown !== false)
      || record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 5
      || !payload.every(validInt32) || payload[0] !== 142
      || payload[1] < 0 || payload[2] < 0 || payload[1] === payload[2]
      || payload[3] < 0 || payload[3] > 4 || payload[4] < 0
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 6
      || !nativeInputPayload.every(validInt32)
      || nativeInputPayload[0] !== (nativeYearIsKnown ? record.nativeYear : 0)
      || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])
      || record.sourcePersonId !== payload[1]
      || record.recipientPersonId !== payload[2]
      || record.equipmentCategoryId !== payload[3]
      || record.equipmentId !== payload[4]) return null;

    const date = capturedYearSegments(record, 142);
    const relation = personalHistoryResourceText(142, 'eventt1420');
    const giftText = personalHistoryResourceText(142, 'eventt1421');
    const sourcePersonId = payload[1];
    const recipientPersonId = payload[2];
    const equipmentCategoryId = payload[3];
    const equipmentId = payload[4];
    const source = nativeHistoryPersonById(people, sourcePersonId);
    const recipient = nativeHistoryPersonById(people, recipientPersonId);
    const item = nativeHistoryEquipmentById(equipment, equipmentCategoryId, equipmentId);
    if (!date || !relation || !giftText || !item) return null;
    const nativeOutputSegments = [
      date.text,
      nativePersonName(source),
      relation,
      nativePersonName(recipient),
      giftText,
      item.name,
    ];
    return {
      eventId: 142,
      resourceKey: `event0 + native-year(${date.year}) + event1 + name{${sourcePersonId}} + eventt1420 + name{${recipientPersonId}} + eventt1421 + equip${equipmentCategoryId}_${equipmentId}`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      sourcePersonId,
      sourcePersonResolved: Boolean(source),
      recipientPersonId,
      recipientPersonResolved: Boolean(recipient),
      equipmentCategoryId,
      equipmentId,
      equipmentName: item.name,
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record.eventId === 83) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    const nativeYearIsKnown = record.nativeYearKnown === true && validInt32(record.nativeYear);
    const opaqueReference = record.nativeOpaqueNameReference;
    if ((record.nativeYearKnown === true && !nativeYearIsKnown)
      || (record.nativeYearKnown === false && record.nativeYear !== undefined && record.nativeYear !== null)
      || (record.nativeYearKnown !== true && record.nativeYearKnown !== false)
      || record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 3
      || !payload.every(validInt32) || payload[0] !== 83 || payload[1] < 0
      || (record.historyPersonId !== undefined
        && (!Number.isInteger(record.historyPersonId) || record.historyPersonId < 0))
      || (record.sourcePersonId !== undefined && record.sourcePersonId !== payload[1])
      || (record.nameTokenPersonId !== undefined && record.nameTokenPersonId !== payload[2])
      || (opaqueReference !== undefined
        && (!opaqueReference || opaqueReference.valueKnown !== false
          || opaqueReference.surrogateValue !== payload[2]))
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 4
      || !nativeInputPayload.every(validInt32)
      || nativeInputPayload[0] !== (nativeYearIsKnown ? record.nativeYear : 0)
      || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

    const date = capturedYearSegments(record, 83);
    const middlePrefix = personalHistoryResourceText(83, 'eventt830');
    const grievance = personalHistoryResourceText(83, 'eventt831');
    const ending = personalHistoryResourceText(83, 'eventt832');
    if (!date || !middlePrefix || !grievance || !ending) return null;

    const sourcePersonId = payload[1];
    const nameTokenPersonId = payload[2];
    const source = nativeHistoryPersonById(people, sourcePersonId);
    const referencedPerson = nativeHistoryPersonById(people, nameTokenPersonId);
    const referencedName = nativePersonName(referencedPerson);
    const nativeOutputSegments = [
      date.text,
      nativePersonName(source),
      middlePrefix,
      referencedName,
      grievance,
      referencedName,
      ending,
    ];
    return {
      eventId: 83,
      resourceKey: `event0 + native-year(${date.year}) + event1 + name{${sourcePersonId}} + eventt830 + name{${nameTokenPersonId}} + eventt831 + name{${nameTokenPersonId}} + eventt832`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      historyPersonId: record.historyPersonId,
      sourcePersonId,
      sourcePersonResolved: Boolean(source),
      nameTokenPersonId,
      nameTokenPersonResolved: Boolean(referencedPerson),
      nameReferenceValueKnown: opaqueReference?.valueKnown === false
        ? false
        : record.nativeNameReferenceValueKnown !== false,
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record.eventId === 143 || record.eventId === 144) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    const nativeYearIsKnown = record.nativeYearKnown === true && validInt32(record.nativeYear);
    if ((record.nativeYearKnown === true && !nativeYearIsKnown)
      || (record.nativeYearKnown === false && record.nativeYear !== undefined && record.nativeYear !== null)
      || (record.nativeYearKnown !== true && record.nativeYearKnown !== false)
      || record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 3
      || !payload.every(validInt32) || payload[0] !== record.eventId
      || payload[1] < 0 || payload[2] < 0 || payload[1] === payload[2]
      || (record.historyPersonId !== undefined
        && record.historyPersonId !== payload[1] && record.historyPersonId !== payload[2])
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 4
      || !nativeInputPayload.every(validInt32)
      || nativeInputPayload[0] !== (nativeYearIsKnown ? record.nativeYear : 0)
      || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

    const date = capturedYearSegments(record, record.eventId);
    const movedPrefix = personalHistoryResourceText(record.eventId, 'eventt1430');
    const grievanceKey = record.eventId === 143 ? 'eventt1431' : 'eventt1440';
    const grievance = personalHistoryResourceText(record.eventId, grievanceKey);
    if (!date || !movedPrefix || !grievance) return null;

    const candidatePersonId = payload[1];
    const sourcePersonId = payload[2];
    const candidate = nativeHistoryPersonById(people, candidatePersonId);
    const source = nativeHistoryPersonById(people, sourcePersonId);
    const nativeOutputSegments = [
      date.text,
      nativePersonName(candidate),
      movedPrefix,
      nativePersonName(source),
      grievance,
    ];
    return {
      eventId: record.eventId,
      resourceKey: `event0 + native-year(${date.year}) + event1 + name{${candidatePersonId}} + eventt1430 + name{${sourcePersonId}} + ${grievanceKey}`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      candidatePersonId,
      candidatePersonResolved: Boolean(candidate),
      sourcePersonId,
      sourcePersonResolved: Boolean(source),
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record.eventId === 147) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    const nativeYearIsKnown = record.nativeYearKnown === true && validInt32(record.nativeYear);
    if ((record.nativeYearKnown === true && !nativeYearIsKnown)
      || (record.nativeYearKnown === false && record.nativeYear !== undefined && record.nativeYear !== null)
      || (record.nativeYearKnown !== true && record.nativeYearKnown !== false)
      || record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 3
      || !payload.every(validInt32) || payload[0] !== 147
      || payload[1] < 0 || payload[2] < 0 || payload[1] === payload[2]
      || (record.pillUserId !== undefined && record.pillUserId !== payload[1])
      || (record.partnerId !== undefined && record.partnerId !== payload[2])
      || (record.relatedPersonId !== undefined
        && (!validInt32(record.relatedPersonId)
          || ![payload[1], payload[2]].includes(record.relatedPersonId)
          || (record.historyPersonId !== undefined
            && record.relatedPersonId !== (record.historyPersonId === payload[1] ? payload[2] : payload[1]))))
      || (record.historyPersonId !== undefined
        && record.historyPersonId !== payload[1] && record.historyPersonId !== payload[2])
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 4
      || !nativeInputPayload.every(validInt32)
      || nativeInputPayload[0] !== (nativeYearIsKnown ? record.nativeYear : 0)
      || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

    const date = capturedYearSegments(record, 147);
    const awakening = personalHistoryResourceText(147, 'eventt1470');
    const ending = personalHistoryResourceText(147, 'eventt1471');
    if (!date || !awakening || !ending) return null;

    const pillUserId = payload[1];
    const partnerId = payload[2];
    const pillUser = nativeHistoryPersonById(people, pillUserId);
    const partner = nativeHistoryPersonById(people, partnerId);
    const nativeOutputSegments = [
      date.text,
      nativePersonName(pillUser),
      awakening,
      nativePersonName(partner),
      ending,
    ];
    return {
      eventId: 147,
      resourceKey: `event0 + ${date.yearSource === 'native-root-ints-year-cache' ? 'native' : 'captured'}-year(${date.year}) + event1 + name{${pillUserId}} + eventt1470 + name{${partnerId}} + eventt1471`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      historyPersonId: record.historyPersonId,
      pillUserId,
      pillUserResolved: Boolean(pillUser),
      partnerId,
      partnerResolved: Boolean(partner),
      infoPersonReferences: [
        { segmentIndex: 1, personId: pillUserId },
        { segmentIndex: 3, personId: partnerId },
      ],
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record.eventId === 148) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    const nativeYearIsKnown = record.nativeYearKnown === true && validInt32(record.nativeYear);
    if ((record.nativeYearKnown === true && !nativeYearIsKnown)
      || (record.nativeYearKnown === false && record.nativeYear !== undefined && record.nativeYear !== null)
      || (record.nativeYearKnown !== true && record.nativeYearKnown !== false)
      || record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 3
      || !payload.every(validInt32) || payload[0] !== 148 || payload[1] < 0 || payload[2] < 0
      || payload[1] === payload[2]
      || (record.sourcePersonId !== undefined && record.sourcePersonId !== payload[1])
      || (record.candidatePersonId !== undefined && record.candidatePersonId !== payload[2])
      || (record.historyPersonId !== undefined
        && record.historyPersonId !== payload[1] && record.historyPersonId !== payload[2])
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 4
      || !nativeInputPayload.every(validInt32)
      || nativeInputPayload[0] !== (nativeYearIsKnown ? record.nativeYear : 0)
      || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

    const date = capturedYearSegments(record, 148);
    const discovery = personalHistoryResourceText(148, 'eventt1480');
    const betrayal = personalHistoryResourceText(148, 'eventt1481');
    if (!date || !discovery || !betrayal) return null;

    const sourcePersonId = payload[1];
    const candidatePersonId = payload[2];
    const source = nativeHistoryPersonById(people, sourcePersonId);
    const candidate = nativeHistoryPersonById(people, candidatePersonId);
    const nativeOutputSegments = [
      date.text,
      nativePersonName(source),
      discovery,
      nativePersonName(candidate),
      betrayal,
    ];
    return {
      eventId: 148,
      resourceKey: `event0 + native-year(${date.year}) + event1 + name{${sourcePersonId}} + eventt1480 + name{${candidatePersonId}} + eventt1481`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      historyPersonId: record.historyPersonId,
      sourcePersonId,
      sourcePersonResolved: Boolean(source),
      candidatePersonId,
      candidatePersonResolved: Boolean(candidate),
      infoPersonReferences: [
        { segmentIndex: 1, personId: sourcePersonId },
        { segmentIndex: 3, personId: candidatePersonId },
      ],
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record.eventId === 23) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    if (record.nativeYearKnown !== true || !validInt32(record.nativeYear)
      || !Array.isArray(payload) || payload.length !== 1 || payload[0] !== 23
      || record.payloadOffset !== 1
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 2
      || !nativeInputPayload.every(validInt32)
      || nativeInputPayload[0] !== record.nativeYear || nativeInputPayload[1] !== 23) return null;

    const date = capturedYearSegments(record, 23);
    const ascensionText = personalHistoryResourceText(23, 'eventt230');
    if (!date || !ascensionText) return null;
    const text = `${date.text}${ascensionText}`;
    return {
      eventId: 23,
      resourceKey: `event0 + native-year(${date.year}) + event1 + eventt230`,
      text,
      segments: [text],
      nativeOutputSegments: [text],
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record.eventId === 71) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    if (record.nativeYearKnown !== true || !validInt32(record.nativeYear)
      || !Array.isArray(payload) || payload.length !== 3 || payload[0] !== 71
      || !payload.every(validInt32)
      || payload[1] < 0 || payload[2] < 0
      || record.payloadOffset !== 1
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 4
      || !nativeInputPayload.every(validInt32)
      || nativeInputPayload[0] !== record.nativeYear
      || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

    const date = capturedYearSegments(record, 71);
    const eventText = personalHistoryResourceText(71, 'eventt710');
    if (!date || !eventText) return null;
    const childPersonId = payload[2];
    const child = nativeHistoryPersonById(people, childPersonId);
    const nativeOutputSegments = [
      `${date.text}${eventText}`,
      nativeInfoPersonName(child),
    ];
    return {
      eventId: 71,
      resourceKey: `event0 + native-year(${date.year}) + event1 + eventt710 + info{${childPersonId}}`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      sourcePersonId: payload[1],
      childPersonId,
      childPersonResolved: Boolean(child),
      infoPersonReferences: [{ segmentIndex: 1, personId: childPersonId }],
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record.eventId === 87) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    const compactAddayPayload = Array.isArray(payload) && payload.length === 1
      && payload[0] === 87 && Array.isArray(nativeInputPayload)
      && nativeInputPayload.length === 2 && nativeInputPayload[1] === 87;
    const linkedBirthPayload = Array.isArray(payload) && payload.length === 3
      && payload[0] === 87 && payload[1] === 2 && payload[2] >= 0
      && Array.isArray(nativeInputPayload) && nativeInputPayload.length === 4
      && nativeInputPayload.slice(1).every((value, index) => value === payload[index]);
    if (record.nativeYearKnown !== true || !validInt32(record.nativeYear)
      || !Array.isArray(payload) || !payload.every(validInt32) || record.payloadOffset !== 1
      || (!compactAddayPayload && !linkedBirthPayload)
      || !nativeInputPayload.every(validInt32)
      || nativeInputPayload[0] !== record.nativeYear) return null;

    const date = capturedYearSegments(record, 87);
    const birthText = personalHistoryResourceText(87, 'ieventt870');
    if (!date || !birthText) return null;
    const text = `${date.text}${birthText}`;
    return {
      eventId: 87,
      resourceKey: `event0 + native-year(${date.year}) + event1 + ieventt870`,
      text,
      segments: [text],
      nativeOutputSegments: [text],
      ...(linkedBirthPayload ? {
        sourcePersonId: payload[2],
        birthContextCode: payload[1],
      } : { birthContextCode: null }),
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record.eventId === 53) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    if (record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 3
      || payload[0] !== 53 || !payload.every(validInt32)
      || payload[1] < 0 || payload[2] < 0
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 4
      || !nativeInputPayload.every(validInt32)
      || nativeInputPayload[0] !== (record.nativeYearKnown === true ? record.nativeYear : 0)
      || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

    const date = capturedYearSegments(record, 53);
    const intro = personalHistoryResourceText(53, 'eventt510');
    const assertion = personalHistoryResourceText(53, 'eventt511');
    const rejection = personalHistoryResourceText(53, 'eventt530');
    if (!date || !intro || !assertion || !rejection) return null;
    const callerPersonId = payload[1];
    const createdPersonId = payload[2];
    const caller = nativeHistoryPersonById(people, callerPersonId);
    const createdPerson = nativeHistoryPersonById(people, createdPersonId);
    const nativeOutputSegments = [
      `${date.text}${intro}`,
      nativeInfoPersonName(createdPerson),
      assertion,
      nativePersonName(caller),
      rejection,
    ];
    return {
      eventId: 53,
      resourceKey: `event0 + captured-year(${date.year}) + event1 + eventt510 + info{${createdPersonId}} + eventt511 + name{${callerPersonId}} + eventt530`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      callerPersonId,
      callerPersonResolved: Boolean(caller),
      createdPersonId,
      createdPersonResolved: Boolean(createdPerson),
      infoPersonReferences: [{ segmentIndex: 1, personId: createdPersonId }],
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record.eventId === 54) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    if (!Array.isArray(payload) || payload.length !== 3 || !payload.every(validInt32)
      || payload[0] !== 54 || payload[2] < 0
      || (record.payloadOffset !== undefined && record.payloadOffset !== 1)
      || (nativeInputPayload !== undefined && (!Array.isArray(nativeInputPayload)
        || nativeInputPayload.length !== 4 || !nativeInputPayload.every(validInt32)
        || nativeInputPayload[0] !== (record.nativeYearKnown === true ? record.nativeYear : 0)
        || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])))) return null;

    const date = capturedYearSegments(record, 54);
    const conflictLead = personalHistoryResourceText(54, 'eventt540');
    const familyName = personalHistoryResourceText(54, `fami${payload[1]}`);
    const possessive = personalHistoryResourceText(54, 'de');
    const conflictSuffix = personalHistoryResourceText(54, 'eventt541');
    if (!date || !conflictLead || !familyName || !possessive || !conflictSuffix) return null;

    const personId = payload[2];
    const person = nativeHistoryPersonById(people, personId);
    const nativeOutputSegments = [
      `${date.text}${conflictLead}${familyName}${possessive}`,
      nativeInfoPersonName(person),
      conflictSuffix,
    ];
    return {
      eventId: 54,
      personId,
      personResolved: Boolean(person),
      familyCode: payload[1],
      familyName,
      infoPersonReferences: [{ segmentIndex: 1, personId }],
      resourceKey: `event0 + captured-year(${date.year}) + event1 + eventt540 + fami{${payload[1]}} + de + info{${personId}} + eventt541`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record.eventId === 55) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    if (record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 6
      || !payload.every(validInt32) || payload[0] !== 55
      || payload[1] < -1 || payload[1] > 7
      || payload[2] < 0 || payload[3] < 0
      || payload[4] < 0 || payload[4] > 4 || payload[5] < 0
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 7
      || !nativeInputPayload.every(validInt32)
      || nativeInputPayload[0] !== (record.nativeYearKnown === true ? record.nativeYear : 0)
      || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

    const date = capturedYearSegments(record, 55);
    const familyCode = payload[1];
    const familyName = familyCode === -1 ? null : personalHistoryResourceText(55, `fami${familyCode}`);
    const possessive = familyCode === -1 ? null : personalHistoryResourceText(55, 'de');
    const relation = personalHistoryResourceText(55, 'eventt550');
    const giftText = personalHistoryResourceText(55, 'eventt551');
    const infoPersonId = payload[2];
    const namePersonId = payload[3];
    const equipmentCategoryId = payload[4];
    const equipmentId = payload[5];
    const infoPerson = nativeHistoryPersonById(people, infoPersonId);
    const namedPerson = nativeHistoryPersonById(people, namePersonId);
    const equipmentItem = nativeHistoryEquipmentById(equipment, equipmentCategoryId, equipmentId);
    if (!date || (familyCode !== -1 && (!familyName || !possessive))
      || !relation || !giftText || !equipmentItem) return null;

    const nativeOutputSegments = [
      familyCode === -1 ? date.text : `${date.text}${familyName}${possessive}`,
      nativeInfoPersonName(infoPerson),
      relation,
      nativePersonName(namedPerson),
      giftText,
      equipmentItem.name,
    ];
    return {
      eventId: 55,
      familyCode,
      familyName,
      infoPersonId,
      infoPersonResolved: Boolean(infoPerson),
      namePersonId,
      namePersonResolved: Boolean(namedPerson),
      infoPersonReferences: [{ segmentIndex: 1, personId: infoPersonId }],
      equipmentCategoryId,
      equipmentId,
      equipmentResolved: true,
      resourceKey: `event0 + captured-year(${date.year}) + event1${familyCode === -1 ? '' : ` + fami{${familyCode}} + de`} + info{${infoPersonId}} + eventt550 + name{${namePersonId}} + eventt551 + equip${equipmentCategoryId}_${equipmentId}`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record.eventId === 56) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    if (record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 4
      || !payload.every(validInt32) || payload[0] !== 56 || payload.slice(1).some((value) => value < 0)
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 5
      || !nativeInputPayload.every(validInt32)
      || nativeInputPayload[0] !== (record.nativeYearKnown === true ? record.nativeYear : 0)
      || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

    const date = capturedYearSegments(record, 56);
    const injuryPrefix = personalHistoryResourceText(56, 'eventt560');
    const familyName = personalHistoryResourceText(56, `fami${payload[2]}`);
    const possessive = personalHistoryResourceText(56, 'de');
    const injurySuffix = personalHistoryResourceText(56, 'eventt561');
    if (!date || !injuryPrefix || !familyName || !possessive || !injurySuffix) return null;

    const victimPersonId = payload[1];
    const attackerFamilyCode = payload[2];
    const attackerPersonId = payload[3];
    const victim = nativeHistoryPersonById(people, victimPersonId);
    const attacker = nativeHistoryPersonById(people, attackerPersonId);
    const nativeOutputSegments = [
      date.text,
      nativePersonName(victim),
      `${injuryPrefix}${familyName}${possessive}`,
      nativeInfoPersonName(attacker),
      injurySuffix,
    ];
    return {
      eventId: 56,
      victimPersonId,
      victimPersonResolved: Boolean(victim),
      attackerFamilyCode,
      attackerFamilyName: familyName,
      attackerPersonId,
      attackerPersonResolved: Boolean(attacker),
      infoPersonReferences: [{ segmentIndex: 3, personId: attackerPersonId }],
      resourceKey: `event0 + captured-year(${date.year}) + event1 + name{${victimPersonId}} + eventt560 + fami{${attackerFamilyCode}} + de + info{${attackerPersonId}} + eventt561`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record.eventId === 57) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    if (record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 6
      || !payload.every(validInt32) || payload[0] !== 57
      || payload[1] < 0 || (payload[2] !== -1 && (payload[2] < 0 || payload[2] > 7))
      || payload[3] < 0 || payload[4] < 0 || payload[4] > 4 || payload[5] < 0
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 7
      || !nativeInputPayload.every(validInt32)
      || nativeInputPayload[0] !== (record.nativeYearKnown === true ? record.nativeYear : 0)
      || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

    const date = capturedYearSegments(record, 57);
    const namePersonId = payload[1];
    const familyCode = payload[2];
    const infoPersonId = payload[3];
    const equipmentCategoryId = payload[4];
    const equipmentId = payload[5];
    const familyName = familyCode === -1 ? null : personalHistoryResourceText(57, `fami${familyCode}`);
    const possessive = familyCode === -1 ? null : personalHistoryResourceText(57, 'de');
    const framing = personalHistoryResourceText(57, 'eventt570');
    const attack = personalHistoryResourceText(57, 'eventt571');
    const damage = personalHistoryResourceText(57, 'eventt572');
    const equipmentItem = nativeHistoryEquipmentById(equipment, equipmentCategoryId, equipmentId);
    if (!date || (familyCode !== -1 && (!familyName || !possessive))
      || !framing || !attack || !damage || !equipmentItem) return null;

    const namedPerson = nativeHistoryPersonById(people, namePersonId);
    const infoPerson = nativeHistoryPersonById(people, infoPersonId);
    const nativeOutputSegments = [
      date.text,
      nativePersonName(namedPerson),
      familyCode === -1 ? framing : `${framing}${familyName}${possessive}`,
      nativeInfoPersonName(infoPerson),
      attack,
      equipmentItem.name,
      damage,
    ];
    return {
      eventId: 57,
      namePersonId,
      namePersonResolved: Boolean(namedPerson),
      familyCode,
      familyName,
      infoPersonId,
      infoPersonResolved: Boolean(infoPerson),
      infoPersonReferences: [{ segmentIndex: 3, personId: infoPersonId }],
      equipmentCategoryId,
      equipmentId,
      equipmentResolved: true,
      resourceKey: `event0 + captured-year(${date.year}) + event1 + name{${namePersonId}} + eventt570${familyCode === -1 ? '' : ` + fami{${familyCode}} + de`} + info{${infoPersonId}} + eventt571 + equip${equipmentCategoryId}_${equipmentId} + eventt572`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record.eventId === 58) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    if (record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 4
      || !payload.every(validInt32) || payload[0] !== 58
      || payload[1] < 0 || payload[2] < 0 || payload[2] > 7 || payload[3] < 0
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 5
      || !nativeInputPayload.every(validInt32)
      || nativeInputPayload[0] !== (record.nativeYearKnown === true ? record.nativeYear : 0)
      || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

    const date = capturedYearSegments(record, 58);
    const selectedPersonId = payload[1];
    const expiringPersonFamilyCode = payload[2];
    const expiringPersonId = payload[3];
    const selectedPerson = nativeHistoryPersonById(people, selectedPersonId);
    const expiringPerson = nativeHistoryPersonById(people, expiringPersonId);
    const familyName = personalHistoryResourceText(58, `fami${expiringPersonFamilyCode}`);
    const relationLead = personalHistoryResourceText(58, 'eventt580');
    const possessive = personalHistoryResourceText(58, 'de');
    const loveDescription = personalHistoryResourceText(58, 'eventt581');
    const breakthroughDescription = personalHistoryResourceText(58, 'eventt582');
    if (!date || !familyName || !relationLead || !possessive
      || !loveDescription || !breakthroughDescription) return null;

    const nativeOutputSegments = [
      date.text,
      nativePersonName(selectedPerson),
      `${relationLead}${familyName}${possessive}`,
      nativeInfoPersonName(expiringPerson),
      `${loveDescription}${breakthroughDescription}`,
    ];
    return {
      eventId: 58,
      selectedPersonId,
      selectedPersonResolved: Boolean(selectedPerson),
      expiringPersonFamilyCode,
      expiringPersonFamilyName: familyName,
      expiringPersonId,
      expiringPersonResolved: Boolean(expiringPerson),
      namePersonReferences: [{ segmentIndex: 1, personId: selectedPersonId }],
      infoPersonReferences: [{ segmentIndex: 3, personId: expiringPersonId }],
      resourceKey: `event0 + captured-year(${date.year}) + event1 + name{${selectedPersonId}} + eventt580 + fami{${expiringPersonFamilyCode}} + de + info{${expiringPersonId}} + eventt581 + eventt582`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record.eventId === 61 || record.eventId === 62) {
    const eventId = record.eventId;
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= 0 && value <= 0x7fffffff;
    const validSignedInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    const expectedLength = eventId === 61 ? 4 : 2;
    const validPayload = Array.isArray(payload) && payload.length === expectedLength
      && payload[0] === eventId
      && (eventId === 61
        ? validInt32(payload[1]) && validInt32(payload[2]) && validSignedInt32(payload[3])
        : payload.every(validInt32));
    if (record.payloadOffset !== 1 || !Array.isArray(payload)
      || !validPayload
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== expectedLength + 1
      || !validSignedInt32(nativeInputPayload[0])
      || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])
      || nativeInputPayload[0] !== (record.nativeYearKnown === true ? record.nativeYear : 0)
    ) return null;

    const date = capturedYearSegments(record, eventId);
    const sourcePersonId = payload[1];
    const source = nativeHistoryPersonById(people, sourcePersonId);
    if (eventId === 62) {
      const lead = personalHistoryResourceText(62, 'eventt620');
      const suffix = personalHistoryResourceText(62, 'eventt621');
      if (!date || !lead || !suffix) return null;
      const segments = [`${date.text}${lead}`, nativeInfoPersonName(source), suffix];
      return {
        eventId,
        sourcePersonId,
        sourcePersonResolved: Boolean(source),
        infoPersonReferences: [{ segmentIndex: 1, personId: sourcePersonId }],
        resourceKey: `event0 + captured-year(${date.year}) + event1 + eventt620 + info{${sourcePersonId}} + eventt621`,
        text: segments.join(''),
        segments,
        nativeOutputSegments: segments,
        capturedSeason: record.season,
        yearSource: date.yearSource,
        timeSource: date.yearSource,
      };
    }

    const bounty = payload[2];
    const unitFlag = payload[3];
    const lead = personalHistoryResourceText(61, 'eventt610');
    const suffix = personalHistoryResourceText(61, 'eventt611');
    const money = personalHistoryResourceText(61, 'money');
    const wan = unitFlag === 0 ? null : personalHistoryResourceText(61, 'wan');
    if (!date || !lead || !suffix || !money || (unitFlag !== 0 && !wan)) return null;
    const bountyText = `${suffix}${bounty}${wan ?? ''}${money}`;
    const segments = [`${date.text}${lead}`, nativeInfoPersonName(source), bountyText];
    return {
      eventId,
      sourcePersonId,
      sourcePersonResolved: Boolean(source),
      bountyAmount: bounty,
      bountyDisplayFlag: unitFlag,
      infoPersonReferences: [{ segmentIndex: 1, personId: sourcePersonId }],
      resourceKey: `event0 + captured-year(${date.year}) + event1 + eventt610 + info{${sourcePersonId}} + eventt611 + ${bounty}${wan ? ' + wan' : ''} + money`,
      text: segments.join(''),
      segments,
      nativeOutputSegments: segments,
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record.eventId === 65) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    if (record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 3
      || !payload.every(validInt32) || payload[0] !== 65 || payload[2] < 0
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 4
      || !nativeInputPayload.every(validInt32)
      || nativeInputPayload[0] !== (record.nativeYearKnown === true ? record.nativeYear : 0)
      || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

    const date = capturedYearSegments(record, 65);
    const familyCode = payload[1];
    const rescuedById = payload[2];
    const rescuedBy = nativeHistoryPersonById(people, rescuedById);
    const lead = personalHistoryResourceText(65, 'eventt650');
    const suffix = personalHistoryResourceText(65, 'eventt651');
    const familyName = familyCode === -1 ? null : personalHistoryResourceText(65, `fami${familyCode}`);
    const possessive = familyCode === -1 ? null : personalHistoryResourceText(65, 'de');
    if (!date || !lead || !suffix || (familyCode !== -1 && (!familyName || !possessive))) return null;

    const leadSegment = familyCode === -1
      ? `${date.text}${lead}`
      : `${date.text}${lead}${familyName}${possessive}`;
    const rescuerSegment = familyCode === -1
      ? nativePersonName(rescuedBy)
      : nativeInfoPersonName(rescuedBy);
    const segments = [leadSegment, rescuerSegment, suffix];
    return {
      eventId: 65,
      familyCode,
      familyName,
      rescuedById,
      rescuedByResolved: Boolean(rescuedBy),
      ...(familyCode === -1
        ? { namePersonReferences: [{ segmentIndex: 1, personId: rescuedById }] }
        : { infoPersonReferences: [{ segmentIndex: 1, personId: rescuedById }] }),
      resourceKey: `event0 + captured-year(${date.year}) + event1 + eventt650${familyCode === -1 ? '' : ` + fami{${familyCode}} + de`} + ${familyCode === -1 ? 'name' : 'info'}{${rescuedById}} + eventt651`,
      text: segments.join(''),
      segments,
      nativeOutputSegments: segments,
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record.eventId === 21 || record.eventId === 22) {
    const eventId = record.eventId;
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    if (record.nativeYearKnown !== true || !validInt32(record.nativeYear)
      || !Array.isArray(payload) || payload.length !== 3 || payload[0] !== eventId
      || !payload.every(validInt32)
      || record.nativeLevel !== payload[1] || record.nativeStage !== payload[2]
      || record.payloadOffset !== 1
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 4
      || !nativeInputPayload.every(validInt32)
      || nativeInputPayload[0] !== record.nativeYear
      || nativeInputPayload[1] !== eventId
      || nativeInputPayload[2] !== record.nativeLevel
      || nativeInputPayload[3] !== record.nativeStage) return null;

    const date = capturedYearSegments(record, eventId);
    const level = nativeRelevelText(eventId, record.nativeLevel, record.nativeStage);
    const lead = personalHistoryResourceText(eventId, eventId === 21 ? 'eventt210' : 'eventt220');
    const failure = eventId === 21 ? personalHistoryResourceText(eventId, 'eventt211') : null;
    if (!date || !level || !lead || (eventId === 21 && !failure)) return null;

    const nativeOutputSegments = eventId === 21
      ? [...date.segments, lead, level.text, failure]
      : [...date.segments, lead, level.text];
    return {
      eventId,
      resourceKey: eventId === 21
        ? `event0 + native-year(${date.year}) + event1 + eventt210 + root.relevel(${record.nativeLevel}, ${record.nativeStage}) + eventt211`
        : `event0 + native-year(${date.year}) + event1 + eventt220 + root.relevel(${record.nativeLevel}, ${record.nativeStage})`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      nativeLevel: record.nativeLevel,
      nativeStage: record.nativeStage,
      levelResourceKey: level.levelKey,
      stageResourceKey: level.stageKey,
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record.eventId === 51 || record.eventId === 52) {
    const eventId = record.eventId;
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const expectedInputLength = 4;
    if (record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 3
      || payload[0] !== eventId
      || !payload.every((value) => Number.isSafeInteger(value)
        && value >= -0x80000000 && value <= 0x7fffffff)
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== expectedInputLength
      || !nativeInputPayload.every((value) => Number.isSafeInteger(value)
        && value >= -0x80000000 && value <= 0x7fffffff)
      || nativeInputPayload[0] !== (record.nativeYearKnown === true ? record.nativeYear : 0)
      || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;

    const date = capturedYearSegments(record, eventId);
    if (!date) return null;

    if (eventId === 51) {
      const age = payload[1];
      const callerPersonId = payload[2];
      const ageJoin = personalHistoryResourceText(51, 'ieventt510');
      const close = personalHistoryResourceText(51, 'ieventt511');
      if (age < 0 || callerPersonId < 0 || !ageJoin || !close) return null;
      const caller = nativeHistoryPersonById(people, callerPersonId);
      const nativeOutputSegments = [
        `${date.text}${age}${ageJoin}`,
        nativePersonName(caller),
        close,
      ];
      return {
        eventId,
        resourceKey: `event0 + captured-year(${date.year}) + event1 + list[2](${age}) + ieventt510 + name{${callerPersonId}} + ieventt511`,
        text: nativeOutputSegments.join(''),
        segments: nativeOutputSegments,
        nativeOutputSegments,
        age,
        callerPersonId,
        callerPersonResolved: Boolean(caller),
        capturedSeason: record.season,
        yearSource: date.yearSource,
        timeSource: date.yearSource,
      };
    }

    const callerPersonId = payload[1];
    const newPersonId = payload[2];
    const intro = personalHistoryResourceText(52, 'eventt510');
    const assertion = personalHistoryResourceText(52, 'eventt511');
    const acceptance = personalHistoryResourceText(52, 'eventt520');
    if (callerPersonId < 0 || newPersonId < 0 || !intro || !assertion || !acceptance) return null;
    const newPerson = nativeHistoryPersonById(people, newPersonId);
    const caller = nativeHistoryPersonById(people, callerPersonId);
    const nativeOutputSegments = [
      `${date.text}${intro}`,
      nativePersonName(newPerson),
      assertion,
      nativePersonName(caller),
      acceptance,
    ];
    return {
      eventId,
      resourceKey: `event0 + captured-year(${date.year}) + event1 + eventt510 + name{${newPersonId}} + eventt511 + name{${callerPersonId}} + eventt520`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      callerPersonId,
      callerPersonResolved: Boolean(caller),
      newPersonId,
      newPersonResolved: Boolean(newPerson),
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record.eventId === 91 || record.eventId === 92) {
    const eventId = record.eventId;
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const sourcePersonId = payload?.[1];
    const tagId = payload?.[2];
    const partnerPersonId = payload?.[3];
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    if (record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 4
      || !payload.every(validInt32) || payload[0] !== eventId
      || !Number.isSafeInteger(sourcePersonId) || sourcePersonId < 0
      || !Number.isSafeInteger(partnerPersonId) || partnerPersonId < 0
      || sourcePersonId === partnerPersonId
      || !Object.hasOwn(NATIVE_ADDAY_PARTNER_BREAKTHROUGH_TAGS, tagId)
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 5
      || !nativeInputPayload.every(validInt32)
      || nativeInputPayload[0] !== (record.nativeYearKnown === true ? record.nativeYear : 0)
      || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])
      || record.sourcePersonId !== sourcePersonId
      || record.partnerPersonId !== partnerPersonId
      || record.tagId !== tagId) return null;

    const date = capturedYearSegments(record, eventId);
    const eventPrefix = personalHistoryResourceText(eventId, 'eventt910');
    const partnerDeathLead = personalHistoryResourceText(eventId, 'eventt912');
    const source = nativeHistoryPersonById(people, sourcePersonId);
    const partner = nativeHistoryPersonById(people, partnerPersonId);
    const sourceName = nativePersonName(source);
    const partnerName = nativePersonName(partner);
    const tagName = NATIVE_ADDAY_PARTNER_BREAKTHROUGH_TAGS[tagId];
    const nativeOutputSegments = [
      date?.text,
      sourceName,
      `${eventPrefix ?? ''}${tagName}${personalHistoryResourceText(eventId, 'eventt911') ?? ''}`,
      partnerName,
      `${partnerDeathLead ?? ''}${personalHistoryResourceText(eventId, eventId === 91 ? 'eventt913' : 'eventt920') ?? ''}`,
    ];
    if (!date || !eventPrefix || !partnerDeathLead
      || !personalHistoryResourceText(eventId, 'eventt911')
      || !personalHistoryResourceText(eventId, eventId === 91 ? 'eventt913' : 'eventt920')) return null;
    return {
      eventId,
      resourceKey: `event0 + captured-year(${date.year}) + event1 + name{${sourcePersonId}} + eventt910 + tag${tagId} + eventt911 + name{${partnerPersonId}} + eventt912 + ${eventId === 91 ? 'eventt913' : 'eventt920'}`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      sourcePersonId,
      sourcePersonResolved: Boolean(source),
      partnerPersonId,
      partnerPersonResolved: Boolean(partner),
      tagId,
      tagName,
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record?.eventId === NATIVE_SECT_BOOK_WRITTEN_EVENT) {
    if (record.nativeYearKnown !== true || !Number.isSafeInteger(record.nativeYear)
      || !Number.isInteger(record.bookId) || record.bookId < 0) return null;
    const yearPrefix = personalHistoryResourceText(2, 'event0');
    const yearUnit = personalHistoryResourceText(2, 'event1');
    const book = books.find((candidate) => candidate?.id === record.bookId);
    if (!yearPrefix || !yearUnit || typeof book?.name !== 'string') return null;
    const bookName = nativeCensorModel(book.name);
    const segments = [`${yearPrefix}${record.nativeYear}${yearUnit}撰寫了`, bookName];
    return {
      eventId: NATIVE_SECT_BOOK_WRITTEN_EVENT,
      resourceKey: `event0 + native-year(${record.nativeYear}) + event1 + w1re + book{${record.bookId}}`,
      text: segments.join(''),
      segments,
      bookId: record.bookId,
      bookNameResolved: true,
      yearSource: 'native-root-ints-year-cache',
      capturedSeason: record.season,
      timeSource: 'native-root-ints-year-cache',
    };
  }

  if (record?.eventId === 19 || record?.eventId === 20) {
    const eventId = record.eventId;
    const date = capturedYearSegments(record, eventId);
    const resourceKey = eventId === 19 ? 'ieventt190' : 'ieventt200';
    const resourceText = personalHistoryResourceText(eventId, resourceKey);
    if (!date || !resourceText) return null;

    const firstSegment = `${date.text}${nativeCensorModel(resourceText)}`;
    if (eventId === 20) {
      if (!Array.isArray(record.payload) || record.payload.length !== 1 || record.payload[0] !== 20) return null;
      return {
        eventId,
        resourceKey: `event0 + captured-year(${date.year}) + event1 + ieventt200`,
        text: firstSegment,
        segments: [firstSegment],
        nativeOutputSegments: [firstSegment],
        yearSource: date.yearSource,
        capturedSeason: record.season,
        timeSource: date.yearSource,
      };
    }

    const heirPersonId = record.heirPersonId;
    if (!Array.isArray(record.payload) || record.payload.length !== 2 || record.payload[0] !== 19
      || !Number.isSafeInteger(heirPersonId) || heirPersonId < 0
      || record.payload[1] !== heirPersonId) return null;
    const heir = nativeHistoryPersonById(people, heirPersonId);
    const heirName = nativePersonName(heir);
    const nativeOutputSegments = [firstSegment, heirName];
    return {
      eventId,
      resourceKey: `event0 + captured-year(${date.year}) + event1 + ieventt190 + name{${heirPersonId}}`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      heirPersonId,
      heirPersonResolved: Boolean(heir),
      yearSource: date.yearSource,
      capturedSeason: record.season,
      timeSource: date.yearSource,
    };
  }

  if (record?.eventId === 35) {
    const payload = record.payload;
    const partnerPersonId = payload?.[1];
    const date = capturedYearSegments(record, 35);
    const prefix = personalHistoryResourceText(35, 'eventt340');
    const familyPrefix = personalHistoryResourceText(35, 'fami');
    const possessive = personalHistoryResourceText(35, 'de');
    const suffix = personalHistoryResourceText(35, 'ieventt350');
    const validNativeInt = (value) => Number.isSafeInteger(value)
      && value >= 0 && value <= 0x7fffffff;
    const expectedYear = record.nativeYearKnown === true ? record.nativeYear : 0;
    const inputMatchesPayload = record.nativeInputPayload === undefined
      || (Array.isArray(record.nativeInputPayload) && record.nativeInputPayload.length === 3
        && record.nativeInputPayload.every(validNativeInt)
        && record.nativeInputPayload[0] === expectedYear
        && record.nativeInputPayload.slice(1).every((value, index) => value === payload?.[index]));
    if (!date || !prefix || !familyPrefix || !possessive || !suffix
      || !Array.isArray(payload) || payload.length !== 2 || payload[0] !== 35
      || !validNativeInt(partnerPersonId)
      || (record.payloadOffset !== undefined && record.payloadOffset !== 1)
      || (record.partnerPersonId !== undefined && record.partnerPersonId !== partnerPersonId)
      || !inputMatchesPayload) return null;

    const partner = nativeHistoryPersonById(people, partnerPersonId);
    if (!partner || !Number.isSafeInteger(partner.fami)) return null;
    const familyName = personalHistoryResourceText(35, `fami${partner.fami}`);
    if (!familyName) return null;

    const nativeOutputSegments = [
      `${date.text}${prefix}${familyPrefix}${familyName}${possessive}`,
      nativePersonName(partner),
      suffix,
    ];
    return {
      eventId: 35,
      resourceKey: `event0 + captured-year(${date.year}) + event1 + eventt340 + fami + fami${partner.fami} + de + name{${partnerPersonId}} + ieventt350`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      partnerPersonId,
      partnerPersonResolved: true,
      familyCode: partner.fami,
      familyName,
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record?.eventId === 36) {
    const payload = record.payload;
    const relatedPersonId = payload?.[1];
    const date = capturedYearSegments(record, 36);
    const prefix = personalHistoryResourceText(36, 'eventt340');
    const familyPrefix = personalHistoryResourceText(36, 'fami');
    const possessive = personalHistoryResourceText(36, 'de');
    const suffix = personalHistoryResourceText(36, 'eventt360');
    const validNativeInt = (value) => Number.isSafeInteger(value)
      && value >= 0 && value <= 0x7fffffff;
    const expectedYear = record.nativeYearKnown === true ? record.nativeYear : 0;
    const inputMatchesPayload = record.nativeInputPayload === undefined
      || (Array.isArray(record.nativeInputPayload) && record.nativeInputPayload.length === 3
        && record.nativeInputPayload.every(validNativeInt)
        && record.nativeInputPayload[0] === expectedYear
        && record.nativeInputPayload.slice(1).every((value, index) => value === payload?.[index]));
    if (!date || !prefix || !familyPrefix || !possessive || !suffix
      || !Array.isArray(payload) || payload.length !== 2 || payload[0] !== 36
      || !validNativeInt(relatedPersonId)
      || (record.payloadOffset !== undefined && record.payloadOffset !== 1)
      || (record.relatedPersonId !== undefined && record.relatedPersonId !== relatedPersonId)
      || !inputMatchesPayload) return null;

    const relatedPerson = nativeHistoryPersonById(people, relatedPersonId);
    if (!relatedPerson || !Number.isSafeInteger(relatedPerson.fami)) return null;
    const familyName = personalHistoryResourceText(36, `fami${relatedPerson.fami}`);
    if (!familyName) return null;

    const nativeOutputSegments = [
      `${date.text}${prefix}${familyPrefix}${familyName}${possessive}`,
      nativeInfoPersonName(relatedPerson),
      suffix,
    ];
    return {
      eventId: 36,
      resourceKey: `event0 + captured-year(${date.year}) + event1 + eventt340 + fami + fami${relatedPerson.fami} + de + info{${relatedPersonId}} + eventt360`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      infoPersonId: relatedPersonId,
      infoPersonResolved: true,
      infoPersonReferences: [{ segmentIndex: 1, personId: relatedPersonId }],
      relatedPersonId,
      familyCode: relatedPerson.fami,
      familyName,
      yearSource: date.yearSource,
      capturedSeason: record.season,
      timeSource: date.yearSource,
    };
  }

  if (record?.eventId === 37) {
    const payload = record.payload;
    const age = payload?.[1];
    const partnerPersonId = payload?.[2];
    const date = capturedYearSegments(record, 37);
    const ageLead = personalHistoryResourceText(37, 'ieventt370');
    const suffix = personalHistoryResourceText(37, 'ieventt371');
    const sect = typeof sectName === 'string' && sectName.length > 0 ? sectName : null;
    const validNativeInt = (value) => Number.isSafeInteger(value)
      && value >= 0 && value <= 0x7fffffff;
    const expectedYear = record.nativeYearKnown === true ? record.nativeYear : 0;
    const inputMatchesPayload = record.nativeInputPayload === undefined
      || (Array.isArray(record.nativeInputPayload) && record.nativeInputPayload.length === 4
        && record.nativeInputPayload.every(validNativeInt)
        && record.nativeInputPayload[0] === expectedYear
        && record.nativeInputPayload.slice(1).every((value, index) => value === payload?.[index]));
    if (!date || !ageLead || !suffix || !sect
      || !Array.isArray(payload) || payload.length !== 3 || payload[0] !== 37
      || !validNativeInt(age) || !validNativeInt(partnerPersonId)
      || (record.payloadOffset !== undefined && record.payloadOffset !== 1)
      || (record.partnerPersonId !== undefined && record.partnerPersonId !== partnerPersonId)
      || !inputMatchesPayload) return null;

    const partner = nativeHistoryPersonById(people, partnerPersonId);
    const partnerName = nativePersonName(partner);
    const nativeOutputSegments = [
      `${date.text}${age}${ageLead}`,
      partnerName,
      `${suffix}${sect}`,
    ];
    return {
      eventId: 37,
      resourceKey: `event0 + captured-year(${date.year}) + event1 + age(${age}) + ieventt370 + name{${partnerPersonId}} + ieventt371 + homename`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      age,
      partnerPersonId,
      partnerPersonResolved: Boolean(partner),
      namePersonId: partnerPersonId,
      sectName: sect,
      yearSource: date.yearSource,
      capturedSeason: record.season,
      timeSource: date.yearSource,
    };
  }

  if (record?.eventId === 78) {
    return nativeRelationshipProposalPersonalHistory(record, people, 78, 'ieventt782');
  }

  if (record?.eventId === 79) {
    return nativeRelationshipProposalPersonalHistory(record, people, 79, 'ieventt790');
  }

  if (record?.eventId === 80) {
    const payload = record.payload;
    const age = payload?.[1];
    const sourcePersonId = payload?.[2];
    const date = capturedYearSegments(record, 80);
    const ageTail = personalHistoryResourceText(80, 'ieventt800');
    const relationshipTail = personalHistoryResourceText(80, 'ieventt801');
    if (!date || !ageTail || !relationshipTail || typeof sectName !== 'string' || !sectName
      || !Array.isArray(payload) || payload.length !== 3 || payload[0] !== 80
      || !Number.isSafeInteger(age) || age < 0
      || !Number.isSafeInteger(sourcePersonId) || sourcePersonId < 0) return null;

    const source = nativeHistoryPersonById(people, sourcePersonId);
    const sourceName = nativePersonName(source);
    const nativeOutputSegments = [
      `${date.text}${age}${ageTail}`,
      sourceName,
      `${relationshipTail}${sectName}`,
    ];
    return {
      eventId: 80,
      resourceKey: `event0 + captured-year(${date.year}) + event1 + age(${age}) + ieventt800 + name{${sourcePersonId}} + ieventt801 + homename`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      age,
      sourcePersonId,
      sourcePersonResolved: Boolean(source),
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record?.eventId === 37) {
    const payload = record.payload;
    const age = payload?.[1];
    const partnerPersonId = payload?.[2];
    const date = capturedYearSegments(record, 37);
    const ageTail = personalHistoryResourceText(37, 'ieventt370');
    const relationshipTail = personalHistoryResourceText(37, 'ieventt371');
    if (!date || !ageTail || !relationshipTail || typeof sectName !== 'string' || !sectName
      || !Array.isArray(payload) || payload.length !== 3 || payload[0] !== 37
      || !Number.isSafeInteger(age) || age < 0
      || !Number.isSafeInteger(partnerPersonId) || partnerPersonId < 0) return null;

    const partner = nativeHistoryPersonById(people, partnerPersonId);
    const partnerName = nativePersonName(partner);
    const nativeOutputSegments = [
      `${date.text}${age}${ageTail}`,
      partnerName,
      `${relationshipTail}${sectName}`,
    ];
    return {
      eventId: 37,
      resourceKey: `event0 + captured-year(${date.year}) + event1 + age(${age}) + ieventt370 + name{${partnerPersonId}} + ieventt371 + homename`,
      text: nativeOutputSegments.join(''),
      segments: nativeOutputSegments,
      nativeOutputSegments,
      age,
      partnerPersonId,
      partnerPersonResolved: Boolean(partner),
      sectName,
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  const relationshipHistory = NATIVE_RELATION_HISTORY_EVENTS[record?.eventId];
  if (relationshipHistory) {
    const relationCode = record.relationCode;
    const sourcePersonId = record.sourcePersonId;
    const relation = EVENT_125_RELATION_LABELS[String(relationCode)];
    const prefix = personalHistoryResourceText(record.eventId, relationshipHistory.prefixKey);
    const tail = relationshipHistory.tailKeys.map((key) => personalHistoryResourceText(record.eventId, key));
    const date = includeYearPrefix ? capturedYearSegments(record, record.eventId) : null;
    if (!relation || !prefix || tail.some((text) => !text)
      || (includeYearPrefix && !date)
      || !Number.isInteger(sourcePersonId) || sourcePersonId < 0) return null;

    const person = nativeHistoryPersonById(people, sourcePersonId);
    const sourceName = nativePersonName(person);
    const tailText = tail.join('');
    const firstOutputSegment = `${date?.text ?? ''}${prefix}${relation}`;
    const segments = date
      ? [firstOutputSegment, sourceName, tailText]
      : [prefix, relation, sourceName, ...tail];
    const nativeOutputSegments = [firstOutputSegment, sourceName, tailText];
    return {
      eventId: record.eventId,
      resourceKey: `${date ? `event0 + captured-year(${date.year}) + event1 + ` : ''}${[relationshipHistory.prefixKey, `relation${relationCode}`, `name{${sourcePersonId}}`, ...relationshipHistory.tailKeys].join(' + ')}`,
      text: nativeOutputSegments.join(''),
      segments,
      nativeOutputSegments,
      relationCode,
      sourcePersonId,
      sourcePersonResolved: Boolean(person),
      capturedSeason: record.season,
      ...(date ? { yearSource: date.yearSource } : {}),
      timeSource: 'prototype-calendar-captured-at-event',
    };
  }

  if (record?.eventId === 125) {
    const relationCode = record.relationCode;
    const sourcePersonId = record.sourcePersonId;
    const relation = EVENT_125_RELATION_LABELS[String(relationCode)];
    const prefix = personalHistoryResourceText(125, 'eventt1250');
    const suffix = personalHistoryResourceText(125, 'eventt1251');
    const date = includeYearPrefix ? capturedYearSegments(record, 125) : null;
    if (!relation || !prefix || !suffix
      || (includeYearPrefix && !date)
      || !Number.isInteger(sourcePersonId) || sourcePersonId < 0) return null;

    const person = nativeHistoryPersonById(people, sourcePersonId);
    const firstOutputSegment = `${date?.text ?? ''}${prefix}${relation}`;
    const sourceName = nativePersonName(person);
    const segments = date
      ? [firstOutputSegment, sourceName, suffix]
      : [prefix, relation, sourceName, suffix];
    return {
      eventId: 125,
      resourceKey: `${date ? `event0 + captured-year(${date.year}) + event1 + ` : ''}eventt1250 + relation${relationCode} + name{${sourcePersonId}} + eventt1251`,
      text: segments.join(''),
      segments,
      ...(date ? { nativeOutputSegments: segments, yearSource: 'prototype-calendar-captured-at-event' } : {}),
      relationCode,
      sourcePersonId,
      sourcePersonResolved: Boolean(person),
      capturedSeason: record.season,
      timeSource: 'prototype-calendar-captured-at-event',
    };
  }

  if (record?.eventId === 2) {
    const date = capturedYearSegments(record, 2);
    if (!date) return null;

    const eventText = nativeCensorModel(resource.text);
    const segments = [...date.segments, eventText];
    const text = segments.join('');
    return {
      eventId: 2,
      resourceKey: `event0 + captured-year(${date.year}) + event1 + ${resource.resourceKey}`,
      text,
      segments,
      nativeOutputSegments: [text],
      yearSource: date.yearSource,
      capturedSeason: record.season,
      timeSource: date.yearSource,
    };
  }

  if (record?.eventId === 139) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    if (!resource || record.payloadOffset !== 1
      || !Array.isArray(payload) || payload.length !== 1 || payload[0] !== 139
      || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 2
      || nativeInputPayload[0] !== 0 || nativeInputPayload[1] !== 139) return null;
    const date = capturedYearSegments(record, 139);
    if (!date) return null;

    const text = `${date.text}${nativeCensorModel(resource.text)}`;
    return {
      eventId: 139,
      resourceKey: `event0 + captured-year(${date.year}) + event1 + ${resource.resourceKey}`,
      text,
      segments: [text],
      nativeOutputSegments: [text],
      yearSource: date.yearSource,
      capturedSeason: record.season,
      timeSource: date.yearSource,
    };
  }

  if (record?.eventId === 93) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    const validInt32 = (value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff;
    const hasMappedPayload = payload !== undefined || record.payloadOffset !== undefined
      || nativeInputPayload !== undefined;
    const nativeYearIsKnown = record.nativeYearKnown === true && validInt32(record.nativeYear);
    if ((record.nativeYearKnown === true && !nativeYearIsKnown)
      || (record.nativeYearKnown === false && record.nativeYear !== undefined && record.nativeYear !== null)
      || (hasMappedPayload && (record.payloadOffset !== 1 || !Array.isArray(payload)
        || payload.length !== 1 || payload[0] !== 93
        || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 2
        || !nativeInputPayload.every(validInt32)
        || nativeInputPayload[0] !== (nativeYearIsKnown ? record.nativeYear : 0)
        || nativeInputPayload[1] !== 93))) return null;

    const date = capturedYearSegments(record, 93);
    const eventText = personalHistoryResourceText(93, 'eventt930');
    if (!date || !eventText) return null;
    const text = `${date.text}${nativeCensorModel(eventText)}`;
    return {
      eventId: 93,
      resourceKey: `event0 + captured-year(${date.year}) + event1 + eventt930`,
      text,
      segments: [date.text, nativeCensorModel(eventText)],
      // infohistory.re returns one concatenated String[] entry for event 93.
      nativeOutputSegments: [text],
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record?.eventId === 59) {
    const payload = record.payload;
    const nativeInputPayload = record.nativeInputPayload;
    if (record.payloadOffset !== 1 || !Array.isArray(payload) || payload.length !== 6
      || payload[0] !== 59 || !Array.isArray(nativeInputPayload) || nativeInputPayload.length !== 7
      || !nativeInputPayload.every((value) => Number.isSafeInteger(value)
        && value >= -0x80000000 && value <= 0x7fffffff)
      || (record.nativeYearKnown === true && (!Number.isSafeInteger(record.nativeYear)
        || record.nativeYear < -0x80000000 || record.nativeYear > 0x7fffffff
        || nativeInputPayload[0] !== record.nativeYear))
      || (record.nativeYearKnown !== true && nativeInputPayload[0] !== 0)
      || nativeInputPayload[1] !== 59
      || nativeInputPayload.slice(1).some((value, index) => value !== payload[index])) return null;
    const date = capturedYearSegments(record, 59);
    if (!date) return null;
    const display = nativeGuestEvent59HistoryOutput(payload, date, people);
    if (!display) return null;
    return {
      ...display,
      nativeOutputSegments: display.segments,
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  if (record?.eventId === 7) {
    const date = capturedYearSegments(record, 7);
    const sourcePersonId = record.sourcePersonId;
    const legacyId = record.legacyId;
    const legacy = nativeLegacyNameForHistory(legacyId, legacies);
    const prefix = personalHistoryResourceText(7, 'ieventt70');
    const suffix = personalHistoryResourceText(7, 'ieventt71');
    if (!date || !legacy || !prefix || !suffix
      || !Number.isInteger(sourcePersonId) || sourcePersonId < 0) return null;

    const sourcePerson = nativeHistoryPersonById(people, sourcePersonId);
    const segments = [
      `${date.text}${prefix}`,
      nativePersonName(sourcePerson),
      suffix,
      legacy.text,
    ];
    return {
      eventId: 7,
      resourceKey: `event0 + captured-year(${date.year}) + event1 + ieventt70 + name{${sourcePersonId}} + ieventt71 + legacy{${legacyId}}`,
      text: segments.join(''),
      segments,
      nativeOutputSegments: segments,
      sourcePersonId,
      sourcePersonResolved: Boolean(sourcePerson),
      legacyId,
      legacyNameResolved: legacy.resolved,
      yearSource: date.yearSource,
      capturedSeason: record.season,
      timeSource: date.yearSource,
    };
  }

  if (record?.eventId === 17 || record?.eventId === 18) {
    const eventId = record.eventId;
    const date = capturedYearSegments(record, eventId);
    const legacyId = record.legacyId;
    const legacy = nativeLegacyNameForHistory(legacyId, legacies);
    if (!date || !legacy) return null;

    if (eventId === 17) {
      const heirPersonId = record.heirPersonId;
      const prefix = personalHistoryResourceText(17, 'eventt170');
      const suffix = personalHistoryResourceText(17, 'eventt171');
      if (!Number.isInteger(heirPersonId) || heirPersonId < 0 || !prefix || !suffix) return null;
      const heir = nativeHistoryPersonById(people, heirPersonId);
      const segments = [
        `${date.text}${prefix}`,
        legacy.text,
        suffix,
        nativePersonName(heir),
      ];
      return {
        eventId,
        resourceKey: `event0 + captured-year(${date.year}) + event1 + eventt170 + legacy{${legacyId}} + eventt171 + name{${heirPersonId}}`,
        text: segments.join(''),
        segments,
        nativeOutputSegments: segments,
        legacyId,
        legacyNameResolved: legacy.resolved,
        heirPersonId,
        heirPersonResolved: Boolean(heir),
        yearSource: date.yearSource,
        capturedSeason: record.season,
        timeSource: date.yearSource,
      };
    }

    const prefix = personalHistoryResourceText(18, 'ieventt180');
    const suffix = personalHistoryResourceText(18, 'ieventt181');
    if (!prefix || !suffix) return null;
    const segments = [`${date.text}${prefix}`, legacy.text, suffix];
    return {
      eventId,
      resourceKey: `event0 + captured-year(${date.year}) + event1 + ieventt180 + legacy{${legacyId}} + ieventt181`,
      text: segments.join(''),
      segments,
      nativeOutputSegments: segments,
      legacyId,
      legacyNameResolved: legacy.resolved,
      yearSource: date.yearSource,
      capturedSeason: record.season,
      timeSource: date.yearSource,
    };
  }

  if (!resource) return null;

  return {
    eventId: record.eventId,
    resourceKey: resource.resourceKey,
    text: nativeCensorModel(resource.text),
    capturedSeason: record.season,
    timeSource: 'prototype-calendar-captured-at-event',
  };
}

/**
 * Reconstruct the verified event-12 sect-history segments. Use the native
 * cached year when the event retained it; older records keep the local label.
 */
export function nativeSectBookWrittenDisplay(record, { people = [], books = [] } = {}) {
  const payload = record?.payload;
  if (!Array.isArray(payload) || payload.length !== 3
    || payload[0] !== NATIVE_SECT_BOOK_WRITTEN_EVENT
    || !Number.isInteger(payload[1]) || payload[1] < 0
    || !Number.isInteger(payload[2]) || payload[2] < 0
    || record?.eventId !== NATIVE_SECT_BOOK_WRITTEN_EVENT
    || record.relatedPersonId !== payload[1]
    || record.bookId !== payload[2]) return null;

  const hasNativeYear = record.nativeYearKnown === true && Number.isSafeInteger(record.nativeYear);
  const year = hasNativeYear
    ? String(record.nativeYear)
    : typeof record.season === 'string'
      ? record.season.match(/^\s*第\s*(\d+)\s*年/)?.[1] ?? null
      : null;
  const author = nativeHistoryPersonById(people, payload[1]);
  const book = books.find((item) => item?.id === payload[2]);
  const authorName = author
    ? `${nativeCensorModel(author.name ?? `${author.namel ?? ''}${author.namef ?? ''}`)}${author.nativeOnStar ? '★' : ''}`
    : '';

  return {
    eventId: NATIVE_SECT_BOOK_WRITTEN_EVENT,
    authorId: payload[1],
    bookId: payload[2],
    capturedSeason: typeof record.season === 'string' ? record.season : '',
    yearSegment: year === null ? null : `第${year}年 `,
    authorSegment: authorName,
    actionSegment: '撰寫了',
    bookSegment: nativeCensorModel(book?.name ?? '不詳'),
    yearSource: hasNativeYear ? 'native-root-ints-year-cache' : 'prototype-calendar-captured-at-event',
  };
}

/** Reconstruct the native event-110/111 sect-history String[] slots. */
export function nativeSectEvent110111Display(record, { people = [] } = {}) {
  const eventId = record?.eventId;
  const payload = record?.payload;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  if (![110, 111].includes(eventId) || typeof record?.season !== 'string'
    || !Array.isArray(payload) || payload.length !== (eventId === 110 ? 2 : 3)
    || !payload.every(validInt32) || payload[0] !== eventId
    || (eventId === 110 && payload[1] < 0)
    || (eventId === 111 && (payload[1] < -1 || payload[2] < 0))
    || record.relatedPersonId !== payload.at(-1)) return null;

  const date = capturedYearSegments(record, eventId);
  const ownerId = payload.at(-1);
  const owner = nativeHistoryPersonById(people, ownerId);
  const ownerName = nativePersonName(owner);
  const ending = personalHistoryResourceText(eventId, 'eventt1101');
  if (!date || !ending) return null;

  let segments;
  if (eventId === 110) {
    const found = personalHistoryResourceText(110, 'eventt1100');
    if (!found) return null;
    segments = [date.text, ownerName, nativeCensorModel(found), ownerName, nativeCensorModel(ending)];
  } else {
    const petId = payload[1];
    const petName = nativePersonName(nativeHistoryPersonById(people, petId));
    const forPet = personalHistoryResourceText(111, 'eventt1110');
    const found = personalHistoryResourceText(111, 'eventt1111');
    if (!forPet || !found) return null;
    segments = [date.text, petName, nativeCensorModel(forPet), petName, nativeCensorModel(found), ownerName, nativeCensorModel(ending)];
  }
  return {
    eventId,
    relatedPersonId: ownerId,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstruct event 112's four sect-history String[] slots. */
export function nativeSectPetTransformationDisplay(record, { people = [] } = {}) {
  const payload = record?.payload;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  if (record?.eventId !== 112 || typeof record?.season !== 'string'
    || !Array.isArray(payload) || payload.length !== 3
    || !payload.every(validInt32) || payload[0] !== 112
    || payload[1] < 0 || payload[2] < 0
    || (record.relatedPersonId !== undefined && record.relatedPersonId !== payload[1])) return null;

  const date = capturedYearSegments(record, 112);
  const transformation = personalHistoryResourceText(112, 'eventt1120');
  if (!date || !transformation) return null;

  const ownerId = payload[1];
  const petId = payload[2];
  const owner = nativeHistoryPersonById(people, ownerId);
  const pet = nativeHistoryPersonById(people, petId);
  const segments = [date.text, nativePersonName(owner), nativeCensorModel(transformation), nativePersonName(pet)];
  return {
    eventId: 112,
    relatedPersonId: ownerId,
    ownerPersonId: ownerId,
    ownerPersonResolved: Boolean(owner),
    petId,
    petResolved: Boolean(pet),
    resourceKey: `event0 + ${date.yearSource === 'native-root-ints-year-cache' ? 'native' : 'captured'}-year(${date.year}) + event1 + name{${ownerId}} + eventt1120 + name{${petId}}`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstruct the seven sect-history String[] slots for native event 115. */
export function nativeSectEvent115Display(record, { people = [] } = {}) {
  const payload = record?.payload;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  if (record?.eventId !== 115 || typeof record?.season !== 'string'
    || !Array.isArray(payload) || payload.length !== 3
    || !payload.every(validInt32) || payload[0] !== 115
    || payload[1] < -1 || payload[2] < 0
    || (record.relatedPersonId !== undefined && record.relatedPersonId !== payload[2])) return null;

  const date = capturedYearSegments(record, 115);
  const jealousy = personalHistoryResourceText(115, 'eventt1150');
  const because = personalHistoryResourceText(115, 'eventt1151');
  const injury = personalHistoryResourceText(115, 'eventt1152');
  if (!date || !jealousy || !because || !injury) return null;

  const petId = payload[1];
  const partnerPersonId = payload[2];
  const petName = nativePersonName(nativeHistoryPersonById(people, petId));
  const partnerName = nativePersonName(nativeHistoryPersonById(people, partnerPersonId));
  const segments = [
    date.text,
    petName,
    nativeCensorModel(jealousy),
    partnerName,
    nativeCensorModel(because),
    petName,
    nativeCensorModel(injury),
  ];
  return {
    eventId: 115,
    relatedPersonId: partnerPersonId,
    petId,
    petResolved: Boolean(nativeHistoryPersonById(people, petId)),
    partnerPersonId,
    partnerResolved: Boolean(nativeHistoryPersonById(people, partnerPersonId)),
    resourceKey: `event0 + captured-year(${date.year}) + event1 + name{${petId}} + eventt1150 + name{${partnerPersonId}} + eventt1151 + name{${petId}} + eventt1152`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstruct the seven sect-history slots for dead/ascended-spouse pet events. */
export function nativeSectEvent117138Display(record, { people = [] } = {}) {
  const payload = record?.payload;
  const eventId = record?.eventId;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  if (![117, 138].includes(eventId) || typeof record?.season !== 'string'
    || !Array.isArray(payload) || payload.length !== 3
    || !payload.every(validInt32) || payload[0] !== eventId || payload[1] < -1
    || payload[2] < 0 || record.relatedPersonId !== payload[2]) return null;

  const date = capturedYearSegments(record, eventId);
  const loss = personalHistoryResourceText(eventId, eventId === 117 ? 'eventt1170' : 'eventt1380');
  const yearning = personalHistoryResourceText(117, 'eventt1171');
  const guilt = personalHistoryResourceText(117, 'eventt1172');
  if (!date || !loss || !yearning || !guilt) return null;

  const petId = payload[1];
  const ownerPersonId = payload[2];
  const petName = nativePersonName(nativeHistoryPersonById(people, petId));
  const ownerName = nativePersonName(nativeHistoryPersonById(people, ownerPersonId));
  const segments = [
    date.text,
    petName,
    nativeCensorModel(loss),
    petName,
    nativeCensorModel(yearning),
    ownerName,
    nativeCensorModel(guilt),
  ];
  return {
    eventId,
    relatedPersonId: ownerPersonId,
    ownerPersonId,
    ownerPersonResolved: Boolean(nativeHistoryPersonById(people, ownerPersonId)),
    petId,
    petResolved: Boolean(nativeHistoryPersonById(people, petId)),
    resourceKey: `event0 + captured-year(${date.year}) + event1 + name{${petId}} + ${eventId === 117 ? 'eventt1170' : 'eventt1380'} + name{${petId}} + eventt1171 + name{${ownerPersonId}} + eventt1172`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstruct history.re's synchronous sect row for adday events 29–31. */
export function nativeSectBreakthroughChanceDisplay(record, { people = [] } = {}) {
  const eventId = record?.eventId;
  const payload = record?.payload;
  const nativeYear = record?.nativeYear;
  if (![29, 30, 31].includes(eventId)
    || record?.nativeYearKnown !== true
    || !Number.isSafeInteger(nativeYear) || nativeYear < -0x80000000 || nativeYear > 0x7fffffff
    || typeof record?.season !== 'string'
    || !Array.isArray(payload) || payload.length !== 4
    || !payload.every((value) => Number.isSafeInteger(value) && value >= -0x80000000 && value <= 0x7fffffff)
    || payload[0] !== eventId || payload[1] < 0 || payload[2] < 0 || payload[3] < 0
    || record.relatedPersonId !== payload[1]
    || record.nativeJobType !== payload[2]
    || record.breakthroughChanceIncrease !== payload[3]) return null;

  const personalPayload = [eventId, payload[2], payload[3]];
  const personalShape = {
    ...record,
    payload: personalPayload,
    payloadOffset: 1,
    nativeInputPayload: [nativeYear, ...personalPayload],
    nativeTimeValue: null,
    nativeTimeKnown: false,
  };
  const display = nativePersonHistoryDisplay(personalShape);
  if (!display) return null;
  const person = nativeHistoryPersonById(people, record.relatedPersonId);
  const segments = [
    ...display.nativeOutputSegments.slice(0, 3),
    nativePersonName(person),
    ...display.nativeOutputSegments.slice(3),
  ];
  return {
    ...display,
    eventId,
    relatedPersonId: record.relatedPersonId,
    relatedPersonResolved: Boolean(person),
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    resourceKey: `event0 + root.ints['year'] + event1 + name{${record.relatedPersonId}} + eventt290 + jobt${payload[2]} + eventt${eventId === 29 ? '291' : eventId === 30 ? '300' : '310'} + ${payload[3]} + %`,
    yearSource: 'root.ints["year"] read synchronously by history.re during root.addhistorya',
    timeSource: 'native-root-year-at-synchronous-root.addhistorya',
  };
}

/** Render the sect-history rare guest rescue row emitted by root.addhistorya. */
export function nativeSectAddayGuestDisplay(record, { people = [] } = {}) {
  const payload = record?.payload;
  const nativeYear = record?.nativeYear;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  if (record?.eventId !== 566 || record?.nativeYearKnown !== true || !validInt32(nativeYear)
    || typeof record?.season !== 'string'
    || !Array.isArray(payload) || payload.length !== 3 || !payload.every(validInt32)
    || payload[0] !== 566 || payload[1] < 0 || payload[2] < 0 || payload[2] > 8
    || record.relatedPersonId !== payload[1]) return null;

  const personalShape = {
    eventId: 566,
    payloadOffset: 1,
    payload: [...payload],
    nativeInputPayload: [nativeYear, ...payload],
    nativeYear,
    nativeYearKnown: true,
    season: record.season,
  };
  const display = nativeAddayGuestPersonalHistory(personalShape, people);
  if (!display) return null;
  return {
    ...display,
    resourceKey: `event0 + root.ints['year'] + event1 + name{${payload[1]}} + eventt5630 + stype7${payload[2]}`,
    yearSource: 'root.ints["year"] read synchronously by history.re during root.addhistorya',
    timeSource: 'native-root-year-at-synchronous-root.addhistorya',
  };
}

/**
 * Decode event 1's writer payload and its recovered native base-segment order.
 * The two reward-loop StringLiterals resolve to `X` and a trailing space.
 */
export function nativeSectCombatVictoryDisplay(record) {
  const payload = record?.payload;
  const targetIndex = record?.relatedTargetIndex;
  const rewardRow = Number.isInteger(targetIndex) && targetIndex >= 0
    ? NATIVE_GAME_TABLES.fightreward[targetIndex]
    : null;
  if (record?.eventId !== NATIVE_SECT_COMBAT_VICTORY_EVENT || !rewardRow
    || targetIndex >= ENEMIES.length
    || !Array.isArray(payload) || payload.length !== 2 + rewardRow.length
    || !payload.every(Number.isInteger)
    || payload[0] !== NATIVE_SECT_COMBAT_VICTORY_EVENT || payload[1] !== targetIndex
    || typeof record.season !== 'string') return null;

  const enemy = ENEMIES[targetIndex];
  const rewards = [];
  for (let index = 0; index < rewardRow.length; index += 2) {
    const resourceId = rewardRow[index];
    const baseAmount = rewardRow[index + 1];
    const payloadResourceId = payload[index + 2];
    const amount = payload[index + 3];
    const resourceLabel = NATIVE_RESOURCE_LABELS[resourceId];
    if (payloadResourceId !== resourceId || amount < 0 || amount > Math.ceil(baseAmount * 2)
      || typeof resourceLabel !== 'string') return null;
    rewards.push({ resourceId, resourceLabel, amount, baseAmount });
  }

  const date = capturedYearSegments(record, NATIVE_SECT_COMBAT_VICTORY_EVENT);
  const targetPrefix = personalHistoryResourceText(NATIVE_SECT_COMBAT_VICTORY_EVENT, 'eventt10');
  const successText = personalHistoryResourceText(NATIVE_SECT_COMBAT_VICTORY_EVENT, 'eventt11');
  if (!date || !targetPrefix || !successText) return null;
  const narrativeCandidateSegments = [
    ...date.segments,
    targetPrefix,
    enemy.name,
    successText,
  ];
  const rewardSegments = rewards.flatMap(({ resourceLabel, amount }) => [
    resourceLabel,
    NATIVE_COMBAT_REWARD_SEPARATOR,
    String(amount),
    NATIVE_COMBAT_REWARD_SUFFIX,
  ]);
  const nativeTextSegments = [...narrativeCandidateSegments, ...rewardSegments];
  const nativeText = nativeTextSegments.join('');
  return {
    eventId: NATIVE_SECT_COMBAT_VICTORY_EVENT,
    targetIndex,
    targetName: enemy.name,
    rewards,
    payload: [...payload],
    narrativeCandidateSegments,
    narrativeCandidateText: narrativeCandidateSegments.join(''),
    nativeTextSegments,
    nativeOutputSegments: [nativeText],
    nativeText,
    narrativeFormatterComplete: true,
    rewardFormatterComplete: true,
    capturedSeason: record.season,
    yearSource: date?.yearSource ?? null,
    resourceKey: 'event0 + native year + event1 + eventt10 + name{targetIndex} + eventt11 + repeated resourceLabel + X + amount + space',
  };
}

/** Reconstruct the single native sect-history segment for an unsuccessful championship. */
export function nativeSectChampionshipNoMasterDisplay(record) {
  const payload = record?.payload;
  if (record?.eventId !== 15 || !Array.isArray(payload) || payload.length !== 1
    || payload[0] !== 15) return null;

  const date = capturedYearSegments(record, 15);
  const summary = personalHistoryResourceText(15, 'eventt150');
  if (!date || !summary) return null;
  const segments = [`${date.text}${summary}`];
  return {
    eventId: 15,
    resourceKey: `event0 + root.ints['year'] + event1 + eventt150`,
    text: segments[0],
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstruct the five native sect-history segments for a selected championship disciple. */
export function nativeSectChampionshipCandidateDisplay(record, { people = [] } = {}) {
  const payload = record?.payload;
  if (record?.eventId !== 14
    || !Array.isArray(payload) || payload.length !== 3 || payload[0] !== 14
    || !Number.isSafeInteger(payload[1]) || payload[1] < 0
    || !Number.isSafeInteger(payload[2]) || payload[2] < 0
    || record.relatedPersonId !== payload[1]
    || (record.masterPersonId !== undefined && record.masterPersonId !== payload[2])) return null;

  const date = capturedYearSegments(record, 14);
  const opening = personalHistoryResourceText(14, 'eventt140');
  const middle = personalHistoryResourceText(14, 'eventt141');
  const ending = personalHistoryResourceText(14, 'eventt142');
  if (!date || !opening || !middle || !ending) return null;

  const candidate = nativeHistoryPersonById(people, payload[1]);
  const master = nativeHistoryPersonById(people, payload[2]);
  const segments = [
    `${date.text}${opening}`,
    nativePersonName(candidate),
    middle,
    nativePersonName(master),
    ending,
  ];
  return {
    eventId: 14,
    relatedPersonId: payload[1],
    masterPersonId: payload[2],
    relatedPersonResolved: Boolean(candidate),
    masterPersonResolved: Boolean(master),
    resourceKey: `event0 + root.ints['year'] + event1 + eventt140 + name{${payload[1]}} + eventt141 + name{${payload[2]}} + eventt142`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstruct the five native sect-history segments for a master's welcome gift. */
export function nativeSectChampionshipGiftDisplay(record, { people = [] } = {}) {
  const payload = record?.payload;
  if (record?.eventId !== 16
    || !Array.isArray(payload) || payload.length !== 3 || payload[0] !== 16
    || !Number.isSafeInteger(payload[1]) || payload[1] < 0
    || !Number.isSafeInteger(payload[2]) || payload[2] < 0
    || record.relatedPersonId !== payload[2]
    || (record.masterPersonId !== undefined && record.masterPersonId !== payload[1])) return null;

  const date = capturedYearSegments(record, 16);
  const gift = personalHistoryResourceText(16, 'eventt160');
  const close = personalHistoryResourceText(16, 'eventt161');
  if (!date || !gift || !close) return null;

  const master = nativeHistoryPersonById(people, payload[1]);
  const candidate = nativeHistoryPersonById(people, payload[2]);
  const segments = [date.text, nativePersonName(master), gift, nativePersonName(candidate), close];
  return {
    eventId: 16,
    masterPersonId: payload[1],
    relatedPersonId: payload[2],
    masterPersonResolved: Boolean(master),
    relatedPersonResolved: Boolean(candidate),
    resourceKey: `event0 + root.ints['year'] + event1 + name{${payload[1]}} + eventt160 + name{${payload[2]}} + eventt161`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstruct event 52's five sect-history segments in native formatter order. */
export function nativeSectAutoRecruitmentAcceptanceDisplay(record, { people = [] } = {}) {
  const payload = record?.payload;
  if (record?.eventId !== 52 || !Array.isArray(payload) || payload.length !== 3
    || payload[0] !== 52 || !Number.isSafeInteger(payload[1]) || payload[1] < 0
    || !Number.isSafeInteger(payload[2]) || payload[2] < 0
    || record.relatedPersonId !== payload[1]) return null;

  const date = capturedYearSegments(record, 52);
  const named = personalHistoryResourceText(52, 'eventt510');
  const statement = personalHistoryResourceText(52, 'eventt511');
  const accepted = personalHistoryResourceText(52, 'eventt520');
  if (!date || !named || !statement || !accepted) return null;

  const caller = nativeHistoryPersonById(people, payload[1]);
  const createdPerson = nativeHistoryPersonById(people, payload[2]);
  const segments = [
    `${date.text}${named}`,
    nativeInfoPersonName(createdPerson),
    statement,
    nativePersonName(caller),
    accepted,
  ];
  return {
    eventId: 52,
    callerPersonId: payload[1],
    callerPersonResolved: Boolean(caller),
    createdPersonId: payload[2],
    createdPersonResolved: Boolean(createdPerson),
    infoPersonReferences: [{ segmentIndex: 1, personId: payload[2] }],
    resourceKey: `event0 + captured-year(${date.year}) + event1 + eventt510 + info{${payload[2]}} + eventt511 + name{${payload[1]}} + eventt520`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstruct event 53's five sect-history segments in native formatter order. */
export function nativeSectAutoRecruitmentDeclineDisplay(record, { people = [] } = {}) {
  const payload = record?.payload;
  if (record?.eventId !== 53 || !Array.isArray(payload) || payload.length !== 3
    || payload[0] !== 53 || !Number.isSafeInteger(payload[1]) || payload[1] < 0
    || !Number.isSafeInteger(payload[2]) || payload[2] < 0
    || record.relatedPersonId !== payload[1]) return null;

  const date = capturedYearSegments(record, 53);
  const named = personalHistoryResourceText(53, 'eventt510');
  const statement = personalHistoryResourceText(53, 'eventt511');
  const declined = personalHistoryResourceText(53, 'eventt530');
  if (!date || !named || !statement || !declined) return null;

  const caller = nativeHistoryPersonById(people, payload[1]);
  const createdPerson = nativeHistoryPersonById(people, payload[2]);
  const segments = [
    `${date.text}${named}`,
    nativeInfoPersonName(createdPerson),
    statement,
    nativePersonName(caller),
    declined,
  ];
  return {
    eventId: 53,
    callerPersonId: payload[1],
    callerPersonResolved: Boolean(caller),
    createdPersonId: payload[2],
    createdPersonResolved: Boolean(createdPerson),
    infoPersonReferences: [{ segmentIndex: 1, personId: payload[2] }],
    resourceKey: `event0 + captured-year(${date.year}) + event1 + eventt510 + info{${payload[2]}} + eventt511 + name{${payload[1]}} + eventt530`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/**
 * Reconstruct the verified sect-history messages emitted when a disciple's
 * equipment goes to the first apprentice or back to the sect treasury.
 * The display prefers a captured root year when available; the original
 * runtime's cache-refresh timing remains unknown.
 */
export function nativeSectDeathFlyDisplay(record, { people = [] } = {}) {
  const eventId = record?.eventId;
  const payload = record?.payload;
  if ((eventId !== 19 && eventId !== 20) || !Array.isArray(payload)
    || record.relatedPersonId !== payload[1]
    || !Number.isInteger(payload[1]) || payload[1] < 0) return null;

  const hasHeir = eventId === 19;
  if (payload.length !== (hasHeir ? 3 : 2) || payload[0] !== eventId
    || (hasHeir && (!Number.isInteger(payload[2]) || payload[2] < 0
      || record.heirPersonId !== payload[2]))
    || (!hasHeir && record.heirPersonId !== undefined)) return null;

  const date = capturedYearSegments(record, eventId);
  const deceased = nativeHistoryPersonById(people, payload[1]);
  const eventKey = `eventt${eventId}0`;
  const eventText = personalHistoryResourceText(eventId, eventKey);
  if (!date || !eventText) return null;

  const deceasedName = nativePersonName(deceased);
  const segments = [date.text, deceasedName, eventText];
  let heirName = null;
  if (hasHeir) {
    const heir = nativeHistoryPersonById(people, payload[2]);
    heirName = nativePersonName(heir);
    segments.push(heirName);
  }

  return {
    eventId,
    resourceKey: `event0 + captured-year(${date.year}) + event1 + name{${payload[1]}} + ${eventKey}${hasHeir ? ` + name{${payload[2]}}` : ''}`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    deceasedPersonId: payload[1],
    deceasedPersonResolved: Boolean(deceased),
    ...(hasHeir ? { heirPersonId: payload[2], heirPersonResolved: people.some((person) => person?.id === payload[2]) } : {}),
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/**
 * Reconstruct the sect-history message when a disciple's relation dies.
 * The native root-history payload is [event, affectedPerson, relation, deceased];
 * native history.re emits five segments and resolves both name tokens.
 */
export function nativeSectRelatedDeathDisplay(record, { people = [] } = {}) {
  const eventId = record?.eventId;
  const payload = record?.payload;
  if (![47, 48, 49].includes(eventId) || !Array.isArray(payload) || payload.length !== 4
    || payload[0] !== eventId || !Number.isInteger(payload[1]) || payload[1] < 0
    || !Number.isInteger(payload[2]) || nativeSectRelationLabel(payload[2]) === null
    || !Number.isInteger(payload[3]) || payload[3] < 0
    || record.relatedPersonId !== payload[1]
    || record.relationCode !== payload[2]
    || record.sourcePersonId !== payload[3]) return null;

  const date = capturedYearSegments(record, eventId);
  const relationship = NATIVE_RELATION_HISTORY_EVENTS[eventId];
  const outcomeKey = relationship.tailKeys.at(-1);
  const prefix = personalHistoryResourceText(eventId, relationship.prefixKey);
  const outcome = personalHistoryResourceText(eventId, outcomeKey);
  const fallPrefix = personalHistoryResourceText(eventId, 'eventt471');
  if (!date || !prefix || !fallPrefix || !outcome) return null;

  const relationCode = payload[2];
  const relation = nativeSectRelationLabel(relationCode);
  const deceased = nativeHistoryPersonById(people, payload[3]);
  const affected = nativeHistoryPersonById(people, payload[1]);
  const segments = [
    `${date.text}${prefix}${relation}`,
    nativePersonName(deceased),
    fallPrefix,
    nativePersonName(affected),
    outcome,
  ];

  return {
    eventId,
    relatedPersonId: payload[1],
    relatedPersonResolved: Boolean(affected),
    relationCode,
    relation,
    deceasedPersonId: payload[3],
    deceasedPersonResolved: Boolean(deceased),
    resourceKey: `event0 + captured-year(${date.year}) + event1 + eventt470 + root.helps.re['relation${relationCode}'] + name{${payload[3]}} + eventt471 + name{${payload[1]}} + ${outcomeKey}`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: 'prototype-calendar-captured-at-event',
  };
}

/** Reconstruct event 67's missing-person sect-history segments. */
export function nativeSectEvent67MissingPersonDisplay(record, { people = [] } = {}) {
  const payload = record?.payload;
  if (record?.eventId !== 67 || !Array.isArray(payload) || payload.length !== 2
    || !payload.every(Number.isInteger) || payload[0] !== 67 || payload[1] < 0
    || record.relatedPersonId !== payload[1]) return null;

  const date = capturedYearSegments(record, 67);
  const missingText = personalHistoryResourceText(67, 'eventt670');
  if (!date || !missingText) return null;

  const missingPerson = nativeHistoryPersonById(people, payload[1]);
  const segments = [date.text, nativePersonName(missingPerson), missingText];
  return {
    eventId: 67,
    personId: payload[1],
    personResolved: Boolean(missingPerson),
    resourceKey: `event0 + captured-year(${date.year}) + event1 + name{${payload[1]}} + eventt670`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstruct event 69's three native sect-history segments. */
export function nativeSectEvent69ReturnDisplay(record, { people = [] } = {}) {
  const payload = record?.payload;
  if (record?.eventId !== 69 || !Array.isArray(payload) || payload.length !== 2
    || !payload.every(Number.isInteger) || payload[0] !== 69 || payload[1] < 0
    || record.relatedPersonId !== payload[1]) return null;

  const date = capturedYearSegments(record, 69);
  const returnText = personalHistoryResourceText(69, 'eventt690');
  if (!date || !returnText) return null;

  const returned = nativeHistoryPersonById(people, payload[1]);
  const segments = [date.text, nativePersonName(returned), returnText];
  return {
    eventId: 69,
    personId: payload[1],
    personResolved: Boolean(returned),
    resourceKey: `event0 + captured-year(${date.year}) + event1 + name{${payload[1]}} + eventt690`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstructs event 70's five native sect-history segments. */
export function nativeSectLostDiscipleReturnDisplay(record, { people = [] } = {}) {
  const payload = record?.payload;
  if (record?.eventId !== 70 || !Array.isArray(payload) || payload.length !== 3
    || payload.some((value) => !Number.isInteger(value) || value < 0) || payload[0] !== 70
    || record.relatedPersonId !== payload[1] || record.sourcePersonId !== payload[2]) return null;

  const date = capturedYearSegments(record, 70);
  const foundText = personalHistoryResourceText(70, 'eventt700');
  const returnText = personalHistoryResourceText(70, 'eventt701');
  if (!date || !foundText || !returnText) return null;

  const candidate = nativeHistoryPersonById(people, payload[1]);
  const returned = nativeHistoryPersonById(people, payload[2]);
  const segments = [date.text, nativePersonName(candidate), foundText, nativePersonName(returned), returnText];
  return {
    eventId: 70,
    candidatePersonId: payload[1],
    candidatePersonResolved: Boolean(candidate),
    sourcePersonId: payload[2],
    sourcePersonResolved: Boolean(returned),
    resourceKey: `event0 + captured-year(${date.year}) + event1 + name{${payload[1]}} + eventt700 + name{${payload[2]}} + eventt701`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/**
 * Reconstruct the native guest-partner incident history. Event 63 is blocked
 * by the sect array; event 64 records the breach and repeats the target name
 * before its capture tail. The source uses native info{ID} resolution while
 * the target uses name{ID} censor/on-star behavior.
 */
export function nativeSectGuestDepartureDisplay(record, { people = [] } = {}) {
  const eventId = record?.eventId;
  const payload = record?.payload;
  if (![63, 64].includes(eventId) || !Array.isArray(payload) || payload.length !== 3
    || payload[0] !== eventId || !Number.isInteger(payload[1]) || payload[1] < 0
    || !Number.isInteger(payload[2]) || payload[2] < 0
    || record.sourcePersonId !== payload[1]
    || record.targetPersonId !== payload[2]
    || record.relatedPersonId !== payload[2]) return null;

  const date = capturedYearSegments(record, eventId);
  const attackerPrefix = personalHistoryResourceText(eventId, 'eventt630');
  const incident = personalHistoryResourceText(eventId, 'eventt631');
  const outcome = personalHistoryResourceText(eventId, eventId === 63 ? 'eventt632' : 'eventt640');
  const captureTail = eventId === 64 ? personalHistoryResourceText(eventId, 'eventt641') : null;
  if (!date || !attackerPrefix || !incident || !outcome || (eventId === 64 && !captureTail)) return null;

  const sourcePerson = nativeHistoryPersonById(people, payload[1]);
  const targetPerson = nativeHistoryPersonById(people, payload[2]);
  const targetName = nativePersonName(targetPerson);
  const segments = [
    `${date.text}${attackerPrefix}`,
    nativeInfoPersonName(sourcePerson),
    incident,
    targetName,
    outcome,
  ];
  if (eventId === 64) segments.push(targetName, captureTail);

  const yearKey = date.yearSource === 'native-root-ints-year-cache'
    ? "root.ints['year']"
    : `captured-year(${date.year})`;
  const resourceKey = `event0 + ${yearKey} + event1 + eventt630 + info{${payload[1]}} + eventt631 + name{${payload[2]}} + ${eventId === 63 ? 'eventt632' : `eventt640 + name{${payload[2]}} + eventt641`}`;
  return {
    eventId,
    sourcePersonId: payload[1],
    sourcePersonResolved: Boolean(sourcePerson),
    targetPersonId: payload[2],
    targetPersonResolved: Boolean(targetPerson),
    infoPersonReferences: [{ segmentIndex: 1, personId: payload[1] }],
    resourceKey,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstruct the five native sect-history slots for guest-conflict event 54. */
export function nativeSectGuestCreationConflictDisplay(record, { people = [] } = {}) {
  const payload = record?.payload;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  if (record?.eventId !== 54 || !Array.isArray(payload) || payload.length !== 4
    || !payload.every(validInt32) || payload[0] !== 54
    || payload[1] < 0 || payload[3] < 0
    || (record.sourcePersonId !== undefined && record.sourcePersonId !== payload[1])
    || (record.relatedPersonId !== undefined && record.relatedPersonId !== payload[3])
    || (record.fami !== undefined && record.fami !== payload[2])
    || (record.season !== undefined && typeof record.season !== 'string')) return null;

  const date = capturedYearSegments(record, 54);
  const conflictLead = personalHistoryResourceText(54, 'eventt540');
  const conflictSuffix = personalHistoryResourceText(54, 'eventt541');
  if (!date || !conflictLead || !conflictSuffix) return null;

  const targetId = payload[1];
  const familyCode = payload[2];
  const guestId = payload[3];
  const target = nativeHistoryPersonById(people, targetId);
  const guest = nativeHistoryPersonById(people, guestId);
  let conflictFamily = conflictLead;
  let familyName = null;
  if (familyCode !== -1) {
    familyName = personalHistoryResourceText(54, `fami${familyCode}`);
    const possessive = personalHistoryResourceText(54, 'de');
    if (!familyName || !possessive) return null;
    conflictFamily += `${familyName}${possessive}`;
  }

  const segments = [
    date.text,
    nativePersonName(target),
    conflictFamily,
    nativeInfoPersonName(guest),
    conflictSuffix,
  ];
  return {
    eventId: 54,
    targetPersonId: targetId,
    targetPersonResolved: Boolean(target),
    familyCode,
    familyName,
    guestPersonId: guestId,
    guestPersonResolved: Boolean(guest),
    resourceKey: `event0 + native-year(${date.year}) + event1 + name{${targetId}} + eventt540${familyCode === -1 ? '' : ` + fami${familyCode} + de`} + info{${guestId}} + eventt541`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    namePersonReferences: [{ segmentIndex: 1, personId: targetId }],
    infoPersonReferences: [{ segmentIndex: 3, personId: guestId }],
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

function nativeGuestEvent59HistoryOutput(payload, date, people) {
  if (!Array.isArray(payload) || payload.length !== 6 || payload[0] !== 59
    || !Number.isSafeInteger(payload[1]) || payload[1] < 0
    || !Number.isSafeInteger(payload[2]) || payload[2] < 0
    || !Number.isSafeInteger(payload[3]) || payload[3] < 0
    || !Number.isSafeInteger(payload[4]) || payload[4] < 0
    || (payload[5] !== 0 && payload[5] !== 1)) return null;

  const familyPrefix = personalHistoryResourceText(59, 'fami');
  const familyName = personalHistoryResourceText(59, `fami${payload[1]}`);
  const possessive = personalHistoryResourceText(59, 'de');
  const incident = personalHistoryResourceText(59, 'eventt590');
  if (!date || !familyPrefix || !familyName || !possessive || !incident) return null;

  const source = nativeHistoryPersonById(people, payload[2]);
  const target = nativeHistoryPersonById(people, payload[3]);
  const segments = [
    `${date.text}${familyPrefix}${familyName}${possessive}`,
    nativeInfoPersonName(source),
    incident,
    nativePersonName(target),
  ];
  let compensationText = null;
  if (payload[5] === 1) {
    const claim = personalHistoryResourceText(59, 'eventt591');
    const relationTail = personalHistoryResourceText(59, 'eventt592');
    const wan = personalHistoryResourceText(59, 'wan');
    const money = personalHistoryResourceText(59, 'money');
    if (!claim || !relationTail || !wan || !money) return null;
    compensationText = `${claim}${familyPrefix}${familyName}${relationTail}${payload[4]}${wan}${money}`;
    segments.push(compensationText);
  }

  return {
    eventId: 59,
    sourcePersonId: payload[2],
    sourcePersonResolved: Boolean(source),
    targetPersonId: payload[3],
    targetPersonResolved: Boolean(target),
    infoPersonReferences: [{ segmentIndex: 1, personId: payload[2] }],
    familyCode: payload[1],
    familyName,
    compensationAmount: payload[4],
    compensationDisplayFlag: payload[5],
    compensationText,
    resourceKey: `event0 + ${date.yearSource === 'native-root-ints-year-cache' ? 'native' : 'captured'}-year(${date.year}) + event1 + fami + fami${payload[1]} + de + info{${payload[2]}} + eventt590 + name{${payload[3]}}${payload[5] === 1 ? ` + eventt591 + fami + fami${payload[1]} + eventt592 + ${payload[4]} + wan + money` : ''}`,
    text: segments.join(''),
    segments,
  };
}

/** Reconstruct the verified event-59 sect history and its optional payment tail. */
export function nativeSectGuestEvent59Display(record, { people = [] } = {}) {
  const payload = record?.payload;
  if (record?.eventId !== 59 || !Array.isArray(payload) || payload.length !== 6
    || payload[0] !== 59 || !Number.isInteger(payload[1]) || payload[1] < 0
    || !Number.isInteger(payload[2]) || payload[2] < 0
    || !Number.isInteger(payload[3]) || payload[3] < 0
    || !Number.isInteger(payload[4]) || payload[4] < 0
    || (payload[5] !== 0 && payload[5] !== 1)
    || record.relatedPersonId !== payload[3]
    || record.sourcePersonId !== payload[2]
    || record.targetPersonId !== payload[3]
    || record.compensationAmount !== payload[4]
    || record.compensationDisplayFlag !== payload[5]) return null;

  const date = capturedYearSegments(record, 59);
  const display = nativeGuestEvent59HistoryOutput(payload, date, people);
  if (!display) return null;
  return {
    ...display,
    nativeOutputSegments: display.segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstructs the native three-segment guest demonic-fall chronicle entry. */
export function nativeSectGuestEvent60Display(record, { people = [] } = {}) {
  const payload = record?.payload;
  if (record?.eventId !== 60 || !Array.isArray(payload) || payload.length !== 3
    || payload[0] !== 60 || !payload.every((value) => Number.isSafeInteger(value)
      && value >= 0 && value <= 0x7fffffff)
    || record.fami !== payload[1]
    || record.relatedPersonId !== payload[2]) return null;

  const date = capturedYearSegments(record, 60);
  const familyPrefix = personalHistoryResourceText(60, 'fami');
  const familyName = personalHistoryResourceText(60, `fami${payload[1]}`);
  const possessive = personalHistoryResourceText(60, 'de');
  const incident = personalHistoryResourceText(60, 'eventt600');
  if (!date || !familyPrefix || !familyName || !possessive || !incident) return null;

  const person = nativeHistoryPersonById(people, payload[2]);
  const segments = [
    `${date.text}${familyPrefix}${familyName}${possessive}`,
    nativeInfoPersonName(person),
    incident,
  ];
  return {
    eventId: 60,
    familyCode: payload[1],
    familyName,
    personId: payload[2],
    personResolved: Boolean(person),
    infoPersonReferences: [{ segmentIndex: 1, personId: payload[2] }],
    resourceKey: `event0 + captured-year(${date.year}) + event1 + fami + fami${payload[1]} + de + info{${payload[2]}} + eventt600`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstructs the verified event-61 bounty and event-62 grudge chronicle rows. */
export function nativeSectGuestEvent61Or62Display(record, { people = [] } = {}) {
  const eventId = record?.eventId;
  const payload = record?.payload;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= 0 && value <= 0x7fffffff;
  const validSignedInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  const validPayload = Array.isArray(payload)
    && payload.length === (eventId === 61 ? 5 : 3)
    && (eventId === 61
      ? validInt32(payload[0]) && validInt32(payload[1]) && validInt32(payload[2])
        && validInt32(payload[3]) && validSignedInt32(payload[4])
      : payload.every(validInt32));
  if (![61, 62].includes(eventId) || !Array.isArray(payload)
    || !validPayload || payload[0] !== eventId
    || (record.relatedPersonId !== undefined && record.relatedPersonId !== payload[1])
    || (record.targetPersonId !== undefined && record.targetPersonId !== payload[1])
    || (record.sourcePersonId !== undefined && record.sourcePersonId !== payload[2])
    || (record.season !== undefined && typeof record.season !== 'string')) return null;

  const date = capturedYearSegments(record, eventId);
  const winnerId = payload[1];
  const sourceId = payload[2];
  const winner = nativeHistoryPersonById(people, winnerId);
  const source = nativeHistoryPersonById(people, sourceId);
  if (!date) return null;

  if (eventId === 62) {
    const lead = personalHistoryResourceText(62, 'eventt620');
    const suffix = personalHistoryResourceText(62, 'eventt621');
    if (!lead || !suffix) return null;
    const segments = [date.text, nativePersonName(winner), lead, nativeInfoPersonName(source), suffix];
    return {
      eventId,
      winnerPersonId: winnerId,
      winnerPersonResolved: Boolean(winner),
      sourcePersonId: sourceId,
      sourcePersonResolved: Boolean(source),
      namePersonReferences: [{ segmentIndex: 1, personId: winnerId }],
      infoPersonReferences: [{ segmentIndex: 3, personId: sourceId }],
      resourceKey: `event0 + captured-year(${date.year}) + event1 + name{${winnerId}} + eventt620 + info{${sourceId}} + eventt621`,
      text: segments.join(''),
      segments,
      nativeOutputSegments: segments,
      capturedSeason: record.season,
      yearSource: date.yearSource,
      timeSource: date.yearSource,
    };
  }

  const bounty = payload[3];
  const unitFlag = payload[4];
  const lead = personalHistoryResourceText(61, 'eventt610');
  const suffix = personalHistoryResourceText(61, 'eventt611');
  const money = personalHistoryResourceText(61, 'money');
  const wan = unitFlag === 0 ? null : personalHistoryResourceText(61, 'wan');
  if (!lead || !suffix || !money || (unitFlag !== 0 && !wan)) return null;
  const bountyText = `${suffix}${bounty}${wan ?? ''}${money}`;
  const segments = [date.text, nativePersonName(winner), lead, nativeInfoPersonName(source), bountyText];
  return {
    eventId,
    winnerPersonId: winnerId,
    winnerPersonResolved: Boolean(winner),
    sourcePersonId: sourceId,
    sourcePersonResolved: Boolean(source),
    bountyAmount: bounty,
    bountyDisplayFlag: unitFlag,
    namePersonReferences: [{ segmentIndex: 1, personId: winnerId }],
    infoPersonReferences: [{ segmentIndex: 3, personId: sourceId }],
    resourceKey: `event0 + captured-year(${date.year}) + event1 + name{${winnerId}} + eventt610 + info{${sourceId}} + eventt611 + ${bounty}${wan ? ' + wan' : ''} + money`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstructs the five native sect-history slots for event-65 rescue. */
export function nativeSectGuestEvent65Display(record, { people = [] } = {}) {
  const payload = record?.payload;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  if (record?.eventId !== 65 || !Array.isArray(payload) || payload.length !== 4
    || !payload.every(validInt32) || payload[0] !== 65 || payload[1] < 0 || payload[3] < 0
    || (record.relatedPersonId !== undefined && record.relatedPersonId !== payload[1])
    || (record.targetPersonId !== undefined && record.targetPersonId !== payload[1])
    || (record.sourcePersonId !== undefined && record.sourcePersonId !== payload[3])
    || (record.fami !== undefined && record.fami !== payload[2])
    || (record.season !== undefined && typeof record.season !== 'string')) return null;

  const date = capturedYearSegments(record, 65);
  const rescuedId = payload[1];
  const familyCode = payload[2];
  const rescuerId = payload[3];
  const rescuedPerson = nativeHistoryPersonById(people, rescuedId);
  const rescuer = nativeHistoryPersonById(people, rescuerId);
  const rescuedName = nativePersonName(rescuedPerson);
  const lead = personalHistoryResourceText(65, 'eventt650');
  const suffix = personalHistoryResourceText(65, 'eventt651');
  const familyName = familyCode === -1 ? null : personalHistoryResourceText(65, `fami${familyCode}`);
  const possessive = familyCode === -1 ? null : personalHistoryResourceText(65, 'de');
  if (!date || !lead || !suffix || (familyCode !== -1 && (!familyName || !possessive))) return null;

  const incidentSegment = familyCode === -1 ? lead : `${lead}${familyName}${possessive}`;
  const rescuerSegment = familyCode === -1
    ? nativePersonName(rescuer)
    : nativeInfoPersonName(rescuer);
  const segments = [date.text, rescuedName, incidentSegment, rescuerSegment, suffix];
  return {
    eventId: 65,
    rescuedPersonId: rescuedId,
    rescuedPersonResolved: Boolean(rescuedPerson),
    familyCode,
    familyName,
    rescuerId,
    rescuerResolved: Boolean(rescuer),
    namePersonReferences: [
      { segmentIndex: 1, personId: rescuedId },
      ...(familyCode === -1 ? [{ segmentIndex: 3, personId: rescuerId }] : []),
    ],
    infoPersonReferences: familyCode === -1 ? [] : [{ segmentIndex: 3, personId: rescuerId }],
    resourceKey: `event0 + captured-year(${date.year}) + event1 + name{${rescuedId}} + eventt650${familyCode === -1 ? '' : ` + fami{${familyCode}} + de`} + ${familyCode === -1 ? 'name' : 'info'}{${rescuerId}} + eventt651`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstruct the verified five-segment guest event-56 injury chronicle entry. */
export function nativeSectGuestEvent56Display(record, { people = [] } = {}) {
  const payload = record?.payload;
  const validNativeInt = (value) => Number.isSafeInteger(value)
    && value >= 0 && value <= 0x7fffffff;
  if (record?.eventId !== 56 || !Array.isArray(payload) || payload.length !== 4
    || payload[0] !== 56 || !payload.slice(1).every(validNativeInt)
    || record.relatedPersonId !== payload[1]
    || record.targetPersonId !== payload[1]
    || record.fami !== payload[2]
    || record.sourcePersonId !== payload[3]) return null;

  const date = capturedYearSegments(record, 56);
  const victimPrefix = personalHistoryResourceText(56, 'eventt560');
  const familyPrefix = personalHistoryResourceText(56, 'fami');
  const familyName = personalHistoryResourceText(56, `fami${payload[2]}`);
  const possessive = personalHistoryResourceText(56, 'de');
  const injurySuffix = personalHistoryResourceText(56, 'eventt561');
  if (!date || !victimPrefix || !familyPrefix || !familyName || !possessive || !injurySuffix) return null;

  const victim = nativeHistoryPersonById(people, payload[1]);
  const attacker = nativeHistoryPersonById(people, payload[3]);
  const segments = [
    date.text,
    nativePersonName(victim),
    `${victimPrefix}${familyPrefix}${familyName}${possessive}`,
    nativeInfoPersonName(attacker),
    injurySuffix,
  ];
  return {
    eventId: 56,
    victimPersonId: payload[1],
    victimPersonResolved: Boolean(victim),
    attackerFamilyCode: payload[2],
    attackerFamilyName: familyName,
    attackerPersonId: payload[3],
    attackerPersonResolved: Boolean(attacker),
    infoPersonReferences: [{ segmentIndex: 3, personId: payload[3] }],
    resourceKey: `event0 + captured-year(${date.year}) + event1 + name{${payload[1]}} + eventt560 + fami + fami${payload[2]} + de + info{${payload[3]}} + eventt561`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstruct the six history.re output slots for sect event 57. */
export function nativeSectEvent57Display(record, { people = [], equipment = [] } = {}) {
  const payload = record?.payload;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  if (record?.eventId !== 57 || !Array.isArray(payload) || payload.length !== 6
    || !payload.every(validInt32) || payload[0] !== 57 || payload[1] < 0
    || (payload[2] !== -1 && (payload[2] < 0 || payload[2] > 7)) || payload[3] < 0
    || payload[4] < 0 || payload[4] > 4 || payload[5] < 0
    || (record.relatedPersonId !== undefined && record.relatedPersonId !== payload[1])
    || (record.season !== undefined && typeof record.season !== 'string')) return null;

  const date = capturedYearSegments(record, 57);
  const familyText = personalHistoryResourceText(57, `fami${payload[1]}`);
  const possessive = personalHistoryResourceText(57, 'de');
  const affectionLead = personalHistoryResourceText(57, 'eventt550');
  const giftText = personalHistoryResourceText(57, 'eventt551');
  const infoPerson = nativeHistoryPersonById(people, payload[2]);
  const namedPerson = nativeHistoryPersonById(people, payload[3]);
  const equipmentItem = nativeHistoryEquipmentById(equipment, payload[4], payload[5]);
  if (!date || !familyText || !possessive || !affectionLead || !giftText || !equipmentItem) return null;

  const segments = [
    `${date.text}${familyText}${possessive}`,
    nativeInfoPersonName(infoPerson),
    affectionLead,
    nativePersonName(namedPerson),
    giftText,
    equipmentItem.name,
  ];
  return {
    eventId: 57,
    relatedPersonId: payload[1],
    familyResourceId: payload[1],
    infoPersonId: payload[2],
    infoPersonResolved: Boolean(infoPerson),
    namePersonId: payload[3],
    namePersonResolved: Boolean(namedPerson),
    equipmentCategoryId: payload[4],
    equipmentId: payload[5],
    equipmentResolved: true,
    infoPersonReferences: [{ segmentIndex: 1, personId: payload[2] }],
    namePersonReferences: [{ segmentIndex: 3, personId: payload[3] }],
    resourceKey: `event0 + root.ints['year'] + event1 + fami{${payload[1]}} + de + info{${payload[2]}} + eventt550 + name{${payload[3]}} + eventt551 + equip${payload[4]}_${payload[5]}`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstruct the verified seven-segment guest event-58 unrequited-love chronicle entry. */
export function nativeSectGuestEvent58Display(record, { people = [] } = {}) {
  const payload = record?.payload;
  const validNativeInt = (value) => Number.isSafeInteger(value)
    && value >= 0 && value <= 0x7fffffff;
  if (record?.eventId !== 58 || !Array.isArray(payload) || payload.length !== 4
    || payload[0] !== 58 || !payload.slice(1).every(validNativeInt)
    || payload[2] > 7
    || record.relatedPersonId !== payload[1]
    || record.targetPersonId !== payload[1]
    || record.fami !== payload[2]
    || record.sourcePersonId !== payload[3]) return null;

  const date = capturedYearSegments(record, 58);
  const selectedPerson = nativeHistoryPersonById(people, payload[1]);
  const expiringPerson = nativeHistoryPersonById(people, payload[3]);
  const relationLead = personalHistoryResourceText(58, 'eventt580');
  const familyName = personalHistoryResourceText(58, `fami${payload[2]}`);
  const possessive = personalHistoryResourceText(58, 'de');
  const loveDescription = personalHistoryResourceText(58, 'eventt581');
  const breakthroughDescription = personalHistoryResourceText(58, 'eventt582');
  if (!date || !relationLead || !familyName || !possessive
    || !loveDescription || !breakthroughDescription) return null;

  const segments = [
    date.text,
    nativePersonName(selectedPerson),
    `${relationLead}${familyName}${possessive}`,
    nativeInfoPersonName(expiringPerson),
    loveDescription,
    nativePersonName(selectedPerson),
    breakthroughDescription,
  ];
  return {
    eventId: 58,
    selectedPersonId: payload[1],
    selectedPersonResolved: Boolean(selectedPerson),
    expiringPersonFamilyCode: payload[2],
    expiringPersonFamilyName: familyName,
    expiringPersonId: payload[3],
    expiringPersonResolved: Boolean(expiringPerson),
    namePersonReferences: [
      { segmentIndex: 1, personId: payload[1] },
      { segmentIndex: 5, personId: payload[1] },
    ],
    infoPersonReferences: [{ segmentIndex: 3, personId: payload[3] }],
    resourceKey: `event0 + captured-year(${date.year}) + event1 + name{${payload[1]}} + eventt580 + fami{${payload[2]}} + de + info{${payload[3]}} + eventt581 + name{${payload[1]}} + eventt582`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstruct event 83's seven ordered root.addhistorya/history.re segments. */
export function nativeSectEvent83Display(record, { people = [] } = {}) {
  const payload = record?.payload;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  const opaqueReference = record?.nativeOpaqueNameReference;
  const referenceKnown = record?.nativeNameReferenceValueKnown;
  if (record?.eventId !== 83 || !Array.isArray(payload) || payload.length !== 3
    || !payload.every(validInt32) || payload[0] !== 83 || payload[1] < 0
    || record.relatedPersonId !== payload[1]
    || typeof referenceKnown !== 'boolean'
    || (referenceKnown === false
      ? opaqueReference?.sourceRegister !== 'W22'
        || opaqueReference?.preferredSlotVa !== '0x1e34008'
        || opaqueReference?.valueKnown !== false
        || opaqueReference?.surrogateValue !== payload[2]
      : opaqueReference !== undefined && opaqueReference.valueKnown !== true)) return null;

  const date = capturedYearSegments(record, 83);
  const middlePrefix = personalHistoryResourceText(83, 'eventt830');
  const grievance = personalHistoryResourceText(83, 'eventt831');
  const ending = personalHistoryResourceText(83, 'eventt832');
  if (!date || !middlePrefix || !grievance || !ending) return null;

  const sourcePersonId = payload[1];
  const nameTokenPersonId = payload[2];
  const source = nativeHistoryPersonById(people, sourcePersonId);
  const referencedPerson = nameTokenPersonId >= 0
    ? nativeHistoryPersonById(people, nameTokenPersonId)
    : null;
  const referencedName = nativePersonName(referencedPerson);
  const segments = [
    date.text,
    nativePersonName(source),
    middlePrefix,
    referencedName,
    grievance,
    referencedName,
    ending,
  ];
  return {
    eventId: 83,
    sourcePersonId,
    sourcePersonResolved: Boolean(source),
    nameTokenPersonId,
    nameTokenPersonResolved: Boolean(referencedPerson),
    nameReferenceValueKnown: referenceKnown,
    resourceKey: `event0 + root.ints['year'] + event1 + name{${sourcePersonId}} + eventt830 + name{${nameTokenPersonId}} + eventt831 + name{${nameTokenPersonId}} + eventt832`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstruct the five ordered sect-history segments for events 143 and 144. */
export function nativeSectReplacementSpouseDisplay(record, { people = [] } = {}) {
  const payload = record?.payload;
  const eventId = record?.eventId;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  if ((eventId !== 143 && eventId !== 144) || !Array.isArray(payload) || payload.length !== 3
    || !payload.every(validInt32) || payload[0] !== eventId || payload[1] < 0 || payload[2] < 0
    || payload[1] === payload[2] || record.relatedPersonId !== payload[1]) return null;

  const date = capturedYearSegments(record, eventId);
  const transition = personalHistoryResourceText(eventId, 'eventt1430');
  const grievance = personalHistoryResourceText(eventId, eventId === 143 ? 'eventt1431' : 'eventt1440');
  if (!date || !transition || !grievance) return null;

  const candidatePersonId = payload[1];
  const sourcePersonId = payload[2];
  const candidate = nativeHistoryPersonById(people, candidatePersonId);
  const source = nativeHistoryPersonById(people, sourcePersonId);
  const segments = [
    date.text,
    nativePersonName(candidate),
    transition,
    nativePersonName(source),
    grievance,
  ];
  const tailKey = eventId === 143 ? 'eventt1431' : 'eventt1440';
  return {
    eventId,
    candidatePersonId,
    candidateResolved: Boolean(candidate),
    sourcePersonId,
    sourceResolved: Boolean(source),
    infoPersonReferences: [
      { segmentIndex: 1, personId: candidatePersonId },
      { segmentIndex: 3, personId: sourcePersonId },
    ],
    resourceKey: `event0 + root.ints['year'] + event1 + name{${candidatePersonId}} + eventt1430 + name{${sourcePersonId}} + ${tailKey}`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstruct event 148's five sect-history segments in native payload order. */
export function nativeSectDaoPactBetrayalDisplay(record, { people = [] } = {}) {
  const payload = record?.payload;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  if (record?.eventId !== 148 || !Array.isArray(payload) || payload.length !== 3
    || !payload.every(validInt32) || payload[0] !== 148 || payload[1] < 0 || payload[2] < 0
    || payload[1] === payload[2] || record.relatedPersonId !== payload[1]
    || (record.sourcePersonId !== undefined && record.sourcePersonId !== payload[1])
    || (record.candidatePersonId !== undefined && record.candidatePersonId !== payload[2])) return null;

  const date = capturedYearSegments(record, 148);
  const discovery = personalHistoryResourceText(148, 'eventt1480');
  const betrayal = personalHistoryResourceText(148, 'eventt1481');
  if (!date || !discovery || !betrayal) return null;

  const sourcePersonId = payload[1];
  const candidatePersonId = payload[2];
  const source = nativeHistoryPersonById(people, sourcePersonId);
  const candidate = nativeHistoryPersonById(people, candidatePersonId);
  const segments = [
    date.text,
    nativePersonName(source),
    discovery,
    nativePersonName(candidate),
    betrayal,
  ];
  return {
    eventId: 148,
    sourcePersonId,
    sourceResolved: Boolean(source),
    candidatePersonId,
    candidateResolved: Boolean(candidate),
    infoPersonReferences: [
      { segmentIndex: 1, personId: sourcePersonId },
      { segmentIndex: 3, personId: candidatePersonId },
    ],
    resourceKey: `event0 + root.ints['year'] + event1 + name{${sourcePersonId}} + eventt1480 + name{${candidatePersonId}} + eventt1481`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstruct the five ordered sect-history segments for proposal events 145 and 146. */
export function nativeSectMarriageOutcomeDisplay(record, { people = [] } = {}) {
  const payload = record?.payload;
  const eventId = record?.eventId;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  if ((eventId !== 145 && eventId !== 146) || !Array.isArray(payload) || payload.length !== 3
    || !payload.every(validInt32) || payload[0] !== eventId || payload[1] < 0 || payload[2] < 0
    || payload[1] === payload[2] || record.relatedPersonId !== payload[1]) return null;

  const date = capturedYearSegments(record, eventId);
  const transition = personalHistoryResourceText(eventId, 'eventt1450');
  const reflection = personalHistoryResourceText(eventId, 'eventt1451');
  const outcomeKey = eventId === 145 ? 'eventt1453' : 'eventt1460';
  const outcome = personalHistoryResourceText(eventId, outcomeKey);
  if (!date || !transition || !reflection || !outcome) return null;

  const firstParticipantId = payload[1];
  const secondParticipantId = payload[2];
  const firstParticipant = nativeHistoryPersonById(people, firstParticipantId);
  const secondParticipant = nativeHistoryPersonById(people, secondParticipantId);
  const tail = `${reflection}${outcome}`;
  const segments = [
    date.text,
    nativePersonName(firstParticipant),
    transition,
    nativePersonName(secondParticipant),
    tail,
  ];
  return {
    eventId,
    outcome: eventId === 145 ? 'accepted' : 'declined',
    firstParticipantId,
    firstParticipantResolved: Boolean(firstParticipant),
    secondParticipantId,
    secondParticipantResolved: Boolean(secondParticipant),
    infoPersonReferences: [
      { segmentIndex: 1, personId: firstParticipantId },
      { segmentIndex: 3, personId: secondParticipantId },
    ],
    resourceKey: `event0 + root.ints['year'] + event1 + name{${firstParticipantId}} + eventt1450 + name{${secondParticipantId}} + ${outcomeKey}`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstruct the six ordered sect-history segments for partner-child event 88. */
export function nativeSectPartnerChildDisplay(record, { people = [] } = {}) {
  const payload = record?.payload;
  const validInt32 = (value) => Number.isSafeInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  if (record?.eventId !== 88 || !Array.isArray(payload) || payload.length !== 4
    || !payload.every(validInt32) || payload[0] !== 88
    || payload.slice(1).some((personId) => personId < 0)
    || new Set(payload.slice(1)).size !== 3
    || record.relatedPersonId !== payload[1]) return null;

  const date = capturedYearSegments(record, 88);
  const conjunction = personalHistoryResourceText(88, 'eventt880');
  const birthText = personalHistoryResourceText(88, 'eventt881');
  if (!date || !conjunction || !birthText) return null;

  const [sourcePersonId, partnerPersonId, childPersonId] = payload.slice(1);
  const source = nativeHistoryPersonById(people, sourcePersonId);
  const partner = nativeHistoryPersonById(people, partnerPersonId);
  const child = nativeHistoryPersonById(people, childPersonId);
  const segments = [
    date.text,
    nativePersonName(source),
    nativeCensorModel(conjunction),
    nativePersonName(partner),
    nativeCensorModel(birthText),
    nativePersonName(child),
  ];
  return {
    eventId: 88,
    sourcePersonId,
    sourcePersonResolved: Boolean(source),
    partnerPersonId,
    partnerPersonResolved: Boolean(partner),
    childPersonId,
    childPersonResolved: Boolean(child),
    infoPersonReferences: [
      { segmentIndex: 1, personId: sourcePersonId },
      { segmentIndex: 3, personId: partnerPersonId },
      { segmentIndex: 5, personId: childPersonId },
    ],
    resourceKey: `event0 + native-year(${date.year}) + event1 + name{${sourcePersonId}} + eventt880 + name{${partnerPersonId}} + eventt881 + name{${childPersonId}}`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstructs the four-slot native event-34 guest relationship prompt. */
export function nativeGuestEvent34PromptDisplay(event, { people = [] } = {}) {
  const validId = (value) => Number.isSafeInteger(value)
    && value >= 0 && value <= 0x7fffffff;
  if (event?.eventId !== 34 || !validId(event.sourceId) || !validId(event.candidateId)) return null;

  const source = nativeHistoryPersonById(people, event.sourceId);
  const candidate = nativeHistoryPersonById(people, event.candidateId);
  if (!source || !candidate || !Number.isSafeInteger(source.fami) || source.fami < 0) return null;

  const prefix = personalHistoryResourceText(34, 'eventt340');
  const familyName = personalHistoryResourceText(34, `fami${source.fami}`);
  const possessive = personalHistoryResourceText(34, 'de');
  const proposal = personalHistoryResourceText(34, 'eventt342');
  if (!prefix || !familyName || !possessive || !proposal) return null;

  const candidateName = nativePersonName(candidate);
  const sourceName = nativeInfoPersonName(source);
  const segments = [
    candidateName,
    `${prefix}${familyName}${possessive}`,
    sourceName,
    proposal,
  ];
  return {
    eventId: 34,
    sourceId: event.sourceId,
    candidateId: event.candidateId,
    familyCode: source.fami,
    familyName,
    candidateName,
    sourceName,
    segments,
    text: segments.join(''),
    resourceKey: `name{${event.candidateId}} + eventt340 + fami${source.fami} + de + info{${event.sourceId}} + eventt342`,
    choiceSegments: [
      { text: candidateName, emphasis: true },
      { text: segments[1] },
      { text: sourceName, emphasis: true },
      { text: proposal },
    ],
  };
}

/**
 * Reconstruct the verified event-74 vacancy message emitted during native
 * death cleanup. Unknown root.rejob codes stay unresolved instead of showing
 * a guessed title. The displayed year remains the captured prototype year.
 */
export function nativeSectJobVacancyDisplay(record) {
  const payload = record?.payload;
  if (record?.eventId !== 74 || !Array.isArray(payload) || payload.length !== 2
    || payload[0] !== 74 || !Number.isInteger(payload[1]) || payload[1] < 2
    || record.relatedJobCode !== payload[1]) return null;

  const role = getNativeJobRole(payload[1]);
  const date = capturedYearSegments(record, 74);
  const eventText = personalHistoryResourceText(74, 'eventt740');
  const colorOpen = personalHistoryResourceText(74, 'colorred');
  const colorClose = personalHistoryResourceText(74, 'color');
  if (!date || !eventText || !colorOpen || !colorClose || !role || role.id === 'unknown') return null;

  const segments = [...date.segments, role.title, eventText];
  const nativeOutputSegments = [...date.segments, colorOpen, role.title, eventText, colorClose];
  return {
    eventId: 74,
    jobCode: payload[1],
    jobTitle: role.title,
    resourceKey: `event0 + captured-year(${date.year}) + event1 + colorred + root.rejob(list[1]) + eventt740 + color`,
    text: segments.join(''),
    segments,
    nativeOutputSegments,
    emphasisColor: '#FF8D8D',
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstruct native event-93 sect history, preferring its captured root year. */
export function nativeSectLifespanPillDisplay(record, { people = [] } = {}) {
  const payload = record?.payload;
  if (record?.eventId !== 93 || !Array.isArray(payload) || ![2, 3].includes(payload.length)
    || payload[0] !== 93 || !Number.isInteger(payload[1]) || payload[1] < 0
    || (payload.length === 3 && (!Number.isInteger(payload[2]) || payload[2] < 0))
    || record.relatedPersonId !== payload[1]) return null;

  const date = capturedYearSegments(record, 93);
  const eventText = personalHistoryResourceText(93, 'eventt930');
  if (!date || !eventText) return null;

  const person = nativeHistoryPersonById(people, payload[1]);
  const partner = payload.length === 3 ? nativeHistoryPersonById(people, payload[2]) : null;
  const name = nativePersonName(person);
  const segments = [date.text, name, eventText];
  return {
    eventId: 93,
    personId: payload[1],
    personResolved: Boolean(person),
    resourceKey: `event0 + captured-year(${date.year}) + event1 + name{${payload[1]}} + eventt930`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
    ...(payload.length === 3 ? { partnerId: payload[2], partnerResolved: Boolean(partner) } : {}),
  };
}

/** Reconstructs the sect-history message for the tag-12 breakthrough rescue. */
export function nativeSectBreakthroughSurvivalDisplay(record, { people = [] } = {}) {
  const payload = record?.payload;
  if (record?.eventId !== 97 || !Array.isArray(payload) || payload.length !== 2
    || payload[0] !== 97 || !Number.isInteger(payload[1]) || payload[1] < 0
    || record.relatedPersonId !== payload[1]) return null;

  const date = capturedYearSegments(record, 97);
  const eventText = personalHistoryResourceText(97, 'eventt970');
  if (!date || !eventText) return null;

  const person = nativeHistoryPersonById(people, payload[1]);
  const name = nativePersonName(person);
  const segments = [date.text, name, eventText];
  return {
    eventId: 97,
    personId: payload[1],
    personResolved: Boolean(person),
    resourceKey: `event0 + captured-year(${date.year}) + event1 + name{${payload[1]}} + eventt970`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}

/** Reconstructs the sect-history message for an expulsion outcome. */
export function nativeSectExileOutcomeDisplay(record, { people = [] } = {}) {
  const eventId = record?.eventId;
  const payload = record?.payload;
  if ((eventId !== 105 && eventId !== 106) || !Array.isArray(payload) || payload.length !== 2
    || payload[0] !== eventId || !Number.isInteger(payload[1]) || payload[1] < 0
    || record.relatedPersonId !== payload[1]) return null;

  const date = capturedYearSegments(record, eventId);
  const eventKey = `eventt${eventId}0`;
  const eventText = personalHistoryResourceText(eventId, eventKey);
  if (!date || !eventText) return null;

  const person = nativeHistoryPersonById(people, payload[1]);
  const name = nativePersonName(person);
  const segments = [date.text, name, eventText];
  return {
    eventId,
    personId: payload[1],
    personResolved: Boolean(person),
    resourceKey: `event0 + captured-year(${date.year}) + event1 + name{${payload[1]}} + ${eventKey}`,
    text: segments.join(''),
    segments,
    nativeOutputSegments: segments,
    capturedSeason: record.season,
    yearSource: date.yearSource,
    timeSource: date.yearSource,
  };
}
