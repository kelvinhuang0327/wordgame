import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {
  generateNativeAddayPetAppearance,
  generateNativeEquipmentSoulFace,
  generateNativePersonAppearance,
} from '../src/native-person-appearance.mjs';
import { nativePersonFaceLayers, nativeRgbmaColorMatrix } from '../src/native-person-face-renderer.mjs';
import { NATIVE_PERSON_COLOR_SELECTORS, nativePersonAppearanceWithColorPalette } from '../src/native-person-palette.mjs';

const minDraw = (minimum) => minimum;

test('adday pet face consumes randomface draws, applies pinned overrides, then applies beauty', () => {
  for (const [type, body] of [[3, 8], [4, 3]]) {
    for (const faceTagValue of [2, 3]) {
      const draws = [];
      const face = generateNativeAddayPetAppearance(type, 77, faceTagValue, (minimum, maximum) => {
        draws.push([minimum, maximum]);
        return minimum;
      });

      assert.equal(draws.length, 18, 'seven table and eleven fixed-range draws precede deterministic postprocessing');
      assert.equal(face[0], 77);
      assert.equal(face[1], type);
      assert.equal(face[2], body, 'root.beauty runs after the pet-specific face writes');
      assert.equal(face[3], faceTagValue, 'the caller supplies the 20/22 or 21/23 branch result');
      assert.equal(face[10], 0);
      assert.equal(face[11], 80);
      assert.equal(face[12], 110);
      assert.equal(face[16], 15);
      assert.equal(face[17], 200);
      assert.equal(face[18], 133);
    }
  }
});

test('adult face layers follow native type selectors and the prefab back-to-front order', () => {
  for (const type of [3, 4]) {
    const face = nativePersonFaceLayers(generateNativePersonAppearance(type, 17, minDraw), 18);
    assert.equal(face.family, type);
    assert.equal(face.ageClass, 'adult-selectable');
    assert.deepEqual(face.layers.map(({ key }) => key), [
      'body', 'back-hair', 'ear', 'ear-back', 'cloth', 'brow', 'eye', 'eye-detail', 'mouth', 'front-hair',
    ]);
    assert.deepEqual(face.layers.map(({ sprite }) => sprite), [
      `c${type}_body0`, `c${type}_bhair0`, `c${type}_ear0`, `c${type}_ear0`, `c${type}_cloth0`,
      `c${type}_brow0`, `c${type}_eye0`, `c${type}_eyeb0`, `c${type}_mou0`, `c${type}_fhair0`,
    ]);
  }
});

test('adult fami 7 tattoos render between the body and back hair for both native types', () => {
  for (const type of [3, 4]) {
    const face = nativePersonFaceLayers(generateNativePersonAppearance(type, 17, minDraw), 18, { fami: 7 });
    assert.deepEqual(face.layers.map(({ key }) => key), [
      'body', 'tattoo', 'back-hair', 'ear', 'ear-back', 'cloth', 'brow', 'eye', 'eye-detail', 'mouth', 'front-hair',
    ]);
    assert.deepEqual(face.layers[1], {
      key: 'tattoo',
      sprite: `c${type}_tattoo0`,
      index: 0,
      material: 'Sprites-Default',
      source: 'native-adult-fami-7',
      filter: 'none',
    });
  }
});

test('adult fami 6 tattoos use the native back renderer in front of the hair', () => {
  for (const type of [3, 4]) {
    const face = nativePersonFaceLayers(generateNativePersonAppearance(type, 17, minDraw), 18, { fami: 6 });
    const tattoo = face.layers.at(-1);
    assert.equal(tattoo.key, 'tattoo-back');
    assert.equal(tattoo.sprite, `c${type}_tattoo5`);
    assert.equal(tattoo.index, 5);
    assert.equal(tattoo.material, 'rgbma');
    assert.deepEqual(tattoo.materialValues, { hue: 0, saturation: 1, value: 1 });
    assert.equal(tattoo.source, 'native-adult-fami-6');
    assert.equal(tattoo.filter, 'none');
  }
});

test('native tattoo route is adult-only and leaves other fami values tattoo-free', () => {
  const vector = generateNativePersonAppearance(3, 17, minDraw);
  for (const fami of [0, 1, 2, 10, 16]) {
    assert.ok(nativePersonFaceLayers(vector, 18, { fami }).layers.every(({ key }) => !key.startsWith('tattoo')));
  }
  for (const fami of [6, 7]) {
    assert.ok(nativePersonFaceLayers(vector, 14, { fami }).layers.every(({ key }) => !key.startsWith('tattoo')));
  }
  assert.throws(() => nativePersonFaceLayers(vector, 18, { fami: '7' }), TypeError);
});

