import test from 'node:test';
import assert from 'node:assert/strict';

import {
  nativeArchiveHistoryHeader,
  nativeArchivePersonalHistoryRecord,
} from '../src/native-archive-view.mjs';
import { nativePersonHistoryDisplay } from '../src/native-history-display.mjs';

test('projects and renders the confirmed event-56 archive tail in native token order', () => {
  const source = { re: [42, 8, 56, 100, 5, 200] };
  const header = nativeArchiveHistoryHeader(source);
  assert.deepEqual(header.tailPayload, [100, 5, 200]);
  assert.deepEqual(header.personalFormatterResourceBindings.map(({ key }) => key), [
    'event0', 'event1', 'name', 'eventt560', 'fami', 'de', 'info', 'eventt561',
  ]);

  const record = nativeArchivePersonalHistoryRecord(source);
  assert.deepEqual(record.payload, [56, 100, 5, 200]);
  assert.deepEqual(record.nativeInputPayload, [8, 56, 100, 5, 200]);
  assert.equal(record.victimPersonId, 100);
  assert.equal(record.attackerFamilyCode, 5);
  assert.equal(record.attackerPersonId, 200);

  const display = nativePersonHistoryDisplay(record, {
    people: [
      { id: 100, name: 'victim' },
      { id: 200, name: 'attacker' },
    ],
  });
  assert.deepEqual(display.segments, [
    '第8年 ',
    'victim',
    '被萬劍山的',
    'attacker',
    '設計陷害，身受重傷',
  ]);
  assert.equal(display.text, '第8年 victim被萬劍山的attacker設計陷害，身受重傷');
});

test('keeps unsupported event-56 tails and unknown events uninterpreted', () => {
  const extraTail = { re: [42, 8, 56, 100, 5, 200, 77] };
  const unknownEvent = { re: [42, 8, 999, 11, 12] };

  assert.deepEqual(nativeArchiveHistoryHeader(extraTail).tailPayload, [100, 5, 200, 77]);
  assert.equal(nativeArchivePersonalHistoryRecord(extraTail), null);
  assert.deepEqual(nativeArchiveHistoryHeader(unknownEvent).tailPayload, [11, 12]);
  assert.deepEqual(nativeArchiveHistoryHeader(unknownEvent).personalFormatterResourceBindings, []);
  assert.equal(nativeArchivePersonalHistoryRecord(unknownEvent), null);
});
