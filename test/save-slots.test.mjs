import test from 'node:test';
import assert from 'node:assert/strict';
import {
  advanceSeason, createGamePersistenceSnapshot, currentSeasonLabel, LEGACY_SAVE_KEY, loadNativeSaveArchiveAsync,
  loadSavedGame, loadSavedGameAsync, saveGameAsync, SAVE_KEY, saveNewGameSnapshotAsync, VERSION_25_SAVE_KEY,
} from '../src/game.mjs';
import {
  AUTO_BACKUP_ID, clearSaveSlotAsync, listSaveSlotsAsync, loadSaveSlotAsync, normalizeSaveSlotName,
  renameSaveSlotAsync, replaceCurrentSaveAsync, SAVE_SLOT_IDS, writeSaveSlotAsync,
} from '../src/save-slots.mjs';
import { createMemoryIndexedDB, createMemoryStorage, DATABASE_NAME, dumpDatabase, storedRecords } from './helpers/memory-indexed-db.mjs';
import { nativeImport, plainSave, reloaded, withSeededRandom } from './helpers/save-slot-fixtures.mjs';

const bytes = (game) => JSON.stringify(createGamePersistenceSnapshot(game));
/** Compare long texts without printing them whole when they differ. */
function sameText(actual, expected, message) {
  if (actual === expected) return;
  const at = [...String(expected)].findIndex((character, index) => character !== String(actual)[index]);
  assert.fail(`${message}: differs at ${at}: ${String(actual).slice(at - 40, at + 40)} | ${String(expected).slice(at - 40, at + 40)}`);
}
const clone = (game) => JSON.parse(bytes(game));
const savedAt = async (id, db) => (await listSaveSlotsAsync(db)).slots.find((slot) => slot.id === id).savedAt ?? null;
const store = async (id, game, db) => writeSaveSlotAsync(id, game, await savedAt(id, db), db);
const clear = async (id, db) => clearSaveSlotAsync(id, await savedAt(id, db), db);

const plain = { name: 'a plain save', ...plainSave('雲棲宗', 5) };
const otherPlain = { name: 'another plain save', ...plainSave('玄天宗', 2) };
const native = { name: 'a native import', ...nativeImport('青雲門', 3) };
const otherNative = { name: 'another native import', ...nativeImport('蜀山派', 7) };

/** A browser whose current save is `save`, exactly as the app stores it. */
async function browserWith(save) {
  const db = createMemoryIndexedDB();
  const storage = createMemoryStorage();
  if (save) assert.equal(await saveGameAsync(save.game, storage, db, save.archive), true);
  return { db, storage };
}

async function assertCurrentIs(save, { db, storage }, message) {
  const loaded = await loadSavedGameAsync(storage, db);
  sameText(bytes(loaded), bytes(save.game), `${message}: game`);
  sameText(storage.values.get(SAVE_KEY), bytes(save.game), `${message}: localStorage copy`);
  assert.deepEqual(await loadNativeSaveArchiveAsync(db, loaded), save.archive, `${message}: native tables`);
  assert.equal(storedRecords(db, 'native-archive').has('current'), Boolean(save.archive),
    `${message}: no tables of another save are left behind`);
}

test('an existing save opens as the current save, with three empty slots and no database upgrade', async () => {
  const { db, storage } = await browserWith(native);
  await saveNewGameSnapshotAsync(native.game, storage, db);
  const before = dumpDatabase(db);
  const list = await listSaveSlotsAsync(db);
  assert.deepEqual(list.slots, SAVE_SLOT_IDS.map((id) => ({ id, status: 'empty' })));
  assert.equal(list.slots.length, 3);
  assert.deepEqual(list.backup, { id: AUTO_BACKUP_ID, status: 'empty' });
  await assertCurrentIs(native, { db, storage }, 'untouched');
  sameText(dumpDatabase(db), before, 'listing changes nothing');
  assert.equal((await loadSaveSlotAsync('slot-1', native.game, { storage, indexedDB: db })).reason, 'empty');
  sameText(dumpDatabase(db), before, 'loading an empty slot changes nothing');
  assert.deepEqual([...new Set(db.openedVersions)], [2]);
  assert.deepEqual([...db.databases.get(DATABASE_NAME).stores.keys()], ['saves', 'native-archive']);
});

