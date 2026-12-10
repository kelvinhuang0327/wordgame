export const NATIVE_INT64_MIN = -(1n << 63n);
export const NATIVE_INT64_MAX = (1n << 63n) - 1n;
const MAX_SAFE_BIGINT = BigInt(Number.MAX_SAFE_INTEGER);
const MIN_SAFE_BIGINT = BigInt(Number.MIN_SAFE_INTEGER);

export function nativeInt64BigInt(value) {
  if (typeof value === 'bigint') {
    return value >= NATIVE_INT64_MIN && value <= NATIVE_INT64_MAX ? value : null;
  }
  if (Number.isSafeInteger(value)) return BigInt(value);
  return null;
}

export function isNativeInt64(value) {
  return nativeInt64BigInt(value) !== null;
}

export function nativeInt64Value(value) {
  if (value < NATIVE_INT64_MIN || value > NATIVE_INT64_MAX) {
    throw new RangeError('Value is outside the signed native Int64 range.');
  }
  return value >= MIN_SAFE_BIGINT && value <= MAX_SAFE_BIGINT ? Number(value) : value;
}

export function nativeInt64Calendar(value) {
  const time = nativeInt64BigInt(value);
  if (time === null || time < 0n) return null;
  const xunOfYear = time % 36n;
  return {
    time: nativeInt64Value(time),
    year: nativeInt64Value(time / 36n + 1n),
    month: Number(xunOfYear / 3n) + 1,
    xun: Number(xunOfYear % 3n) + 1,
  };
}

export function nativeInt32Projection(value) {
  const exact = nativeInt64BigInt(value);
  return exact === null ? null : Number(BigInt.asIntN(32, exact));
}

function scanJsonNumberTokens(jsonText, marker) {
  let output = '';
  let inString = false;
  let escaped = false;
  let replacementIndex = 0;
  const replacements = new Map();

  for (let index = 0; index < jsonText.length;) {
    const character = jsonText[index];
    if (inString) {
      output += character;
      if (escaped) escaped = false;
      else if (character === '\\') escaped = true;
      else if (character === '"') inString = false;
      index += 1;
      continue;
    }
    if (character === '"') {
      inString = true;
      output += character;
      index += 1;
      continue;
    }
    if (character === '-' || (character >= '0' && character <= '9')) {
      let end = index + 1;
      while (end < jsonText.length && /[0-9eE+.-]/.test(jsonText[end])) end += 1;
      const token = jsonText.slice(index, end);
      if (/^-?(?:0|[1-9]\d*)$/.test(token)) {
        const integer = BigInt(token);
        if (integer < NATIVE_INT64_MIN || integer > NATIVE_INT64_MAX) {
          throw new RangeError('JSON integer is outside the signed native Int64 range.');
        }
        if (integer > MAX_SAFE_BIGINT || integer < MIN_SAFE_BIGINT) {
          const placeholder = `${marker}${replacementIndex++}`;
          replacements.set(placeholder, integer);
          output += JSON.stringify(placeholder);
        } else {
          output += token;
        }
      } else {
        output += token;
      }
      index = end;
      continue;
    }
    output += character;
    index += 1;
  }
  return { jsonText: output, replacements };
}

function visitJsonValue(value, visit) {
  if (Array.isArray(value)) {
    for (let index = 0; index < value.length; index += 1) {
      value[index] = visitJsonValue(value[index], visit);
    }
  } else if (value && typeof value === 'object') {
    for (const key of Object.keys(value)) value[key] = visitJsonValue(value[key], visit);
  }
  return visit(value);
}

export function parseLosslessJson(jsonText) {
  if (typeof jsonText !== 'string') throw new TypeError('JSON input must be a string.');
  let marker = '__wordgame_native_int64_0__';
  while (jsonText.includes(marker)) marker += '_';
  const { jsonText: transformed, replacements } = scanJsonNumberTokens(jsonText, marker);
  const parsed = JSON.parse(transformed);
  if (replacements.size === 0) return parsed;
  return visitJsonValue(parsed, (value) => (
    typeof value === 'string' && replacements.has(value) ? replacements.get(value) : value
  ));
}

function containsStringOrKey(value, needle, seen = new Set()) {
  if (typeof value === 'string') return value.includes(needle);
  if (!value || typeof value !== 'object') return false;
  if (seen.has(value)) return false;
  seen.add(value);
  const hasMatch = Object.entries(value).some(([key, item]) => (
    key.includes(needle) || containsStringOrKey(item, needle, seen)
  ));
  seen.delete(value);
  return hasMatch;
}

export function stringifyLosslessJson(value, space) {
  let marker = '__wordgame_native_int64_0__';
  while (containsStringOrKey(value, marker)) marker += '_';
  const replacements = new Map();
  let nextIndex = 0;
  const transformed = JSON.stringify(value, (_key, item) => {
    if (typeof item !== 'bigint') return item;
    if (item < NATIVE_INT64_MIN || item > NATIVE_INT64_MAX) {
      throw new RangeError('BigInt is outside the signed native Int64 range.');
    }
    const placeholder = `${marker}${nextIndex++}`;
    replacements.set(placeholder, item.toString());
    return placeholder;
  }, space);
  if (typeof transformed !== 'string' || replacements.size === 0) return transformed;
  let output = transformed;
  for (const [placeholder, integer] of replacements) {
    output = output.replace(JSON.stringify(placeholder), integer);
  }
  return output;
}
