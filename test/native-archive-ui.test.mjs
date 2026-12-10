import test from 'node:test';
import assert from 'node:assert/strict';

import { createGame, SAVE_KEY } from '../src/game.mjs';

const handlers = new Map();
const documentHandlers = new Map();
let nativeArchiveReadCount = 0;
let nativeArchiveReadGate = null;
let downloadedBlob = null;
let failNextDatabaseWrite = false;
const app = {
  innerHTML: '',
  querySelector() { return null; },
  addEventListener(type, handler) { handlers.set(type, handler); },
};
const toast = { textContent: '', className: '' };
const game = createGame('封存查閱測試');
game.nativeImportMetadata = { archiveStored: true, deadPeopleAvailable: 1, historyRecordsAvailable: 1 };
const archive = {
  livepersons_n_value: {
    records: [
      { id: 888, namel: '青', namef: '衡', _onstar: true, _fami: 3, equip: [-1, -1, -1, -1, -1] },
      { id: 999, namel: '新', namef: '弟子', _onstar: false, _fami: 0, _feel: 0, _level_s: 2, onchange: false, equip: [-1, -1, -1, -1, -1] },
    ],
  },
  deadpersons_n_value: {
    records: [{
      id: 777,
      namel: '玄',
      namef: '鈴',
      _level_l: 1,
      _level_s: 2,
      _age: 88,
      eventnum: 64,
      _live: false,
      _leave: false,
      _fly: false,
      equip: [1, 2, 3, 4, 5],
    }],
  },
  equips0_n_value: { records: [{ id: 31, _owner: 888, sourceRevision: 'original' }] },
  persons_log: { records: [
    { re: [777, 1234, 125, 3, 888] },
    { re: [777, 1234, 19, 888] },
    { re: [777, 1234, 20] },
    { re: [999, 1234, 51, 24, 888] },
    { re: [888, 1234, 52, 888, 999] },
    { re: [777, 1234, 91, 888, 18, 999] },
    { re: [777, 1234, 92, 888, 17, 999] },
    { re: [777, 1234, 23] },
    { re: [777, 1234, 21, 1, 2] },
    { re: [777, 1234, 22, 2, 1] },
  ] },
};
for (const person of game.disciples) {
  const source = { id: person.id, _live: true, equip: [-1, -1, -1, -1, -1] };
  person.nativeImportedRecord = { ...source };
  archive.livepersons_n_value.records.push(source);
}

const storeValues = new Map([
  ['saves', { version: 23, savedAt: 1, serialized: JSON.stringify(game) }],
  ['native-archive', { version: 1, serialized: JSON.stringify(archive) }],
]);

const database = {
  objectStoreNames: { contains: () => true },
  transaction(storeName, mode) {
    const name = Array.isArray(storeName) ? storeName[0] : storeName;
    const expectedWrites = Array.isArray(storeName) ? storeName.length : 1;
    const failThisTransaction = mode === 'readwrite' && failNextDatabaseWrite;
    if (failThisTransaction) failNextDatabaseWrite = false;
    const stagedWrites = [];
    let settled = false;
    const transaction = {
      objectStore(requestedName) {
        const store = requestedName ?? name;
        return {
          get(key) {
            if (store === 'native-archive') nativeArchiveReadCount += 1;
            const request = { result: storeValues.get(store) ?? null };
            const gate = store === 'native-archive' ? nativeArchiveReadGate : null;
            if (gate) nativeArchiveReadGate = null;
            queueMicrotask(async () => {
              if (gate) {
                gate.enter();
                await gate.releasePromise;
              }
              request.onsuccess?.();
            });
            return request;
          },
          put(record) {
            stagedWrites.push([store, record]);
            if (stagedWrites.length !== expectedWrites || settled) return;
            settled = true;
            queueMicrotask(() => {
              if (failThisTransaction) {
                transaction.onabort?.();
                return;
              }
              for (const [targetStore, value] of stagedWrites) storeValues.set(targetStore, value);
              transaction.oncomplete?.();
            });
          },
        };
      },
    };
    return transaction;
  },
};

globalThis.indexedDB = {
  open() {
    const request = { result: database };
    queueMicrotask(() => request.onsuccess?.());
    return request;
  },
};
globalThis.localStorage = {
  getItem(key) { return key === SAVE_KEY ? JSON.stringify(game) : null; },
  setItem() {},
};
globalThis.document = {
  createElement(tag) {
    if (tag !== 'a') return null;
    return { click() {} };
  },
  querySelector(selector) {
    if (selector === '#app') return app;
    if (selector === '#toast') return toast;
    return null;
  },
  addEventListener(type, handler) { documentHandlers.set(type, handler); },
};
globalThis.URL.createObjectURL = (blob) => {
  downloadedBlob = blob;
  return 'blob:native-archive-test';
};
globalThis.URL.revokeObjectURL = () => {};

await import('../src/main.mjs');
await new Promise((resolve) => setTimeout(resolve, 0));

test('renders searchable native dead-person fields from IndexedDB without adding them to the playable roster', async () => {
  assert.match(app.innerHTML, /封存查閱測試/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-open', view: 'deadPeople' } }) } });

  assert.match(app.innerHTML, /玄鈴/);
  assert.match(app.innerHTML, /deadpersons_n_value/);
  assert.match(app.innerHTML, /唯讀/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-select', index: '0' } }) } });
  assert.match(app.innerHTML, /<dt>equip<\/dt>/);
  assert.match(app.innerHTML, /\[1, 2, 3, 4, 5\]/);
  assert.equal(storeValues.get('saves').serialized.includes('玄鈴'), false,
    'archive records stay outside the active gameplay save');
});

test('renders native history payloads as raw numeric arrays and supports numeric search', async () => {
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-kind', view: 'history' } }) } });
  assert.match(app.innerHTML, /persons_log/);
  assert.match(app.innerHTML, /第1234年 因道侶青衡★被逐出師門，心境動搖，突破成功率-5%/);
  assert.match(app.innerHTML, /第1234年 成功飛升到了上界/);
  assert.match(app.innerHTML, /第1234年 衝擊築基三階失敗/);
  assert.match(app.innerHTML, /第1234年 成功突破到金丹中期/);
  assert.match(app.innerHTML, /記事列格式已確認・人物 ID #777・原生年份 1234・事件碼 #125・formatter 段落已重建/);
  assert.match(app.innerHTML, /個人 formatter 鍵 event0、event1、eventt1250、eventt1251/);
  assert.match(app.innerHTML, /eventt 文字候選 2 段/);

  await handlers.get('submit')({
    target: { id: 'native-archive-search', querySelector: () => ({ value: '777' }) },
    preventDefault() {},
  });
  assert.match(app.innerHTML, /顯示 8 \/ 8 筆/);
  assert.match(app.innerHTML, /第1234年 因道侶青衡★被逐出師門，心境動搖，突破成功率-5%/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-select', index: '0' } }) } });
  assert.match(app.innerHTML, /原生記事列・人物 ID #777/);
  assert.match(app.innerHTML, /person\.history formatter 輸入：\[1234, 125, 3, 888\]/);
  assert.match(app.innerHTML, /777, 1234, 125, 3, 888/);
  assert.match(app.innerHTML, /person\.addhistory 會從 root\.ints\[&quot;year&quot;\] 讀取年份/);
  assert.match(app.innerHTML, /記事列只有年份，不含月份或旬/);
  assert.match(app.innerHTML, /native-person-history-year-analysis\.json/);
  assert.match(app.innerHTML, /persons_log\.sa/);
  assert.match(app.innerHTML, /記事列格式已確認/);
  assert.match(app.innerHTML, /個人 formatter 已確認資源鍵 4 個/);
  assert.match(app.innerHTML, /下列 infohistory\.re 分支鍵可對應此列事件/);
  assert.match(app.innerHTML, /eventt1251/);
  assert.match(app.innerHTML, /eventt 文字欄位候選 2 段/);
  assert.match(app.innerHTML, /eventt1250/);
  assert.match(app.innerHTML, /其餘仍是資源候選/);
  assert.ok(app.innerHTML.includes('依欄位名稱 eventt＋事件碼＋variant 數字篩選'));
  assert.match(app.innerHTML, /被逐出師門，心境動搖，突破成功率-5%/);
  assert.match(app.innerHTML, /事件呼叫前年份刷新時機與原生版面仍待比對/);
  assert.match(app.innerHTML, /person\.addhistory 把同一個帶年份的 payload 加入 person\.history/);

  await handlers.get('submit')({
    target: { id: 'native-archive-search', querySelector: () => ({ value: '青衡' }) },
    preventDefault() {},
  });
  assert.match(app.innerHTML, /顯示 6 \/ 6 筆/);
  assert.match(app.innerHTML, /第1234年 因道侶青衡★被逐出師門，心境動搖，突破成功率-5%/,
    'history search includes the reconstructed text resolved through livepersons_n_value');
  assert.match(app.innerHTML, /第1234年 24歲，拜入青衡★門下/);
  assert.match(app.innerHTML, /第1234年 名叫新弟子的年輕人聲稱自己曾受青衡★的恩惠，拜入了他的門下/);
});

test('renders native personal death-fly events 19 and 20 in the archived history detail', async () => {
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-open', view: 'history' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-select', index: '1' } }) } });
  assert.match(app.innerHTML, /第1234年 儲物袋裡的法寶被傳給了他的首徒青衡★/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-select', index: '2' } }) } });
  assert.match(app.innerHTML, /第1234年 由於沒有弟子，儲物袋的法寶被送入宗門公庫/);
});

