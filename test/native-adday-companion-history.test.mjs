import test from 'node:test';
import assert from 'node:assert/strict';

import { nativeArchivePersonalHistoryRecord, projectNativeDeadPersonArchive } from '../src/native-archive-view.mjs';
import { nativePersonHistoryDisplay } from '../src/native-history-display.mjs';
import { decodeNativeSaveDirectory, encodeNativeSaveDirectory } from '../scripts/native_save_format.mjs';

const people = [
  { id: 1, namel: '雲', namef: '青' },
  { id: 2, namel: '陸', namef: '知遠' },
];

function historyRecord(eventId, values) {
  const payload = [eventId, ...values];
  return {
    eventId,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第11年',
    nativeYearKnown: true,
    nativeYear: 11,
    payloadOffset: 1,
    payload,
    nativeInputPayload: [11, ...payload],
  };
}

test('native adday events 103, 104, 107, 108 and 109 render their confirmed segments', () => {
  const cases = [
    [103, [1, 2], [
      '第11年 ', '雲青', '長期冷落道侶', '陸知遠', '，', '陸知遠', '提出了解除道侶契約。',
    ]],
    [104, [1, 2], [
      '第11年 ', '雲青', '長期冷落道侶', '陸知遠', '，', '陸知遠', '提出了解除道侶契約。',
      '雲青', '心中隱隱後悔',
    ]],
    [107, [], ['第11年 在遊歷時得到了一枚訊息不明的蛋']],
    [108, [1], [
      '第11年 ', '雲青', '儲物袋裡的蛋竟然孵化出了一隻幼龍。它對', '雲青',
      '頗為依戀，主動簽訂了主僕契約',
    ]],
    [109, [1], [
      '第11年 ', '雲青', '儲物袋裡的蛋竟然孵化出了一隻雛鳳。它對', '雲青',
      '頗為依戀，主動簽訂了主僕契約',
    ]],
  ];

  for (const [eventId, payload, segments] of cases) {
    const display = nativePersonHistoryDisplay(historyRecord(eventId, payload), { people });
    assert.deepEqual(display?.segments, segments, `event ${eventId}`);
    assert.equal(display?.text, segments.join(''), `event ${eventId} text`);
    assert.equal(display?.yearSource, 'native-root-ints-year-cache', `event ${eventId} year provenance`);
  }
});

test('native adday personal-history renderers reject mismatched payload copies', () => {
  const record = historyRecord(108, [1]);
  assert.equal(nativePersonHistoryDisplay({ ...record, nativeInputPayload: [11, 109, 1] }, { people }), null);
  assert.equal(nativePersonHistoryDisplay({ ...record, payload: [108, -1] }, { people }), null);
  assert.equal(nativePersonHistoryDisplay({ ...record, nativeYear: null }, { people }), null);
});

test('native persons_log rows decode for adday companion history without altering save rows', () => {
  const rows = [
    { re: [1, 11, 103, 1, 2] },
    { re: [2, 11, 104, 1, 2] },
    { re: [1, 11, 107] },
    { re: [1, 11, 108, 1] },
    { re: [1, 11, 109, 1] },
  ];
  const displays = rows.map((row) => nativePersonHistoryDisplay(nativeArchivePersonalHistoryRecord(row), { people }));
  assert.deepEqual(displays.map((display) => display?.eventId), [103, 104, 107, 108, 109]);
  assert.deepEqual(rows.map((row) => row.re), [
    [1, 11, 103, 1, 2], [2, 11, 104, 1, 2], [1, 11, 107], [1, 11, 108, 1], [1, 11, 109, 1],
  ]);
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [3, 11, 103, 1, 2] }), null,
    'event 103/104 rows must belong to one of their participant IDs');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [2, 11, 108, 1] }), null,
    'event 108/109 rows must be owned by the source person stored in list[2]');
  assert.equal(nativeArchivePersonalHistoryRecord({ re: [1, 11, 107, 1] }), null,
    'event 107 history has no payload after its event code');
});

test('native archive exports confirmed event 103–109 writer tails in captured order', () => {
  const archive = { persons_log: { format: 're-envelope', records: [], recordEncodings: [] } };
  const event = (eventId, payload, sequence) => ({
    ...historyRecord(eventId, payload),
    nativeHistorySequence: sequence,
  });
  const projection = projectNativeDeadPersonArchive(archive, {
    disciples: [
      { id: 1, nativeHistoryEvents: [
        event(103, [1, 2], 0), event(104, [1, 2], 1), event(107, [], 2),
        event(108, [1], 3), event(109, [1], 4),
      ] },
      { id: 2, nativeHistoryEvents: [event(103, [1, 2], 5), event(104, [1, 2], 6)] },
    ],
  });

  assert.deepEqual(projection.archive.persons_log.records, [
    { re: [1, 11, 103, 1, 2] },
    { re: [1, 11, 104, 1, 2] },
    { re: [1, 11, 107] },
    { re: [1, 11, 108, 1] },
    { re: [1, 11, 109, 1] },
    { re: [2, 11, 103, 1, 2] },
    { re: [2, 11, 104, 1, 2] },
  ]);
  assert.deepEqual([...projection.projectedPersonalHistoryRows], [
    '0:0', '0:1', '0:2', '0:3', '0:4', '1:0', '1:1',
  ]);
  assert.deepEqual([...projection.skippedPersonalHistoryRows], []);
  assert.deepEqual(archive.persons_log.records, []);

  const saveId = 'ab12345678-90ab-cdef-1234-567890abcdef';
  const files = encodeNativeSaveDirectory({ tables: projection.archive, maps: {} }, saveId);
  const roundTrip = decodeNativeSaveDirectory(files, saveId);
  assert.deepEqual(roundTrip.tables.persons_log.records, projection.archive.persons_log.records,
    'companion history rows survive native save serialization unchanged');
});
