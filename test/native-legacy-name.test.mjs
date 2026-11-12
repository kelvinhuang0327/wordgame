import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

import { NATIVE_LEGACY_NAME_TEXT, resolveNativeLegacyName } from '../src/native-legacy-name.mjs';

const evidence = JSON.parse(readFileSync(new URL('../research/evidence/native-legacy-name-analysis.json', import.meta.url), 'utf8'));
const record = ({ roots = [], weapons = [], name = '' } = {}) => {
  const c1 = Array(8).fill(1);
  const c4 = Array(6).fill(1);
  roots.forEach((index) => { c1[index] = 2; });
  weapons.forEach((index) => { c4[index] = 2; });
  return { id: 3, name, cond: { c1, c4 } };
};

test('native legacy names append active linggen and weapon terms in vector order before the selected suffix', () => {
  const noWeaponCondition = record({ roots: [0, 2, 3, 4] });
  const ordinary = resolveNativeLegacyName(noWeaponCondition);
  assert.equal(ordinary.status, 'generated-native-legacy-name');
  assert.equal(ordinary.name, '金木火土神通');
  assert.deepEqual(ordinary.keys, ['lg0', 'lg2', 'lg3', 'lg4', 'legacyname']);

  const weaponCondition = record({ roots: [1, 3], weapons: [1, 5] });
  const weapon = resolveNativeLegacyName(weaponCondition);
  assert.equal(weapon.name, '水火刀拂塵法');
  assert.deepEqual(weapon.keys, ['lg1', 'lg3', 'equip41', 'equip45', 'legacyname0']);
  assert.deepEqual(weaponCondition.cond.c1, [1, 2, 1, 2, 1, 1, 1, 1], 'name resolution does not mutate native conditions');
  assert.deepEqual(weaponCondition.cond.c4, [1, 2, 1, 1, 1, 2], 'name resolution does not mutate native conditions');
});

test('a saved nonempty native name takes precedence over lazy generation', () => {
  const savedName = resolveNativeLegacyName({ name: '原生快取名稱' });
  assert.deepEqual(savedName, {
    status: 'saved-native-legacy-name',
    name: '原生快取名稱',
    keys: [],
  });
});

test('missing condition vectors or localized terms remain explicitly unknown', () => {
  assert.equal(resolveNativeLegacyName({ name: '', cond: { c1: [2], c4: [] } }).status,
    'unknown-native-legacy-name');
  const missingTerm = resolveNativeLegacyName(record({ weapons: [4] }), { ...NATIVE_LEGACY_NAME_TEXT, equip44: undefined });
  assert.equal(missingTerm.status, 'unknown-native-legacy-name');
  assert.equal(missingTerm.reason, 'localized-key');
  assert.equal(missingTerm.name, null);
});

test('name-generation evidence pins the getter, generator, all 16 terms, and installed target', () => {
  assert.equal(evidence.target.unityframework_sha256, '4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a');
  assert.equal(evidence.procedure.getter.entry, '0x00B346C8');
  assert.equal(evidence.procedure.generator.entry, '0x00B34774');
  assert.equal(evidence.coverage.required_localized_keys_present, true);
  assert.equal(Object.keys(evidence.localized_terms).length, 16);
  assert.deepEqual(evidence.localized_terms, {
    lg0: '金', lg1: '水', lg2: '木', lg3: '火', lg4: '土', lg5: '冰', lg6: '風', lg7: '雷',
    equip40: '劍', equip41: '刀', equip42: '槍', equip43: '錘', equip44: '絲帶', equip45: '拂塵',
    legacyname: '神通', legacyname0: '法',
  });
});