test('renders accepted event-51/52 personal-history rows from the archived native log', async () => {
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-open', view: 'history' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-select', index: '3' } }) } });
  assert.match(app.innerHTML, /第1234年 24歲，拜入青衡★門下/);
  assert.match(app.innerHTML, /person\.history formatter 輸入：\[1234, 51, 24, 888\]/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-select', index: '4' } }) } });
  assert.match(app.innerHTML, /第1234年 名叫新弟子的年輕人聲稱自己曾受青衡★的恩惠，拜入了他的門下/);
  assert.match(app.innerHTML, /person\.history formatter 輸入：\[1234, 52, 888, 999\]/);
});

test('renders native event-91/92 personal-history rows with source, partner, and tag tokens resolved', async () => {
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-open', view: 'history' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-select', index: '5' } }) } });
  assert.match(app.innerHTML, /第1234年 青衡★百年不得突破，心魔橫生，竟意圖殺夫證道，在殺死了自己的道侶新弟子後，強行突破了一個境界/);
  assert.match(app.innerHTML, /person\.history formatter 輸入：\[1234, 91, 888, 18, 999\]/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-select', index: '6' } }) } });
  assert.match(app.innerHTML, /第1234年 青衡★百年不得突破，心魔橫生，竟意圖殺妻證道，在殺死了自己的道侶新弟子後，神志漸回，舉目而望，萬念俱灰，自斷心脈而死/);
  assert.match(app.innerHTML, /person\.history formatter 輸入：\[1234, 92, 888, 17, 999\]/);
  assert.match(app.innerHTML, /個人 formatter 已確認資源鍵 8 個/);
  assert.match(app.innerHTML, /<code>name<\/code><span>事件 92 分支將 list\[2\]、list\[4\] 組成 name\{ID\}・name/);
  assert.match(app.innerHTML, /<code>tag<\/code><span>事件 92 分支將 list\[3\] 組成 tag\{ID\}・tag/);
});

test('renders the verified sect event-12 segments in the chronicle with local-date provenance', async () => {
  game.disciples[0].nativeOnStar = true;
  game.nativeHistoryEvents.push({
    eventId: 12,
    relatedPersonId: 1,
    bookId: 2,
    payload: [12, 1, 2],
    season: '第 5 年 7 月中旬',
  });
  storeValues.set('saves', { version: 23, savedAt: 2, serialized: JSON.stringify(game) });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

  assert.match(app.innerHTML, /原生事件 12/);
  assert.match(app.innerHTML, /本機推演日期・第 5 年 7 月中旬/);
  assert.match(app.innerHTML, /第5年 <\/span><span>季雲岫★<\/span><span>撰寫了<\/span><span>靜水養神訣<\/span>/);
  assert.match(app.innerHTML, /censor 詞表與「\*\*\*」及呼叫路徑已還原；原生丟棄 Replace 回傳值，正常顯示保留原文/);
});

