import test from 'node:test';
import assert from 'node:assert/strict';
import {
  createNativeUnityRandom,
  createNativeUnityRandomFromEntropyBytes,
  createNativeUnityRandomFromSystemEntropy,
  getNativeUnityRandom,
  nativeUnityRandom,
  NATIVE_UNITY_RANDOM_FLOAT_SCALE,
  setNativeUnityRandomSource,
} from '../src/native-unity-rng.mjs';

const INITIAL_STATE = [0x12345678, 0x9abcdef0, 0x13579bdf, 0x2468ace0];
const floatBits = (value) => {
  const view = new DataView(new ArrayBuffer(4));
  view.setFloat32(0, value, true);
  return view.getUint32(0, true);
};

test('native Unity RNG applies the four-word xorshift128 transition', () => {
  const rng = createNativeUnityRandom(INITIAL_STATE);

  assert.equal(rng.nextUint32(), 0x945fb983);
  assert.deepEqual(rng.getState(), [0x9abcdef0, 0x13579bdf, 0x2468ace0, 0x945fb983]);
  assert.equal(rng.nextUint32(), 0xe868bea6);
  assert.deepEqual(rng.getState(), [0x13579bdf, 0x2468ace0, 0x945fb983, 0xe868bea6]);
});

test('native value and float Range preserve the inclusive 23-bit endpoints', () => {
  assert.equal(NATIVE_UNITY_RANDOM_FLOAT_SCALE, Math.fround(1 / 0x7fffff));
  assert.equal(createNativeUnityRandom([0, 0, 0, 0])(), 0);
  assert.equal(createNativeUnityRandom([0, 0, 0, 0x7ffff0])(), 1);

  const maxEndpoint = createNativeUnityRandom([0, 0, 0, 0]);
  assert.equal(maxEndpoint.rangeFloat(-3.5, 7.25), 7.25);

  const minEndpoint = createNativeUnityRandom([0, 0, 0, 0x7ffff0]);
  assert.equal(minEndpoint.rangeFloat(-3.5, 7.25), -3.5);
});

test('native float Range rounds every ARM64 single-precision arithmetic step', () => {
  assert.equal(floatBits(createNativeUnityRandom(INITIAL_STATE)()), 0x3f3f7307);
  assert.equal(floatBits(createNativeUnityRandom(INITIAL_STATE).rangeFloat(-3.5, 7.25)), 0xbf4a148a,
    'one final rounding would produce 0xbf4a148b instead');
  assert.equal(floatBits(createNativeUnityRandom(INITIAL_STATE).rangeFloat(1e20, -1e20)), 0x602bfad0,
    'the native multiply/subtract/multiply/add sequence differs from a fused expression');
});

test('integer Range uses the full uint32 draw and an exclusive upper bound', () => {
  const rng = createNativeUnityRandom(INITIAL_STATE);

  assert.equal(rng.rangeInt(10, 37), 20);
  assert.deepEqual(rng.getState(), [0x9abcdef0, 0x13579bdf, 0x2468ace0, 0x945fb983]);
});

test('equal integer bounds return without advancing the shared state', () => {
  const rng = createNativeUnityRandom(INITIAL_STATE);
  const control = createNativeUnityRandom(INITIAL_STATE);

  assert.equal(rng.rangeInt(7, 7), 7);
  assert.deepEqual(rng.getState(), INITIAL_STATE);
  assert.equal(rng.nextUint32(), control.nextUint32());
});

test('integer Range subtracts the modulo over min minus max for reversed bounds', () => {
  const rng = createNativeUnityRandom(INITIAL_STATE);

  assert.equal(rng.rangeInt(37, 10), 27);
  assert.deepEqual(rng.getState(), [0x9abcdef0, 0x13579bdf, 0x2468ace0, 0x945fb983]);
});

test('integer Range keeps uint32 widths across signed Int32 boundaries', () => {
  const vectors = [
    [-37, -10, -27],
    [-10, -37, -20],
    [-0x80000000, 0x7fffffff, 341817731],
    [0x7fffffff, -0x80000000, -341817732],
    [-1, 0x7fffffff, 341817730],
    [0x7fffffff, -1, 1805665916],
  ];
  for (const [min, max, expected] of vectors) {
    const rng = createNativeUnityRandom(INITIAL_STATE);
    assert.equal(rng.rangeInt(min, max), expected, `Range(${min}, ${max})`);
    assert.equal(rng.getState()[3], 0x945fb983, 'each unequal-bound call consumes one raw uint32');
  }
});

test('integer Range excludes the second bound and wraps exactly at the modulo width', () => {
  assert.equal(createNativeUnityRandom([0, 0, 0, 26]).rangeInt(10, 37), 36);
  assert.equal(createNativeUnityRandom([0, 0, 0, 26]).rangeInt(37, 10), 11);
  assert.equal(createNativeUnityRandom([0, 0, 0, 27]).rangeInt(10, 37), 10);
  assert.equal(createNativeUnityRandom([0, 0, 0, 27]).rangeInt(37, 10), 37);
});