test('the older localStorage keys are still read from newest to oldest', async () => {
  const keys = Array.from({ length: 26 }, (_, index) => `wordgame-sect-save-v${26 - index}`);
  const storage = createMemoryStorage(keys.map((key) => [key, '{']));
  assert.equal(loadSavedGame(storage), null);
  assert.deepEqual(storage.reads, [SAVE_KEY, ...keys]);
  assert.equal(keys[1], VERSION_25_SAVE_KEY);
  assert.equal(keys.at(-1), LEGACY_SAVE_KEY);
});

for (const [stored, meanwhile] of [[plain, otherPlain], [plain, native], [native, plain], [native, otherNative]]) {
  test(`${stored.name} survives a slot while ${meanwhile.name} is played`, async () => {
    const { db, storage } = await browserWith(stored);
    assert.deepEqual(await store('slot-2', stored.game, db), { ok: true });
    const [, slot] = (await listSaveSlotsAsync(db)).slots;
    assert.equal(slot.status, 'ready');
    assert.equal(slot.sectName, stored.game.sectName);
    assert.equal(slot.date, currentSeasonLabel(stored.game));
    assert.equal(slot.people, stored.game.disciples.filter((person) => person.alive && !person.leave).length);
    assert.equal(slot.native, Boolean(stored.archive));
    assert.ok(Math.abs(Date.now() - slot.savedAt) < 60_000);
    await assertCurrentIs(stored, { db, storage }, 'storing leaves the current save alone');

    const imported = await replaceCurrentSaveAsync(meanwhile.game, stored.game, { storage, indexedDB: db, nativeArchive: meanwhile.archive });
    assert.deepEqual([imported.ok, imported.backedUp, imported.archiveMissing], [true, true, false]);
    await assertCurrentIs(meanwhile, { db, storage }, 'imported');

    const loaded = await loadSaveSlotAsync('slot-2', meanwhile.game, { storage, indexedDB: db });
    assert.deepEqual([loaded.ok, loaded.backedUp, loaded.archiveMissing], [true, true, false]);
    sameText(bytes(loaded.game), bytes(stored.game), 'the returned game is the stored one, byte for byte');
    sameText(storedRecords(db, 'saves').get('current').serialized, storedRecords(db, 'saves').get('slot-2').serialized, 'stored text');
    await assertCurrentIs(stored, { db, storage }, 'loaded');

    const restored = await loadSaveSlotAsync(AUTO_BACKUP_ID, loaded.game, { storage, indexedDB: db });
    assert.equal(restored.ok, true);
    await assertCurrentIs(meanwhile, { db, storage }, 'restored');
    assert.equal((await loadSaveSlotAsync(AUTO_BACKUP_ID, restored.game, { storage, indexedDB: db })).ok, true);
    await assertCurrentIs(stored, { db, storage }, 'restoring twice returns to where it began');
  });
}