test('shows a local death as an appended archive projection and removes it from the projected live roster', async () => {
  const localDeath = {
    ...game.disciples[0],
    id: 888,
    name: '青衡',
    alive: false,
    nativeOnChange: true,
    attack: 0,
    nativeJob: 0,
    nativeImportedRecord: { id: 888, namel: '青', namef: '衡', _live: true, _age: 77, equip: [31, -1, -1, -1, -1] },
  };
  const relationshipRecipient = {
    ...game.disciples[0],
    id: 999,
    name: '新弟子',
    feel: -10,
    layer: 2,
    nativeOnStar: false,
    nativeImportedRecord: structuredClone(archive.livepersons_n_value.records.find(({ id }) => id === 999)),
    nativeHistoryEvents: [
      {
        eventId: 48,
        relatedPersonId: 999,
        relationCode: 3,
        sourcePersonId: 888,
        nativeYearKnown: true,
        nativeYear: 1234,
        payloadOffset: 1,
        nativeInputPayload: [1234, 48, 3, 888],
        nativeHistorySequence: 0,
        nativeTimeValue: null,
        nativeTimeKnown: false,
        season: '第 1 年 1 月上旬',
      },
      {
        eventId: 47,
        relatedPersonId: 999,
        relationCode: 3,
        sourcePersonId: 888,
        nativeYearKnown: true,
        nativeYear: 1234,
        payloadOffset: 1,
        nativeInputPayload: [1234, 47, 3, 888],
        nativeHistorySequence: 1,
        nativeTimeValue: null,
        nativeTimeKnown: false,
        season: '第 1 年 1 月上旬',
      },
    ],
  };
  archive.persons_log.format = 're-envelope';
  archive.persons_log.recordEncodings = archive.persons_log.records.map(() => 'json-string');
  game.disciples.push(localDeath);
  game.disciples.push(relationshipRecipient);
  game.equipment.push({
    id: game.nextEquipmentId++, categoryId: 0, nativeId: 31, nativeOwner: -1,
    name: '轉交法器', kind: '髮冠', attack: 0, hp: 0,
  });
  const facePerson = game.disciples[0];
  const queuedFaceVector = Array(22).fill(0);
  queuedFaceVector[0] = facePerson.id;
  queuedFaceVector[1] = 3;
  queuedFaceVector[11] = 34;
  queuedFaceVector[12] = 63;
  queuedFaceVector[14] = 20;
  queuedFaceVector[15] = 20;
  queuedFaceVector[17] = 20;
  queuedFaceVector[18] = 20;
  queuedFaceVector[20] = 20;
  queuedFaceVector[21] = 20;
  facePerson.sexCode = 3;
  facePerson.nativeAppearance = queuedFaceVector;
  facePerson.nativeFaceSaveQueued = true;
  game.nativeFaceSaveQueue = [{ personId: facePerson.id, vector: queuedFaceVector }];
  archive.persons_face = { format: 'bare-json-sequence', records: [], recordEncodings: [] };
  storeValues.set('native-archive', { version: 1, serialized: JSON.stringify(archive) });
  game.nativeDeadPersonIds = [888];
  storeValues.set('saves', { version: 23, savedAt: 3, serialized: JSON.stringify(game) });

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-open', view: 'deadPeople' } }) } });

  assert.match(app.innerHTML, /原生資料與本機投影/);
  assert.match(app.innerHTML, /本機死亡狀態投影/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-select', index: '1' } }) } });
  assert.match(app.innerHTML, /原生逝者・ID 888/);
  assert.match(app.innerHTML, /本機投影/);
  assert.match(app.innerHTML, /equip 五槽清空/);
  assert.match(app.innerHTML, /_live/);
  assert.match(app.innerHTML, /onchange/);
  assert.equal(JSON.parse(storeValues.get('native-archive').serialized).deadpersons_n_value.records.length, 1,
    'the imported IndexedDB archive remains unchanged while the page renders a derived copy');
  assert.equal(JSON.parse(storeValues.get('native-archive').serialized).livepersons_n_value.records.length, 6);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-export' } }) } });
  const exported = JSON.parse(await downloadedBlob.text());
  assert.deepEqual(exported.deadpersons_n_value.records.at(-1).equip, [-1, -1, -1, -1, -1]);
  assert.deepEqual(exported.equips0_n_value.records, [{ id: 31, _owner: -1, sourceRevision: 'original' }]);
  assert.deepEqual(exported.livepersons_n_value.records.find(({ id }) => id === 999), {
    id: 999, namel: '新', namef: '弟子', _onstar: false, _fami: 0, _feel: -10, _level_s: 2, onchange: true,
    equip: [-1, -1, -1, -1, -1],
  }, 'the exported copy projects the verified relationship field update for a surviving person');
  assert.deepEqual(JSON.parse(storeValues.get('native-archive').serialized).equips0_n_value.records, [
    { id: 31, _owner: 888, sourceRevision: 'original' },
  ], 'native archive download projects owner transfer without mutating IndexedDB source data');
  assert.deepEqual(JSON.parse(storeValues.get('native-archive').serialized).livepersons_n_value.records.find(({ id }) => id === 999), {
    id: 999, namel: '新', namef: '弟子', _onstar: false, _fami: 0, _feel: 0, _level_s: 2, onchange: false,
    equip: [-1, -1, -1, -1, -1],
  }, 'relationship projections do not mutate the IndexedDB archive row');
  assert.match(toast.textContent, /1 位死亡關係對象欄位已投影/);
  assert.match(toast.textContent, /1 件法器持有人/);

  const originalFetch = globalThis.fetch;
  let exportRequest;
  downloadedBlob = null;
  globalThis.fetch = async () => ({ ok: false, json: async () => ({ message: 'test export failure' }) });
  try {
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-save-zip-export' } }) } });
  } finally {
    globalThis.fetch = originalFetch;
  }
  const failedExportGame = JSON.parse(storeValues.get('saves').serialized);
  assert.deepEqual(failedExportGame.nativeDeadPersonIds, [888],
    'a failed ZIP request leaves the death queue pending');
  assert.equal(failedExportGame.nativeFaceSaveQueue.length, 1,
    'a failed ZIP request leaves the face queue pending');
  assert.equal(JSON.parse(storeValues.get('native-archive').serialized).deadpersons_n_value.records.length, 1,
    'a failed ZIP request does not advance the saved archive baseline');

  globalThis.fetch = async (url, options) => {
    assert.equal(url, '/api/native-save/export');
    exportRequest = JSON.parse(options.body);
    return {
      ok: true,
      headers: { get: (name) => name === 'X-Native-Save-File-Count' ? '30' : null },
      blob: async () => new Blob(['zip-content'], { type: 'application/zip' }),
    };
  };
  failNextDatabaseWrite = true;
  try {
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-save-zip-export' } }) } });
  } finally {
    globalThis.fetch = originalFetch;
  }
  const failedPersistGame = JSON.parse(storeValues.get('saves').serialized);
  assert.deepEqual(failedPersistGame.nativeDeadPersonIds, [888],
    'a failed local persistence transaction leaves the death queue pending');
  assert.equal(failedPersistGame.nativeFaceSaveQueue.length, 1,
    'a failed local persistence transaction leaves the face queue pending');
  assert.equal(JSON.parse(storeValues.get('native-archive').serialized).deadpersons_n_value.records.length, 1,
    'a failed local persistence transaction leaves the archive baseline unchanged');
  assert.match(toast.textContent, /ZIP 已匯出，但瀏覽器未能同步本機封存/);

  globalThis.fetch = async (url, options) => {
    assert.equal(url, '/api/native-save/export');
    exportRequest = JSON.parse(options.body);
    return {
      ok: true,
      headers: { get: (name) => name === 'X-Native-Save-File-Count' ? '30' : null },
      blob: async () => new Blob(['zip-content'], { type: 'application/zip' }),
    };
  };
  try {
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-save-zip-export' } }) } });
    const flushedGame = JSON.parse(storeValues.get('saves').serialized);
    const flushedArchive = JSON.parse(storeValues.get('native-archive').serialized);
    assert.deepEqual(flushedGame.nativeDeadPersonIds, [],
      'a successful native ZIP save clears the death queue in the persisted game state');
    assert.deepEqual(flushedGame.nativeFaceSaveQueue, [],
      'a successful native ZIP save clears the ordered face queue');
    assert.equal(flushedGame.disciples.find(({ id }) => id === facePerson.id).nativeFaceSaveQueued, false,
      'the compatibility marker clears after its queued face row is flushed');
    assert.equal(flushedArchive.deadpersons_n_value.records.length, 2,
      'the newly written death snapshot becomes the next local archive baseline');
    assert.equal(flushedArchive.persons_face.records.length, 1,
      'the newly written face row becomes the next local archive baseline');
    assert.equal(flushedArchive.persons_log.records.length, 12,
      'the two newly projected personal-history rows become part of the archive baseline');
    assert.equal(flushedGame.disciples.find(({ id }) => id === 999)
      .nativeHistoryEvents.find(({ eventId }) => eventId === 48).nativeImportedArchiveRowIndex, 10,
    'the first writer-order row stays visible locally but is marked archived');
    assert.equal(flushedGame.disciples.find(({ id }) => id === 999)
      .nativeHistoryEvents.find(({ eventId }) => eventId === 47).nativeImportedArchiveRowIndex, 11,
    'the next writer-order row receives the next archive index');

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-save-zip-export' } }) } });
  } finally {
    globalThis.fetch = originalFetch;
  }
  assert.equal(exportRequest.tables.deadpersons_n_value.records.length, 2,
    're-exporting without new queue entries does not append the same death snapshot again');
  assert.equal(exportRequest.tables.persons_face.records.length, 1,
    're-exporting without new face entries does not duplicate the flushed face row');
  assert.equal(exportRequest.tables.persons_log.records.length, 12,
    're-exporting without new personal events does not append the same history rows again');
  assert.equal(exportRequest.tables.deadpersons_n_value.records.at(-1).equip.join(','), '-1,-1,-1,-1,-1');
  assert.deepEqual(exportRequest.tables.persons_log.records.slice(-2).map(({ re }) => re), [
    [999, 1234, 48, 3, 888],
    [999, 1234, 47, 3, 888],
  ], 'the confirmed relationship-history rows are included in native writer order');
  assert.deepEqual(exportRequest.maps, {});
  assert.equal(await downloadedBlob.text(), 'zip-content');
  assert.match(toast.textContent, /30 個原生 \.sa 檔案的 ZIP/);
});

test('blocks native ZIP export when a queued person face cannot be projected', async () => {
  const originalSavedGame = storeValues.get('saves');
  const originalArchive = storeValues.get('native-archive');
  const originalQueue = game.nativeFaceSaveQueue;
  const originalFlags = game.disciples.map((person) => person.nativeFaceSaveQueued);
  const archiveWithFaceTable = JSON.parse(originalArchive.serialized);
  archiveWithFaceTable.persons_face = {
    format: 'bare-json-sequence', records: [{ re: [888, 4] }], recordEncodings: ['unknown'],
  };
  game.disciples.forEach((person) => { person.nativeFaceSaveQueued = false; });
  game.nativeFaceSaveQueue = [{
    personId: 888,
    serializationStatus: 'unresolved-native-face-vector-json',
    rawVector: [888, 4],
  }];
  storeValues.set('saves', { ...originalSavedGame, serialized: JSON.stringify(game) });
  storeValues.set('native-archive', { ...originalArchive, serialized: JSON.stringify(archiveWithFaceTable) });

  const originalFetch = globalThis.fetch;
  const originalSetItem = globalThis.localStorage.setItem;
  let exportRequests = 0;
  let reloadedSnapshot = null;
  globalThis.fetch = async () => {
    exportRequests += 1;
    throw new Error('fetch should not run when a queued face is skipped');
  };
  globalThis.localStorage.setItem = (key, value) => {
    if (key === SAVE_KEY) reloadedSnapshot = value;
  };
  downloadedBlob = null;
  let exportNotice = '';
  try {
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'save' } }) } });
    assert.deepEqual(JSON.parse(reloadedSnapshot).nativeFaceSaveQueue, game.nativeFaceSaveQueue,
      'the reloaded app state retains its pending face queue');
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-save-zip-export' } }) } });
    exportNotice = toast.textContent;
  } finally {
    globalThis.fetch = originalFetch;
    globalThis.localStorage.setItem = originalSetItem;
    storeValues.set('saves', originalSavedGame);
    storeValues.set('native-archive', originalArchive);
    if (originalQueue === undefined) delete game.nativeFaceSaveQueue;
    else game.nativeFaceSaveQueue = originalQueue;
    game.disciples.forEach((person, index) => {
      if (originalFlags[index] === undefined) delete person.nativeFaceSaveQueued;
      else person.nativeFaceSaveQueued = originalFlags[index];
    });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }

  assert.equal(exportRequests, 0, 'an incomplete face queue never reaches the ZIP export endpoint');
  assert.equal(downloadedBlob, null, 'the UI does not download an incomplete native archive');
  assert.match(exportNotice, /原生存檔 ZIP 未匯出/);
  assert.match(exportNotice, /1 筆已排入的人物外觀無法/);
});

