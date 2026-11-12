import test from 'node:test';
import assert from 'node:assert/strict';
import {
  advanceNativeWaimenRecruitment,
  refreshNativeWaimenMaximum,
  updateNativeWaimenSpeed,
} from '../src/native-overview-ledgers.mjs';

test('native waimenmax uses a doubled work0lv cap term and preserves unknown values', () => {
  const ints = { work0lv: 1, work2lv: 2, work5lv: 3, work6lv: 4, waimenmax: 999 };
  assert.deepEqual(refreshNativeWaimenMaximum(ints), {
    status: 'applied', capacity: 340, perLevel: 30,
    levels: { work0lv: '1', work2lv: '2', work5lv: '3', work6lv: '4' },
  });
  assert.equal(ints.waimenmax, 340);

  const absentLevels = { waimenmax: 999 };
  assert.equal(refreshNativeWaimenMaximum(absentLevels).capacity, 10,
    'missing mydicint level keys use the native zero default');

  const malformed = { work0lv: 'unknown', waimenmax: 88 };
  assert.deepEqual(refreshNativeWaimenMaximum(malformed), {
    status: 'unknown-native-level', key: 'work0lv',
  });
  assert.equal(malformed.waimenmax, 88,
    'malformed level data leaves the imported capacity unchanged');

  const tooLarge = { work0lv: Number.MAX_SAFE_INTEGER, waimenmax: 77 };
  assert.equal(refreshNativeWaimenMaximum(tooLarge).status, 'unknown-native-capacity');
  assert.equal(tooLarge.waimenmax, 77,
    'an Int64 result that JavaScript cannot represent exactly leaves the imported capacity unchanged');
});

test('native waimenspeed divides population by 1000, increments, and applies the native upper cap', () => {
  const ints = { waimen: 93, waimenmax: 120, waimenspeed: 1 };
  const floats = { people: 450_670 };
  assert.equal(updateNativeWaimenSpeed(ints, floats), 451);
  assert.equal(ints.waimenspeed, 451, 'the native helper writes the computed annual rate back to ints');
  assert.equal(updateNativeWaimenSpeed({ waimen: 0, waimenmax: 1 }, { people: 0 }), 1,
    'the native formula adds one even when the population quotient is zero');
  assert.equal(updateNativeWaimenSpeed({ waimen: 0, waimenmax: 1 }, { people: 999_999 }), 1000);
});

test('native waimenspeed is zero at capacity and clamps the population-derived allowance to 1000', () => {
  const full = { waimen: 8080, waimenmax: 8080, waimenspeed: 448 };
  assert.equal(updateNativeWaimenSpeed(full, { people: 4_540_200 }), 0);
  assert.equal(full.waimenspeed, 0, 'a full outer roster clears the saved annual rate');

  const available = { waimen: 0, waimenmax: 1 };
  assert.equal(updateNativeWaimenSpeed(available, { people: 20_000_000 }), 1000);
  assert.equal(updateNativeWaimenSpeed({ waimen: 0, waimenmax: 1 }, { people: -100_000 }), 0,
    'negative computed rates are cleared by the native arithmetic-shift BIC');
  assert.equal(updateNativeWaimenSpeed({ waimen: 0, waimenmax: 1 }, { people: Infinity }), 0);
});

test('native waimenspeed follows missing-key zero defaults', () => {
  const ints = {};
  assert.equal(updateNativeWaimenSpeed(ints, {}), 0);
  assert.equal(ints.waimenspeed, 0);

  const available = { waimen: 0, waimenmax: 1 };
  assert.equal(updateNativeWaimenSpeed(available, {}), 1,
    'a missing population key reads zero before the native +1 step');
  assert.equal(updateNativeWaimenSpeed({ waimen: 0, waimenmax: 1 }, { people: Number.NaN }), 1,
    'FCVTZS converts NaN to zero before the native +1 step');
});

test('native waimenspeed leaves the saved key untouched when either source map is absent', () => {
  const ints = { waimen: 2, waimenmax: 4, waimenspeed: 17 };
  assert.equal(updateNativeWaimenSpeed(ints, null), null);
  assert.equal(ints.waimenspeed, 17);
  assert.equal(updateNativeWaimenSpeed(null, { people: 100_000 }), null);
});

test('native annual recruitment consumes the saved rate, then overview refresh computes the next rate', () => {
  const ints = { time: 35, waimen: 10, waimenmax: 100, waimenspeed: 8 };
  const floats = { people: 2_500 };

  assert.deepEqual(advanceNativeWaimenRecruitment(ints, 35), {
    status: 'not-scheduled', incrementedTime: 35, xunsPerYear: 36, rate: 8,
  });
  assert.equal(ints.waimen, 10, 'a non-boundary xun does not increase the outer pool');
  assert.equal(ints.waimenspeed, 8, 'ctoday leaves the previously saved rate unchanged');

  assert.deepEqual(advanceNativeWaimenRecruitment(ints, 36), {
    status: 'applied', incrementedTime: 36, rate: 8, current: 10, capacity: 100, next: 18,
  });
  assert.equal(ints.waimen, 18);
  assert.equal(ints.waimenspeed, 8, 'adday consumes but does not refresh its saved rate');
  assert.equal(updateNativeWaimenSpeed(ints, floats), 3,
    'the following showlrect0/waimenspeeds pass stores the rate for the next xun');
  assert.equal(ints.waimenspeed, 3);
});

test('native annual recruitment caps the count and preserves a full or overfull native map', () => {
  const capped = { waimen: 98, waimenmax: 100, waimenspeed: 3 };
  assert.deepEqual(advanceNativeWaimenRecruitment(capped, 72), {
    status: 'applied', incrementedTime: 72, rate: 3, current: 98, capacity: 100, next: 100,
  });

  for (const current of [100, 105]) {
    const ints = { waimen: current, waimenmax: 100, waimenspeed: 0 };
    const result = advanceNativeWaimenRecruitment(ints, 108);
    assert.equal(result.status, 'zero-rate');
    assert.equal(ints.waimen, current, 'a zero-rate branch does not normalize an existing count');
    assert.equal(ints.waimenspeed, 0);
  }

  const changedCapacity = { waimen: 100, waimenmax: 100, waimenspeed: 8 };
  assert.deepEqual(advanceNativeWaimenRecruitment(changedCapacity, 144), {
    status: 'applied', incrementedTime: 144, rate: 8, current: 100, capacity: 100, next: 100,
  }, 'adday consumes the saved speed and then clamps, without recalculating it from current capacity');
});

test('native annual recruitment leaves incomplete or unsafe source values unknown', () => {
  assert.deepEqual(advanceNativeWaimenRecruitment(null, 36), { status: 'native-map-unavailable' });
  assert.deepEqual(advanceNativeWaimenRecruitment({ waimen: Number.MAX_SAFE_INTEGER + 1 }, 36), {
    status: 'unknown-native-count',
  });

  const ints = { waimen: 2, waimenmax: 4, waimenspeed: 9 };
  assert.deepEqual(advanceNativeWaimenRecruitment(ints, -1), {
    status: 'unknown-native-time',
  });
  assert.equal(ints.waimen, 2);
  assert.equal(ints.waimenspeed, 9, 'invalid time leaves the saved rate untouched');

  assert.deepEqual(advanceNativeWaimenRecruitment({ waimen: 2, waimenmax: 4, waimenspeed: 'unknown' }, 36), {
    status: 'unknown-native-rate',
  });
});
