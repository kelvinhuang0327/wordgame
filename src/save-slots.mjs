import {
  createGamePersistenceSnapshot, createNativeArchiveRecord, currentSeasonLabel, isValidGameSave, LARGE_SAVE_ID,
  LARGE_SAVE_STORE, migrateGameSave, mirrorCurrentSave, NATIVE_ARCHIVE_STORE, nativeImportKey, nextSaveTime,
  openLargeSaveDatabase, SAVE_VERSION, saveGameAsync,
} from './game.mjs';

/**
 * Named save slots and the automatic backup live beside the current save, in the
 * same two IndexedDB stores. They only add records, so the database version stays
 * at 2 and tabs running older code keep working.
 *
 * Every change is one transaction: a game, its summary and its native tables are
 * all stored or not at all, and a failed write leaves the earlier records intact.
 */
export const SAVE_SLOT_IDS = Object.freeze(['slot-1', 'slot-2', 'slot-3']);
export const AUTO_BACKUP_ID = 'auto-backup';
export const SAVE_SLOT_NAME_LIMIT = 20;

const FAILURE_MESSAGES = Object.freeze({
  unavailable: '這個瀏覽器目前不能使用存檔欄位（IndexedDB 無法開啟，可能是無痕模式或已被停用）',
  quota: '瀏覽器儲存空間不足',
  interrupted: '瀏覽器中斷了這次存取',
  empty: '這一格是空的',
  broken: '這一格的資料已損壞，無法讀取',
  changed: '這一格剛在另一個分頁變更過，請再確認一次',
});

const failure = (reason) => ({ ok: false, reason, message: FAILURE_MESSAGES[reason] });
const writeFailure = (error) => failure(error?.name === 'QuotaExceededError' ? 'quota' : 'interrupted');
const summaryId = (id) => `${id}:summary`;
const isRecord = (value) => Boolean(value) && typeof value === 'object' && !Array.isArray(value);
const isStoredText = (record) => typeof record?.serialized === 'string';

async function openDatabase(indexedDB) {
  try {
    return await openLargeSaveDatabase(indexedDB);
  } catch {
    return null;
  }
}

/** Run one read-write transaction; anything thrown inside rolls every write back. */
function writeTransaction(database, work) {
  return new Promise((resolve, reject) => {
    const transaction = database.transaction([LARGE_SAVE_STORE, NATIVE_ARCHIVE_STORE], 'readwrite');
    let result;
    let thrown = null;
    const guard = (step) => {
      try {
        step();
      } catch (error) {
        thrown = error;
        transaction.abort();
      }
    };
    // A failed request always ends in an abort, and only then is its reason known.
    transaction.oncomplete = () => resolve(result);
    transaction.onabort = () => reject(thrown ?? transaction.error ?? new Error('Save slot write was aborted.'));
    guard(() => work({
      get(storeName, id, next) {
        const request = transaction.objectStore(storeName).get(id);
        request.onsuccess = () => guard(() => next(request.result ?? null));
      },
      put(storeName, record, id) { transaction.objectStore(storeName).put(record, id); },
      delete(storeName, id) { transaction.objectStore(storeName).delete(id); },
      finish(value) { result = value; },
    }));
  });
}

/** Read several records from one consistent view of the database. */
function readRecords(database, keys) {
  return new Promise((resolve, reject) => {
    const storeNames = [...new Set(keys.map(([storeName]) => storeName))];
    const transaction = database.transaction(storeNames, 'readonly');
    const records = keys.map(() => null);
    let remaining = keys.length;
    keys.forEach(([storeName, id], index) => {
      const request = transaction.objectStore(storeName).get(id);
      request.onsuccess = () => {
        records[index] = request.result ?? null;
        remaining -= 1;
        if (remaining === 0) resolve(records);
      };
      request.onerror = () => reject(request.error ?? new Error('Could not read save slots.'));
    });
  });
}

function parseGame(record) {
  if (!isStoredText(record)) return null;
  try {
    const game = migrateGameSave(JSON.parse(record.serialized));
    return game && isValidGameSave(game) ? game : null;
  } catch {
    return null;
  }
}

