import test from 'node:test';
import assert from 'node:assert/strict';
import { createGamePersistenceSnapshot, currentSeasonLabel, SAVE_KEY, saveGameAsync } from '../src/game.mjs';
import { createMemoryIndexedDB, createMemoryStorage, dumpDatabase, storedRecords } from './helpers/memory-indexed-db.mjs';
import { nativeImport, plainSave } from './helpers/save-slot-fixtures.mjs';

const handlers = new Map();
const documentHandlers = new Map();
const app = {
  innerHTML: '',
  addEventListener(type, handler) { handlers.set(type, handler); },
  querySelector() { return null; },
};
const toast = { textContent: '', className: '' };
const storage = createMemoryStorage();
let db = createMemoryIndexedDB();

globalThis.indexedDB = db;
globalThis.localStorage = storage;
globalThis.document = {
  querySelector: (selector) => ({ '#app': app, '#toast': toast }[selector] ?? null),
  addEventListener(type, handler) { documentHandlers.set(type, handler); },
};
globalThis.FormData = class {
  get(name) { return { sectName: '新開宗', founderSurname: '新', founderGivenName: '手', founderSexCode: '3' }[name] ?? null; }

  getAll() { return []; }
};

const main = plainSave('雲棲宗', 5).game;
const other = plainSave('玄天宗', 2).game;
const native = nativeImport('青雲門', 3);
const text = (game) => JSON.stringify(createGamePersistenceSnapshot(game));
const currentText = () => storedRecords(db, 'saves').get('current').serialized;
const isCurrent = (game) => currentText() === text(game) && storage.values.get(SAVE_KEY) === text(game);
const settle = () => new Promise((resolve) => { setTimeout(resolve, 20); });

await saveGameAsync(main, storage, db);
await import('../src/main.mjs');
await settle();

const unescape = (markup) => markup.replace(/&(lt|gt|quot|#39|amp);/g, (_, name) => ({ lt: '<', gt: '>', quot: '"', '#39': "'", amp: '&' })[name]);
const plainText = (markup) => unescape(markup.replace(/<[^>]*>/g, ' ')).replace(/\s+/g, ' ').trim();
const row = (id) => app.innerHTML.match(new RegExp(`<article [^>]*data-save-slot="${id}"[\\s\\S]*?</article>`))?.[0] ?? '';
const dialog = () => app.innerHTML.match(/<div class="native-choice-modal save-slot-modal"[\s\S]*$/)?.[0] ?? '';
const labels = (markup) => [...markup.matchAll(/<button[^>]*>([^<]+)<\/button>/g)].map(([, label]) => label);

/** Press a button the way a player does: it has to be on screen and enabled. */
async function press(label, markup = app.innerHTML) {
  const tag = [...markup.matchAll(/(<button\b[^>]*>)([^<]+)/g)].find(([, , name]) => name.trim() === label)?.[1];
  assert.ok(tag, `a button called ${label} is on screen`);
  assert.doesNotMatch(tag, /\sdisabled/);
  const dataset = Object.fromEntries([...tag.matchAll(/\sdata-([\w-]+)="([^"]*)"/g)]
    .map(([, name, value]) => [name.replace(/-(\w)/g, (_, letter) => letter.toUpperCase()), value]));
  await handlers.get('click')({ target: { closest: () => ({ dataset, disabled: false }) } });
  await settle();
}

async function openTab(tab) {
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab }, disabled: false }) } });
  await settle();
}

async function rename(value) {
  assert.match(dialog(), /<form id="save-slot-rename-form"[\s\S]*<button[^>]*type="submit"/);
  await handlers.get('submit')({
    preventDefault() {},
    target: { id: 'save-slot-rename-form', querySelector: (selector) => (selector === '[name="slotName"]' ? { value } : null) },
  });
  await settle();
}

/** Showing a native save fills in a few cached fields, so take the text once it is on screen. */
async function savedLiveText() {
  await press('儲存');
  return currentText();
}

async function importFile(content) {
  const input = { id: 'import-save', value: 'save.json', files: [{ text: async () => content }] };
  await documentHandlers.get('change')({ target: input });
  await settle();
  assert.equal(input.value, '', 'the same file can be picked again');
}

/** Start each test from `save` as the only thing in the browser. */
async function open(save, archive = null) {
  db = createMemoryIndexedDB();
  globalThis.indexedDB = db;
  storage.values.clear();
  await saveGameAsync(save, storage, db, archive);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' }, disabled: false }) } });
  await openTab('settings');
}

test('an existing save opens as before, next to three empty slots', async () => {
  assert.match(app.innerHTML, /雲棲宗/);
  assert.ok(isCurrent(main));
  await openTab('settings');
  for (const id of ['slot-1', 'slot-2', 'slot-3']) assert.deepEqual(labels(row(id)), ['存入']);
  assert.match(plainText(row('auto-backup')), /自動備份/);
  assert.deepEqual(labels(row('auto-backup')), []);
  assert.deepEqual([...storedRecords(db, 'saves').keys()], ['current'], 'looking stores nothing');
});