test('child faces use the c1/c2 fixed-zero sprite set while retaining native material inputs', () => {
  for (const [type, family] of [[3, 1], [4, 2]]) {
    const vector = generateNativePersonAppearance(type, 9, (minimum, maximum) => maximum - 1);
    const face = nativePersonFaceLayers(vector, 14);
    assert.equal(face.family, family);
    assert.equal(face.ageClass, 'child-fixed');
    assert.ok(face.layers.every(({ sprite }) => sprite.endsWith('0')));
    assert.equal(face.layers[0].sprite, `c${family}_body0`);
    assert.deepEqual(face.materialValues.body, {
      hue: vector[10],
      saturation: vector[11] / 100,
      value: vector[12] / 100,
    });
  }
});

test('adult selector maxima and material groups stay within the native vector mapping', () => {
  const vector = generateNativePersonAppearance(3, 2, (minimum, maximum) => maximum - 1);
  const face = nativePersonFaceLayers(vector, 15);
  assert.deepEqual(face.layers.map(({ sprite }) => sprite), [
    'c3_body9', 'c3_bhair20', 'c3_ear0', 'c3_ear0', 'c3_cloth3',
    'c3_brow9', 'c3_eye20', 'c3_eyeb20', 'c3_mou20', 'c3_fhair21',
  ]);
  assert.deepEqual(face.materialValues.body, { hue: 0, saturation: 1.29, value: 1.09 });
  assert.deepEqual(face.materialValues.eye, { hue: 359, saturation: 1.19, value: 1.59 });
  assert.equal(face.layers.find(({ key }) => key === 'body').filter, 'url(#native-face-c3-2-body)');
  assert.equal(face.materialMatrices.body.length, 20);
  assert.equal(face.layers.find(({ key }) => key === 'brow').filter, 'none');
  assert.equal(face.layers.find(({ key }) => key === 'eye').filter, 'none');
  assert.equal(face.materialValues.hair.hue, 359);
  assert.equal(face.layers.find(({ key }) => key === 'front-hair').filter, 'url(#native-face-c3-2-hair)');
});

test('equipment soul faces use the enabled prefab cloth when the native -1 selector skips an override', () => {
  const vector = generateNativeEquipmentSoulFace(3, 901, minDraw);
  assert.equal(vector[9], -1);
  assert.throws(() => nativePersonFaceLayers(vector, 100), RangeError);
  const face = nativePersonFaceLayers(vector, 100, { allowMissingCloth: true });
  assert.equal(face.ageClass, 'adult-selectable');
  const cloth = face.layers.find(({ key }) => key === 'cloth');
  assert.equal(cloth.sprite, 'c4_cloth8');
  assert.equal(cloth.index, 8);
  assert.equal(cloth.source, 'faceCamera-prefab-default');
  assert.equal(face.clothFallback, 'faceCamera-prefab-default:c4_cloth8');
  assert.deepEqual(face.materialValues.cloth, { hue: 0, saturation: 1, value: 1 });
  assert.equal(face.layers[0].sprite, 'c3_body0');
  assert.equal(face.layers.at(-1).sprite, 'c3_fhair0');
});

test('face renderer accepts every exact native body and eye palette tuple', () => {
  const source = generateNativePersonAppearance(3, 2, minDraw);
  for (const [kind, group] of [['bodycolor', 'body'], ['eyecolor', 'eye']]) {
    for (const [index, selectors] of NATIVE_PERSON_COLOR_SELECTORS[kind].entries()) {
      const appearance = nativePersonAppearanceWithColorPalette(kind, source, index);
      const face = nativePersonFaceLayers(appearance, 18);
      assert.deepEqual(appearance.slice(kind === 'bodycolor' ? 10 : 13, kind === 'bodycolor' ? 13 : 16), selectors);
      assert.equal(face.paletteIndices[kind], index);
      assert.deepEqual(face.materialValues[group], {
        hue: selectors[0],
        saturation: selectors[1] / 100,
        value: selectors[2] / 100,
      });
    }
  }
});