function summarize(game, { savedAt, native, name = '', note = '' }) {
  return {
    name,
    note,
    sectName: game.sectName,
    date: currentSeasonLabel(game),
    people: game.disciples.filter((person) => person.alive && !person.leave).length,
    savedAt,
    // The tables needed for the archive pages and the native export.
    native,
    nativeImport: isRecord(game.nativeImportMetadata),
  };
}

function isSummary(value) {
  return isRecord(value) && ['name', 'note', 'sectName', 'date'].every((key) => typeof value[key] === 'string')
    && Number.isInteger(value.people) && Number.isFinite(value.savedAt)
    && typeof value.native === 'boolean' && typeof value.nativeImport === 'boolean';
}

/** Rebuild a lost or damaged summary from the save it describes. */
function recoverSummary(record, archive) {
  const game = parseGame(record);
  return game && summarize(game, {
    savedAt: Number.isFinite(record.savedAt) ? record.savedAt : 0,
    native: archiveMatches(archive, game),
  });
}

function archiveMatches(archive, game) {
  const key = nativeImportKey(game);
  return key !== null && isStoredText(archive) && (!archive.importKey || archive.importKey === key);
}

/**
 * The native tables stored for the current save, if they belong to `game`.
 * Tables written before imports were marked are taken to belong to the save being
 * replaced; failing that, only a matching record count proves them.
 */
function archiveForImportedGame(archive, game, outgoing) {
  const key = nativeImportKey(game);
  if (key === null || !isStoredText(archive)) return null;
  const owner = archive.importKey || nativeImportKey(outgoing);
  const total = Object.values(archive.recordCounts ?? {}).reduce((sum, count) => sum + count, 0);
  const matches = owner ? owner === key : total === game.nativeImportMetadata.archiveRecordCount;
  return matches ? { ...archive, importKey: key } : null;
}

/** Trim a slot name and drop characters that would break or disguise the line it is shown on. */
export function normalizeSaveSlotName(value) {
  const name = String(value ?? '')
    .replace(/[\p{Cc}\s]+/gu, ' ')
    .replace(/[\u200b\u200e\u200f\u202a-\u202e\u2066-\u2069]/g, '')
    .trim();
  if (!/[\p{L}\p{N}\p{P}\p{S}]/u.test(name)) return { ok: false, message: '名稱不可空白' };
  if ([...name].length > SAVE_SLOT_NAME_LIMIT) return { ok: false, message: `名稱最多 ${SAVE_SLOT_NAME_LIMIT} 個字` };
  return { ok: true, name };
}

/** List the three slots and the automatic backup without reading the large saves. */
export async function listSaveSlotsAsync(indexedDB = globalThis.indexedDB) {
  const ids = [...SAVE_SLOT_IDS, AUTO_BACKUP_ID];
  const unavailable = {
    ...failure('unavailable'),
    slots: SAVE_SLOT_IDS.map((id) => ({ id, status: 'empty' })),
    backup: { id: AUTO_BACKUP_ID, status: 'empty' },
  };
  const database = await openDatabase(indexedDB);
  if (!database) return unavailable;
  try {
    const summaries = await readRecords(database, ids.map((id) => [LARGE_SAVE_STORE, summaryId(id)]));
    const entries = [];
    for (const [index, id] of ids.entries()) {
      let summary = summaries[index];
      if (!isSummary(summary)) {
        const [record, archive] = await readRecords(database, [[LARGE_SAVE_STORE, id], [NATIVE_ARCHIVE_STORE, id]]);
        const recovered = recoverSummary(record, archive);
        if (!recovered) {
          entries.push({ id, status: summary || record || archive ? 'broken' : 'empty' });
          continue;
        }
        summary = recovered;
      }
      entries.push({ ...summary, id, status: 'ready' });
    }
    return { ok: true, slots: entries.slice(0, SAVE_SLOT_IDS.length), backup: entries.at(-1) };
  } catch {
    return unavailable;
  }
}

