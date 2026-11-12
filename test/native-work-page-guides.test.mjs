import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { NATIVE_WORK_PAGE_GUIDES } from '../src/native-work-page-guides.mjs';

const evidence = JSON.parse(readFileSync(new URL('../research/evidence/native-home-page-guides-analysis.json', import.meta.url), 'utf8'));
const dynamicEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-home-page-dynamic-values-analysis.json', import.meta.url), 'utf8'));

test('page title and help copy match the hash-pinned native localization binding', () => {
  assert.equal(evidence.status, 'PASS_HASH_PINNED_NATIVE_TEXT_BINDING');
  assert.equal(evidence.method.name, 'root.showcrect1title');
  assert.equal(evidence.method.active_page_index_field_offset, '0x1F0');
  assert.equal(evidence.method.title_component_path, 'title/titlebt/Text');
  assert.deepEqual(NATIVE_WORK_PAGE_GUIDES.map(({ index, titleKey, title }) => [index, titleKey, title]),
    Object.values(evidence.pages).map(({ index, title_key: titleKey, title }) => [index, titleKey, title]));

  for (const guide of NATIVE_WORK_PAGE_GUIDES) {
    const source = evidence.pages[String(guide.index)];
    assert.deepEqual(guide.fragments.map(({ key, text }) => [key, text]),
      source.help_fragments.map(({ key, text }) => [key, text]), `page ${guide.index} help fragments`);
    assert.equal(guide.fragments.filter(({ dynamicValueAfter }) => dynamicValueAfter).length,
      source.dynamic_value_insertions, `page ${guide.index} dynamic insertion sites`);
    for (const fragment of guide.fragments) {
      const site = dynamicEvidence.dynamic_sites.find(({ page_index: pageIndex, fragment_index: fragmentIndex }) =>
        pageIndex === guide.index && fragmentIndex === guide.fragments.indexOf(fragment));
      if (fragment.dynamicValueAfter) {
        assert.ok(site, `${fragment.key} has a native dynamic-value site`);
        assert.equal(fragment.dynamicValueText, String(site.candidate_native_value), `${fragment.key} value`);
        assert.equal(fragment.dynamicField, site.candidate_field, `${fragment.key} field`);
      } else {
        assert.equal(fragment.dynamicValueText, undefined);
      }
    }
  }
});

test('all eight page indexes are unique and all dynamic inserts have mapped values', () => {
  assert.deepEqual(NATIVE_WORK_PAGE_GUIDES.map(({ index }) => index), [0, 1, 2, 3, 4, 5, 6, 7]);
  for (const guide of NATIVE_WORK_PAGE_GUIDES) {
    assert.ok(guide.title);
    assert.ok(guide.fragments.length > 0);
    for (const fragment of guide.fragments) {
      assert.ok(fragment.key.startsWith('helpw'));
      assert.equal(typeof fragment.text, 'string');
      assert.equal(typeof fragment.dynamicValueAfter, 'boolean');
      if (fragment.dynamicValueAfter) assert.match(fragment.dynamicValueText, /^\d+(?:\.\d+)?$/);
    }
  }
});

test('raw dynamic-help sites resolve through dns static fields to initialized native values', () => {
  assert.equal(dynamicEvidence.status, 'PASS_DYNAMIC_HELP_FIELDS_AND_VALUES_RESOLVED');
  assert.equal(dynamicEvidence.method.instruction_window_complete, true);
  assert.equal(dynamicEvidence.method.native_body_sha256, '9228a04a0930386817a1359762fb1411db954d27479dd44c68f04e6acbb2cc3b');
  assert.equal(dynamicEvidence.dynamic_sites.length, 9);
  assert.equal(dynamicEvidence.base_resolution.status, 'RESOLVED_DNS_STATIC_FIELDS');
  assert.equal(dynamicEvidence.dynamic_sites.every(({ candidate_native_value, field_match_confidence }) =>
    typeof candidate_native_value === 'number' && field_match_confidence === 'resolved-dns-static-field'), true);
  assert.equal(NATIVE_WORK_PAGE_GUIDES.flatMap(({ fragments }) => fragments).filter(({ dynamicValueAfter }) => dynamicValueAfter).length, 9);
});
