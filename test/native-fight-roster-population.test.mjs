import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {
  getNativeFightRosterBatch,
  getNextNativeFightRosterVisibleCount,
  NATIVE_FIGHT_ROSTER_BATCH_SIZE,
} from '../src/native-fight-roster.mjs';

const evidence = JSON.parse(readFileSync(new URL('../research/evidence/native-fight-roster-population-analysis.json', import.meta.url), 'utf8'));

test('native combat roster is processed in at-most-30-row calls', () => {
  assert.equal(evidence.population.limit, 30);
  assert.equal(evidence.population.counter_register, 'W28');
  assert.equal(evidence.population.counter_increment, '0x00B7D1F8: ADD W28, W28, 1');
  assert.match(evidence.entry_points.initial, /showfightteam.*show10fightteam/);
  assert.match(evidence.entry_points.scroll_end, /IsScrolledToEnd.*show10fightteam/);
});

test('roster batch evidence distinguishes static continuation from unobserved UI behavior', () => {
  assert.equal(evidence.analysis_method.native_runtime_comparison, false);
  assert.equal(evidence.not_established.length, 4);
  assert.match(evidence.not_established[0], /runtime scroll presentation/);
  assert.match(evidence.not_established[1], /per-invocation roster-processing bound only/);
  assert.equal(evidence.prototype_mapping.batch_size, 30);
  assert.match(evidence.prototype_mapping.evidence_boundary, /First\/Remove progression.*statically verified/);
});

test('replica reveals roster rows in 30-row batches without imposing a party cap', () => {
  const roster = Array.from({ length: 61 }, (_, index) => ({ id: index + 1 }));
  assert.equal(NATIVE_FIGHT_ROSTER_BATCH_SIZE, 30);
  assert.deepEqual(getNativeFightRosterBatch(roster).map(({ id }) => id),
    roster.slice(0, 30).map(({ id }) => id));

  const secondBatchEnd = getNextNativeFightRosterVisibleCount(30, roster.length);
  assert.equal(secondBatchEnd, 60);
  assert.equal(getNativeFightRosterBatch(roster, secondBatchEnd).length, 60);

  const finalBatchEnd = getNextNativeFightRosterVisibleCount(secondBatchEnd, roster.length);
  assert.equal(finalBatchEnd, 61);
  assert.equal(getNextNativeFightRosterVisibleCount(finalBatchEnd, roster.length), finalBatchEnd);
  assert.equal(getNextNativeFightRosterVisibleCount(30, 10), 30,
    'a roster shorter than one batch does not trigger a redundant rerender');
  assert.equal(roster.length, 61, 'batching changes visibility only, not roster or battle-party membership');
});
