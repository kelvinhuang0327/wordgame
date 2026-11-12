import {
  NATIVE_AUTO_RECRUITMENT_APPRENTICE_LIMITS,
  NATIVE_GAME_TABLES,
  NATIVE_WORK_RATES,
  REALMS,
} from './data.mjs';

/** Hash-pinned localized tooltip text used by the native overview sidebar. */
export const NATIVE_OVERVIEW_TOOLTIP_CONTENT = Object.freeze({
  waimenspeed: Object.freeze({
    key: 'waimenspeed',
    resourceKey: 'help_waimenspeed',
    title: '外門弟子年增長',
    text: '從庇護民眾中每年獲取外門弟子',
  }),
});

const NATIVE_SAVE_TOOLTIP_TITLES = Object.freeze({
  allneimen: '內門弟子',
  waimenmax: '外門弟子',
  peoplespeed: '受庇護百姓',
  peoples: '庇護人數上限',
});

const NATIVE_WAIMENMAX_LINES = Object.freeze([
  Object.freeze({ key: 'work0lv', label: '主峰' }),
  Object.freeze({ key: 'work2lv', label: '伏魔峰' }),
  Object.freeze({ key: 'work5lv', label: '丹鼎峰' }),
  Object.freeze({ key: 'work6lv', label: '百器峰' }),
]);

const NATIVE_NO_PEOPLESPEED_HELP = '沒有伏魔堂外門弟子在持續進行保護民眾的行為';
const NATIVE_TOOLTIP_BUILDERS = Object.freeze({
  allneimen: buildNativeAllneimenHelp,
  waimenmax: buildNativeWaimenmaxHelp,
  peoplespeed: buildNativePeoplespeedHelp,
  peoples: buildNativePeoplesHelp,
});

function getNativeOverviewCounts(game) {
  const people = game?.disciples;
  if (!Array.isArray(people) || people.length === 0) return null;

  const counts = Array(REALMS.length).fill(0);
  const cultivators = Array(REALMS.length).fill(0);
  for (const person of people) {
    if (!person || person.nativeOverviewEligibilityKnown === false
      || typeof person.alive !== 'boolean' || typeof person.isPet !== 'boolean'
      || typeof person.guest !== 'boolean' || typeof person.fly !== 'boolean'
      || typeof person.leave !== 'boolean'
      || !Number.isInteger(person.nativeLevelL) || person.nativeLevelL < 0
      || person.nativeLevelL >= REALMS.length
      || !Number.isInteger(person.nativeJob) || person.nativeJob < -0x80000000
      || person.nativeJob > 0x7fffffff) return null;

    if (person.alive !== true || person.isPet || person.guest || person.fly || person.leave) continue;
    counts[person.nativeLevelL] += 1;
    if (person.nativeJob < 1) cultivators[person.nativeLevelL] += 1;
  }
  return { counts, cultivators };
}

function getNativeIntegerMap(game) {
  const ints = game?.nativeSaveMaps?.ints;
  return ints && typeof ints === 'object' && !Array.isArray(ints) ? ints : null;
}

function readNativeInteger(ints, key) {
  if (!Object.hasOwn(ints, key)) return 0;
  return Number.isSafeInteger(ints[key]) ? ints[key] : null;
}

/**
 * Rebuild the root.ctoday allneimen text when every native counter input is
 * represented in the prototype. Null means the source state is incomplete;
 * an empty string is a known native result with no lines to display.
 */
export function buildNativeAllneimenHelp(game) {
  const roster = getNativeOverviewCounts(game);
  if (!roster) return null;

  return REALMS.map((realm, level) => (
    roster.counts[level] >= 1 && roster.cultivators[level] >= 1
      ? `${realm}${roster.counts[level]}人各可收${NATIVE_AUTO_RECRUITMENT_APPRENTICE_LIMITS[level]}名弟子\n`
      : ''
  )).join('');
}

/** Rebuild root.cwaimen's dynamic waimenmax help when its integer ledger is known. */
export function buildNativeWaimenmaxHelp(game) {
  const ints = getNativeIntegerMap(game);
  if (!ints) return null;
  const levelUp = NATIVE_GAME_TABLES.houselvup;
  if (!Number.isSafeInteger(levelUp)) return null;

  const rows = [];
  for (const { key, label } of NATIVE_WAIMENMAX_LINES) {
    const level = readNativeInteger(ints, key);
    if (level === null) return null;
    const capacity = level * levelUp;
    if (!Number.isSafeInteger(capacity)) return null;
    rows.push(`${label} ${capacity}\n`);
  }
  return `基礎 10\n${rows.join('')}`;
}

/** Rebuild root.cw2speed's peoplespeed help from the native w2 ledger. */
export function buildNativePeoplespeedHelp(game) {
  const ints = getNativeIntegerMap(game);
  if (!ints) return null;
  const workers = readNativeInteger(ints, 'w2');
  if (workers === null) return null;
  if (workers < 1) return NATIVE_NO_PEOPLESPEED_HELP;

  const rate = NATIVE_WORK_RATES.work2_people;
  if (!Number.isFinite(rate)) return null;
  return `伏魔峰外門弟子${workers}人 x ${String(rate)}`;
}

/** Rebuild root.ctoday's per-level population-cap explanation when all counters are known. */
export function buildNativePeoplesHelp(game) {
  const roster = getNativeOverviewCounts(game);
  const ints = getNativeIntegerMap(game);
  if (!roster || !ints) return null;
  const flying = readNativeInteger(ints, 'fly');
  if (flying === null) return null;

  const caps = NATIVE_GAME_TABLES.peoples;
  if (!Array.isArray(caps) || caps.length < REALMS.length) return null;
  const lines = REALMS.map((realm, level) => (
    roster.counts[level] >= 1 && roster.cultivators[level] >= 1
      ? `${realm}${roster.counts[level]}人 x ${caps[level]}\n`
      : ''
  ));
  const ascendedCap = caps[9];
  if (!Number.isSafeInteger(ascendedCap)) return null;
  lines.push(`飛升${flying}人 x ${ascendedCap}\n`);
  return lines.join('');
}

/** Rebuild dynamic native help when possible, otherwise use the imported source text. */
export function getNativeOverviewTooltip(game, key) {
  const localized = NATIVE_OVERVIEW_TOOLTIP_CONTENT[key];
  if (localized) return localized;

  const title = NATIVE_SAVE_TOOLTIP_TITLES[key];
  if (!title) return null;
  if (key === 'allneimen') {
    const generated = buildNativeAllneimenHelp(game);
    if (generated !== null) {
      if (generated.length === 0) return null;
      return Object.freeze({ key, resourceKey: key, title, text: generated });
    }
  }
  const generated = NATIVE_TOOLTIP_BUILDERS[key](game);
  if (generated !== null) {
    if (generated.length === 0) return null;
    return Object.freeze({ key, resourceKey: key, title, text: generated });
  }
  const text = game?.nativeSaveMaps?.helps?.[key];
  if (typeof text !== 'string' || text.length === 0) return null;
  return Object.freeze({ key, resourceKey: key, title, text });
}
