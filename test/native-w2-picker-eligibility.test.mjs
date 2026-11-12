import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const evidence = JSON.parse(readFileSync(new URL('../research/evidence/native-w2-picker-eligibility-analysis.json', import.meta.url), 'utf8'));

test('native W2 picker branch remains distinct from assigned-role row gates', () => {
  assert.equal(evidence.target.unityframework_sha256, '4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a');
  assert.equal(evidence.picker.observed_person_field_offset, '0x90');
  assert.match(evidence.picker.observed_comparison, /person\._job < 1 branches to loop header 0x00BB3C38/);
  assert.equal(evidence.picker.minimum_job_value_for_processing, 1);
  assert.match(evidence.picker.direct_filter_status, /PERSON_LOOKUP_MUST_SUCCEED.*ONLY DIRECT PERSON-FIELD EXCLUSION/);
  assert.equal(evidence.picker.loop_control_flow.below_threshold_branch, '0x00BB3D6C -> 0x00BB3C38');
  assert.equal(evidence.picker.loop_control_flow.processed_path_returns_to_header, '0x00BB3DFC -> 0x00BB3C38');
  assert.equal(evidence.picker.dojob1_branch.field, 'person.dojob1');
  assert.equal(evidence.picker.dojob1_branch.offset, '0x135');
  assert.deepEqual(evidence.picker.dojob1_branch.sites.map(({ common_continuation }) => common_continuation), [
    '0x00BB3C98', '0x00BB3D18', '0x00BB3DC0',
  ]);
  assert.equal(evidence.picker.dojob1_branch.common_collection_call, '0x00BB3DF8');
  assert.match(evidence.picker.dojob1_branch.interpretation, /not a candidate exclusion/);
  assert.equal(evidence.picker.w2_callers.shared_picker, 'root.showchoosejob(System.Int32 num, System.Int32 sort = 0)');
  assert.equal(evidence.picker.direct_checklive_calls_to_0xB7A388, 0);
  assert.match(evidence.assigned_role_rows.checklive_call, /root\.checklive/);
  assert.match(evidence.assigned_role_rows.role_one_gate, /type0 >= 2/);
  assert.match(evidence.assigned_role_rows.age_gate, /person\._age.*below 15/);
  assert.equal(evidence.assigned_role_rows.age_field_layout.field, 'person._age');
  assert.equal(evidence.assigned_role_rows.age_field_layout.offset, '0x6C');
  assert.match(evidence.assigned_role_rows.age_field_layout.accessors_in_metadata.join(','), /get_age,set_age/);
  assert.match(evidence.assigned_role_rows.scope, /not the showchoosejob candidate picker/);
  assert.ok(evidence.limitations.some((item) => item.includes('indirect helper behavior')));
  assert.ok(evidence.limitations.some((item) => item.includes('confirmed as person._age')));
});