/** Copy the live game, and the native tables that belong to it, into `targetId`. */
function storeLiveCopy(transaction, targetId, { game, serialized, archive, name, note, savedAt }) {
  const native = archiveMatches(archive, game);
  transaction.put(LARGE_SAVE_STORE, { version: SAVE_VERSION, savedAt, serialized }, targetId);
  transaction.put(LARGE_SAVE_STORE, summarize(game, { savedAt, native, name, note }), summaryId(targetId));
  replaceArchive(transaction, targetId, native ? { ...archive, importKey: nativeImportKey(game) } : null);
}

/** Leave `targetId` with exactly this archive, so tables never outlive their save. */
function replaceArchive(transaction, targetId, archive) {
  if (archive) {
    transaction.put(NATIVE_ARCHIVE_STORE, archive, targetId);
    return;
  }
  transaction.get(NATIVE_ARCHIVE_STORE, targetId, (stored) => {
    if (stored) transaction.delete(NATIVE_ARCHIVE_STORE, targetId);
  });
}

/** Another tab stored something here since the player looked at the slot. */
const changedSince = (summary, savedAt) => isSummary(summary) && summary.savedAt !== savedAt;

/**
 * Store the live game in a slot. An overwritten slot keeps the name it was given.
 * `seenSavedAt` is the save time the player was shown, or null for an empty slot.
 */
export async function writeSaveSlotAsync(slotId, game, seenSavedAt, indexedDB = globalThis.indexedDB) {
  if (!SAVE_SLOT_IDS.includes(slotId)) throw new RangeError('Unknown save slot.');
  const database = await openDatabase(indexedDB);
  if (!database) return failure('unavailable');
  try {
    const serialized = JSON.stringify(createGamePersistenceSnapshot(game));
    return await writeTransaction(database, (transaction) => {
      transaction.get(LARGE_SAVE_STORE, summaryId(slotId), (previous) => {
        if (changedSince(previous, seenSavedAt)) {
          transaction.finish(failure('changed'));
          return;
        }
        transaction.finish({ ok: true });
        transaction.get(NATIVE_ARCHIVE_STORE, LARGE_SAVE_ID, (archive) => {
          storeLiveCopy(transaction, slotId, {
            game, serialized, archive, savedAt: Date.now(), name: isSummary(previous) ? previous.name : '',
          });
        });
      });
    });
  } catch (error) {
    return writeFailure(error);
  }
}

export async function renameSaveSlotAsync(slotId, value, indexedDB = globalThis.indexedDB) {
  if (!SAVE_SLOT_IDS.includes(slotId)) throw new RangeError('Unknown save slot.');
  const normalized = normalizeSaveSlotName(value);
  if (!normalized.ok) return { ok: false, reason: 'name', message: normalized.message };
  const database = await openDatabase(indexedDB);
  if (!database) return failure('unavailable');
  try {
    return await writeTransaction(database, (transaction) => {
      const rename = (summary, reason) => {
        if (summary) transaction.put(LARGE_SAVE_STORE, { ...summary, name: normalized.name }, summaryId(slotId));
        transaction.finish(summary ? { ok: true, name: normalized.name } : failure(reason));
      };
      transaction.get(LARGE_SAVE_STORE, summaryId(slotId), (summary) => {
        if (isSummary(summary)) {
          rename(summary);
          return;
        }
        transaction.get(LARGE_SAVE_STORE, slotId, (record) => {
          transaction.get(NATIVE_ARCHIVE_STORE, slotId, (archive) => {
            rename(recoverSummary(record, archive), record ? 'broken' : 'empty');
          });
        });
      });
    });
  } catch (error) {
    return writeFailure(error);
  }
}

export async function clearSaveSlotAsync(slotId, seenSavedAt, indexedDB = globalThis.indexedDB) {
  if (!SAVE_SLOT_IDS.includes(slotId)) throw new RangeError('Unknown save slot.');
  const database = await openDatabase(indexedDB);
  if (!database) return failure('unavailable');
  try {
    return await writeTransaction(database, (transaction) => {
      transaction.get(LARGE_SAVE_STORE, summaryId(slotId), (previous) => {
        if (changedSince(previous, seenSavedAt)) {
          transaction.finish(failure('changed'));
          return;
        }
        transaction.delete(LARGE_SAVE_STORE, slotId);
        transaction.delete(LARGE_SAVE_STORE, summaryId(slotId));
        transaction.delete(NATIVE_ARCHIVE_STORE, slotId);
        transaction.finish({ ok: true });
      });
    });
  } catch (error) {
    return writeFailure(error);
  }
}

