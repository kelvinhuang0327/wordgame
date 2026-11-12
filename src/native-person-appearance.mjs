/**
 * Native dns.randomface data for 建立门派 1.368 build 4.
 *
 * Values and write order are recovered from hash-pinned UnityFramework
 * disassembly. This helper returns the native 22-slot Int32 vector and uses
 * the shared reconstructed Unity RNG by default. The original startup seed
 * and callback timing remain unverified, as does face-rendering parity.
 */
import { nativeUnityRandom } from './native-unity-rng.mjs';

export const NATIVE_PERSON_FACE_TABLES = Object.freeze({
  c_bodyn: Object.freeze([9, 3]),
  c_bhairn: Object.freeze([20, 18]),
  c_fhairn: Object.freeze([21, 24]),
  c_brown: Object.freeze([9, 7]),
  c_clothn: Object.freeze([3, 9]),
  c_eyen: Object.freeze([20, 12]),
  c_moun: Object.freeze([20, 14]),
});

const NATIVE_PERSON_FACE_DRAW_ORDER = Object.freeze([
  Object.freeze({ table: 'c_bodyn', outputIndex: 2 }),
  Object.freeze({ table: 'c_bhairn', outputIndex: 7 }),
  Object.freeze({ table: 'c_fhairn', outputIndex: 8 }),
  Object.freeze({ table: 'c_clothn', outputIndex: 9 }),
  Object.freeze({ table: 'c_brown', outputIndex: 4 }),
  Object.freeze({ table: 'c_eyen', outputIndex: 5 }),
  Object.freeze({ table: 'c_moun', outputIndex: 6 }),
]);

const NATIVE_PERSON_FACE_FIXED_DRAWS = Object.freeze([
  Object.freeze({ min: 63, maxExclusive: 110, outputIndex: 12 }),
  Object.freeze({ min: 34, maxExclusive: 130, outputIndex: 11 }),
  Object.freeze({ min: 20, maxExclusive: 160, outputIndex: 18 }),
  Object.freeze({ min: 20, maxExclusive: 120, outputIndex: 17 }),
  Object.freeze({ min: 0, maxExclusive: 360, outputIndex: 16 }),
  Object.freeze({ min: 20, maxExclusive: 160, outputIndex: 21 }),
  Object.freeze({ min: 20, maxExclusive: 120, outputIndex: 20 }),
  Object.freeze({ min: 0, maxExclusive: 360, outputIndex: 19 }),
  Object.freeze({ min: 20, maxExclusive: 160, outputIndex: 15 }),
  Object.freeze({ min: 20, maxExclusive: 120, outputIndex: 14 }),
  Object.freeze({ min: 0, maxExclusive: 360, outputIndex: 13 }),
]);

function localRangeInt(minInclusive, maxExclusive) {
  return nativeUnityRandom.rangeInt(minInclusive, maxExclusive);
}

function boundedDraw(rangeInt, minInclusive, maxExclusive) {
  const value = rangeInt(minInclusive, maxExclusive);
  if (!Number.isInteger(value) || value < minInclusive || value >= maxExclusive) {
    throw new RangeError(`rangeInt returned ${value} outside [${minInclusive}, ${maxExclusive})`);
  }
  return value;
}

function isValidNativeRandomValue(sample) {
  return typeof sample === 'number' && Number.isFinite(sample) && sample >= 0 && sample <= 1;
}

/**
 * Reproduce dns.randomface(type, pid)'s returned 22-element Int32 array.
 * The native type selects one of the two c_* table entries at index type - 3.
 */
export function generateNativePersonAppearance(type, pid, rangeInt = localRangeInt) {
  if (!Number.isInteger(type)) throw new TypeError('type must be an integer');
  if (!Number.isInteger(pid)) throw new TypeError('pid must be an integer');
  if (typeof rangeInt !== 'function') throw new TypeError('rangeInt must be a function');

  const typeIndex = type - 3;
  if (typeIndex < 0 || typeIndex >= 2) throw new RangeError(`unsupported native person type ${type}`);

  const values = Array(22).fill(0);
  values[0] = pid;
  values[1] = type;

  for (const { table, outputIndex } of NATIVE_PERSON_FACE_DRAW_ORDER) {
    const inclusiveMaximum = NATIVE_PERSON_FACE_TABLES[table][typeIndex];
    values[outputIndex] = boundedDraw(rangeInt, 0, inclusiveMaximum + 1);
  }
  for (const { min, maxExclusive, outputIndex } of NATIVE_PERSON_FACE_FIXED_DRAWS) {
    values[outputIndex] = boundedDraw(rangeInt, min, maxExclusive);
  }
  return values;
}

