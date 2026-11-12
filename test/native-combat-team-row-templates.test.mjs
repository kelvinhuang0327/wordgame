import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const evidence = JSON.parse(readFileSync(new URL('../research/evidence/native-combat-team-row-templates-analysis.json', import.meta.url), 'utf8'));

function findNode(template, path) {
  return evidence.analysis.row_templates[template].nodes.find((node) => node.path === path);
}

test('native combat row templates distinguish the ordinary row and leader-marked row', () => {
  assert.equal(evidence.analysis.comparison.leader_marked_template, 'chooseteambt0');
  assert.equal(evidence.analysis.comparison.ordinary_template_has_leader_label, false);
  assert.equal(evidence.analysis.comparison.ordinary_root_has_button, true);
  assert.equal(evidence.analysis.comparison.leader_root_has_button, false);
  assert.equal(evidence.analysis.comparison.both_templates_have_name_button, true);
  assert.equal(evidence.analysis.comparison.both_templates_have_treatment_button, true);
  assert.ok(findNode('chooseteambt0', 'chooseteambt0/text1').serialized_visible_text.includes('领队'));
  assert.ok(findNode('chooseteambt0', 'chooseteambt0/bt').components.some((component) => component.script?.class === 'Button'));
  assert.ok(findNode('chooseteambt0', 'chooseteambt0/namebt').components.some((component) => component.script?.class === 'Button'));
  assert.ok(findNode('chooseteambt', 'chooseteambt/text0').serialized_visible_text.some((text) => text.includes('武力值')));
  assert.match(evidence.analysis.scope, /does not establish which runtime person receives the templates/);
  assert.match(evidence.analysis.scope, /whether the master is auto-included/);
});
