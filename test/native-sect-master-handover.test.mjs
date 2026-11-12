import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const evidence = JSON.parse(readFileSync(new URL('../research/evidence/native-sect-master-handover-analysis.json', import.meta.url), 'utf8'));

test('hash-pinned sect-master analysis records native writes and unresolved boundaries', () => {
  assert.equal(evidence.analysis, 'native-sect-master-handover');
  assert.equal(evidence.handover.method, 'root.dischoosejob1(System.Int32 n)');
  assert.equal(evidence.handover.job1_string_literal.literal, 'job1');
  assert.equal(evidence.handover.cancel_sentinel, -1);
  assert.deepEqual(evidence.history.sect_payload_layout, [139, 'selectedPersonId']);
  assert.equal(evidence.history.downstream_dayevent_effects, 'unresolved');
  assert.equal(evidence.native_picker.minimum_age, 15);
  assert.equal(evidence.native_picker.row_limit.maximum_rows, 30);
  assert.match(evidence.native_picker.row_limit.limit_check, /compares W20 with 30/);
  assert.equal(evidence.raw_arm64_row_limit_words['0x00BB4D24'], '0x540094EA');
  assert.match(evidence.native_picker.row_population_and_visual_parity, /30-row cap are mapped/);
  assert.equal(evidence.source_hashes.UnityFramework, '4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a');
  assert.equal(evidence.source_hashes.global_metadata, '378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e');
});
