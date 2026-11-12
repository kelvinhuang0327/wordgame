// Reimplementation of the UnityEngine.Random core recovered from the
// hash-pinned UnityFramework. The recovered initializer reads 16 OS entropy
// bytes and copies them into four state words when invoked. Static evidence
// links its constructor into a callback list and shows a guarded dispatcher
// that can invoke it; actual startup invocation time remains unobserved.
// The prototype uses its own
// process-wide cryptographic seed; native seed bytes and full draw order are
// not observable from the current static evidence.
export const NATIVE_UNITY_RANDOM_FLOAT_SCALE = Math.fround(1 / 0x7fffff);
export const NATIVE_UNITY_RANDOM_VALUE_MASK = 0x7fffff;

function copyState(words) {
  if (!Array.isArray(words) && !ArrayBuffer.isView(words)) {
    throw new TypeError('Unity Random state must be an array-like value of four uint32 words');
  }
  if (words.length !== 4) {
    throw new RangeError('Unity Random state must contain exactly four uint32 words');
  }
  return Array.from(words, (word, index) => {
    if (!Number.isInteger(word) || word < 0 || word > 0xffffffff) {
      throw new RangeError(`Unity Random state word ${index} must be a uint32`);
    }
    return word >>> 0;
  });
}

function int32(value, name) {
  if (!Number.isInteger(value) || value < -0x80000000 || value > 0x7fffffff) {
    throw new RangeError(`${name} must be a signed int32`);
  }
  return value | 0;
}

/**
 * Create a callable UnityEngine.Random.value source from an explicit native
 * four-word state. The returned function also exposes nextUint32, rangeFloat,
 * rangeInt, getState, setState, and clone helpers for callers that need the
 * corresponding native APIs or deterministic state snapshots.
 */
export function createNativeUnityRandom(initialState) {
  let state = copyState(initialState);

  const nextUint32 = () => {
    const x = state[0];
    const w = state[3];
    let t = (x ^ (x << 11)) >>> 0;
    t = (t ^ (t >>> 8)) >>> 0;
    const next = (t ^ w ^ (w >>> 19)) >>> 0;
    state = [state[1], state[2], w, next];
    return next;
  };

  const randomValue = () => Math.fround(
    (nextUint32() & NATIVE_UNITY_RANDOM_VALUE_MASK) * NATIVE_UNITY_RANDOM_FLOAT_SCALE,
  );

  const rangeFloat = (minInclusive, maxInclusive) => {
    const min = Math.fround(minInclusive);
    const max = Math.fround(maxInclusive);
    const value = randomValue();
    const minTerm = Math.fround(min * value);
    const complement = Math.fround(1 - value);
    const maxTerm = Math.fround(max * complement);
    return Math.fround(minTerm + maxTerm);
  };

  const rangeInt = (minInclusive, maxExclusive) => {
    const min = int32(minInclusive, 'minInclusive');
    const max = int32(maxExclusive, 'maxExclusive');
    if (min === max) return min;

    // The reverse branch retains SUBS(min, max), while the forward branch
    // overwrites the width with SUB(max, min) before unsigned division.
    const width = (min < max ? max - min : min - max) >>> 0;
    const remainder = nextUint32() % width;
    if (min < max) return (min + remainder) | 0;
    return (min - remainder) | 0;
  };

  randomValue.nextUint32 = nextUint32;
  randomValue.rangeFloat = rangeFloat;
  randomValue.rangeInt = rangeInt;
  randomValue.getState = () => state.slice();
  randomValue.setState = (nextState) => {
    state = copyState(nextState);
    return randomValue.getState();
  };
  randomValue.clone = () => createNativeUnityRandom(state);
  return randomValue;
}