for (const save of [plain, native]) {
  test(`${save.name} plays the same 36 xun after a trip through a slot`, async () => {
    const play = (game, view) => withSeededRandom(() => {
      const steps = [];
      for (let xun = 0; xun < 36; xun += 1) {
        advanceSeason(game);
        steps.push(view(game));
      }
      return steps;
    });
    // A game that was never reloaded lacks a few empty fields that any load adds, so its
    // steps are compared as a reload would show them, whatever order the fields are in.
    const afterReload = (game) => JSON.stringify(reloaded(game), (key, value) => (value && typeof value === 'object' && !Array.isArray(value)
      ? Object.fromEntries(Object.entries(value).sort(([left], [right]) => (left < right ? -1 : 1)))
      : value));
    for (const [label, live, view] of [['reloaded', save.game, bytes], ['fresh', save.fresh, afterReload]]) {
      const { db, storage } = await browserWith({ game: live, archive: save.archive });
      await store('slot-1', live, db);
      sameText(storedRecords(db, 'saves').get('slot-1').serialized, bytes(live), `${label}: the slot holds the live game as it is`);
      await replaceCurrentSaveAsync(otherPlain.game, live, { storage, indexedDB: db });
      const { game: loaded } = await loadSaveSlotAsync('slot-1', otherPlain.game, { storage, indexedDB: db });
      const expected = play(structuredClone(live), view);
      play(loaded, view).forEach((step, xun) => sameText(step, expected[xun], `${label}: xun ${xun + 1}`));
      assert.equal(new Set(expected).size, 36, 'every xun changes the save');
    }
  });
}

test('overwriting keeps the slot name, replaces the game and its tables, and touches no other slot', async () => {
  const { db } = await browserWith(native);
  await store('slot-1', native.game, db);
  await store('slot-3', native.game, db);
  await renameSaveSlotAsync('slot-1', '主線', db);
  // The live game is now a plain one; the tables under "current" belong to the native save.
  assert.deepEqual(await store('slot-1', plain.game, db), { ok: true });
  const { slots } = await listSaveSlotsAsync(db);
  assert.deepEqual([slots[0].name, slots[0].sectName, slots[0].native], ['主線', plain.game.sectName, false]);
  assert.equal(storedRecords(db, 'native-archive').has('slot-1'), false, 'a plain save never keeps native tables');
  assert.deepEqual([slots[2].sectName, slots[2].native], [native.game.sectName, true]);

  assert.deepEqual(await clear('slot-1', db), { ok: true });
  const cleared = await listSaveSlotsAsync(db);
  assert.deepEqual(cleared.slots[0], { id: 'slot-1', status: 'empty' });
  assert.equal(cleared.slots[2].status, 'ready');
  await clear('slot-3', db);
  assert.deepEqual([...storedRecords(db, 'saves').keys()], ['current'], 'clearing leaves nothing behind');
  assert.deepEqual([...storedRecords(db, 'native-archive').keys()], ['current']);
});

for (const [label, input, expected] of [
  ['plain text', '主線', '主線'],
  ['outer and repeated spaces', '  第二輪  試玩\n', '第二輪 試玩'],
  ['markup is kept as text', '<b>"&\'</b>', '<b>"&\'</b>'],
  ['emoji joined from several characters', '👨‍👩‍👧 家族', '👨‍👩‍👧 家族'],
  ['direction overrides are dropped', '\u202eabc\u202c', 'abc'],
  ['exactly 20 characters', '宗'.repeat(20), '宗'.repeat(20)],
  ['20 characters outside the basic plane', '𠮷'.repeat(20), '𠮷'.repeat(20)],
  ['21 characters', '宗'.repeat(21), null],
  ['empty', '', null],
  ['only spaces', ' \t\u3000', null],
  ['only invisible characters', '\u200b\u200d', null],
  ['missing', undefined, null],
]) {
  test(`renaming a slot: ${label}`, async () => {
    const { db } = await browserWith(plain);
    await store('slot-1', plain.game, db);
    await renameSaveSlotAsync('slot-1', '原名', db);
    const before = dumpDatabase(db);
    const result = await renameSaveSlotAsync('slot-1', input, db);
    assert.equal(result.ok, expected !== null);
    assert.equal((await listSaveSlotsAsync(db)).slots[0].name, expected ?? '原名');
    if (expected === null) {
      assert.match(result.message, /名稱/);
      sameText(dumpDatabase(db), before, 'a refused name');
    } else assert.deepEqual(normalizeSaveSlotName(expected), { ok: true, name: expected });
  });
}