test('blocks native ZIP export when known equipment slots lack native source rows', async () => {
  const originalArchive = storeValues.get('native-archive');
  const archiveWithoutEquipmentSlots = JSON.parse(originalArchive.serialized);
  for (const row of archiveWithoutEquipmentSlots.livepersons_n_value.records) delete row.equip;
  storeValues.set('native-archive', {
    ...originalArchive,
    serialized: JSON.stringify(archiveWithoutEquipmentSlots),
  });
  const originalFetch = globalThis.fetch;
  let exportRequests = 0;
  globalThis.fetch = async () => {
    exportRequests += 1;
    throw new Error('fetch should not run when equipment slots are skipped');
  };
  downloadedBlob = null;
  let exportNotice = '';
  try {
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-save-zip-export' } }) } });
    exportNotice = toast.textContent;
  } finally {
    globalThis.fetch = originalFetch;
    storeValues.set('native-archive', originalArchive);
  }

  assert.equal(exportRequests, 0, 'known equipment slots without source rows never reach the ZIP endpoint');
  assert.equal(downloadedBlob, null, 'the UI does not download an archive that omits known equipment slots');
  assert.match(exportNotice, /原生存檔 ZIP 未匯出/);
  assert.match(exportNotice, /現存人物裝備槽 \d+ 項/);
});

test('renders the REA-verified event-71 personal-history child name in the archive UI', async () => {
  const archived = JSON.parse(storeValues.get('native-archive').serialized);
  const event71Index = archived.persons_log.records.length;
  archived.persons_log.records.push({ re: [777, 1234, 71, 777, 999] });
  archived.persons_log.records.push({ re: [999, 1234, 87, 2, 777] });
  storeValues.set('native-archive', { version: 1, serialized: JSON.stringify(archived) });

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-open', view: 'history' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-select', index: String(event71Index) } }) } });

  assert.match(app.innerHTML, /第1234年 失踪多年之後，突然回到了宗門並產下一子新弟子/);
  assert.match(app.innerHTML, /person\.history formatter 輸入：\[1234, 71, 777, 999\]/);
  assert.match(app.innerHTML, /eventt710/);
  assert.match(app.innerHTML, /事件 71 個人記事第二段以 info\{list\[3\]\} 查詢子嗣姓名/);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-select', index: String(event71Index + 1) } }) } });
  assert.match(app.innerHTML, /原生記事列・人物 ID #999/);
  assert.match(app.innerHTML, /person\.history formatter 輸入：\[1234, 87, 2, 777\]/);
  assert.match(app.innerHTML, /第1234年 在宗門內出生/);
  assert.match(app.innerHTML, /ieventt870/);
});

test('renders the REA-verified event-70 personal-history names and captured year in the archive UI', async () => {
  const archived = JSON.parse(storeValues.get('native-archive').serialized);
  const rowIndex = archived.persons_log.records.length;
  archived.persons_log.records.push({ re: [888, 1234, 70, 999, 888] });
  storeValues.set('native-archive', { version: 1, serialized: JSON.stringify(archived) });

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-open', view: 'history' } }) } });
  await handlers.get('click')({
    target: { closest: () => ({ dataset: { action: 'native-archive-select', index: String(rowIndex) } }) },
  });

  assert.match(app.innerHTML, /第1234年 新弟子竟在魔域遇到了宗門失踪已久的弟子青衡並將之帶回/);
  assert.match(app.innerHTML, /person\.history formatter 輸入：\[1234, 70, 999, 888\]/);
  assert.match(app.innerHTML, /個人 formatter 已確認資源鍵 6 個/);
  assert.match(app.innerHTML, /事件 70 個人記事以 list\[2\] 組成候選弟子姓名/);
  assert.match(app.innerHTML, /事件 70 個人記事以 list\[3\] 組成原離宗弟子姓名/);
});

