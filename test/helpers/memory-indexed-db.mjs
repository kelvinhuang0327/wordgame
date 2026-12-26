/**
 * An in-memory IndexedDB with real transaction rules: writes are staged, records are
 * cloned, a transaction commits only when no request is left, and a failed write or an
 * abort drops everything the transaction staged. `fault` makes later writes fail.
 */
export function createMemoryIndexedDB({ databases = new Map() } = {}) {
  const factory = { databases, openedVersions: [], fault: null, quota: Infinity, blocked: false };
  const text = (value) => JSON.stringify(value) ?? '';

  function openTransaction(state, names, mode) {
    const scope = [names].flat();
    const staged = new Map();
    const queue = [];
    let status = 'active';
    let scheduled = false;
    const transaction = { error: null, objectStore, abort: () => finish(null) };

    function finish(error) {
      if (status !== 'active') throw new DOMException('Transaction already finished.', 'InvalidStateError');
      status = 'aborted';
      transaction.error = error;
      queueMicrotask(() => transaction.onabort?.());
    }

    function commit() {
      const merged = new Map([...state.stores].map(([name, records]) => [name, new Map(records)]));
      for (const [name, id, value] of staged.values()) {
        if (value === undefined) merged.get(name).delete(id);
        else merged.get(name).set(id, value);
      }
      const size = [...merged.values()].flatMap((records) => [...records.values()])
        .reduce((sum, value) => sum + text(value).length, 0);
      if (staged.size && size > factory.quota) {
        finish(new DOMException('Out of space.', 'QuotaExceededError'));
        return;
      }
      status = 'committed';
      state.stores = merged;
      transaction.oncomplete?.();
    }

    function pump() {
      scheduled = false;
      if (status !== 'active') return;
      const next = queue.shift();
      if (!next) {
        commit();
        return;
      }
      next();
      schedule();
    }

    function schedule() {
      if (scheduled) return;
      scheduled = true;
      setImmediate(pump);
    }

    function objectStore(name) {
      if (!scope.includes(name)) throw new DOMException(`No store ${name}.`, 'NotFoundError');
      const request = (run) => {
        if (status !== 'active') throw new DOMException('Transaction is over.', 'TransactionInactiveError');
        const result = {};
        queue.push(() => run(result));
        schedule();
        return result;
      };
      const write = (id, value) => {
        if (mode !== 'readwrite') throw new DOMException('Read only.', 'ReadOnlyError');
        const copy = structuredClone(value);
        return request((result) => {
          if (factory.fault && factory.fault.after-- <= 0) {
            const error = new DOMException('Injected fault.', factory.fault.name);
            factory.fault.hit = true;
            result.error = error;
            result.onerror?.();
            finish(error);
            return;
          }
          staged.set(`${name}/${id}`, [name, id, copy]);
          result.onsuccess?.();
        });
      };
      return {
        get: (id) => request((result) => {
          const pending = staged.get(`${name}/${id}`);
          result.result = structuredClone(pending ? pending[2] : state.stores.get(name).get(id));
          result.onsuccess?.();
        }),
        put: (value, id) => write(id, value),
        delete: (id) => write(id, undefined),
      };
    }

    schedule();
    return transaction;
  }

  factory.open = (name, version) => {
    const request = {};
    factory.openedVersions.push(version);
    setImmediate(() => {
      if (factory.blocked) {
        request.error = new DOMException('Storage is off.', 'InvalidStateError');
        request.onerror?.();
        return;
      }
      const state = databases.get(name) ?? { version: 0, stores: new Map() };
      databases.set(name, state);
      request.result = {
        objectStoreNames: { contains: (store) => state.stores.has(store) },
        createObjectStore: (store) => { state.stores.set(store, new Map()); },
        transaction: (names, mode = 'readonly') => openTransaction(state, names, mode),
      };
      if (version > state.version) {
        state.version = version;
        request.onupgradeneeded?.();
      }
      request.onsuccess?.();
    });
    return request;
  };
  return factory;
}

export const DATABASE_NAME = 'wordgame-local-save-v1';

export const storedRecords = (factory, store) => factory.databases.get(DATABASE_NAME)?.stores.get(store) ?? new Map();

/** Everything in the database, as one comparable string. */
export const dumpDatabase = (factory) => JSON.stringify(['saves', 'native-archive']
  .map((store) => [...storedRecords(factory, store)].sort(([left], [right]) => (left < right ? -1 : 1))));

export function createMemoryStorage(entries = []) {
  const values = new Map(entries);
  return {
    values,
    reads: [],
    getItem(key) { this.reads.push(key); return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, String(value)); },
    removeItem(key) { values.delete(key); },
  };
}