/**
 * Reproduce root.beanface(type, face1, face2)'s valid 22-slot path.
 * The source selects the first parent as the base only when its face type
 * matches `type`, overlays slots 10–21 from the other parent, chooses slot 3
 * from either parent, then draws the two hair selectors. The adday caller
 * writes the child's ID into slot 0 after this method returns. Unity's global
 * random stream remains caller-owned.
 */
export function generateNativeBeanFace(
  type,
  face1,
  face2,
  randomValue = nativeUnityRandom,
  rangeFloat = (min, max) => nativeUnityRandom.rangeFloat(min, max),
) {
  if (!Number.isInteger(type)) throw new TypeError('type must be an integer');
  if (typeof randomValue !== 'function') throw new TypeError('randomValue must be a function');
  if (typeof rangeFloat !== 'function') throw new TypeError('rangeFloat must be a function');

  const typeIndex = type - 3;
  if (typeIndex < 0 || typeIndex >= 2) throw new RangeError(`unsupported native person type ${type}`);
  const validFace = (face) => Array.isArray(face) && face.length === 22
    && face.every((value) => Number.isInteger(value) && value >= -0x80000000 && value <= 0x7fffffff);
  if (!validFace(face1) || !validFace(face2)) return null;

  const baseFace = face1[1] === type ? face1 : face2;
  const overlayFace = face1[1] === type ? face2 : face1;
  const values = [...baseFace];
  for (let index = 10; index < 22; index += 1) values[index] = overlayFace[index];

  let parentSelectorSample;
  try {
    parentSelectorSample = randomValue();
  } catch {
    return null;
  }
  if (!isValidNativeRandomValue(parentSelectorSample)) return null;
  values[3] = Math.fround(parentSelectorSample) < 0.5 ? face1[3] : face2[3];

  const hairRange = (table) => Math.fround(Math.fround(table[typeIndex]) + Math.fround(-0.01));
  const drawHairSelector = (maximum) => {
    let sample;
    try {
      sample = rangeFloat(0, maximum);
    } catch {
      return null;
    }
    if (typeof sample !== 'number' || !Number.isFinite(sample) || sample < 0 || sample > maximum) {
      return null;
    }
    return Math.trunc(Math.fround(sample));
  };
  const backHair = drawHairSelector(hairRange(NATIVE_PERSON_FACE_TABLES.c_bhairn));
  if (backHair === null) return null;
  const frontHair = drawHairSelector(hairRange(NATIVE_PERSON_FACE_TABLES.c_fhairn));
  if (frontHair === null) return null;
  values[7] = backHair;
  values[8] = frontHair;
  return values;
}

/**
 * Apply root.beauty's deterministic face-vector corrections in place.
 * root.creatperson calls this after dns.randomface and stores the same vector
 * in the native face map. Input is the supported 22-slot, type-3/type-4
 * randomface vector; no random draws are consumed here.
 */
export function beautifyNativePersonAppearance(appearance) {
  if (!Array.isArray(appearance) || appearance.length !== 22
      || !appearance.every(Number.isInteger)) {
    throw new TypeError('appearance must be a 22-entry integer vector');
  }
  const type = appearance[1];
  if (type !== 3 && type !== 4) throw new RangeError(`unsupported native person type ${type}`);

  const selectorHasMask = (selector, mask) => ((1 << selector) & mask) !== 0;
  if (type === 4) {
    appearance[2] = 3;
    const eye = appearance[5] >>> 0;
    if (eye <= 12 && selectorHasMask(eye, 0x1C02)) appearance[5] = 8;
    if ((appearance[6] >>> 0) <= 1) appearance[6] = 10;
    return appearance;
  }

  appearance[2] = 8;
  const eye = appearance[5] >>> 0;
  if (eye <= 13 && selectorHasMask(eye, 0x3422)) appearance[5] = 2;
  const mouth = appearance[6] >>> 0;
  if (mouth <= 12 && selectorHasMask(mouth, 0x1F03)) appearance[6] = 4;
  const brow = appearance[4] >>> 0;
  if (brow <= 6 && selectorHasMask(brow, 0x64)) appearance[4] = 0;
  return appearance;
}

