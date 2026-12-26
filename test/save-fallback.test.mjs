import test from 'node:test';
import assert from 'node:assert/strict';
import {
  createGamePersistenceSnapshot, hasNewGameSnapshotAsync, loadNativeSaveArchiveAsync, loadNewGameSnapshotAsync,
  loadSavedGameAsync, saveGameAsync, SAVE_KEY, saveNewGameSnapshotAsync, VERSION_25_SAVE_KEY,
} from '../src/game.mjs';
import { loadSaveSlotAsync, replaceCurrentSaveAsync, writeSaveSlotAsync } from '../src/save-slots.mjs';
import { createMemoryIndexedDB, createMemoryStorage, storedRecords } from './helpers/memory-indexed-db.mjs';
import { nativeImport, plainSave } from './helpers/save-slot-fixtures.mjs';

const TIME_KEY = `${SAVE_KEY}-saved-at`;
const text = (game) => JSON.stringify(createGamePersistenceSnapshot(game));
const early = plainSave('雲棲宗', 1).game;
const middle = plainSave('雲棲宗', 3).game;
const late = plainSave('雲棲宗', 6).game;
const nameOf = (game) => (game
  ? { [text(early)]: 'early', [text(middle)]: 'middle', [text(late)]: 'late' }[text(game)] ?? 'another game'
  : null);

/** One browser profile whose two stores can each be made to refuse writes. */
function createBrowser() {
  const storage = createMemoryStorage();
  const { setItem } = storage;
  let db = createMemoryIndexedDB();
  const refuse = () => { throw new DOMException('Out of space.', 'QuotaExceededError'); };
  return {
    storage,
    get db() { return db; },
    record: () => storedRecords(db, 'saves').get('current'),
    save: (game, archive = null) => saveGameAsync(game, storage, db, archive),
    load: () => loadSavedGameAsync(storage, db),
    indexedDBFails(fails = true) { db.quota = fails ? 0 : Infinity; },
    localStorageFails(fails = true) { storage.setItem = fails ? refuse : setItem; },
    /** Open the page again: the stored data stays, everything else is new. */
    reopen(blocked = false) { db = Object.assign(createMemoryIndexedDB({ databases: db.databases }), { blocked }); },
  };
}

const cases = [
  ['both stores hold the same save', 'middle', async (browser) => { await browser.save(middle); }],
  ['IndexedDB is newer because the localStorage copy did not fit', 'late', async (browser) => {
    await browser.save(early);
    browser.localStorageFails();
    await browser.save(late);
  }],
  ['localStorage is newer because the IndexedDB write failed', 'late', async (browser) => {
    await browser.save(early);
    browser.indexedDBFails();
    assert.equal(await browser.save(late), true);
  }],
  ['localStorage is newer because IndexedDB could not be opened for one visit', 'late', async (browser) => {
    await browser.save(early);
    browser.reopen(true);
    assert.equal(await browser.save(late), true);
  }],
  ['localStorage is newer because one visit had no IndexedDB at all', 'late', async (browser) => {
    await browser.save(early);
    assert.equal(await saveGameAsync(late, browser.storage, null), true);
  }],
  ['the write works again after a failure', 'late', async (browser) => {
    await browser.save(early);
    browser.indexedDBFails();
    await browser.save(middle);
    browser.indexedDBFails(false);
    await browser.save(late);
    assert.equal(browser.record().serialized === text(late), true);
  }],
  ['the write works again, but the localStorage copy no longer fits', 'late', async (browser) => {
    await browser.save(early);
    browser.indexedDBFails();
    await browser.save(middle);
    browser.indexedDBFails(false);
    browser.localStorageFails();
    await browser.save(late);
  }],
  ['neither store took the last save', 'middle', async (browser) => {
    await browser.save(early);
    browser.indexedDBFails();
    await browser.save(middle);
    browser.localStorageFails();
    assert.equal(await browser.save(late), false);
  }],
  ['only IndexedDB has a save', 'middle', async (browser) => {
    await browser.save(middle);
    browser.storage.values.clear();
  }],
  ['only localStorage has a save', 'middle', async (browser) => {
    browser.indexedDBFails();
    await browser.save(middle);
  }],
  ['neither has a save', null, async () => {}],
  ['the newer localStorage copy is damaged', 'early', async (browser) => {
    await browser.save(early);
    browser.indexedDBFails();
    await browser.save(late);
    browser.storage.values.set(SAVE_KEY, text(late).slice(0, 500));
  }],
  ['the newer IndexedDB record is damaged', 'early', async (browser) => {
    await browser.save(early);
    browser.localStorageFails();
    await browser.save(late);
    browser.record().serialized = text(late).slice(0, 500);
  }],
  ['the save times are equal', 'early', async (browser) => {
    await browser.save(early);
    browser.storage.values.set(SAVE_KEY, text(late));
    browser.storage.values.set(TIME_KEY, String(browser.record().savedAt));
  }],
  ['the localStorage copy is from before save times were kept', 'early', async (browser) => {
    await browser.save(early);
    browser.storage.values.set(SAVE_KEY, text(late));
    browser.storage.values.delete(TIME_KEY);
  }],
  ['the IndexedDB record has no save time', 'early', async (browser) => {
    await browser.save(early);
    browser.storage.values.set(SAVE_KEY, text(late));
    delete browser.record().savedAt;
  }],
  ['the localStorage time is not a number', 'early', async (browser) => {
    await browser.save(early);
    browser.storage.values.set(SAVE_KEY, text(late));
    browser.storage.values.set(TIME_KEY, 'soon');
  }],
  ['a save from an older version is all localStorage has left', 'early', async (browser) => {
    await browser.save(early);
    browser.indexedDBFails();
    await browser.save(middle);
    browser.storage.values.delete(SAVE_KEY);
    browser.storage.values.set(VERSION_25_SAVE_KEY, JSON.stringify({ ...JSON.parse(text(late)), version: 25 }));
    await loadSavedGameAsync(browser.storage, null);
    assert.ok(browser.storage.values.has(SAVE_KEY), 'reading it copies it to the current key');
  }],
];

