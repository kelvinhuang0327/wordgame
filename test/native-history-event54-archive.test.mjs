import test from 'node:test';
import assert from 'node:assert/strict';

import {
  nativeArchiveHistoryHeader,
  nativeArchivePersonalHistoryRecord,
} from '../src/native-archive-view.mjs';
import { nativePersonHistoryDisplay } from '../src/native-history-display.mjs';

test('projects and renders the confirmed event-54 archive tail in formatter order', () => {
  const source = { re: [42, 8, 54, 5, 901] };
  const header = nativeArchiveHistoryHeader(source);
  assert.deepEqual(header.tailPayload, [5, 901]);
  assert.deepEqual(header.personalFormatterResourceBindings.map(({ key }) => key), [
    'event0', 'event1', 'eventt540', 'fami', 'de', 'info', 'eventt541',
  ]);

  const record = nativeArchivePersonalHistoryRecord(source);
  assert.deepEqual(record.nativeInputPayload, [8, 54, 5, 901]);
  assert.deepEqual(record.payload, [54, 5, 901]);
  assert.equal(record.familyCode, 5);
  assert.equal(record.personId, 901);

  const display = nativePersonHistoryDisplay(record, {
    people: [{ id: 901, name: 'guest' }],
  });
  assert.deepEqual(display.segments, [
    '第8年 在搶奪秘境機緣時和萬劍山的',
    'guest',
    '發生衝突，兩人結下了仇怨',
  ]);
  assert.equal(display.text, '第8年 在搶奪秘境機緣時和萬劍山的guest發生衝突，兩人結下了仇怨');
});

test('keeps unsupported event-54 tails and unknown events uninterpreted', () => {
  const extraTail = { re: [42, 8, 54, 5, 901, 77] };
  const unknownEvent = { re: [42, 8, 999, 11, 12] };

  assert.deepEqual(nativeArchiveHistoryHeader(extraTail).tailPayload, [5, 901, 77]);
  assert.equal(nativeArchivePersonalHistoryRecord(extraTail), null);
  assert.deepEqual(nativeArchiveHistoryHeader(unknownEvent).tailPayload, [11, 12]);
  assert.deepEqual(nativeArchiveHistoryHeader(unknownEvent).personalFormatterResourceBindings, []);
  assert.equal(nativeArchivePersonalHistoryRecord(unknownEvent), null);
});
