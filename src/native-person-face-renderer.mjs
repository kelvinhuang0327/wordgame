import { NATIVE_PERSON_FACE_TABLES } from './native-person-appearance.mjs';
import { nativePersonColorIndexFromAppearance } from './native-person-palette.mjs';

/**
 * Build the visible sprite layers described by faceCamera.creatface for a
 * native dns.randomface 22-slot vector.
 *
 * The sprite family and part selectors are statically recovered from the
 * local 1.368 ARM64 build. Material H/S/V inputs and the algebraic color
 * transform are recovered from the bundled Metal shader and its call sites.
 */

const SPRITE_PARTS = Object.freeze([
  Object.freeze({ key: 'body', name: 'body', slot: 2, material: 'body' }),
  Object.freeze({ key: 'back-hair', name: 'bhair', slot: 7, material: 'hair' }),
  Object.freeze({ key: 'ear', name: 'ear', slot: null, material: 'body' }),
  Object.freeze({ key: 'ear-back', name: 'ear', slot: null, material: 'body' }),
  Object.freeze({ key: 'cloth', name: 'cloth', slot: 9, material: 'cloth' }),
  Object.freeze({ key: 'brow', name: 'brow', slot: 4, material: null }),
  Object.freeze({ key: 'eye', name: 'eye', slot: 5, material: null }),
  Object.freeze({ key: 'eye-detail', name: 'eyeb', slot: 5, material: 'eye' }),
  Object.freeze({ key: 'mouth', name: 'mou', slot: 6, material: 'body' }),
  Object.freeze({ key: 'front-hair', name: 'fhair', slot: 8, material: 'hair' }),
]);

const COLOR_MATERIAL_SLOTS = Object.freeze({
  body: Object.freeze({ hue: 10, saturation: 11, value: 12 }),
  eye: Object.freeze({ hue: 13, saturation: 14, value: 15 }),
  hair: Object.freeze({ hue: 16, saturation: 17, value: 18 }),
  cloth: Object.freeze({ hue: 19, saturation: 20, value: 21 }),
});

const FACE_SELECTOR_TABLES = Object.freeze([
  Object.freeze({ slot: 2, name: 'c_bodyn' }),
  Object.freeze({ slot: 4, name: 'c_brown' }),
  Object.freeze({ slot: 5, name: 'c_eyen' }),
  Object.freeze({ slot: 6, name: 'c_moun' }),
  Object.freeze({ slot: 7, name: 'c_bhairn' }),
  Object.freeze({ slot: 8, name: 'c_fhairn' }),
  Object.freeze({ slot: 9, name: 'c_clothn' }),
]);

const RGBMA_CONSTANTS = Object.freeze({
  degreesToRadians: 0.0174532942,
  redLuma: 0.298999995,
  greenLuma: 0.587000012,
  blueLuma: 0.114,
  cosRed: 0.700999975,
  cosGreen: 0.412999988,
  cosBlueRed: 0.300000012,
  cosBlueGreen: 0.588,
  cosBlue: 0.885999978,
  sinRed: 0.167999998,
  sinGreen: 0.330000013,
  sinBlueRed: 0.497000009,
  sinGreenRed: 0.328000009,
  sinGreenGreen: 0.0350000001,
  sinGreenBlue: 0.291999996,
  sinBlueRedChannel: 1.25,
  sinBlueGreenChannel: 1.04999995,
  sinBlueBlueChannel: 0.202999994,
});

/**
 * Translate the bundled Sprites/HSV Default Metal fragment shader into the
 * equivalent 4x5 color matrix used by SVG filters. Hue is in degrees; the
 * other inputs are normalized shader values. The source uses half precision
 * for several intermediates, so the matrix preserves its algebra but not every
 * device-specific half-float rounding step.
 */
export function nativeRgbmaColorMatrix(hueDegrees, saturation, value) {
  if (![hueDegrees, saturation, value].every(Number.isFinite)) {
    throw new TypeError('rgbma hue, saturation, and value must be finite numbers');
  }

  const angle = hueDegrees * RGBMA_CONSTANTS.degreesToRadians;
  const saturationValue = saturation * value;
  const cosine = Math.cos(angle) * saturationValue;
  const sine = Math.sin(angle) * saturationValue;
  const c = RGBMA_CONSTANTS;
  const rows = [
    [
      value * c.redLuma + cosine * c.cosRed + sine * c.sinRed,
      value * c.greenLuma - cosine * c.greenLuma + sine * c.sinGreen,
      value * c.blueLuma - cosine * c.blueLuma - sine * c.sinBlueRed,
    ],
    [
      value * c.redLuma - cosine * c.redLuma - sine * c.sinGreenRed,
      value * c.greenLuma + cosine * c.cosGreen + sine * c.sinGreenGreen,
      value * c.blueLuma - cosine * c.blueLuma + sine * c.sinGreenBlue,
    ],
    [
      value * c.redLuma - cosine * c.cosBlueRed + sine * c.sinBlueRedChannel,
      value * c.greenLuma - cosine * c.cosBlueGreen - sine * c.sinBlueGreenChannel,
      value * c.blueLuma + cosine * c.cosBlue - sine * c.sinBlueBlueChannel,
    ],
  ];

  return Object.freeze([
    ...rows.flatMap((row) => [...row, 0, 0]),
    0, 0, 0, 1, 0,
  ]);
}

