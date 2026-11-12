import test from 'node:test';
import assert from 'node:assert/strict';
import { formatNativeFixedTwo, formatNativeShownum, formatNativeShownumf } from '../src/native-format.mjs';

test('formatNativeShownum follows the native integer and 萬 display branches', () => {
  assert.equal(formatNativeShownum(0), '0');
  assert.equal(formatNativeShownum(9999), '9999');
  assert.equal(formatNativeShownum(10_000), '1.00萬');
  assert.equal(formatNativeShownum(34_104_900), '3410.49萬');
  assert.equal(formatNativeShownum(-10_000), '-10000');
  assert.equal(formatNativeShownum(Number.MAX_SAFE_INTEGER + 1), '未知');
});

test('formatNativeShownumf follows the native f2 float and 萬 branches', () => {
  assert.equal(formatNativeShownumf(0), '0.00');
  assert.equal(formatNativeShownumf(450.67), '450.67');
  assert.equal(formatNativeShownumf(1234.5), '1234.50');
  assert.equal(formatNativeShownumf(9999.999), '10000.00',
    'the native threshold is checked before f2 rounds the displayed value');
  assert.equal(formatNativeShownumf(10_000), '1.00萬');
  assert.equal(formatNativeShownumf(4_506_700), '450.67萬');
  assert.equal(formatNativeShownumf(-10_000), '-10000.00');
  assert.equal(formatNativeShownumf(Number.NaN), '未知');
});

test('formatNativeFixedTwo matches the native f2 rate format without grouping', () => {
  assert.equal(formatNativeFixedTwo(0.02), '0.02');
  assert.equal(formatNativeFixedTwo(1234.5), '1234.50');
  assert.equal(formatNativeFixedTwo(-0.25), '-0.25');
  assert.equal(formatNativeFixedTwo(Number.POSITIVE_INFINITY), '未知');
});
