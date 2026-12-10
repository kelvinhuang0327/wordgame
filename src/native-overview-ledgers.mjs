import { NATIVE_GAME_TABLES } from './data.mjs';

const isRecord = (value) => value !== null && typeof value === 'object' && !Array.isArray(value);

function nativeInt64(value) {
  if (typeof value === 'bigint') return value;
  if (Number.isSafeInteger(value)) return BigInt(value);
  if (typeof value === 'string' && /^-?\d+$/.test(value)) {
    try { return BigInt(value); } catch { return null; }
  }
  return null;
}

function nativeFloatToInt32(value) {
  if (Number.isNaN(value)) return 0;
  if (value >= 2_147_483_647) return 2_147_483_647;
  if (value <= -2_147_483_648) return -2_147_483_648;
  return Math.trunc(value);
}

/**
 * root.cwaimen refreshes the saved outer-disciple cap before root.adday.
 * The native cap calculation doubles the main-peak term even though its help
 * text lists that term once. Missing mydicint keys read as zero.
 */
export function refreshNativeWaimenMaximum(ints) {
  if (!isRecord(ints)) return { status: 'native-map-unavailable' };

  const levelKeys = ['work0lv', 'work2lv', 'work5lv', 'work6lv'];
  const levels = {};
  for (const key of levelKeys) {
    const value = nativeInt64(Object.hasOwn(ints, key) ? ints[key] : 0);
    if (value === null || value < -(1n << 63n) || value > (1n << 63n) - 1n) {
      return { status: 'unknown-native-level', key };
    }
    levels[key] = value;
  }

  const perLevel = nativeInt64(NATIVE_GAME_TABLES.houselvup);
  if (perLevel === null || perLevel < -(1n << 31n) || perLevel > (1n << 31n) - 1n) {
    return { status: 'unknown-native-level-value' };
  }

  // ARM64 MUL/MADD use 64-bit registers without overflow checks.
  const capacity = BigInt.asIntN(64, 10n + perLevel * (
    levels.work0lv * 2n + levels.work2lv + levels.work5lv + levels.work6lv
  ));
  if (capacity < BigInt(Number.MIN_SAFE_INTEGER) || capacity > BigInt(Number.MAX_SAFE_INTEGER)) {
    return { status: 'unknown-native-capacity', nativeValue: capacity.toString() };
  }

  ints.waimenmax = Number(capacity);
  return {
    status: 'applied',
    capacity: Number(capacity),
    perLevel: Number(perLevel),
    levels: Object.fromEntries(Object.entries(levels).map(([key, value]) => [key, value.toString()])),
  };
}

/**
 * root.waimenspeeds recalculates and writes the annual outer-disciple rate
 * when root.showlrect0 refreshes the overview after a tick. Returns null when
 * either source dictionary is unavailable or its required count values are malformed.
 */
export function updateNativeWaimenSpeed(ints, floats) {
  if (!isRecord(ints) || !isRecord(floats)) return null;

  const current = nativeInt64(Object.hasOwn(ints, 'waimen') ? ints.waimen : 0);
  const capacity = nativeInt64(Object.hasOwn(ints, 'waimenmax') ? ints.waimenmax : 0);
  if (current === null || capacity === null) return null;

  const people = Object.hasOwn(floats, 'people') ? Number(floats.people) : 0;
  const populationQuotient = people / 1_000;
  const converted = nativeFloatToInt32(populationQuotient);
  const incremented = (converted + 1) | 0;
  // Native BIC W8, W8, W8, ASR #31 clears a negative value to zero while
  // leaving non-negative values unchanged. It does not round to 32-person blocks.
  const nonNegative = incremented & ~(incremented >> 31);
  const annualLimit = populationQuotient === Infinity ? 0 : Math.min(nonNegative, 1000);
  const rate = current < capacity ? annualLimit : 0;

  ints.waimenspeed = rate;
  return rate;
}

/**
 * root.addday consumes the previously saved annual rate when its incremented
 * native xun counter reaches an exact year boundary, then clamps waimen to
 * waimenmax. root.showlrect0 refreshes that rate only after ctoday returns.
 * Malformed or unsafe integer values remain unknown rather than changing the
 * imported ledger.
 */
export function advanceNativeWaimenRecruitment(ints, incrementedTime, xunsPerYear = 36) {
  if (!isRecord(ints)) return { status: 'native-map-unavailable' };
  const exactTime = nativeInt64(incrementedTime);
  if (exactTime === null || exactTime < 0n
    || !Number.isSafeInteger(xunsPerYear) || xunsPerYear < 1) {
    return { status: 'unknown-native-time' };
  }
  const reportedTime = exactTime >= BigInt(Number.MIN_SAFE_INTEGER)
    && exactTime <= BigInt(Number.MAX_SAFE_INTEGER) ? Number(exactTime) : exactTime;

  const current = nativeInt64(Object.hasOwn(ints, 'waimen') ? ints.waimen : 0);
  const capacity = nativeInt64(Object.hasOwn(ints, 'waimenmax') ? ints.waimenmax : 0);
  if (current === null || capacity === null
    || current < BigInt(Number.MIN_SAFE_INTEGER) || current > BigInt(Number.MAX_SAFE_INTEGER)
    || capacity < BigInt(Number.MIN_SAFE_INTEGER) || capacity > BigInt(Number.MAX_SAFE_INTEGER)) {
    return { status: 'unknown-native-count' };
  }

  const nativeRate = nativeInt64(Object.hasOwn(ints, 'waimenspeed') ? ints.waimenspeed : 0);
  if (nativeRate === null || nativeRate < BigInt(Number.MIN_SAFE_INTEGER)
    || nativeRate > BigInt(Number.MAX_SAFE_INTEGER)) {
    return { status: 'unknown-native-rate' };
  }
  const rate = Number(nativeRate);
  if (exactTime === 0n || exactTime % BigInt(xunsPerYear) !== 0n) {
    return { status: 'not-scheduled', incrementedTime: reportedTime, xunsPerYear, rate };
  }
  if (rate === 0) return { status: 'zero-rate', incrementedTime: reportedTime, rate, current: Number(current), capacity: Number(capacity) };

  const total = BigInt.asIntN(64, current + nativeRate);
  if (total < BigInt(Number.MIN_SAFE_INTEGER) || total > BigInt(Number.MAX_SAFE_INTEGER)) {
    return { status: 'unknown-native-count' };
  }
  const next = total > capacity ? capacity : total;
  ints.waimen = Number(next);
  return {
    status: 'applied', incrementedTime: reportedTime, rate, current: Number(current),
    capacity: Number(capacity), next: Number(next),
  };
}