test('removes replaced and expired JSON backup actions without losing keyboard focus', async () => {
  const originalSavedGame = storeValues.get('saves');
  const originalArchive = storeValues.get('native-archive');
  const originalFetch = globalThis.fetch;
  const originalSetItem = globalThis.localStorage.setItem;
  const originalSetTimeout = globalThis.setTimeout;
  const originalClearTimeout = globalThis.clearTimeout;
  const originalGetComputedStyle = globalThis.getComputedStyle;
  const originalActiveElement = Object.getOwnPropertyDescriptor(document, 'activeElement');
  const originalCreateElement = document.createElement;
  const originalQuerySelector = document.querySelector;
  const originalToastText = Object.getOwnPropertyDescriptor(toast, 'textContent');
  const originalToastQuery = Object.getOwnPropertyDescriptor(toast, 'querySelector');
  const originalToastAppend = Object.getOwnPropertyDescriptor(toast, 'append');
  const originalToastChildren = Object.getOwnPropertyDescriptor(toast, 'children');
  const originalToastClassName = toast.className;
  const originalToastTextValue = toast.textContent;
  const originalToastMethodNames = Object.getOwnPropertyNames(toast);
  const timers = [];
  const children = [];
  const body = {};
  const settingsControl = {
    disabled: false,
    getClientRects: () => [{}],
    focus: () => { document.activeElement = settingsControl; },
  };
  const externalControl = {};

  Object.defineProperty(toast, 'textContent', {
    configurable: true,
    get: () => toastText,
    set: (value) => {
      toastText = String(value);
      children.length = 0;
      if (document.activeElement?.className === 'toast__action') document.activeElement = body;
    },
  });
  let toastText = originalToastTextValue;
  Object.defineProperty(toast, 'children', { configurable: true, value: children });
  toast.querySelector = (selector) => selector === '.toast__action'
    ? children.find((child) => child.className === 'toast__action') ?? null
    : null;
  toast.append = (...nodes) => { children.push(...nodes.filter((node) => typeof node === 'object')); };
  document.createElement = (tag) => tag === 'button' ? {
    className: '',
    disabled: false,
    remove() {
      const index = children.indexOf(this);
      if (index >= 0) children.splice(index, 1);
      if (document.activeElement === this) document.activeElement = body;
    },
    addEventListener() {},
    focus() { document.activeElement = this; },
  } : originalCreateElement(tag);
  document.querySelector = (selector) => {
    if (selector === '[data-action="native-save-zip-export"]') return settingsControl;
    if (selector === '[data-tab="settings"]') return settingsControl;
    return originalQuerySelector(selector);
  };
  document.activeElement = body;
  globalThis.getComputedStyle = () => ({ visibility: 'visible' });
  globalThis.setTimeout = (callback, delay) => {
    const timer = { callback, delay, cleared: false };
    timers.push(timer);
    return timer;
  };
  globalThis.clearTimeout = (timer) => {
    if (timer && typeof timer === 'object' && 'callback' in timer) timer.cleared = true;
    else originalClearTimeout(timer);
  };

  const archiveWithFaceTable = JSON.parse(originalArchive.serialized);
  archiveWithFaceTable.persons_face = {
    format: 'bare-json-sequence', records: [{ re: [888, 4] }], recordEncodings: ['unknown'],
  };
  const scenarioGame = createGame('備份提示焦點測試');
  scenarioGame.nativeImportMetadata = { archiveStored: true, deadPeopleAvailable: 1, historyRecordsAvailable: 1 };
  for (const person of scenarioGame.disciples) {
    const source = { id: person.id, _live: true, equip: [-1, -1, -1, -1, -1] };
    person.nativeImportedRecord = { ...source };
  }
  scenarioGame.nativeFaceSaveQueue = [{
    personId: 888,
    serializationStatus: 'unresolved-native-face-vector-json',
    rawVector: [888, 4],
  }];
  storeValues.set('saves', { ...originalSavedGame, serialized: JSON.stringify(scenarioGame) });
  storeValues.set('native-archive', { ...originalArchive, serialized: JSON.stringify(archiveWithFaceTable) });
  let exportRequests = 0;
  globalThis.fetch = async () => { exportRequests += 1; throw new Error('ZIP POST is forbidden in this guard test'); };

  try {
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'save' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-save-zip-export' } }) } });
    const firstAction = toast.querySelector('.toast__action');
    assert.ok(firstAction, `the visible warning includes the JSON backup action: ${toast.textContent}`);
    assert.match(toast.className, /toast--visible/);
    assert.equal(exportRequests, 0, 'the blocked export does not POST to the ZIP endpoint');

    firstAction.focus();
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-save-zip-export' } }) } });
    const replacementAction = toast.querySelector('.toast__action');
    assert.ok(replacementAction, 'the replacement warning can show a fresh backup action');
    assert.equal(children.includes(firstAction), false, 'replacing the message removes the old action');
    assert.equal(document.activeElement, settingsControl,
      'replacing a focused action returns focus to the visible export setting');
    assert.equal(exportRequests, 0, 'replacing the warning still makes no ZIP POST');

    document.activeElement = externalControl;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-save-zip-export' } }) } });
    const expiringAction = toast.querySelector('.toast__action');
    assert.ok(expiringAction, 'a new visible warning includes its backup action');
    assert.equal(document.activeElement, externalControl,
      'replacing a message does not steal focus from another control');
    const expiryTimer = timers.at(-1);
    assert.equal(expiryTimer.delay, 10000, 'the actionable warning uses its configured lifetime');

    expiringAction.focus();
    expiryTimer.callback();
    assert.equal(children.includes(expiringAction), false, 'expiry removes the stale backup action');
    assert.equal(toast.className, 'toast', 'expiry hides the warning');
    assert.equal(document.activeElement, settingsControl,
      'expiry returns focus only when it was on the expiring action');
    assert.equal(exportRequests, 0, 'expiry and focus recovery do not POST a ZIP');
  } finally {
    globalThis.fetch = originalFetch;
    globalThis.localStorage.setItem = originalSetItem;
    globalThis.setTimeout = originalSetTimeout;
    globalThis.clearTimeout = originalClearTimeout;
    if (originalGetComputedStyle === undefined) delete globalThis.getComputedStyle;
    else globalThis.getComputedStyle = originalGetComputedStyle;
    document.createElement = originalCreateElement;
    document.querySelector = originalQuerySelector;
    if (originalActiveElement === undefined) delete document.activeElement;
    else Object.defineProperty(document, 'activeElement', originalActiveElement);
    storeValues.set('saves', originalSavedGame);
    storeValues.set('native-archive', originalArchive);
    toast.className = originalToastClassName;
    for (const name of Object.getOwnPropertyNames(toast)) {
      if (!originalToastMethodNames.includes(name)) delete toast[name];
    }
    for (const [name, descriptor] of [
      ['textContent', originalToastText],
      ['querySelector', originalToastQuery],
      ['append', originalToastAppend],
      ['children', originalToastChildren],
    ]) {
      if (descriptor) Object.defineProperty(toast, name, descriptor);
      else delete toast[name];
    }
    if (originalToastText?.writable) toast.textContent = originalToastTextValue;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('offers a JSON game-save backup when ZIP preflight skips event-55 local equipment', async () => {
  const originalSavedGame = storeValues.get('saves');
  const originalArchive = storeValues.get('native-archive');
  const originalFetch = globalThis.fetch;
  const originalGetItem = globalThis.localStorage.getItem;
  const originalCreateElement = document.createElement;
  const originalToastText = Object.getOwnPropertyDescriptor(toast, 'textContent');
  const originalToastQuery = Object.getOwnPropertyDescriptor(toast, 'querySelector');
  const originalToastAppend = Object.getOwnPropertyDescriptor(toast, 'append');
  const originalToastClassName = toast.className;
  const originalToastTextValue = toast.textContent;
  const originalToastMethodNames = Object.getOwnPropertyNames(toast);
  let activeAction = null;
  let exportRequests = 0;
  const scenarioGame = createGame('event55 JSON 備份測試');
  scenarioGame.nativeImportMetadata = { archiveStored: true, deadPeopleAvailable: 1, historyRecordsAvailable: 1 };
  const actor = scenarioGame.disciples[1];
  const target = scenarioGame.disciples[0];
  for (const person of [actor, target]) {
    Object.assign(person, {
      alive: true, fly: false, isPet: false, leave: false, onevent: false, guest: false, fami: 2,
      nativeLevelL: 1, tags: [], friends: [], refriends: [], enemies: [], nativeRelationshipsKnown: true,
      nativePar0Known: true, nativeEnemy0Known: true, nativeEnemyListKnown: true, nativeFriendsKnown: true,
      nativeRefriendsKnown: true, nativeTagsKnown: true, nativeFamiKnown: true, nativeFatherKnown: true,
      nativeMotherKnown: true, nativePartner0Known: true, nativeLiveKnown: true, nativeFlyKnown: true,
      nativeIsPetKnown: true, nativeLeaveKnown: true, nativeOneventKnown: true, nativeGuestKnown: true,
      nativeFlags: [], fatherId: -1, motherId: -1, partner0: -1, enemy0: -1, childrenIds: [],
      nativeHistoryEvents: [],
    });
  }
  actor.sexCode = 3;
  target.sexCode = 4;
  Object.assign(actor, { guest: true, fami: 3, par0: target.id, tags: [13], friends: [target.id], eventNum: 55, eventTime: 0 });
  Object.assign(target, { fami: 2, equipmentIds: Array(5).fill(null), nativeEquipmentSlotsKnown: Array(5).fill(true) });
  scenarioGame.nativeHistoryEvents = [];
  scenarioGame.nativeSaveMaps = { ints: { time: 288, job1: 0, year: 9 }, flags: {}, floats: {}, helps: {} };
  const draws = [0.4, 0.05, 0.3];
  const rng = () => draws.shift() ?? 0.9;
  rng.rangeInt = (minInclusive, maxExclusive) => {
    if (minInclusive === maxExclusive) return minInclusive;
    const width = Math.abs(maxExclusive - minInclusive);
    const offset = Math.floor(Math.min(rng(), 1 - Number.EPSILON) * width);
    return minInclusive < maxExclusive ? minInclusive + offset : minInclusive - offset;
  };
  const { advanceNativeGuestEvent55Expiry, isValidGameSave } = await import('../src/game.mjs');
  const produced = advanceNativeGuestEvent55Expiry(scenarioGame, actor, rng);
  assert.equal(produced.status, 'applied', `the actual event55 producer creates this local equipment/history case: ${JSON.stringify(produced)}`);
  target.nativeHistoryEvents = target.nativeHistoryEvents.filter(({ eventId }) => eventId !== 179);
  for (const person of scenarioGame.disciples) {
    const source = archive.livepersons_n_value.records.find(({ id }) => id === person.id);
    person.nativeImportedRecord = source
      ? structuredClone(source)
      : { id: person.id, _live: true, equip: [-1, -1, -1, -1, -1] };
  }
  assert.ok(target.nativeHistoryEvents.some(({ eventId }) => eventId === 55));
  assert.ok(isValidGameSave(scenarioGame), 'the synthetic producer output is a valid save fixture');
  storeValues.set('saves', { ...originalSavedGame, serialized: JSON.stringify(scenarioGame) });
  globalThis.localStorage.getItem = () => null;

  Object.defineProperty(toast, 'textContent', {
    configurable: true,
    get: () => toastText,
    set: (value) => { toastText = String(value); activeAction = null; },
  });
  let toastText = originalToastTextValue;
  toast.querySelector = (selector) => selector === '.toast__action' ? activeAction : null;
  toast.append = (...nodes) => { activeAction = nodes.find((node) => node?.className === 'toast__action') ?? null; };
  document.createElement = (tag) => tag === 'button' ? {
    className: '',
    addEventListener(type, listener) { if (type === 'click') this.onClick = listener; },
    click() { return this.onClick?.(); },
  } : originalCreateElement(tag);
  globalThis.fetch = async () => { exportRequests += 1; throw new Error('ZIP POST must be blocked by preflight'); };

  try {
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    const beforePreflightSaved = structuredClone(storeValues.get('saves'));
    const beforePreflightArchive = structuredClone(storeValues.get('native-archive'));
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-save-zip-export' } }) } });
    assert.equal(exportRequests, 0, `the failed ZIP preflight sends no export POST: ${toast.textContent}`);
    assert.match(toast.textContent, /現存人物裝備槽 1 項/);
    assert.equal(activeAction?.textContent, '下載 JSON 備份', 'the general projection guard offers a JSON save backup');
    await activeAction.click();

    assert.ok(downloadedBlob, 'activating the backup action creates one JSON download');
    const backup = JSON.parse(await downloadedBlob.text());
    assert.ok(backup.disciples.find(({ id }) => id === target.id)?.nativeHistoryEvents?.some(({ eventId }) => eventId === 55),
      'the downloaded JSON retains event55 history');
    const backedUpGear = backup.equipment.find(({ id }) => id === 20000);
    assert.ok(backedUpGear && (!Object.hasOwn(backedUpGear, 'nativeId') || backedUpGear.nativeId === null),
      'the downloaded JSON retains local equipment without inventing a native identity');
    assert.equal(exportRequests, 0, 'downloading JSON does not retry the ZIP POST');
    assert.deepEqual(storeValues.get('saves'), beforePreflightSaved, 'the ZIP guard and JSON action do not mutate the original IndexedDB game row');
    assert.deepEqual(storeValues.get('native-archive'), beforePreflightArchive, 'the ZIP guard and JSON action do not mutate the original IndexedDB archive row');
  } finally {
    globalThis.fetch = originalFetch;
    globalThis.localStorage.getItem = originalGetItem;
    document.createElement = originalCreateElement;
    storeValues.set('saves', originalSavedGame);
    storeValues.set('native-archive', originalArchive);
    toast.className = originalToastClassName;
    for (const name of Object.getOwnPropertyNames(toast)) {
      if (!originalToastMethodNames.includes(name)) delete toast[name];
    }
    for (const [name, descriptor] of [['textContent', originalToastText], ['querySelector', originalToastQuery], ['append', originalToastAppend]]) {
      if (descriptor) Object.defineProperty(toast, name, descriptor);
      else delete toast[name];
    }
    if (originalToastText?.writable) toast.textContent = originalToastTextValue;
    activeAction = null;
    downloadedBlob = null;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

for (const scenario of [
  {
    name: 'missing archive',
    warning: /找不到原生資料封存，請重新匯入原生存檔/,
    configure: () => null,
  },
  {
    name: 'partial sparse-load repair',
    warning: /1 位稀疏載入修復人物只有部分候選列/,
    configure(scenarioGame, sourceArchive) {
      const person = scenarioGame.disciples[1];
      delete person.nativeImportedRecord;
      Object.assign(person, {
        nativeCreationCoverage: 'partial-root-loadgame-creatperson-repair',
        nativeLiveKnown: true,
        nativeOnChange: true,
        nativeSexKnown: true,
        nativeSexCode: 3,
        sexCode: 3,
        nativeLevelKnown: true,
        nativeLevelL: 0,
        nativeLevelS: 0,
        nativeLinggenDataKnown: true,
        linggenId: 4,
        nativeLinggenFlags: [false, true, false, false, false, false, false, false],
        nativeTagsKnown: true,
        nativeNameParts: { namel: '測', namef: '試' },
        nativeFamiKnown: true,
        fami: 0,
      });
      sourceArchive.livepersons_n_value.records = sourceArchive.livepersons_n_value.records
        .filter((row) => row.id !== person.id);
      sourceArchive.livepersons_n_value.recordEncodings = sourceArchive.livepersons_n_value.records.map(() => 'json-string');
      return sourceArchive;
    },
  },
  {
    name: 'missing live and queued dead source rows',
    warning: /1 位現存人物、1 位新逝人物缺少可信的原生來源列/,
    configure(scenarioGame, sourceArchive) {
      const [, livePerson, deadPerson] = scenarioGame.disciples;
      delete livePerson.nativeImportedRecord;
      delete deadPerson.nativeImportedRecord;
      deadPerson.alive = false;
      scenarioGame.nativeDeadPersonIds = [deadPerson.id];
      return sourceArchive;
    },
  },
]) {
  test(`offers JSON backup at early ZIP refusal: ${scenario.name}`, async () => {
    const originalSavedGame = storeValues.get('saves');
    const originalArchive = storeValues.get('native-archive');
    const originalFetch = globalThis.fetch;
    const originalGetItem = globalThis.localStorage.getItem;
    const originalCreateElement = document.createElement;
    const originalToastProperties = Object.getOwnPropertyDescriptors(toast);
    const originalDownloadedBlob = downloadedBlob;
    const downloads = [];
    let activeAction = null;
    let fetchCount = 0;

    const scenarioGame = createGame(`early ZIP refusal: ${scenario.name}`);
    scenarioGame.nativeImportMetadata = { archiveStored: true };
    const sourceRows = scenarioGame.disciples.map((person) => {
      const row = { id: person.id, _live: true, equip: [-1, -1, -1, -1, -1] };
      person.nativeImportedRecord = { ...row };
      return row;
    });
    const sourceArchive = scenario.configure(scenarioGame, {
      livepersons_n_value: {
        format: 're-envelope', records: sourceRows, recordEncodings: sourceRows.map(() => 'json-string'),
      },
      deadpersons_n_value: { format: 're-envelope', records: [], recordEncodings: [] },
    });
    const { isValidGameSave } = await import('../src/game.mjs');
    assert.ok(isValidGameSave(scenarioGame), 'each synthetic fixture is a valid local save');

    storeValues.set('saves', { ...originalSavedGame, savedAt: 11, serialized: JSON.stringify(scenarioGame) });
    if (sourceArchive) {
      storeValues.set('native-archive', { version: 1, savedAt: 22, serialized: JSON.stringify(sourceArchive) });
    } else {
      storeValues.delete('native-archive');
    }
    globalThis.localStorage.getItem = () => null;
    globalThis.fetch = async () => {
      fetchCount += 1;
      throw new Error('ZIP preflight must not reach the export endpoint');
    };
    let toastMessage = toast.textContent;
    Object.defineProperty(toast, 'textContent', {
      configurable: true,
      get: () => toastMessage,
      set: (message) => { toastMessage = String(message); activeAction = null; },
    });
    toast.querySelector = (selector) => selector === '.toast__action' ? activeAction : null;
    toast.append = (...nodes) => { activeAction = nodes.find((node) => node?.className === 'toast__action') ?? null; };
    document.createElement = (tag) => {
      if (tag === 'button') return {
        addEventListener(type, listener) { if (type === 'click') this.onClick = listener; },
        click() { return this.onClick?.(); },
      };
      if (tag === 'a') return { click() { downloads.push({ filename: this.download, blob: downloadedBlob }); } };
      return originalCreateElement(tag);
    };

    const click = (action) => handlers.get('click')({ target: { closest: () => ({ dataset: { action } }) } });
    try {
      await click('reload');
      const beforePreflight = structuredClone([...storeValues.entries()]);
      await click('native-save-zip-export');
      assert.match(toast.className, /toast--warning/);
      assert.match(toast.textContent, scenario.warning);
      assert.equal(fetchCount, 0, 'the refusal does not reach the ZIP endpoint');
      assert.equal(downloads.length, 0, 'the refusal itself does not download a file');
      assert.equal(activeAction?.textContent, '下載 JSON 備份', 'the early refusal offers a JSON backup');
      await activeAction.click();

      assert.equal(downloads.length, 1, 'the backup action downloads exactly one file');
      const [{ filename, blob }] = downloads;
      assert.equal(filename, `${scenarioGame.sectName}-save.json`);
      assert.equal(blob.type, 'application/json');
      const backup = JSON.parse(await blob.text());
      assert.ok(isValidGameSave(backup), 'the JSON is valid as a local game save');
      assert.equal(backup.sectName, scenarioGame.sectName);
      assert.deepEqual(backup.disciples.map(({ id, alive, nativeCreationCoverage }) => ({ id, alive, nativeCreationCoverage })),
        scenarioGame.disciples.map(({ id, alive, nativeCreationCoverage }) => ({ id, alive, nativeCreationCoverage })));
      assert.deepEqual(backup.nativeDeadPersonIds ?? [], scenarioGame.nativeDeadPersonIds ?? []);
      assert.equal(fetchCount, 0, 'downloading the JSON does not retry ZIP');
      assert.deepEqual([...storeValues.entries()], beforePreflight,
        'refusing ZIP and downloading JSON leave both IndexedDB records and their savedAt unchanged');
    } finally {
      globalThis.fetch = originalFetch;
      globalThis.localStorage.getItem = originalGetItem;
      document.createElement = originalCreateElement;
      downloadedBlob = originalDownloadedBlob;
      storeValues.set('saves', originalSavedGame);
      storeValues.set('native-archive', originalArchive);
      for (const key of Object.getOwnPropertyNames(toast)) {
        if (!Object.hasOwn(originalToastProperties, key)) delete toast[key];
      }
      Object.defineProperties(toast, originalToastProperties);
      await click('reload');
    }
  });
}

test('regular JSON import remains unpaired across reload and cannot read, browse, or export the old native archive', async () => {
  const originalSavedGame = storeValues.get('saves');
  const originalArchive = storeValues.get('native-archive');
  const originalCreateElement = document.createElement;
  const originalDownloadedBlob = downloadedBlob;
  const downloads = [];
  const archiveBefore = structuredClone(originalArchive);
  const archiveSerializedHash = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(originalArchive.serialized));
  const archiveHash = Buffer.from(archiveSerializedHash).toString('hex');
  const bSave = createGame('JSON 匯入 B');
  bSave.nativeImportMetadata = { archiveStored: true, deadPeopleAvailable: 1 };
  const click = (action, attributes = {}) => handlers.get('click')({
    target: { closest: () => ({ dataset: { action, ...attributes } }) },
  });

  document.createElement = (tag) => tag === 'a'
    ? { click() { downloads.push({ filename: this.download, blob: downloadedBlob }); } }
    : originalCreateElement(tag);
  try {
    for (const pairingClaim of ['paired', { archiveId: 'stale-A', archiveStored: true }]) {
      const maliciousB = structuredClone(bSave);
      maliciousB.nativeArchiveBinding = pairingClaim;
      const input = {
        id: 'import-save',
        files: [{ text: async () => JSON.stringify(maliciousB) }],
        value: 'b-save.json',
      };
      await documentHandlers.get('change')({ target: input });
      assert.equal(input.value, '', 'the file picker resets after import');
      const storedGame = JSON.parse(storeValues.get('saves').serialized);
      assert.equal(storedGame.sectName, 'JSON 匯入 B');
      assert.equal(storedGame.nativeArchiveBinding, 'unpaired', 'an imported pairing claim is always overridden');
      assert.equal(storedGame.nativeImportMetadata.archiveStored, false, 'stale archiveStored is also overridden');
      assert.deepEqual(storeValues.get('native-archive'), archiveBefore,
        'normal JSON import leaves A archive record and savedAt untouched');
    }

    await click('reload');
    await click('tab', { tab: 'settings' });
    assert.match(app.innerHTML, /一般 JSON 匯入・原生封存未配對/);
    assert.doesNotMatch(app.innerHTML, /data-action="native-save-zip-export"/,
      'settings do not offer archive export from an unpaired save');
    nativeArchiveReadCount = 0;
    await click('native-archive-open', { view: 'history' });
    assert.match(app.innerHTML, /尚未與本機原生封存配對/);
    assert.doesNotMatch(app.innerHTML, /玄鈴/, 'the old A archive is not displayed beside B');
    await click('native-archive-export');
    await click('native-save-zip-export');
    assert.equal(nativeArchiveReadCount, 0, 'archive browse and both export actions do not read the old A archive');
    assert.equal(downloads.length, 0, 'unpaired archive JSON and ZIP actions do not download');
    assert.deepEqual(storeValues.get('native-archive'), archiveBefore,
      'browse refusal and export refusals do not mutate A archive bytes or timestamp');
    assert.equal(Buffer.from(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(storeValues.get('native-archive').serialized))).toString('hex'), archiveHash);

    await click('export');
    assert.equal(downloads.length, 1, 'the regular playable-save JSON backup remains available');
    assert.match(downloads[0].filename, /-save\.json$/);
    const gameBackup = JSON.parse(await downloads[0].blob.text());
    assert.equal(gameBackup.sectName, 'JSON 匯入 B');
    assert.equal(gameBackup.nativeArchiveBinding, 'unpaired');
    assert.deepEqual(storeValues.get('native-archive'), archiveBefore);
  } finally {
    document.createElement = originalCreateElement;
    downloadedBlob = originalDownloadedBlob;
    storeValues.set('saves', originalSavedGame);
    storeValues.set('native-archive', originalArchive);
    nativeArchiveReadCount = 0;
    await click('reload');
  }
});

test('stale archive reads are discarded when JSON import replaces the active game', async () => {
  const originalSavedGame = storeValues.get('saves');
  const originalArchive = storeValues.get('native-archive');
  const originalCreateElement = document.createElement;
  const originalDownloadedBlob = downloadedBlob;
  const originalFetch = globalThis.fetch;
  const downloads = [];
  const fetchCalls = [];
  const click = (action, attributes = {}) => handlers.get('click')({
    target: { closest: () => ({ dataset: { action, ...attributes } }) },
  });
  const makeGate = () => {
    let release;
    let enter;
    const gate = {
      releasePromise: new Promise((resolve) => { release = resolve; }),
      entered: new Promise((resolve) => { enter = resolve; }),
      enter: () => enter(),
      release: () => release(),
    };
    return gate;
  };
  const importedB = createGame('競態匯入 B');
  importedB.nativeImportMetadata = { archiveStored: true, deadPeopleAvailable: 1 };

  document.createElement = (tag) => tag === 'a'
    ? { click() { downloads.push({ filename: this.download, blob: downloadedBlob }); } }
    : originalCreateElement(tag);
  globalThis.fetch = async (url, options = {}) => {
    fetchCalls.push({ url, options });
    return {
      ok: true,
      headers: { get: () => '21' },
      blob: async () => new Blob(['deterministic test zip']),
    };
  };

  async function importOrdinaryB() {
    const input = {
      id: 'import-save',
      files: [{ text: async () => JSON.stringify(importedB) }],
      value: 'B-save.json',
    };
    await documentHandlers.get('change')({ target: input });
    const storedB = JSON.parse(storeValues.get('saves').serialized);
    assert.equal(storedB.sectName, importedB.sectName, JSON.stringify({ expected: importedB.sectName, actual: storedB.sectName, toast: toast.textContent, toastClass: toast.className }));
    assert.equal(storedB.nativeArchiveBinding, 'unpaired', JSON.stringify({ binding: storedB.nativeArchiveBinding, metadata: storedB.nativeImportMetadata }));
    assert.deepEqual(storeValues.get('native-archive'), originalArchive,
      'ordinary B import preserves A archive bytes and savedAt');
  }

  try {
    storeValues.set('saves', originalSavedGame);
    storeValues.set('native-archive', originalArchive);
    await click('reload');

    const browseGate = makeGate();
    nativeArchiveReadGate = browseGate;
    const pendingBrowse = click('native-archive-open', { view: 'history' });
    await browseGate.entered;
    await importOrdinaryB();
    browseGate.release();
    await pendingBrowse;
    assert.match(app.innerHTML, /競態匯入 B/);
    assert.doesNotMatch(app.innerHTML, /玄鈴/,
      'the delayed A browse completion does not put A archive rows on the imported B screen');
    await click('native-archive-open', { view: 'history' });
    assert.match(app.innerHTML, /尚未與本機原生封存配對/);
    assert.doesNotMatch(app.innerHTML, /玄鈴/);

    const jsonDownloadsBefore = downloads.length;
    storeValues.set('saves', originalSavedGame);
    storeValues.set('native-archive', originalArchive);
    await click('reload');
    const jsonGate = makeGate();
    nativeArchiveReadGate = jsonGate;
    const pendingJsonExport = click('native-archive-export');
    await jsonGate.entered;
    await importOrdinaryB();
    jsonGate.release();
    await pendingJsonExport;
    assert.equal(downloads.length, jsonDownloadsBefore,
      'the A archive JSON read completing after B import cannot create a mixed download');
    assert.deepEqual(storeValues.get('native-archive'), originalArchive);

    storeValues.set('saves', originalSavedGame);
    storeValues.set('native-archive', originalArchive);
    await click('reload');
    const zipGate = makeGate();
    nativeArchiveReadGate = zipGate;
    const pendingZipExport = click('native-save-zip-export');
    await zipGate.entered;
    await importOrdinaryB();
    zipGate.release();
    await pendingZipExport;
    assert.equal(fetchCalls.length, 0,
      'the A archive read completing after B import cannot send a mixed ZIP POST');
    assert.equal(downloads.length, jsonDownloadsBefore,
      'the cancelled ZIP read does not download');
    assert.deepEqual(storeValues.get('native-archive'), originalArchive,
      'the cancelled ZIP read does not persist over A archive bytes or savedAt');
  } finally {
    nativeArchiveReadGate = null;
    globalThis.fetch = originalFetch;
    document.createElement = originalCreateElement;
    downloadedBlob = originalDownloadedBlob;
    storeValues.set('saves', originalSavedGame);
    storeValues.set('native-archive', originalArchive);
    nativeArchiveReadCount = 0;
    await click('reload');
  }
});