/**
 * Reproduce the observed face-vector slice of person.adday's pet creator.
 * It uses the raw randomface table/fixed-range draw sequence, applies the
 * pinned pet overrides and caller-supplied slot-3 result, then calls
 * root.beauty. person.adday chooses slot 3 as 2 or 3 alongside the 20/22 or
 * 21/23 tag branch; this helper does not consume that branch's coin roll or
 * model the creator's surrounding Unity RNG/control-flow route.
 */
export function generateNativeAddayPetAppearance(type, pid, faceTagValue, rangeInt = localRangeInt) {
  const appearance = generateNativePersonAppearance(type, pid, rangeInt);
  return finalizeNativeAddayPetAppearance(appearance, faceTagValue);
}

/** Apply the native adday pet overrides after the coin branch selects slot 3. */
export function finalizeNativeAddayPetAppearance(appearance, faceTagValue) {
  if (!Array.isArray(appearance) || appearance.length !== 22) {
    throw new TypeError('native pet appearance must be a 22-slot vector');
  }
  if (faceTagValue !== 2 && faceTagValue !== 3) {
    throw new RangeError(`unsupported native pet face tag value ${faceTagValue}`);
  }
  const finalized = [...appearance];
  // Hash-pinned writes in person.adday before root.beauty and savenewface.
  finalized[3] = faceTagValue;
  finalized[10] = 0;
  finalized[11] = 80;
  finalized[12] = 110;
  finalized[16] = 15;
  finalized[17] = 200;
  finalized[18] = 133;
  return beautifyNativePersonAppearance(finalized);
}

const NATIVE_EQUIPMENT_SOUL_FACE_TABLE_DRAWS = Object.freeze([
  Object.freeze({ table: 'c_bodyn', outputIndex: 2 }),
  Object.freeze({ table: 'c_bhairn', outputIndex: 7 }),
  Object.freeze({ table: 'c_fhairn', outputIndex: 8 }),
  Object.freeze({ table: 'c_brown', outputIndex: 4 }),
  Object.freeze({ table: 'c_eyen', outputIndex: 5 }),
  Object.freeze({ table: 'c_moun', outputIndex: 6 }),
]);

/**
 * Reproduce dns.randomsoulface(type)'s saved 22-slot payload after person.addday
 * writes the equipped item's ID into slot 0. Its six table draws and fixed
 * values differ from dns.randomface; this payload is queued by type 3 or 4.
 */
export function generateNativeEquipmentSoulFace(type, equipmentId, rangeInt = localRangeInt) {
  if (!Number.isInteger(type)) throw new TypeError('type must be an integer');
  if (!Number.isInteger(equipmentId)) throw new TypeError('equipmentId must be an integer');
  if (typeof rangeInt !== 'function') throw new TypeError('rangeInt must be a function');

  const typeIndex = type - 3;
  if (typeIndex < 0 || typeIndex >= 2) throw new RangeError(`unsupported native soul-face type ${type}`);

  const values = Array(22).fill(0);
  values[0] = equipmentId;
  values[1] = type;
  values[3] = 1;
  values[9] = -1;
  // The native STR D0 writes this exact two-Int32 payload from its literal pool.
  values[10] = 0x52800028;
  values[11] = 0x3937a6c8;
  values[12] = 140;
  values[18] = 190;

  for (const { table, outputIndex } of NATIVE_EQUIPMENT_SOUL_FACE_TABLE_DRAWS) {
    const inclusiveMaximum = NATIVE_PERSON_FACE_TABLES[table][typeIndex];
    values[outputIndex] = boundedDraw(rangeInt, 0, inclusiveMaximum + 1);
  }
  return values;
}