test('an empty slot cannot be renamed', async () => {
  const { db } = await browserWith(plain);
  assert.equal((await renameSaveSlotAsync('slot-1', '主線', db)).reason, 'empty');
  assert.equal((await listSaveSlotsAsync(db)).slots[0].status, 'empty');
});

const summaryKey = 'slot-1:summary';
for (const { name, damage, status, load, native: hasTables } of [
  { name: 'the save is not JSON', damage: (saves) => saves.set('slot-1', { version: 26, savedAt: 1, serialized: '{' }), status: 'ready', load: 'broken' },
  { name: 'the save has the wrong shape', damage: (saves) => saves.set('slot-1', { version: 26, savedAt: 1, serialized: '{"version":26,"disciples":[]}' }), status: 'ready', load: 'broken' },
  { name: 'the save has no text', damage: (saves) => saves.set('slot-1', { version: 26 }), status: 'ready', load: 'broken' },
  { name: 'the save is gone', damage: (saves) => saves.delete('slot-1'), status: 'ready', load: 'empty' },
  { name: 'the summary is gone', damage: (saves) => saves.delete(summaryKey), status: 'ready', load: 'ok', native: true },
  { name: 'the summary is damaged', damage: (saves) => saves.set(summaryKey, { sectName: 7 }), status: 'ready', load: 'ok', native: true },
  { name: 'both are damaged', damage: (saves) => { saves.set(summaryKey, 'x'); saves.set('slot-1', 5); }, status: 'broken', load: 'broken' },
  { name: 'the native tables are gone', damage: (saves, tables) => tables.delete('slot-1'), status: 'ready', load: 'ok', native: false },
  { name: 'the native tables belong to another import', damage: (saves, tables) => tables.set('slot-1', { ...tables.get('slot-1'), importKey: 'other' }), status: 'ready', load: 'ok', native: false },
]) {
  test(`a damaged slot never harms the current save: ${name}`, async () => {
    const { db, storage } = await browserWith(native);
    await store('slot-1', native.game, db);
    await saveGameAsync(plain.game, storage, db);
    damage(storedRecords(db, 'saves'), storedRecords(db, 'native-archive'));
    const before = dumpDatabase(db);
    const [slot] = (await listSaveSlotsAsync(db)).slots;
    assert.equal(slot.status, status);
    if (status === 'ready') assert.equal(slot.sectName, native.game.sectName);

    const result = await loadSaveSlotAsync('slot-1', plain.game, { storage, indexedDB: db });
    if (load === 'ok') {
      assert.equal(result.ok, true);
      assert.equal(result.archiveMissing, !hasTables);
      await assertCurrentIs({ game: native.game, archive: hasTables ? native.archive : null }, { db, storage }, 'loaded');
    } else {
      assert.deepEqual([result.ok, result.reason], [false, load]);
      sameText(dumpDatabase(db), before, 'database');
      sameText(storage.values.get(SAVE_KEY), bytes(plain.game), 'localStorage copy');
    }
    // Whatever is wrong with a slot, it can be cleared and used again.
    assert.deepEqual(await clear('slot-1', db), { ok: true });
    assert.equal((await listSaveSlotsAsync(db)).slots[0].status, 'empty');
    assert.deepEqual(await store('slot-1', plain.game, db), { ok: true });
    assert.equal((await loadSaveSlotAsync('slot-1', otherPlain.game, { storage, indexedDB: db })).ok, true);
  });
}

