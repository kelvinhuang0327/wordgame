import test from "node:test";
import assert from "node:assert/strict";
import { NATIVE_GAME_TABLES } from "../src/data.mjs";
import {
  NATIVE_PERSON_COLOR_PALETTES,
  NATIVE_PERSON_COLOR_SAVE_KEYS,
  NATIVE_PERSON_COLOR_SELECTORS,
  nativePersonColor,
  nativePersonColorAtIndex,
  nativePersonColorIndex,
  nativePersonColorIndexFromAppearance,
  nativePersonAppearanceWithColorPalette,
  nativeSavedPersonColor,
} from "../src/native-person-palette.mjs";

test("native body and eye selector tuples resolve to their Color32 palette rows", () => {
  for (const kind of ["bodycolor", "eyecolor"]) {
    assert.deepEqual(NATIVE_PERSON_COLOR_SELECTORS[kind], NATIVE_GAME_TABLES[kind],
      `${kind} selectors use the hash-pinned native static table`);
    assert.equal(NATIVE_PERSON_COLOR_SELECTORS[kind].length, NATIVE_PERSON_COLOR_PALETTES[kind].length);
    for (const [index, selectors] of NATIVE_PERSON_COLOR_SELECTORS[kind].entries()) {
      const color = nativePersonColor(kind, selectors);
      assert.equal(color.index, index);
      assert.deepEqual(color.rgba, NATIVE_PERSON_COLOR_PALETTES[kind][index]);
      assert.equal(color.hex, "#" + color.rgba.slice(0, 3)
        .map((channel) => channel.toString(16).padStart(2, "0")).join(""));
    }
  }
});

test("native color lookup defaults to palette row zero when a tuple is absent", () => {
  for (const kind of ["bodycolor", "eyecolor"]) {
    assert.equal(nativePersonColorIndex(kind, [999, 999, 999]), 0);
    assert.deepEqual(nativePersonColor(kind, [999, 999, 999]).rgba, NATIVE_PERSON_COLOR_PALETTES[kind][0]);
  }
});

test("native palette rows write and read the exact body and eye appearance slots", () => {
  const source = Array.from({ length: 22 }, (_, slot) => slot);
  for (const [kind, slots] of [["bodycolor", [10, 11, 12]], ["eyecolor", [13, 14, 15]]]) {
    for (const [index, selectors] of NATIVE_PERSON_COLOR_SELECTORS[kind].entries()) {
      const preview = nativePersonAppearanceWithColorPalette(kind, source, index);
      assert.deepEqual(preview.slice(slots[0], slots[2] + 1), selectors);
      assert.equal(nativePersonColorIndexFromAppearance(kind, preview), index);
      assert.deepEqual(source.slice(slots[0], slots[2] + 1), [slots[0], slots[1], slots[2]]);
      assert.deepEqual(preview.slice(0, slots[0]), source.slice(0, slots[0]));
      assert.deepEqual(preview.slice(slots[2] + 1), source.slice(slots[2] + 1));
    }
  }
});

test("appearance palette helpers reject malformed vectors, kinds, and out-of-range indices", () => {
  assert.throws(() => nativePersonColorIndexFromAppearance("eyecolor", []), TypeError);
  assert.throws(() => nativePersonColorIndexFromAppearance("hair", Array(22).fill(0)), RangeError);
  assert.throws(() => nativePersonAppearanceWithColorPalette("bodycolor", Array(22).fill(0), 8), RangeError);
  assert.throws(() => nativePersonAppearanceWithColorPalette("eyecolor", Array(22).fill(0), -1), RangeError);
  assert.throws(() => nativePersonAppearanceWithColorPalette("hair", Array(22).fill(0), 0), RangeError);
});

test("native color lookup rejects unsupported tables and malformed selector tuples", () => {
  assert.throws(() => nativePersonColorIndex("haircolor", [0, 0, 0]), RangeError);
  assert.throws(() => nativePersonColorIndex("bodycolor", [0, 31]), TypeError);
  assert.throws(() => nativePersonColorIndex("eyecolor", [0, 1, "2"]), TypeError);
  assert.throws(() => nativePersonColorIndex("eyecolor", null), TypeError);
});

test("native color tables cannot be mutated by a caller", () => {
  assert.equal(Object.isFrozen(NATIVE_PERSON_COLOR_SELECTORS.bodycolor), true);
  assert.equal(Object.isFrozen(NATIVE_PERSON_COLOR_SELECTORS.bodycolor[0]), true);
  assert.equal(Object.isFrozen(NATIVE_PERSON_COLOR_PALETTES.eyecolor[0]), true);
});

test("saved creator palette indices use the exact bdc/ec integer keys and default missing values to row zero", () => {
  assert.deepEqual(NATIVE_PERSON_COLOR_SAVE_KEYS, { bodycolor: "bdc", eyecolor: "ec" });
  assert.equal(nativeSavedPersonColor("bodycolor", {}).index, 0);
  assert.equal(nativeSavedPersonColor("eyecolor", { ints: {} }).index, 0);
  assert.equal(nativeSavedPersonColor("bodycolor", { ints: { bdc: 4, ec: 2 } }).index, 4);
  assert.deepEqual(nativeSavedPersonColor("eyecolor", { ints: { ec: 2 } }).rgba, NATIVE_PERSON_COLOR_PALETTES.eyecolor[2]);
  assert.equal(nativePersonColorAtIndex("eyecolor", 900).index, 0);
  assert.throws(() => nativeSavedPersonColor("hair", { ints: {} }), RangeError);
});