for (const [name, expected, prepare] of cases) {
  test(`opening the page: ${name}`, async () => {
    const browser = createBrowser();
    await prepare(browser);
    browser.reopen();
    const stored = structuredClone(browser.record());
    assert.equal(nameOf(await browser.load()), expected);
    assert.deepEqual(browser.record(), stored, 'the older copy is still there after reading');
    browser.localStorageFails(false);
    if (expected) {
      const next = plainSave('雲棲宗', 9).game;
      assert.equal(await browser.save(next), true);
      assert.equal(browser.record().serialized === text(next), true);
      browser.reopen();
      assert.equal(text(await browser.load()) === text(next), true, 'the next save replaces both');
    }
  });
}

test('a clock that is set back does not make a newer save look older', async () => {
  const browser = createBrowser();
  const { now } = Date;
  try {
    Date.now = () => now() + 3_600_000;
    await browser.save(early);
    Date.now = now;
    browser.indexedDBFails();
    await browser.save(middle);
    assert.equal(nameOf(await browser.load()), 'middle');
    browser.indexedDBFails(false);
    browser.localStorageFails();
    await browser.save(late);
    assert.equal(nameOf(await browser.load()), 'late');
  } finally {
    Date.now = now;
  }
});

test('loading a slot or importing a file replaces a newer localStorage copy', async () => {
  for (const replace of [
    (browser) => loadSaveSlotAsync('slot-1', late, { storage: browser.storage, indexedDB: browser.db }),
    (browser) => replaceCurrentSaveAsync(middle, late, { storage: browser.storage, indexedDB: browser.db }),
  ]) {
    const browser = createBrowser();
    await browser.save(early);
    await writeSaveSlotAsync('slot-1', middle, null, browser.db);
    browser.indexedDBFails();
    await browser.save(late);
    browser.indexedDBFails(false);
    browser.localStorageFails();
    assert.equal((await replace(browser)).ok, true);
    assert.equal(nameOf(await browser.load()), 'middle');
  }
});

test('a save too large for either store is reported as not saved and leaves the last one', async () => {
  const browser = createBrowser();
  await browser.save(early);
  browser.indexedDBFails();
  assert.equal(await browser.save({ ...late, padding: 'x'.repeat(4_100_000) }), false);
  assert.equal(nameOf(await browser.load()), 'early');
});

test('native tables stay with their save when the save itself is read from localStorage', async () => {
  const native = nativeImport('青雲門', 3);
  const browser = createBrowser();
  await browser.save(native.game, native.archive);
  browser.indexedDBFails();
  const played = { ...native.game, sectName: '青雲新門' };
  await browser.save(played);
  const loaded = await browser.load();
  assert.equal(loaded.sectName, '青雲新門');
  assert.deepEqual(await loadNativeSaveArchiveAsync(browser.db, loaded), native.archive);
});

test('a sect founded while IndexedDB was failing is not mistaken for the one before it', async () => {
  const browser = createBrowser();
  await browser.save(early);
  await saveNewGameSnapshotAsync(early, browser.storage, browser.db);
  assert.equal(await hasNewGameSnapshotAsync(browser.storage, browser.db), true);
  await new Promise((resolve) => { setTimeout(resolve, 5); });
  browser.indexedDBFails();
  await browser.save(late);
  assert.equal(await hasNewGameSnapshotAsync(browser.storage, browser.db), false);
  assert.equal(await loadNewGameSnapshotAsync(browser.storage, browser.db), null);
});