const WRITES = {
  'storing into an empty slot': ({ db }) => writeSaveSlotAsync('slot-2', native.game, null, db),
  'overwriting a slot': ({ db }, seen) => writeSaveSlotAsync('slot-1', native.game, seen, db),
  'renaming a slot': ({ db }) => renameSaveSlotAsync('slot-1', '新名', db),
  'clearing a slot': ({ db }, seen) => clearSaveSlotAsync('slot-1', seen, db),
  'loading a slot': ({ db, storage }) => loadSaveSlotAsync('slot-1', native.game, { storage, indexedDB: db }),
  'restoring the backup': ({ db, storage }) => loadSaveSlotAsync(AUTO_BACKUP_ID, native.game, { storage, indexedDB: db }),
  'importing a file': ({ db, storage }) => replaceCurrentSaveAsync(otherPlain.game, native.game, { storage, indexedDB: db }),
  'importing a native save': ({ db, storage }) => replaceCurrentSaveAsync(otherNative.game, native.game, { storage, indexedDB: db, nativeArchive: otherNative.archive }),
};

/** Current: a native save. Slot 1 and the backup: other native saves. */
async function busyBrowser() {
  const browser = await browserWith(otherNative);
  await store('slot-1', otherNative.game, browser.db);
  await replaceCurrentSaveAsync(plain.game, otherNative.game, { storage: browser.storage, indexedDB: browser.db });
  await saveGameAsync(native.game, browser.storage, browser.db, native.archive);
  return browser;
}

for (const [name, write] of Object.entries(WRITES)) {
  test(`a write that stops part-way changes nothing: ${name}`, async () => {
    const browser = await busyBrowser();
    const { db, storage } = browser;
    const seen = await savedAt('slot-1', db);
    const before = dumpDatabase(db);
    const mirror = storage.values.get(SAVE_KEY);
    let step = 0;
    for (; ; step += 1) {
      const [errorName, reason] = step % 2 ? ['QuotaExceededError', 'quota'] : ['AbortError', 'interrupted'];
      db.fault = { after: step, name: errorName };
      const result = await write(browser, seen);
      const { hit } = db.fault;
      db.fault = null;
      if (!hit) {
        assert.equal(result.ok, true, 'without a fault the same call succeeds');
        break;
      }
      assert.deepEqual([result.ok, result.reason], [false, reason], `fault at write ${step + 1}`);
      sameText(dumpDatabase(db), before, `fault at write ${step + 1} leaves every save intact`);
      sameText(storage.values.get(SAVE_KEY), mirror, 'localStorage copy');
    }
    assert.ok(step >= 1, 'at least one write was interrupted');
    assert.ok(dumpDatabase(db) !== before, 'the successful call did write');
  });
}

test('running out of space is reported and keeps both the slot and the current save', async () => {
  const browser = await busyBrowser();
  const { db, storage } = browser;
  const before = dumpDatabase(db);
  db.quota = before.length / 2;
  for (const name of ['storing into an empty slot', 'loading a slot', 'importing a file', 'importing a native save']) {
    const result = await WRITES[name](browser, null);
    assert.deepEqual([result.ok, result.reason, result.message], [false, 'quota', '瀏覽器儲存空間不足'], name);
    sameText(dumpDatabase(db), before, name);
  }
  sameText(storage.values.get(SAVE_KEY), bytes(native.game), 'localStorage copy');
});

for (const [name, indexedDB] of [['is missing', () => undefined], ['cannot be opened', () => Object.assign(createMemoryIndexedDB(), { blocked: true })]]) {
  test(`when IndexedDB ${name}, slots explain why and the ordinary save still works`, async () => {
    const db = indexedDB();
    const storage = createMemoryStorage([[SAVE_KEY, bytes(plain.game)]]);
    const list = await listSaveSlotsAsync(db ?? null);
    assert.deepEqual([list.ok, list.reason], [false, 'unavailable']);
    assert.match(list.message, /IndexedDB/);
    for (const result of [
      await writeSaveSlotAsync('slot-1', plain.game, null, db ?? null),
      await renameSaveSlotAsync('slot-1', '主線', db ?? null),
      await clearSaveSlotAsync('slot-1', null, db ?? null),
      await loadSaveSlotAsync('slot-1', plain.game, { storage, indexedDB: db ?? null }),
      await replaceCurrentSaveAsync(otherPlain.game, plain.game, { storage, indexedDB: db ?? null }),
    ]) assert.deepEqual([result.ok, result.reason], [false, 'unavailable']);
    sameText(storage.values.get(SAVE_KEY), bytes(plain.game), 'an import that cannot be backed up does not happen by itself');

    const forced = await replaceCurrentSaveAsync(otherPlain.game, plain.game, { backup: false, storage, indexedDB: db ?? null });
    assert.deepEqual([forced.ok, forced.backedUp], [true, false]);
    sameText(storage.values.get(SAVE_KEY), bytes(otherPlain.game), 'forced import');
  });
}