/** Decode the native startup state's four little-endian uint32 entropy words. */
export function createNativeUnityRandomFromEntropyBytes(entropyBytes) {
  if (!(entropyBytes instanceof Uint8Array) || entropyBytes.byteLength !== 16) {
    throw new RangeError('Unity Random startup entropy must be exactly 16 bytes');
  }
  const view = new DataView(entropyBytes.buffer, entropyBytes.byteOffset, entropyBytes.byteLength);
  const words = Array.from({ length: 4 }, (_, index) => view.getUint32(index * 4, true));
  return createNativeUnityRandom(words);
}

/** Create a Unity RNG seeded through the browser/host cryptographic API. */
export function createNativeUnityRandomFromSystemEntropy(cryptoProvider = globalThis.crypto) {
  if (typeof cryptoProvider?.getRandomValues !== 'function') {
    throw new Error('A cryptographic getRandomValues source is required for native Unity RNG seeding');
  }
  const entropy = new Uint8Array(16);
  cryptoProvider.getRandomValues(entropy);
  return createNativeUnityRandomFromEntropyBytes(entropy);
}

let processRandom = null;
let injectedRandom = null;

/** Lazily create one process-wide stream, matching Unity's global RNG scope. */
export function getNativeUnityRandom() {
  if (injectedRandom) return injectedRandom;
  processRandom ??= createNativeUnityRandomFromSystemEntropy();
  return processRandom;
}

/**
 * Install a deterministic/custom source and return a function that restores
 * the prior source. Integer Range consumers require the source to expose
 * rangeInt or nextUint32; a value-only provider cannot supply Unity's raw
 * modulo draw.
 */
export function setNativeUnityRandomSource(source) {
  if (source !== null && typeof source !== 'function') {
    throw new TypeError('Unity Random source must be callable or null');
  }
  const previous = injectedRandom;
  injectedRandom = source;
  return () => {
    injectedRandom = previous;
  };
}

function floatRangeFromValueSource(source, minInclusive, maxInclusive) {
  const min = Math.fround(minInclusive);
  const max = Math.fround(maxInclusive);
  const value = Math.fround(source());
  const minTerm = Math.fround(min * value);
  const complement = Math.fround(1 - value);
  const maxTerm = Math.fround(max * complement);
  return Math.fround(minTerm + maxTerm);
}

/** Callable default provider that also exposes the native Range overloads. */
export const nativeUnityRandom = Object.assign(
  () => getNativeUnityRandom()(),
  {
    nextUint32: () => {
      const source = getNativeUnityRandom();
      if (typeof source.nextUint32 !== 'function') {
        throw new Error('The injected Unity Random source does not expose nextUint32');
      }
      return source.nextUint32();
    },
    rangeFloat: (minInclusive, maxInclusive) => {
      const source = getNativeUnityRandom();
      return typeof source.rangeFloat === 'function'
        ? source.rangeFloat(minInclusive, maxInclusive)
        : floatRangeFromValueSource(source, minInclusive, maxInclusive);
    },
    rangeInt: (minInclusive, maxExclusive) => {
      const source = getNativeUnityRandom();
      const min = int32(minInclusive, 'minInclusive');
      const max = int32(maxExclusive, 'maxExclusive');
      if (min === max) return min;
      if (typeof source.rangeInt === 'function') return source.rangeInt(min, max);
      if (typeof source.nextUint32 !== 'function') {
        throw new Error('The injected Unity Random source must expose raw uint32 for integer Range');
      }

      // Unity's integer overload consumes the full xorshift word and applies
      // unsigned modulo. A value-only provider exposes only Random.value's
      // masked 23 bits, so scaling it would invent a different draw and state.
      const width = (min < max ? max - min : min - max) >>> 0;
      const raw = source.nextUint32();
      if (!Number.isInteger(raw) || raw < 0 || raw > 0xffffffff) {
        throw new RangeError('Injected Unity Random nextUint32 must return a uint32');
      }
      const remainder = raw % width;
      return (min < max ? min + remainder : min - remainder) | 0;
    },
    getState: () => {
      const source = getNativeUnityRandom();
      if (typeof source.getState !== 'function') {
        throw new Error('The injected Unity Random source does not expose state');
      }
      return source.getState();
    },
  },
);
