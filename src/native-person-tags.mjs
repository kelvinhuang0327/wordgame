/**
 * root.creatperson's constructor-backed random tag candidates.
 * Probabilities are exact float32 values recovered from IL2CPP FieldRVA.
 */
import { nativeUnityRandom } from './native-unity-rng.mjs';

export const NATIVE_PERSON_TAG_CHANCES = Object.freeze([
  0.05000000074505806, 0.05000000074505806, 0.05000000074505806,
  0.05000000074505806, 0.0010000000474974513,
  0.004999999888241291, 0.004999999888241291, 0.004999999888241291,
  0.004999999888241291, 0.05000000074505806, 0.05000000074505806,
  0.05000000074505806, 0.0010000000474974513, 0.05000000074505806,
  0.05000000074505806,
]);

export const NATIVE_PERSON_TAG_IDS = Object.freeze([
  0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 19,
]);

/**
 * Reproduce the random-tag slice in root.creatperson.
 * Each candidate consumes one float draw, including duplicates; the loop
 * stops after the current candidate once the native tag list has over two
 * entries. Afterward, native List<T>.Remove calls remove one 9 if tag 0 exists
 * and one 19 if tag 10 exists; missing counterparts are left untouched.
 */
export function generateNativePersonTags(existingTags = [], randomValue = nativeUnityRandom) {
  if (!Array.isArray(existingTags) || existingTags.some((tag) => !Number.isInteger(tag))) {
    throw new TypeError('existingTags must be an array of integers');
  }
  if (typeof randomValue !== 'function') throw new TypeError('randomValue must be a function');

  const tags = [...existingTags];
  for (let index = 0; index < NATIVE_PERSON_TAG_IDS.length; index += 1) {
    const sample = randomValue();
    if (typeof sample !== 'number' || !Number.isFinite(sample) || sample < 0 || sample > 1) {
      throw new RangeError(`randomValue returned ${sample} outside [0, 1]`);
    }
    const roll = Math.fround(sample);
    const tagId = NATIVE_PERSON_TAG_IDS[index];
    if (roll <= NATIVE_PERSON_TAG_CHANCES[index] && !tags.includes(tagId)) tags.push(tagId);
    if (tags.length > 2) break;
  }

  if (tags.includes(0)) {
    const tag9Index = tags.indexOf(9);
    if (tag9Index >= 0) tags.splice(tag9Index, 1);
  }
  if (tags.includes(10)) {
    const tag19Index = tags.indexOf(19);
    if (tag19Index >= 0) tags.splice(tag19Index, 1);
  }
  return tags;
}
