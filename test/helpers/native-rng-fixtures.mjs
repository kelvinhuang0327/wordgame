/**
 * Test-only adapter for deterministic fixtures authored as Random.value
 * sequences. Production code must supply native `rangeInt` or raw `nextUint32`
 * for Unity integer Range calls; this helper makes legacy value fixtures
 * explicit without weakening that production boundary.
 */
export function withExplicitTestIntegerRange(rng) {
  if (typeof rng !== 'function' || typeof rng.rangeInt === 'function'
    || typeof rng.nextUint32 === 'function') return rng;

  rng.rangeInt = (minInclusive, maxExclusive) => {
    if (!Number.isInteger(minInclusive) || minInclusive < -0x80000000 || minInclusive > 0x7fffffff
      || !Number.isInteger(maxExclusive) || maxExclusive < -0x80000000 || maxExclusive > 0x7fffffff) {
      throw new RangeError('test integer Range bounds must be signed int32 values');
    }
    if (minInclusive === maxExclusive) return minInclusive;

    const sample = rng();
    if (typeof sample !== 'number' || !Number.isFinite(sample) || sample < 0 || sample > 1) {
      throw new RangeError('test integer Range sample must be a finite Random.value');
    }
    const width = minInclusive < maxExclusive
      ? maxExclusive - minInclusive
      : minInclusive - maxExclusive;
    const offset = Math.floor(Math.min(sample, 1 - Number.EPSILON) * width);
    return minInclusive < maxExclusive
      ? minInclusive + offset
      : minInclusive - offset;
  };
  return rng;
}