/**
 * Make another save the current one. In the same transaction, `outgoing` (the live
 * game) moves to the automatic backup together with its native tables, so either
 * both happen or the current save is untouched. Replacing a save with an identical
 * one keeps the earlier backup.
 */
async function replaceCurrent({ game, serialized, chooseArchive, outgoing, backup = true, note, storage, database }) {
  const outgoingText = backup && outgoing ? JSON.stringify(createGamePersistenceSnapshot(outgoing)) : null;
  const currentSavedAt = nextSaveTime(storage);
  const result = await writeTransaction(database, (transaction) => {
    transaction.get(NATIVE_ARCHIVE_STORE, LARGE_SAVE_ID, (currentArchive) => {
      const archive = chooseArchive(currentArchive);
      const unchanged = outgoingText === serialized && currentArchive?.serialized === archive?.serialized;
      const savedAt = Date.now();
      const backedUp = outgoingText !== null && !unchanged;
      if (backedUp) {
        storeLiveCopy(transaction, AUTO_BACKUP_ID, {
          game: outgoing, serialized: outgoingText, archive: currentArchive, note, savedAt,
        });
      }
      transaction.put(LARGE_SAVE_STORE, { version: SAVE_VERSION, savedAt: currentSavedAt, serialized }, LARGE_SAVE_ID);
      replaceArchive(transaction, LARGE_SAVE_ID, archive);
      transaction.finish({ ok: true, game, backedUp, archiveMissing: !archive && nativeImportKey(game) !== null });
    });
  });
  mirrorCurrentSave(serialized, storage, currentSavedAt);
  return result;
}

/** Load a slot, or restore the automatic backup, after backing up the live game. */
export async function loadSaveSlotAsync(id, outgoing, {
  note = '', storage = globalThis.localStorage, indexedDB = globalThis.indexedDB,
} = {}) {
  if (id !== AUTO_BACKUP_ID && !SAVE_SLOT_IDS.includes(id)) throw new RangeError('Unknown save slot.');
  const database = await openDatabase(indexedDB);
  if (!database) return failure('unavailable');
  let record;
  let archive;
  try {
    [record, archive] = await readRecords(database, [[LARGE_SAVE_STORE, id], [NATIVE_ARCHIVE_STORE, id]]);
  } catch {
    return failure('interrupted');
  }
  if (!record) return failure('empty');
  const game = parseGame(record);
  if (!game) return failure('broken');
  try {
    return await replaceCurrent({
      game, outgoing, note, storage, database,
      // Keep the stored text as it is; migration runs on read, like any other save.
      serialized: record.serialized,
      chooseArchive: () => (archiveMatches(archive, game) ? archive : null),
    });
  } catch (error) {
    return writeFailure(error);
  }
}

/**
 * Make `game` (an imported file, a native import or a new sect) the current save.
 * `nativeArchive` holds the tables of a native import. With `backup: false`, a browser
 * without IndexedDB falls back to the ordinary save.
 */
export async function replaceCurrentSaveAsync(game, outgoing, {
  backup = true, note = '', nativeArchive = null, storage = globalThis.localStorage, indexedDB = globalThis.indexedDB,
} = {}) {
  const database = await openDatabase(indexedDB);
  if (!database) {
    if (backup) return failure('unavailable');
    return await saveGameAsync(game, storage, null, nativeArchive)
      ? { ok: true, game, backedUp: false, archiveMissing: nativeImportKey(game) !== null }
      : failure('unavailable');
  }
  try {
    const archiveRecord = nativeArchive ? createNativeArchiveRecord(nativeArchive, game) : null;
    return await replaceCurrent({
      game, outgoing, backup, note, storage, database,
      serialized: JSON.stringify(createGamePersistenceSnapshot(game)),
      chooseArchive: (current) => archiveRecord ?? archiveForImportedGame(current, game, outgoing),
    });
  } catch (error) {
    return writeFailure(error);
  }
}
