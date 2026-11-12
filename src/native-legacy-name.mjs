/**
 * Localized terms used by legacy.initname in the shipped Traditional Chinese
 * resource table. The native getter lazily builds a name when _name is empty:
 * c1 entries append lg{index}, c4 entries append equip4{index}, then the
 * suffix is legacyname0 when any c4 entry is active and legacyname otherwise.
 * The native dictionary indexer throws for a missing key, so an unavailable
 * localized term is reported as unknown instead of silently omitted.
 */
export const NATIVE_LEGACY_NAME_TEXT = Object.freeze({
  legacyname: '神通',
  legacyname0: '法',
  lg0: '金',
  lg1: '水',
  lg2: '木',
  lg3: '火',
  lg4: '土',
  lg5: '冰',
  lg6: '風',
  lg7: '雷',
  equip0: '髮冠',
  equip1: '衣甲',
  equip2: '鞋履',
  equip3: '佩飾',
  equip4: '武器',
  equip40: '劍',
  equip41: '刀',
  equip42: '槍',
  equip43: '錘',
  equip44: '絲帶',
  equip45: '拂塵',
});

const validInt32Vector = (value, length) => Array.isArray(value)
  && value.length === length
  && value.every((item) => Number.isInteger(item) && item >= -0x80000000 && item <= 0x7fffffff);

/**
 * Resolve the lazy native legacy name when its condition vectors are known.
 * A nonempty saved name wins exactly as legacy.get_name does; empty or absent
 * names are the native lazy-generation sentinel.
 */
export function resolveNativeLegacyName(record, text = NATIVE_LEGACY_NAME_TEXT) {
  if (record === null || typeof record !== 'object' || Array.isArray(record)) {
    return { status: 'unknown-native-legacy-name', name: null, reason: 'legacy-record' };
  }

  const savedName = typeof record.name === 'string'
    ? record.name
    : typeof record._name === 'string' ? record._name : '';
  if (savedName !== '') return { status: 'saved-native-legacy-name', name: savedName, keys: [] };

  const conditions = record.cond;
  if (conditions === null || typeof conditions !== 'object'
    || !validInt32Vector(conditions.c1, 8) || !validInt32Vector(conditions.c4, 6)) {
    return { status: 'unknown-native-legacy-name', name: null, reason: 'condition-vectors' };
  }
  if (text === null || typeof text !== 'object' || Array.isArray(text)) {
    return { status: 'unknown-native-legacy-name', name: null, reason: 'localized-text' };
  }

  const fragments = [];
  const keys = [];
  const appendLookup = (key) => {
    keys.push(key);
    if (typeof text[key] !== 'string') return false;
    fragments.push(text[key]);
    return true;
  };

  conditions.c1.forEach((value, index) => {
    if (value === 2) appendLookup(`lg${index}`);
  });
  conditions.c4.forEach((value, index) => {
    if (value === 2) appendLookup(`equip4${index}`);
  });
  const suffixKey = conditions.c4.some((value) => value === 2) ? 'legacyname0' : 'legacyname';
  if (keys.some((key) => typeof text[key] !== 'string')) {
    return { status: 'unknown-native-legacy-name', name: null, reason: 'localized-key', keys };
  }
  appendLookup(suffixKey);
  if (typeof text[suffixKey] !== 'string') {
    return { status: 'unknown-native-legacy-name', name: null, reason: 'localized-key', keys };
  }

  return {
    status: 'generated-native-legacy-name',
    name: fragments.join(''),
    keys,
  };
}
