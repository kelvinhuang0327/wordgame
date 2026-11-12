// book.initname, root.rebookname and root.renum, recovered from the shipped
// 1.368 ARM64 image, IL2CPP literals and Traditional Chinese resource table.
// See research/evidence/native-book-generation-analysis.json.
export const NATIVE_BOOK_ROOT_TERMS = Object.freeze(['金', '水', '木', '火', '土', '冰', '風', '雷']);
export const NATIVE_BOOK_EFFECT_TERMS = Object.freeze([
  '訣', '心法', '功', '術', '聚木陣', '聚金陣', '丹鼎篇', '法器篇', '', '', '神行篇',
]);
const NUMBER_TERMS = Object.freeze({
  1: '壹', 2: '貳', 3: '參', 4: '肆', 5: '伍', 6: '陸', 7: '柒', 8: '捌', 9: '玖',
  10: '拾', 100: '佰', 1000: '仟',
});

export function getNativeBookBaseName(cond, effect) {
  if (!Array.isArray(cond?.c1) || cond.c1.length !== 8 || !cond.c1.every(Number.isInteger)
    || !Array.isArray(effect) || effect.length !== 11 || !effect.every(Number.isFinite)) return null;
  const roots = cond.c1.map((value, index) => value === 2 ? NATIVE_BOOK_ROOT_TERMS[index] : '').join('');
  // The positive-effect branch falls through to RET after one lookup; it does
  // not resume the scan. A missing book8/book9 key resolves to the empty string.
  return roots + (NATIVE_BOOK_EFFECT_TERMS[effect.findIndex((value) => value > 0)] ?? '');
}

export function formatNativeBookNumber(value) {
  if (!Number.isInteger(value) || value < -0x80000000 || value > 0x7fffffff) return null;
  let remaining = value;
  let result = '';
  // Preserve root.renum's direct lookups, including omitted zeroes and the
  // leading 壹 in 壹拾. This is not a general Chinese numeral formatter.
  for (const place of [1000, 100, 10]) {
    if (remaining < place) continue;
    const digit = Math.trunc(remaining / place);
    result += (NUMBER_TERMS[digit] ?? '') + NUMBER_TERMS[place];
    remaining -= digit * place;
  }
  if (remaining >= 1) result += NUMBER_TERMS[remaining] ?? '';
  return result;
}

export function getUniqueNativeBookName(baseName, existingNames = []) {
  if (typeof baseName !== 'string') return null;
  const occupied = existingNames instanceof Set ? existingNames : new Set(existingNames);
  for (let volume = 1; volume <= 0x7fffffff; volume += 1) {
    const candidate = `${baseName}卷${formatNativeBookNumber(volume)}`;
    if (!occupied.has(candidate)) return candidate;
  }
  return null;
}
