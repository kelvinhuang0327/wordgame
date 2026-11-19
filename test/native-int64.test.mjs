import assert from 'node:assert/strict';
import test from 'node:test';

import {
  isNativeInt64,
  nativeInt32Projection,
  nativeInt64BigInt,
  nativeInt64Calendar,
  nativeInt64Value,
  parseLosslessJson,
  stringifyLosslessJson,
} from '../src/native-int64.mjs';

test('lossless JSON keeps safe integers as Numbers and signed Int64 literals as BigInts', () => {
  const parsed = parseLosslessJson('{"small":9007199254740991,"large":9007199254740993,"text":"9007199254740993"}');
  assert.deepEqual(parsed, {
    small: Number.MAX_SAFE_INTEGER,
    large: 9007199254740993n,
    text: '9007199254740993',
  });
  assert.equal(stringifyLosslessJson(parsed), '{"small":9007199254740991,"large":9007199254740993,"text":"9007199254740993"}');
});

test('lossless JSON round-trips Int64 bounds and rejects integers outside the native range', () => {
  const bounds = [-9223372036854775808n, 9223372036854775807n];
  const serialized = stringifyLosslessJson(bounds);
  assert.equal(serialized, '[-9223372036854775808,9223372036854775807]');
  assert.deepEqual(parseLosslessJson(serialized), bounds);
  assert.throws(() => parseLosslessJson('9223372036854775808'), /outside the signed native Int64 range/);
  assert.throws(() => stringifyLosslessJson(9223372036854775808n), /outside the signed native Int64 range/);
});

test('calendar and low Int32 projections use exact BigInt arithmetic', () => {
  const time = 9007199254740993n;
  const calendar = nativeInt64Calendar(time);
  assert.equal(calendar.time, time);
  assert.equal(nativeInt64BigInt(calendar.year), time / 36n + 1n);
  assert.equal(calendar.month, Number((time % 36n) / 3n) + 1);
  assert.equal(calendar.xun, Number(time % 3n) + 1);
  assert.equal(nativeInt32Projection(0x80000001n), -2147483647);
  assert.equal(nativeInt64BigInt(Number.MAX_SAFE_INTEGER + 1), null);
  assert.equal(isNativeInt64(-9223372036854775808n), true);
  assert.equal(isNativeInt64(9223372036854775808n), false);
  assert.equal(nativeInt64Value(9007199254740993n), 9007199254740993n);
});