test('startup entropy bytes become four little-endian native state words', () => {
  const entropy = Uint8Array.from([
    0x04, 0x03, 0x02, 0x01,
    0x08, 0x07, 0x06, 0x05,
    0x0c, 0x0b, 0x0a, 0x09,
    0x10, 0x0f, 0x0e, 0x0d,
  ]);
  const rng = createNativeUnityRandomFromEntropyBytes(entropy);

  assert.deepEqual(rng.getState(), [0x01020304, 0x05060708, 0x090a0b0c, 0x0d0e0f10]);
  assert.throws(() => createNativeUnityRandomFromEntropyBytes(new Uint8Array(15)), /exactly 16 bytes/);
  assert.throws(() => createNativeUnityRandomFromEntropyBytes(new Uint8Array(17)), /exactly 16 bytes/);
});

test('entropy decoding respects a subarray offset and owns an independent state copy', () => {
  const storage = Uint8Array.from({ length: 24 }, (_, index) => index);
  const rng = createNativeUnityRandomFromEntropyBytes(storage.subarray(4, 20));
  const expected = [0x07060504, 0x0b0a0908, 0x0f0e0d0c, 0x13121110];
  assert.deepEqual(rng.getState(), expected);
  storage.fill(0);
  const snapshot = rng.getState();
  snapshot.fill(0);
  assert.deepEqual(rng.getState(), expected, 'neither source bytes nor returned snapshots alias the state');
});

test('system entropy constructor requests exactly 16 bytes from the host source', () => {
  let requestedLength = 0;
  const rng = createNativeUnityRandomFromSystemEntropy({
    getRandomValues(bytes) {
      requestedLength = bytes.byteLength;
      bytes.set(Uint8Array.from({ length: 16 }, (_, index) => index));
      return bytes;
    },
  });

  assert.equal(requestedLength, 16);
  assert.deepEqual(rng.getState(), [0x03020100, 0x07060504, 0x0b0a0908, 0x0f0e0d0c]);
  assert.throws(() => createNativeUnityRandomFromSystemEntropy({}), /getRandomValues source/);
});

test('the process provider shares one state across value, integer Range and state reads', () => {
  const source = createNativeUnityRandom(INITIAL_STATE);
  const expected = createNativeUnityRandom(INITIAL_STATE);
  const restore = setNativeUnityRandomSource(source);
  try {
    assert.equal(nativeUnityRandom.nextUint32(), expected.nextUint32());
    assert.equal(nativeUnityRandom.rangeInt(10, 37), expected.rangeInt(10, 37));
    assert.equal(nativeUnityRandom.rangeFloat(-3.5, 7.25), expected.rangeFloat(-3.5, 7.25));
    assert.equal(nativeUnityRandom(), expected());
    assert.deepEqual(nativeUnityRandom.getState(), expected.getState());
  } finally {
    restore();
  }
});

test('nested deterministic providers restore the cached process stream without advancing it', () => {
  const processSource = getNativeUnityRandom();
  const processState = processSource.getState();
  const first = createNativeUnityRandom(INITIAL_STATE);
  const second = createNativeUnityRandom([1, 2, 3, 4]);
  const restoreFirst = setNativeUnityRandomSource(first);
  try {
    assert.equal(getNativeUnityRandom(), first);
    const restoreSecond = setNativeUnityRandomSource(second);
    try {
      assert.equal(getNativeUnityRandom(), second);
      nativeUnityRandom();
    } finally {
      restoreSecond();
    }
    assert.equal(getNativeUnityRandom(), first);
    assert.deepEqual(first.getState(), INITIAL_STATE, 'drawing from the nested provider leaves the prior one untouched');
  } finally {
    restoreFirst();
  }
  assert.equal(getNativeUnityRandom(), processSource);
  assert.deepEqual(processSource.getState(), processState);
});

test('integer Range uses raw uint32 on injected providers and preserves native bounds', () => {
  let rawDraws = 0;
  const source = Object.assign(() => {
    throw new Error('integer Range must not consume Random.value');
  }, {
    nextUint32() {
      rawDraws += 1;
      return 0x945fb983;
    },
  });
  const restore = setNativeUnityRandomSource(source);
  try {
    assert.equal(nativeUnityRandom.rangeInt(10, 37), 20);
    assert.equal(nativeUnityRandom.rangeInt(37, 10), 27);
    assert.equal(nativeUnityRandom.rangeInt(7, 7), 7);
    assert.equal(rawDraws, 2, 'unequal bounds consume one raw draw; equal bounds consume none');
    assert.throws(() => nativeUnityRandom.rangeInt(0.5, 37), /signed int32/);
    assert.throws(() => nativeUnityRandom.rangeInt(0, 0x80000000), /signed int32/);
  } finally {
    restore();
  }
});

test('value-only injected providers fail closed for integer Range without consuming a float draw', () => {
  let valueDraws = 0;
  const restore = setNativeUnityRandomSource(() => {
    valueDraws += 1;
    return 0.5;
  });
  try {
    assert.equal(nativeUnityRandom.rangeInt(7, 7), 7,
      'equal bounds do not require or consume a random draw');
    assert.throws(() => nativeUnityRandom.rangeInt(10, 37), /raw uint32/);
    assert.equal(valueDraws, 0, 'an unsupported integer draw must not advance a value-only source');
    assert.equal(nativeUnityRandom.rangeFloat(-3.5, 7.25), Math.fround(
      Math.fround(Math.fround(-3.5 * Math.fround(0.5))
        + Math.fround(7.25 * Math.fround(1 - 0.5))),
    ));
    assert.equal(valueDraws, 1, 'float Range remains available on a value-only source');
  } finally {
    restore();
  }
});
