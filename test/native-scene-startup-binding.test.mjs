import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const sceneButtonEvidence = JSON.parse(readFileSync(
  new URL('../research/evidence/native-scene-startup-button-event-analysis.json', import.meta.url), 'utf8',
));

test('scene Button persistent callbacks are decoded without inventing the new-game route', () => {
  const scene = sceneButtonEvidence.scene_inventory;
  const buttonEvents = scene.persistent_button_events;

  assert.equal(sceneButtonEvidence.target.bundle_id, 'com.hydrozoa.bac');
  assert.equal(sceneButtonEvidence.finding, 'SCENE_BINDING_UNRESOLVED');
  assert.equal(buttonEvents.button_count, 403);
  assert.deepEqual(buttonEvents.payload_bytes_by_length, { '308': 143, '312': 247, '408': 13 });
  assert.deepEqual(buttonEvents.persistent_call_count_profile, {
    'event-tail-omitted': 143,
    '0': 247,
    '1': 13,
  });
  assert.equal(buttonEvents.decoded_call_count, 13);
  assert.ok(buttonEvents.decoded_calls.every((call) => call.method_name === 'dis'
    && call.target_component_class === 'dishelp'
    && call.target_component_type === 'MonoBehaviour'
    && call.mode === 1
    && call.call_state === 2));
  assert.deepEqual(buttonEvents.new_game_button, {
    game_object_name: 'gamebt',
    path_id: 7184,
    persistent_call_count: null,
    serialized_bytes: 308,
  });
  assert.match(buttonEvents.interpretation, /does not exclude runtime-added listeners/);
  assert.ok(sceneButtonEvidence.limitations.some((limitation) => limitation.includes('runtime-added listeners')));
});