test('importing the same file twice still leaves the earlier progress in the backup', async () => {
  const { db, storage } = await browserWith(plain);
  await replaceCurrentSaveAsync(clone(otherPlain.game), plain.game, { storage, indexedDB: db });
  const again = await replaceCurrentSaveAsync(clone(otherPlain.game), otherPlain.game, { storage, indexedDB: db });
  assert.deepEqual([again.ok, again.backedUp], [true, false]);
  const restored = await loadSaveSlotAsync(AUTO_BACKUP_ID, otherPlain.game, { storage, indexedDB: db });
  sameText(bytes(restored.game), bytes(plain.game), 'backup');
});

// A JSON file never carries the native tables, so the ones in the browser have to match it.
for (const { name, current, tables = current, file, unmarked = false, keeps } of [
  { name: 'the file came from this very import', current: native, file: native, keeps: true },
  { name: 'the same, stored before imports were marked', current: native, file: native, unmarked: true, keeps: true },
  { name: 'the file came from another import', current: native, file: otherNative, keeps: false },
  { name: 'another import, stored before imports were marked', current: native, file: otherNative, unmarked: true, keeps: false },
  { name: 'the file is a plain save', current: native, file: plain, keeps: false },
  { name: 'left-over tables that match the file', current: plain, tables: native, file: native, unmarked: true, keeps: true },
  { name: 'left-over tables that do not match the file', current: plain, tables: native, file: otherNative, unmarked: true, keeps: false },
]) {
  test(`an imported file only gets native tables that are its own: ${name}`, async () => {
    const { db, storage } = await browserWith(tables);
    if (current !== tables) await saveGameAsync(current.game, storage, db);
    if (unmarked) delete storedRecords(db, 'native-archive').get('current').importKey;
    const result = await replaceCurrentSaveAsync(clone(file.game), current.game, { storage, indexedDB: db });
    assert.equal(result.ok, true);
    assert.equal(result.archiveMissing, Boolean(file.archive) && !keeps);
    await assertCurrentIs({ game: file.game, archive: keeps ? file.archive : null }, { db, storage }, name);
    const { backup } = await listSaveSlotsAsync(db);
    if (current !== file) assert.equal(backup.native, Boolean(current.archive));
  });
}

test('native tables left by another tab are not shown for this save', async () => {
  const { db, storage } = await browserWith(native);
  await saveGameAsync(otherNative.game, storage, db);
  assert.equal(await loadNativeSaveArchiveAsync(db, otherNative.game), null);
  assert.deepEqual(await loadNativeSaveArchiveAsync(db, native.game), native.archive);
});

test('a slot changed in another tab is not overwritten or cleared unseen', async () => {
  const { db } = await browserWith(plain);
  await writeSaveSlotAsync('slot-1', otherPlain.game, null, db);
  const before = dumpDatabase(db);
  for (const result of [
    await writeSaveSlotAsync('slot-1', plain.game, null, db),
    await clearSaveSlotAsync('slot-1', 1, db),
  ]) assert.deepEqual([result.ok, result.reason], [false, 'changed']);
  sameText(dumpDatabase(db), before, 'database');
});