test('a slot shows its sect, date, people, time and data kind, and asks before it is changed', async () => {
  await open(native.game, native.archive);
  await press('存入', row('slot-1'));
  assert.match(toast.textContent, /已存入「存檔 1」/);
  const shown = plainText(row('slot-1'));
  assert.ok(shown.includes(`青雲門・${currentSeasonLabel(native.game)}・在門 2 人`), shown);
  assert.match(shown, /\d{4}年\d+月\d+日.*\d+:\d+.*含原生資料表/);
  assert.deepEqual(labels(row('slot-1')), ['讀取', '覆蓋', '改名', '清除']);

  await press('改名', row('slot-1'));
  for (const [value, message] of [['   ', '名稱不可空白'], ['長'.repeat(21), '名稱最多 20 個字']]) {
    await rename(value);
    assert.ok(dialog().includes(message), 'the dialog stays open and says what is wrong');
  }
  await rename('<img src=x> & "主線"');
  assert.equal(dialog(), '');
  assert.ok(row('slot-1').includes('&lt;img src=x&gt; &amp; &quot;主線&quot;'));
  assert.doesNotMatch(app.innerHTML, /<img src=x>/);

  await importFile(text(other));
  await openTab('settings');
  const before = dumpDatabase(db);
  for (const [label, warning] of [
    ['覆蓋', /「青雲門・.*會被目前進度「玄天宗・.*取代，之後無法復原/],
    ['清除', /「青雲門・.*從此瀏覽器刪除，之後無法復原。目前進度不受影響/],
    ['讀取', /會換成「青雲門・.*目前進度「玄天宗・.*先放進自動備份.*自動備份原有的「青雲門・.*會被取代/],
  ]) {
    await press(label, row('slot-1'));
    assert.match(dialog(), /role="dialog" aria-modal="true"/);
    assert.match(plainText(dialog()), warning);
    await press('取消', dialog());
    assert.equal(dialog(), '');
    assert.equal(dumpDatabase(db) === before, true, `${label} does nothing until it is confirmed`);
  }

  await press('覆蓋', row('slot-1'));
  await press('覆蓋', dialog());
  assert.match(plainText(row('slot-1')), /"主線" 玄天宗・.*不含原生資料/, 'the name stays, the content is new');
  await press('清除', row('slot-1'));
  await press('清除', dialog());
  assert.deepEqual(labels(row('slot-1')), ['存入']);
  assert.ok(isCurrent(other));
});

test('loading a slot backs up the current sect, and one press brings it back', async () => {
  await open(main);
  await press('存入', row('slot-2'));
  await importFile(text(other));
  await openTab('settings');
  await press('讀取', row('slot-2'));
  await press('讀取', dialog());
  assert.ok(isCurrent(main));
  assert.match(app.innerHTML, /<h2>雲棲宗<\/h2>/);
  await openTab('settings');
  assert.match(plainText(row('auto-backup')), /玄天宗・.*讀取「存檔 2」前的進度/);
  await press('還原', row('auto-backup'));
  assert.equal(dialog(), '');
  assert.ok(isCurrent(other));
  assert.match(app.innerHTML, /<h2>玄天宗<\/h2>/);
});

test('importing a file keeps the earlier progress one press away', async () => {
  await open(native.game, native.archive);
  const live = await savedLiveText();
  await importFile(text(main));
  assert.match(toast.textContent, /存檔已匯入並載入。.*自動備份，可以一鍵還原/);
  assert.ok(isCurrent(main));
  assert.equal(storedRecords(db, 'native-archive').has('current'), false);
  await importFile('{"version":26}');
  assert.match(toast.textContent, /不是有效的門派存檔/);
  assert.ok(isCurrent(main));

  await openTab('settings');
  assert.match(plainText(row('auto-backup')), /青雲門・.*匯入檔案前的進度.*含原生資料表/);
  await press('還原', row('auto-backup'));
  assert.ok(currentText() === live);
  assert.deepEqual(JSON.parse(storedRecords(db, 'native-archive').get('current').serialized), native.archive);
});

test('without room for a backup, an import waits for the player', async () => {
  await open(main);
  const before = dumpDatabase(db);
  db.quota = before.length + 100;
  await importFile(text(other));
  assert.match(toast.textContent, /瀏覽器儲存空間不足，未替換目前進度/);
  assert.match(plainText(dialog()), /瀏覽器儲存空間不足，沒辦法先備份.*「雲棲宗・.*會被取代，之後無法復原/);
  assert.ok(dumpDatabase(db) === before);
  await press('取消', dialog());
  assert.ok(dumpDatabase(db) === before);

  await importFile(text(other));
  await press('不備份，直接取代', dialog());
  assert.ok(isCurrent(other));
  await openTab('settings');
  assert.deepEqual(labels(row('auto-backup')), []);

  const full = dumpDatabase(db);
  await press('存入', row('slot-1'));
  assert.match(toast.textContent, /瀏覽器儲存空間不足；這一格保持原樣/);
  assert.ok(dumpDatabase(db) === full);
});