function materialValues(elements) {
  return Object.freeze(Object.fromEntries(Object.entries(COLOR_MATERIAL_SLOTS).map(([name, slots]) => [
    name,
    Object.freeze({
      hue: elements[slots.hue],
      saturation: elements[slots.saturation] / 100,
      value: elements[slots.value] / 100,
    }),
  ])));
}

function filterIdFor(elements, nativeType, material) {
  return `native-face-c${nativeType}-${elements[0]}-${material}`;
}

/**
 * Return sprite names, native material scalar inputs, and browser filter hints.
 * The native renderer switches to the c1/c2 fixed set through age 14 and uses
 * c3/c4 selector-driven layers from age 15 onward.
 */
export function nativePersonFaceLayers(elements, age, { allowMissingCloth = false, fami = 1 } = {}) {
  if (!Array.isArray(elements) || elements.length !== 22
    || !elements.every((value) => Number.isInteger(value) && value >= -0x80000000 && value <= 0x7fffffff)) {
    throw new TypeError('elements must be a 22-entry Int32 appearance vector');
  }
  if (!Number.isInteger(age) || age < 0) throw new RangeError('age must be a non-negative integer');
  if (!Number.isInteger(fami)) throw new TypeError('fami must be an integer');

  const nativeType = elements[1];
  if (nativeType !== 3 && nativeType !== 4) throw new RangeError(`unsupported native person type ${nativeType}`);

  const typeIndex = nativeType - 3;
  for (const { slot, name } of FACE_SELECTOR_TABLES) {
    const maximum = NATIVE_PERSON_FACE_TABLES[name][typeIndex];
    if (allowMissingCloth && slot === 9 && age > 14 && elements[slot] === -1) continue;
    if (elements[slot] < 0 || elements[slot] > maximum) {
      throw new RangeError(`${name} selector at vector slot ${slot} is outside 0..${maximum}`);
    }
  }
  const isChild = age <= 14;
  const hasMissingAdultCloth = allowMissingCloth && !isChild && elements[9] === -1;
  const family = isChild ? nativeType - 2 : nativeType;
  const values = hasMissingAdultCloth
    ? Object.freeze({ ...materialValues(elements), cloth: Object.freeze({ hue: 0, saturation: 1, value: 1 }) })
    : materialValues(elements);
  const materialMatrices = Object.freeze(Object.fromEntries(Object.entries(values).map(([name, color]) => [
    name,
    nativeRgbmaColorMatrix(color.hue, color.saturation, color.value),
  ])));
  const materialFilterIds = Object.freeze(Object.fromEntries(Object.keys(values).map((name) => [
    name,
    filterIdFor(elements, nativeType, name),
  ])));
  const baseLayers = SPRITE_PARTS.map((part) => {
    const isPrefabDefaultCloth = hasMissingAdultCloth && part.key === 'cloth';
    const index = isPrefabDefaultCloth ? 8 : (isChild || part.slot === null ? 0 : elements[part.slot]);
    const spriteFamily = isPrefabDefaultCloth ? 4 : family;
    return Object.freeze({
      key: part.key,
      sprite: `c${spriteFamily}_${part.name}${index}`,
      index,
      material: part.material,
      source: isPrefabDefaultCloth ? 'faceCamera-prefab-default' : 'appearance-vector',
      filter: part.material === null ? 'none' : `url(#${materialFilterIds[part.material]})`,
    });
  });
  const nativeTattooLayer = !isChild && fami === 7
    ? Object.freeze({
      key: 'tattoo',
      sprite: `c${nativeType}_tattoo0`,
      index: 0,
      material: 'Sprites-Default',
      source: 'native-adult-fami-7',
      filter: 'none',
    })
    : !isChild && fami === 6
      ? Object.freeze({
        key: 'tattoo-back',
        sprite: `c${nativeType}_tattoo5`,
        index: 5,
      material: 'rgbma',
      materialValues: Object.freeze({ hue: 0, saturation: 1, value: 1 }),
        source: 'native-adult-fami-6',
        filter: 'none',
      })
      : null;
  const layers = [];
  for (const layer of baseLayers) {
    layers.push(layer);
    if (layer.key === 'body' && nativeTattooLayer?.key === 'tattoo') layers.push(nativeTattooLayer);
  }
  // faceCamera's tattooBackRenderer is the prefab child `tattoo0` at z=0.5,
  // so it composites in front of the z=1 front-hair renderer despite its name.
  if (nativeTattooLayer?.key === 'tattoo-back') layers.push(nativeTattooLayer);

  return Object.freeze({
    nativeType,
    age,
    ageClass: isChild ? 'child-fixed' : 'adult-selectable',
    family,
    clothFallback: hasMissingAdultCloth ? 'faceCamera-prefab-default:c4_cloth8' : null,
    atlas: `body/c${family}`,
    paletteIndices: Object.freeze({
      bodycolor: nativePersonColorIndexFromAppearance('bodycolor', elements),
      eyecolor: nativePersonColorIndexFromAppearance('eyecolor', elements),
    }),
    // The scene prefab puts the renderers at z=9 (body), 8 (back hair),
    // 7/6.57 (ears), 6 (clothes), 5 (brows), 4/3 (eyes), 2 (mouth), and 1
    // (front hair). Keep this list in its back-to-front compositing order.
    layers: Object.freeze(layers),
    materialValues: values,
    materialMatrices,
    materialFilterIds,
    unresolved: Object.freeze([
      'Metal half-float rounding, Unity color-space transfer, and original runtime pixel output are not compared',
      'alternate ear sprites and portrait-cache behavior are not reproduced',
    ]),
  });
}