test('saved native vectors retain unrestricted material values and the fixed ear0 route', () => {
  const vector = generateNativePersonAppearance(3, 2, minDraw);
  vector[3] = 1;
  vector[10] = 359;
  vector[11] = 200;
  vector[12] = 130;
  const face = nativePersonFaceLayers(vector, 18);
  assert.equal(face.layers.find(({ key }) => key === 'ear').sprite, 'c3_ear0');
  assert.equal(face.layers.find(({ key }) => key === 'ear-back').sprite, 'c3_ear0');
  assert.deepEqual(face.materialValues.body, { hue: 359, saturation: 2, value: 1.3 });
});

test('face rendering evidence connects native palette writers to the preview vector slots', () => {
  const analysis = JSON.parse(readFileSync(
    new URL('../research/evidence/native-person-face-rendering-analysis.json', import.meta.url),
    'utf8',
  ));
  const mapping = analysis.browser_model.palette_selector_vector_mapping;
  const savedAppearance = analysis.browser_model.saved_person_appearance_import;
  assert.equal(analysis.sources.native_person_palette_analysis, 'research/evidence/native-person-palette-analysis.json');
  assert.deepEqual(mapping.body_and_eye.bodycolor.appearance_vector_slots, [10, 11, 12]);
  assert.deepEqual(mapping.body_and_eye.eyecolor.appearance_vector_slots, [13, 14, 15]);
  assert.equal(mapping.body_and_eye.bodycolor.selector_count, 8);
  assert.equal(mapping.body_and_eye.eyecolor.selector_count, 9);
  assert.match(mapping.preview_behavior, /copied 22-slot vector/);
  assert.deepEqual(analysis.face_camera_prefab_cloth_default, {
    game_object: 'cloth',
    renderer_enabled: true,
    sprite: 'c4_cloth8',
    material: 'rgbma',
    rgbma_parameters: { _Hue: 0, _Sat: 1, _Val: 1 },
    interpretation: 'The shipped prefab begins with an enabled cloth renderer, c4_cloth8, and neutral RGBMA parameters. The slot-9 sentinel branch does not clear or disable this renderer; earlier/runtime overrides and final rendered pixels still require comparison.',
  });
  assert.deepEqual(savedAppearance, {
    native_save_table: 'persons_face',
    record_payload_field: 're',
    vector_type: 'Int32[22]',
    person_id_vector_slot: 0,
    runtime_lookup_dictionary: 'dns.personsface',
    runtime_lookup_field_offset: '0x40',
    join_rule: "Match the saved vector's slot 0 to person.id; skip malformed or ambiguous vectors.",
  });
  assert.ok(analysis.browser_model.limitations.some((limitation) => limitation.includes('person.facekey/facevalue')));
  assert.deepEqual(analysis.native_face_camera_fields.tattooRenderer, '0xa0');
  assert.deepEqual(analysis.native_face_camera_fields.tattooBackRenderer, '0xa8');
  assert.deepEqual(analysis.native_face_camera_coroutine_fields, { elm: '0x28', age: '0x30', fami: '0x34' });
  for (const layer of analysis.face_camera_prefab_layers) {
    assert.deepEqual(layer.local_position_xyz.slice(0, 2), [0, 0], `${layer.game_object} x/y offset`);
    assert.deepEqual(layer.local_rotation_xyzw, [0, 0, 0, 1], `${layer.game_object} rotation`);
    assert.deepEqual(layer.local_scale_xyz, [1, 1, 1], `${layer.game_object} scale`);
  }
  assert.deepEqual(analysis.native_tattoo_route.routes.map(({ fami, sprite_suffix, game_object, position_z }) => ({ fami, sprite_suffix, game_object, position_z })), [
    { fami: 7, sprite_suffix: 'tattoo0', game_object: 'tattoo', position_z: 8.5 },
    { fami: 6, sprite_suffix: 'tattoo5', game_object: 'tattoo0', position_z: 0.5 },
  ]);
  assert.deepEqual(analysis.native_person_portrait_fami_routes.verified_routes.map(({ method, person_field_offset }) => ({ method, person_field_offset })), [
    { method: 'root.showface', person_field_offset: '0x94' },
    { method: 'root.showinfo', person_field_offset: '0x94' },
    { method: 'root.showtempperson', person_field_offset: '0x94' },
  ]);
  assert.equal(analysis.tattoo_sprite_assets.expected_count, 4);
  assert.equal(analysis.tattoo_sprite_assets.exported_count, 4);
  assert.deepEqual(analysis.tattoo_sprite_assets.missing, []);
  assert.deepEqual(analysis.face_sprite_geometry, {
    sprite_count: 261,
    source_frame: [192, 192],
    pivot: [0.5, 0.5],
    pixels_per_unit: 100,
    export_manifest_matches_source: true,
  });
});

