import test from 'node:test';
import assert from 'node:assert/strict';

import {
  generateNativeAddayPetNamef,
  getNativeAddayPetNamelKey,
  NATIVE_ADDAY_PET_NAME_PARTS,
} from '../src/native-person-names.mjs';

test('native adday pet namel resolves the exact type-keyed localization keys', () => {
  assert.equal(getNativeAddayPetNamelKey(3), 'pet13');
  assert.equal(getNativeAddayPetNamelKey(4), 'pet14');
  assert.throws(() => getNativeAddayPetNamelKey(2), RangeError);
  assert.throws(() => getNativeAddayPetNamelKey('3'), TypeError);
});

test('native adday pet namef uses soulname and makes two independent bounded draws', () => {
  const calls = [];
  const indexes = [1, 1];
  const namef = generateNativeAddayPetNamef((minimum, maximum) => {
    calls.push([minimum, maximum]);
    return indexes[calls.length - 1];
  });

  assert.equal(NATIVE_ADDAY_PET_NAME_PARTS.length, 93);
  assert.equal(namef, '風風', 'the two draws are independent and may select the same entry');
  assert.deepEqual(calls, [[0, 93], [0, 93]]);
});

test('native adday pet namef rejects an out-of-range Random.Range result', () => {
  assert.throws(() => generateNativeAddayPetNamef((_minimum, maximum) => maximum), RangeError);
});
