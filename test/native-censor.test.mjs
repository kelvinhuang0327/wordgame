import test from 'node:test';
import assert from 'node:assert/strict';

import { nativeCensorModel } from '../src/native-censor.mjs';
import { NATIVE_CENSOR_REPLACEMENT, NATIVE_CENSOR_TERMS } from '../src/native-censor-terms.mjs';

test('keeps the recovered term inventory and replacement token available for evidence checks', () => {
  assert.equal(NATIVE_CENSOR_TERMS.length, 326);
  assert.equal(new Set(NATIVE_CENSOR_TERMS).size, 303);
  assert.ok(NATIVE_CENSOR_TERMS.every((term) => typeof term === 'string' && term.length > 0),
    'the native String.Replace oldValue is never empty for the pinned root.censor term list');
  assert.equal(NATIVE_CENSOR_REPLACEMENT, '***');
});

test('matches the native return dataflow by preserving the input despite discarded Replace results', () => {
  assert.equal(nativeCensorModel('习近平和xjp'), '习近平和xjp');
  assert.equal(nativeCensorModel('XJP'), 'XJP');
  assert.equal(nativeCensorModel('山門記年'), '山門記年');
});

test('leaves non-string values unchanged for callers with unavailable native text', () => {
  assert.equal(nativeCensorModel(null), null);
  assert.equal(nativeCensorModel(undefined), undefined);
});