test('a new sect moves the old one to the backup', async () => {
  await open(native.game, native.archive);
  const live = await savedLiveText();
  await press('建立');
  assert.match(app.innerHTML, /<form id="start-form"/);
  assert.ok(currentText() === live, 'nothing is replaced until the new sect exists');
  await handlers.get('submit')({ target: { id: 'start-form' }, preventDefault() {} });
  await settle();
  assert.match(toast.textContent, /新開宗已立下山門並儲存。上一個門派在「設置」的自動備份/);
  assert.equal(JSON.parse(currentText()).sectName, '新開宗');
  assert.equal(storedRecords(db, 'native-archive').has('current'), false);
  await openTab('settings');
  assert.match(plainText(row('auto-backup')), /青雲門・.*開新局前的進度.*含原生資料表/);
  await press('還原', row('auto-backup'));
  assert.ok(currentText() === live);
});

test('nothing pressed while a slot is loading can write the old sect back', async () => {
  await open(main);
  await press('存入', row('slot-1'));
  await importFile(text(other));
  await openTab('settings');
  await press('讀取', row('slot-1'));
  const click = (dataset) => handlers.get('click')({ target: { closest: () => ({ dataset, disabled: false }) } });
  await Promise.all([
    click({ action: 'save' }),
    click({ action: 'save-slot-confirm' }),
    click({ action: 'save' }),
    click({ action: 'game-speed', speed: '0' }),
    handlers.get('change')({ target: { dataset: {}, matches: () => true } }),
  ]);
  await settle();
  assert.ok(isCurrent(main));
});

test('without IndexedDB the page says why, and saving, importing and new sects still work', async () => {
  await open(main);
  globalThis.indexedDB = undefined;
  try {
    await openTab('settings');
    assert.match(plainText(app.innerHTML), /不能使用存檔欄位（IndexedDB 無法開啟.*目前進度照常儲存/);
    assert.equal(row('slot-1'), '');
    await importFile(text(other));
    assert.equal(storage.values.get(SAVE_KEY) === text(main), true);
    await press('不備份，直接取代', dialog());
    assert.equal(storage.values.get(SAVE_KEY) === text(other), true);

    await openTab('settings');
    await press('建立');
    assert.match(toast.textContent, /不能自動備份，建立新門派後舊進度會被取代/);
    await handlers.get('submit')({ target: { id: 'start-form' }, preventDefault() {} });
    await settle();
    assert.match(toast.textContent, /新開宗已立下山門並儲存。.*上一個門派沒有自動備份/);
    assert.equal(JSON.parse(storage.values.get(SAVE_KEY)).sectName, '新開宗');
  } finally {
    globalThis.indexedDB = db;
  }
});

test('a save that only reaches localStorage is announced once, and opens as the latest progress', async () => {
  await open(main);
  const fallback = /改存在備用位置/;
  db.quota = 0;
  await press('儲存');
  assert.match(toast.textContent, /^宗門進度已儲存在此瀏覽器。瀏覽器的主要存檔區寫不進去/);
  assert.match(toast.className, /toast--warning/);
  await press('儲存');
  assert.equal(toast.textContent, '宗門進度已儲存在此瀏覽器。', 'the same problem is not repeated');

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'game-speed', speed: '0' }, disabled: false }) } });
  await settle();
  assert.doesNotMatch(toast.textContent, fallback);
  const latest = storage.values.get(SAVE_KEY);
  assert.equal(currentText() === latest, false, 'IndexedDB still holds the earlier progress');
  await openTab('settings');
  await press('讀取');
  await openTab('settings');
  db.quota = Infinity;
  await press('儲存');
  assert.equal(currentText() === latest, true, 'the latest progress was read, and is now in IndexedDB again');

  db.quota = 0;
  await press('儲存');
  assert.match(toast.textContent, fallback, 'a new problem is announced again');
});

test('a save that fits nowhere is said not to be saved, every time', async () => {
  await open(main);
  const before = [currentText(), storage.values.get(SAVE_KEY)];
  const { setItem } = storage;
  db.quota = 0;
  storage.setItem = () => { throw new DOMException('Out of space.', 'QuotaExceededError'); };
  try {
    for (let attempt = 0; attempt < 2; attempt += 1) {
      await press('儲存');
      assert.match(toast.textContent, /^瀏覽器未能儲存進度。存檔太大，瀏覽器放不下，這次沒有存成功/);
    }
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'game-speed', speed: '0' }, disabled: false }) } });
    await settle();
    assert.match(toast.textContent, /^瀏覽器未能儲存進度；目前畫面仍保留。存檔太大/);
  } finally {
    storage.setItem = setItem;
  }
  assert.deepEqual([currentText(), storage.values.get(SAVE_KEY)], before);
});