test('the rgbma matrix preserves its identity, grayscale, and black endpoints', () => {
  const identity = nativeRgbmaColorMatrix(0, 1, 1);
  assert.equal(identity.length, 20);
  for (const [index, expected] of [[0, 1], [1, 0], [2, 0], [5, 0], [6, 1], [7, 0], [10, 0], [11, 0], [12, 1]]) {
    assert.ok(Math.abs(identity[index] - expected) < 0.0011);
  }
  assert.deepEqual(identity.slice(15), [0, 0, 0, 1, 0]);

  const grayscale = nativeRgbmaColorMatrix(137, 0, 1);
  for (const rowOffset of [0, 5, 10]) {
    assert.deepEqual(grayscale.slice(rowOffset, rowOffset + 3), [0.298999995, 0.587000012, 0.114]);
    assert.deepEqual(grayscale.slice(rowOffset + 3, rowOffset + 5), [0, 0]);
  }

  const black = nativeRgbmaColorMatrix(45, 1, 0);
  assert.deepEqual(black.slice(0, 15), Array(15).fill(0));
  assert.throws(() => nativeRgbmaColorMatrix(Number.NaN, 1, 1), TypeError);
});

test('the rgbma matrix keeps the compiled Metal blue-channel hue term sign', () => {
  const matrix = nativeRgbmaColorMatrix(137, 1.23, 0.91);
  const expectedRows = [
    [-0.173507074964, 1.266599788240, -0.182329314516],
    [0.266470423361, 0.222804034549, 0.419962183766],
    [1.471872037452, 0.213980816153, -0.776505649635],
  ];
  expectedRows.forEach((row, rowIndex) => {
    row.forEach((expected, columnIndex) => {
      assert.ok(Math.abs(matrix[rowIndex * 5 + columnIndex] - expected) < 1e-9);
    });
  });
});

test('face renderer rejects malformed vectors, impossible selectors, and invalid ages', () => {
  assert.throws(() => nativePersonFaceLayers([], 18), TypeError);
  const oversized = generateNativePersonAppearance(3, 2, minDraw);
  oversized[12] = 0x80000000;
  assert.throws(() => nativePersonFaceLayers(oversized, 18), TypeError);
  assert.throws(() => nativePersonFaceLayers(Array(22).fill(0), 18), RangeError);
  const vector = generateNativePersonAppearance(3, 2, minDraw);
  assert.throws(() => nativePersonFaceLayers(vector, -1), RangeError);
  assert.throws(() => nativePersonFaceLayers(vector, 18.5), RangeError);
  assert.throws(() => nativePersonFaceLayers([...vector.slice(0, 2), 10, ...vector.slice(3)], 18), RangeError);
});

test('native rgbma evidence pins each appearance slot to its exact HSV shader property', () => {
  const analysis = JSON.parse(readFileSync(
    new URL('../research/evidence/native-person-rgbma-shader-analysis.json', import.meta.url),
    'utf8',
  ));
  const expected = {
    body: { hue: [10, '_Hue', 1], saturation: [11, '_Sat', 100], value: [12, '_Val', 100] },
    eye: { hue: [13, '_Hue', 1], saturation: [14, '_Sat', 100], value: [15, '_Val', 100] },
    hair: { hue: [16, '_Hue', 1], saturation: [17, '_Sat', 100], value: [18, '_Val', 100] },
    cloth: { hue: [19, '_Hue', 1], saturation: [20, '_Sat', 100], value: [21, '_Val', 100] },
  };
  const bindings = analysis.native_material_setfloat_bindings;
  assert.equal(bindings.length, 12);
  for (const [group, channels] of Object.entries(expected)) {
    for (const [channel, [slot, property, divisor]] of Object.entries(channels)) {
      const binding = bindings.find((candidate) => candidate.material_group === group && candidate.channel === channel);
      assert.ok(binding, `missing ${group}.${channel} binding`);
      assert.equal(binding.appearance_vector_slot, slot);
      assert.equal(binding.shader_property, property);
      assert.equal(binding.property_string_reference.string, property);
      assert.equal(binding.native_integer_divisor, divisor);
      assert.equal(binding.native_setfloat_overload_entry_va, '0x16d0ba0');
    }
  }
});
