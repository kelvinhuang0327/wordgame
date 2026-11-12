import test from 'node:test';
import assert from 'node:assert/strict';
import { formatNativeBookNumber, getNativeBookBaseName, getUniqueNativeBookName } from '../src/native-book-names.mjs';

test('native book base names preserve root-index order and select only the first positive effect', () => {
  const cond = { c1: [2, 1, 2, 0, 2, 2, 2, 2] };
  const effect = [-1, 0, 0, 3, 0, 0, 0, 0, 0, 0, 7];
  const original = structuredClone({ cond, effect });
  assert.equal(getNativeBookBaseName(cond, effect), '金木土冰風雷術');
  assert.deepEqual({ cond, effect }, original, 'naming reads the vectors without modifying them');
  const noRoots = { c1: Array(8).fill(1) };
  const expected = ['訣', '心法', '功', '術', '聚木陣', '聚金陣', '丹鼎篇', '法器篇', '', '', '神行篇'];
  for (let index = 0; index < expected.length; index += 1) {
    assert.equal(getNativeBookBaseName(noRoots, Array.from({ length: 11 }, (_, slot) => slot === index ? 1 : 0)), expected[index]);
  }
  assert.equal(getNativeBookBaseName({ c1: Array(8).fill(2) }, Array(11).fill(0)), '金水木火土冰風雷');
  assert.equal(getNativeBookBaseName(noRoots, Array(11).fill(0)), '');
  assert.equal(getNativeBookBaseName({ c1: [2] }, effect), null);
  assert.equal(getNativeBookBaseName(cond, Array(11).fill(NaN)), null);
});

test('native volume numbers follow the resource lookups, with no inserted zero or omitted leading one', () => {
  for (const [input, expected] of [
    [-1, ''], [0, ''], [1, '壹'], [9, '玖'], [10, '壹拾'], [11, '壹拾壹'],
    [20, '貳拾'], [100, '壹佰'], [101, '壹佰壹'], [110, '壹佰壹拾'],
    [1000, '壹仟'], [1001, '壹仟壹'], [1010, '壹仟壹拾'], [9999, '玖仟玖佰玖拾玖'],
    [10000, '拾仟'], [11000, '仟'],
  ]) assert.equal(formatNativeBookNumber(input), expected, `native renum(${input})`);
  assert.equal(formatNativeBookNumber(1.1), null);
  assert.equal(formatNativeBookNumber(0x80000000), null);
});

test('native book names use the first free full-name volume across the existing library', () => {
  const names = new Set(['金訣卷壹', '金訣卷參', '水訣卷貳']);
  assert.equal(getUniqueNativeBookName('金訣', names), '金訣卷貳');
  assert.equal(getUniqueNativeBookName('水訣', names), '水訣卷壹');
  assert.equal(getUniqueNativeBookName('', []), '卷壹');
  assert.equal(names.size, 3, 'name allocation must not mutate the library');
  const firstNine = ['壹', '貳', '參', '肆', '伍', '陸', '柒', '捌', '玖'].map((number) => `金訣卷${number}`);
  assert.equal(getUniqueNativeBookName('金訣', firstNine), '金訣卷壹拾');
});
