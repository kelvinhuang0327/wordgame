import { NATIVE_GAME_TABLES } from "./data.mjs";

/**
 * Native person body/eye color selectors and Color32 palettes for
 * 建立门派 1.368 build 4. The tables are recovered from hash-pinned
 * UnityFramework ARM64 initialization and dns.getbdc/getec.
 */
const freezeRows = (rows) => Object.freeze(rows.map((row) => Object.freeze([...row])));

export const NATIVE_PERSON_COLOR_SELECTORS = Object.freeze({
  bodycolor: freezeRows(NATIVE_GAME_TABLES.bodycolor),
  eyecolor: freezeRows(NATIVE_GAME_TABLES.eyecolor),
});

/**
 * Palette rows are byte-for-byte Color32 values in RGBA channel order.
 * The first values come from the native Color32 word stores in little-endian
 * order (the low byte is red).
 */
export const NATIVE_PERSON_COLOR_PALETTES = Object.freeze({
  bodycolor: freezeRows([
    [255, 248, 238, 255],
    [255, 236, 212, 255],
    [255, 223, 194, 255],
    [255, 203, 176, 255],
    [229, 183, 159, 255],
    [204, 162, 141, 255],
    [153, 122, 106, 255],
    [102, 81, 71, 255],
  ]),
  eyecolor: freezeRows([
    [232, 96, 91, 255],
    [203, 76, 255, 255],
    [110, 116, 255, 255],
    [47, 168, 211, 255],
    [67, 197, 15, 255],
    [255, 231, 0, 255],
    [231, 146, 38, 255],
    [57, 37, 23, 255],
    [255, 255, 255, 255],
  ]),
});

// root.showcreatface stores the lookup results in root.ints under these keys.
export const NATIVE_PERSON_COLOR_SAVE_KEYS = Object.freeze({ bodycolor: "bdc", eyecolor: "ec" });

/**
 * Match dns.getbdc/getec: return the matching row, or row 0 when no tuple
 * matches. The native methods receive three integer selectors.
 */
export function nativePersonColorIndex(kind, selectors) {
  const rows = NATIVE_PERSON_COLOR_SELECTORS[kind];
  if (!rows) throw new RangeError("kind must be bodycolor or eyecolor");
  if (!Array.isArray(selectors) || selectors.length !== 3
      || !selectors.every(Number.isInteger)) {
    throw new TypeError("selectors must be a three-integer array");
  }
  const matched = rows.findIndex((row) => row.every((value, index) => value === selectors[index]));
  return matched < 0 ? 0 : matched;
}

const APPEARANCE_COLOR_VECTOR_SLOTS = Object.freeze({
  bodycolor: Object.freeze([10, 11, 12]),
  eyecolor: Object.freeze([13, 14, 15]),
});

function validateAppearanceVector(appearance) {
  if (!Array.isArray(appearance) || appearance.length !== 22
      || !appearance.every(Number.isInteger)) {
    throw new TypeError("appearance must be a 22-entry integer vector");
  }
}

/**
 * Read the exact native selector row encoded in the body/eye HSV slots.
 * dns.getbdc/getec return palette row zero when no selector tuple matches.
 */
export function nativePersonColorIndexFromAppearance(kind, appearance) {
  validateAppearanceVector(appearance);
  const slots = APPEARANCE_COLOR_VECTOR_SLOTS[kind];
  if (!slots) throw new RangeError("kind must be bodycolor or eyecolor");
  return nativePersonColorIndex(kind, slots.map((slot) => appearance[slot]));
}

/**
 * Make a preview vector with one exact native body/eye palette tuple applied.
 * This changes only the returned copy; callers can keep the saved person intact.
 */
export function nativePersonAppearanceWithColorPalette(kind, appearance, index) {
  validateAppearanceVector(appearance);
  const slots = APPEARANCE_COLOR_VECTOR_SLOTS[kind];
  if (!slots) throw new RangeError("kind must be bodycolor or eyecolor");
  const rows = NATIVE_PERSON_COLOR_SELECTORS[kind];
  if (!Number.isInteger(index) || index < 0 || index >= rows.length) {
    throw new RangeError(`${kind} palette index is out of range`);
  }
  const preview = [...appearance];
  slots.forEach((slot, component) => { preview[slot] = rows[index][component]; });
  return preview;
}

export function nativePersonColor(kind, selectors) {
  const index = nativePersonColorIndex(kind, selectors);
  return nativePersonColorAtIndex(kind, index);
}

/**
 * Read one native palette row by its saved index. The integer dictionary
 * returns zero for an absent key; invalid indices also display row zero.
 */
export function nativePersonColorAtIndex(kind, index) {
  const rows = NATIVE_PERSON_COLOR_PALETTES[kind];
  if (!rows) throw new RangeError("kind must be bodycolor or eyecolor");
  const effectiveIndex = Number.isSafeInteger(index) && index >= 0 && index < rows.length ? index : 0;
  const rgba = [...rows[effectiveIndex]];
  const hex = "#" + rgba.slice(0, 3).map((channel) => channel.toString(16).padStart(2, "0")).join("");
  const css = "rgba(" + rgba[0] + ", " + rgba[1] + ", " + rgba[2] + ", " + (rgba[3] / 255) + ")";
  return Object.freeze({ index: effectiveIndex, rgba: Object.freeze(rgba), hex, css });
}

export function nativeSavedPersonColor(kind, nativeSaveMaps) {
  const key = NATIVE_PERSON_COLOR_SAVE_KEYS[kind];
  if (!key) throw new RangeError("kind must be bodycolor or eyecolor");
  const savedIndex = nativeSaveMaps?.ints?.[key];
  return nativePersonColorAtIndex(kind, Number.isSafeInteger(savedIndex) ? savedIndex : 0);
}
