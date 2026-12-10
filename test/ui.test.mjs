import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { advanceNativeLeaveEvent as nativeAdvanceNativeLeaveEvent, advanceSeason as nativeAdvanceSeason, createGame, createNativeAddayGuest as nativeCreateNativeAddayGuest, currentSeasonLabel, getExplorationStatus, getNativeMainPeakUpgrade, getProductionXunCosts, isValidGameSave, loadSavedGame, loadSavedGameAsync, loadNativeSaveArchiveAsync, migrateGameSave, NATIVE_AGE_TICKS_PER_YEAR, NATIVE_ADDAY_GUEST_FOLLOWUP_EVENT, NATIVE_BOOK_WRITE_XUNS, SAVE_KEY, saveGameAsync, setBookWriter, setExplorationLeader } from '../src/game.mjs';
import { EQUIPMENT_CATEGORIES, EQUIPMENT_TIERS, NATIVE_AUTOSELECT_MODE, NATIVE_EQUIPMENT_EFFECT_LENGTH, NATIVE_FAMILY_NAMES, NATIVE_INITIAL_TRAIT_IDS, NATIVE_INITIAL_TRAIT_GONGDE_ADJUSTMENTS, NATIVE_RESOURCE_LABELS } from '../src/data.mjs';
import { decodeNativeWorkRoleCode } from '../src/native-roles.mjs';
import { parseLosslessJson } from '../src/native-int64.mjs';
import { NATIVE_HELP_CONTENT } from '../src/native-help-content.mjs';
import { generateNativeEquipmentSoulFace } from '../src/native-person-appearance.mjs';
import { createNativeUnityRandom, setNativeUnityRandomSource } from '../src/native-unity-rng.mjs';
import {
  buildNativeAllneimenHelp,
  buildNativePeoplesHelp,
  buildNativePeoplespeedHelp,
  buildNativeWaimenmaxHelp,
  getNativeOverviewTooltip,
  NATIVE_OVERVIEW_TOOLTIP_CONTENT,
} from '../src/native-overview-help.mjs';

const handlers = new Map();
const documentHandlers = new Map();

function withExplicitTestIntegerRange(rng) {
  if (typeof rng !== 'function' || typeof rng.rangeInt === 'function'
    || typeof rng.nextUint32 === 'function') return rng;
  rng.rangeInt = (minInclusive, maxExclusive) => {
    if (minInclusive === maxExclusive) return minInclusive;
    const sample = rng();
    if (typeof sample !== 'number' || !Number.isFinite(sample) || sample < 0 || sample > 1) {
      throw new RangeError('test integer Range sample must be a finite Random.value');
    }
    return minInclusive + Math.floor(Math.min(sample, 1 - Number.EPSILON)
      * (maxExclusive - minInclusive));
  };
  return rng;
}

function advanceSeason(game, rng) {
  return nativeAdvanceSeason(game, rng === undefined ? undefined : withExplicitTestIntegerRange(rng));
}

function advanceNativeLeaveEvent(game, person, rng, ...rest) {
  return nativeAdvanceNativeLeaveEvent(
    game, person, rng === undefined ? undefined : withExplicitTestIntegerRange(rng), ...rest,
  );
}

function markNativeApprenticeListsKnownForFixture(game) {
  for (const person of game.disciples ?? []) {
    person.apprenticeIds ??= [];
    person.nativeApprenticesKnown = true;
    // These UI cases advance a guest timer that is checked before per-person
    // adday. Give the earlier relationship-proposal pass complete fixture
    // inputs and a job that misses the event-81 creator branch, so the guest
    // expiry assertion is not gated by an unrelated unknown RNG prefix.
    person.nativeRelationshipsKnown = true;
    person.nativePartnerKnown = true;
    person.partnerId ??= null;
    person.nativeMasterKnown = true;
    person.masterId ??= -1;
    person.nativeEnemy0Known = true;
    person.enemy0 ??= -1;
    person.nativeLevelL ??= 0;
    person.nativeTagsKnown = true;
    person.nativeFriendsKnown = true;
    person.tags ??= [];
    person.friends ??= [];
    person.refriends ??= [];
    person.nativeJob = 1;
  }
}

function createNativeAddayGuest(game, source, rng, ...rest) {
  return nativeCreateNativeAddayGuest(
    game, source, rng === undefined ? undefined : withExplicitTestIntegerRange(rng), ...rest,
  );
}
let fightteamRosterNode = null;
let simulateFightteamRosterReplacement = false;
let bookWriterFocusCount = 0;
const bookWriterSelectNode = { focus() { bookWriterFocusCount += 1; } };
let nativeMarketFocusButton = null;
let nativeMarketFocusButtonSelector = null;
let nativeMarketFocusHeading = null;
let renderedAppMarkup = '';
const app = {
  get innerHTML() { return renderedAppMarkup; },
  set innerHTML(markup) {
    renderedAppMarkup = markup;
    if (simulateFightteamRosterReplacement && fightteamRosterNode) {
      fightteamRosterNode = { ...fightteamRosterNode, scrollTop: 0 };
    }
  },
  addEventListener(type, handler) { handlers.set(type, handler); },
  querySelector(selector) {
    if (selector === '[data-native-initial-gongde-total]') return nativeTraitGongdeTotal;
    if (selector === '[data-fightteam-roster]') return fightteamRosterNode;
    if (selector === '[data-book-writer]') return bookWriterSelectNode;
    if (selector.startsWith('[data-action="native-market-trade"]')) {
      nativeMarketFocusButtonSelector = selector;
      return nativeMarketFocusButton;
    }
    if (selector === '.native-market-hero h1') return nativeMarketFocusHeading;
    return null;
  },
};
const nativeTraitGongdeTotal = { textContent: '' };
const toast = { textContent: '', className: '' };
function withNativeRandom(value) {
  const source = Array.isArray(value)
    ? () => value.shift() ?? 0.99
    : () => value;
  // This UI fixture intentionally models integer choices by scaling its
  // deterministic value sequence. Production Unity integer Range is tested
  // separately with raw uint32 providers in native-unity-rng.test.mjs.
  source.rangeInt = (minInclusive, maxExclusive) => {
    if (minInclusive === maxExclusive) return minInclusive;
    const sample = Math.max(0, Math.min(1 - Number.EPSILON, Number(source())));
    const offset = Math.floor(sample * Math.abs(maxExclusive - minInclusive));
    return (minInclusive < maxExclusive
      ? minInclusive + offset
      : minInclusive - offset) | 0;
  };
  return setNativeUnityRandomSource(source);
}
function nativeFaceVector(personId, sexCode) {
  const appearance = Array(22).fill(0);
  appearance[0] = personId;
  appearance[1] = sexCode;
  return appearance;
}
const savedGame = createGame('測試宗門');
savedGame.disciples[0].nativeLegacyId = 77;
savedGame.disciples[0].nativeLegacyIdKnown = true;
savedGame.nativeLegacyRecords = [{
  id: 77,
  name: '',
  cond: { c0: [1, 1], c1: [2, 1, 1, 1, 1, 1, 1, 1], c2: Array(8).fill(1), c3: Array(9).fill(1), c4: [1, 1, 1, 1, 1, 2] },
  effect: Array(11).fill(0),
}];
savedGame.techniques.push({
  id: 3,
  name: '金神行篇卷壹',
  cultivation: 0,
  effects: [0, 0, 0],
  description: '條件槽與單一效果槽部分還原。',
  nativeWritten: true,
  nativeAuthorId: 1,
  nativeCompletedAt: 0,
  nativeGenerationStatus: 'generated-partial',
  nativeBookRecord: {
    authorId: 1,
    cond: { c0: [1, 1], c1: [2, 1, 1, 1, 1, 1, 1, 1], c2: [1, 1, 1, 1, 1, 1, 1, 1], c3: [1, 2, 1, 1, 1, 1, 1, 1, 1], c4: [1, 1, 1, 1, 1, 1] },
    effect: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 4.5],
    selectedEffectIndex: 10,
    effectBase: 3,
    effectScaleLevel: 2,
    effectScaleConfidence: 'hash-pinned-arm64-field-load',
    generationModel: 'hash-pinned-static-partial',
    titleKnown: true,
    baseName: '金神行篇',
    unityRandomParity: false,
  },
  nativeEffectRecipients: { applied: 1, conditionMismatch: 1, unknown: 0 },
});
savedGame.disciples[0].nativeRelationshipsKnown = true;
savedGame.disciples[0].nativeLevelL = 3;
savedGame.disciples[0].nativeBookIds = [savedGame.techniques[0].id];
savedGame.disciples[0].sexCode = 3;
savedGame.disciples[0].friends = [2];
savedGame.disciples[2].nativeLevelL = 1;
savedGame.disciples[1].nativeRelationshipsKnown = true;
savedGame.disciples[1].sexCode = 4;
savedGame.disciples[0].realm = 1;
savedGame.resources.stones = 1_000_000;
savedGame.resources.nativeItems = Object.fromEntries(Array.from({ length: 7 }, (_, index) => [index + 1, 1_000_000]));
savedGame.resources.nativeItems[10] = 1_000;
savedGame.resources.pillItems[0] = 2;
savedGame.resources.pills += 2;
savedGame.disciples[0].attack = 30;
savedGame.disciples[0].injury = 1;
savedGame.equipment[1].level = 1;
savedGame.equipment[1].mar = true;
let saved = JSON.stringify(savedGame);
let savedBeforeNewGame = null;

function createMemoryIndexedDB() {
  const stores = new Map();
  const database = {
    objectStoreNames: { contains: (name) => stores.has(name) },
    createObjectStore(name) { stores.set(name, new Map()); },
    transaction(names) {
      const transaction = {
        objectStore(name) {
          const store = stores.get(name);
          return {
            get(key) {
              const request = {};
              queueMicrotask(() => {
                request.result = store.get(key);
                request.onsuccess?.();
              });
              return request;
            },
            put(value, key) {
              store.set(key, value);
              queueMicrotask(() => transaction.oncomplete?.());
            },
          };
        },
      };
      return transaction;
    },
  };
  return {
    currentSave() { return stores.get('saves')?.get('current'); },
    open() {
      const request = { result: database };
      queueMicrotask(() => {
        request.onupgradeneeded?.();
        queueMicrotask(() => request.onsuccess?.());
      });
      return request;
    },
  };
}

const memoryIndexedDB = createMemoryIndexedDB();

globalThis.localStorage = {
  getItem(key) {
    if (key === SAVE_KEY) return saved;
    if (key === `${SAVE_KEY}-before-newgame`) return savedBeforeNewGame;
    return null;
  },
  setItem(key, value) {
    if (key === SAVE_KEY) saved = value;
    if (key === `${SAVE_KEY}-before-newgame`) savedBeforeNewGame = value;
  },
  removeItem(key) {
    if (key === `${SAVE_KEY}-before-newgame`) savedBeforeNewGame = null;
  },
};
globalThis.document = {
  querySelector(selector) {
    if (selector === '#app') return app;
    if (selector === '#toast') return toast;
    return null;
  },
  addEventListener(type, handler) { documentHandlers.set(type, handler); },
};

await import('../src/main.mjs');

test('工作峰升級 UI persists the recovered work2 level and money debit', async () => {
  const prior = saved;
  try {
    const fixture = createGame('工作峰測試');
    fixture.nativeSaveMaps = { ints: { work2lv: 1, work5lv: 1, work6lv: 1, waimen: 10 }, floats: { money: 98 }, flags: { work2build: true, work3build: true, work4build: true, work5build: true, work6build: true } };
    fixture.nativeFloats = { money: 98 };
    fixture.resources.stones = 98;
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });
    assert.match(app.innerHTML, /建築等級 1[\s\S]*?升級費用 98 靈石[\s\S]*?data-action="upgrade-native-work-building" data-work-type="2">升級建築/);
    for (const type of [5, 6]) {
      assert.match(app.innerHTML, new RegExp(`data-action="upgrade-native-work-building" data-work-type="${type}">升級建築`));
    }
    for (const type of [3, 4]) {
      assert.doesNotMatch(app.innerHTML, new RegExp(`data-action="upgrade-native-work-building" data-work-type="${type}"`));
    }
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'upgrade-native-work-building', workType: '2' } }) } });
    assert.equal(JSON.parse(saved).nativeSaveMaps.ints.work2lv, 2);
    assert.equal(JSON.parse(saved).nativeSaveMaps.floats.money, 0);
    assert.match(app.innerHTML, /建築等級 2[\s\S]*?data-action="upgrade-native-work-building" data-work-type="2" disabled/);
  } finally {
    saved = prior;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
  }
});

test('鑒寶堂 UI upgrades imported native maps and persists the refreshed sale bonus', async () => {
  const savedBeforeUpgrade = saved;
  try {
    const fixture = createGame('鑒寶堂 UI 測試');
    fixture.nativeSaveMaps = { sf: { gongde: 5, gd11: 2 }, ints: {}, flags: {}, floats: {} };
    fixture.nativeRootEffectKnown = true;
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });

    assert.match(app.innerHTML, /data-native-upgrade-key="gd11"/);
    assert.match(app.innerHTML, /目前第 2 階・素材賣價加成 \+12%・功德 5/);
    assert.match(app.innerHTML, /data-action="upgrade-native-sale-bonus">升級鑒寶堂・3 功德/);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'upgrade-native-sale-bonus' } }) } });
    const upgradedSave = JSON.parse(saved);
    assert.equal(upgradedSave.nativeSaveMaps.sf.gd11, 3);
    assert.equal(upgradedSave.nativeSaveMaps.sf.gongde, 2);
    assert.equal(upgradedSave.nativeRootEffectKnown, true,
      'gd11 is inert for rootEffect indices 0–10 under every fixed prefix');
    assert.match(app.innerHTML, /目前第 3 階・素材賣價加成 \+18%・功德 2/);
    assert.match(app.innerHTML, /data-action="upgrade-native-sale-bonus" disabled aria-disabled="true"/,
      'the next upgrade is disabled when the native gongde balance is below its cost');
  } finally {
    saved = savedBeforeUpgrade;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
  }
});

test('功德設施 UI exposes verified facilities and persists the shared native upgrade callback', async () => {
  const savedBeforeUpgrade = saved;
  try {
    const fixture = createGame('功德設施 UI 測試');
    fixture.nativeSaveMaps = { sf: { gongde: 5, gd0: 1, gd2: 0, gd9: 2 }, ints: {}, flags: {}, floats: {} };
    fixture.nativeRootEffectKnown = true;
    fixture.nativeRootEffectInputsKnown = true;
    fixture.rootEffect[0] = 5;
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });

    for (const [key, name] of [['gd0', '靈泉'], ['gd2', '神獸苑'], ['gd4', '靈雨台'], ['gd9', '洗孽池'], ['gd10', '地圖室']]) {
      assert.match(app.innerHTML, new RegExp(`data-native-upgrade-key="${key}"`));
      assert.match(app.innerHTML, new RegExp(`<h2>${name}</h2>`));
    }
    for (const index of [1, 3]) {
      assert.match(app.innerHTML, new RegExp(`data-action="upgrade-native-gongde-facility" data-gongde-index="${index}">升級未命名設施 gd${index}・1 功德`));
    }
    assert.match(app.innerHTML, /data-action="upgrade-native-gongde-facility" data-gongde-index="0">升級靈泉・2 功德/);
    assert.match(app.innerHTML, /每級減少0\.25%宗門全部弟子的死亡率/);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'upgrade-native-gongde-facility', gongdeIndex: '0' } }) } });
    const upgradedSave = JSON.parse(saved);
    assert.equal(upgradedSave.nativeSaveMaps.sf.gd0, 2);
    assert.equal(upgradedSave.nativeSaveMaps.sf.gongde, 3);
    assert.equal(upgradedSave.nativeRootEffectKnown, true,
      'the UI transaction preserves the prior rootEffect cache until a processed native xun refreshes it');
    assert.match(app.innerHTML, /data-native-upgrade-key="gd0"/);
    assert.match(toast.textContent, /靈泉升至第 2 階，扣除 2 功德/);
  } finally {
    saved = savedBeforeUpgrade;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
  }
});

test('library breakthrough panel uses the native gd8 ledger when native state is present', async () => {
  const savedBeforeUpgrade = saved;
  try {
    const fixture = createGame('冥思閣原生帳本 UI 測試');
    fixture.nativeSaveMaps = { sf: { gongde: 5, gd8: 2 }, ints: {}, flags: {}, floats: {} };
    fixture.rootEffect[8] = 2;
    fixture.nativeRootEffectKnown = true;
    fixture.nativeRootEffectInputsKnown = true;
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'library' } }) } });

    assert.match(app.innerHTML, /data-native-upgrade-key="gd8"/);
    assert.match(app.innerHTML, /冥思閣・gd8[\s\S]*?突破護持・第 2 階/);
    assert.match(app.innerHTML, /目前第 2 階・突破成功率增加 2%・功德 5/);
    assert.match(app.innerHTML, /data-action="upgrade-merit">升級冥思閣・3 功德/);
    assert.doesNotMatch(app.innerHTML, /輪迴功德台/,
      'a native ledger does not display the prototype-only merit-level panel');

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'upgrade-merit' } }) } });
    const upgradedSave = JSON.parse(saved);
    assert.equal(upgradedSave.nativeSaveMaps.sf.gd8, 3);
    assert.equal(upgradedSave.nativeSaveMaps.sf.gongde, 2);
    assert.equal(upgradedSave.meritLevels.breakthrough, fixture.meritLevels.breakthrough,
      'the native callback leaves the prototype merit-level field untouched');
    assert.equal(upgradedSave.rootEffect[8], 2,
      'the cached effect remains until the next processed xun');
    assert.equal(upgradedSave.nativeRootEffectKnown, true);
    assert.match(toast.textContent, /冥思閣升至第 3 階，扣除 3 功德/);
    assert.match(app.innerHTML, /data-action="upgrade-merit" disabled aria-disabled="true"/,
      'the next native upgrade disables when the sf.gongde balance is insufficient');
  } finally {
    saved = savedBeforeUpgrade;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
  }
});

test('legacy local root-effect override disables native gd0–gd10 upgrades but keeps gd11 active', async () => {
  const savedBeforeFixture = saved;
  try {
    const fixture = createGame('舊突破快取覆蓋保護 UI 測試');
    fixture.nativeSaveMaps = { sf: { gongde: 100, gd0: 0, gd8: 2, gd11: 0 }, ints: {}, flags: {}, floats: {} };
    fixture.nativeRootEffectFormulaBlocked = true;
    fixture.nativeRootEffectKnown = false;
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });

    assert.match(app.innerHTML, /data-native-upgrade-key="gd0"[\s\S]*?data-action="upgrade-native-gongde-facility" data-gongde-index="0" disabled aria-disabled="true"/);
    assert.match(app.innerHTML, /gd0–gd10 升級暫停/);
    assert.match(app.innerHTML, /data-action="upgrade-native-sale-bonus">升級鑒寶堂・1 功德/,
      'the independent gd11 sale-price callback remains available');
    assert.doesNotMatch(app.innerHTML, /data-action="upgrade-native-sale-bonus" disabled/);
  } finally {
    saved = savedBeforeFixture;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
  }
});

test('guard formation balance display follows native repair preview and keeps local fallback', async () => {
  const savedBeforeGuardFixture = saved;
  try {
    const nativeFixture = createGame('護山大陣原生帳本 UI 測試');
    nativeFixture.resources.stones = 160;
    nativeFixture.guardFormation = { level: 1, defense: 0 };
    nativeFixture.nativeSaveMaps = { floats: {} };
    saved = JSON.stringify(nativeFixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });

    let guardPanel = app.innerHTML.match(/<section class="panel guard-formation-panel">[\s\S]*?<\/section>/)?.[0] ?? '';
    assert.match(guardPanel, /可用靈石<\/small><b>0<i> 枚<\/i><\/b>/,
      'an empty native float map makes the action preview balance zero even when the demo projection is 160');
    assert.match(guardPanel, /data-action="repair-guard" disabled/,
      'repair availability follows the same zero balance as the displayed amount');
    assert.equal(JSON.parse(saved).resources.stones, 160,
      'reading the native preview does not rewrite the local demo projection');

    const localFixture = createGame('護山大陣本機帳本 UI 測試');
    localFixture.resources.stones = 160;
    localFixture.guardFormation = { level: 1, defense: 0 };
    saved = JSON.stringify(localFixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });

    guardPanel = app.innerHTML.match(/<section class="panel guard-formation-panel">[\s\S]*?<\/section>/)?.[0] ?? '';
    assert.match(guardPanel, /可用靈石<\/small><b>160<i> 枚<\/i><\/b>/,
      'without native float maps, the repair preview and panel retain the saved local amount');
    assert.match(guardPanel, /data-action="repair-guard"[^>]*>修復/,
      'the local amount keeps repair available');
  } finally {
    saved = savedBeforeGuardFixture;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
  }
});

test('overview opens the localized native guide without changing the save', async () => {
  const before = saved;
  try {
    saved = JSON.stringify(createGame('宗門指南 UI 測試'));
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    assert.match(app.innerHTML, /data-action="native-help-open" aria-label="開啟宗門指南" title="指南"/);
    const guideSave = saved;

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-help-open' } }) } });
    assert.match(app.innerHTML, /role="dialog" aria-modal="true" aria-labelledby="native-overview-help-title"/);
    assert.match(app.innerHTML, /所有<span class="native-overview-help__highlight">黃色<\/span>的文字都可以點擊查看詳細/);
    const renderedHelpBody = app.innerHTML.match(/class="native-overview-help__body">([\s\S]*?)<\/div>/)?.[1] ?? '';
    assert.equal((renderedHelpBody.match(/<p>/g) ?? []).length, NATIVE_HELP_CONTENT.length);
    assert.match(app.innerHTML, /class="native-overview-help__backdrop" data-action="native-help-close"/);
    assert.match(app.innerHTML, /class="native-overview-help__close" data-action="native-help-close"/);
    for (const paragraph of NATIVE_HELP_CONTENT.slice(1)) assert.ok(app.innerHTML.includes(paragraph));
    assert.equal((app.innerHTML.match(/class="native-overview-help__body"/g) ?? []).length, 1);
    assert.equal(saved, guideSave, 'opening source-backed help does not mutate the game save');

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-help-close' } }) } });
    assert.doesNotMatch(app.innerHTML, /class="native-overview-help"/);
    assert.equal(saved, guideSave, 'closing source-backed help does not mutate the game save');
  } finally {
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-help-close' } }) } });
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('native waimenspeed overview value opens its localized row help without changing the save', async () => {
  const before = saved;
  try {
    const fixture = createGame('外門招募提示 UI 測試');
    fixture.nativeFloats = { people: 2_500 };
    fixture.nativeSaveMaps = { flags: {}, floats: { ...fixture.nativeFloats }, ints: { waimen: 1, waimenmax: 20 } };
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    assert.match(app.innerHTML, /data-action="native-overview-tooltip-open" data-help-key="waimenspeed" aria-haspopup="dialog"/);
    const tipSave = saved;

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-overview-tooltip-open', helpKey: 'waimenspeed' } }) } });
    assert.match(app.innerHTML, /data-native-help-key="waimenspeed"/);
    assert.match(app.innerHTML, /外門弟子年增長/);
    assert.ok(app.innerHTML.includes(NATIVE_OVERVIEW_TOOLTIP_CONTENT.waimenspeed.text));
    assert.equal(saved, tipSave, 'opening localized row help does not mutate the save');

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-help-close' } }) } });
    assert.doesNotMatch(app.innerHTML, /data-native-help-key="waimenspeed"/);
    assert.equal(saved, tipSave, 'closing localized row help does not mutate the save');
  } finally {
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-help-close' } }) } });
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('native overview tooltips regenerate supported templates and escape imported fallback text', async () => {
  const before = saved;
  try {
    const fixture = createGame('內門名額提示 UI 測試');
    const dynamicHelp = '築基2人各可收2名弟子\n飛升1人各可收9名弟子<script>alert(1)</script>';
    const peopleLimitHelp = '各境界可庇護人數\n來源文字不做改寫';
    fixture.nativeFloats = { people: 1234.5, peoplespeed: 3.25 };
    fixture.nativeSaveMaps = {
      flags: {}, floats: {}, ints: {
        neimen: 12, allneimen: 20, waimen: 4, waimenmax: 9, peoples: 80,
        work0lv: 2, work2lv: 1, work5lv: 0, work6lv: 3, w2: 2, fly: 1,
      },
      helps: {
        allneimen: dynamicHelp,
        waimenmax: '外門弟子容量提示',
        peoplespeed: '每旬增加庇護民眾<script>alert(2)</script>\n依原生存檔資料顯示',
        peoples: peopleLimitHelp,
      },
    };
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    assert.match(app.innerHTML, /data-native-overview-key="allneimen" data-action="native-overview-tooltip-open" data-help-key="allneimen" aria-haspopup="dialog"[^>]*>\/20<\/button>/);
    assert.match(app.innerHTML, /data-native-overview-key="waimenmax" data-action="native-overview-tooltip-open" data-help-key="waimenmax" aria-haspopup="dialog"[^>]*>\/9<\/button>/);
    assert.match(app.innerHTML, /data-action="native-overview-tooltip-open" data-help-key="peoplespeed" aria-haspopup="dialog" aria-label="查看受庇護百姓說明">\+3\.25\/旬<\/button>/);
    assert.match(app.innerHTML, /data-native-overview-key="peoples" data-action="native-overview-tooltip-open" data-help-key="peoples" aria-haspopup="dialog" aria-label="查看庇護人數上限說明">80<\/button>/);
    assert.equal(getNativeOverviewTooltip(fixture, 'allneimen')?.text, dynamicHelp);
    assert.equal(getNativeOverviewTooltip(fixture, 'waimenmax')?.text,
      '基礎 10\n主峰 60\n伏魔峰 30\n丹鼎峰 0\n百器峰 90\n');
    assert.equal(getNativeOverviewTooltip(fixture, 'peoplespeed')?.text, '伏魔峰外門弟子2人 x 0.02');
    assert.equal(getNativeOverviewTooltip(fixture, 'peoples')?.text, peopleLimitHelp);
    assert.equal(getNativeOverviewTooltip(fixture, 'unknown'), null);
    const tipSave = saved;

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-overview-tooltip-open', helpKey: 'allneimen' } }) } });
    assert.match(app.innerHTML, /data-native-help-key="allneimen"/);
    assert.match(app.innerHTML, /內門弟子/);
    assert.ok(app.innerHTML.includes('築基2人各可收2名弟子<br>飛升1人各可收9名弟子'));
    assert.ok(app.innerHTML.includes('&lt;script&gt;alert(1)&lt;/script&gt;'));
    assert.doesNotMatch(app.innerHTML, /<script>alert\(1\)<\/script>/);
    assert.equal(saved, tipSave, 'opening saved dynamic help does not mutate the save');

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-help-close' } }) } });
    assert.doesNotMatch(app.innerHTML, /data-native-help-key="allneimen"/);
    assert.equal(saved, tipSave, 'closing saved dynamic help does not mutate the save');

    for (const [key, title, expectedBody] of [
      ['peoples', '庇護人數上限', '各境界可庇護人數<br>來源文字不做改寫'],
    ]) {
      await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-overview-tooltip-open', helpKey: key } }) } });
      assert.match(app.innerHTML, new RegExp(`data-native-help-key="${key}"`));
      assert.ok(app.innerHTML.includes(title));
      assert.ok(app.innerHTML.includes(expectedBody));
      assert.equal(saved, tipSave, `opening ${key} help does not mutate the save`);
      await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-help-close' } }) } });
      assert.equal(saved, tipSave, `closing ${key} help does not mutate the save`);
    }

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-overview-tooltip-open', helpKey: 'waimenmax' } }) } });
    assert.ok(app.innerHTML.includes('基礎 10<br>主峰 60<br>伏魔峰 30<br>丹鼎峰 0<br>百器峰 90<br>'));
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-help-close' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-overview-tooltip-open', helpKey: 'peoplespeed' } }) } });
    assert.ok(app.innerHTML.includes('伏魔峰外門弟子2人 x 0.02'));
    assert.doesNotMatch(app.innerHTML, /<script>alert\(2\)<\/script>/);
    assert.equal(saved, tipSave, 'generated tooltip content does not mutate the save');
  } finally {
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-help-close' } }) } });
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('allneimen help regenerates from complete live native roster and falls back when inputs are unknown', () => {
  const game = {
    disciples: [
      { alive: true, isPet: false, guest: false, fly: false, leave: false, nativeLevelL: 1, nativeJob: 0 },
      { alive: true, isPet: false, guest: false, fly: false, leave: false, nativeLevelL: 1, nativeJob: 2 },
      { alive: true, isPet: false, guest: true, fly: false, leave: false, nativeLevelL: 1, nativeJob: 0 },
      { alive: true, isPet: false, guest: false, fly: true, leave: false, nativeLevelL: 2, nativeJob: 0 },
      { alive: true, isPet: false, guest: false, fly: false, leave: true, nativeLevelL: 3, nativeJob: 0 },
      { alive: false, isPet: false, guest: false, fly: false, leave: false, nativeLevelL: 4, nativeJob: 0 },
      { alive: true, isPet: true, guest: false, fly: false, leave: false, nativeLevelL: 5, nativeJob: 0 },
    ],
    nativeSaveMaps: { helps: { allneimen: '舊存檔說明' } },
  };

  assert.equal(buildNativeAllneimenHelp(game), '築基2人各可收1名弟子\n');
  assert.equal(getNativeOverviewTooltip(game, 'allneimen')?.text, '築基2人各可收1名弟子\n');
  game.disciples[0].nativeJob = 1;
  assert.equal(buildNativeAllneimenHelp(game), '');
  assert.equal(getNativeOverviewTooltip(game, 'allneimen'), null, 'known empty output does not reuse stale saved text');
  game.disciples[0].nativeJob = -1;
  assert.equal(getNativeOverviewTooltip(game, 'allneimen')?.text, '築基2人各可收1名弟子\n');

  game.disciples[0].nativeOverviewEligibilityKnown = false;
  assert.equal(buildNativeAllneimenHelp(game), null);
  assert.equal(getNativeOverviewTooltip(game, 'allneimen')?.text, '舊存檔說明');
  game.disciples[0].nativeOverviewEligibilityKnown = true;
  game.disciples[0].nativeLevelL = 10;
  assert.equal(buildNativeAllneimenHelp(game), null, 'out-of-range native level leaves inputs unresolved');
});

test('waimenmax and peoplespeed help rebuild from known native integer inputs', () => {
  const game = { nativeSaveMaps: { ints: { work0lv: 2, work2lv: 1, work5lv: 0, work6lv: 3, w2: 2 } } };
  assert.equal(buildNativeWaimenmaxHelp(game), '基礎 10\n主峰 60\n伏魔峰 30\n丹鼎峰 0\n百器峰 90\n');
  assert.equal(buildNativePeoplespeedHelp(game), '伏魔峰外門弟子2人 x 0.02');
  assert.equal(getNativeOverviewTooltip(game, 'waimenmax')?.text, buildNativeWaimenmaxHelp(game));
  assert.equal(getNativeOverviewTooltip(game, 'peoplespeed')?.text, buildNativePeoplespeedHelp(game));

  game.nativeSaveMaps.ints.w2 = 0;
  assert.equal(buildNativePeoplespeedHelp(game), '沒有伏魔堂外門弟子在持續進行保護民眾的行為');
  assert.equal(getNativeOverviewTooltip(game, 'peoplespeed')?.text,
    '沒有伏魔堂外門弟子在持續進行保護民眾的行為');

  const fallback = { nativeSaveMaps: { ints: { work0lv: 'unknown' }, helps: { waimenmax: '已匯入提示' } } };
  assert.equal(buildNativeWaimenmaxHelp(fallback), null);
  assert.equal(getNativeOverviewTooltip(fallback, 'waimenmax')?.text, '已匯入提示');
  assert.equal(buildNativePeoplespeedHelp({ nativeSaveMaps: { helps: { peoplespeed: '舊提示' } } }), null);
});

test('peoples help rebuilds eligible realm lines and the native ascended-population line', () => {
  const game = {
    disciples: [
      { alive: true, isPet: false, guest: false, fly: false, leave: false, nativeLevelL: 1, nativeJob: 0 },
      { alive: true, isPet: false, guest: false, fly: false, leave: false, nativeLevelL: 1, nativeJob: 2 },
      { alive: true, isPet: false, guest: false, fly: false, leave: false, nativeLevelL: 2, nativeJob: 1 },
    ],
    nativeSaveMaps: { ints: { fly: 2 }, helps: { peoples: '舊提示' } },
  };

  assert.equal(buildNativePeoplesHelp(game), '築基2人 x 1000\n飛升2人 x 300000\n');
  assert.equal(getNativeOverviewTooltip(game, 'peoples')?.text, '築基2人 x 1000\n飛升2人 x 300000\n');
  game.disciples[0].nativeJob = 1;
  assert.equal(buildNativePeoplesHelp(game), '飛升2人 x 300000\n', 'ctl1 suppresses realms without an unassigned disciple');
  game.disciples[1].nativeOverviewEligibilityKnown = false;
  assert.equal(buildNativePeoplesHelp(game), null);
  assert.equal(getNativeOverviewTooltip(game, 'peoples')?.text, '舊提示');
});

test('new-game screen exposes localized native initial traits and applies selected IDs to the starting leader', async () => {
  const before = saved;
  const originalFormData = globalThis.FormData;
  try {
    saved = null;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'settings' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    assert.match(app.innerHTML, /<fieldset class="native-start-identity">/);
    assert.match(app.innerHTML, /name="founderSurname"/);
    assert.match(app.innerHTML, /name="founderGivenName"/);
    assert.match(app.innerHTML, /name="founderSexCode" value="3"[^>]*checked/);
    assert.match(app.innerHTML, /name="founderSexCode" value="4"/);
    assert.match(app.innerHTML, /修改相貌/);
    for (const label of ['臉型', '膚色', '眼睛', '瞳色', '眉形', '唇形', '後髮型', '前髮型', '服裝', '髮色', '髮灰度', '髮亮度', '服色']) {
      assert.match(app.innerHTML, new RegExp(label));
    }
    assert.deepEqual(
      [...app.innerHTML.matchAll(/data-native-start-face-selector="(\d+)"/g)].map((match) => Number(match[1])),
      [2, 4, 5, 6, 7, 8, 9],
      'the startup editor exposes every selector-valued native face part',
    );
    assert.deepEqual(
      [...app.innerHTML.matchAll(/data-native-start-face-slider="(\d+)"/g)].map((match) => Number(match[1])),
      [16, 17, 18, 19],
      'the startup editor exposes the native hair hue, grayness, brightness, and clothing hue sliders',
    );
    for (const [slot, min, max] of [[16, 0, 360], [17, 20, 200], [18, 20, 200], [19, 0, 360]]) {
      assert.match(app.innerHTML, new RegExp(`type="range" min="${min}" max="${max}" step="1" value="-?\\d+" data-native-start-face-slider="${slot}"`));
    }
    assert.equal((app.innerHTML.match(/data-native-initial-trait="\d+"/g) ?? []).length, 10);
    assert.deepEqual([...app.innerHTML.matchAll(/data-native-initial-trait="(\d+)"/g)].map((match) => Number(match[1])), NATIVE_INITIAL_TRAIT_IDS);
    assert.match(app.innerHTML, /掌門初始特質/);
    assert.match(app.innerHTML, /容易觸發正面的修煉事件/);
    assert.deepEqual(
      [...app.innerHTML.matchAll(/class="native-start-trait__gongde">功德 (-?\d+)/g)].map((match) => Number(match[1])),
      NATIVE_INITIAL_TRAIT_GONGDE_ADJUSTMENTS.map(({ gongdeAdjustment }) => gongdeAdjustment),
    );
    assert.doesNotMatch(app.innerHTML, /root\.startgame|person\.\.ctor|Unity RNG|本機隨機序列|native-start-(?:face|identity|traits)__note/);
    assert.equal(nativeTraitGongdeTotal.textContent, '建立後掌門功德：3');

    globalThis.FormData = class {
      constructor() {}
      get(name) {
        return ({
          sectName: '初始特質測試門派',
          founderSurname: '司馬',
          founderGivenName: '長風',
          founderSexCode: '4',
        })[name] ?? null;
      }
      getAll(name) { return name === 'initialTraits' ? ['4', '19'] : []; }
    };
    await handlers.get('change')({ target: { matches: (selector) => selector === '[data-native-initial-trait]', value: '19', checked: true } });
    await handlers.get('change')({ target: { matches: (selector) => selector === '[data-native-initial-trait]', value: '4', checked: true } });
    await handlers.get('change')({ target: {
      matches: (selector) => selector === '[data-native-start-sex]', value: '4', checked: true,
    } });
    for (const [slot, value] of [[2, 3], [4, 7], [5, 12], [6, 14], [7, 18], [8, 24], [9, 9]]) {
      await handlers.get('change')({ target: {
        matches: (selector) => selector === '[data-native-start-face-selector]',
        dataset: { nativeStartFaceSelector: String(slot) }, value: String(value),
      } });
    }
    for (const [slot, value] of [[16, 180], [17, 130], [18, 140], [19, 270]]) {
      await handlers.get('input')({ target: {
        matches: (selector) => selector === '[data-native-start-face-slider]',
        dataset: { nativeStartFaceSlider: String(slot) }, value: String(value),
      } });
    }
    await handlers.get('click')({ target: { closest: () => ({
      disabled: false, dataset: { action: 'native-start-face-color', kind: 'bodycolor', index: '2' },
    }) } });
    await handlers.get('click')({ target: { closest: () => ({
      disabled: false, dataset: { action: 'native-start-face-color', kind: 'eyecolor', index: '4' },
    }) } });
    assert.equal(nativeTraitGongdeTotal.textContent, '建立後掌門功德：-30');
    handlers.get('submit')({ target: { id: 'start-form' }, preventDefault() {} });
    await new Promise((resolve) => setTimeout(resolve, 0));
    const freshNativeSave = JSON.parse(saved);
    assert.equal(freshNativeSave.nativeArchiveBinding, 'unpaired',
      'a newly created local game must not inherit the prior native archive pairing');
    assert.deepEqual(freshNativeSave.disciples[0].tags, [19, 4], 'native tag order follows the user toggle order, not FormData DOM order');
    assert.equal(freshNativeSave.disciples[0].name, '司馬長風');
    assert.deepEqual(freshNativeSave.disciples[0].nativeNameParts, { namel: '司馬', namef: '長風' });
    assert.equal(freshNativeSave.disciples[0].sexCode, 4, 'the selected native person-type code is retained on the local founder');
    assert.equal(freshNativeSave.disciples[0].nativeRelationshipsKnown, true,
      'the selected-sex founder retains constructor-known empty relationship lists for native adday gates');
    assert.equal(freshNativeSave.disciples[0].nativeAppearance.length, 22, 'the edited startup portrait is saved as a native 22-slot appearance vector');
    assert.equal(freshNativeSave.disciples[0].nativeAppearance[0], 0);
    assert.equal(freshNativeSave.disciples[0].nativeAppearance[1], 4);
    assert.equal(freshNativeSave.disciples[0].nativeAppearance[2], 3, 'the chosen female face selector is retained');
    assert.deepEqual([4, 5, 6, 7, 8, 9].map((slot) => freshNativeSave.disciples[0].nativeAppearance[slot]),
      [7, 12, 14, 18, 24, 9], 'all remaining native face-part selectors are retained');
    assert.deepEqual(freshNativeSave.disciples[0].nativeAppearance.slice(10, 13), [0, 100, 110], 'the selected native body palette writes its HSV tuple');
    assert.deepEqual(freshNativeSave.disciples[0].nativeAppearance.slice(13, 16), [258, 160, 100], 'the selected native eye palette writes its HSV tuple');
    assert.deepEqual(freshNativeSave.disciples[0].nativeAppearance.slice(16, 20), [180, 130, 140, 270], 'native hair hue/grayness/brightness and clothing hue sliders write their exact appearance vector slots');
    assert.deepEqual(freshNativeSave.nativeSaveMaps.sf,
      { gongde: 3, autoselect: 1, gamespeed: 1, savetime: 1 },
      'the new-game form persists verified root.sf selector defaults');
    assert.equal(Object.hasOwn(freshNativeSave.nativeSaveMaps.ints, 'gamespeed'), false,
      'root.startgame settings are not duplicated into root.ints');
    assert.equal(freshNativeSave.disciples.length, 1, 'the native new-game form saves only the native sect master');
    assert.equal(freshNativeSave.disciples[0].id, 0, 'the native new-game form preserves the verified dictionary key 0');
    assert.equal(freshNativeSave.sectMasterId, 0, 'the native new-game form preserves sect-master ID 0');
    assert.equal(freshNativeSave.disciples[0].nativeEffectsKnown, true,
      'the native new-game form persists the constructor-backed effect-vector certainty');
    assert.equal(freshNativeSave.disciples[0].exp, 0, 'the new-game form creates the founder with the native zero experience default');
    assert.equal(freshNativeSave.disciples[0].eventNum, -1, 'the new-game form preserves the native constructor eventnum sentinel');
    assert.equal(freshNativeSave.disciples[0].nativeOnChange, true);
    assert.equal(freshNativeSave.disciples[0].nativePetId, -1);
    assert.deepEqual(freshNativeSave.disciples[0].nativeLinggenFlags, Array(8).fill(false),
      'the native new-game form persists the founder constructor lgs defaults');
    assert.match(app.innerHTML, /初始特質測試門派/);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
    for (const type of [2, 3, 4, 5, 6]) {
      const row = app.innerHTML.match(new RegExp(`<div class="detail-current[^>]*data-native-work="${type}">[\\s\\S]*?<\\/div>`))?.[0] ?? '';
      assert.match(row, /<b>100%<\/b>/,
        `fresh founder work type ${type} renders the known native rate without an estimate label`);
    }
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'settings' } }) } });
    const settingsPanel = app.innerHTML.match(/<section class="panel native-settings-panel"[\s\S]*?<\/section>/)?.[0] ?? '';
    assert.match(settingsPanel, /data-action="game-speed" data-speed="1" aria-pressed="true"/);
    assert.match(settingsPanel, /data-action="native-autoselect-mode" data-mode="1" aria-pressed="true"><b>開<\/b>/);
    assert.match(settingsPanel, /data-action="native-autosave-interval" data-index="1" aria-pressed="true"><b>每5年<\/b>/);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'library' } }) } });
    const freshWriterSelect = app.innerHTML.match(/<select id="library-writer"[\s\S]*?<\/select>/)?.[0] ?? '';
    assert.match(freshWriterSelect, /<option value="0"[^>]*>司馬長風・築基/,
      'the real fresh-start UI carries the entered founder name into the writer selector');
    await handlers.get('change')({ target: {
      matches: (selector) => selector === '[data-book-writer]',
      value: '0',
    } });
    await new Promise((resolve) => setTimeout(resolve, 0));
    assert.equal(JSON.parse(saved).bookWriterId, 0,
      'the fresh founder writer selection is persisted from the playable UI');
    assert.match(app.innerHTML, /司馬長風正在撰寫/);
  } finally {
    globalThis.FormData = originalFormData;
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'continue' } }) } });
  }
});

test('settings expose and persist the recovered native autosave interval selector', async () => {
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'settings' } }) } });
  let settingsPanel = app.innerHTML.match(/<section class="panel native-settings-panel"[\s\S]*?<\/section>/)?.[0] ?? '';
  assert.match(settingsPanel, /<b>自動選擇<\/b>/);
  assert.match(settingsPanel, /data-action="native-autoselect-mode" data-mode="1" aria-pressed="true"><b>開<\/b>/);
  assert.match(settingsPanel, /data-action="native-autoselect-mode" data-mode="0" aria-pressed="false"><b>關<\/b>/);
  assert.match(settingsPanel, /data-action="save"/);
  assert.match(settingsPanel, /帳號識別與雲端同步尚未映射/);
  assert.match(settingsPanel, /綁定帳號[\s\S]*?繼承帳號/);
  assert.match(settingsPanel, /語言切換尚未映射/);
  assert.match(settingsPanel, /方向切換尚未映射/);
  assert.equal((settingsPanel.match(/disabled aria-disabled="true"/g) ?? []).length, 9,
    'account, language, audio, and orientation controls are visible but unavailable until mapped');
  assert.doesNotMatch(settingsPanel, /startgame9|root\.dayevent|helpconfig6|ints\[/,
    'native settings show product labels without reverse-engineering internals');
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-autoselect-mode', mode: '0' } }) } });
  await new Promise((resolve) => setTimeout(resolve, 0));
  settingsPanel = app.innerHTML.match(/<section class="panel native-settings-panel"[\s\S]*?<\/section>/)?.[0] ?? '';
  assert.match(settingsPanel, /data-action="native-autoselect-mode" data-mode="0" aria-pressed="true"><b>關<\/b>/);
  assert.equal(JSON.parse(saved).nativeAutoSelectMode, NATIVE_AUTOSELECT_MODE.countdown);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-autoselect-mode', mode: '1' } }) } });
  await new Promise((resolve) => setTimeout(resolve, 0));
  settingsPanel = app.innerHTML.match(/<section class="panel native-settings-panel"[\s\S]*?<\/section>/)?.[0] ?? '';
  assert.match(settingsPanel, /data-action="native-autoselect-mode" data-mode="1" aria-pressed="true"><b>開<\/b>/);
  assert.equal(JSON.parse(saved).nativeAutoSelectMode, NATIVE_AUTOSELECT_MODE.immediate);
  assert.match(app.innerHTML, /每1年/);
  assert.match(app.innerHTML, /每5年/);
  assert.match(app.innerHTML, /每30年/);
  assert.match(app.innerHTML, /每100年/);
  assert.doesNotMatch(settingsPanel, /root\.dayevent/);
  assert.match(app.innerHTML, /data-action="native-autosave-interval" data-index="1" aria-pressed="true"/);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-autosave-interval', index: '2' } }) } });
  await new Promise((resolve) => setTimeout(resolve, 0));
  assert.match(app.innerHTML, /data-action="native-autosave-interval" data-index="2" aria-pressed="true"/);
  assert.equal(JSON.parse(saved).nativeAutoSaveIntervalIndex, 2);
});

test('native page guide switches among source-backed titles and help text without changing game state', async () => {
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });
  const before = saved;
  assert.match(app.innerHTML, /data-native-page-index="0"[\s\S]*?<h3>主峰<\/h3>/);
  assert.match(app.innerHTML, /data-native-help-key="helpw00"[\s\S]*?<b[^>]*>0\.02<\/b>/);
  assert.match(app.innerHTML, /data-native-help-key="helpw02"[\s\S]*?<b[^>]*>30<\/b>/);
  assert.equal((app.innerHTML.match(/class="native-work-page-guides__dynamic"/g) ?? []).length, 3);
  assert.equal((app.innerHTML.match(/data-action="native-work-page-guide"/g) ?? []).length, 8);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-work-page-guide', pageIndex: '2' } }) } });
  assert.match(app.innerHTML, /data-native-page-index="2"[\s\S]*?<h3>伏魔峰<\/h3>/);
  assert.equal((app.innerHTML.match(/class="native-work-page-guides__dynamic"[^>]*>0\.02<\/b>/g) ?? []).length, 2);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-work-page-guide', pageIndex: '5' } }) } });
  assert.match(app.innerHTML, /data-native-page-index="5"[\s\S]*?<h3>丹鼎峰<\/h3>/);
  assert.match(app.innerHTML, /data-native-help-key="helpw50"[\s\S]*?<b[^>]*>0\.04<\/b>/);
  assert.match(app.innerHTML, /data-native-help-key="helpw51"[\s\S]*?<b[^>]*>0\.01<\/b>/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-work-page-guide', pageIndex: '6' } }) } });
  assert.match(app.innerHTML, /data-native-page-index="6"[\s\S]*?<h3>百器峰<\/h3>/);
  assert.match(app.innerHTML, /data-native-help-key="helpw60"[\s\S]*?<b[^>]*>0\.04<\/b>/);
  assert.match(app.innerHTML, /data-native-help-key="helpw61"[\s\S]*?<b[^>]*>0\.16<\/b>/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-work-page-guide', pageIndex: '7' } }) } });
  assert.match(app.innerHTML, /data-native-page-index="7"[\s\S]*?<h3>功德台<\/h3>/);
  assert.match(app.innerHTML, /在功德台可以選擇進入新的輪迴/);
  assert.match(app.innerHTML, /此頁索引不代表 workunlock 建築列名稱或解鎖後效果/);
  assert.equal(saved, before, 'browsing native page help does not mutate the game save');
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-work-page-guide', pageIndex: '0' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
});

test('fresh game displays the verified native w2 zero default and keeps unknown capacity controls disabled', async () => {
  const before = saved;
  try {
    saved = JSON.stringify(createGame('新局 w2 預設測試'));
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });
    assert.match(app.innerHTML, /原生 w2 工作計數[\s\S]*?新局原生預設 w2=0；名額帳本未匯入，增額暫停/);
    assert.match(app.innerHTML, /aria-label="w2 原生計數">0<\/output>/);
    assert.match(app.innerHTML, /data-action="adjust-native-w2-work-count" data-delta="1"[^>]*disabled/,
      'the verified starting count does not imply that unverified capacity fields are editable');
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
  }
});

function createPendingEvent164(mode) {
  const game = createGame('事件164 UI 測試');
  game.nativeAutoSelectMode = mode;
  game.nativeSaveMaps ??= { sf: {}, ints: {}, flags: {}, floats: {} };
  game.nativeSaveMaps.sf.autoselect = mode;
  const caller = game.disciples[0];
  Object.assign(caller, {
    nativeApprenticesKnown: true,
    nativeFatherKnown: true,
    nativeMotherKnown: true,
    fami: 0,
    nativeFamiKnown: true,
    nativeRefriendsKnown: true,
    nativeEnemyListKnown: true,
  });
  const person = structuredClone(game.disciples[3]);
  Object.assign(person, {
    id: 5,
    name: '復仇少年',
    job: 'cultivate',
    nativeJob: 0,
    age: 17,
    nativeAgeKnown: true,
    alive: false,
    onevent: true,
    enemy0: 2,
    nativeEnemy0Known: true,
    nativeFatherKnown: true,
    nativeMotherKnown: true,
    nativeFriendsKnown: true,
    nativeEnemyListKnown: true,
    nativeLevelL: 0,
    nativeLevelS: 3,
  });
  game.disciples.push(person);
  game.pendingNativeAutoRecruitments = [{
    eventId: 164, callerId: caller.id, newPersonId: person.id, targetPersonId: person.enemy0,
  }];
  return { game, caller, person };
}

test('event164 renders a resumable native decision modal and persists the acceptance callback', async () => {
  const before = saved;
  try {
    const { game, caller, person } = createPendingEvent164(NATIVE_AUTOSELECT_MODE.countdown);
    saved = JSON.stringify(game);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    assert.match(app.innerHTML, /class="native-choice-panel" role="dialog" aria-modal="true" aria-label="拜師請求"/);
    assert.match(app.innerHTML, /class="native-choice-modal"/);
    assert.doesNotMatch(app.innerHTML, /native-recruitment-person|native-recruitment-note/);
    assert.match(app.innerHTML, /id="native-auto-recruitment-copy">帶回了一名叫做復仇少年.*全家都為魔修沈令儀所殺，他欲拜入宗門，學習功法，報仇雪恨，是否同意？<\/p>/);
    assert.match(app.innerHTML, /data-action="resolve-native-auto-recruitment" data-outcome="accept">是<\/button>/);
    assert.match(app.innerHTML, /data-action="resolve-native-auto-recruitment" data-outcome="decline">否<\/button><span class="native-choice-countdown">\(60s\)<\/span><\/span>/);

    await handlers.get('click')({ target: { closest: () => ({ dataset: {
      action: 'resolve-native-auto-recruitment', outcome: 'accept',
    } }) } });
    await new Promise((resolve) => setTimeout(resolve, 0));
    assert.doesNotMatch(app.innerHTML, /native-auto-recruitment-copy|native-choice-modal/);
    const resolvedSave = JSON.parse(saved);
    assert.deepEqual(resolvedSave.pendingNativeAutoRecruitments, []);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === person.id)?.alive, true);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === person.id)?.masterId, caller.id);
    assert.deepEqual(resolvedSave.nativeHistoryEvents, [],
      'acceptance effects persist while the transient sect event feed is omitted');
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('event164 follows native autoselect mode 1 and immediately declines the apprenticeship', async () => {
  const before = saved;
  try {
    const { game, person, caller } = createPendingEvent164(NATIVE_AUTOSELECT_MODE.immediate);
    saved = JSON.stringify(game);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await new Promise((resolve) => setTimeout(resolve, 20));

    assert.doesNotMatch(app.innerHTML, /native-auto-recruitment-copy/);
    const resolvedSave = JSON.parse(saved);
    assert.deepEqual(resolvedSave.pendingNativeAutoRecruitments, []);
    const guest = resolvedSave.disciples.find(({ id }) => id === person.id);
    assert.equal(guest.alive, true);
    assert.equal(guest.onevent, false);
    assert.equal(guest.guest, true);
    assert.equal(guest.masterId, -1);
    assert.ok(guest.friends.includes(caller.id));
    assert.ok(resolvedSave.disciples.find(({ id }) => id === caller.id).refriends.includes(person.id));
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('event164 keeps immediate decline pending when only caller fami certainty is missing', async () => {
  const before = saved;
  try {
    const { game, caller } = createPendingEvent164(NATIVE_AUTOSELECT_MODE.immediate);
    delete caller.nativeFamiKnown;
    saved = JSON.stringify(game);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'save' } }) } });
    const beforeDecline = JSON.parse(saved);
    await new Promise((resolve) => setTimeout(resolve, 0));

    assert.match(toast.textContent, /關係資料不完整.*事件仍待處理/);
    assert.match(app.innerHTML, /id="native-auto-recruitment-copy"/);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'save' } }) } });
    const pending = JSON.parse(saved);
    assert.deepEqual(pending.pendingNativeAutoRecruitments, game.pendingNativeAutoRecruitments);
    assert.deepEqual(pending.disciples, beforeDecline.disciples);
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('event51 renders the native apprenticeship request and persists event52 acceptance', async () => {
  const before = saved;
  try {
    const pendingGame = createGame('事件51 UI 測試');
    pendingGame.nativeAutoSelectMode = NATIVE_AUTOSELECT_MODE.countdown;
    const caller = pendingGame.disciples[0];
    Object.assign(caller, {
      name: '過期報恩人名稱',
      nativeNameParts: { namel: '掌門', namef: '本人' },
      nativeOnStar: true,
      onevent: true,
    });
    const pendingPerson = structuredClone(pendingGame.disciples[3]);
    Object.assign(pendingPerson, {
      id: 5,
      name: '過期新人名稱',
      nativeNameParts: { namel: '受恩', namef: '年輕人' },
      nativeOnStar: true,
      job: 'cultivate',
      nativeJob: 0,
      age: 17,
      alive: false,
      onevent: true,
      nativeLevelL: 0,
      nativeLevelS: 3,
    });
    pendingGame.disciples.push(pendingPerson);
    pendingGame.pendingNativeAutoRecruitments = [{
      eventId: 51,
      callerId: caller.id,
      newPersonId: pendingPerson.id,
    }];
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    assert.match(app.innerHTML, /class="native-choice-panel" role="dialog" aria-modal="true" aria-label="拜師請求"/);
    assert.match(app.innerHTML, /class="native-choice-prompt" id="native-event51-copy">名叫<button type="button" class="native-info-person native-choice-person-name" data-action="native-history-person"[^>]*>受恩年輕人<\/button>/);
    assert.match(app.innerHTML, /名叫<button type="button" class="native-info-person native-choice-person-name" data-action="native-history-person"[^>]*>受恩年輕人<\/button>的年輕人聲稱自己曾受<span class="native-choice-person-name">掌門本人★<\/span>的恩惠，希望拜入他的門下，是否同意呢/);
    assert.match(app.innerHTML, /data-action="resolve-native-auto-recruitment" data-outcome="accept">是<\/button>/);
    assert.match(app.innerHTML, /data-action="resolve-native-auto-recruitment" data-outcome="decline">否<\/button><span class="native-choice-countdown">\(60s\)<\/span><\/span>/);

    const choiceKey = `resolve-native-auto-recruitment:51:${caller.id}:${pendingPerson.id}`;
    await handlers.get('click')({ target: { closest: () => ({ dataset: {
      action: 'native-history-person', personId: String(pendingPerson.id), choiceKey,
    } }) } });
    assert.doesNotMatch(app.innerHTML, /native-event51-copy/);
    assert.match(app.innerHTML, /native-choice-review-banner/);
    assert.match(app.innerHTML, /事件選擇仍待處理・倒數 60 秒・目前正在查看人物資料/);
    assert.match(app.innerHTML, /class="panel disciple-detail">[\s\S]*?<h2>過期新人名稱<\/h2>/);
    assert.equal(JSON.parse(saved).pendingNativeAutoRecruitments.length, 1,
      'opening the info link preserves the unresolved event and does not choose an outcome');

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-choice-resume-prompt' } }) } });
    assert.match(app.innerHTML, /native-event51-copy/);
    assert.match(app.innerHTML, /data-action="resolve-native-auto-recruitment" data-outcome="accept">是<\/button>/);

    await handlers.get('click')({ target: { closest: () => ({ dataset: {
      action: 'resolve-native-auto-recruitment', outcome: 'accept',
    } }) } });
    await new Promise((resolve) => setTimeout(resolve, 0));
    assert.doesNotMatch(app.innerHTML, /native-event51-copy|class="native-choice-modal"/);
    const resolvedSave = JSON.parse(saved);
    assert.deepEqual(resolvedSave.pendingNativeAutoRecruitments, []);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === pendingPerson.id)?.alive, true);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === pendingPerson.id)?.onevent, false);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === pendingPerson.id)?.masterId, caller.id);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === caller.id)?.onevent, false);
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
  }
});

test('event51 explains that decline remains pending when imported tags are incomplete', async () => {
  const before = saved;
  const beforeToast = toast.textContent;
  try {
    const pendingGame = createGame('事件51 缺少特質 UI 測試');
    pendingGame.nativeAutoSelectMode = NATIVE_AUTOSELECT_MODE.countdown;
    const caller = pendingGame.disciples[0];
    Object.assign(caller, {
      name: '缺少特質報恩人',
      nativeNameParts: { namel: '掌門', namef: '本人' },
      nativeOnStar: true,
      onevent: true,
    });
    const person = structuredClone(pendingGame.disciples[3]);
    Object.assign(person, {
      id: 5,
      name: '特質缺漏少年',
      nativeNameParts: { namel: '特質缺漏', namef: '少年' },
      nativeOnStar: true,
      job: 'cultivate',
      nativeJob: 0,
      alive: false,
      onevent: true,
      age: 17,
      nativeLevelL: 0,
      nativeLevelS: 3,
      nativeTagsKnown: false,
      nativeImportedRecord: { id: 5, tags: [1, 'malformed'] },
    });
    pendingGame.disciples.push(person);
    pendingGame.pendingNativeAutoRecruitments = [{
      eventId: 51,
      callerId: caller.id,
      newPersonId: person.id,
    }];
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    await handlers.get('click')({ target: { closest: () => ({ dataset: {
      action: 'resolve-native-auto-recruitment', outcome: 'decline',
    } }) } });

    assert.match(toast.textContent, /原生特質清單不完整.*事件仍待處理/);
    const unresolvedSave = JSON.parse(saved);
    assert.equal(unresolvedSave.pendingNativeAutoRecruitments.length, 1);
    assert.equal(unresolvedSave.disciples.find(({ id }) => id === person.id)?.alive, false);
    assert.equal(unresolvedSave.disciples.find(({ id }) => id === person.id)?.onevent, true);
    assert.deepEqual(unresolvedSave.disciples.find(({ id }) => id === person.id)?.nativeImportedRecord.tags,
      [1, 'malformed']);

    const incompleteMasterSave = JSON.parse(saved);
    const savedCaller = incompleteMasterSave.disciples.find(({ id }) => id === caller.id);
    savedCaller.nativeRelationshipsKnown = false;
    savedCaller.nativeApprenticesKnown = false;
    savedCaller.nativeImportedRecord = { id: caller.id, apprentices: [2, 'malformed'] };
    saved = JSON.stringify(incompleteMasterSave);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: {
      action: 'resolve-native-auto-recruitment', outcome: 'accept',
    } }) } });

    assert.match(toast.textContent, /弟子名冊不完整.*事件仍待處理/);
    const incompleteMasterResult = JSON.parse(saved);
    assert.equal(incompleteMasterResult.pendingNativeAutoRecruitments.length, 1);
    assert.equal(incompleteMasterResult.disciples.find(({ id }) => id === caller.id)?.onevent, true);
    assert.equal(incompleteMasterResult.disciples.find(({ id }) => id === person.id)?.alive, false);
  } finally {
    saved = before;
    toast.textContent = beforeToast;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('event51 acceptance keeps the prompt pending when history age is unknown', async () => {
  const before = saved;
  const beforeToast = toast.textContent;
  try {
    const pendingGame = createGame('事件51 年齡未知 UI 測試');
    const caller = pendingGame.disciples[0];
    Object.assign(caller, {
      onevent: true,
      nativeOnStar: true,
      nativeNameParts: { namel: '掌門', namef: '本人' },
    });
    const person = structuredClone(pendingGame.disciples[3]);
    Object.assign(person, {
      id: 5, name: '年齡未知少年', nativeNameParts: { namel: '年齡未知', namef: '少年' },
      nativeOnStar: true, job: 'cultivate', nativeJob: 0,
      alive: false, onevent: true, age: 17, nativeAgeKnown: false,
      nativeLevelL: 0, nativeLevelS: 3,
    });
    pendingGame.disciples.push(person);
    pendingGame.pendingNativeAutoRecruitments = [{
      eventId: 51, callerId: caller.id, newPersonId: person.id,
    }];
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    await handlers.get('click')({ target: { closest: () => ({ dataset: {
      action: 'resolve-native-auto-recruitment', outcome: 'accept',
    } }) } });

    assert.match(toast.textContent, /原生年齡未解析.*事件仍待處理/);
    const unresolved = JSON.parse(saved);
    assert.equal(unresolved.pendingNativeAutoRecruitments.length, 1);
    assert.equal(unresolved.disciples.find(({ id }) => id === caller.id)?.onevent, true);
    assert.equal(unresolved.disciples.find(({ id }) => id === person.id)?.alive, false);
    assert.equal(unresolved.disciples.find(({ id }) => id === person.id)?.nativeAgeKnown, false);
    assert.deepEqual(unresolved.nativeHistoryEvents, []);
  } finally {
    saved = before;
    toast.textContent = beforeToast;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('event51 honors the native immediate auto-select mode and sends the decline callback', async () => {
  const before = saved;
  try {
    const pendingGame = createGame('事件51立即拒絕測試');
    pendingGame.nativeAutoSelectMode = NATIVE_AUTOSELECT_MODE.immediate;
    const caller = pendingGame.disciples[0];
    Object.assign(caller, {
      name: '過期報恩人名稱',
      nativeNameParts: { namel: '掌門', namef: '本人' },
      nativeOnStar: true,
      onevent: true,
    });
    const person = structuredClone(pendingGame.disciples[3]);
    Object.assign(person, {
      id: 5,
      name: '自動拒絕少年',
      job: 'cultivate',
      nativeJob: 0,
      alive: false,
      onevent: true,
      age: 17,
      nativeLevelL: 0,
      nativeLevelS: 3,
    });
    pendingGame.disciples.push(person);
    pendingGame.pendingNativeAutoRecruitments = [{
      eventId: 51,
      callerId: caller.id,
      newPersonId: person.id,
    }];
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await new Promise((resolve) => setTimeout(resolve, 0));

    assert.doesNotMatch(app.innerHTML, /native-event51-copy|class="native-choice-modal"/);
    const resolvedSave = JSON.parse(saved);
    assert.deepEqual(resolvedSave.pendingNativeAutoRecruitments, []);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === person.id)?.onevent, false);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === caller.id)?.onevent, false);
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('event51 countdown expiry dispatches the native decline callback', async () => {
  const before = saved;
  const oldSetInterval = globalThis.setInterval;
  const oldClearInterval = globalThis.clearInterval;
  const intervals = [];
  globalThis.setInterval = (callback, delay) => {
    const timer = { callback, delay, cleared: false };
    intervals.push(timer);
    return timer;
  };
  globalThis.clearInterval = (timer) => {
    if (timer) timer.cleared = true;
  };
  try {
    const pendingGame = createGame('事件51倒數拒絕測試');
    pendingGame.nativeAutoSelectMode = NATIVE_AUTOSELECT_MODE.countdown;
    const caller = pendingGame.disciples[0];
    Object.assign(caller, {
      name: '倒數測試掌門',
      nativeNameParts: { namel: '倒數', namef: '掌門' },
      onevent: true,
    });
    const person = structuredClone(pendingGame.disciples[3]);
    Object.assign(person, {
      id: 5,
      name: '倒數測試少年',
      job: 'cultivate',
      nativeJob: 0,
      age: 17,
      alive: false,
      onevent: true,
      nativeLevelL: 0,
      nativeLevelS: 3,
    });
    pendingGame.disciples.push(person);
    pendingGame.pendingNativeAutoRecruitments = [{
      eventId: 51,
      callerId: caller.id,
      newPersonId: person.id,
    }];
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    const timer = intervals.find(({ delay }) => delay === 1000);
    assert.ok(timer, 'event51 countdown ticks once per second');
    assert.match(app.innerHTML, /native-choice-countdown">\(60s\)/);
    for (let second = 0; second < 60; second += 1) timer.callback();
    await new Promise((resolve) => setTimeout(resolve, 0));

    assert.equal(timer.cleared, true, 'expiry clears the countdown interval');
    assert.doesNotMatch(app.innerHTML, /native-event51-copy|class="native-choice-modal"/);
    const resolvedSave = JSON.parse(saved);
    assert.deepEqual(resolvedSave.pendingNativeAutoRecruitments, []);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === person.id)?.onevent, false);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === caller.id)?.onevent, false);
  } finally {
    globalThis.setInterval = oldSetInterval;
    globalThis.clearInterval = oldClearInterval;
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('event71 renders a resumable lost-child choice and persists the native acceptance effects', async () => {
  const before = saved;
  try {
    const pendingGame = createGame('事件71 UI 測試', { initialTraits: [] });
    pendingGame.nativeAutoSelectMode = NATIVE_AUTOSELECT_MODE.countdown;
    pendingGame.nativeSaveMaps.sf.autoselect = NATIVE_AUTOSELECT_MODE.countdown;
    const source = pendingGame.disciples.find(({ id }) => id === pendingGame.sectMasterId);
    Object.assign(source, {
      name: '失散母親',
      nativeNameParts: { namel: '失散', namef: '母親' },
      alive: false,
      leave: true,
      eventNum: 71,
      eventTime: 1,
      sexCode: 4,
      partner0: 1,
      nativeRelationshipsKnown: true,
      nativeLevelL: 0,
      apprenticeIds: [],
    });
    source.nativeAppearance = nativeFaceVector(source.id, source.sexCode);
    const partner = structuredClone(source);
    Object.assign(partner, {
      id: 1,
      name: '道侶',
      alive: true,
      leave: false,
      onevent: false,
      eventNum: -1,
      eventTime: 0,
      sexCode: 3,
      partner0: source.id,
    });
    partner.nativeAppearance = nativeFaceVector(partner.id, partner.sexCode);
    pendingGame.disciples.push(partner);
    const birth = advanceNativeLeaveEvent(pendingGame, source, () => 0.5);
    assert.equal(birth.status, 'event71-choice-pending');
    const child = pendingGame.disciples.find(({ id }) => id === birth.childId);
    child.name = '重逢孩子';
    child.nativeNameParts = { namel: '重逢', namef: '孩子' };
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    assert.match(app.innerHTML, /class="native-choice-panel" role="dialog" aria-modal="true" aria-label="失散子嗣請求"/);
    assert.match(app.innerHTML, /class="native-choice-prompt" id="native-event71-copy"><span class="native-choice-person-name">失散母親<\/span>失蹤多年之後，突然回到了宗門並產下一子<button type="button" class="native-info-person native-choice-person-name" data-action="native-history-person"[^>]*>重逢孩子<\/button>，是否將其收入門下？/);
    assert.match(app.innerHTML, /data-action="resolve-native-birth-choice" data-outcome="accept">是<\/button>/);
    assert.match(app.innerHTML, /data-action="resolve-native-birth-choice" data-outcome="decline">否<\/button><span class="native-choice-countdown">\(60s\)<\/span><\/span>/);

    const choiceKey = `resolve-native-birth-choice:71:${source.id}:${child.id}`;
    await handlers.get('click')({ target: { closest: () => ({ dataset: {
      action: 'native-history-person', personId: String(child.id), choiceKey,
    } }) } });
    assert.doesNotMatch(app.innerHTML, /native-event71-copy/);
    assert.match(app.innerHTML, /native-choice-review-banner/);
    assert.match(app.innerHTML, /事件選擇仍待處理・倒數 60 秒・目前正在查看人物資料/);
    assert.match(app.innerHTML, /class="panel disciple-detail">[\s\S]*?<h2>重逢孩子<\/h2>/);
    assert.equal(JSON.parse(saved).pendingNativeBirths.length, 1,
      'opening the info link preserves the unresolved birth choice');

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-choice-resume-prompt' } }) } });
    assert.match(app.innerHTML, /native-event71-copy/);

    await handlers.get('click')({ target: { closest: () => ({ dataset: {
      action: 'resolve-native-birth-choice', outcome: 'accept',
    } }) } });
    await new Promise((resolve) => setTimeout(resolve, 0));
    assert.doesNotMatch(app.innerHTML, /native-event71-copy|class="native-choice-modal"/);
    const resolvedSave = JSON.parse(saved);
    const savedSource = resolvedSave.disciples.find(({ id }) => id === source.id);
    const savedChild = resolvedSave.disciples.find(({ id }) => id === child.id);
    assert.deepEqual(resolvedSave.pendingNativeBirths, []);
    assert.equal(savedSource.alive, true);
    assert.equal(savedSource.leave, false);
    assert.equal(savedSource.onevent, false);
    assert.equal(savedChild.alive, true);
    assert.equal(savedChild.guest, false);
    assert.equal(savedChild.masterId, source.id);
    assert.ok(savedSource.apprenticeIds.includes(child.id));
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
  }
});

test('event71 follows native autoselect mode 1 and immediately sends the no callback', async () => {
  const before = saved;
  const restoreNativeRandom = withNativeRandom(0.5);
  try {
    const pendingGame = createGame('事件71立即拒絕測試', { initialTraits: [] });
    const source = pendingGame.disciples.find(({ id }) => id === pendingGame.sectMasterId);
    Object.assign(source, {
      name: '立即拒絕母親',
      nativeNameParts: { namel: '立即拒絕', namef: '母親' },
      alive: false,
      leave: true,
      eventNum: 71,
      eventTime: 1,
      sexCode: 4,
      partner0: 1,
      nativeRelationshipsKnown: true,
      nativeLevelL: 0,
      apprenticeIds: [],
    });
    source.nativeAppearance = nativeFaceVector(source.id, source.sexCode);
    const partner = structuredClone(source);
    Object.assign(partner, {
      id: 1,
      name: '道侶',
      alive: true,
      leave: false,
      onevent: false,
      eventNum: -1,
      eventTime: 0,
      sexCode: 3,
      partner0: source.id,
    });
    partner.nativeAppearance = nativeFaceVector(partner.id, partner.sexCode);
    pendingGame.disciples.push(partner);
    const birth = advanceNativeLeaveEvent(pendingGame, source, () => 0.5);
    assert.equal(birth.status, 'event71-choice-pending');
    pendingGame.nativeAutoSelectMode = NATIVE_AUTOSELECT_MODE.immediate;
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await new Promise((resolve) => setTimeout(resolve, 0));

    assert.doesNotMatch(app.innerHTML, /native-event71-copy|class="native-choice-modal"/);
    const resolvedSave = JSON.parse(saved);
    assert.deepEqual(resolvedSave.pendingNativeBirths, []);
    const resolvedSource = resolvedSave.disciples.find(({ id }) => id === source.id);
    const resolvedChild = resolvedSave.disciples.find(({ id }) => id === birth.childId);
    assert.equal(resolvedSource?.onevent, true, 'the departure callback preserves source.onevent');
    assert.equal(resolvedChild?.alive, true);
    assert.equal(resolvedChild?.guest, true);
    assert.equal(resolvedChild?.fami, 7);
    assert.equal(resolvedChild?.onevent, false);
    assert.ok(resolvedChild?.tags.includes(15));
  } finally {
    restoreNativeRandom();
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('event71 60-second countdown expiry sends callback 72', async () => {
  const before = saved;
  const restoreNativeRandom = withNativeRandom(0.5);
  const oldSetInterval = globalThis.setInterval;
  const oldClearInterval = globalThis.clearInterval;
  const intervals = [];
  globalThis.setInterval = (callback, delay) => {
    const timer = { callback, delay, cleared: false };
    intervals.push(timer);
    return timer;
  };
  globalThis.clearInterval = (timer) => {
    if (timer) timer.cleared = true;
  };
  try {
    const pendingGame = createGame('事件71倒數拒絕測試', { initialTraits: [] });
    const source = pendingGame.disciples.find(({ id }) => id === pendingGame.sectMasterId);
    Object.assign(source, {
      name: '倒數母親',
      alive: false,
      leave: true,
      eventNum: 71,
      eventTime: 1,
      sexCode: 4,
      partner0: 1,
      nativeRelationshipsKnown: true,
      nativeLevelL: 0,
      apprenticeIds: [],
    });
    source.nativeAppearance = nativeFaceVector(source.id, source.sexCode);
    const partner = structuredClone(source);
    Object.assign(partner, {
      id: 1,
      name: '道侶',
      alive: true,
      leave: false,
      onevent: false,
      eventNum: -1,
      eventTime: 0,
      sexCode: 3,
      partner0: source.id,
    });
    partner.nativeAppearance = nativeFaceVector(partner.id, partner.sexCode);
    pendingGame.disciples.push(partner);
    const birth = advanceNativeLeaveEvent(pendingGame, source, () => 0.5);
    assert.equal(birth.status, 'event71-choice-pending');
    pendingGame.nativeSaveMaps.sf.autoselect = NATIVE_AUTOSELECT_MODE.countdown;
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    const timer = intervals.find(({ delay }) => delay === 1000);
    assert.ok(timer, 'event71 countdown ticks once per second');
    assert.match(app.innerHTML, /native-choice-countdown">\(60s\)/);
    for (let second = 0; second < 60; second += 1) timer.callback();
    await new Promise((resolve) => setTimeout(resolve, 0));

    assert.equal(timer.cleared, true, 'expiry clears the countdown interval');
    assert.doesNotMatch(app.innerHTML, /native-event71-copy|class="native-choice-modal"/);
    const resolvedSave = JSON.parse(saved);
    assert.deepEqual(resolvedSave.pendingNativeBirths, []);
    const resolvedSource = resolvedSave.disciples.find(({ id }) => id === source.id);
    const resolvedChild = resolvedSave.disciples.find(({ id }) => id === birth.childId);
    assert.equal(resolvedSource?.onevent, true, 'the departure callback preserves source.onevent');
    assert.equal(resolvedChild?.alive, true);
    assert.equal(resolvedChild?.guest, true);
    assert.equal(resolvedChild?.fami, 7);
    assert.equal(resolvedChild?.onevent, false);
    assert.ok(resolvedChild?.tags.includes(15));
  } finally {
    restoreNativeRandom();
    globalThis.setInterval = oldSetInterval;
    globalThis.clearInterval = oldClearInterval;
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('dead sect master follows the native lifespan revival prompt and local item confirmation', async () => {
  const before = saved;
  try {
    const pendingGame = createGame('掌門延壽復活測試');
    pendingGame.disciples[0].alive = false;
    pendingGame.disciples[0].age = 1000;
    pendingGame.resources.drugs[1] = 1;
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    assert.match(app.innerHTML, /data-native-master-death="prompt"/);
    assert.match(app.innerHTML, /是否使用仙靈延壽丹復活掌門？選否則需在宗門中選擇新的掌門/);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-master-revive' } }) } });
    assert.match(app.innerHTML, /data-native-master-death="item-confirm"/);
    assert.match(app.innerHTML, /確定要消耗1枚仙靈延壽丹增加此人的100年壽元嗎？/);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-master-item-confirm' } }) } });
    await new Promise((resolve) => setTimeout(resolve, 0));
    const resolvedSave = JSON.parse(saved);
    assert.equal(resolvedSave.disciples[0].alive, true);
    assert.equal(resolvedSave.disciples[0].agedrug, 1);
    assert.equal(resolvedSave.disciples[0].feel, 100);
    assert.equal(resolvedSave.resources.drugs[1], 0);
    assert.deepEqual(resolvedSave.nativeHistoryEvents, []);
    assert.equal(resolvedSave.disciples[0].nativeHistoryEvents.at(-1).eventId, 93,
      'person-bound revival history remains persisted');
    assert.doesNotMatch(app.innerHTML, /native-master-death-modal/);
    assert.match(toast.textContent, /復活/);
    assert.doesNotMatch(toast.textContent, /關係欄位不完整|關係歷史仍未完整映射/);
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('job1dead does not guess a revival item when the master age is unknown', async () => {
  const before = saved;
  try {
    for (const ageState of ['missing', 'explicitly-unknown']) {
      const pendingGame = createGame(`掌門年齡未知復活測試-${ageState}`);
      pendingGame.disciples[0].alive = false;
      if (ageState === 'missing') delete pendingGame.disciples[0].age;
      else pendingGame.disciples[0].nativeAgeKnown = false;
      pendingGame.resources.drugs[0] = 1;
      pendingGame.resources.drugs[1] = 1;
      saved = JSON.stringify(pendingGame);
      await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

      assert.match(app.innerHTML, /掌門的原生特質資料不完整，無法判定壽元復活分支/);
      assert.doesNotMatch(app.innerHTML, /是否使用九轉還魂丹復活掌門|是否使用仙靈延壽丹復活掌門/);
      const unresolvedSave = JSON.parse(saved);
      assert.equal(unresolvedSave.disciples[0].alive, false);
      assert.deepEqual(unresolvedSave.resources.drugs.slice(0, 2), [1, 1]);
    }
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('declining the sect-master revival prompt opens the native replacement picker', async () => {
  const before = saved;
  try {
    const styles = readFileSync(new URL('../src/styles.css', import.meta.url), 'utf8');
    const pendingGame = createGame('掌門改選測試');
    pendingGame.disciples[0].alive = false;
    pendingGame.disciples[0].age = 30;
    pendingGame.disciples[1].age = 15;
    pendingGame.disciples[1].nativeJob = 1;
    Object.assign(pendingGame.disciples[2], {
      age: 14, guest: false, fly: false, leave: false, onevent: false,
    });
    const flyingMember = {
      ...pendingGame.disciples[3], id: 5, name: '飛升中的弟子', age: 30,
      nativeJob: 0,
      alive: true, fly: true, guest: false, leave: false, onevent: false,
      isPet: false, nativeOnChange: false,
    };
    const eventMember = {
      ...pendingGame.disciples[3], id: 6, name: '事件中的弟子', age: 22,
      nativeJob: 0,
      alive: true, fly: false, guest: false, leave: false, onevent: true,
      isPet: false, nativeOnChange: false,
    };
    const extraAdults = Array.from({ length: 29 }, (_, index) => ({
      ...pendingGame.disciples[3], id: 100 + index, name: `接任候選人${index + 1}`,
      nativeJob: 0, age: 20, alive: true, fly: false, guest: false,
      leave: false, onevent: false, isPet: false, nativeOnChange: false,
    }));
    const explicitlyUnknownAge = {
      ...pendingGame.disciples[3], id: 7, name: '年齡標記未知', age: 20, nativeAgeKnown: false,
      nativeJob: 0, alive: true, fly: false, guest: false, leave: false, onevent: false,
      isPet: false, nativeOnChange: false,
    };
    pendingGame.disciples.push(flyingMember);
    pendingGame.disciples.push(eventMember);
    pendingGame.disciples.push(explicitlyUnknownAge);
    pendingGame.disciples.push(...extraAdults);
    delete pendingGame.disciples[3].age;
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    assert.match(app.innerHTML, /data-native-master-death="prompt"/);
    assert.match(app.innerHTML, /是否使用九轉還魂丹復活掌門？選否則需在宗門中選擇新的掌門/);
    assert.match(app.innerHTML, />是<\/button>/);
    assert.match(app.innerHTML, />否<\/button>/);
    assert.doesNotMatch(app.innerHTML, /原生事件・掌門隕落|ints\.neimen|showchoosejob1|原生候選條件/);
    assert.match(styles, /\.native-master-death-panel \{[^}]*width: min\(39\.1vw, calc\(100vw - 32px\)\);[^}]*min-height: 25vh;/s);
    assert.match(styles, /\.native-master-death-prompt \{ font-size: clamp\(16px, 2vw, 28px\); line-height: 1\.7;/);
    assert.match(styles, /\.native-master-death-actions \{[^}]*gap: 6\.8vw;/);
    assert.match(styles, /\.native-master-death-actions \.native-choice-button \{ width: 100px; min-width: 76px; min-height: 42px; font-size: clamp\(18px, 1\.8vw, 28px\); \}/);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-master-replace' } }) } });
    assert.match(app.innerHTML, /data-native-master-death="replacement"/);
    assert.match(app.innerHTML, /選擇新的掌門/);
    assert.doesNotMatch(app.innerHTML, /ints\.neimen|showchoosejob1|_age >= 15/);
    assert.match(app.innerHTML, /<option value="2"/,
      'the age-15 candidate is shown at the native lower bound');
    assert.doesNotMatch(app.innerHTML, /<option value="3"/,
      'an underage disciple is below the native _age >= 15 gate');
    assert.doesNotMatch(app.innerHTML, /<option value="4"/,
      'missing age stays unknown instead of defaulting to 18');
    const replacementSelector = app.innerHTML.match(/<select[^>]*data-native-master-replacement-person[\s\S]*?<\/select>/)?.[0] ?? '';
    assert.doesNotMatch(replacementSelector, /<option value="7"/,
      'an explicit unknown-age marker does not pass the replacement picker gate');
    assert.doesNotMatch(app.innerHTML, /<option value="5"/,
      'checklivewithonevent excludes a flying record from the replacement picker');
    assert.match(app.innerHTML, /<option value="6"/,
      'checklivewithonevent does not exclude a living onevent record');
    assert.equal((app.innerHTML.match(/<option value="/g) ?? []).length, 30,
      'the native replacement picker displays at most 30 candidates');
    assert.doesNotMatch(app.innerHTML, /<option value="128"/,
      'the thirty-first eligible person is beyond the native row limit');

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-master-replacement-confirm' } }) } });
    await new Promise((resolve) => setTimeout(resolve, 0));
    const resolvedSave = JSON.parse(saved);
    assert.equal(resolvedSave.sectMasterId, 2);
    assert.equal(resolvedSave.nativeSaveMaps, undefined);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === 2).nativeJob, 1);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === 5).alive, false,
      'opening the native picker applies checklivewithonevent to its flying records');
    assert.equal(resolvedSave.disciples.find(({ id }) => id === 5).nativeOnChange, true);
    assert.deepEqual(resolvedSave.nativeDeadPersonIds, [5]);
    assert.deepEqual(resolvedSave.nativeHistoryEvents, [],
      'sect-master state persists while the in-session event card does not');
    assert.doesNotMatch(app.innerHTML, /native-master-death-modal/);
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('native special sect-master death keeps the default game-over pill variant', async () => {
  const before = saved;
  const beforeToast = toast.textContent;
  try {
    toast.textContent = '';
    const pendingGame = createGame('掌門特殊死亡分支測試');
    pendingGame.disciples.forEach((person) => { person.alive = false; });
    pendingGame.disciples[0].fly = true;
    pendingGame.disciples[0].age = 1000;
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await new Promise((resolve) => setTimeout(resolve, 0));

    assert.match(app.innerHTML, /data-native-master-death="gameover"/);
    assert.match(app.innerHTML, /是否使用九轉還魂丹復活掌門？/,
      'the native special-state branch skips the age comparison and retains suffix 0');
    assert.doesNotMatch(app.innerHTML, /是否使用仙靈延壽丹復活掌門？/);
    assert.doesNotMatch(app.innerHTML, /原生事件・掌門隕落|ints\.neimen|showchoosejob1/);
    assert.notEqual(toast.textContent, '此事件資料不完整或已失效，請重新讀取門派狀態。',
      'job1dead is not passed to the relationship proposal resolver by the shared auto-select timer');
  } finally {
    saved = before;
    toast.textContent = beforeToast;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('alive guest or departing sect master follows the queued native special-state branch', async () => {
  const before = saved;
  try {
    for (const flag of ['guest', 'leave']) {
      const pendingGame = createGame(`掌門${flag}事件排程測試`);
      pendingGame.disciples.slice(1).forEach((person) => { person.alive = false; });
      Object.assign(pendingGame.disciples[0], { alive: true, [flag]: true, age: 1000 });
      saved = JSON.stringify(pendingGame);
      await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

      assert.match(app.innerHTML, /data-native-master-death="gameover"/,
        `${flag} is an explicit root.ctoday job1dead producer condition`);
      assert.match(app.innerHTML, /是否使用九轉還魂丹復活掌門/,
        'the handler skips the age-1000 longevity-pill variant for a special-state master');
      assert.doesNotMatch(app.innerHTML, /是否使用仙靈延壽丹復活掌門/);
    }
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('alive flying sect master alone does not enqueue job1dead', async () => {
  const before = saved;
  try {
    const pendingGame = createGame('掌門飛升事件排程測試');
    Object.assign(pendingGame.disciples[0], { alive: true, fly: true });
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    assert.doesNotMatch(app.innerHTML, /native-master-death-modal/,
      'root.ctoday checks live, guest and leave; _fly alone does not append the sentinel');
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('closing job1dead waits for the next queued xun sentinel before reopening', async () => {
  const before = saved;
  const oldSetTimeout = globalThis.setTimeout;
  try {
    const pendingGame = createGame('掌門事件重排測試');
    pendingGame.disciples[0].alive = false;
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    assert.match(app.innerHTML, /native-master-death-modal/);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-master-death-close' } }) } });
    assert.doesNotMatch(app.innerHTML, /native-master-death-modal/);

    const scheduled = [];
    globalThis.setTimeout = (callback, delay) => {
      scheduled.push({ callback, delay });
      return scheduled.length;
    };
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'next-season' } }) } });
    globalThis.setTimeout = oldSetTimeout;
    assert.ok(scheduled.length >= 1, 'the xun update was queued on the local time loop');
    scheduled[0].callback();

    assert.match(app.innerHTML, /native-master-death-modal/,
      'the processed xun returns the native sentinel and redispatches the modal');
  } finally {
    globalThis.setTimeout = oldSetTimeout;
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('native sect-master gameover starts the local new-game flow and snapshots the previous save', async () => {
  const before = saved;
  const beforeSnapshot = savedBeforeNewGame;
  try {
    const pendingGame = createGame('掌門輪迴測試');
    pendingGame.disciples.forEach((person) => { person.alive = false; });
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    const previousSaveToPreserve = saved;

    assert.match(app.innerHTML, /data-native-master-death="gameover"/);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-master-newgame' } }) } });
    assert.match(app.innerHTML, /data-native-master-death="newgame-confirm"/);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-master-newgame-start' } }) } });

    assert.match(app.innerHTML, /<form id="start-form"/);
    assert.match(app.innerHTML, /繼續上次修行/);
    assert.equal(saved, previousSaveToPreserve);
    const persistedBeforeNewGame = JSON.parse(previousSaveToPreserve);
    const inMemorySnapshot = JSON.parse(savedBeforeNewGame);
    const normalizedPreviousSave = migrateGameSave(persistedBeforeNewGame);
    assert.ok(normalizedPreviousSave, 'the previous save can be normalized before it is archived');
    assert.equal(inMemorySnapshot.nativePromptSequence, persistedBeforeNewGame.nativePromptSequence + 1,
      'the opened native prompt advances the saved FIFO order before the new-game snapshot');
    inMemorySnapshot.nativePromptSequence = persistedBeforeNewGame.nativePromptSequence;
    assert.deepEqual(inMemorySnapshot, normalizedPreviousSave,
      'the archived snapshot preserves the previous game after current-schema normalization');
    assert.doesNotMatch(app.innerHTML, /native-master-death-modal/);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'continue' } }) } });
    assert.match(app.innerHTML, /data-native-master-death="gameover"/,
      'the previous sect save remains resumable from the new-game screen');
  } finally {
    saved = before;
    savedBeforeNewGame = beforeSnapshot;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'continue' } }) } });
  }
});

test('captured event34 and event78 choices use the native cut-corner button art', async () => {
  const before = saved;
  try {
    for (const eventId of [34, 78, 145]) {
      const pendingGame = createGame('道侶按鈕外觀測試');
      pendingGame.nativeAutoSelectMode = NATIVE_AUTOSELECT_MODE.countdown;
      const source = pendingGame.disciples[eventId === 34 ? 2 : 0];
      const candidate = pendingGame.disciples[eventId === 34 ? 0 : 1];
      if (eventId === 34) source.fami = 6;
      source.onevent = candidate.onevent = true;
      const event = { eventId, sourceId: source.id, candidateId: candidate.id, familyCode: 1 };
      if (eventId === 34) pendingGame.pendingNativeGuestRelationshipProposals = [event];
      else pendingGame.pendingNativeRelationshipProposals = [event];
      saved = JSON.stringify(pendingGame);
      await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

      if (eventId === 145) {
        assert.match(app.innerHTML, /id="native-relationship-145-copy"/);
        assert.doesNotMatch(app.innerHTML, /data-native-relationship-choice/,
          'the art comparison only covers the captured event34/78 prompts');
        continue;
      }
      assert.match(app.innerHTML.match(/<footer class="native-choice-actions"[^>]*>/)?.[0] ?? '', /data-native-relationship-choice/);
      const action = eventId === 34 ? 'resolve-native-guest-relationship' : 'resolve-native-relationship';
      assert.match(app.innerHTML, new RegExp(`data-action="${action}" data-outcome="accept">是</button>`));
      assert.match(app.innerHTML, new RegExp(`data-action="${action}" data-outcome="decline">否</button><span class="native-choice-countdown">\\(60s\\)</span>`));
    }
    const styles = readFileSync(new URL('../src/styles.css', import.meta.url), 'utf8');
    const buttonRule = styles.match(/\.native-choice-actions\[data-native-relationship-choice\] \.native-choice-button \{([^}]+)\}/)?.[1];
    assert.ok(buttonRule, 'captured relationship buttons have a scoped native-art rule');
    assert.match(buttonRule, /border: 0;/);
    assert.match(buttonRule, /border-radius: 0;/);
    assert.match(buttonRule, /background: transparent url\('\/public\/assets\/button-frame\.png'\) center \/ 100% 100% no-repeat;/);
    assert.match(buttonRule, /box-shadow: none;/);
    assert.match(styles, /\.native-choice-actions\[data-native-relationship-choice\] \.native-choice-button:focus-visible \{ outline: 3px solid #f1df53;/,
      'replacing the CSS frame preserves a visible keyboard focus indicator');
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('event34 renders a resumable relationship decision and persists the partner callback', async () => {
  const before = saved;
  try {
    const pendingGame = createGame('事件34 UI 測試');
    pendingGame.nativeAutoSelectMode = NATIVE_AUTOSELECT_MODE.countdown;
    const source = pendingGame.disciples[2];
    const candidate = pendingGame.disciples[0];
    source.fami = 17;
    source.nativeNameParts = { namel: '雲', namef: '青' };
    source.name = '不應使用的 source.name';
    source.nativeOnStar = true;
    candidate.nativeNameParts = { namel: '陸', namef: '知遠' };
    candidate.name = '不應使用的 candidate.name';
    candidate.nativeOnStar = true;
    source.onevent = true;
    candidate.onevent = true;
    pendingGame.pendingNativeGuestRelationshipProposals = [{
      eventId: 34,
      sourceId: source.id,
      candidateId: candidate.id,
    }];
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    assert.match(app.innerHTML, /class="native-choice-panel" role="dialog" aria-modal="true" aria-label="道侶提議"/);
    assert.match(app.innerHTML, /class="native-choice-modal"/);
    assert.doesNotMatch(app.innerHTML, /native-recruitment-person|native-recruitment-note/);
    assert.ok(app.innerHTML.includes('id="native-relationship-copy"><span class="native-choice-person-name">陸知遠★</span>在遊歷時和十萬大山的<span class="native-choice-person-name">雲青</span>互通心意<span class="native-choice-punctuation-pair">，意</span>欲結為道侶，是否同意</p>'),
      'event34 uses the censored/on-star name token for the candidate and raw info token for the source');
    assert.match(app.innerHTML, /data-action="resolve-native-guest-relationship" data-outcome="accept">是<\/button>/);
    assert.match(app.innerHTML, /否<\/button><span class="native-choice-countdown">\(60s\)<\/span><\/span>/);

    await handlers.get('click')({ target: { closest: () => ({ dataset: {
      action: 'resolve-native-guest-relationship', outcome: 'accept',
    } }) } });
    await new Promise((resolve) => setTimeout(resolve, 0));
    assert.doesNotMatch(app.innerHTML, /native-relationship-title/);
    const resolvedSave = JSON.parse(saved);
    assert.deepEqual(resolvedSave.pendingNativeGuestRelationshipProposals, []);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === source.id)?.partnerId, candidate.id);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === candidate.id)?.partnerId, source.id);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === source.id)?.partner0, -1);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === candidate.id)?.partner0, -1);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === source.id)?.onevent, false);
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('event78 renders and resumes its separate relationship decision callback', async () => {
  const before = saved;
  try {
    const pendingGame = createGame('事件78 UI 測試');
    pendingGame.nativeAutoSelectMode = NATIVE_AUTOSELECT_MODE.countdown;
    const source = pendingGame.disciples[0];
    const candidate = pendingGame.disciples[1];
    source.onevent = true;
    candidate.onevent = true;
    pendingGame.pendingNativeRelationshipProposals = [{
      eventId: 78, sourceId: source.id, familyCode: 4, candidateId: candidate.id,
    }];
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    assert.match(app.innerHTML, /class="native-choice-panel" role="dialog" aria-modal="true" aria-label="道侶提議"/);
    assert.ok(app.innerHTML.includes(`id="native-relationship-78-copy"><span class="native-choice-person-name">${source.name}</span>和妙音門<span class="native-choice-person-name">${candidate.name}</span>日久生情，意欲結為道侶，是否同意？</p>`));
    assert.doesNotMatch(app.innerHTML, /native-recruitment-person|native-recruitment-note|原生事件 78/);
    assert.match(app.innerHTML, /data-action="resolve-native-relationship" data-outcome="accept">是<\/button>/);
    assert.match(app.innerHTML, /<span class="native-choice-decline"><button class="native-choice-button" data-action="resolve-native-relationship" data-outcome="decline">否<\/button><span class="native-choice-countdown">\(60s\)<\/span><\/span>/);

    await handlers.get('click')({ target: { closest: () => ({ dataset: {
      action: 'resolve-native-relationship', outcome: 'accept',
    } }) } });
    await new Promise((resolve) => setTimeout(resolve, 0));
    assert.doesNotMatch(app.innerHTML, /native-relationship-78-copy/);
    const resolvedSave = JSON.parse(saved);
    assert.deepEqual(resolvedSave.pendingNativeRelationshipProposals, []);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === source.id)?.partnerId, candidate.id);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === candidate.id)?.partnerId, source.id);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === source.id)?.partner0, -1);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === candidate.id)?.partner0, -1);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === source.id)?.onevent, false);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === candidate.id)?.onevent, false);
    assert.deepEqual(resolvedSave.nativeHistoryEvents, [],
      'relationship state persists while the in-session sect event card does not');
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('event113 renders the native proposal text and shows the callback 114 decline result', async () => {
  const before = saved;
  try {
    const pendingGame = createGame('事件113 UI 測試');
    pendingGame.nativeAutoSelectMode = NATIVE_AUTOSELECT_MODE.countdown;
    pendingGame.nativePromptSequence = 1;
    const source = pendingGame.disciples[0];
    const candidate = pendingGame.disciples[1];
    source.onevent = true;
    pendingGame.pendingNativeRelationshipProposals = [{
      eventId: 113,
      sourceId: source.id,
      candidateId: candidate.id,
      nativePromptOrder: 1,
    }];
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    assert.match(app.innerHTML, /class="native-choice-panel" role="dialog" aria-modal="true" aria-label="道侶提議"/);
    assert.ok(app.innerHTML.includes(`id="native-relationship-113-copy"><span class="native-choice-person-name">${source.name}</span>和<span class="native-choice-person-name">${candidate.name}</span>日夜相處，漸生情愫，意欲結為道侶，是否同意呢？</p>`));
    assert.match(app.innerHTML, /data-action="resolve-native-relationship" data-outcome="accept">是<\/button>/);
    assert.match(app.innerHTML, /data-action="resolve-native-relationship" data-outcome="decline">否<\/button><span class="native-choice-countdown">\(60s\)<\/span>/);

    await handlers.get('click')({ target: { closest: () => ({ dataset: {
      action: 'resolve-native-relationship', outcome: 'decline',
    } }) } });
    await new Promise((resolve) => setTimeout(resolve, 0));
    assert.doesNotMatch(app.innerHTML, /native-relationship-113-copy/);
    const resolvedSave = JSON.parse(saved);
    assert.deepEqual(resolvedSave.pendingNativeRelationshipProposals, []);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === source.id)?.partnerId, null);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === source.id)?.onevent, false);
    assert.equal(toast.textContent, `${source.name}婉拒了結為道侶的提議。`,
      'the event114 callback selects its native decline result copy');
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('event145 renders the recovered marriage proposal and accepts it without moving anyone in', async () => {
  const before = saved;
  try {
    const pendingGame = createGame('事件145 UI 測試');
    pendingGame.nativeAutoSelectMode = NATIVE_AUTOSELECT_MODE.countdown;
    const source = pendingGame.disciples[0];
    const candidate = pendingGame.disciples[1];
    source.onevent = true;
    candidate.onevent = true;
    pendingGame.pendingNativeRelationshipProposals = [{
      eventId: 145, sourceId: source.id, candidateId: candidate.id,
    }];
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    assert.match(app.innerHTML, /class="native-choice-panel" role="dialog" aria-modal="true" aria-label="道侶提議"/);
    assert.ok(app.innerHTML.includes(`id="native-relationship-145-copy"><span class="native-choice-person-name">${source.name}</span>被<span class="native-choice-person-name">${candidate.name}</span>的溫柔所打動，心中升起了與之一生一世的想法。是否同意他們結為道侶？</p>`));
    assert.match(app.innerHTML, /data-action="resolve-native-relationship" data-outcome="accept">是<\/button>/);

    await handlers.get('click')({ target: { closest: () => ({ dataset: {
      action: 'resolve-native-relationship', outcome: 'accept',
    } }) } });
    await new Promise((resolve) => setTimeout(resolve, 0));
    assert.doesNotMatch(app.innerHTML, /native-relationship-145-copy/);
    const resolvedSave = JSON.parse(saved);
    assert.deepEqual(resolvedSave.pendingNativeRelationshipProposals, []);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === source.id)?.partnerId, candidate.id);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === candidate.id)?.partnerId, source.id);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === source.id)?.partner0, -1);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === candidate.id)?.partner0, -1);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === source.id)?.feel, source.feel + 10);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === candidate.id)?.feel, candidate.feel + 10);
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('job1dead and modeled relationship prompts render in shared FIFO queue order', async () => {
  const before = saved;
  try {
    const pendingGame = createGame('原生跨事件佇列次序測試');
    pendingGame.disciples[0].alive = false;
    const guestSource = pendingGame.disciples[2];
    const guestCandidate = pendingGame.disciples[0];
    guestSource.fami = 17;
    const relationshipSource = pendingGame.disciples[0];
    const relationshipCandidate = pendingGame.disciples[1];
    for (const person of [guestSource, guestCandidate, relationshipSource, relationshipCandidate]) {
      person.onevent = true;
    }
    pendingGame.nativeAutoSelectMode = NATIVE_AUTOSELECT_MODE.countdown;
    pendingGame.pendingNativeGuestRelationshipProposals = [{
      eventId: 34, sourceId: guestSource.id, candidateId: guestCandidate.id, nativePromptOrder: 1,
    }];
    pendingGame.pendingNativeRelationshipProposals = [{
      eventId: 78, sourceId: relationshipSource.id, familyCode: 1,
      candidateId: relationshipCandidate.id, nativePromptOrder: 2,
    }];
    pendingGame.pendingNativeMasterDeaths = [{ eventId: 'job1dead', nativePromptOrder: 3 }];
    pendingGame.nativePromptSequence = 3;
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    assert.match(app.innerHTML, /id="native-relationship-copy"/);
    assert.doesNotMatch(app.innerHTML, /native-relationship-78-copy/);
    assert.equal((app.innerHTML.match(/class="native-choice-modal"/g) ?? []).length, 1,
      'only the shared native queue head is shown at a time');

    await handlers.get('click')({ target: { closest: () => ({ dataset: {
      action: 'resolve-native-guest-relationship', outcome: 'decline',
    } }) } });
    await new Promise((resolve) => setTimeout(resolve, 0));

    assert.doesNotMatch(app.innerHTML, /id="native-relationship-copy"/);
    assert.match(app.innerHTML, /id="native-relationship-78-copy"/);
    assert.equal((app.innerHTML.match(/class="native-choice-modal"/g) ?? []).length, 1);

    await handlers.get('click')({ target: { closest: () => ({ dataset: {
      action: 'resolve-native-relationship', outcome: 'decline',
    } }) } });
    await new Promise((resolve) => setTimeout(resolve, 0));

    assert.doesNotMatch(app.innerHTML, /native-relationship-78-copy/);
    assert.match(app.innerHTML, /native-master-death-modal/,
      'job1dead remains behind earlier prompts, then becomes the next shared queue head');
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('native autoselect mode 1 immediately resolves relationship prompts as decline', async () => {
  const before = saved;
  try {
    const pendingGame = createGame('原生自動拒絕測試');
    const source = pendingGame.disciples[0];
    const candidate = pendingGame.disciples[1];
    source.onevent = true;
    candidate.onevent = true;
    pendingGame.pendingNativeRelationshipProposals = [{
      eventId: 78, sourceId: source.id, familyCode: 1, candidateId: candidate.id,
    }];
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await new Promise((resolve) => setTimeout(resolve, 20));

    assert.doesNotMatch(app.innerHTML, /native-relationship-78-copy/);
    const resolvedSave = JSON.parse(saved);
    assert.deepEqual(resolvedSave.pendingNativeRelationshipProposals, []);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === source.id)?.feel, source.feel - 5);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === candidate.id)?.feel, candidate.feel - 5);
    assert.deepEqual(resolvedSave.nativeHistoryEvents, []);
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('native autoselect mode 1 immediately sends event34 callback 36', async () => {
  const before = saved;
  try {
    const pendingGame = createGame('事件34原生自動拒絕測試');
    const source = pendingGame.disciples[2];
    const candidate = pendingGame.disciples[0];
    source.fami = 17;
    source.onevent = true;
    candidate.onevent = true;
    pendingGame.nativeAutoSelectMode = NATIVE_AUTOSELECT_MODE.immediate;
    pendingGame.pendingNativeGuestRelationshipProposals = [{
      eventId: 34, sourceId: source.id, candidateId: candidate.id,
    }];
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await new Promise((resolve) => setTimeout(resolve, 20));

    assert.doesNotMatch(app.innerHTML, /native-relationship-copy/);
    const resolvedSave = JSON.parse(saved);
    assert.deepEqual(resolvedSave.pendingNativeGuestRelationshipProposals, []);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === source.id)?.alive, true);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === source.id)?.onevent, false);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === candidate.id)?.onevent, false);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === candidate.id)?.feel, candidate.feel - 5);
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('native autoselect countdown sends event34 callback 36 after 60 ticks', async () => {
  const before = saved;
  const oldSetInterval = globalThis.setInterval;
  const oldClearInterval = globalThis.clearInterval;
  const intervals = [];
  globalThis.setInterval = (callback, delay) => {
    const timer = { callback, delay, cleared: false };
    intervals.push(timer);
    return timer;
  };
  globalThis.clearInterval = (timer) => { if (timer) timer.cleared = true; };
  try {
    const pendingGame = createGame('事件34倒數拒絕測試');
    const source = pendingGame.disciples[2];
    const candidate = pendingGame.disciples[0];
    source.fami = 17;
    source.onevent = true;
    candidate.onevent = true;
    pendingGame.nativeAutoSelectMode = NATIVE_AUTOSELECT_MODE.countdown;
    pendingGame.pendingNativeGuestRelationshipProposals = [{
      eventId: 34, sourceId: source.id, candidateId: candidate.id,
    }];
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    const timer = intervals.find(({ delay }) => delay === 1000);
    assert.ok(timer, 'event34 starts the one-second countdown');
    assert.match(app.innerHTML, /否<\/button><span class="native-choice-countdown">\(60s\)<\/span><\/span>/);
    for (let second = 0; second < 60; second += 1) timer.callback();
    await new Promise((resolve) => setTimeout(resolve, 0));

    assert.equal(timer.cleared, true);
    assert.doesNotMatch(app.innerHTML, /native-relationship-copy/);
    const resolvedSave = JSON.parse(saved);
    assert.deepEqual(resolvedSave.pendingNativeGuestRelationshipProposals, []);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === source.id)?.alive, true);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === source.id)?.onevent, false);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === candidate.id)?.onevent, false);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === candidate.id)?.feel, candidate.feel - 5);
  } finally {
    globalThis.setInterval = oldSetInterval;
    globalThis.clearInterval = oldClearInterval;
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('native autoselect countdown sends event78 callback 79 after 60 ticks', async () => {
  const before = saved;
  const oldSetInterval = globalThis.setInterval;
  const oldClearInterval = globalThis.clearInterval;
  const intervals = [];
  globalThis.setInterval = (callback, delay) => {
    const timer = { callback, delay, cleared: false };
    intervals.push(timer);
    return timer;
  };
  globalThis.clearInterval = (timer) => { if (timer) timer.cleared = true; };
  try {
    const pendingGame = createGame('事件78倒數拒絕測試');
    const source = pendingGame.disciples[0];
    const candidate = pendingGame.disciples[1];
    source.onevent = true;
    candidate.onevent = true;
    pendingGame.nativeAutoSelectMode = NATIVE_AUTOSELECT_MODE.countdown;
    pendingGame.pendingNativeRelationshipProposals = [{
      eventId: 78, sourceId: source.id, familyCode: 1, candidateId: candidate.id,
    }];
    saved = JSON.stringify(pendingGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    const timer = intervals.find(({ delay }) => delay === 1000);
    assert.ok(timer, 'event78 starts the one-second countdown');
    assert.match(app.innerHTML, /否<\/button><span class="native-choice-countdown">\(60s\)<\/span><\/span>/);
    for (let second = 0; second < 60; second += 1) timer.callback();
    await new Promise((resolve) => setTimeout(resolve, 0));

    assert.equal(timer.cleared, true);
    assert.doesNotMatch(app.innerHTML, /native-relationship-78-copy/);
    const resolvedSave = JSON.parse(saved);
    assert.deepEqual(resolvedSave.pendingNativeRelationshipProposals, []);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === source.id)?.feel, source.feel - 5);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === candidate.id)?.feel, candidate.feel - 5);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === source.id)?.onevent, false);
    assert.equal(resolvedSave.disciples.find(({ id }) => id === candidate.id)?.onevent, false);
  } finally {
    globalThis.setInterval = oldSetInterval;
    globalThis.clearInterval = oldClearInterval;
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('combat roster loads successive native-sized batches at the scroll boundary', async () => {
  const savedBeforeRosterTest = saved;
  const fixture = createGame('戰鬥名冊分批 UI 測試');
  const personTemplate = structuredClone(fixture.disciples[0]);
  fixture.disciples = Array.from({ length: 61 }, (_, index) => {
    const person = structuredClone(personTemplate);
    Object.assign(person, {
      id: index + 1,
      name: `批次門徒${index + 1}`,
      nativeJob: index === 0 ? 1 : 0,
      age: 18,
      alive: true,
      leave: false,
      guest: false,
      isPet: false,
      fly: false,
      onevent: false,
    });
    return person;
  });

  fightteamRosterNode = { scrollTop: 0, clientHeight: 200, scrollHeight: 500 };
  simulateFightteamRosterReplacement = true;
  try {
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'battle' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'battle-roster-open' } }) } });

    const renderedPersonRows = () => (app.innerHTML.match(/class="squad-person /g) ?? []).length;
    const dispatchRosterScroll = () => handlers.get('scroll')({ target: {
      closest: (selector) => selector === '[data-fightteam-roster]' ? fightteamRosterNode : null,
    } });
    const scrollToRosterEnd = () => {
      fightteamRosterNode.scrollTop = fightteamRosterNode.scrollHeight - fightteamRosterNode.clientHeight;
      dispatchRosterScroll();
    };

    assert.equal(renderedPersonRows(), 30, 'the roster starts with one native-sized batch');
    assert.match(app.innerHTML, /已顯示 30 \/ 61 人/);
    handlers.get('scroll')({ target: { closest: () => null } });
    fightteamRosterNode.scrollTop = 100;
    dispatchRosterScroll();
    assert.equal(renderedPersonRows(), 30, 'unrelated and non-boundary scrolls do not request another batch');

    scrollToRosterEnd();
    assert.equal(renderedPersonRows(), 60, 'the first boundary scroll reveals the next 30 people');
    assert.match(app.innerHTML, /已顯示 60 \/ 61 人/);
    assert.equal(fightteamRosterNode.scrollTop, 300,
      'the app restores the scroll position after rerender replaces the roster element');

    scrollToRosterEnd();
    assert.equal(renderedPersonRows(), 61, 'the final batch contains only the remaining person');
    assert.match(app.innerHTML, /批次門徒61/);
    assert.doesNotMatch(app.innerHTML, /fightteam-batch-status/,
      'the continuation hint disappears when the full roster is visible');

    const fullRosterMarkup = app.innerHTML;
    const fullRosterNode = fightteamRosterNode;
    scrollToRosterEnd();
    assert.strictEqual(fightteamRosterNode, fullRosterNode, 'scrolling after the last batch does not rerender');
    assert.equal(app.innerHTML, fullRosterMarkup);
  } finally {
    simulateFightteamRosterReplacement = false;
    fightteamRosterNode = null;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'battle-roster-close' } }) } });
    saved = savedBeforeRosterTest;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
  }
});

test('overview sidebar renders mapped native sect history newest first', async () => {
  const savedBefore = saved;
  try {
    const fixture = createGame('總覽原生記事測試宗門');
    const person = fixture.disciples[0];
    const source = fixture.disciples.find((entry) => entry.id === 3);
    const target = fixture.disciples.find((entry) => entry.id === 1);
    source.nativeOnStar = true;
    target.nativeOnStar = true;
    fixture.nativeHistoryEvents = [
      {
        eventId: 93,
        relatedPersonId: person.id,
        payload: [93, person.id],
        nativeYear: 8,
        nativeYearKnown: true,
        season: '第 8 年 1 月上旬',
      },
      {
        eventId: 59,
        relatedPersonId: target.id,
        sourcePersonId: source.id,
        targetPersonId: target.id,
        compensationAmount: 100,
        compensationDisplayFlag: 1,
        payload: [59, 4, source.id, target.id, 100, 1],
        season: '第 8 年 1 月上旬',
      },
      ...[63, 64].map((eventId) => ({
        eventId,
        relatedPersonId: target.id,
        sourcePersonId: source.id,
        targetPersonId: target.id,
        payload: [eventId, source.id, target.id],
        season: '第 8 年 2 月中旬',
      })),
      {
        eventId: 93,
        relatedPersonId: person.id,
        payload: [93, person.id],
        nativeYear: 9,
        nativeYearKnown: true,
        season: '第 9 年 1 月上旬',
      },
    ];
    fixture.log = [{
      id: 'local-only',
      season: '第 9 年 1 月上旬',
      title: 'LOCAL LOG ONLY',
      body: 'LOCAL LOG TEXT MUST NOT BE ON THE NATIVE FEED',
      kind: 'info',
    }];
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    const sidebar = app.innerHTML.match(/<aside class="event-sidebar event-sidebar--native"[\s\S]*?<\/aside>/)?.[0] ?? '';
    assert.match(sidebar, /查看完整宗門記事/);
    assert.equal((sidebar.match(/data-native-sect-history="93"/g) ?? []).length, 2);
    for (const eventId of [59, 63, 64]) {
      assert.match(sidebar, new RegExp(`data-native-sect-history="${eventId}"`));
    }
    assert.ok(sidebar.indexOf('第9年') < sidebar.indexOf('第8年'),
      'the newest mapped native row appears first');
    assert.ok(sidebar.indexOf('data-native-sect-history="64"')
      < sidebar.indexOf('data-native-sect-history="63"'),
    'same-year native records preserve reverse insertion order');
    assert.doesNotMatch(sidebar, /LOCAL LOG TEXT MUST NOT BE ON THE NATIVE FEED/,
      'the native overview feed must not substitute local summary logs for native history');
  } finally {
    saved = savedBefore;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('matches the prototype primary tabs and keeps secondary routes reachable', async (t) => {
  const savedBefore = saved;
  t.after(async () => {
    saved = savedBefore;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  });
  saved = JSON.stringify(savedGame);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });

  const windowBar = app.innerHTML.match(/<header class="app-header">[\s\S]*?<\/header>/)?.[0];
  assert.match(windowBar ?? '', /<span class="app-window-title">建立门派<\/span>/);
  assert.match(windowBar ?? '', /class="app-header__mobile-action"[\s\S]*?data-action="next-season"/);
  assert.doesNotMatch(windowBar ?? '', /header-sect|header-local/);
  assert.match(app.innerHTML, /class="status-sidebar"/);
  assert.match(app.innerHTML, /月下草/);
  assert.match(app.innerHTML, /青玉/);
  assert.doesNotMatch(app.innerHTML, /資源 #2|資源 #10/);
  assert.match(app.innerHTML, /class="top-nav"/);
  assert.match(app.innerHTML, /class="event-sidebar(?:\s|\")/);
  assert.match(app.innerHTML, /class="panel breakthrough-panel/);
  assert.match(app.innerHTML, /下次突破死亡風險/);
  assert.match(app.innerHTML, /此階段不觸發/);
  const nav = app.innerHTML.match(/<nav class="top-nav"[\s\S]*?<\/nav>/)?.[0];
  assert.ok(nav, 'primary navigation should render');
  assert.equal((nav.match(/class="top-nav__item/g) ?? []).length, 5);
  for (const label of ['行動', '設施', '門徒', '道具', '設置']) {
    assert.match(nav, new RegExp(`>${label}<`));
  }
  assert.doesNotMatch(nav, />交易</);
  assert.match(nav, /aria-label="道具"/);
  assert.match(app.innerHTML, /data-tab="market">前往百寶閣/);
  assert.match(app.innerHTML, /data-action="tab" data-tab="battle">前往討伐/);
  assert.match(app.innerHTML, /data-action="tab" data-tab="exploration">查看秘境/);
  assert.match(app.innerHTML, /data-action="tab" data-tab="chronicle" aria-label="查看完整宗門記事"/);

  const routes = [
    ['overview', '掌門'],
    ['production', '五峰營運'],
    ['disciples', '弟子名冊'],
    ['market', '百寶閣'],
    ['battle', '伏魔討伐'],
    ['library', '功法與傳承'],
    ['chronicle', '宗門記事'],
    ['settings', '設置'],
    ['exploration', '秘境名錄'],
  ];
  const primaryTabByRoute = {
    overview: 'overview',
    production: 'production',
    disciples: 'disciples',
    market: 'library',
    battle: 'overview',
    library: 'library',
    chronicle: 'overview',
    settings: 'settings',
    exploration: 'overview',
  };
  for (const [id, heading] of routes) {
    if (id === 'battle') {
      await handlers.get('click')({
        target: { closest: () => ({ dataset: { action: 'tab', tab: 'settings' } }) },
      });
      const flightSave = JSON.parse(saved);
      flightSave.nativeFloats = {};
      flightSave.nativeSaveMaps = { ...(flightSave.nativeSaveMaps ?? {}), floats: {} };
      const ascended = flightSave.disciples.find((person) => person.id === 4);
      ascended.fly = true;
      ascended.onevent = true;
      ascended.age = 14;
      ascended.alive = true;
      const squadCandidate = structuredClone(flightSave.disciples[0]);
      Object.assign(squadCandidate, {
        id: 5, name: '手動編隊測試', job: 'cultivate', nativeJob: 0, age: 18,
        alive: true, leave: false, guest: false, isPet: false, onevent: false, fly: false,
      });
      const underageCandidate = structuredClone(squadCandidate);
      Object.assign(underageCandidate, { id: 6, name: '未成年測試', job: 'guard', nativeJob: -1, age: 14 });
      const unknownAgeCandidate = structuredClone(squadCandidate);
      Object.assign(unknownAgeCandidate, {
        id: 7, name: '年齡未知測試', age: 18, nativeAgeKnown: false,
      });
      const missingAgeCandidate = structuredClone(squadCandidate);
      Object.assign(missingAgeCandidate, { id: 8, name: '缺少年齡測試' });
      delete missingAgeCandidate.age;
      flightSave.disciples.push(squadCandidate, underageCandidate, unknownAgeCandidate, missingAgeCandidate);
      saved = JSON.stringify(flightSave);
      await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    }
    await handlers.get('click')({
      target: { closest: () => ({ dataset: { action: 'tab', tab: id } }) },
    });
    assert.ok(app.innerHTML.includes(heading), `${id} page should render ${heading}`);
    assert.match(app.innerHTML, /class="status-sidebar"/);
    assert.match(app.innerHTML, /class="event-sidebar(?:\s|\")/);
    const currentPrimaryTabs = [...(app.innerHTML.match(/<nav class="top-nav"[\s\S]*?<\/nav>/)?.[0] ?? '').matchAll(/data-tab="([^"]+)"[^>]*aria-current="page"/g)]
      .map((match) => match[1]);
    assert.deepEqual(currentPrimaryTabs, [primaryTabByRoute[id]], `${id} should keep exactly its mapped primary tab active`);
    if (id === 'market') {
      const marketNav = app.innerHTML.match(/<nav class="top-nav"[\s\S]*?<\/nav>/)?.[0];
      assert.match(marketNav, /data-tab="library"[^>]*aria-current="page"/);
      assert.doesNotMatch(marketNav, /data-tab="market"/);
      assert.equal((app.innerHTML.match(/class="native-market-row"/g) ?? []).length, 16);
      assert.equal((app.innerHTML.match(/class="native-shop-category"/g) ?? []).length, 5);
      assert.equal((app.innerHTML.match(/class="native-shop-title"/g) ?? []).length, 3);
      assert.equal((app.innerHTML.match(/class="native-shopma-item"/g) ?? []).length, 16);
      assert.match(app.innerHTML, /data-native-shop-category="0">[\s\S]*?排除上限 3[\s\S]*?非負選值 0–2/);
      assert.match(app.innerHTML, /data-native-shop-category="4">[\s\S]*?排除上限 10[\s\S]*?非負選值 0–9/);
      assert.match(app.innerHTML, /root\.buydrug 會拒絕大於或等於此表值的選值/);
      assert.match(app.innerHTML, /此檢查本身未證明負值如何處理/);
      assert.match(app.innerHTML, /分類名稱、商品內容和付款價格尚未由此表解析/);
      assert.match(app.innerHTML, /data-native-shop-title="buy0">[\s\S]*?靈草全種類包/);
      assert.match(app.innerHTML, /data-native-shop-title="buy1">[\s\S]*?靈材全種類包/);
      assert.match(app.innerHTML, /data-native-shop-title="buy2">[\s\S]*?10億靈石/);
      assert.match(app.innerHTML, /buy0、buy1、buy2，並將本地化結果傳入對應 UI 目標的動態呼叫/);
      assert.match(app.innerHTML, /未證明對應 dns\.shop 的分類索引、商品價格或付款流程/);
      assert.match(app.innerHTML, /data-action="native-market-trade" data-direction="buy" data-group="grass" data-index="0"/);
      assert.match(app.innerHTML, /data-action="native-market-trade" data-direction="sell" data-group="rock" data-index="7"/);
      assert.match(app.innerHTML, /data-native-shopma-key="grass0">[\s\S]*?月下草[\s\S]*?10,000,000 個/);
      assert.match(app.innerHTML, /data-native-shopma-key="rock7">[\s\S]*?九棱玄晶[\s\S]*?30 個/);
      assert.match(app.innerHTML, /購買的物資僅能在這個輪回內使用，沒用完就進入下個輪回的話這些物資不會保留。/);
      assert.match(app.innerHTML, /付款商品與收據驗證仍由原生服務處理/);
      assert.match(app.innerHTML, /原型資源餘額/);
    }
    if (id === 'battle') {
      assert.match(app.innerHTML, /月下草 ×100/);
      assert.match(app.innerHTML, /青玉 ×100/);
      assert.doesNotMatch(app.innerHTML, /資源 #2|資源 #10/);
      assert.match(app.innerHTML, /data-action="heal-all">治癒全隊/,
        'the native combat page exposes its own team-heal control');
      assert.match(app.innerHTML, /data-action="fight"[^>]*>出發！/);
      assert.doesNotMatch(app.innerHTML, /native-fight-start|native-fight-close|原生出征起始畫面/,
        'the native gofight entry is represented by the real departure control, without an extra preview action');
    }
    if (id === 'production') {
      assert.match(app.innerHTML, /庇護民眾 ×4/);
      assert.match(app.innerHTML, /月下草 ×4/);
      assert.match(app.innerHTML, /青玉 ×100/);
      assert.match(app.innerHTML, /原生職務代碼 &lt; 1：依境界計算旬費；餘額需高於費用才扣款/);
      assert.match(app.innerHTML, /旬費 1 靈石\/旬/,
        'the assignment row shows the guest cultivator fee only after its native level is known');
      assert.doesNotMatch(app.innerHTML, /空閒修煉者每旬消耗 1 靈石/);
    }
    if (id === 'disciples') {
      assert.match(app.innerHTML, /data-native-legacy-name="77"[\s\S]*?原生傳承[\s\S]*?金拂塵法/,
        'the disciple detail should resolve a lazy native legacy name from its imported condition record');
      assert.equal((app.innerHTML.match(/class="detail-current detail-current--work-rate"/g) ?? []).length, 4,
        'the disciple page should render individual planting, mining, alchemy, and forging rates');
      for (const [workType, label] of [[3, '種植效率'], [4, '採礦效率'], [5, '煉丹效率'], [6, '煉器效率']]) {
        assert.match(app.innerHTML, new RegExp(`data-native-work="${workType}"[\\s\\S]*?${label}[\\s\\S]*?原生 _work\\[${workType}\\]`));
      }
      assert.match(app.innerHTML, /職位名額彙整、旬數與實際產量仍未完全還原/);
    }
    if (id === 'library') {
      assert.match(app.innerHTML, /data-book-writer/);
      const writerSelect = app.innerHTML.match(/<select id="library-writer"[\s\S]*?<\/select>/)?.[0] ?? '';
      assert.doesNotMatch(writerSelect, /<option value="4"/,
        'root.checklive-ineligible event/ascended people are not offered as writers');
      assert.match(app.innerHTML, /360 旬/);
      assert.match(writerSelect, /著作 1\/3 卷/);
      assert.match(writerSelect, /著作上限未核實/);
      assert.match(app.innerHTML, /保留所有進度/);
      assert.match(app.innerHTML, /金神行篇卷壹/);
      assert.match(app.innerHTML, /原生書名與卷號規則已還原/);
      assert.doesNotMatch(app.innerHTML, /書名表.*仍待核實|原生書名待還原/);
      assert.match(app.innerHTML, /effect\[10\] 4.5/);
      assert.match(app.innerHTML, /1 人符合、1 人條件不符、0 人資料不足/);
      assert.match(app.innerHTML, /作者 _level_l（\+0xD8）欄位讀取與乘入效果公式已由雜湊固定的 ARM64／IL2CPP 資料確認/);
      assert.match(app.innerHTML, /Unity 隨機狀態與原作輸出未比對/);
      assert.doesNotMatch(app.innerHTML, /data-action="assign-technique"|data-technique-person/,
        'the library no longer models native books as an individually assigned item');
      await handlers.get('change')({ target: {
        matches: (selector) => selector === '[data-book-writer]',
        value: '2',
      } });
      assert.equal(JSON.parse(saved).bookWriterId, 2, 'writer selection is persisted');
      assert.match(app.innerHTML, /沈令儀正在撰寫/);
      assert.match(app.innerHTML, /value="0" aria-label="功法撰寫進度"/);
      await handlers.get('change')({ target: {
        matches: (selector) => selector === '[data-book-writer]',
        value: '-1',
      } });
      assert.equal(JSON.parse(saved).bookWriterId, null, 'the no-writer option pauses progress');
    }
    if (id === 'battle') {
      assert.equal((app.innerHTML.match(/data-action="enemy-pick"/g) ?? []).length, 8);
      assert.match(app.innerHTML, /aria-label="預期勝率"[\s\S]*?預期勝率[\s\S]*?隊伍戰力/);
      assert.match(app.innerHTML, /宗門周邊/);
      assert.match(app.innerHTML, /出發後進度會逐旬累積[\s\S]*?原作動畫與實際結果尚未比對/);
      assert.match(app.innerHTML, /--native-fightbar-width:33\.889062vw;--native-fightbar-height:0\.781250vw/);
      assert.match(app.innerHTML, /class="native-fightbar-reference" role="img"[^>]*><span style="width:0%"><\/span>/);
      const styles = readFileSync(new URL('../src/styles.css', import.meta.url), 'utf8');
      assert.match(styles, /\.native-fightbar-reference\s*\{[^}]*background:\s*transparent;/);
      assert.doesNotMatch(styles.match(/\.native-fightbar-reference\s*\{[^}]*\}/)?.[0] ?? '', /border:/,
        'the native Image has no invented outlined track');
      assert.match(styles, /\.native-fightbar-reference\s*>\s*span\s*\{[^}]*background:\s*#fff;/);
      assert.doesNotMatch(styles.match(/\.native-fightbar-reference\s*>\s*span\s*\{[^}]*\}/)?.[0] ?? '', /transition:/,
        'the recovered Image width changes directly without a CSS-only tween');
      assert.match(app.innerHTML, /可能獲得的獎勵/);
      assert.match(app.innerHTML, /庇護民眾 ×10/);
      assert.match(app.innerHTML, /data-action="battle-roster-open"[^>]*>編隊/,
        'the combat page exposes the native 編隊 entry point');
      assert.doesNotMatch(app.innerHTML, /data-team=/,
        'the disciple chooser stays behind the 編隊 entry point');
      assert.doesNotMatch(app.innerHTML, /data-fightteam-modal/,
        'the native roster overlay starts closed');
      const savedBeforeFormationEntry = saved;
      await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'battle-roster-open' } }) } });
      assert.equal(saved, savedBeforeFormationEntry, 'opening the formation editor does not mutate the game save');
      assert.match(app.innerHTML, /data-fightteam-modal[\s\S]*?role="dialog" aria-modal="true"[\s\S]*?編隊名冊/);
      assert.match(app.innerHTML, /class="fightteam-roster" data-fightteam-roster role="region"[^>]*tabindex="0"/,
        'the combat roster has a scroll region that can request further native-sized batches');
      assert.equal((app.innerHTML.match(/隊伍 \d+ 人 · 可選 \d+ 人/g) ?? []).length, 2,
        'the two counts are labelled separately instead of implying a native party-size cap');
      assert.match(app.innerHTML, /fightteam-footer[\s\S]*?data-action="heal-all"[\s\S]*?治療全部[\s\S]*?data-action="battle-roster-close"[^>]*>確定/,
        'the source-backed roster overlay groups healing and confirmation in its footer');
      assert.match(app.innerHTML, /fightteam-width:600px;--fightteam-scroll-delta:-145\.60000610351562px;--fightteam-footer-height:102\.89px;--fightteam-helper-width:572\.33px;--fightteam-helper-height:55\.40px;--fightteam-button-width:200px;--fightteam-button-height:50px/,
        'the modal geometry uses the measured Unity team-panel dimensions');
      assert.match(app.innerHTML, /fightteam-scroll-delta:-145\.60000610351562px;[\s\S]*data-native-roster-content-height="857\.40"/,
        'the panel keeps the serialized scroll-container and content-height reference');
      assert.match(app.innerHTML, /還春丹尚有 [\d,]+ 個/,
        'the footer help text uses the live local pill inventory');
      await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'battle-roster-close' } }) } });
      assert.notEqual(saved, savedBeforeFormationEntry,
        'confirmation refreshes the native expected-force values in the known float ledger');
      const confirmedFightLedger = JSON.parse(saved);
      assert.equal(Number.isFinite(confirmedFightLedger.nativeFloats.atk), true);
      assert.equal(Number.isFinite(confirmedFightLedger.nativeFloats.atkmax), true);
      assert.deepEqual(confirmedFightLedger.nativeSaveMaps.floats, confirmedFightLedger.nativeFloats,
        'confirmation writes both totals back to the retained native save-map projection');
      assert.doesNotMatch(app.innerHTML, /data-team=/, 'finishing formation returns to the combat page');
      assert.doesNotMatch(app.innerHTML, /data-fightteam-modal/, 'confirming the roster closes the overlay');
      await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'battle-roster-open' } }) } });
      assert.match(app.innerHTML, /data-team="2"[^>]*disabled/, 'a disciple assigned to a sect job cannot join the squad');
      assert.match(app.innerHTML, /data-team="3"[^>]*disabled/, 'a native guest cannot join the squad');
      assert.match(app.innerHTML, /客卿/);
      assert.match(app.innerHTML, /data-team="4"[^>]*disabled/, 'a flying disciple cannot join the squad');
      assert.match(app.innerHTML, /已飛升/);
      assert.equal(JSON.parse(saved).disciples.find((person) => person.id === 4).alive, false,
        'the native checklive side effect is persisted when the combat route inspects a flying disciple');
      assert.doesNotMatch(app.innerHTML, /data-team="1"/, 'the native role-1 sect master has no member-selection checkbox');
      assert.match(app.innerHTML, /aria-label="掌門固定計入戰力預覽">計入預覽/, 'the sect master is fixed in the expected-force preview');
      assert.match(app.innerHTML, /data-action="select-person" data-id="1" aria-label="查看[^"]+資料"/, 'the leader name remains a separate person-details control');
      assert.match(app.innerHTML, /data-native-label="leader">領隊/,
        'the sect-master row uses the native leader-marked row label recovered from the Unity template');
      assert.doesNotMatch(app.innerHTML, /data-native-label="leader">領隊<\/span><i class="injury-label">特殊職務/,
        'the leader-marked row uses the role badge instead of the generic positive-job status');
      assert.match(app.innerHTML, /data-team="5"(?![^>]*checked)/, 'an unassigned adult begins unchecked');
      assert.match(app.innerHTML, /data-team="6"[^>]*disabled(?![^>]*checked)/,
        'a previously selected underage member is omitted from the active team');
      assert.match(app.innerHTML, /data-team="7"[^>]*disabled/,
        'an age explicitly marked unknown cannot enter the editable roster');
      assert.match(app.innerHTML, /data-team="8"[^>]*disabled/,
        'a missing age cannot enter the editable roster');
      assert.match(app.innerHTML, /年齡未解析/,
        'the roster explains why an otherwise idle person with unknown age is unavailable');
      assert.equal(JSON.parse(saved).disciples.find(({ id }) => id === 6).nativeJob, -1,
        'opening the route does not erase the saved role of an underage member');
      assert.equal(JSON.parse(saved).disciples.find((person) => person.id === 1).nativeJob, 1,
        'the preview includes the leader without changing native sect-master role 1');
      await handlers.get('change')({ target: {
        matches: (selector) => selector === '[data-team]',
        dataset: { team: '5' },
        checked: true,
      } });
      assert.equal(JSON.parse(saved).disciples.find(({ id }) => id === 5).nativeJob, -1,
        'manual selection writes the native exorcism-team role');
      assert.match(app.innerHTML, /data-team="5"[^>]*checked/);
      await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'settings' } }) } });
      await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'battle' } }) } });
      assert.doesNotMatch(app.innerHTML, /data-team=/, 'returning to combat keeps the roster editor closed');
      await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'battle-roster-open' } }) } });
      assert.match(app.innerHTML, /data-team="5"[^>]*checked/, 'reopening the route restores selected job -1 members');
      assert.doesNotMatch(app.innerHTML, /data-team="1"/,
        'the fixed preview leader never becomes a temporary roster checkbox');
      assert.match(app.innerHTML, /計入預覽/);
      await handlers.get('change')({ target: {
        matches: (selector) => selector === '[data-team]',
        dataset: { team: '5' },
        checked: false,
      } });
      assert.equal(JSON.parse(saved).disciples.find(({ id }) => id === 5).nativeJob, 0,
        'manual deselection clears the native team role');
      const becameEligibleSave = JSON.parse(saved);
      becameEligibleSave.disciples.find(({ id }) => id === 6).age = 15;
      saved = JSON.stringify(becameEligibleSave);
      await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
      const beforeCombatStart = saved;
      await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'fight' } }) } });
      assert.equal(JSON.parse(saved).nativeCombat.remainingXuns, 6,
        'starting a fight persists the native six-xun timer');
      assert.match(app.innerHTML, /native-fight-progress[\s\S]*?本機推演 [\d,]+%[\s\S]*?尚餘 6 \/ 6 旬/);
      assert.match(app.innerHTML, /data-action="fight" disabled>出征進行中/);
      const inProgressSave = JSON.parse(saved);
      inProgressSave.nativeCombat.remainingXuns = 5;
      saved = JSON.stringify(inProgressSave);
      await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
      assert.match(app.innerHTML, /尚餘 5 \/ 6 旬/,
        'the UI restores a partially advanced native fightbar from the saved game');
      saved = beforeCombatStart;
      await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
      assert.match(app.innerHTML, /data-team="6"[^>]*checked/,
        'a later eligible route entry restores the unchanged native -1 selection');
      const cleanedSave = JSON.parse(saved);
      cleanedSave.disciples = cleanedSave.disciples.filter(({ id: personId }) => personId !== 5 && personId !== 6);
      delete cleanedSave.nativeFloats;
      if (cleanedSave.nativeSaveMaps) delete cleanedSave.nativeSaveMaps.floats;
      saved = JSON.stringify(cleanedSave);
      await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    }
    if (id === 'exploration') {
      assert.equal((app.innerHTML.match(/data-action="exploration-pick"/g) ?? []).length, 9,
        'the route includes eight ordinary targets and a selection-only tower preview entry');
      assert.match(app.innerHTML, /data-target="lock-tower">開啟鎖妖塔編組預覽/);
      for (const name of ['百森秘境', '幻狐秘境', '飛沙秘境', '海蜃秘境', '空隱秘境', '火獄秘境', '惑心秘境', '墮仙秘境']) {
        assert.match(app.innerHTML, new RegExp(name));
      }
      assert.match(app.innerHTML, /隊長境界門檻/);
      assert.match(app.innerHTML, /最低武力值/);
      assert.match(app.innerHTML, /完成門檻/);
      assert.match(app.innerHTML, /累積進度門檻與可能獎勵/);
      assert.match(app.innerHTML, /data-exploration-leader/);
      assert.match(app.innerHTML, /data-exploration-deputy="2"/);
      assert.match(app.innerHTML, /副手・可複選・槽位 0\/10/);
      assert.match(app.innerHTML, /隊伍總武力/);
      assert.match(app.innerHTML, /本機版的探索速度與獎勵為估算值/);
      assert.match(app.innerHTML, /副手最多 10 位/);
      assert.match(app.innerHTML, /鎖妖塔/);
      assert.match(app.innerHTML, /鎖妖塔目前只(?:提供|完成)隊伍編組預覽/);
      assert.match(app.innerHTML.match(/<nav class="top-nav"[\s\S]*?<\/nav>/)?.[0] ?? '', /data-tab="overview"[^>]*aria-current="page"/);
    }
  }
  const saveBeforeRealmPreview = saved;
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'exploration-pick', target: 'realm-7' } }) } });
  assert.match(app.innerHTML, /data-target="realm-7" aria-pressed="true"/);
  assert.match(app.innerHTML, /最低武力值[\s\S]*?5,000,000/);
  assert.notEqual(saved, saveBeforeRealmPreview, 'selecting an exploration target now persists the active destination');
  assert.equal(JSON.parse(saved).exploration.targetId, 'realm-7');
  await handlers.get('change')({ target: {
    matches: (selector) => selector === '[data-exploration-leader]',
    dataset: {}, value: '1',
  } });
  assert.equal(JSON.parse(saved).exploration.teamsByTarget['realm-7'].leaderId, 1, 'captain selection persists under the selected target');
  await handlers.get('change')({ target: {
    matches: (selector) => selector === '[data-exploration-deputy]',
    dataset: { explorationDeputy: '2' }, checked: true,
  } });
  assert.deepEqual(JSON.parse(saved).exploration.teamsByTarget['realm-7'].deputyIds, [2], 'deputies persist under the selected target');
  assert.match(app.innerHTML, /尚未達|探索停滯/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'exploration-pick', target: 'lock-tower' } }) } });
  assert.equal(JSON.parse(saved).exploration.targetId, 'lock-tower');
  assert.match(app.innerHTML, /鎖妖塔編組預覽/);
  assert.match(app.innerHTML, /探索資格/);
  assert.match(app.innerHTML, /推進時間不會增加進度或發放獎勵/);
  assert.ok(app.innerHTML.includes('此處只提供隊伍預覽，不會派遣或產生探索進度與獎勵。'));
  assert.doesNotMatch(app.innerHTML, /class="exploration-progress"/,
    'the selection-only tower page must not display ordinary target progress');
  assert.doesNotMatch(app.innerHTML, /隊伍總武力/,
    'the selection-only tower page must not imply ordinary force gates');
  await handlers.get('change')({ target: {
    matches: (selector) => selector === '[data-exploration-leader]',
    dataset: {}, value: '3',
  } });
  assert.equal(JSON.parse(saved).exploration.teamsByTarget['lock-tower'].leaderId, 3,
    'a roster record can be saved as a preview leader without asserting native eligibility');
  await handlers.get('change')({ target: {
    matches: (selector) => selector === '[data-exploration-deputy]',
    dataset: { explorationDeputy: '2' }, checked: true,
  } });
  assert.deepEqual(JSON.parse(saved).exploration.teamsByTarget['lock-tower'].deputyIds, [2]);
  assert.equal(Object.hasOwn(JSON.parse(saved).exploration.progressByTarget, 'lock-tower'), false);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'exploration-pick', target: 'realm-7' } }) } });
  assert.equal(JSON.parse(saved).exploration.targetId, 'realm-7',
    'switching back to an ordinary realm keeps its independent saved team');
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  assert.doesNotMatch(app.innerHTML, /dns\.fueffect|Unity 隨機序列|執行期變動/);
  assert.match(app.innerHTML, /data-native-work="2"/);
  assert.match(app.innerHTML, /秘境探索效率/);
  assert.match(app.innerHTML, /100%・估算/);
  assert.match(app.innerHTML, /data-action="heal-person" data-id="1"/);
  assert.match(app.innerHTML, /原生好友/);
  assert.match(app.innerHTML, /沈令儀/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'heal-person', id: '1' } }) } });
  assert.match(toast.textContent, /消耗 2 枚還春丹/);
  assert.match(app.innerHTML, /32<i> \/ 38<\/i>/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'library' } }) } });
  assert.match(app.innerHTML, /data-action="repair-gear" data-equipment="2"/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'repair-gear', equipment: '2' } }) } });
  assert.match(toast.textContent, /已修復/);
  assert.doesNotMatch(app.innerHTML, /data-action="repair-gear"/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });
  assert.match(app.innerHTML, /需藥田總管在任/);
  assert.match(app.innerHTML, /需丹閣閣主在任/);
  assert.match(app.innerHTML, /data-work-manager="herbs"/);
  for (const [jobId, nativeKey] of [['herbs', 'w3'], ['mining', 'w4'], ['alchemy', 'w5'], ['forge', 'w6']]) {
    assert.match(app.innerHTML, new RegExp(`${nativeKey} 工作計數`));
    assert.match(app.innerHTML, new RegExp(`data-action="adjust-workforce" data-job="${jobId}" data-delta="1"`));
  }
  assert.match(app.innerHTML, /尚未委任藥田總管/);
  assert.match(app.innerHTML, /山門防禦・原生 protdef／protcost/);
  assert.match(app.innerHTML, /目前防禦/);
  assert.equal((app.innerHTML.match(/data-native-fight-target="\d"/g) ?? []).length, 8,
    'the guard panel exposes all eight native fighttar switches');
  assert.match(app.innerHTML, /僅在年末（每 36 旬）進入遭遇抽樣/);
  assert.match(app.innerHTML, /Random\.value &lt; 1\/3600/);
  await handlers.get('change')({ target: {
    matches: (selector) => selector === '[data-native-fight-target]',
    dataset: { nativeFightTarget: '2' }, checked: true,
  } });
  assert.equal(JSON.parse(saved).nativeFightTargets[2], true,
    'changing a native target switch persists its flag');
  assert.match(toast.textContent, /fighttar2 已啟用/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'upgrade-guard' } }) } });
  assert.match(toast.textContent, /升至第 1 階/);
  assert.match(app.innerHTML, /0 <i>\/ 10<\/i>/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'repair-guard' } }) } });
  assert.match(toast.textContent, /消耗 10 枚靈石，恢復 10 點防禦/);
  assert.match(app.innerHTML, /10 <i>\/ 10<\/i>/);
  assert.match(app.innerHTML, /data-action="repair-guard" disabled/);
  assert.match(app.innerHTML, /匯入存檔時，w2 金錢／民眾流及 w3–w6 固定帳本流依原生旬順序更新；W2–W6 逐槽進度與目標帳本已接入 cwtime/);
  assert.match(app.innerHTML, /W5 完成會增加丹藥，W2 獎勵抽樣與 W6 法器隨機結果仍為估算/);
  assert.match(app.innerHTML, /尚無可用的工作帳本；開始營運後會在每旬結算時更新資源/);
  assert.match(app.innerHTML, /root\.retarspeed 槽位 0 候選：100%/);
  assert.match(app.innerHTML, /此為新局原型預覽，不參與原生旬結算/);
  assert.match(app.innerHTML, /此名冊按已解出的 lv 迴圈顯示 1 格/);
  assert.match(app.innerHTML, /改派清除舊槽，已確認路徑保留空位/);
  assert.match(app.innerHTML, /work3_grass=0\.02 × w3 寫入 grass0 與 grass0speed/);
  assert.match(app.innerHTML, /work4_rock=0\.02 × w4 寫入 rock0 與 rock0speed/);
  assert.match(app.innerHTML, /原型估產 \+0 靈草 \/ 旬・每人/,
    'fresh prototype saves retain explicitly estimated farm output until a work manager is appointed');
  const herbsSlotsBefore = JSON.parse(saved).workforceCounts.herbs;
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'adjust-workforce', job: 'herbs', delta: '1' } }) } });
  assert.equal(JSON.parse(saved).workforceCounts.herbs, herbsSlotsBefore + 1,
    'the w3 control persists the count separately from assigned personnel');
  assert.match(toast.textContent, new RegExp(`w3計數已調整為 ${herbsSlotsBefore + 1}`));
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'adjust-workforce', job: 'herbs', delta: '-1' } }) } });
  assert.equal(JSON.parse(saved).workforceCounts.herbs, herbsSlotsBefore, 'decrement restores the prior w3 count');

  const savedBeforeNativeLedgerPreview = saved;
  const nativeLedgerFixture = JSON.parse(saved);
  nativeLedgerFixture.nativeFloats = {
    grass0: 0.18, grass0speed: 0.125, grass5: 2.5, dan0: 1.5,
    rock0: 0.09, rock0speed: 0.25, money: 100, moneyspeed: 25,
    people: 60, peoplespeed: 3,
  };
  nativeLedgerFixture.nativeSaveMaps = { flags: {}, floats: { ...nativeLedgerFixture.nativeFloats }, ints: {
    w2: 5, waimen: 100, work2lv: 1, work21lv: 1,
    w3: 1, w4: 1, w5: 5, w6: 3, work3lv: 1, work4lv: 1, work5lv: 1, work6lv: 1,
    work2tar0: 1,
    work31lv: 2, work41lv: 1, work51lv: 0, work61lv: 3, work6tar2: 2,
    work3tar0: 5,
  } };
  nativeLedgerFixture.resources.herbs = 0.18;
  nativeLedgerFixture.resources.ore = 0.09;
  nativeLedgerFixture.resources.stones = 100;
  nativeLedgerFixture.resources.pillItems[0] = 1.5;
  nativeLedgerFixture.resources.pills = Object.values(nativeLedgerFixture.resources.pillItems).reduce((sum, amount) => sum + amount, 0);
  nativeLedgerFixture.workforceCounts.herbs = 1;
  nativeLedgerFixture.workforceCounts.mining = 1;
  nativeLedgerFixture.workforceCounts.alchemy = 5;
  nativeLedgerFixture.workforceCounts.forge = 3;
  saved = JSON.stringify(nativeLedgerFixture);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });
  assert.match(app.innerHTML, /外門餘額 85 · w3 上限 30/,
    'imported w3 controls expose the recovered native shared-pool and per-job limits');
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'adjust-workforce', job: 'herbs', delta: '1' } }) } });
  assert.equal(JSON.parse(saved).workforceCounts.herbs, 2);
  assert.equal(JSON.parse(saved).nativeSaveMaps.ints.w3, 2,
    'imported w3 controls write the changed value back into the native save map');
  assert.equal(JSON.parse(saved).nativeSaveMaps.ints.xianzhiwaimen, 85);
  assert.match(toast.textContent, /已同步原生帳本並套用外門名額與職務上限/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'adjust-workforce', job: 'herbs', delta: '-1' } }) } });
  assert.equal(JSON.parse(saved).nativeSaveMaps.ints.w3, 1,
    'imported w3 decrements also keep the local projection and native map aligned');
  const missingW2Fixture = structuredClone(nativeLedgerFixture);
  delete missingW2Fixture.nativeSaveMaps.ints.w2;
  saved = JSON.stringify(missingW2Fixture);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });
  assert.match(app.innerHTML, /原生帳本 w2=0・靈石 \+0、庇護民眾 \+0 \/ 旬/,
    'an imported mydicint with no explicit w2 key displays the native zero default');
  assert.match(app.innerHTML, /aria-label="w2 原生計數">0<\/output>/);
  assert.match(app.innerHTML, /data-action="adjust-native-w2-work-count" data-delta="1"[^>]*>＋/,
    'the missing-key count can be increased when the native capacity gates allow it');
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'adjust-native-w2-work-count', delta: '1' } }) } });
  assert.equal(JSON.parse(saved).nativeSaveMaps.ints.w2, 1,
    'increasing from the missing-key zero materializes w2=1 in the save');
  saved = JSON.stringify(nativeLedgerFixture);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });
  assert.match(app.innerHTML, /依本旬先結算 w3\/w4 後預覽：配置計數 5，可支付 5；輸入帳本 -0\.2（speed ledger -0\.2），輸出 \+0\.05。/);
  assert.match(app.innerHTML, /依本旬先結算 w3\/w4 後預覽：配置計數 3，可支付 2；輸入帳本 -0\.08（speed ledger -0\.12），輸出 \+0\.32。/);
  assert.match(app.innerHTML, /本旬按 5 人的工作配置，增加 0\.1 靈石並庇護 0\.1 人。/);
  assert.match(app.innerHTML, /原生帳本 w2=5・靈石 \+0\.1、庇護民眾 \+0\.1 \/ 旬/);
  assert.match(app.innerHTML, /原生 w2 工作計數/);
  assert.match(app.innerHTML, /work21lv 目標名冊槽 1 · 外門餘額 85 · w2 上限 30/);
  assert.match(app.innerHTML, /data-action="adjust-native-w2-work-count" data-delta="-1"/);
  assert.match(app.innerHTML, /data-action="adjust-native-w2-work-count" data-delta="1"[^>]*>＋/,
    'the plus control is enabled when both native capacity gates allow another w2 count');
  assert.match(app.innerHTML, /work21lv 目標名冊槽：1 \/ 9/);
  assert.match(app.innerHTML, /新增槽消耗 1,984 青玉（rock0）/);
  assert.match(app.innerHTML, /data-action="add-native-work-target-slot" data-work-type="2"/);
  assert.match(app.innerHTML, /原生 workunlock・八列/);
  assert.match(app.innerHTML, /data-native-building-key="work0build"/);
  assert.match(app.innerHTML, /data-native-building-key="work2build" data-native-target-page="work2"[\s\S]*?W2 目標名冊/,
    'rows 2–6 expose their verified same-index native work target page');
  assert.match(app.innerHTML, /data-native-building-key="work6build" data-native-target-page="work6"[\s\S]*?W6 目標名冊/);
  assert.match(app.innerHTML, /data-native-building-key="work0build" data-native-scene-block="0"[\s\S]*?block0 場景內容[\s\S]*?採藥人、掘礦人、屋舍、護山大陣、藏書閣閣主/,
    'row 0 shows only its same-index serialized scene labels');
  assert.match(app.innerHTML, /data-native-building-key="work1build" data-native-scene-block="1"[\s\S]*?資源卡片、買入、賣出/,
    'row 1 shows its indexed resource trading scene labels');
  assert.match(app.innerHTML, /data-native-building-key="work7build" data-native-scene-block="7"[\s\S]*?靈泉、神獸苑、冥思閣、洗孽池、鑑寶堂、地圖室、花肥坑、聚寶盆、異火窟、萬神鼎/,
    'row 7 shows its indexed sect-facility scene labels without claiming an unlock effect');
  assert.match(app.innerHTML, /data-action="unlock-native-work-building" data-work-index="2"[^>]* disabled aria-disabled="true"[^>]*>營建・1,000 青玉/,
    'showcrect10 disables an unbuilt row when its rock0 balance is below cost');
  assert.match(app.innerHTML, /mainloop0 呼叫 showcrect10 後，會按 workunlock 費用與資源餘額更新同一個 bt/);
  assert.match(app.innerHTML, /data-native-target-key="work2tar0" data-native-target-selection="1"[\s\S]*?幻狐秘境/,
    'the target label follows the saved work2tar0 selection value, not the roster-slot index');
  assert.match(app.innerHTML, /data-native-target-key="work2tar0" data-native-target-selection="1"[\s\S]*?native-target-slot__stepper[\s\S]*?data-delta="-1"[\s\S]*?幻狐秘境[\s\S]*?data-delta="1"/,
    'each W2 roster slot exposes native previous/next target controls');
  assert.match(app.innerHTML, /data-native-work-target-type="3"[\s\S]*?work31lv 目標名冊槽：2 \/ 9/);
  assert.match(app.innerHTML, /data-native-target-key="work3tar0" data-native-target-selection="5"[\s\S]*?狐哭竹[\s\S]*?g5/,
    'work3 resolves the saved value through the native g5 target-name key');
  assert.match(app.innerHTML, /data-native-target-key="work3tar0" data-native-target-selection="5"[\s\S]*?狐哭竹[\s\S]*?data-native-work-target="0" data-work-type="3" data-delta="1"/,
    'work3 exposes the saved g5 selection and its next-target control');
  assert.match(app.innerHTML, /data-action="unlock-native-work-material" data-work-type="3" data-target-index="5">解鎖（消耗 1）/,
    'an available native grass5 balance exposes the native target unlock action');
  assert.match(app.innerHTML, /grass5 未解鎖・餘額 2\.5 \/ 1/);
  assert.match(app.innerHTML, /data-native-target-key="work4tar0" data-native-target-selection="0"[\s\S]*?青玉[\s\S]*?r0/,
    'work4 resolves the native default value through the r0 target-name key');
  assert.match(app.innerHTML, /data-native-work-target-type="4"[\s\S]*?data-native-work-target="0" data-work-type="4"[\s\S]*?青玉[\s\S]*?data-delta="1"/,
    'work4 exposes native target stepping and displays its saved r0 name');
  assert.match(app.innerHTML, /data-native-target-key="work6tar2" data-native-target-selection="2"[\s\S]*?宙階[\s\S]*?mlevel2/,
    'work6 labels the saved target index with the matching localized mlevel name');
  const savedBeforeUnderfundedBuild = saved;
  await handlers.get('click')({ target: { closest: () => ({
    disabled: true,
    dataset: { action: 'unlock-native-work-building', workIndex: '2' },
  }) } });
  const underfundedBuildSave = JSON.parse(saved);
  assert.equal(underfundedBuildSave.nativeFloats.rock0, JSON.parse(savedBeforeUnderfundedBuild).nativeFloats.rock0);
  assert.equal(underfundedBuildSave.nativeSaveMaps.flags.work2build, undefined,
    'disabled row actions are ignored by the delegated click handler');
  saved = savedBeforeUnderfundedBuild;
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });
  const savedBeforeWorkBuilding = saved;
  const affordableWorkBuilding = JSON.parse(saved);
  affordableWorkBuilding.nativeFloats.rock0 = 1500;
  affordableWorkBuilding.nativeSaveMaps.floats.rock0 = 1500;
  affordableWorkBuilding.resources.ore = 1500;
  affordableWorkBuilding.nativeSaveMaps.ints.work21lv = 0;
  saved = JSON.stringify(affordableWorkBuilding);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });
  assert.doesNotMatch(app.innerHTML, /data-native-target-key="work2tar0"/,
    'a work2 building row with no native target roster does not show a target slot yet');
  assert.match(app.innerHTML, /data-action="unlock-native-work-building" data-work-index="2"[^>]*>營建・1,000 青玉/,
    'showcrect10 enables an unbuilt row when rock0 covers its full cost');
  await handlers.get('click')({ target: { closest: () => ({
    dataset: { action: 'unlock-native-work-building', workIndex: '2' },
  }) } });
  const builtWorkSave = JSON.parse(saved);
  assert.equal(builtWorkSave.nativeSaveMaps.flags.work2build, true,
    'the enabled funded row dispatches its row transaction');
  assert.equal(builtWorkSave.nativeFloats.rock0, 500);
  assert.equal(builtWorkSave.resources.ore, 500);
  assert.equal(builtWorkSave.nativeSaveMaps.ints.work21lv, 1);
  const mainPeakFixture = JSON.parse(saved);
  mainPeakFixture.nativeSaveMaps.ints.work0lv = 0;
  mainPeakFixture.nativeSaveMaps.floats.money = 100;
  mainPeakFixture.nativeFloats.money = 100;
  mainPeakFixture.resources.stones = 100;
  saved = JSON.stringify(mainPeakFixture);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });
  assert.match(app.innerHTML, /目前第 0 階・下一階費用 70 靈石・靈石餘額 100/);
  const mainPeakCopy = app.innerHTML.match(/<section class="panel native-main-peak-upgrade"[\s\S]*?<\/section>/)?.[0]?.replace(/<[^>]*>/g, '') ?? '';
  assert.doesNotMatch(mainPeakCopy, /root\.|work0lv|waimenmax 上限公式/);
  assert.match(app.innerHTML, /data-action="upgrade-native-main-peak">升級主峰・70 靈石/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'upgrade-native-main-peak' } }) } });
  const upgradedMainPeakSave = JSON.parse(saved);
  assert.equal(upgradedMainPeakSave.nativeSaveMaps.ints.work0lv, 1);
  assert.equal(upgradedMainPeakSave.nativeSaveMaps.floats.money, 30);
  assert.equal(upgradedMainPeakSave.nativeFloats.money, 30);
  assert.equal(upgradedMainPeakSave.resources.stones, 30);
  assert.match(app.innerHTML, /目前第 1 階・下一階費用 98 靈石・靈石餘額 30/);
  const upgradedMainPeakCopy = app.innerHTML.match(/<section class="panel native-main-peak-upgrade"[\s\S]*?<\/section>/)?.[0]?.replace(/<[^>]*>/g, '') ?? '';
  assert.doesNotMatch(upgradedMainPeakCopy, /root\.|work0lv|waimenmax 上限公式/);
  saved = savedBeforeWorkBuilding;
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });
  const w2RosterBefore = nativeLedgerFixture.disciples.map(({ id, nativeJob }) => [id, nativeJob]);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'adjust-native-w2-work-count', delta: '1' } }) } });
  const editedW2Save = JSON.parse(saved);
  assert.equal(editedW2Save.nativeSaveMaps.ints.w2, 6, 'the UI edits the imported w2 integer');
  assert.deepEqual(editedW2Save.disciples.map(({ id, nativeJob }) => [id, nativeJob]), w2RosterBefore,
    'the w2 control does not infer a person-to-count mapping');
  assert.match(toast.textContent, /原生 w2 工作計數已調整為 6；外門名額與 work2lv×30 上限已套用/);
  assert.match(app.innerHTML, /本旬按 6 人的工作配置/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'adjust-native-w2-work-count', delta: '-1' } }) } });
  assert.equal(JSON.parse(saved).nativeSaveMaps.ints.w2, 5, 'the UI decrement restores the imported count');
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'add-native-work-target-slot', workType: '2' } }) } });
  const expandedW2Save = JSON.parse(saved);
  assert.equal(expandedW2Save.nativeSaveMaps.ints.work21lv, 2);
  assert.equal(expandedW2Save.nativeFloats.rock0, 0.09 - 1984);
  assert.equal(expandedW2Save.resources.ore, 0.09 - 1984);
  assert.match(toast.textContent, /work21lv 目標名冊槽已增加至 2，扣除 1,984 青玉（rock0）/);
  assert.match(app.innerHTML, /data-native-target-key="work2tar1" data-native-target-selection="0"[\s\S]*?百森秘境/,
    'a new slot reads the native zero default rather than treating its roster index as a target ID');
  const adjustTarget = (workType, slotIndex, delta) => handlers.get('click')({ target: {
    closest: () => ({ dataset: {
      action: 'adjust-native-work-target',
      nativeWorkTarget: String(slotIndex),
      workType: String(workType),
      delta: String(delta),
    } }),
  } });
  for (let step = 0; step < 7; step += 1) await adjustTarget(2, 1, 1);
  assert.equal(JSON.parse(saved).nativeSaveMaps.ints.work2tar1, 7,
    'the W2 next-target callback reaches the native maximum of 7');
  await adjustTarget(2, 1, 1);
  assert.equal(JSON.parse(saved).nativeSaveMaps.ints.work2tar1, 7,
    'the W2 next-target callback clamps at its native maximum');
  assert.match(toast.textContent, /work2tar1 已設為墮仙秘境（原生選項 7\/7）/);
  const importedOutOfRangeW2Selection = JSON.parse(saved);
  importedOutOfRangeW2Selection.nativeSaveMaps.ints.work2tar1 = 8;
  saved = JSON.stringify(importedOutOfRangeW2Selection);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });
  assert.match(app.innerHTML, /data-native-target-key="work2tar1" data-native-target-selection="8"[\s\S]*?已存值 8[\s\S]*?超出 0–7/,
    'an imported out-of-range value remains visible with its native repair bound');
  await adjustTarget(2, 1, -1);
  assert.equal(JSON.parse(saved).nativeSaveMaps.ints.work2tar1, 7,
    'the W2 previous-target callback repairs an imported value of 8 to 7');
  assert.match(toast.textContent, /work2tar1 已設為墮仙秘境（原生選項 7\/7）/);
  assert.match(app.innerHTML, /伏魔峰外門弟子每旬帶回靈石並庇護民眾/);
  assert.match(app.innerHTML, /探索隊伍需在秘境頁另行指定/,
    'the imported ledger disclosure keeps exploration assignments separate from work counts');
  assert.match(app.innerHTML, /調整工作人數不會更換隊員/,
    'work-count changes do not imply a change to named exploration-team assignments');
  assert.match(app.innerHTML, /已確認的增減回呼本身不會替弟子派職。探索隊長與副手由獨立 W2 名冊職務欄位保存；其他間接關聯/,
    'the W2 work card does not imply that the aggregate count assigns named disciples');
  assert.match(app.innerHTML, /匯入浮點帳本時每旬套用此固定流/);

  const w2RoleEditorFixture = JSON.parse(saved);
  const [currentCaptain, nextCaptain] = w2RoleEditorFixture.disciples;
  Object.assign(w2RoleEditorFixture.nativeSaveMaps.ints, {
    work2tar1lv: 1,
    work2tar1boss: currentCaptain.id,
    work2tar1p0: -1,
    work3tar0boss: nextCaptain.id,
  });
  currentCaptain.nativeJob = 21;
  currentCaptain.job = 'guard';
  nextCaptain.nativeJob = 30;
  nextCaptain.job = 'herbs';
  saved = JSON.stringify(w2RoleEditorFixture);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });
  assert.match(app.innerHTML, /data-native-w2-role data-native-w2-role-slot="1" data-native-w2-role-kind="captain"/);
  assert.match(app.innerHTML, /data-native-w2-role data-native-w2-role-slot="1" data-native-w2-role-kind="deputy" data-native-w2-deputy-slot="0"/);
  assert.match(app.innerHTML, /名單按已確認的原生 _job ≥ 1 條件篩選/);
  await handlers.get('change')({ target: {
    matches: (selector) => selector === '[data-native-w2-role]',
    dataset: { nativeW2RoleSlot: '1', nativeW2RoleKind: 'captain' },
    value: String(nextCaptain.id),
  } });
  const assignedW2Captain = JSON.parse(saved);
  assert.equal(assignedW2Captain.nativeSaveMaps.ints.work2tar1boss, nextCaptain.id);
  assert.equal(assignedW2Captain.nativeSaveMaps.ints.work3tar0boss, -1);
  assert.equal(assignedW2Captain.disciples[0].nativeJob, 0,
    'the previous mapped W2 captain is cleared when the role is reassigned');
  assert.equal(assignedW2Captain.disciples[1].nativeJob, 21);
  assert.match(toast.textContent, /已派任至 work2tar1boss/);

  await handlers.get('click')({ target: { closest: () => ({ dataset: {
    action: 'add-native-w2-deputy-slot', slotIndex: '1',
  } }) } });
  const expandedW2Deputies = JSON.parse(saved);
  assert.equal(expandedW2Deputies.nativeSaveMaps.ints.work2tar1p1, -1);
  assert.equal(expandedW2Deputies.nativeSaveMaps.ints.work2tar1lv, 2);
  assert.match(app.innerHTML, /副手 p1/);
  assert.match(toast.textContent, /work2tar1p1 已建立並設為 -1/);

  await handlers.get('change')({ target: {
    matches: (selector) => selector === '[data-native-w2-role]',
    dataset: { nativeW2RoleSlot: '1', nativeW2RoleKind: 'captain' },
    value: '',
  } });
  const clearedW2Captain = JSON.parse(saved);
  assert.equal(clearedW2Captain.nativeSaveMaps.ints.work2tar1boss, -1);
  assert.equal(clearedW2Captain.disciples[1].nativeJob, 0);
  assert.equal(clearedW2Captain.nativeSaveMaps.ints.work2tar1lv, 2,
    'clearing a captain keeps the independently tracked deputy slots');

  await handlers.get('click')({ target: { closest: () => ({ dataset: {
    action: 'unlock-native-work-material', workType: '3', targetIndex: '5',
  } }) } });
  const unlockedMaterialSave = JSON.parse(saved);
  assert.equal(unlockedMaterialSave.nativeSaveMaps.flags.grass5, true);
  assert.equal(unlockedMaterialSave.nativeSaveMaps.floats.grass5, 1.5);
  assert.equal(unlockedMaterialSave.nativeFloats.grass5, 1.5);
  assert.match(toast.textContent, /原生 grass5 已解鎖，扣除 1 單位/);
  assert.match(app.innerHTML, /grass5 已解鎖/);

  const allTargetSlotsSave = JSON.parse(saved);
  allTargetSlotsSave.nativeSaveMaps.ints.work21lv = 9;
  allTargetSlotsSave.nativeSaveMaps.ints.work2tar0lv = 3;
  allTargetSlotsSave.disciples[0].nativeJob = 20;
  allTargetSlotsSave.disciples[1].nativeJob = 200;
  allTargetSlotsSave.disciples[2].nativeJob = 202;
  for (let index = 0; index < 9; index += 1) allTargetSlotsSave.nativeSaveMaps.ints[`work2tar${index}`] = index;
  saved = JSON.stringify(allTargetSlotsSave);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  for (const [index, name] of ['百森秘境', '幻狐秘境', '飛沙秘境', '海蜃秘境', '空隱秘境', '火獄秘境', '惑心秘境', '墮仙秘境', '鎖妖塔'].entries()) {
    assert.match(app.innerHTML, new RegExp(`data-native-target-key="work2tar${index}"[\\s\\S]*?${name}`),
      `work21lv slot ${index} should use its recovered localized work2tar key`);
  }
  assert.ok(app.innerHTML.includes(`原生 _job 對應：隊長 ${allTargetSlotsSave.disciples[0].name}`));
  assert.ok(app.innerHTML.includes(`p1 沒有對應的 _job 碼`), 'the imported slot view preserves an empty p slot');
  assert.ok(app.innerHTML.includes('此處按工作名冊槽位解碼，與所選秘境值分開。'));

  const roleCapSave = JSON.parse(saved);
  roleCapSave.nativeSaveMaps.ints = { w2: 30, waimen: 100, work2lv: 1, work21lv: 4 };
  saved = JSON.stringify(roleCapSave);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  assert.match(app.innerHTML, /work21lv 目標名冊槽 4 · 外門餘額 70 · w2 上限 30/);
  assert.match(app.innerHTML, /data-action="adjust-native-w2-work-count" data-delta="1"[^>]*disabled/,
    'the UI disables plus at work2lv × 30 even when outer slots remain');

  const outerPoolCapSave = JSON.parse(saved);
  outerPoolCapSave.nativeSaveMaps.ints = { w2: 5, waimen: 6, work2lv: 1, work21lv: 2, w3: 1 };
  saved = JSON.stringify(outerPoolCapSave);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  assert.match(app.innerHTML, /work21lv 目標名冊槽 2 · 外門餘額 0 · w2 上限 30/);
  assert.match(app.innerHTML, /data-action="adjust-native-w2-work-count" data-delta="1"[^>]*disabled/,
    'the UI disables plus when another category consumes the last outer slot');

  const genericSlotsSave = JSON.parse(saved);
  genericSlotsSave.nativeSaveMaps.ints = {
    w2: 5, waimen: 100, work2lv: 1, work21lv: 1,
    work31lv: 2, work3tar0: 20, work41lv: 1, work51lv: 0, work61lv: 3,
  };
  genericSlotsSave.nativeFloats.rock0 = 10000;
  genericSlotsSave.resources.ore = 10000;
  saved = JSON.stringify(genericSlotsSave);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  for (const [workType, count] of [[3, 2], [4, 1], [5, 0], [6, 3]]) {
    assert.match(app.innerHTML, new RegExp(`data-native-work-target-type="${workType}"[\\s\\S]*?work${workType}1lv 目標名冊槽：${count} \/ 9`));
    assert.match(app.innerHTML, new RegExp(`data-action="add-native-work-target-slot" data-work-type="${workType}"`));
  }
  assert.match(app.innerHTML, /data-native-target-key="work3tar0" data-native-target-selection="20"[\s\S]*?已存值 20[\s\S]*?超出 0–7/,
    'an out-of-range imported target value remains visible rather than being rewritten or presented as valid');
  const jobsBeforeGenericExpansion = genericSlotsSave.disciples.map(({ id, nativeJob }) => [id, nativeJob]);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'add-native-work-target-slot', workType: '3' } }) } });
  const expandedW3Targets = JSON.parse(saved);
  assert.equal(expandedW3Targets.nativeSaveMaps.ints.work31lv, 3);
  assert.equal(expandedW3Targets.nativeSaveMaps.ints.work41lv, 1);
  assert.equal(expandedW3Targets.nativeFloats.rock0, 10000 - 3968);
  assert.equal(expandedW3Targets.resources.ore, 10000 - 3968);
  assert.deepEqual(expandedW3Targets.disciples.map(({ id, nativeJob }) => [id, nativeJob]), jobsBeforeGenericExpansion);
  assert.match(toast.textContent, /work31lv 目標名冊槽已增加至 3，扣除 3,968 青玉（rock0）/);
      assert.match(app.innerHTML, /data-native-target-key="work3tar2" data-native-target-selection="0"[\s\S]*?月下草[\s\S]*?work3tar2・g0/);
  await adjustTarget(3, 0, 1);
  assert.equal(JSON.parse(saved).nativeSaveMaps.ints.work3tar0, 7,
    'the category-3 next-target callback clamps an imported high value to the native maximum');
  assert.match(app.innerHTML, /data-native-target-key="work3tar0" data-native-target-selection="7"[\s\S]*?七寶靈枝/);
  assert.match(toast.textContent, /work3tar0 已設為七寶靈枝（原生選項 7\/7）/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'add-native-work-target-slot', workType: '5' } }) } });
  assert.equal(JSON.parse(saved).nativeSaveMaps.ints.work51lv, 1,
    'the category-5 control adds its own first target slot');
  assert.match(app.innerHTML, /data-native-work-target-type="5"[\s\S]*?data-native-work-target="0" data-work-type="5"[\s\S]*?還春丹[\s\S]*?data-delta="1"/,
    'the alchemy target stepper displays the saved dan0 value');
  for (let step = 0; step < 9; step += 1) await adjustTarget(5, 0, 1);
  assert.equal(JSON.parse(saved).nativeSaveMaps.ints.work5tar0, 9);
  assert.match(toast.textContent, /work5tar0 已設為通天丹（原生選項 9\/10）/);

  const perSlotWorkshopSave = JSON.parse(saved);
  perSlotWorkshopSave.nativeSaveMaps.ints.work51lv = 2;
  perSlotWorkshopSave.nativeSaveMaps.ints.work5tar0 = 1;
  perSlotWorkshopSave.nativeSaveMaps.ints.work5tar1 = 0;
  perSlotWorkshopSave.nativeSaveMaps.ints.work61lv = 1;
  perSlotWorkshopSave.nativeSaveMaps.ints.work6tar0 = 0;
  perSlotWorkshopSave.nativeFloats.work5tar0speed = 0.25;
  perSlotWorkshopSave.nativeFloats.work5tar0time1 = 2;
  perSlotWorkshopSave.nativeFloats.work5tar1speed = 0.5;
  perSlotWorkshopSave.nativeFloats.work5tar1time0 = 1;
  perSlotWorkshopSave.nativeFloats.work6tar0speed = 0.75;
  perSlotWorkshopSave.nativeFloats.work6tar0time0 = 3;
  perSlotWorkshopSave.nativeWorkRosterCounts.alchemy['1'] = 0;
  const nativePickerRoleCode = [2, 3, 4, 5, 6].find((code) =>
    !perSlotWorkshopSave.disciples.some((person) => person.nativeJob === code)
      && (perSlotWorkshopSave.nativeSaveMaps.ints[`work${code}boss`] === undefined
        || perSlotWorkshopSave.nativeSaveMaps.ints[`work${code}boss`] === -1));
  assert.ok(nativePickerRoleCode, 'the fixture has a vacant native peak-master role for the chooser candidate');
  const nativePickerCandidate = perSlotWorkshopSave.disciples.find((person) =>
    Number.isSafeInteger(person.nativeJob) && person.nativeJob >= 10
      && decodeNativeWorkRoleCode(person.nativeJob)?.key);
  assert.ok(nativePickerCandidate, 'the fixture has an assigned work-role disciple to use as a cross-role candidate');
  const previousNativeRoleKey = decodeNativeWorkRoleCode(nativePickerCandidate.nativeJob)?.key;
  if (previousNativeRoleKey) perSlotWorkshopSave.nativeSaveMaps.ints[previousNativeRoleKey] = -1;
  nativePickerCandidate.nativeJob = nativePickerRoleCode;
  nativePickerCandidate.job = 'peak-master';
  perSlotWorkshopSave.nativeSaveMaps.ints[`work${nativePickerRoleCode}boss`] = nativePickerCandidate.id;
  saved = JSON.stringify(perSlotWorkshopSave);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  assert.match(app.innerHTML, /data-work-manager="alchemy" data-work-target="0"/,
    'an imported workshop manager selector is keyed by roster slot zero');
  assert.match(app.innerHTML, /data-work-manager="alchemy" data-work-target="1"/,
    'each imported alchemy slot has an independent manager selector');
  assert.match(app.innerHTML, /原生進度 2 \/ 10/,
    'the slot panel reads progress from work5tar{slot}time{selectedTarget}');
  assert.match(app.innerHTML, /speed 0\.25 \/ 旬/,
    'the slot panel reads the saved float speed written by flashworknum');
  for (const [jobId, targetId, ledgerPrefix] of [
    ['alchemy', 1, 'dan'],
    ['alchemy', 0, 'dan'],
    ['forge', 0, 'rock'],
  ]) {
    const model = getProductionXunCosts(jobId, targetId);
    const debit = model.costs.map(({ resourceId, amount }) => {
      const key = `${ledgerPrefix}${resourceId}`;
      const formatted = new Intl.NumberFormat('zh-TW', { maximumFractionDigits: 6 }).format(Number(amount) || 0);
      return `${key} −${formatted}；${key}speed −${formatted}`;
    }).join('、');
    assert.ok(app.innerHTML.includes(`cwtime 每旬配方帳本扣款：${debit}`),
      `${jobId} target ${targetId} should disclose the native balance and speed ledger debit`);
  }
  assert.match(app.innerHTML, /option value="alchemy\|1"/,
    'the personnel selector addresses the work roster slot independently of the selected pill target');
  const importedManagerPicker = app.innerHTML.match(/<select[^>]*data-work-manager="alchemy" data-work-target="0"[\s\S]*?<\/select>/)?.[0] ?? '';
  assert.match(importedManagerPicker, new RegExp(`<option value="${nativePickerCandidate.id}"[^>]*>${nativePickerCandidate.name}</option>`),
    'an imported target boss picker includes an eligible candidate whose current role is another native job');
  const importedW3ManagerPicker = app.innerHTML.match(/<select[^>]*data-work-manager="herbs"[\s\S]*?<\/select>/)?.[0] ?? '';
  assert.match(importedW3ManagerPicker, new RegExp(`<option value="${nativePickerCandidate.id}"[^>]*>${nativePickerCandidate.name}</option>`),
    'the imported W3 manager picker uses the same native positive-job candidate rule as the shared native chooser');
  await handlers.get('change')({ target: {
    matches: (selector) => selector === '[data-job-person]',
    dataset: { jobPerson: '1' },
    value: 'alchemy|1',
  } });
  const assignedToSlotOne = JSON.parse(saved);
  assert.equal(assignedToSlotOne.disciples.find(({ id }) => id === 1).nativeJob, 510);
  assert.equal(assignedToSlotOne.nativeSaveMaps.ints.work5tar1lv, 1,
    'assigning an assistant updates the persisted p-slot bound for the selected roster slot');
  assert.doesNotMatch(app.innerHTML, /原型估算單一工作名額旬耗材/,
    'an imported native cwtime save does not present prototype fallback costs as its native xun charge');

  saved = savedBeforeNativeLedgerPreview;
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

  for (const jobId of ['alchemy', 'forge']) {
    const model = getProductionXunCosts(jobId, 0);
    const costs = model.costs.map(({ resourceId, amount }) => `${new Intl.NumberFormat('zh-TW', { maximumFractionDigits: 6 }).format(amount)} ${resourceId === 0 ? '靈石' : `資源 #${resourceId}`}`).join('、');
    assert.ok(app.innerHTML.includes(`原生配方旬耗材基準（cwtime／每份計數）：${costs}；原生門檻`), `${jobId} native recipe cost should be visible`);
    assert.ok(app.innerHTML.includes(`cw${jobId === 'alchemy' ? 5 : 6}speed 固定倍率：`), `${jobId} fixed rate should be visible`);
    assert.ok(app.innerHTML.includes(`原生門檻 worktime[${model.workType}][0]=${model.worktime}（單位未解）`), `${jobId} native target threshold should be visible`);
    assert.ok(app.innerHTML.includes(`進度鍵 work${model.workType}tar{槽位}speed → work${model.workType}tar{槽位}time{原生目標值}；本頁百分比與旬速為估值`), `${jobId} native progress keys and estimate boundary should be visible`);
  }
  assert.match(app.innerHTML, /work5_grass 0\.04 靈草支出、work5_drug 0\.01 還春丹 ledger 入帳/);
  assert.match(app.innerHTML, /成本預覽以 rereward\(ID\) 顯示名稱，ID 0 顯示「靈石」；W5 cwtime 則以 dan\{成本ID\} 作輸入鍵，完成時寫 dan\{目標ID\}。繁中語系的 dan0 名稱是「還春丹」/);
  assert.match(app.innerHTML, /work6_rock 0\.04 靈材支出、work6_money 0\.16 靈石 ledger 入帳/);
  assert.match(app.innerHTML, /固定流公式已還原，但新局沒有原生浮點帳本可結算/);
  const disabledTargetIds = (jobId) => {
    const select = app.innerHTML.match(new RegExp(`<select[^>]*data-production-target="${jobId}"[^>]*>[\\s\\S]*?<\\/select>`))?.[0] ?? '';
    return [...select.matchAll(/<option value="(\d+)"[^>]*disabled/g)].map((match) => Number(match[1]));
  };
  assert.deepEqual(disabledTargetIds('alchemy'), [3, 4, 5, 6, 7, 8, 9, 10]);
  assert.deepEqual(disabledTargetIds('forge'), [1, 2, 3, 4, 5, 6, 7], 'forge targets stay locked until a forge head is appointed');
  assert.match(app.innerHTML, /本卡顯示原型估值/);
  assert.equal((app.innerHTML.match(/class="pill-recipe"/g) ?? []).length, 11);
  for (const pillName of ['還春丹', '築基丹', '通天丹', '洗髓丹']) assert.match(app.innerHTML, new RegExp(pillName));
  assert.match(app.innerHTML, /data-action="craft-pill" data-pill="10"/);
  assert.equal((app.innerHTML.match(/class="pill-recipe equipment-recipe"/g) ?? []).length, 8);
  assert.match(app.innerHTML, /原生 equipcost／equipunlock/);
  assert.match(app.innerHTML, /打造隨機法器/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'craft-pill', pill: '1' } }) } });
  assert.match(app.innerHTML, /庫存 3 枚/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'craft-gear', level: '1' } }) } });
  const craftedEquipment = JSON.parse(saved).equipment.at(-1);
  assert.equal(craftedEquipment.tier, '洪階');
  assert.ok(EQUIPMENT_CATEGORIES.some(({ name, subtypes }) =>
    name === craftedEquipment.kind && subtypes.includes(craftedEquipment.subtype)));
  assert.equal(toast.textContent, `${craftedEquipment.name}（${craftedEquipment.kind}）已存入庫房。`);
  assert.match(craftedEquipment.name, new RegExp(`^${craftedEquipment.tier}${craftedEquipment.subtype}·[\\p{Script=Han}]{2}$`, 'u'));
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'settings' } }) } });
  assert.match(app.innerHTML, /data-action="game-speed" data-speed="0"/);
  assert.match(app.innerHTML, /data-action="game-speed" data-speed="3"/);
  assert.doesNotMatch(app.innerHTML, /startgame9|root\.dayevent|helpconfig6/);
  assert.match(app.innerHTML, /語言切換尚未映射/);
  assert.match(app.innerHTML, /音樂[\s\S]*?尚未映射/);
  assert.match(app.innerHTML, /音效[\s\S]*?尚未映射/);
  assert.match(app.innerHTML, /方向切換尚未映射/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'game-speed', speed: '0' } }) } });
  assert.equal(JSON.parse(saved).gameSpeedIndex, 0, 'the selected native speed is persisted with the save');
  assert.match(app.innerHTML, /data-action="game-speed" data-speed="0" aria-pressed="true"/);
  const xunBeforeQueuedTick = JSON.parse(saved).seasonCount;
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'next-season' } }) } });
  assert.match(app.innerHTML, /取消推演/);
  assert.equal(JSON.parse(saved).seasonCount, xunBeforeQueuedTick, 'a queued xun does not run before the selected wait');
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'next-season' } }) } });
  assert.doesNotMatch(app.innerHTML, /取消推演/);
  assert.equal(JSON.parse(saved).seasonCount, xunBeforeQueuedTick, 'the pending one-xun request can be cancelled');
  assert.match(app.innerHTML, /data-action="save">手動存檔<\/button>/);
  assert.match(app.innerHTML, /data-action="reload">讀取/);
  assert.match(app.innerHTML, /data-action="export">匯出/);
  assert.match(app.innerHTML, /data-action="import">選擇檔案/);
  assert.match(app.innerHTML, /id="import-save"/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'battle' } }) } });
  assert.match(app.innerHTML.match(/<nav class="top-nav"[\s\S]*?<\/nav>/)?.[0] ?? '', /data-tab="overview"[^>]*aria-current="page"/);
  assert.match(app.innerHTML, /data-action="battle-roster-open"/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'battle-roster-open' } }) } });
  assert.match(app.innerHTML, /data-fightteam-modal[\s\S]*?data-action="heal-all"/);
  assert.match(app.innerHTML, /data-action="battle-heal-person"[^>]*>治療<\/button>/,
    'native fight roster rows expose the individual heal action');
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'battle-roster-close' } }) } });
  const savedBeforeModalHealing = saved;
  const healingState = JSON.parse(saved);
  const healingCandidate = structuredClone(healingState.disciples[0]);
  const healingCandidateId = Math.max(...healingState.disciples.map(({ id }) => id)) + 100;
  Object.assign(healingCandidate, {
    id: healingCandidateId,
    name: '編隊治療測試',
    job: 'guard',
    nativeJob: -1,
    age: 18,
    attack: 0,
    maxAttack: 12,
    nativeMaxAttackExact: true,
    injury: 1,
    alive: true,
    leave: false,
    guest: false,
    isPet: false,
    onevent: false,
    fly: false,
  });
  healingState.disciples.push(healingCandidate);
  const healingCandidateTwo = structuredClone(healingCandidate);
  Object.assign(healingCandidateTwo, { id: healingCandidateId + 1, name: '編隊治療測試二' });
  healingState.disciples.push(healingCandidateTwo);
  healingState.resources.pillItems[0] = 100;
  healingState.resources.pills = Object.values(healingState.resources.pillItems).reduce((sum, count) => sum + count, 0);
  saved = JSON.stringify(healingState);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'battle' } }) } });
  assert.match(app.innerHTML, /data-action="heal-all">治癒全隊/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'heal-all' } }) } });
  const healedFromCombatPage = JSON.parse(saved);
  assert.equal(healedFromCombatPage.disciples.find(({ id }) => id === healingCandidateId).attack, 12,
    'the native combat-page heal action restores the first assigned member');
  assert.equal(healedFromCombatPage.disciples.find(({ id }) => id === healingCandidateId + 1).attack, 12,
    'the native combat-page heal action treats every selected member');
  assert.ok(healedFromCombatPage.resources.pillItems[0] < healingState.resources.pillItems[0],
    'the native combat-page heal action consumes restorative pills');
  saved = JSON.stringify(healingState);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'battle' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'battle-roster-open' } }) } });
  assert.match(app.innerHTML, new RegExp(`data-team="${healingCandidateId}"[^>]*checked`));
  const individualHealButton = app.innerHTML.match(new RegExp(`<button[^>]*data-action="battle-heal-person" data-id="${healingCandidateId}"[^>]*>`))?.[0] ?? '';
  assert.ok(individualHealButton && !individualHealButton.includes('disabled'),
    'an injured member with restorative-pill stock has an enabled row heal action');
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'battle-heal-person', id: String(healingCandidateId) } }) } });
  const individuallyHealedState = JSON.parse(saved);
  assert.equal(individuallyHealedState.disciples.find(({ id }) => id === healingCandidateId).attack, 12,
    'the native row action restores that person to maximum attack');
  assert.ok(individuallyHealedState.resources.pillItems[0] < 100,
    'the individual row action consumes restorative-pill stock');
  const healedRowButton = app.innerHTML.match(new RegExp(`<button[^>]*data-action="battle-heal-person" data-id="${healingCandidateId}"[^>]*>`))?.[0] ?? '';
  assert.ok(healedRowButton.includes('disabled'), 'the row heal button disables once the person is fully healed');
  assert.match(app.innerHTML, /data-fightteam-modal/, 'individual healing keeps the roster modal open');
  const healAllButton = app.innerHTML.match(/<footer class="fightteam-footer"[\s\S]*?<button[^>]*data-action="heal-all"[^>]*>/)?.[0] ?? '';
  assert.ok(healAllButton && !healAllButton.includes('disabled'), 'an injured selected member and stocked pills enable roster-modal team healing');
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'heal-all' } }) } });
  const healedUiState = JSON.parse(saved);
  assert.equal(healedUiState.disciples.find(({ id }) => id === healingCandidateId).attack, 12,
    'the modal heal action restores the selected member to its saved maximum');
  assert.equal(healedUiState.disciples.find(({ id }) => id === healingCandidateId + 1).attack, 12,
    'team healing treats the other selected injured member');
  assert.ok(healedUiState.resources.pillItems[0] < individuallyHealedState.resources.pillItems[0],
    'team healing consumes additional treatment inventory');
  assert.match(toast.textContent, /已治療 1 名弟子/);
  assert.match(app.innerHTML, /data-fightteam-modal/, 'healing keeps the roster modal open for confirmation');
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'battle-roster-close' } }) } });
  saved = savedBeforeModalHealing;
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'battle' } }) } });
  assert.match(app.innerHTML, /data-action="auto-team"/);
  assert.match(app.innerHTML, /aria-label="預期勝率"/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'auto-team' } }) } });
  assert.match(toast.textContent, /目前沒有符合自動編隊條件的弟子/,
    'native auto-formation skips the only otherwise-qualified positive-job sect master');
  assert.equal(JSON.parse(saved).disciples.find(({ id }) => id === 1).nativeJob, 1);
  const savedBeforeAutoSuccess = saved;
  const stateWithAutoCandidate = JSON.parse(saved);
  const autoCandidate = structuredClone(stateWithAutoCandidate.disciples[0]);
  Object.assign(autoCandidate, {
    id: 5,
    name: '自動編隊候補',
    job: 'cultivate',
    nativeJob: 0,
    age: 18,
    attack: 100,
    maxAttack: 100,
    injury: 0,
    alive: true,
    leave: false,
    guest: false,
    isPet: false,
    onevent: false,
    fly: false,
    friends: [],
    refriends: [],
    enemies: [],
    childrenIds: [],
    apprenticeIds: [],
    nativeBookIds: [],
    nativeHistoryEvents: [],
  });
  stateWithAutoCandidate.disciples.push(autoCandidate);
  saved = JSON.stringify(stateWithAutoCandidate);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'auto-team' } }) } });
  assert.match(toast.textContent, /依自動編隊條件選出 1 名弟子/);
  const persistedAutoCandidate = JSON.parse(saved).disciples.find(({ id }) => id === 5);
  assert.equal(persistedAutoCandidate.job, 'guard');
  assert.equal(persistedAutoCandidate.nativeJob, -1);
  const stateWithSaveFailureCandidate = JSON.parse(saved);
  const saveFailureCandidate = structuredClone(autoCandidate);
  Object.assign(saveFailureCandidate, { id: 6, name: '存檔失敗候補', job: 'cultivate', nativeJob: 0 });
  stateWithSaveFailureCandidate.disciples.push(saveFailureCandidate);
  saved = JSON.stringify(stateWithSaveFailureCandidate);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  const originalSetItem = globalThis.localStorage.setItem;
  globalThis.localStorage.setItem = (key, value) => {
    if (key === SAVE_KEY) throw new Error('test storage failure');
    originalSetItem(key, value);
  };
  try {
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'auto-team' } }) } });
  } finally {
    globalThis.localStorage.setItem = originalSetItem;
  }
  assert.match(toast.textContent, /依自動編隊條件選出 2 名弟子。\（本機存檔失敗\）/);
  assert.equal(JSON.parse(saved).disciples.find(({ id }) => id === 6).nativeJob, 0,
    'a failed local save must not be reported as persisted');
  saved = savedBeforeAutoSuccess;
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  assert.equal(documentHandlers.has('change'), true);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });
  await handlers.get('change')({ target: {
    matches: (selector) => selector === '[data-work-manager]',
    dataset: { workManager: 'herbs' },
    value: '2',
  } });
  assert.match(app.innerHTML, /主管：沈令儀/);
  assert.match(app.innerHTML, /原生職稱：神藥峰藥田總管（職務碼 30，角色名冊槽 0）/);
  assert.match(app.innerHTML, /原生職稱：掌門/);
  assert.match(app.innerHTML, /任命各峰峰主/);
  assert.match(app.innerHTML, /data-peak-master="2"/);
  assert.match(app.innerHTML, /data-peak-master="6"/);
  await handlers.get('change')({ target: {
    matches: (selector) => selector === '[data-peak-master]',
    dataset: { peakMaster: '3' },
    value: '2',
  } });
  assert.match(app.innerHTML, /峰主：沈令儀・原生職務碼 3/);
  assert.match(app.innerHTML, /峰主・神藥峰峰主/);
  assert.match(app.innerHTML, /尚未委任藥田總管/);
  await handlers.get('change')({ target: {
    matches: (selector) => selector === '[data-production-target]',
    dataset: { productionTarget: 'alchemy' },
    value: '2',
  } });
  assert.match(toast.textContent, /切換至結金散，未完成進度已保留/);
  assert.match(app.innerHTML, /data-production-target="alchemy"/);
  assert.match(app.innerHTML, /<option value="10"[^>]*disabled/);
  assert.match(app.innerHTML, /結金散・原型進度 0%/);
  await handlers.get('change')({ target: {
    matches: (selector) => selector === '[data-job-person]',
    dataset: { jobPerson: '2' },
    value: 'alchemy|0',
  } });
  assert.match(app.innerHTML, /data-work-manager="alchemy" data-work-target="0"/);
  assert.match(app.innerHTML, /此名冊按已解出的 lv 迴圈顯示 1 格（p0）/,
    'the prototype workshop role preview shows its slot-zero member assignment');
  assert.equal(JSON.parse(saved).nativeWorkRosterCounts.alchemy['0'], 1,
    'the role roster lv is persisted independently of the selected product target');
  assert.equal(JSON.parse(saved).disciples.find((person) => person.id === 2).nativeJob, 500);
  await handlers.get('change')({ target: {
    matches: (selector) => selector === '[data-work-manager]',
    dataset: { workManager: 'alchemy', workTarget: '0' },
    value: '2',
  } });
  assert.match(app.innerHTML, /原生職稱：丹鼎峰丹閣閣主（職務碼 50，角色名冊槽 0）/);
  await handlers.get('change')({ target: {
    matches: (selector) => selector === '[data-job-person]',
    dataset: { jobPerson: '2' },
    value: 'cultivate',
  } });
  assert.match(app.innerHTML, /未委任藥田總管/);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: '2' } }) } });
  assert.match(app.innerHTML, /data-action="expel-person" data-id="2" hidden/,
    'the source detail refresh installs the callback and then deactivates this control');
  assert.equal((app.innerHTML.match(/data-equip-slot=/g) ?? []).length, 5,
    'the detail panel exposes the five recovered native equipment categories');
  await handlers.get('change')({ target: {
    matches: (selector) => selector === '[data-equip-person]',
    dataset: { equipPerson: '2', equipSlot: '3' },
    value: '1',
  } });
  const savedBeforeExileCountdownCheck = saved;
  const exileCountdownState = JSON.parse(saved);
  exileCountdownState.nativeAutoSelectMode = NATIVE_AUTOSELECT_MODE.countdown;
  saved = JSON.stringify(exileCountdownState);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: '2' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'expel-person', id: '2' } }) } });
  assert.match(app.innerHTML, /data-native-exile-confirmation/);
  assert.match(app.innerHTML, /確定要將此人逐出師門嗎？/);
  assert.match(app.innerHTML, /data-action="native-exile-confirm"/);
  assert.match(app.innerHTML, /data-action="native-exile-cancel"/);
  const exileModalStart = app.innerHTML.indexOf('<div class="native-choice-modal native-exile-confirm-modal"');
  const exileModalSectionEnd = app.innerHTML.indexOf('</section>', exileModalStart);
  assert.ok(exileModalStart >= 0 && exileModalSectionEnd > exileModalStart,
    'the exile prompt should render its own confirmation modal');
  const exileConfirmationMarkup = app.innerHTML.slice(exileModalStart, exileModalSectionEnd);
  assert.doesNotMatch(exileConfirmationMarkup, /native-choice-countdown|倒數|秒後拒絕/,
    'the exile path uses root.showask and does not start root.autoselect even when the setting is countdown');
  assert.equal(JSON.parse(saved).disciples.find((person) => person.id === 2).leave, false,
    'opening the native confirmation does not change the save');
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-exile-cancel' } }) } });
  assert.doesNotMatch(app.innerHTML, /data-native-exile-confirmation/);
  assert.equal(JSON.parse(saved).disciples.find((person) => person.id === 2).leave, false,
    'the native No choice closes the prompt without changing the save');
  saved = savedBeforeExileCountdownCheck;
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: '2' } }) } });

  const exileRolls = [0.9, 0.2, 0.72, 0.5];
  const restoreNativeRandom = withNativeRandom(exileRolls);
  try {
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'expel-person', id: '2' } }) } });
    assert.equal(JSON.parse(saved).disciples.find((person) => person.id === 2).leave, false,
      'the person remains in the sect until the Yes choice');
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-exile-confirm' } }) } });
  } finally {
    restoreNativeRandom();
  }
  const expelled = JSON.parse(saved).disciples.find((person) => person.id === 2);
  assert.equal(expelled.leave, true);
  assert.equal(expelled.guest, true);
  assert.equal(expelled.eventNum, 63);
  assert.equal(expelled.eventTime, 3780);
  assert.deepEqual(expelled.equipmentIds, [null, null, null, 1, null],
    'the native exile path retains its equipment slot while changing the item owner sentinel');
  assert.equal(expelled.job, 'cultivate');
  assert.equal(JSON.parse(saved).equipment.find((item) => item.id === 1).nativeOwner, -2);
  assert.match(app.innerHTML, /已逐出師門/);
  assert.match(app.innerHTML, /倒數 3,780 次旬推演/);
  assert.match(app.innerHTML, /離宗名錄/);
  assert.match(app.innerHTML, /法器已解除所屬/);
  assert.doesNotMatch(app.innerHTML, /data-action="expel-person" data-id="2"/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'library' } }) } });
  const visibleEquipment = app.innerHTML.match(/<div class="equipment-list">[\s\S]*?<\/div><p class="equipment-footnote">/)?.[0] ?? '';
  assert.doesNotMatch(visibleEquipment, /青紋護心佩/, 'owner -2 gear is not presented as available library stock');
  const xunBeforeTimedAdvance = JSON.parse(saved).seasonCount;
  const dateBeforeTimedAdvance = currentSeasonLabel(JSON.parse(saved));
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'next-season' } }) } });
  await new Promise((resolve) => setTimeout(resolve, 600));
  assert.equal(JSON.parse(saved).seasonCount, xunBeforeTimedAdvance + 1,
    'one pending time-control request advances exactly one xun after the fast interval');
  assert.ok(app.innerHTML.includes(`<p>${dateBeforeTimedAdvance}</p>`),
    'the visible date stays at the pre-addday value refreshed by the native one-shot loop');
  assert.doesNotMatch(app.innerHTML, /取消推演/, 'the pending flag clears after the xun update');
  const committedBeforeSecondTick = JSON.parse(saved);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'next-season' } }) } });
  await new Promise((resolve) => setTimeout(resolve, 600));
  assert.equal(JSON.parse(saved).seasonCount, xunBeforeTimedAdvance + 2);
  assert.ok(app.innerHTML.includes(`<p>${currentSeasonLabel(committedBeforeSecondTick)}</p>`),
    'the next native one-shot refreshes the calendar from the already advanced save time');
});

test('status sidebar shows the native showlrect0 integer ledgers', async () => {
  const before = saved;
  try {
    const nativeGame = createGame('人口總帳顯示測試', { initialTraits: [0] });
    assert.ok(nativeGame.nativeSaveMaps?.ints);
    assert.equal(Object.hasOwn(nativeGame.nativeSaveMaps.ints, 'peoples'), false);
    nativeGame.nativeFloats = {};
    nativeGame.nativeSaveMaps.floats = nativeGame.nativeFloats;
    saved = JSON.stringify(nativeGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    for (const key of ['neimen', 'allneimen', 'waimen', 'waimenmax', 'xianzhiwaimen', 'waimenspeed', 'peoples', 'fly', 'tianti']) {
      assert.match(app.innerHTML, new RegExp(`data-native-overview-key="${key}"[^>]*>[\\s\\S]*?0`),
        `${key} uses the native missing-key zero`);
    }

    Object.assign(nativeGame.nativeSaveMaps.ints, {
      neimen: 513,
      allneimen: 3228,
      waimen: 8080,
      waimenmax: 8080,
      xianzhiwaimen: 580,
      waimenspeed: 12,
      peoples: 34_104_900,
      fly: 2,
      tianti: 73,
    });
    nativeGame.nativeFloats.people = 4_540_200;
    saved = JSON.stringify(nativeGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    assert.match(app.innerHTML, /data-native-overview-key="neimen"><span>內門弟子<\/span><b class="status-count__native-values status-count__native-values--capacity">513<span class="status-count__native-capacity" data-native-overview-key="allneimen">\/3228<\/span><\/b>/);
    assert.match(app.innerHTML, /data-native-overview-key="waimen"><span>外門弟子<\/span><b class="status-count__native-values status-count__native-values--capacity">8080<span class="status-count__native-capacity" data-native-overview-key="waimenmax">\/8080<\/span><\/b>/);
    assert.doesNotMatch(app.innerHTML, />allneimen\s|>waimenmax\s/, 'capacity keys are not shown as labels');
    assert.match(app.innerHTML, /data-native-overview-key="xianzhiwaimen"><span>閒置弟子<\/span><b class="status-count__native-values status-count__native-values--rate">580<button type="button" class="status-count__native-rate status-count__native-rate--help" data-native-overview-key="waimenspeed" data-action="native-overview-tooltip-open" data-help-key="waimenspeed" aria-haspopup="dialog" aria-label="查看外門弟子年招募說明">\+0\/年<\/button><\/b>/);
    assert.match(app.innerHTML, /data-native-overview-key="peoples"><span>庇護人數上限<\/span><b>3410\.49萬<\/b>/);
    assert.match(app.innerHTML, /data-native-overview-key="fly"><span>飛升人數<\/span><b>2<\/b>/);
    assert.match(app.innerHTML, /data-native-overview-key="tianti"><span>天梯修復進度<\/span><b>73\/100<\/b>/);

    Object.assign(nativeGame.nativeSaveMaps.ints, { waimen: 93, waimenmax: 120, waimenspeed: 999 });
    nativeGame.nativeFloats.people = 450_670;
    saved = JSON.stringify(nativeGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    assert.match(app.innerHTML, /data-native-overview-key="waimen"><span>外門弟子<\/span><b class="status-count__native-values status-count__native-values--capacity">93<span class="status-count__native-capacity" data-native-overview-key="waimenmax">\/120<\/span><\/b>/);
    assert.match(app.innerHTML, /data-native-overview-key="xianzhiwaimen"><span>閒置弟子<\/span><b class="status-count__native-values status-count__native-values--rate">580<button type="button" class="status-count__native-rate status-count__native-rate--help" data-native-overview-key="waimenspeed" data-action="native-overview-tooltip-open" data-help-key="waimenspeed" aria-haspopup="dialog" aria-label="查看外門弟子年招募說明">\+451\/年<\/button><\/b>/,
      'the overview derives the annual rate from protected population and available outer-disciple capacity');
    assert.equal(nativeGame.nativeSaveMaps.ints.waimenspeed, 999,
      'rendering operates on the loaded game copy rather than mutating the fixture object');
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'save' } }) } });
    assert.equal(JSON.parse(saved).nativeSaveMaps.ints.waimenspeed, 451,
      'an explicit save persists the rate that the native overview recomputed');
    assert.equal(JSON.parse(saved).nativeFloats.people, 450_670,
      'recomputing the integer rate leaves the population float unchanged');

    const localOnlyGame = createGame('無原生帳本測試');
    saved = JSON.stringify(localOnlyGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    assert.doesNotMatch(app.innerHTML, /data-native-overview-key=/,
      'native integer rows are omitted when no native integer map exists');
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('status sidebar uses native showfloats formatting for money and people ledgers', async () => {
  const before = saved;
  try {
    const nativeGame = createGame('原生浮點資源顯示測試', { initialTraits: [0] });
    nativeGame.nativeFloats = { money: 1234.5, moneyspeed: -2, people: 4_506_700, peoplespeed: 32.4 };
    nativeGame.nativeSaveMaps.floats = nativeGame.nativeFloats;
    nativeGame.resources.stones = nativeGame.nativeFloats.money;
    nativeGame.resources.protectedPeople = nativeGame.nativeFloats.people;
    saved = JSON.stringify(nativeGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    assert.match(app.innerHTML, /<span>靈石<\/span><b><span class="status-resource__amount">1234\.50<\/span><strong class="status-resource__trend" data-native-resource-indicator="negative">  ▼▼<\/strong><\/b>/,
      'native money keeps its no-unit fixed display and shows the inferred down markers from moneyspeed');
    assert.match(app.innerHTML, /<span>庇護民眾<\/span><b><span class="status-resource__amount">450\.67萬<\/span><button type="button" class="status-resource__rate status-resource__rate--help" data-action="native-overview-tooltip-open" data-help-key="peoplespeed" aria-haspopup="dialog" aria-label="查看受庇護百姓說明">\+32\.40\/旬<\/button><\/b>/,
      'people uses the native label, divide-by-10,000 suffix, per-xun rate and help action');
    assert.deepEqual(JSON.parse(saved).nativeFloats, nativeGame.nativeFloats,
      'display formatting does not mutate native float balances or rates');

    nativeGame.nativeFloats.moneyspeed = 2;
    nativeGame.nativeSaveMaps.floats = nativeGame.nativeFloats;
    saved = JSON.stringify(nativeGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    assert.match(app.innerHTML, /<span>靈石<\/span><b><span class="status-resource__amount">1234\.50<\/span><strong class="status-resource__trend" data-native-resource-indicator="positive">  ▲▲<\/strong><\/b>/,
      'the inferred native money row shows paired up markers for a positive moneyspeed');

    nativeGame.nativeFloats = { money: -12.5, people: 4_506_700, peoplespeed: 32.4 };
    nativeGame.nativeSaveMaps.floats = { ...nativeGame.nativeFloats };
    nativeGame.resources.stones = -12.5;
    saved = JSON.stringify(nativeGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    assert.match(app.innerHTML, /<span>靈石<\/span><b><span class="status-resource__amount">0\.00<\/span><strong class="status-resource__trend" data-native-resource-indicator="zero"><\/strong><\/b>/,
      'the native overview clamps a negative money balance to zero');
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'save' } }) } });
    const clampedNativeSave = JSON.parse(saved);
    assert.equal(clampedNativeSave.nativeFloats.money, 0,
      'the display-time clamp updates the live float ledger');
    assert.equal(clampedNativeSave.nativeSaveMaps.floats.money, 0,
      'the display-time clamp keeps the retained native float map in sync');
    assert.equal(clampedNativeSave.resources.stones, 0,
      'the display-time clamp keeps the prototype money projection in sync');

    nativeGame.nativeFloats = {};
    nativeGame.nativeSaveMaps.floats = nativeGame.nativeFloats;
    saved = JSON.stringify(nativeGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    assert.match(app.innerHTML, /<span>靈石<\/span><b><span class="status-resource__amount">0\.00<\/span><strong class="status-resource__trend" data-native-resource-indicator="zero"><\/strong><\/b>/,
      'an existing native float map with a missing key reads as zero');
    assert.match(app.innerHTML, /<span>庇護民眾<\/span><b><span class="status-resource__amount">0\.00<\/span><button type="button" class="status-resource__rate status-resource__rate--help" data-action="native-overview-tooltip-open" data-help-key="peoplespeed" aria-haspopup="dialog" aria-label="查看受庇護百姓說明">\+0\.00\/旬<\/button><\/b>/,
      'a missing native people-speed key reads as zero and keeps the rate help action');

    const localOnlyGame = createGame('本機原型資源顯示測試');
    saved = JSON.stringify(localOnlyGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    assert.match(app.innerHTML, /<span><i>◈<\/i>靈石<\/span><b><span class="status-resource__amount">160<small>枚<\/small><\/span><\/b>/,
      'local-only saves keep their existing resource presentation');
    assert.match(app.innerHTML, /<span><i>♧<\/i>庇護民眾<\/span><b><span class="status-resource__amount">60<small>人<\/small><\/span><\/b>/);
    assert.doesNotMatch(app.innerHTML, /class="status-resource__rate"/,
      'local-only saves do not invent a native rate ledger');
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('breakthrough panel displays the dns.exp threshold indexed by an imported native level', async () => {
  const before = saved;
  try {
    const fixture = createGame('原生突破門檻顯示測試');
    const person = fixture.disciples[0];
    person.realm = 0;
    person.nativeLevelL = 2;
    person.exp = 700;
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(person.id) } }) } });
    await new Promise((resolve) => setTimeout(resolve, 20));

    const panel = app.innerHTML.match(/<section class="panel breakthrough-panel[\s\S]*?<\/section>/)?.[0];
    assert.ok(panel, 'the breakthrough panel should render');
    assert.match(panel, /700 <i>\/ 810<\/i>/,
      'the displayed denominator comes from dns.exp[nativeLevelL], even if realm differs');
    assert.match(panel, /尚未達到突破條件/);
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await new Promise((resolve) => setTimeout(resolve, 20));
  }
});

test('breakthrough panel shows an unknown native threshold when _level_l is absent', async () => {
  const before = saved;
  try {
    const fixture = createGame('缺少原生境界的突破門檻顯示測試');
    const person = fixture.disciples[0];
    fixture.nativeFloats = {};
    fixture.nativeSaveMaps = { ints: {}, floats: {}, flags: {} };
    delete person.nativeLevelL;
    person.exp = 1_000_000;
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(person.id) } }) } });
    await new Promise((resolve) => setTimeout(resolve, 20));

    const panel = app.innerHTML.match(/<section class="panel breakthrough-panel[\s\S]*?<\/section>/)?.[0];
    assert.ok(panel, 'the breakthrough panel should render');
    assert.match(panel, /1,000,000 <i>\/ 未知<\/i>/,
      'the prototype realm must not be displayed as a native exp threshold');
    assert.match(panel, /尚未達到突破條件/,
      'unknown native level data must not enable the breakthrough action');
    assert.match(panel, /class="meter"><i style="width:0%"><\/i><\/div>/,
      'unknown threshold data must not render as full progress');
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await new Promise((resolve) => setTimeout(resolve, 20));
  }
});

test('equipment library displays recovered soul progress and labels imported soulb provenance as unknown', async () => {
  const fixture = createGame('法器魂值 UI 測試');
  const person = fixture.disciples[0];
  const item = {
    id: 900,
    name: '測試器魂法器',
    kind: EQUIPMENT_CATEGORIES[4].name,
    subtype: EQUIPMENT_CATEGORIES[4].subtypes[0],
    categoryId: 4,
    subtypeId: 0,
    nativeType1: 0,
    attack: 0,
    hp: 0,
    effects: Array(NATIVE_EQUIPMENT_EFFECT_LENGTH).fill(0),
    effectKeys: [],
    level: 6,
    forgeLevel: 6,
    tier: EQUIPMENT_TIERS[6],
    nativeConditionC1: Array(8).fill(1),
    nativeOwner: person.id,
    mar: false,
    soul: 42_000,
    soulb: false,
  };
  fixture.equipment.push(item);
  fixture.nextEquipmentId = item.id + 1;
  person.equipmentIds[4] = item.id;
  saved = JSON.stringify(createGame('可讀取的 UI 測試新局'));
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'continue' } }) } });
  saved = JSON.stringify(fixture);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'library' } }) } });
  assert.match(app.innerHTML, /data-native-soul-progress="900"/);
  assert.match(app.innerHTML, /器魂 42,000 \/ 120,000/);

  item.nativeSoulbKnown = false;
  saved = JSON.stringify(fixture);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'library' } }) } });
  assert.match(app.innerHTML, /data-native-soul-unknown="900"/);
  assert.match(app.innerHTML, /原生 soulb 狀態未還原/);
  assert.doesNotMatch(app.innerHTML, /器魂 42,000 \/ 120,000/,
    'an imported false fallback is not shown as confirmed soul progress');

  item.nativeSoulbKnown = true;
  item.soulb = true;
  saved = JSON.stringify(fixture);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'library' } }) } });
  assert.match(app.innerHTML, /data-native-soul-unknown="900"/);
  assert.match(app.innerHTML, /原生 soulb 已設定・來源未解析/);
  assert.doesNotMatch(app.innerHTML, /器魂已覺醒/);
});

test('equipment library previews only a mapped native soul face and closes the portrait dialog', async () => {
  const previous = saved;
  try {
    const fixture = createGame('法器魂相預覽 UI 測試');
    const item = {
      id: 900,
      nativeId: 901,
      name: '測試魂相法器',
      kind: EQUIPMENT_CATEGORIES[3].name,
      subtype: EQUIPMENT_CATEGORIES[3].subtypes[0],
      categoryId: 3,
      subtypeId: 0,
      nativeType1: 0,
      attack: 0,
      hp: 0,
      effects: Array(NATIVE_EQUIPMENT_EFFECT_LENGTH).fill(0),
      effectKeys: [],
      level: 6,
      forgeLevel: 6,
      tier: EQUIPMENT_TIERS[6],
      nativeOwner: -1,
      mar: false,
      soul: 0,
      soulb: false,
    };
    fixture.equipment.push(item);
    fixture.nextEquipmentId = item.id + 1;
    fixture.nativeEquipmentFacesByCategory['3'][String(item.nativeId)] = generateNativeEquipmentSoulFace(
      3,
      item.nativeId,
      (min) => min,
    );

    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'library' } }) } });
    assert.match(app.innerHTML, /data-action="native-equipment-soul-face-open" data-category="3" data-native-id="901"/);
    assert.doesNotMatch(app.innerHTML, /data-native-equipment-soul-face-preview=/);

    await handlers.get('click')({ target: { closest: () => ({ dataset: {
      action: 'native-equipment-soul-face-open', category: '3', nativeId: '901',
    } }) } });
    assert.match(app.innerHTML, /data-native-equipment-soul-face-preview="3:901"/);
    assert.match(app.innerHTML, /role="dialog" aria-modal="true"/);
    assert.match(app.innerHTML, /src="\/public\/assets\/face\/c3_body0\.png"/);
    assert.match(app.innerHTML, /測試魂相法器魂相/);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-equipment-soul-face-close' } }) } });
    assert.doesNotMatch(app.innerHTML, /data-native-equipment-soul-face-preview=/);
  } finally {
    saved = previous;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('equipment library warns only when native equipment conditions are unrecovered', async () => {
  const previous = saved;
  try {
    const fixture = createGame('天梯金裝條件提示 UI 測試');
    fixture.nativeSaveMaps = { ints: { tianti: 10 } };
    fixture.equipment.push({
      id: 903,
      nativeId: 99999,
      maker: -2,
      nativeOwner: -1,
      nativeOwnerKnown: true,
      name: '仙靈暖玉',
      kind: EQUIPMENT_CATEGORIES[3].name,
      subtype: EQUIPMENT_CATEGORIES[3].subtypes[0],
      categoryId: 3,
      subtypeId: 0,
      nativeType1: 0,
      attack: 0,
      hp: 0,
      effects: Array(NATIVE_EQUIPMENT_EFFECT_LENGTH).fill(0),
      effectKeys: [0],
      level: 7,
      forgeLevel: 7,
      tier: EQUIPMENT_TIERS[7],
      soulname: '開陽',
      mar: false,
      soulb: false,
      soul: 0,
      nativeConditionsStatus: 'unknown',
    });
    fixture.equipment.push({
      ...fixture.equipment[0],
      id: 904,
      nativeId: 99998,
      name: '金裝條件已知',
      nativeConditions: {
        c0: [1, 1], c1: Array(8).fill(1), c2: Array(8).fill(1),
        c3: Array(9).fill(1), c4: Array(6).fill(1),
      },
      nativeConditionC1: Array(8).fill(1),
      nativeConditionsStatus: undefined,
    });
    fixture.equipment.push({
      ...fixture.equipment[0],
      id: 905,
      nativeId: 99997,
      name: '損傷狀態未知法器',
      nativeMarKnown: false,
    });
    fixture.equipment.push({
      ...fixture.equipment[0],
      id: 906,
      nativeId: 99996,
      name: '階序類型未解析法器',
      nativeEquipmentLevelKnown: false,
      nativeType1Known: false,
      nativeMarKnown: true,
      mar: false,
    });
    fixture.nextEquipmentId = 907;
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    assert.match(app.innerHTML, /10\/100/, 'the native overview ledger displays the restored tianti progress');
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'library' } }) } });

    assert.match(app.innerHTML, /data-native-equipment-condition-unknown="903"/);
    assert.match(app.innerHTML, /原生佩戴條件尚未還原；效果目前按估算處理/);
    assert.doesNotMatch(app.innerHTML, /data-native-equipment-condition-unknown="904"/,
      'known all-one conditions do not display an unknown-condition warning');
    assert.match(app.innerHTML, /data-native-equipment-damage-unknown="905"/,
      'an unknown native damage flag is shown explicitly');
    assert.doesNotMatch(app.innerHTML, /data-action="repair-gear" data-equipment="905"/,
      'repair is unavailable until native damage state is known');
    assert.doesNotMatch(app.innerHTML, /data-native-sale-estimate="905"/,
      'sale estimate is hidden until native damage state is known');
    assert.doesNotMatch(app.innerHTML, /data-native-sale-estimate="906"/,
      'the storage view hides a quote whose native tier is unresolved');
    assert.match(app.innerHTML, /階序未解析・[^<]*類型未解析/,
      'safe visual fallbacks are labeled as unresolved source fields');
  } finally {
    saved = previous;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('equipment library quotes and sells known unassigned gear using the native owner -2 result', async () => {
  const previous = saved;
  try {
    const fixture = createGame('法器回收估價 UI 測試');
    const item = {
      id: 902, name: '天階破損測試法器', kind: EQUIPMENT_CATEGORIES[4].name,
      subtype: EQUIPMENT_CATEGORIES[4].subtypes[0], categoryId: 4, subtypeId: 0,
      nativeType1: 0, attack: 0, hp: 0, effects: Array(NATIVE_EQUIPMENT_EFFECT_LENGTH).fill(0),
      effectKeys: [], level: 7, forgeLevel: 7, tier: EQUIPMENT_TIERS[7], nativeOwner: -1,
      mar: true, soul: 0, soulb: false,
    };
    fixture.equipment.push(item);
    fixture.nextEquipmentId = item.id + 1;
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'library' } }) } });
    assert.match(app.innerHTML, /data-native-sale-estimate="902"/);
    assert.match(app.innerHTML, /原生回收估價：500,000,000 靈石（破損半價）/);
    assert.match(app.innerHTML, /data-action="sell-equipment" data-equipment="902"/);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'sell-equipment', equipment: '902' } }) } });
    assert.doesNotMatch(app.innerHTML, /data-native-sale-estimate="902"/);
    assert.doesNotMatch(app.innerHTML, /data-action="sell-equipment" data-equipment="902"/);

    item.nativeOwner = fixture.disciples[0].id;
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'library' } }) } });
    assert.doesNotMatch(app.innerHTML, /data-native-sale-estimate="902"/);
  } finally {
    saved = previous;
  }
});

test('disciple detail refreshes the equipped fifth-slot soul status after the verified awakening branch', async () => {
  const before = saved;
  try {
    const fixture = createGame('第五格器魂刷新測試');
    const person = fixture.disciples[0];
    person.nativeLevelL = 10;
    person.nativeEquipmentSlot4Known = true;
    person.equipmentIds = [null, null, null, null, 901];
    const item = {
      id: 901, nativeId: 901, name: '第五格測試法器', kind: EQUIPMENT_CATEGORIES[4].name,
      categoryId: 4, subtype: EQUIPMENT_CATEGORIES[4].subtypes[0], subtypeId: 0, nativeType1: 0, attack: 0, hp: 0,
      level: 6, forgeLevel: 6, tier: EQUIPMENT_TIERS[6], effects: Array(NATIVE_EQUIPMENT_EFFECT_LENGTH).fill(2),
      effectKeys: [], nativeConditionC1: Array(8).fill(1),
      nativeOwner: person.id, mar: false, soul: 119_989, soulb: false,
    };
    fixture.equipment.push(item);
    fixture.nextEquipmentId = item.id + 1;

    saved = JSON.stringify(createGame('第五格器魂刷新測試存檔'));
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'continue' } }) } });
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
    assert.match(app.innerHTML, /data-native-equipped-soul="901"/);
    assert.match(app.innerHTML, /器魂 119,989 \/ 120,000/);

    const result = advanceSeason(fixture, () => 0.99);
    assert.equal(result.nativeEquipmentSoulProgressions[0].status, 'awakened');
    assert.equal(item.soul, 120_000);
    assert.ok(item.effects.every((value) => value === 6));
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    assert.match(app.innerHTML, /data-native-equipped-soul="901"/);
    assert.match(app.innerHTML, /第五格法器・第五格測試法器/);
    assert.match(app.innerHTML, /器魂已覺醒・效果向量 ×3/);
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('disciple roster, detail, and breakthrough portraits pass the native family-seven tattoo route', async () => {
  const before = saved;
  try {
    const fixture = createGame('弟子刺青畫像測試');
    const person = fixture.disciples[0];
    person.age = 18;
    person.fami = 7;
    person.sexCode = 3;
    person.nativeAppearance = nativeFaceVector(person.id, 3);
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
    assert.match(app.innerHTML, /data-face-layer="tattoo" src="\/public\/assets\/face\/c3_tattoo0\.png"/,
      'the roster card follows root.showface and includes the adult fami=7 tattoo sprite');

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(person.id) } }) } });
    assert.match(app.innerHTML, /class="panel disciple-detail"[\s\S]*?data-face-layer="tattoo" src="\/public\/assets\/face\/c3_tattoo0\.png"/,
      'the selected-person detail follows root.showinfo with the same native fami value');
    assert.match(app.innerHTML, /class="breakthrough-person"[\s\S]*?data-face-layer="tattoo" src="\/public\/assets\/face\/c3_tattoo0\.png"/,
      'the selected-person breakthrough portrait follows the same root.showinfo person and native fami value');
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('disciple detail displays the native protected-population cap only for a known native level', async () => {
  const before = saved;
  try {
    const fixture = createGame('庇護人數上限測試');
    fixture.disciples[0].nativeLevelL = 6;
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
    assert.match(app.innerHTML, /data-native-protection-capacity="32000"[\s\S]*?庇護人數上限[\s\S]*?32,000 人/);

    delete fixture.disciples[0].nativeLevelL;
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    assert.doesNotMatch(app.innerHTML, /data-native-protection-capacity=/);
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('imported peak selectors use the native chooser and persist work base-boss assignments', async () => {
  const fixture = createGame('原生峰主任命測試');
  const candidate = fixture.disciples[1];
  candidate.job = 'herbs';
  candidate.nativeJob = 30;
  fixture.nativeFloats = {};
  fixture.nativeSaveMaps = { flags: {}, floats: {}, ints: {
    work3boss: -1,
    work31lv: 1,
    work3tar0: 0,
    work3tar0boss: candidate.id,
    work3tar0lv: 0,
  } };
  saved = JSON.stringify(fixture);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });
  assert.match(app.innerHTML, /候選依 showchoosejob 的 _job ≥ 1 條件篩選/);
  const peakSelector = app.innerHTML.match(/<select class="select-control" data-peak-master="3"[\s\S]*?<\/select>/)?.[0] ?? '';
  assert.match(peakSelector, /option value="2"/);
  assert.doesNotMatch(peakSelector, /option value="3"/,
    'an unassigned disciple with native _job 0 is excluded from the imported chooser');

  await handlers.get('change')({ target: {
    matches: (selector) => selector === '[data-peak-master]',
    dataset: { peakMaster: '3' },
    value: String(candidate.id),
  } });
  const updated = JSON.parse(saved);
  assert.equal(updated.nativeSaveMaps.ints.work3boss, candidate.id);
  assert.equal(updated.nativeSaveMaps.ints.work3tar0boss, -1,
    'the candidate’s old native manager key is released');
  assert.equal(updated.disciples[1].nativeJob, 3);
  assert.match(toast.textContent, /work3boss 已同步/);
});

test('shows an existing ineligible author and preserves its progress when paused', async () => {
  const fixture = createGame('既有作者測試宗門');
  const author = fixture.disciples[0];
  author.guest = true;
  author.nativeBookWriteProgress = 91;
  fixture.bookWriterId = author.id;
  saved = JSON.stringify(fixture);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'library' } }) } });
  assert.match(app.innerHTML, /既有派遣・季雲岫/);
  assert.match(app.innerHTML, /91 \/ 360 旬/);
  assert.match(app.innerHTML, /尚餘 269 旬/);
  assert.match(app.innerHTML, /<option value="1" selected disabled>/);
  await handlers.get('change')({ target: { matches: (selector) => selector === '[data-book-writer]', value: '-1' } });
  assert.equal(JSON.parse(saved).bookWriterId, null);
  assert.equal(JSON.parse(saved).disciples[0].nativeBookWriteProgress, 91);
  const options = app.innerHTML.match(/<select id="library-writer"[\s\S]*?<\/select>/)?.[0] ?? '';
  assert.doesNotMatch(options, /<option value="1"/);
});

test('library UI keeps signed writer progress visible and clamps the progress bar', async () => {
  const previous = saved;
  try {
    const fixture = createGame('原生簽名進度顯示');
    const author = fixture.disciples[0];
    author.guest = true;
    author.nativeBookWriteProgress = -1;
    fixture.bookWriterId = author.id;
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'library' } }) } });
    assert.match(app.innerHTML, /-1 \/ 360 旬/);
    assert.match(app.innerHTML, /尚餘 361 旬/);
    assert.match(app.innerHTML, /<progress max="360" value="0"/);

    author.nativeBookWriteProgress = 360;
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'library' } }) } });
    assert.match(app.innerHTML, /360 \/ 360 旬/);
    assert.match(app.innerHTML, /尚餘 1 旬/);
    assert.match(app.innerHTML, /<progress max="360" value="360"/);
  } finally {
    saved = previous;
  }
});

test('fresh-start library shows the founder’s native one-book capacity', async () => {
  const previous = saved;
  try {
    saved = JSON.stringify(createGame('新局書庫容量測試', { initialTraits: [] }));
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'library' } }) } });
    const writerSelect = app.innerHTML.match(/<select id="library-writer"[\s\S]*?<\/select>/)?.[0] ?? '';
    assert.match(writerSelect, /季雲岫[\s\S]*?著作 0\/1 卷/);
    assert.doesNotMatch(writerSelect, /著作上限未核實/);
  } finally {
    saved = previous;
  }
});

test('does not treat a paused selection as person ID zero', async () => {
  const fixture = createGame('零號人物測試宗門');
  fixture.disciples[0].id = 0;
  fixture.sectMasterId = 0;
  fixture.bookWriterId = null;
  saved = JSON.stringify(fixture);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'library' } }) } });
  assert.match(app.innerHTML, /目前無人撰寫/);
  assert.doesNotMatch(app.innerHTML, /正在撰寫/);
  const options = app.innerHTML.match(/<select id="library-writer"[\s\S]*?<\/select>/)?.[0] ?? '';
  assert.match(options, /<option value="0"/);
});

test('shows the latest authored book from the native completion event', async () => {
  const fixture = createGame('成書記事測試宗門');
  const author = fixture.disciples[0];
  Object.assign(author, { nativeBookWriteProgress: NATIVE_BOOK_WRITE_XUNS - 1, nativeLevelL: 2, linggenId: 0,
    nativeLinggenFlags: [true, false, false, false, false, false, false, false], nativeBookIds: [] });
  setBookWriter(fixture, author.id);
  const { technique } = advanceSeason(fixture, () => 0.99).nativeBookWriting;
  saved = JSON.stringify(fixture);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(author.id) } }) } });
  assert.match(app.innerHTML, new RegExp(`data-native-written-book="${technique.id}"`));
  assert.match(app.innerHTML, /撰寫了/);
  assert.ok(app.innerHTML.includes(technique.name));
});

test('person detail refresh follows the native runtime-history gate', async () => {
  const fixture = createGame('弟子詳情功法重算測試宗門');
  const person = fixture.disciples[0];
  Object.assign(person, {
    sexCode: 3,
    linggenId: 0,
    nativeLevelL: 0,
    nativeLinggenFlags: Array(8).fill(false),
    nativeOnChange: false,
  });
  const effect = Array(11).fill(0);
  effect[0] = 7.25;
  effect[8] = 1.5;
  person.effects[0].splice(0, person.effects[0].length, ...effect);
  const staleEquipmentEffects = Array(11).fill(0);
  staleEquipmentEffects[9] = 4;
  person.effects[1].splice(0, person.effects[1].length, ...staleEquipmentEffects);
  const staleLegacyEffects = Array(11).fill(0);
  staleLegacyEffects[9] = 5;
  person.effects[2].splice(0, person.effects[2].length, ...staleLegacyEffects);
  const conditions = {
    c0: Array(2).fill(1),
    c1: Array(8).fill(1),
    c2: Array(8).fill(1),
    c3: Array(9).fill(1),
    c4: Array(6).fill(1),
  };
  fixture.techniques.push({
    id: fixture.nextTechniqueId,
    name: '詳情入口原生功法',
    description: '測試全域功法集合重算。',
    cultivation: 0,
    effects: [0, 0, 0],
    nativeImportedRecord: {
      nativeId: 9999,
      authorId: person.id,
      conditions,
      effect,
    },
  });
  fixture.nextTechniqueId += 1;
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(person.id) } }) } });

  const withoutRuntimeHistory = JSON.parse(saved).disciples.find(({ id }) => id === person.id);
  assert.deepEqual(withoutRuntimeHistory.effects[0], effect,
    'a person with no current-session history skips root.showinfo effect refresh');
  assert.deepEqual(withoutRuntimeHistory.effects[1], staleEquipmentEffects);
  assert.deepEqual(withoutRuntimeHistory.effects[2], staleLegacyEffects);
  assert.equal(withoutRuntimeHistory.nativeOnChange, false,
    'the skipped native path does not dirty the person');

  const withRuntimeHistory = JSON.parse(saved);
  withRuntimeHistory.disciples.find(({ id }) => id === person.id).nativeRuntimeHistoryNonempty = true;
  saved = JSON.stringify(withRuntimeHistory);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(person.id) } }) } });

  const persisted = JSON.parse(saved).disciples.find(({ id }) => id === person.id);
  assert.deepEqual(persisted.effects[0], effect,
    'the native history gate rebuilds all 11 effect0 slots from the global book collection');
  assert.deepEqual(persisted.effects[1], Array(11).fill(0),
    'the same showinfo call rebuilds _effect1 from the verified empty equipment slots');
  assert.deepEqual(persisted.effects[2], Array(11).fill(0),
    'the same showinfo call clears _effect2 for the known empty legacy slot');
  assert.equal(persisted.nativeOnChange, true,
    'a non-empty book collection marks the selected native person dirty even when ccond leaves effect0 unchanged');
  assert.equal(Object.hasOwn(persisted, 'nativeRuntimeHistoryNonempty'), false,
    'the session-only runtime-list marker is omitted from the persisted snapshot');
});

test('offers marrow washing only with exact linggen data and confirms the native pill action', async () => {
  const fixture = createGame('洗髓測試宗門');
  const person = fixture.disciples[0];
  Object.assign(person, {
    linggenId: 4,
    linggen: '雙靈根',
    nativeLinggenFlags: [true, true, false, false, false, false, false, false],
  });
  fixture.resources.pillItems[10] = 1;
  fixture.resources.pills += 1;
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: '1' } }) } });
  assert.match(app.innerHTML, /data-action="wash-root" data-id="1"/);
  assert.match(app.innerHTML, /服用洗髓丹 <span>● 1<\/span>/);

  const oldConfirm = globalThis.confirm;
  globalThis.confirm = (message) => {
    assert.equal(message, '確定要為季雲岫使用 1 枚洗髓丹嗎？');
    return true;
  };
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'wash-root', id: '1' } }) } });
  const washed = JSON.parse(saved).disciples.find((entry) => entry.id === 1);
  assert.equal(washed.linggenId, 3);
  assert.deepEqual(washed.nativeLinggenFlags, [true, false, false, false, false, false, false, false]);
  assert.equal(JSON.parse(saved).resources.pillItems[10], 0);
  assert.match(toast.textContent, /洗去一根靈根/);
  assert.match(app.innerHTML, /單靈根/);
  globalThis.confirm = oldConfirm;
});

test('native longevity pill use follows the immediate-reject and timed-confirm modes', async () => {
  const fixture = createGame('壽元丹測試宗門');
  fixture.resources.drugs[1] = 1;
  fixture.disciples[0].nativeOnChange = false;
  fixture.disciples[0].attack = 4;
  fixture.disciples[0].maxAttack = 75;
  fixture.disciples[0].injury = 1;
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: '1' } }) } });
  assert.match(app.innerHTML, /data-native-age/);
  assert.match(app.innerHTML, /data-action="use-longevity-pill" data-id="1"/);
  assert.match(app.innerHTML, /使用仙靈延壽丹 <span>◇ 1<\/span>/);

  assert.equal(fixture.nativeAutoSelectMode, NATIVE_AUTOSELECT_MODE.immediate);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'use-longevity-pill', id: '1' } }) } });
  assert.doesNotMatch(app.innerHTML, /data-native-lifespan-pill/,
    'the native default immediately selects the no callback without showing an ask');
  assert.equal(JSON.parse(saved).resources.drugs[1], 1, 'the default no callback keeps the pill');
  assert.equal(JSON.parse(saved).disciples[0].agedrug, 0);

  fixture.nativeAutoSelectMode = NATIVE_AUTOSELECT_MODE.countdown;
  saved = JSON.stringify(fixture);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: '1' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'use-longevity-pill', id: '1' } }) } });
  assert.match(app.innerHTML, /data-native-lifespan-pill="item-confirm"/);
  assert.match(app.innerHTML, /確定要消耗1枚仙靈延壽丹增加此人的100年壽元嗎？\n持有仙靈延壽丹 1 枚/);
  assert.match(app.innerHTML, /data-action="native-longevity-pill-choice" data-outcome="decline">否 <span class="native-choice-countdown">\(60s\)<\/span>/);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-longevity-pill-choice', outcome: 'decline' } }) } });
  assert.doesNotMatch(app.innerHTML, /data-native-lifespan-pill/);
  assert.equal(JSON.parse(saved).resources.drugs[1], 1, 'declining keeps the item');
  assert.equal(JSON.parse(saved).disciples[0].agedrug, 0);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'use-longevity-pill', id: '1' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-longevity-pill-choice', outcome: 'accept' } }) } });
  const afterUse = JSON.parse(saved);
  assert.equal(afterUse.resources.drugs[1], 0);
  assert.equal(afterUse.disciples[0].agedrug, 1);
  assert.equal(afterUse.disciples[0].feel, 100);
  assert.equal(afterUse.disciples[0].nativeOnChange, true);
  assert.equal(afterUse.disciples[0].attack, 75);
  assert.equal(afterUse.disciples[0].injury, 0);
  assert.equal(afterUse.disciples[0].nativeHistoryEvents.at(-1).eventId, 93);
  assert.deepEqual(afterUse.nativeHistoryEvents, [],
    'the local save keeps person history but omits the sect UI event feed');
  assert.match(toast.textContent, /壽元上限增加100年/);
  assert.match(app.innerHTML, /壽元/);
  assert.match(app.innerHTML, /data-native-person-history="93"/);
  assert.match(app.innerHTML, /使用仙靈延寿丹增加壽元，解除了休眠/);
  const pillUserName = afterUse.disciples[0].name
    ?? `${afterUse.disciples[0].namel ?? ''}${afterUse.disciples[0].namef ?? ''}`;
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });
  assert.match(app.innerHTML, /data-native-sect-history="93"/);
  assert.doesNotMatch(app.innerHTML, /宗門記事卡於本次遊戲暫存/,
    'a live native sect-history entry uses the native recent-history feed');
  assert.match(app.innerHTML, /<h2>延壽丹使用記錄<\/h2>/);
  assert.ok(app.innerHTML.includes(pillUserName), 'sect history resolves the pill user name');
  assert.match(app.innerHTML, /第1年 .*使用仙靈延寿丹增加壽元，解除了休眠/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });
  assert.doesNotMatch(app.innerHTML, /data-native-sect-history="93"/,
    'the sect event card disappears after reloading the saved game');
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  assert.match(app.innerHTML, /data-native-person-history="93"/,
    'person-bound history remains after the same reload');
});

test('native longevity pill countdown expires through the no callback without consuming stock', async () => {
  const fixture = createGame('延壽丹倒數拒絕測試宗門');
  fixture.resources.drugs[1] = 1;
  fixture.nativeAutoSelectMode = NATIVE_AUTOSELECT_MODE.countdown;
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: '1' } }) } });

  const oldSetInterval = globalThis.setInterval;
  const oldClearInterval = globalThis.clearInterval;
  const intervals = [];
  globalThis.setInterval = (callback, delay) => {
    const timer = { callback, delay, cleared: false };
    intervals.push(timer);
    return timer;
  };
  globalThis.clearInterval = (timer) => {
    if (timer) timer.cleared = true;
  };
  try {
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'use-longevity-pill', id: '1' } }) } });
    const timer = intervals.find((entry) => entry.delay === 1000);
    assert.ok(timer, 'the countdown checks once per second');
    assert.match(app.innerHTML, /native-choice-countdown">\(60s\)/);
    for (let second = 0; second < 60; second += 1) timer.callback();
    assert.doesNotMatch(app.innerHTML, /data-native-lifespan-pill/);
    assert.equal(timer.cleared, true, 'expiry clears the interval');
    assert.equal(JSON.parse(saved).resources.drugs[1], 1, 'expiry rejects without consuming the pill');
    assert.equal(JSON.parse(saved).disciples[0].agedrug, 0);
  } finally {
    if (app.innerHTML.includes('data-native-lifespan-pill')) {
      await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-longevity-pill-choice', outcome: 'decline' } }) } });
    }
    globalThis.setInterval = oldSetInterval;
    globalThis.clearInterval = oldClearInterval;
  }
});

test('disciple detail shows confirmed personal history text including event 97', async () => {
  const fixture = createGame('原生個人記事顯示測試宗門');
  const captured = (eventId) => ({
    eventId,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 1 年 1 月上旬',
  });
  fixture.disciples[0].nativeHistoryEvents = [93, 105, 106, 97].map(captured);
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: '1' } }) } });

  assert.match(app.innerHTML, /data-native-person-history="105"/);
  assert.match(app.innerHTML, /data-native-person-history="106"/);
  assert.match(app.innerHTML, /data-native-person-history="97"/);
  assert.match(app.innerHTML, /eventt1050/);
  assert.match(app.innerHTML, /eventt1060/);
  assert.match(app.innerHTML, /eventt970/);
  assert.match(app.innerHTML, /渡劫失敗，險些身死，幸好提前做足了準備，重傷保命/);
  assert.match(app.innerHTML, /被掌門逐出師門。他痛哭流涕/);
  assert.match(app.innerHTML, /被掌門逐出師門。他離去前一言不發/);
  assert.match(app.innerHTML, /年份未知/);
});

test('disciple detail renders personal breakthrough chance event 29 with its percent suffix', async () => {
  const fixture = createGame('原生突破率記事顯示測試宗門');
  fixture.disciples[0].nativeHistoryEvents = [{
    eventId: 29,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 1 年 1 月上旬',
    nativeYearKnown: true,
    nativeYear: 8,
    nativeJobType: 4,
    breakthroughChanceIncrease: 5,
    payload: [29, 4, 5],
    payloadOffset: 1,
    nativeInputPayload: [8, 29, 4, 5],
  }];
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: '1' } }) } });

  assert.match(app.innerHTML, /data-native-person-history="29"/);
  assert.match(app.innerHTML, /第8年 在採掘時產生了頓悟，突破成功率增加5%/);
});

test('personal history links only native info tokens and opens the referenced disciple detail', async () => {
  const fixture = createGame('個人記事人物連結測試宗門');
  const subject = fixture.disciples[0];
  const child = fixture.disciples[1];
  subject.namel = '掌';
  subject.namef = '門';
  subject.nativeOnStar = true;
  child.name = '少年';
  child.namel = '少';
  child.namef = '年';
  child.nativeOnStar = true;
  subject.nativeHistoryEvents = [
    {
      eventId: 53,
      payload: [53, subject.id, child.id],
      payloadOffset: 1,
      nativeYearKnown: true,
      nativeYear: 8,
      nativeInputPayload: [8, 53, subject.id, child.id],
      nativeTimeValue: null,
      nativeTimeKnown: false,
      season: '第 9 年 1 月上旬',
    },
    {
      eventId: 71,
      payload: [71, subject.id, child.id],
      sourcePersonId: subject.id,
      childPersonId: child.id,
      payloadOffset: 1,
      nativeYearKnown: true,
      nativeYear: 8,
      nativeInputPayload: [8, 71, subject.id, child.id],
      nativeTimeValue: null,
      nativeTimeKnown: false,
      season: '第 9 年 1 月上旬',
    },
  ];
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });

  assert.match(app.innerHTML, /data-native-person-history="53"[\s\S]*?data-action="native-history-person"[^>]*>少年<\/button>/);
  assert.match(app.innerHTML, /data-native-person-history="71"[\s\S]*?data-action="native-history-person"[^>]*>少年<\/button>/);
  assert.match(app.innerHTML, /少年<\/button>的年輕人聲稱自己曾受掌門★/,
    'the ordinary name token stays plain text');

  await handlers.get('click')({ target: { closest: () => ({ dataset: {
    action: 'native-history-person', personId: String(child.id),
  } }) } });
  assert.match(app.innerHTML, /class="panel disciple-detail">[\s\S]*?<h2>少年<\/h2>/,
    'following the info reference selects and opens the referenced disciple');
});

test('disciple detail renders combat tag-12 survivor event 102', async () => {
  const fixture = createGame('戰敗倖存個人記事 UI 測試');
  fixture.disciples[0].nativeHistoryEvents = [{
    eventId: 102,
    payload: [102],
    payloadOffset: 1,
    nativeYearKnown: true,
    nativeYear: 1,
    nativeInputPayload: [1, 102],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 1 年 1 月上旬',
  }];
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: '1' } }) } });

  assert.match(app.innerHTML, /data-native-person-history="102"/);
  assert.match(app.innerHTML, /ieventt1020/);
  assert.match(app.innerHTML, /在剿除魔修時險些被魔修殺死，幸好早做準備，重傷逃出/);
  assert.match(app.innerHTML, /年份取自原生快取/);
});

test('disciple detail renders personal event 12 with its cached native year and book title', async () => {
  const fixture = createGame('個人撰書記事測試宗門');
  const person = fixture.disciples[0];
  const book = fixture.techniques[0];
  person.nativeHistoryEvents = [{
    eventId: 12,
    bookId: book.id,
    payload: [12, book.id],
    payloadOffset: 1,
    nativeInputPayload: [0, 12, book.id],
    nativeYear: 5,
    nativeYearKnown: true,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 5 年 2 月中旬',
  }];
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(person.id) } }) } });

  assert.match(app.innerHTML, /data-native-person-history="12"/);
  assert.match(app.innerHTML, /第5年 撰寫了/);
  assert.ok(app.innerHTML.includes(book.name), 'the person history book token resolves through the loaded book catalog');
  assert.match(app.innerHTML, /年份取自原生快取/);
});

test('disciple detail renders the confirmed sect-master handover event 139 line', async () => {
  const before = saved;
  try {
    const fixture = createGame('掌門交接記事顯示測試宗門');
    const person = fixture.disciples[0];
    person.nativeHistoryEvents = [{
      eventId: 139,
      payload: [139],
      payloadOffset: 1,
      nativeInputPayload: [0, 139],
      nativeTimeValue: null,
      nativeTimeKnown: false,
      season: '第 8 年 3 月下旬',
    }];
    saved = JSON.stringify(fixture);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(person.id) } }) } });

    assert.match(app.innerHTML, /data-native-person-history="139"/);
    assert.match(app.innerHTML, /event0 \+ captured-year\(8\) \+ event1 \+ eventt1390/);
    assert.match(app.innerHTML, /第8年 成為新的掌門/);
    assert.match(app.innerHTML, /年份取自本機事件日/);
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('disciple detail renders personal event 59 with native info/name tokens and its payment tail', async () => {
  const before = saved;
  try {
    const fixture = createGame('客卿個人記事測試宗門');
    const source = fixture.disciples[0];
    const target = fixture.disciples[1];
    source.name = '雲青';
    source.nativeOnStar = true;
    target.name = '玄機';
    target.nativeOnStar = true;
    target.nativeHistoryEvents = [{
      eventId: 59,
      sourcePersonId: source.id,
      targetPersonId: target.id,
      payloadOffset: 1,
      payload: [59, 4, source.id, target.id, 100, 1],
      nativeInputPayload: [0, 59, 4, source.id, target.id, 100, 1],
      nativeTimeValue: null,
      nativeTimeKnown: false,
      season: '第 2 年 1 月上旬',
    }];
    saved = JSON.stringify(fixture);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(target.id) } }) } });

    assert.match(app.innerHTML, /data-native-person-history="59"/);
    assert.match(app.innerHTML, /event0 \+ captured-year\(2\) \+ event1 \+ fami \+ fami4 \+ de \+ info\{1\} \+ eventt590 \+ name\{2\}/);
    const visibleText = app.innerHTML.replace(/<[^>]+>/g, '');
    assert.match(visibleText, /第2年 出身 妙音門的雲青打上山門，聲稱玄機★/);
    assert.match(app.innerHTML, /data-native-person-history="59"[\s\S]*?data-action="native-history-person"[^>]*>雲青<\/button>/);
    assert.match(app.innerHTML, /<\/button>打上山門，聲稱玄機★/,
      'the ordinary name token stays plain text');
    assert.match(app.innerHTML, /不得不賠償了對方100萬靈石/);
    assert.match(app.innerHTML, /年份取自本機事件日/);
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('disciple detail renders native personal event 80 with partner and imported sect names', async () => {
  const before = saved;
  try {
    const fixture = createGame('客卿記事顯示測試宗門');
    fixture.sectName = '雲棲宗';
    const recipient = fixture.disciples[0];
    const partner = fixture.disciples[1];
    partner.name = '青蘅';
    recipient.nativeHistoryEvents = [{
      eventId: 80,
      payload: [80, 26, partner.id],
      payloadOffset: 1,
      nativeInputPayload: [0, 80, 26, partner.id],
      nativeTimeValue: null,
      nativeTimeKnown: false,
      season: '第 8 年 3 月下旬',
    }];
    saved = JSON.stringify(fixture);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(recipient.id) } }) } });

    assert.match(app.innerHTML, /data-native-person-history="80"/);
    assert.match(app.innerHTML, /event0 \+ captured-year\(8\) \+ event1 \+ age\(26\) \+ ieventt800/);
    assert.ok(app.innerHTML.includes('第8年 26歲與青蘅結為了道侣，並以客卿身份搬入了雲棲宗'));
    assert.match(app.innerHTML, /年份取自本機事件日/);
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('disciple detail renders imported relationship proposal histories 78/79 with distinct outcomes', async () => {
  const fixture = createGame('道侶提議記事顯示測試宗門');
  const person = fixture.disciples[0];
  person.nativeHistoryEvents = [78, 79].map((eventId) => ({
    eventId,
    payload: [eventId, 1, person.id],
    payloadOffset: 1,
    nativeInputPayload: [0, eventId, 1, person.id],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 1 年 1 月上旬',
  }));
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(person.id) } }) } });

  assert.match(app.innerHTML, /data-native-person-history="78"/);
  assert.match(app.innerHTML, /data-native-person-history="79"/);
  assert.match(app.innerHTML, /第1年 和出身 鄉野農民的/);
  assert.match(app.innerHTML, /日久生情，結為了道侶，突破機率增加10%/);
  assert.match(app.innerHTML, /日久生情，意欲結為道侶，卻為掌門所阻，心中鬱結，突破機率減少5%/);
  assert.match(app.innerHTML, /年份取自本機事件日/);
});

test('sect chronicle renders the native tag-12 breakthrough survival event 97', async () => {
  const fixture = createGame('劫後記事測試宗門');
  const person = fixture.disciples[0];
  fixture.nativeHistoryEvents = [{
    eventId: 97,
    relatedPersonId: person.id,
    payload: [97, person.id],
    season: '第 1 年 1 月上旬',
  }];
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

  assert.match(app.innerHTML, /data-native-sect-history="97"/);
  assert.match(app.innerHTML, /<h2>劫後保命記錄<\/h2>/);
  assert.match(app.innerHTML, /渡劫失敗，險些身死，幸好提前做足了準備，重傷保命/);
  assert.ok(app.innerHTML.includes(person.name), 'sect history resolves the rescued disciple name');
});

test('sect chronicle renders events 110/111 with the native pet and owner segment order', async () => {
  const fixture = createGame('靈寵記事順序測試宗門');
  const owner = fixture.disciples[0];
  const pet = fixture.disciples[1];
  fixture.nativeHistoryEvents = [
    {
      eventId: 110,
      relatedPersonId: owner.id,
      payload: [110, owner.id],
      nativeYear: 8,
      nativeYearKnown: true,
      season: '第 8 年 3 月下旬',
    },
    {
      eventId: 111,
      relatedPersonId: owner.id,
      payload: [111, pet.id, owner.id],
      nativeYear: 8,
      nativeYearKnown: true,
      season: '第 8 年 3 月下旬',
    },
  ];
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

  assert.match(app.innerHTML, /<h2>靈寵尋髓與化形記事<\/h2>/);
  assert.match(app.innerHTML, /data-native-sect-history="110"/);
  assert.match(app.innerHTML, /data-native-sect-history="111"/);
  const visibleText = app.innerHTML.replace(/<[^>]+>/g, '');
  assert.ok(visibleText.includes(`第8年 ${owner.name}的靈寵為其尋到了萬年靈髓，${owner.name}的突破率增加20%`));
  assert.ok(visibleText.includes(`第8年 ${pet.name}為${pet.name}尋到了萬年靈髓，${owner.name}的突破率增加20%`));
});

test('event 112 pet transformation renders native-year segments in disciple and sect histories', async () => {
  const previousSaved = saved;
  try {
    const fixture = createGame('靈寵化形記事驗收宗門');
    const owner = fixture.disciples[0];
    const pet = fixture.disciples[1];
    owner.name = '化形主人';
    pet.name = '化形靈寵';
    const validPersonalRecord = {
      eventId: 112,
      relatedPersonId: owner.id,
      payloadOffset: 1,
      payload: [112, owner.id, pet.id],
      nativeInputPayload: [8, 112, owner.id, pet.id],
      nativeTimeValue: null,
      nativeTimeKnown: false,
      nativeYear: 8,
      nativeYearKnown: true,
      season: '第 9 年 1 月上旬',
    };
    owner.nativeHistoryEvents = [validPersonalRecord];
    fixture.nativeHistoryEvents = [
      {
        eventId: 112,
        relatedPersonId: owner.id,
        payload: [112, owner.id, pet.id],
        nativeYear: 8,
        nativeYearKnown: true,
        season: '第 9 年 1 月上旬',
      },
    ];
    assert.equal(isValidGameSave(fixture), true, 'the fixture uses the persisted native history shape');
    saved = JSON.stringify(fixture);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(owner.id) } }) } });

    assert.equal((app.innerHTML.match(/data-native-person-history="112"/g) ?? []).length, 1);
    assert.ok(app.innerHTML.includes(
      `<code>event0 + native-year(8) + event1 + name{${owner.id}} + eventt1120 + name{${pet.id}}</code>`,
    ));
    assert.match(app.innerHTML, /第8年 化形主人的靈寵成功化形為化形靈寵/);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });
    assert.match(app.innerHTML, /<h2>靈寵尋髓與化形記事<\/h2>/);
    const article = app.innerHTML.match(/<article class="native-chronicle-entry" data-native-sect-history="112">([\s\S]*?)<\/article>/)?.[1] ?? '';
    assert.match(article, /data-native-history-segment="0">第8年 <\/span>/);
    assert.match(article, /data-native-history-segment="1">化形主人<\/span>/);
    assert.match(article, /data-native-history-segment="2">的靈寵成功化形為<\/span>/);
    assert.match(article, /data-native-history-segment="3">化形靈寵<\/span>/);
  } finally {
    saved = previousSaved;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
  }
});

test('event 115 pet jealousy renders all seven native sect-history segments', async () => {
  const previousSaved = saved;
  try {
    const fixture = createGame('靈寵記事驗收宗門');
    const pet = fixture.disciples[1];
    const partner = fixture.disciples[2];
    pet.name = '記事靈寵';
    partner.name = '記事道侶';
    partner.nativeHistoryEvents = [{
      eventId: 115,
      relatedPersonId: partner.id,
      payloadOffset: 1,
      payload: [115, pet.id, partner.id],
      nativeInputPayload: [8, 115, pet.id, partner.id],
      nativeTimeValue: null,
      nativeTimeKnown: false,
      nativeYear: 8,
      nativeYearKnown: true,
      season: '第 9 年 1 月上旬',
    }];
    fixture.nativeHistoryEvents = [{
      eventId: 115,
      relatedPersonId: partner.id,
      payload: [115, pet.id, partner.id],
      nativeYear: 8,
      nativeYearKnown: true,
      season: '第 9 年 1 月上旬',
    }];
    assert.equal(isValidGameSave(fixture), true, 'the fixture uses the persisted sect-history shape');
    saved = JSON.stringify(fixture);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

    assert.match(app.innerHTML, /<h2>靈寵相關記事<\/h2>/);
    const article = app.innerHTML.match(/<article class="native-chronicle-entry" data-native-sect-history="115">([\s\S]*?)<\/article>/)?.[1] ?? '';
    assert.match(article, /data-native-history-segment="0">第8年 <\/span>/);
    assert.match(article, /data-native-history-segment="1">記事靈寵<\/span>/);
    assert.match(article, /data-native-history-segment="2">似乎對主人的道侶心懷妒忌，<\/span>/);
    assert.match(article, /data-native-history-segment="3">記事道侶<\/span>/);
    assert.match(article, /data-native-history-segment="4">因<\/span>/);
    assert.match(article, /data-native-history-segment="5">記事靈寵<\/span>/);
    assert.match(article, /data-native-history-segment="6">而受了傷<\/span>/);
  } finally {
    saved = previousSaved;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
  }
});

test('sect chronicle shows combat victory event 1 target and every native reward pair', async () => {
  const fixture = createGame('討伐勝利記事測試宗門');
  fixture.nativeHistoryEvents = [{
    eventId: 1,
    relatedTargetIndex: 0,
    payload: [1, 0, 0, 100, 1, 10, 2, 100, 10, 100],
    nativeYear: 8,
    nativeYearKnown: true,
    season: '第 9 年 1 月上旬',
  }];
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

  assert.match(app.innerHTML, /data-native-sect-history="1"/);
  assert.match(app.innerHTML, /<h2>討伐勝利與戰利品<\/h2>/);
  assert.ok(app.innerHTML.includes('第8年 前往宗門周邊討伐的隊伍成功了，帶回了靈石X100 庇護民眾X10 月下草X100 青玉X100 '),
    'the chronicle renders the complete native-order event sentence and every reward pair');
  assert.match(app.innerHTML, /事件 1 文字依原生 history\.re 分段重建，戰利品格式為「資源X數量 」並保留零數量項。原版歷史頁的換行與版面尚未核對。/);
  assert.doesNotMatch(app.innerHTML, /完整原生分段與獎勵標點仍待反組譯/);
});

test('sect chronicle displays event-12 cached native year when local calendar has rolled ahead', async () => {
  const fixture = createGame('年份快取記事顯示測試宗門');
  const person = fixture.disciples[0];
  const book = fixture.techniques[0];
  fixture.seasonCount = 260;
  fixture.year = 8;
  fixture.month = 3;
  fixture.xun = 3;
  fixture.season = 0;
  fixture.nativeHistoryEvents = [{
    eventId: 12,
    relatedPersonId: person.id,
    bookId: book.id,
    payload: [12, person.id, book.id],
    season: '第 8 年 3 月下旬',
    nativeYear: 7,
    nativeYearKnown: true,
  }];
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

  assert.match(app.innerHTML, /<h2>典籍撰成記錄<\/h2>/);
  assert.match(app.innerHTML, /本機推演日期・第 8 年 3 月下旬/);
  assert.match(app.innerHTML, /<span>第7年 <\/span>/);
  assert.ok(app.innerHTML.includes(person.name));
  assert.ok(app.innerHTML.includes(book.name));
});

test('sect chronicle renders related-death events 47/48/49 with native five-segment order', async () => {
  const fixture = createGame('親屬隕落記事測試宗門');
  const deceased = fixture.disciples[0];
  const affected = fixture.disciples[1];
  deceased.name = '青蘅';
  deceased.nativeOnStar = true;
  affected.name = '沈令儀';
  fixture.nativeHistoryEvents = [47, 48, 49].map((eventId) => ({
    eventId,
    relatedPersonId: affected.id,
    relationCode: 3,
    sourcePersonId: deceased.id,
    payload: [eventId, affected.id, 3, deceased.id],
    season: '第 1 年 1 月上旬',
  }));
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

  for (const eventId of [47, 48, 49]) assert.match(app.innerHTML, new RegExp(`data-native-sect-history="${eventId}"`));
  assert.match(app.innerHTML, /<h2>親屬隕落後的宗門記錄<\/h2>/);
  const visibleChronicleText = app.innerHTML.replace(/<[^>]+>/g, '');
  assert.match(visibleChronicleText, /第1年 因道侶青蘅★隕落，沈令儀心境動搖，修為掉落一個小境界/);
  assert.match(visibleChronicleText, /第1年 因道侶青蘅★隕落，沈令儀心境動搖，突破成功率減少10%/);
  assert.match(visibleChronicleText, /第1年 因道侶青蘅★隕落，沈令儀傷心至極後大徹大悟，突破成功率增加30%/);
  assert.match(app.innerHTML, /data-native-history-segment="4">傷心至極後大徹大悟/);
});

test('sect chronicle renders guest-departure events 63/64 with five and seven native segments', async () => {
  const fixture = createGame('客卿擄人記事測試宗門');
  const source = fixture.disciples.find((person) => person.id === 3);
  const target = fixture.disciples.find((person) => person.id === 1);
  source.nativeOnStar = true;
  target.nativeOnStar = true;
  target.alive = false;
  target.leave = true;
  fixture.nativeHistoryEvents = [63, 64].map((eventId) => ({
    eventId,
    relatedPersonId: target.id,
    sourcePersonId: source.id,
    targetPersonId: target.id,
    payload: [eventId, source.id, target.id],
    season: '第 8 年 2 月中旬',
  }));
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

  for (const eventId of [63, 64]) assert.match(app.innerHTML, new RegExp(`data-native-sect-history="${eventId}"`));
  assert.match(app.innerHTML, /<h2>魔修闖山與弟子被擄<\/h2>/);
  const visibleChronicleText = app.innerHTML.replace(/<[^>]+>/g, '');
  assert.match(visibleChronicleText, /第8年 魔修陸知遠突然攜人打上宗門，聲稱宗內弟子季雲岫★為其道侶/);
  assert.match(visibleChronicleText, /第8年 魔修陸知遠突然攜人打上宗門，聲稱宗內弟子季雲岫★為其道侶，要求宗門將之交還與他。護山大陣未能攔住這些人，伏魔隊的弟子因此受了些傷，季雲岫★為其擄走/);
  assert.match(app.innerHTML, /data-native-history-segment="1"[^>]*>陸知遠<\/button>/,
    'the verified info token opens the source disciple');
  assert.match(app.innerHTML, /<span data-native-history-segment="3">季雲岫★<\/span>/,
    'the ordinary name token stays plain text');
  assert.match(app.innerHTML, /data-native-sect-history="64"[\s\S]*?data-native-history-segment="6">為其擄走/);
});

test('sect chronicle renders event-69 return history from its verified three-segment payload', async () => {
  const fixture = createGame('失蹤歸來記事測試宗門');
  const returned = fixture.disciples[0];
  returned.name = '失蹤弟子';
  returned.nativeOnStar = true;
  fixture.nativeHistoryEvents = [{
    eventId: 69,
    relatedPersonId: returned.id,
    payload: [69, returned.id],
    nativeYear: 5,
    nativeYearKnown: true,
    season: '第 8 年 2 月中旬',
  }];
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

  assert.match(app.innerHTML, /data-native-sect-history="69"/);
  assert.match(app.innerHTML, /<h2>離宗弟子失蹤歸來<\/h2>/);
  const article = app.innerHTML.match(/<article class="native-chronicle-entry" data-native-sect-history="69">([\s\S]*?)<\/article>/)?.[1] ?? '';
  assert.match(article, /data-native-history-segment="0">第5年 /);
  assert.match(article, /data-native-history-segment="1">失蹤弟子★/);
  assert.match(article, /data-native-history-segment="2">失蹤多年之後，突然又回到了宗門。無人知道其這些年經歷了什麼/);
});

test('disciple detail renders the complete native event-69 personal return history', async () => {
  const fixture = createGame('失蹤歸來個人記事測試宗門');
  const returned = fixture.disciples[0];
  returned.nativeHistoryEvents = [{
    eventId: 69,
    payloadOffset: 1,
    payload: [69],
    nativeInputPayload: [5, 69],
    nativeYear: 5,
    nativeYearKnown: true,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 8 年 2 月中旬',
  }];
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(returned.id) } }) } });

  assert.match(app.innerHTML, /data-native-person-history="69"/);
  assert.match(app.innerHTML, /第5年 失蹤多年之後，突然又回到了宗門。無人知道其這些年經歷了什麼/);
  assert.match(app.innerHTML, /事件日・第 8 年 2 月中旬；年份取自原生快取/);
});

test('sect chronicle renders event-70 return history from its verified five-segment payload', async () => {
  const fixture = createGame('魔域尋回記事測試宗門');
  const candidate = fixture.disciples[0];
  const returned = fixture.disciples[1];
  candidate.name = '尋回弟子';
  returned.name = '失蹤弟子';
  returned.nativeOnStar = true;
  fixture.nativeHistoryEvents = [{
    eventId: 70,
    relatedPersonId: candidate.id,
    sourcePersonId: returned.id,
    payload: [70, candidate.id, returned.id],
    nativeYear: 5,
    nativeYearKnown: true,
    season: '第 8 年 2 月中旬',
  }];
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

  assert.match(app.innerHTML, /data-native-sect-history="70"/);
  assert.match(app.innerHTML, /<h2>魔域尋回失蹤弟子<\/h2>/);
  const article = app.innerHTML.match(/<article class="native-chronicle-entry" data-native-sect-history="70">([\s\S]*?)<\/article>/)?.[1] ?? '';
  assert.match(article, /data-native-history-segment="0">第5年 /);
  assert.match(article, /data-native-history-segment="1">尋回弟子/);
  assert.match(article, /data-native-history-segment="2">竟在魔域遇到了宗門失踪已久的弟子/);
  assert.match(article, /data-native-history-segment="3">失蹤弟子★/);
  assert.match(article, /data-native-history-segment="4">並將之帶回/);
});

test('sect chronicle renders event-59 guest compensation history from its six-field payload', async () => {
  const fixture = createGame('客卿糾紛記事測試宗門');
  const source = fixture.disciples[0];
  const target = fixture.disciples[1];
  source.name = '雲青';
  source.nativeOnStar = true;
  target.name = '玄機';
  target.nativeOnStar = true;
  fixture.nativeHistoryEvents = [{
    eventId: 59,
    relatedPersonId: target.id,
    sourcePersonId: source.id,
    targetPersonId: target.id,
    compensationAmount: 100,
    compensationDisplayFlag: 1,
    payload: [59, 4, source.id, target.id, 100, 1],
    season: '第 2 年 1 月上旬',
  }];
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

  assert.match(app.innerHTML, /data-native-sect-history="59"/);
  assert.match(app.innerHTML, /<h2>客卿關係糾紛<\/h2>/);
  const visibleChronicleText = app.innerHTML.replace(/<[^>]+>/g, '');
  assert.match(visibleChronicleText, /第2年 出身 妙音門的雲青打上山門，聲稱玄機★/);
  assert.match(visibleChronicleText, /不得不賠償了對方100萬靈石/);
  assert.match(app.innerHTML, /data-native-history-segment="1"[^>]*>雲青<\/button>/,
    'the verified info token opens the source disciple');
  assert.match(app.innerHTML, /<span data-native-history-segment="3">玄機★<\/span>/,
    'the ordinary name token stays plain text');
});

test('sect chronicle renders event-54 guest conflict with native name and info behavior', async () => {
  const fixture = createGame('訪客衝突記事測試宗門');
  const target = fixture.disciples[0];
  const guest = fixture.disciples[1];
  target.nativeNameParts = { namel: '陸', namef: '知遠' };
  target.nativeOnStar = true;
  guest.nativeNameParts = { namel: '雲', namef: '青' };
  guest.nativeOnStar = true;
  fixture.nativeHistoryEvents = [{
    eventId: 54,
    relatedPersonId: guest.id,
    sourcePersonId: target.id,
    fami: 5,
    payload: [54, target.id, 5, guest.id],
    nativeYear: 8,
    nativeYearKnown: true,
    season: '第 9 年 1 月上旬',
  }];
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

  assert.match(app.innerHTML, /data-native-sect-history="54"/);
  assert.match(app.innerHTML, /<h2>訪客搶奪秘境機緣<\/h2>/);
  const article = app.innerHTML.match(/<article class="native-chronicle-entry" data-native-sect-history="54">([\s\S]*?)<\/article>/)?.[1] ?? '';
  assert.match(article, /data-native-history-segment="0">第8年 /);
  assert.match(article, /data-native-history-segment="1">陸知遠★<\/span>/);
  assert.match(article, /data-native-history-segment="2">在搶奪秘境機緣時和萬劍山的<\/span>/);
  assert.match(article, /data-native-history-segment="3"[^>]*>雲青<\/button>/,
    'the verified info token opens the guest disciple');
  assert.match(article, /data-native-history-segment="4">發生衝突，兩人結下了仇怨<\/span>/);
});

test('sect chronicle renders event-60 guest demonic-fall history from the pre-change family payload', async () => {
  const previousSaved = saved;
  try {
    const fixture = createGame('客卿墮魔記事測試宗門');
    const guest = fixture.disciples[0];
    guest.name = '客卿甲';
    guest.nativeOnStar = true;
    fixture.nativeHistoryEvents = [{
      eventId: 60,
      relatedPersonId: guest.id,
      fami: 4,
      payload: [60, 4, guest.id],
      nativeYear: 7,
      nativeYearKnown: true,
      season: '第 8 年 2 月中旬',
    }];
    saved = JSON.stringify(fixture);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

    assert.match(app.innerHTML, /data-native-sect-history="60"/);
    assert.match(app.innerHTML, /<h2>客卿墮為魔修<\/h2>/);
    const article = app.innerHTML.match(/<article class="native-chronicle-entry" data-native-sect-history="60">([\s\S]*?)<\/article>/)?.[1] ?? '';
    assert.match(article, /data-native-history-segment="0">第7年 出身 妙音門的<\/span>/);
    assert.match(article, /data-native-history-segment="1"[^>]*>客卿甲<\/button>/,
      'the info token opens the guest and omits the name-star suffix');
    assert.match(article, /data-native-history-segment="2">無法突破心魔，墮為魔修，正氣盟發布了他的懸賞令<\/span>/);
    assert.doesNotMatch(article, /客卿甲★/);
  } finally {
    saved = previousSaved;
  }
});

test('sect chronicle renders event-56 injury history in native token order', async () => {
  const previousSaved = saved;
  try {
    const fixture = createGame('事件56宗門記事測試宗門');
    const victim = fixture.disciples[0];
    const attacker = fixture.disciples[1];
    victim.name = '受害客卿';
    victim.nativeOnStar = true;
    attacker.name = '設局弟子';
    attacker.nativeOnStar = true;
    fixture.nativeHistoryEvents = [{
      eventId: 56,
      relatedPersonId: victim.id,
      targetPersonId: victim.id,
      sourcePersonId: attacker.id,
      fami: 4,
      payload: [56, victim.id, 4, attacker.id],
      nativeYear: 7,
      nativeYearKnown: true,
      season: '第 8 年 2 月中旬',
    }];
    saved = JSON.stringify(fixture);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

    assert.match(app.innerHTML, /data-native-sect-history="56"/);
    assert.match(app.innerHTML, /<h2>客卿遭設計陷害<\/h2>/);
    const article = app.innerHTML.match(/<article class="native-chronicle-entry" data-native-sect-history="56">([\s\S]*?)<\/article>/)?.[1] ?? '';
    assert.match(article, /data-native-history-segment="0">第7年 <\/span>/);
    assert.match(article, /<span data-native-history-segment="1">受害客卿★<\/span>/);
    assert.match(article, /data-native-history-segment="2">被出身 妙音門的<\/span>/);
    assert.match(article, /data-native-history-segment="3"[^>]*>設局弟子<\/button>/,
      'the attacker info token omits the name-star suffix');
    assert.match(article, /data-native-history-segment="4">設計陷害，身受重傷<\/span>/);
  } finally {
    saved = previousSaved;
  }
});

test('sect chronicle renders breakthrough chance events with person, role, and increase tokens', async () => {
  const previousSaved = saved;
  try {
    const fixture = createGame('頓悟宗門記事測試宗門');
    const person = fixture.disciples[0];
    person.name = '登雲';
    person.nativeOnStar = true;
    fixture.nativeHistoryEvents = [{
      eventId: 29,
      relatedPersonId: person.id,
      nativeYearKnown: true,
      nativeYear: 12,
      nativeJobType: 4,
      breakthroughChanceIncrease: 5,
      payload: [29, person.id, 4, 5],
      season: '第 13 年 1 月上旬',
    }];
    saved = JSON.stringify(fixture);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

    assert.match(app.innerHTML, /原生事件 29／30／31/);
    assert.match(app.innerHTML, /<h2>修煉頓悟與突破機率<\/h2>/);
    const article = app.innerHTML.match(/<article class="native-chronicle-entry" data-native-sect-history="29">([\s\S]*?)<\/article>/)?.[1] ?? '';
    assert.match(article, /data-native-history-segment="0">第<\/span>/);
    assert.match(article, /data-native-history-segment="1">12<\/span>/);
    assert.match(article, /data-native-history-segment="2">年 <\/span>/);
    assert.match(article, /data-native-history-segment="3">登雲★<\/span>/);
    assert.match(article, /data-native-history-segment="4">在<\/span>/);
    assert.match(article, /data-native-history-segment="5">採掘<\/span>/);
    assert.match(article, /時產生了頓悟，突破成功率增加/);
    assert.match(article, /data-native-history-segment="7">5<\/span>/);
    assert.match(article, /data-native-history-segment="8">%<\/span>/);
  } finally {
    saved = previousSaved;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('sect chronicle renders event-58 history as seven native-ordered segments', async () => {
  const previousSaved = saved;
  try {
    const fixture = createGame('事件58宗門記事測試宗門');
    const selectedPerson = fixture.disciples[0];
    const expiringPerson = fixture.disciples[1];
    selectedPerson.name = '心儀客卿';
    selectedPerson.nativeOnStar = true;
    expiringPerson.name = '離宗客卿';
    expiringPerson.nativeOnStar = true;
    fixture.nativeHistoryEvents = [{
      eventId: 58,
      relatedPersonId: selectedPerson.id,
      targetPersonId: selectedPerson.id,
      sourcePersonId: expiringPerson.id,
      fami: 4,
      payload: [58, selectedPerson.id, 4, expiringPerson.id],
      nativeYear: 7,
      nativeYearKnown: true,
      season: '第 8 年 2 月中旬',
    }];
    saved = JSON.stringify(fixture);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

    assert.match(app.innerHTML, /data-native-sect-history="58"/);
    assert.match(app.innerHTML, /<h2>客卿情深而無果<\/h2>/);
    const article = app.innerHTML.match(/<article class="native-chronicle-entry" data-native-sect-history="58">([\s\S]*?)<\/article>/)?.[1] ?? '';
    assert.match(article, /data-native-history-segment="0">第7年 <\/span>/);
    assert.match(article, /data-native-history-segment="1">心儀客卿★<\/span>/);
    assert.match(article, /data-native-history-segment="2">對妙音門的<\/span>/);
    assert.match(article, /data-native-history-segment="3"[^>]*>離宗客卿<\/button>/,
      'the expiring-person info token omits the name-star suffix');
    assert.match(article, /data-native-history-segment="4">一往情深，奈何落花有意流水無情，<\/span>/);
    assert.match(article, /data-native-history-segment="5">心儀客卿★<\/span>/,
      'the native formatter repeats the selected-person name');
    assert.match(article, /data-native-history-segment="6">黯然神傷，突破率降低5%<\/span>/);
  } finally {
    saved = previousSaved;
  }
});

test('sect chronicle renders event-83 history with seven segments and an explicit unknown W22 name', async () => {
  const previousSaved = saved;
  try {
    const fixture = createGame('事件83宗門記事測試宗門');
    const source = fixture.disciples[0];
    source.namel = '白';
    source.namef = '露';
    source.nativeOnStar = true;
    const rawReference = -0x80000000;
    fixture.nativeHistoryEvents = [{
      eventId: 83,
      relatedPersonId: source.id,
      payload: [83, source.id, rawReference],
      nativeNameReferenceValueKnown: false,
      nativeOpaqueNameReference: {
        sourceRegister: 'W22',
        preferredSlotVa: '0x1e34008',
        valueKnown: false,
        surrogateValue: rawReference,
      },
      nativeYear: 20,
      nativeYearKnown: true,
      season: '第 21 年 1 月上旬',
    }];
    saved = JSON.stringify(fixture);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

    const article = app.innerHTML.match(/<article class="native-chronicle-entry" data-native-sect-history="83">([\s\S]*?)<\/article>/)?.[1] ?? '';
    assert.ok(article, 'event 83 is rendered in the sect chronicle');
    assert.match(article, /data-native-history-segment="0">第20年 /);
    assert.match(article, /data-native-history-segment="1">白露★<\/span>/);
    assert.match(article, /data-native-history-segment="2">在<\/span>/);
    assert.match(article, /data-native-history-segment="3"><\/span>/);
    assert.match(article, /data-native-history-segment="4">和別人結為道侶後，輾轉反側，日夜煎熬，終成心魔。竟突有一日擄走了<\/span>/);
    assert.match(article, /data-native-history-segment="5"><\/span>/);
    assert.match(article, /data-native-history-segment="6">，遁入魔域，不知所蹤<\/span>/);
    assert.match(app.innerHTML, /原生事件 83/);
    assert.match(app.innerHTML, /W22 人名索引受 ASLR 影響而未知/);
  } finally {
    saved = previousSaved;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('sect chronicle renders event-143/144 replacement-spouse entries from five verified segments', async () => {
  const previousSaved = saved;
  try {
    const fixture = createGame('道侶替身記事測試宗門');
    const [candidate, source] = fixture.disciples;
    Object.assign(candidate, { namel: '白', namef: '露', nativeOnStar: true });
    Object.assign(source, { namel: '青', namef: '蘅' });
    fixture.nativeHistoryEvents = [143, 144].map((eventId, index) => ({
      eventId,
      relatedPersonId: candidate.id,
      payload: [eventId, candidate.id, source.id],
      nativeYear: 20 + index,
      nativeYearKnown: true,
      season: `第${21 + index}年 1月上旬`,
    }));
    saved = JSON.stringify(fixture);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

    assert.match(app.innerHTML, /原生事件 143／144/);
    assert.match(app.innerHTML, /<h2>道侶替身與反目<\/h2>/);
    for (const eventId of [143, 144]) {
      const article = app.innerHTML.match(new RegExp(`<article class="native-chronicle-entry" data-native-sect-history="${eventId}">([\\s\\S]*?)<\\/article>`))?.[1] ?? '';
      assert.ok(article, `event ${eventId} is rendered`);
      assert.match(article, /data-native-history-segment="0">第2[01]年 /);
      assert.match(article, new RegExp(`data-person-id="${candidate.id}"[^>]*data-native-history-segment="1"[^>]*>白露★<\\/button>`));
      assert.match(article, /data-native-history-segment="2">被<\/span>/);
      assert.match(article, new RegExp(`data-person-id="${source.id}"[^>]*data-native-history-segment="3"[^>]*>青蘅<\\/button>`));
    }
    assert.match(app.innerHTML, /亡妻的替身/);
    assert.match(app.innerHTML, /亡夫的替身/);
  } finally {
    saved = previousSaved;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('sect chronicle renders event-148 discovery and pact-breaking history from native payload order', async () => {
  const previousSaved = saved;
  try {
    const fixture = createGame('道侶斷契記事測試宗門');
    const [source, candidate] = fixture.disciples;
    Object.assign(source, { namel: '白', namef: '露', nativeOnStar: true });
    Object.assign(candidate, { namel: '青', namef: '蘅' });
    fixture.nativeHistoryEvents = [{
      eventId: 148,
      relatedPersonId: source.id,
      sourcePersonId: source.id,
      candidatePersonId: candidate.id,
      payload: [148, source.id, candidate.id],
      nativeYear: 23,
      nativeYearKnown: true,
      season: '第24年 1月上旬',
    }];
    saved = JSON.stringify(fixture);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

    const article = app.innerHTML.match(/<article class="native-chronicle-entry" data-native-sect-history="148">([\s\S]*?)<\/article>/)?.[1] ?? '';
    assert.ok(article, 'event 148 is rendered in the sect chronicle');
    assert.match(article, /data-native-history-segment="0">第23年 /);
    assert.match(article, new RegExp(`data-person-id="${source.id}"[^>]*data-native-history-segment="1"[^>]*>白露★<\\/button>`));
    assert.match(article, /data-native-history-segment="2">發現<\/span>/);
    assert.match(article, new RegExp(`data-person-id="${candidate.id}"[^>]*data-native-history-segment="3"[^>]*>青蘅<\\/button>`));
    assert.match(article, /多年來的溫柔小意都只是在將其當做替身，憤懣至極，怒而斬斷道侶契約/);
    assert.match(app.innerHTML, /<h2>道侶替身與斷契<\/h2>/);
  } finally {
    saved = previousSaved;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('sect chronicle renders event-145/146 proposal outcomes from five verified segments', async () => {
  const previousSaved = saved;
  try {
    const fixture = createGame('道侶提議記事測試宗門');
    const [first, second] = fixture.disciples;
    Object.assign(first, { namel: '白', namef: '露', nativeOnStar: true });
    Object.assign(second, { namel: '青', namef: '蘅' });
    fixture.nativeHistoryEvents = [145, 146].map((eventId, index) => ({
      eventId,
      relatedPersonId: first.id,
      payload: [eventId, first.id, second.id],
      nativeYear: 22 + index,
      nativeYearKnown: true,
      season: `第${23 + index}年 1月上旬`,
    }));
    saved = JSON.stringify(fixture);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

    assert.match(app.innerHTML, /原生事件 145／146/);
    assert.match(app.innerHTML, /<h2>結為道侶與掌門拒絕<\/h2>/);
    for (const eventId of [145, 146]) {
      const article = app.innerHTML.match(new RegExp(`<article class="native-chronicle-entry" data-native-sect-history="${eventId}">([\\s\\S]*?)<\\/article>`))?.[1] ?? '';
      assert.ok(article, `event ${eventId} is rendered`);
      assert.match(article, /data-native-history-segment="0">第2[23]年 /);
      assert.match(article, new RegExp(`data-person-id="${first.id}"[^>]*data-native-history-segment="1"[^>]*>白露★<\\/button>`));
      assert.match(article, /data-native-history-segment="2">被<\/span>/);
      assert.match(article, new RegExp(`data-person-id="${second.id}"[^>]*data-native-history-segment="3"[^>]*>青蘅<\\/button>`));
    }
    assert.match(app.innerHTML, /於是兩人結為了道侶/);
    assert.match(app.innerHTML, /掌門阻止了他們結為道侶的請求/);
  } finally {
    saved = previousSaved;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('sect chronicle renders event-52 acceptance using the captured year and native info/name segments', async () => {
  const fixture = createGame('接納拜師記事測試宗門');
  const caller = fixture.disciples[0];
  const created = fixture.disciples[1];
  caller.namel = '青';
  caller.namef = '蘅';
  caller.nativeOnStar = true;
  created.namel = '少';
  created.namef = '年';
  created.nativeOnStar = true;
  fixture.nativeHistoryEvents = [{
    eventId: 52,
    relatedPersonId: caller.id,
    payload: [52, caller.id, created.id],
    season: '第 8 年 3 月下旬',
    nativeYear: 7,
    nativeYearKnown: true,
  }];
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

  assert.match(app.innerHTML, /data-native-sect-history="52"/);
  assert.match(app.innerHTML, /<h2>掌門接納少年拜入<\/h2>/);
  assert.match(app.innerHTML, /data-native-history-segment="0">第7年 名叫<\/span>/);
  assert.match(app.innerHTML, /data-native-history-segment="1"[^>]*>少年<\/button>/,
    'the info token omits the star suffix');
  assert.match(app.innerHTML, /data-native-history-segment="3">青蘅★<\/span>/,
    'the name token preserves the native star suffix');
  assert.match(app.innerHTML, /的恩惠，拜入了他的門下/);
});

test('sect chronicle renders event-53 rejection using the captured year and native name segments', async () => {
  const fixture = createGame('拒絕拜師記事測試宗門');
  const caller = fixture.disciples[0];
  const created = fixture.disciples[1];
  caller.namel = '青';
  caller.namef = '蘅';
  caller.nativeOnStar = true;
  created.namel = '少';
  created.namef = '年';
  created.nativeOnStar = true;
  fixture.nativeHistoryEvents = [{
    eventId: 53,
    relatedPersonId: caller.id,
    payload: [53, caller.id, created.id],
    season: '第 8 年 3 月下旬',
    nativeYear: 7,
    nativeYearKnown: true,
  }];
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

  assert.match(app.innerHTML, /data-native-sect-history="53"/);
  assert.match(app.innerHTML, /<h2>掌門拒絕少年拜入<\/h2>/);
  assert.match(app.innerHTML, /data-native-history-segment="0">第7年 名叫<\/span>/);
  assert.match(app.innerHTML, /data-native-history-segment="1"[^>]*>少年<\/button>/,
    'the info token omits the star suffix');
  assert.match(app.innerHTML, /data-native-history-segment="3">青蘅★<\/span>/,
    'the name token preserves the native star suffix');
  assert.match(app.innerHTML, /的恩惠，希望拜入他的門下，掌門趕走了他/);
});

test('sect chronicle renders both native expulsion outcomes 105/106 with their names', async () => {
  const fixture = createGame('逐出宗門記事測試');
  const tearful = fixture.disciples[0];
  const resentful = fixture.disciples[1];
  tearful.name = '林青';
  resentful.name = '沈令儀';
  fixture.nativeHistoryEvents = [
    { eventId: 105, relatedPersonId: tearful.id, payload: [105, tearful.id], season: '第 1 年 1 月上旬' },
    { eventId: 106, relatedPersonId: resentful.id, payload: [106, resentful.id], season: '第 1 年 1 月上旬' },
  ];
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });

  assert.match(app.innerHTML, /data-native-sect-history="105"/);
  assert.match(app.innerHTML, /data-native-sect-history="106"/);
  assert.match(app.innerHTML, /林青.*被掌門逐出師門。他痛哭流涕，一步三回頭的下了山/);
  assert.match(app.innerHTML, /沈令儀.*被掌門逐出師門。他離去前一言不發，眼神中似有恨意/);
});

test('live event-14 detail initializes an empty equipment name once and persists it', async (t) => {
  const previousIndexedDB = globalThis.indexedDB;
  const previousSaved = saved;
  const rangeCalls = [];
  const sequence = [2, 3];
  const rngSource = Object.assign(() => 0, {
    rangeInt(min, max) {
      rangeCalls.push([min, max]);
      if (min === 0 && max === 93) return sequence.shift();
      return min;
    },
  });
  const restoreRng = setNativeUnityRandomSource(rngSource);
  t.after(() => {
    restoreRng();
    globalThis.indexedDB = previousIndexedDB;
    saved = previousSaved;
  });

  globalThis.indexedDB = undefined;
  const fixture = createGame('門派大比法器名稱測試');
  fixture.equipment[0] = {
    ...fixture.equipment[0],
    id: 42,
    nativeId: 42,
    categoryId: 2,
    nativeType1: 0,
    subtypeId: 0,
    level: 6,
    nativeName: '',
    nativeNameKnown: false,
    name: '原生法器 #42',
    soulname: '',
  };
  fixture.disciples[0].nativeHistoryEvents.push({
    eventId: 14,
    equipmentCategoryId: 2,
    equipmentId: 42,
    masterPersonId: fixture.disciples[0].id,
    candidateAge: 17,
    payloadOffset: 1,
    payload: [14, 2, 42, fixture.disciples[0].id, 17],
    nativeInputPayload: [3, 14, 2, 42, fixture.disciples[0].id, 17],
    nativeYear: 3,
    nativeYearKnown: true,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第3年',
  });
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: '1' } }) } });

  assert.match(app.innerHTML, /從門派大比脫穎而出，獲得法寶/);
  assert.match(app.innerHTML, /地階靴·花雪/);
  assert.equal(rangeCalls.filter(([min, max]) => min === 0 && max === 93).length, 2,
    'native initname consumes exactly two int Range calls');
  const persisted = JSON.parse(saved).equipment[0];
  assert.equal(persisted._name, '地階靴·花雪');
  assert.equal(persisted.nativeName, '地階靴·花雪');
  assert.equal(persisted.soulname, '雪');

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: '1' } }) } });
  assert.equal(rangeCalls.filter(([min, max]) => min === 0 && max === 93).length, 2,
    'rerender uses the saved equipment name without another draw');
});

test('disciple detail renders event 125 using the native relation and person-name tokens', async () => {
  const fixture = createGame('逐出記事分段顯示宗門');
  const subject = fixture.disciples[0];
  const source = fixture.disciples[1];
  subject.nativeHistoryEvents = [{
    eventId: 125,
    relationCode: 3,
    sourcePersonId: source.id,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 1 年 1 月上旬',
  }];
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(subject.id) } }) } });

  assert.match(app.innerHTML, /eventt1250 \+ relation3 \+ name\{2\} \+ eventt1251/);
  assert.match(app.innerHTML, new RegExp(`因道侶${source.name}被逐出師門，心境動搖，突破成功率-5%`));
  assert.match(app.innerHTML, /事件日・第 1 年 1 月上旬；年份未知/);
});

test('disciple detail renders confirmed death and departure relationship-history branches', async () => {
  const fixture = createGame('親友生死記事顯示測試宗門');
  const subject = fixture.disciples[0];
  const source = fixture.disciples[1];
  source.name = '青蘅';
  source.nativeOnStar = true;
  const expected = new Map([
    [47, '因道侶青蘅★隕落，心境動搖，修為掉落一個小境界'],
    [48, '因道侶青蘅★隕落，心境動搖，突破成功率減少10%'],
    [49, '因道侶青蘅★隕落，傷心至極後大徹大悟，突破成功率增加30%'],
    [68, '因道侶青蘅★不知所踪，心境動搖，突破成功率-10%'],
  ]);
  for (const [eventId, phrase] of expected) {
    subject.nativeHistoryEvents = [{
      eventId,
      relationCode: 3,
      sourcePersonId: source.id,
      nativeTimeValue: null,
      nativeTimeKnown: false,
      season: '第 1 年 1 月上旬',
    }];
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(subject.id) } }) } });

    assert.match(app.innerHTML, new RegExp(`data-native-person-history="${eventId}"`));
    assert.match(app.innerHTML, new RegExp(`name\\{${source.id}\\}`));
    assert.match(app.innerHTML, new RegExp(phrase));
    assert.match(app.innerHTML, /事件日・第 1 年 1 月上旬；年份未知/);
  }
});

test('disciple detail renders the confirmed native event-2 death history with local-year provenance', async () => {
  const fixture = createGame('死亡事件記事顯示測試宗門');
  const subject = fixture.disciples[0];
  subject.nativeHistoryEvents = [{
    eventId: 2,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 4 年 2 月中旬',
  }];
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(subject.id) } }) } });

  assert.match(app.innerHTML, /data-native-person-history="2"/);
  assert.match(app.innerHTML, /第4年 在和魔修的戰鬥中受傷過重，不幸隕落/);
  assert.match(app.innerHTML, /事件日・第 4 年 2 月中旬；年份取自本機事件日/);
});

test('disciple detail exposes the localized name and help for the positive-event trait', async () => {
  const before = saved;
  try {
    const fixture = createGame('氣運之子特質提示測試宗門');
    const person = fixture.disciples[0];
    person.tags = [4];
    saved = JSON.stringify(fixture);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(person.id) } }) } });

    assert.match(app.innerHTML, /<span class="trait-chip" title="容易觸發正面的修煉事件">氣運之子<\/span>/);
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('disciple detail and chronicle render native legacy and death-fly history with resolved names', async () => {
  const fixture = createGame('傳承記事顯示測試宗門');
  const subject = fixture.disciples[0];
  const heir = fixture.disciples[1];
  heir.name = '青蘅';
  heir.nativeOnStar = true;
  fixture.nativeLegacyRecords = [{
    id: 77,
    name: '金拂塵法',
    cond: {
      c0: [1, 1], c1: Array(8).fill(1), c2: Array(8).fill(1),
      c3: Array(9).fill(1), c4: Array(6).fill(1),
    },
    effect: Array(11).fill(0),
  }];
  subject.nativeHistoryEvents = [
    {
      eventId: 17, heirPersonId: heir.id, legacyId: 77,
      nativeTimeValue: null, nativeTimeKnown: false, season: '第 3 年 4 月上旬',
    },
    {
      eventId: 18, legacyId: 77,
      nativeTimeValue: null, nativeTimeKnown: false, season: '第 3 年 4 月上旬',
    },
  ];
  heir.nativeHistoryEvents = [{
    eventId: 7, sourcePersonId: subject.id, legacyId: 77,
    nativeTimeValue: null, nativeTimeKnown: false, season: '第 3 年 4 月上旬',
  }];
  fixture.nativeHistoryEvents = [
    {
      eventId: 19, relatedPersonId: subject.id, heirPersonId: heir.id,
      payload: [19, subject.id, heir.id], season: '第 3 年 4 月上旬',
    },
    {
      eventId: 20, relatedPersonId: heir.id,
      payload: [20, heir.id], season: '第 3 年 5 月上旬',
    },
    {
      eventId: 74, relatedJobCode: 300,
      payload: [74, 300], season: '第 3 年 6 月中旬',
    },
  ];
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(subject.id) } }) } });

  assert.match(app.innerHTML, /data-native-person-history="17"/);
  assert.match(app.innerHTML, /data-native-person-history="18"/);
  assert.match(app.innerHTML, /第3年 將金拂塵法傳承給了弟子青蘅★/);
  assert.match(app.innerHTML, /第3年 沒有適合接受自己傳承金拂塵法的弟子，傳承斷絕/);
  assert.match(app.innerHTML, /事件日・第 3 年 4 月上旬；年份取自本機事件日/);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(heir.id) } }) } });
  assert.match(app.innerHTML, /data-native-person-history="7"/);
  assert.ok(app.innerHTML.includes(`第3年 獲得了師尊${subject.name}的傳承金拂塵法`));

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });
  assert.match(app.innerHTML, /data-native-sect-history="19"/);
  assert.match(app.innerHTML, /data-native-sect-history="20"/);
  assert.match(app.innerHTML, /data-native-sect-history="74"/);
  const nativeEntryText = (eventId) => {
    const article = app.innerHTML.match(new RegExp(`<article class="native-chronicle-entry" data-native-sect-history="${eventId}">([\\s\\S]*?)<\\/article>`))?.[1] ?? '';
    return article.replace(/<[^>]*>/g, '');
  };
  assert.ok(nativeEntryText(19).includes(`第3年 ${subject.name}的法寶被傳給了他的首徒${heir.name}★`));
  assert.ok(nativeEntryText(20).includes(`第3年 ${heir.name}★沒有弟子，他持有的法寶被送入宗門公庫`));
  assert.ok(nativeEntryText(74).includes('第3年 神藥峰藥田副手的位置空了出來'));
  assert.match(app.innerHTML, /style="color:#FF8D8D">神藥峰藥田副手/);
  assert.match(app.innerHTML, /事件 74 的 payload 與職務解除順序/);
});

test('no-stock longevity prompt uses the native ask and does not contact the store', async () => {
  const fixture = createGame('無延壽丹商店提示測試宗門');
  fixture.nativeAutoSelectMode = NATIVE_AUTOSELECT_MODE.countdown;
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: '1' } }) } });
  assert.match(app.innerHTML, /data-action="use-longevity-pill" data-id="1"(?![^>]*disabled)/);
  assert.match(app.innerHTML, /使用仙靈延壽丹 <span>◇ 0<\/span>/);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'use-longevity-pill', id: '1' } }) } });
  assert.match(app.innerHTML, /data-native-lifespan-pill="no-stock"/);
  assert.match(app.innerHTML, /當前未持有仙靈延寿丹，要前往商店購買嗎？/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-longevity-pill-choice', outcome: 'decline' } }) } });
  assert.equal(JSON.parse(saved).resources.drugs[1], 0);
  assert.equal(JSON.parse(saved).disciples[0].agedrug, 0);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'use-longevity-pill', id: '1' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-longevity-pill-choice', outcome: 'accept' } }) } });
  assert.match(app.innerHTML, /data-native-store-notice="lifespan-pill"/);
  assert.match(app.innerHTML, /showbuyfish／IAP 商品介面/);
  assert.equal(JSON.parse(saved).resources.drugs[1], 0);
  assert.equal(JSON.parse(saved).disciples[0].agedrug, 0);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-store-notice-close' } }) } });
  assert.doesNotMatch(app.innerHTML, /data-native-store-notice="lifespan-pill"/);
});

test('shows a partial event-567 guest as a pending native visit', async () => {
  const fixture = createGame('訪客事件測試宗門');
  const created = createNativeAddayGuest(fixture, fixture.disciples[0], () => 0);
  assert.ok(created);
  fixture.disciples.push(created.person);
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(created.person.id) } }) } });

  assert.match(app.innerHTML, /待處理訪客事件/);
  assert.match(app.innerHTML, /原生訪客事件 567/);
  assert.match(app.innerHTML, /eventtime 360・原生倒數中/);
});

test('shows the recovered event-179 countdown for a guest matched to its benefactor', async () => {
  const fixture = createGame('事件 179 顯示測試宗門');
  const created = createNativeAddayGuest(fixture, fixture.disciples[0], () => 0);
  assert.ok(created);
  Object.assign(created.person, {
    eventNum: NATIVE_ADDAY_GUEST_FOLLOWUP_EVENT,
    eventTime: 360,
    leave: false,
  });
  fixture.disciples.push(created.person);
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(created.person.id) } }) } });

  assert.match(app.innerHTML, /原生事件 179・恩人配對/);
  assert.match(app.innerHTML, /倒數 360 次旬推演/);
});

test('shows a scheduled root.guestevent branch and labels its unresolved expiry', async () => {
  const fixture = createGame('訪客後續事件顯示測試宗門');
  markNativeApprenticeListsKnownForFixture(fixture);
  const source = fixture.disciples[0];
  source.leave = true;
  const created = createNativeAddayGuest(fixture, source, () => 0);
  assert.ok(created);
  Object.assign(created.person, { eventTime: 1, age: 17 });
  fixture.disciples.forEach((person) => { person.age = 17; });
  fixture.disciples.push(created.person);
  fixture.gameSpeedIndex = 0;
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(created.person.id) } }) } });

  const restoreNativeRandom = withNativeRandom(0.05);
  try {
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'next-season' } }) } });
    await new Promise((resolve) => setTimeout(resolve, 600));
    assert.match(toast.textContent, /另排訪客事件 54（1 位）/);
    assert.match(toast.textContent, /到期效果仍未解析/);
    assert.match(app.innerHTML, /原生事件 54・到期效果待解析/);
    assert.match(app.innerHTML, /倒數 702 次旬推演/);
  } finally {
    restoreNativeRandom();
  }
});

test('keeps a generic guestevent expiry visible after its unresolved timer reaches zero', async () => {
  const fixture = createGame('訪客事件到期顯示測試宗門');
  markNativeApprenticeListsKnownForFixture(fixture);
  const source = fixture.disciples[0];
  const created = createNativeAddayGuest(fixture, source, () => 0);
  assert.ok(created);
  Object.assign(created.person, { eventNum: 54, eventTime: 1, age: 17 });
  fixture.disciples.forEach((person) => { person.age = 17; });
  fixture.disciples.push(created.person);
  fixture.gameSpeedIndex = 0;
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(created.person.id) } }) } });

  const restoreNativeRandom = withNativeRandom(0.99);
  try {
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'next-season' } }) } });
    await new Promise((resolve) => setTimeout(resolve, 600));
    assert.match(toast.textContent, /訪客事件到期、效果待解析：54（1 位）/);
    assert.match(app.innerHTML, /原生事件 54・到期效果待解析/);
    assert.match(app.innerHTML, /已到期・效果待解析/);
  } finally {
    restoreNativeRandom();
  }
});

test('event 57 expiry re-enters root.guestevent and clears the old event when no follow-up is selected', async () => {
  const fixture = createGame('事件 57 家族門檻顯示測試宗門');
  markNativeApprenticeListsKnownForFixture(fixture);
  const source = fixture.disciples[0];
  const created = createNativeAddayGuest(fixture, source, () => 0);
  assert.ok(created);
  Object.assign(created.person, { eventNum: 57, eventTime: 1, age: 17, fami: 4, leave: false });
  fixture.disciples.forEach((person) => { person.age = 17; });
  fixture.disciples.push(created.person);
  fixture.gameSpeedIndex = 0;
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(created.person.id) } }) } });

  const restoreNativeRandom = withNativeRandom(0.99);
  try {
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'next-season' } }) } });
    await new Promise((resolve) => setTimeout(resolve, 600));
    const advancedGuest = JSON.parse(saved).disciples.find(({ id }) => id === created.person.id);
    assert.equal(advancedGuest.eventNum, 0,
      'root.guestevent clears event 57 when its follow-up selector chooses no event');
    assert.ok(advancedGuest.eventTime > 0, 'the re-entered guestevent stores its new delay');
    assert.doesNotMatch(app.innerHTML, /原生事件 57・客卿後續選擇|已到期・效果待解析/);
  } finally {
    restoreNativeRandom();
  }
});

test('announces the free equipment gift when an event-179 guest visit expires', async () => {
  const fixture = createGame('事件 179 贈裝提示測試宗門');
  markNativeApprenticeListsKnownForFixture(fixture);
  const source = fixture.disciples[0];
  const created = createNativeAddayGuest(fixture, source, () => 0);
  assert.ok(created);
  source.sexCode = created.person.sexCode;
  Object.assign(created.person, {
    eventNum: NATIVE_ADDAY_GUEST_FOLLOWUP_EVENT,
    eventTime: 1,
    leave: false,
  });
  fixture.disciples.push(created.person);
  fixture.gameSpeedIndex = 0;
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  const restoreNativeRandom = withNativeRandom(0.6);
  try {
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'next-season' } }) } });
    await new Promise((resolve) => setTimeout(resolve, 600));

    assert.match(toast.textContent, /原生事件 179 配對到期/);
    assert.match(toast.textContent, /訪客依原生流程贈送法器/);
  } finally {
    restoreNativeRandom();
  }
});

test('does not report zero event-179 friendships when relationship inputs are unknown', async () => {
  const fixture = createGame('事件 179 關係未知提示測試宗門');
  markNativeApprenticeListsKnownForFixture(fixture);
  const source = fixture.disciples[0];
  const created = createNativeAddayGuest(fixture, source, () => 0);
  assert.ok(created);
  source.sexCode = 3;
  Object.assign(created.person, {
    eventNum: NATIVE_ADDAY_GUEST_FOLLOWUP_EVENT,
    eventTime: 1,
    leave: false,
    nativeRelationshipsKnown: false,
    sexCode: 4,
  });
  fixture.disciples.push(created.person);
  fixture.gameSpeedIndex = 0;
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  const restoreNativeRandom = withNativeRandom(0.6);
  try {
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'next-season' } }) } });
    await new Promise((resolve) => setTimeout(resolve, 600));

    assert.match(toast.textContent, /原生事件 179 配對到期/);
    assert.match(toast.textContent, /關係資料不足，好友結果未確認/);
    assert.match(toast.textContent, /法器贈與與後續排程仍待解析/);
    assert.doesNotMatch(toast.textContent, /新增 0 筆好友/);
    assert.doesNotMatch(toast.textContent, /依原生流程贈送法器/);
  } finally {
    restoreNativeRandom();
  }
});

test('reports event-179 follow-up uncertainty without hiding a completed gift', async () => {
  const fixture = createGame('事件 179 後續未知提示測試宗門');
  markNativeApprenticeListsKnownForFixture(fixture);
  const source = fixture.disciples[0];
  const created = createNativeAddayGuest(fixture, source, () => 0);
  assert.ok(created);
  source.nativeRelationshipsKnown = true;
  source.sexCode = 3;
  source.age = 17;
  Object.assign(created.person, {
    eventNum: NATIVE_ADDAY_GUEST_FOLLOWUP_EVENT,
    eventTime: 1,
    leave: false,
    nativeRelationshipsKnown: true,
    nativeLevelL: 1,
    fami: null,
    age: 17,
  });
  fixture.disciples.push(created.person);
  fixture.gameSpeedIndex = 0;
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  const restoreNativeRandom = withNativeRandom([0.6]);
  try {
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'next-season' } }) } });
    await new Promise((resolve) => setTimeout(resolve, 600));

    assert.match(toast.textContent, /訪客依原生流程贈送法器/);
    assert.match(toast.textContent, /後續事件排程仍待解析/);
    assert.doesNotMatch(toast.textContent, /法器贈與與後續排程仍待解析/);
    assert.doesNotMatch(toast.textContent, /法器贈與仍待解析/);
  } finally {
    restoreNativeRandom();
  }
});

test('shows the recovered death outcome for an expired event-567 guest', async () => {
  const fixture = createGame('訪客記事顯示測試宗門');
  const source = fixture.disciples[0];
  source.alive = false;
  const created = createNativeAddayGuest(fixture, source, () => 0);
  const guest = created.person;
  guest.eventTime = 0;
  guest.leave = false;
  guest.feel = -10;
  const personalHistory = {
    eventId: 571,
    type1: guest.nativeType1,
    targetPersonId: guest.id,
    sourcePersonId: source.id,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 1 年 1 月上旬',
  };
  guest.nativeHistoryEvents.push(personalHistory);
  fixture.nativeHistoryEvents.push({
    eventId: 571,
    relatedPersonId: guest.id,
    type1: guest.nativeType1,
    targetPersonId: guest.id,
    sourcePersonId: source.id,
    payload: [571, guest.nativeType1, guest.id, source.id],
    season: '第 1 年 1 月上旬',
  });
  fixture.disciples.push(guest);
  saved = JSON.stringify(fixture);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(guest.id) } }) } });

  assert.match(app.innerHTML, /來源已亡・心境 -10・原生記事 571/);
});

test('previews a native save before replacing the browser save and then imports it', async (t) => {
  const previousFetch = globalThis.fetch;
  const previousIndexedDB = globalThis.indexedDB;
  const beforePreview = saved;
  let importRequests = 0;
  t.after(async () => {
    globalThis.fetch = previousFetch;
    globalThis.indexedDB = previousIndexedDB;
    saved = beforePreview;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'continue' } }) } });
  });
  const imported = createGame('原生匯入測試');
  const repairedTargetFace = Array(22).fill(0);
  repairedTargetFace[0] = 1;
  repairedTargetFace[1] = 3;
  imported.nativeOrphanPersonFaceVectors = { '1': repairedTargetFace };
  // Simulate the native loadgame sparse-ID repair that the accepted import
  // path must stage before replacing the browser save.
  imported.disciples[0].id = 0;
  imported.sectMasterId = 0;
  const sparseSourceIds = imported.disciples.map(({ id }) => id);
  imported.nativeImportMetadata = {
    sourceBuild: '1.368',
    nativeLoadRepairPlan: {
      status: 'pending',
      build: '1.368/4',
      creatorType: 3,
      creatorLevel: 1,
      maxExistingPersonId: 4,
      sourcePersonIdsInOrder: sparseSourceIds,
      allSourceRowsLive: true,
      missingTargetIds: [1],
      creatorIdsInOrder: [5],
      expectedDictionaryIdsInOrder: [...sparseSourceIds, 1],
      creatorFieldParity: 'partial',
    },
    persons0OrderProvenance: {
      status: 'unknown',
      build: '1.368/4',
      reason: 'person-ids-not-dense-zero-based',
    },
  };
  const restoreImportRng = setNativeUnityRandomSource(
    createNativeUnityRandom([11111103, 68888889, 29999997, 88888887]),
  );
  t.after(restoreImportRng);
  imported.resources.nativeDrugInventoryKnown = false;
  imported.bookWriterId = imported.disciples[0].id;
  imported.disciples[0].nativeBookWriteProgress = 73;
  const archivePersonId = imported.disciples[0].id;
  const archiveSourcePersonId = imported.disciples[1].id;
  const malformedArchiveTags = [2, '原始字串', null, 12.5, 0x80000000];
  imported.disciples[0].tags = [2];
  imported.disciples[0].nativeTagsKnown = false;
  imported.disciples[0].nativeImportedRecord = {
    id: archivePersonId,
    namel: '雲',
    namef: '岫',
    tags: structuredClone(malformedArchiveTags),
  };
  const archive = {
    livepersons_n_value: {
      format: 're-envelope',
      records: [
        {
          id: archivePersonId,
          namel: '雲',
          namef: '岫',
          tags: structuredClone(malformedArchiveTags),
        },
        { id: archiveSourcePersonId, namel: '玄', namef: '松', tags: [2] },
      ],
    },
    persons_n_value: { records: [
      { id: archivePersonId, namel: '雲', namef: '岫' },
      { id: archiveSourcePersonId, namel: '玄', namef: '松' },
    ] },
    deadpersons_n_value: { records: [] },
    persons_log: { records: [
      { re: [archivePersonId, 2, 143, archivePersonId, archiveSourcePersonId] },
      { re: [archivePersonId, 2, 144, archivePersonId, archiveSourcePersonId] },
      { re: [archivePersonId, 1, 97, 1] },
      { re: [archivePersonId, 4, 14, 2, 42, archivePersonId, 17] },
    ] },
    equips2_n_value: {
      records: [{ id: 42, level: 6, type1: 0, _name: '', _owner: -1, untouched: 'keep' }],
      recordEncodings: ['json-string'],
    },
  };
  const equipmentTemplate = imported.equipment[0];
  for (let index = 0; index < 125; index += 1) {
    imported.equipment.push({
      ...equipmentTemplate,
      id: 1000 + index,
      nativeId: 1000 + index,
      name: `匯入庫存法器 ${index + 1}`,
      nativeOwner: -1,
    });
  }
  imported.nextEquipmentId = 1125;
  const report = {
    peopleImported: 2004,
    equipmentImported: 20446,
    equipmentAvailable: 20604,
    equipmentReferenced: 4814,
    equipmentUnimported: 0,
    equipmentDuplicateRowsCollapsed: 158,
    nativeEquipmentFacesImported: 154,
    booksImported: 207,
    bookEffectRefresh: { refreshedPeople: 2_004, unresolvedPeople: 18 },
    legacyRecordsImported: 619,
    deadPeopleAvailable: 9494,
    historyRecordsAvailable: 124802,
    bookWriting: { status: 'restored', writerName: imported.disciples[0].name, writerId: imported.disciples[0].id,
      progressRecords: 2004, progressingPeople: 2 },
  };
  globalThis.indexedDB = memoryIndexedDB;
  globalThis.fetch = async (url, options = {}) => {
    if (url.endsWith('/summary')) return { ok: true, json: async () => ({ available: true, report }) };
    importRequests += 1;
    return { ok: true, json: async () => ({ game: imported, archive, report }) };
  };

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'settings' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-import-preview' } }) } });
  assert.match(app.innerHTML, /2,004/);
  assert.match(app.innerHTML, /20,446/);
  assert.match(app.innerHTML, /已載入 154 件存檔魂相/);
  assert.match(app.innerHTML, /158 筆重複 ID/);
  assert.match(app.innerHTML, /功法撰寫/);
  assert.match(app.innerHTML, /2,004 人依原生典籍條件重算/);
  assert.match(app.innerHTML, /18 人因欄位未知保留原效果/);
  assert.match(app.innerHTML, /2 人有累積/);
  assert.match(app.innerHTML, /作者：季雲岫/);
  assert.equal(saved, beforePreview, 'preview must leave the current browser save untouched');

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-import-confirm' } }) } });
  assert.match(app.innerHTML, /native-import-confirm-modal/);
  assert.match(app.innerHTML, /role="dialog" aria-modal="true" aria-labelledby="native-import-confirm-title"/);
  assert.match(app.innerHTML, /逝者 9,494 位與 124,802 筆原始個人記事仍保存在唯讀封存/);
  assert.match(app.innerHTML, /另載入 154 件存檔魂相/);
  assert.equal(importRequests, 0, 'opening confirmation must not import the native save');
  assert.equal(saved, beforePreview, 'opening confirmation must leave the current browser save untouched');
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-import-cancel' } }) } });
  assert.doesNotMatch(app.innerHTML, /native-import-confirm-modal/);
  assert.equal(importRequests, 0, 'cancelling confirmation must not import the native save');
  assert.equal(saved, beforePreview, 'cancelling confirmation must leave the current browser save untouched');
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-import-confirm' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-import-accept' } }) } });
  assert.equal(importRequests, 1);
  assert.equal(JSON.parse(saved).sectName, '原生匯入測試');
  const savedImportedGame = JSON.parse(saved);
  assert.equal(savedImportedGame.nativeImportMetadata.nativeLoadRepairPlan.status, 'applied');
  assert.equal(savedImportedGame.nativeImportMetadata.peopleLoadRepairApplied, 1);
  assert.deepEqual(savedImportedGame.disciples[0].tags, [2]);
  assert.equal(savedImportedGame.disciples[0].nativeTagsKnown, false);
  assert.deepEqual(savedImportedGame.disciples[0].nativeImportedRecord.tags, malformedArchiveTags,
    'the playable save retains the raw malformed tag field with its unknown marker');
  assert.deepEqual(savedImportedGame.disciples.map(({ id }) => id), [0, 2, 3, 4, 1],
    'the accepted import persists the staged sparse-load repair before replacing the current save');
  assert.equal(savedImportedGame.disciples.at(-1).nativeLoadRepairCreatorId, 5);
  assert.deepEqual(savedImportedGame.disciples.at(-1).nativeAppearance, repairedTargetFace,
    'the accepted import binds the saved target-ID face after rekey');
  assert.equal(savedImportedGame.disciples.at(-1).nativeFaceSaveQueued, true,
    'the accepted import persists the repaired target face queue marker');
  assert.match(app.innerHTML, /原生匯入測試/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'settings' } }) } });
  assert.match(app.innerHTML, /目標安裝的 UUID 不同時可能無法解密/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(imported.disciples[0].id) } }) } });
  assert.match(app.innerHTML, /data-native-age[\s\S]*?上限 未知/,
    'the detail view does not display the incomplete tag list as a known lifespan cap');
  assert.match(app.innerHTML, /特質清單不完整/,
    'the disciple view discloses that only the parseable native traits are shown');
  assert.match(app.innerHTML, /未知（特質或其他資料不完整）/,
    'the breakthrough death preview does not report an absent tag as a zero-risk result');
  assert.match(app.innerHTML, /成功率構成[\s\S]*?估算/,
    'the breakthrough rate remains visibly estimated while tag bonuses are unknown');
  assert.match(app.innerHTML, /data-action="use-longevity-pill"[^>]*disabled/);
  assert.match(app.innerHTML, /◇ 未知/);
  assert.match(app.innerHTML, /原生存檔未包含帳戶藥品庫存/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'library' } }) } });
  assert.match(app.innerHTML, /73 \/ 360 旬/);
  assert.match(app.innerHTML, /尚餘 287 旬/);
  const inventoryCount = imported.equipment.filter(({ nativeOwner }) => nativeOwner !== -2).length;
  const inventoryPages = Math.ceil(inventoryCount / 50);
  assert.equal((app.innerHTML.match(/class="equipment-row"/g) ?? []).length, 50,
    'large native equipment inventories render one page at a time');
  assert.match(app.innerHTML, new RegExp(`第 1 / ${inventoryPages} 頁・共 ${inventoryCount} 件`));
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'equipment-page', page: '1' } }) } });
  assert.equal((app.innerHTML.match(/class="equipment-row"/g) ?? []).length, 50);
  assert.match(app.innerHTML, new RegExp(`第 2 / ${inventoryPages} 頁・共 ${inventoryCount} 件`));

  let suffixRangeCalls = 0;
  const archiveRngRestore = setNativeUnityRandomSource(Object.assign(() => 0, {
    rangeInt(min, max) {
      if (min === 0 && max === 93) {
        suffixRangeCalls += 1;
        return suffixRangeCalls === 1 ? 2 : 3;
      }
      return min;
    },
  }));
  try {
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-open', view: 'history' } }) } });
  assert.match(app.innerHTML, /地階靴·花雪/);
  assert.equal(suffixRangeCalls, 2, 'archive event 14 initializes the empty native name once');
  await new Promise((resolve) => setTimeout(resolve, 0));
  const persistedArchive = await loadNativeSaveArchiveAsync();
  assert.deepEqual(persistedArchive.livepersons_n_value.records[0].tags, malformedArchiveTags,
    'the separate browser archive retains every malformed raw tag value');
  const persistedEquip = persistedArchive.equips2_n_value.records[0];
  assert.equal(persistedEquip._name, '地階靴·花雪');
  assert.equal(persistedEquip.soulname, '雪');
  assert.equal(persistedEquip._owner, -1);
  assert.equal(persistedEquip.untouched, 'keep');
  assert.deepEqual(persistedArchive.equips2_n_value.recordEncodings, ['json-string']);
  assert.equal(persistedArchive.equips2_n_value.records.length, 1);
  assert.match(app.innerHTML, /現存名冊唯一 ID 對應 雲岫/);
  await handlers.get('submit')({
    target: { id: 'native-archive-search', querySelector: () => ({ value: '雲岫' }) },
    preventDefault() {},
  });
  assert.match(app.innerHTML, /顯示 4 \/ 4 筆/);
  assert.match(app.innerHTML, /現存名冊唯一 ID 對應 雲岫/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-select', index: '0' } }) } });
  assert.match(app.innerHTML, /在本次匯入的現存名冊中唯一對應「雲岫」/);
  assert.match(app.innerHTML, /第2年 雲岫被玄松/);
  assert.match(app.innerHTML, /亡妻的替身/);
  assert.match(app.innerHTML, new RegExp(`\\[${archivePersonId}, 2, 143, ${archivePersonId}, ${archiveSourcePersonId}\\]`));
  assert.match(app.innerHTML, new RegExp(`\\[${archivePersonId}, 1, 97, 1\\]`));
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-select', index: '3' } }) } });
  assert.match(app.innerHTML, /地階靴·花雪/);
  assert.equal(suffixRangeCalls, 2, 'archive redraw reads the cached name without another RNG draw');
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-select', index: '1' } }) } });
  assert.match(app.innerHTML, /第2年 雲岫被玄松/);
  assert.match(app.innerHTML, /亡夫的替身/);
  assert.match(app.innerHTML, new RegExp(`\\[${archivePersonId}, 2, 144, ${archivePersonId}, ${archiveSourcePersonId}\\]`));
  } finally {
    archiveRngRestore();
  }
});

test('adds read-only native archive entry points to the disciple and chronicle pages', async () => {
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });
  assert.match(app.innerHTML, /data-action="native-archive-open" data-view="deadPeople">原生逝者名冊/);

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-open', view: 'deadPeople' } }) } });
  assert.match(app.innerHTML, /原生封存查閱/);
  assert.match(app.innerHTML, /沒有可讀取的本機原生封存/);
  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-archive-close' } }) } });

  await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });
  assert.match(app.innerHTML, /data-action="native-archive-open" data-view="history">查閱原生記事/);
});

test('shows native grass and rock speed-ledger indicators separately from local balances', async () => {
  const before = saved;
  try {
    const nativeGame = createGame('逐項浮點庫存測試');
    nativeGame.nativeFloats = {
      grass0: 55, grass0speed: -1.25,
      grass2: 2.5, grass2speed: 0.5,
      grass3: -0.25, grass3speed: 9.5,
      rock0: 0, rock0speed: 0,
      rock7: 9.125, rock7speed: -0.5,
    };
    saved = JSON.stringify(nativeGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });

    assert.equal((app.innerHTML.match(/class="native-resource-ledger__item"/g) ?? []).length, 16);
    assert.match(app.innerHTML, /data-native-resource-key="grass0"[\s\S]*?月下草[\s\S]*?本機帳本值 55[\s\S]*?<strong data-native-resource-indicator="negative">  ▼▼<\/strong>/,
      'a positive inventory balance follows the negative grass0speed arrow');
    assert.match(app.innerHTML, /data-native-resource-key="grass2"[\s\S]*?本機帳本值 2\.5[\s\S]*?<strong data-native-resource-indicator="positive">  ▲▲<\/strong>/,
      'a positive speed displays its native up markers');
    assert.match(app.innerHTML, /data-native-resource-key="grass1"[\s\S]*?本機帳本值 0[\s\S]*?<strong data-native-resource-indicator="zero"><\/strong>/,
      'an omitted grass key follows native get_Item missing-key zero semantics and renders its empty indicator');
    assert.match(app.innerHTML, /data-native-resource-key="grass3"[\s\S]*?本機帳本值 -0\.25[\s\S]*?<strong data-native-resource-indicator="positive">  ▲▲<\/strong>/,
      'a negative inventory balance follows the positive grass3speed arrow');
    assert.match(app.innerHTML, /data-native-resource-key="rock0"[\s\S]*?本機帳本值 0[\s\S]*?<strong data-native-resource-indicator="zero"><\/strong>/);
    assert.match(app.innerHTML, /data-native-resource-key="rock7"[\s\S]*?九棱玄晶[\s\S]*?本機帳本值 9\.125[\s\S]*?<strong data-native-resource-indicator="negative">  ▼▼<\/strong>/);
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('renders native resources with localized labels and merges people ID 1 into its native status row', async () => {
  const before = saved;
  try {
    const nativeGame = createGame('原生資源 ID 顯示測試');
    nativeGame.nativeFloats = { people: 11, peoplespeed: 0.5, grass0speed: -0.25 };
    nativeGame.nativeSaveMaps = {
      floats: { ...nativeGame.nativeFloats },
      ints: { neimen: 533, allneimen: 3487, waimen: 8080, waimenmax: 8080, xianzhiwaimen: 580, peoples: 39_480_400, fly: 32, tianti: 100 },
      helps: {},
    };
    nativeGame.resources.protectedPeople = 11;
    nativeGame.resources.nativeItems = Object.fromEntries(
      Array.from({ length: 17 }, (_, index) => [index + 1, (index + 1) * 11]),
    );
    saved = JSON.stringify(nativeGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    assert.equal((app.innerHTML.match(/class="status-resource status-resource--native(?: status-resource--native-ledger)?"/g) ?? []).length, 16);
    const resourcePanel = app.innerHTML.match(/<div class="status-resource-list(?: status-native-ledger)?">([\s\S]*?)<\/div><\/section>/)?.[1] ?? '';
    const peopleLabels = resourcePanel.match(/<div class="status-resource status-resource--native-ledger"><span>庇護民眾<\/span>/g) ?? [];
    assert.equal(peopleLabels.length, 1,
      `people ID 1 shares one population row instead of duplicating it: ${JSON.stringify(peopleLabels)}`);
    assert.match(resourcePanel, /<span>庇護民眾<\/span><b><span class="status-resource__amount">11\.00<\/span><button type="button" class="status-resource__rate status-resource__rate--help"[\s\S]*?>\+0\.50\/旬<\/button>/,
      'the merged row shows the native people balance and rate in the observed layout');
    assert.match(resourcePanel, /<span>月下草<\/span><b><span class="status-resource__amount">22\.00<\/span><strong class="status-resource__trend" data-native-resource-indicator="negative">  ▼▼<\/strong>/,
      'material arrows use the matching speed ledger while keeping the inventory balance');
    const nativeRowOrder = [
      '<span>靈石</span>',
      'data-native-overview-key="neimen"',
      'data-native-overview-key="waimen"',
      'data-native-overview-key="xianzhiwaimen"',
      '<span>庇護民眾</span>',
      'data-native-overview-key="peoples"',
      'data-native-overview-key="fly"',
      'data-native-overview-key="tianti"',
      '<span>月下草</span>',
    ].map((marker) => resourcePanel.indexOf(marker));
    assert.ok(nativeRowOrder.every((position, index) => position >= 0 && (index === 0 || position > nativeRowOrder[index - 1])),
      `native sidebar rows follow the observed order: ${JSON.stringify(nativeRowOrder)}`);
    assert.doesNotMatch(resourcePanel, /<span>(?:靈草|靈材|培元丹)<\/span>/,
      'native saves show individual native materials instead of aggregate prototype categories');
    for (let resourceId = 2; resourceId <= 17; resourceId += 1) {
      assert.match(resourcePanel, new RegExp(`<span>${NATIVE_RESOURCE_LABELS[resourceId]}</span><b><span class="status-resource__amount">`));
    }
    assert.doesNotMatch(app.innerHTML, /資源 #(?:[1-9]|1[0-7])/);
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('exploration page explicitly binds duplicate options to W2 native roles and persists the selected slot', async () => {
  const before = saved;
  try {
    const nativeGame = createGame('W2 秘境槽位整合測試');
    const [captain, deputy, secondDeputy, replacement] = nativeGame.disciples;
    nativeGame.nativeSaveMaps = { ints: {
      work21lv: 2,
      work2tar0: 1,
      work2tar0boss: captain.id,
      work2tar0lv: 1,
      work2tar0p0: deputy.id,
      work2tar1: 1,
      work2tar1boss: -1,
      work2tar1lv: 0,
      work3tar0boss: replacement.id,
      work4tar0boss: secondDeputy.id,
    } };
    Object.assign(captain, { nativeJob: 20, job: 'guard' });
    Object.assign(deputy, { nativeJob: 200, job: 'guard' });
    Object.assign(secondDeputy, { nativeJob: 40, job: 'mining', guest: false });
    Object.assign(replacement, { nativeJob: 30, job: 'herbs' });
    saved = JSON.stringify(nativeGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'exploration' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'exploration-pick', target: 'realm-1' } }) } });

    assert.match(app.innerHTML, /data-exploration-w2-roster-slot/);
    assert.match(app.innerHTML, /<option value="0"[^>]*>槽 0・隊長/);
    assert.match(app.innerHTML, /<option value="1"[^>]*>槽 1・隊長 未指派/,
      'the same visible target option remains available through two separate roster slots');
    await handlers.get('change')({ target: {
      matches: (selector) => selector === '[data-exploration-w2-roster-slot]',
      value: '0',
    } });
    assert.equal(JSON.parse(saved).exploration.teamsByTarget['realm-1'].nativeW2RosterSlotIndex, 0);
    assert.match(app.innerHTML, /此編組使用已保存的隊長與副手名單；更改人選後會同步保存/);

    await handlers.get('change')({ target: {
      matches: (selector) => selector === '[data-exploration-leader]',
      dataset: {}, value: String(replacement.id),
    } });
    assert.equal(JSON.parse(saved).nativeSaveMaps.ints.work2tar0boss, replacement.id);
    assert.equal(JSON.parse(saved).nativeSaveMaps.ints.work3tar0boss, -1);
    assert.equal(JSON.parse(saved).disciples.find(({ id }) => id === captain.id).nativeJob, 0);

    await handlers.get('change')({ target: {
      matches: (selector) => selector === '[data-exploration-deputy]',
      dataset: { explorationDeputy: String(secondDeputy.id) }, checked: true,
    } });
    assert.equal(JSON.parse(saved).nativeSaveMaps.ints.work2tar0lv, 2);
    assert.equal(JSON.parse(saved).nativeSaveMaps.ints.work2tar0p1, secondDeputy.id);
    await handlers.get('change')({ target: {
      matches: (selector) => selector === '[data-exploration-deputy]',
      dataset: { explorationDeputy: String(deputy.id) }, checked: false,
    } });
    assert.equal(JSON.parse(saved).nativeSaveMaps.ints.work2tar0p0, -1);
    assert.equal(JSON.parse(saved).nativeSaveMaps.ints.work2tar0lv, 2);

    await handlers.get('change')({ target: {
      matches: (selector) => selector === '[data-exploration-w2-roster-slot]',
      value: '1',
    } });
    assert.equal(JSON.parse(saved).exploration.teamsByTarget['realm-1'].nativeW2RosterSlotIndex, 1);
    assert.match(app.innerHTML, /<option value="" selected>尚未指定/,
      'the second duplicate-option slot starts with its own empty captain assignment');
    await handlers.get('change')({ target: {
      matches: (selector) => selector === '[data-exploration-w2-roster-slot]',
      value: '',
    } });
    assert.equal(JSON.parse(saved).exploration.teamsByTarget['realm-1'].nativeW2RosterSlotIndex, undefined);
    assert.match(app.innerHTML, /data-exploration-leader/,
      'clearing the native slot link restores the independent local prototype team editor');
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('exploration page displays progress from the selected native W2 slot-target ledger', async () => {
  const before = saved;
  try {
    const nativeGame = createGame('W2 原生進度 UI 測試');
    const targetId = 'realm-0';
    nativeGame.exploration.targetId = targetId;
    nativeGame.exploration.teamsByTarget[targetId] = {
      leaderId: null,
      deputyIds: [],
      nativeW2RosterSlotIndex: 0,
    };
    nativeGame.nativeSaveMaps = { ints: {
      work21lv: 1,
      work2tar0: 0,
      work2tar0boss: -1,
      work2tar0lv: 0,
      work2boss: -1,
    } };
    nativeGame.nativeFloats = {
      'work2tar0speed': 1.25,
      'work2tar0time0': 17,
    };
    nativeGame.nativeSaveMaps.floats = { ...nativeGame.nativeFloats };
    saved = JSON.stringify(nativeGame);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'exploration' } }) } });

    assert.match(app.innerHTML, /已保存進度 17 \/ 30/);
    assert.match(app.innerHTML, /已有進度仍會增加・隊伍條件不足/);
    assert.match(app.innerHTML, /尚未指定隊長，探索停滯。 已保存的進度仍會沿用隊伍速度更新/);
    assert.match(app.innerHTML, /已保存速度增量 1\.25 \/ 旬/);
    assert.match(app.innerHTML, /隊伍已保存進度/);
    assert.match(app.innerHTML, /<dd>17 <small>\/ 所需進度<\/small><\/dd>/);
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('fresh native exploration rewards persist to the float map and render in the resource panel', async () => {
  const before = saved;
  try {
    const nativeGame = createGame('新局秘境資源顯示', { initialTraits: [] });
    const founder = nativeGame.disciples[0];
    assert.equal(setExplorationLeader(nativeGame, founder.id).ok, true);
    const status = getExplorationStatus(nativeGame);
    nativeGame.exploration.progressByTarget[status.target.id] = status.requiredProgress - status.efficiency;

    let rewardDraw = 0;
    const rng = Object.assign(() => 0.99, {
      rangeFloat(minInclusive, maxInclusive) {
        if (!new Error().stack?.includes('grantEstimatedExplorationRewards')) {
          return (minInclusive + maxInclusive) / 2;
        }
        return rewardDraw++ === 0 ? 0.87 : (minInclusive + maxInclusive) / 2;
      },
    });
    const result = advanceSeason(nativeGame, rng);
    assert.deepEqual(result.exploration.rewards, [
      { resourceId: 0, amount: 87 },
      { resourceId: 2, amount: 5 },
      { resourceId: 10, amount: 5 },
    ]);
    assert.equal(nativeGame.nativeSaveMaps.floats.money, 87);
    assert.equal(nativeGame.nativeSaveMaps.floats.grass0, 5);
    assert.equal(nativeGame.nativeSaveMaps.floats.rock0, 5);

    saved = JSON.stringify(nativeGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'exploration' } }) } });
    const resourcePanel = app.innerHTML.match(/<div class="status-resource-list(?: status-native-ledger)?">([\s\S]*?)<\/div><\/section>/)?.[1] ?? '';
    assert.match(resourcePanel, /<span>靈石<\/span><b><span class="status-resource__amount">87\.00<\/span>/);
    assert.match(resourcePanel, /<span>月下草<\/span><b><span class="status-resource__amount">5\.00<\/span>/);
    assert.match(resourcePanel, /<span>青玉<\/span><b><span class="status-resource__amount">5\.00<\/span>/);
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('battle page separates the championship entry gate from demon-hunt controls', async () => {
  const before = saved;
  try {
    const nativeGame = createGame('原生挑戰門檻 UI 測試');
    const master = nativeGame.disciples[0];
    Object.assign(master, {
      alive: true,
      guest: false,
      leave: false,
      fly: false,
      onevent: false,
      isPet: false,
      nativeLevelL: 2,
      nativeRelationshipsKnown: true,
      friends: [],
      refriends: [],
      enemies: [],
      childrenIds: [],
      apprenticeIds: [],
    });
    const prize = { id: 901, name: '大比測試法器', kind: '佩飾', categoryId: 3, tier: '地階', forgeLevel: 2, nativeOwner: -1, nativeOwnerKnown: true, attack: 0, hp: 0, mar: false };
    const damagedPrize = { id: 9005, name: '大比破損測試法器', kind: '佩飾', categoryId: 3, tier: '地階', forgeLevel: 2, level: 2, nativeOwner: -1, nativeOwnerKnown: true, attack: 0, hp: 0, mar: true };
    const unknownLevelPrize = {
      ...prize, id: 902, name: '大比階序未解析法器', level: 2, nativeEquipmentLevelKnown: false,
    };
    nativeGame.equipment.push(prize, damagedPrize, unknownLevelPrize);
    nativeGame.nativeSaveMaps = { ints: { waimen: 2, championtime: 12, freeequip: 1, neimen: 0, allneimen: 1 } };
    saved = JSON.stringify(nativeGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'battle' } }) } });

    assert.match(app.innerHTML, /宗門大比/);
    assert.match(app.innerHTML, /外門名額 2 \/ 3，大比入口暫未開放/);
    assert.match(app.innerHTML, /原生 showcrect00 僅在 waimen ≥ 3 且 championtime ≤ 1 時顯示入口；freeequip ≥ 1 且 neimen &lt; allneimen 時才可互動/);
    const availableFightButton = app.innerHTML.match(/<button[^>]*data-action="fight"[^>]*>/)?.[0] ?? '';
    assert.ok(availableFightButton && !availableFightButton.includes('hidden')
      && !availableFightButton.includes('disabled'),
    'demon-hunt remains available while the separate championship entry is hidden');

    nativeGame.nativeSaveMaps.ints.waimen = 3;
    nativeGame.nativeSaveMaps.ints.championtime = 1;
    nativeGame.nativeSaveMaps.ints.neimen = 1;
    nativeGame.nativeSaveMaps.ints.allneimen = 1;
    saved = JSON.stringify(nativeGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'battle' } }) } });
    assert.match(app.innerHTML, /內門名額已滿（1\/1），大比入口暫未開放/);
    assert.match(app.innerHTML, /data-action="championship-open" disabled/,
      'a full inner roster keeps the visible entry disabled while demon-hunt controls remain separate');
    const availableFightButtonAfterCapacityGate = app.innerHTML.match(/<button[^>]*data-action="fight"[^>]*>/)?.[0] ?? '';
    assert.ok(availableFightButtonAfterCapacityGate && !availableFightButtonAfterCapacityGate.includes('disabled'));

    nativeGame.nativeSaveMaps.ints.neimen = 0;
    saved = JSON.stringify(nativeGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'battle' } }) } });
    assert.match(app.innerHTML, /原生入口條件符合；宗門大比可以開始選擇獎品/);
    assert.match(app.innerHTML, /data-action="championship-open"(?! disabled)/);
    assert.match(app.innerHTML, /選擇大比獎品/);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'championship-open' } }) } });
    assert.match(app.innerHTML, /role="dialog"[^>]*aria-labelledby="native-championship-title"/);
    assert.match(app.innerHTML, /setequipbts\(type=3\)/);
    assert.match(app.innerHTML, /大比測試法器/);
    assert.doesNotMatch(app.innerHTML, /大比破損測試法器/);
    assert.match(app.innerHTML, /大比階序未解析法器/);
    assert.match(app.innerHTML, /階序未解析/,
      'a listed prize with an unknown source tier is labeled as unresolved');
    assert.match(app.innerHTML, /data-action="championship-accept" disabled/);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'championship-cancel' } }) } });
    assert.doesNotMatch(app.innerHTML, /role="dialog"[^>]*aria-labelledby="native-championship-title"/);
    assert.equal(JSON.parse(saved).nativeSaveMaps.ints.championtime, 1,
      'cancelling prize selection leaves the cooldown unchanged');
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'championship-open' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'championship-prize-select', equipment: String(unknownLevelPrize.id) } }) } });
    assert.match(app.innerHTML, /階序未解析，暫時無法開始大比/);
    assert.match(app.innerHTML, /data-action="championship-accept" disabled/,
      'the UI cannot start candidate generation from an unresolved native tier');
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'championship-prize-select', equipment: String(prize.id) } }) } });
    assert.match(app.innerHTML, /data-equipment="901" aria-pressed="true"/);
    assert.doesNotMatch(app.innerHTML, /data-action="championship-accept" disabled/);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'championship-accept' } }) } });
    assert.match(app.innerHTML, /大比候選人/);
    assert.match(app.innerHTML, /選擇師父/);
    assert.match(app.innerHTML, /請選擇一位有空缺的在籍師父/);
    assert.match(app.innerHTML, /目前按本機名冊順序列出已知候選；原生字典順序未證實/);
    assert.doesNotMatch(app.innerHTML, /data-action="championship-open"/);
    const candidateSave = JSON.parse(saved);
    assert.equal(candidateSave.nativeSaveMaps.ints.championtime, 360);
    const candidateId = candidateSave.pendingNativeChampionships[0].candidateId;
    const candidate = candidateSave.disciples.find(({ id }) => id === candidateId);
    assert.ok(Array.isArray(candidate.nativeAppearance),
      'the generated candidate has an age-dependent native face vector');
    assert.equal(candidateSave.equipment.find(({ id }) => id === prize.id).nativeOwner, -1,
      'choosing the prize does not guess whether or when the native flow transfers it');
    assert.match(app.innerHTML, new RegExp(`data-action="championship-master-select" data-candidate="${candidateId}" data-master="${master.id}"`));
    const knownAgeCandidateCard = app.innerHTML.match(/<div class="native-championship-candidate">([\s\S]*?)<\/div><\/div><h3>/)?.[1] ?? '';
    assert.match(knownAgeCandidateCard, /data-face-family=/,
      'a known-age candidate keeps its age-specific native portrait');

    const unknownAgeSave = JSON.parse(JSON.stringify(candidateSave));
    unknownAgeSave.disciples.find(({ id }) => id === candidateId).nativeAgeKnown = false;
    saved = JSON.stringify(unknownAgeSave);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'battle' } }) } });
    const unknownAgeCandidateCard = app.innerHTML.match(/<div class="native-championship-candidate">([\s\S]*?)<\/div><\/div><h3>/)?.[1] ?? '';
    assert.match(unknownAgeCandidateCard, /年齡未知/,
      'the championship candidate card does not display an untrusted numeric age');
    assert.doesNotMatch(unknownAgeCandidateCard, new RegExp(`${candidate.age} 歲`));
    assert.doesNotMatch(unknownAgeCandidateCard, /data-face-family=/,
      'unknown age does not select an age-dependent native portrait branch');
    assert.match(unknownAgeCandidateCard, /avatar-(?:blue|rose|green)\.png/,
      'the card uses a neutral local portrait fallback while age is unresolved');
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'people' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'select-person', id: String(candidateId) } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'native-person-palette-open' } }) } });
    assert.match(app.innerHTML, /年齡未知/);
    assert.match(app.innerHTML, /暫不推定肖像分支/,
      'the color-palette preview does not invent the child/adult branch for an unknown-age person');
    assert.doesNotMatch(app.innerHTML, /data-preview-bodycolor-index=/);

    saved = JSON.stringify(candidateSave);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'battle' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: {
      action: 'championship-master-select', candidate: String(candidateId), master: String(master.id),
    } }) } });
    await new Promise((resolve) => setTimeout(resolve, 0));
    const selectedSave = JSON.parse(saved);
    assert.equal(selectedSave.pendingNativeChampionships[0].stage, 'master-selected');
    assert.equal(selectedSave.pendingNativeChampionships[0].masterId, master.id);
    assert.equal(selectedSave.disciples.find(({ id }) => id === candidateId).masterId, master.id);
    assert.match(app.innerHTML, /已選擇 .*。/);
    assert.match(app.innerHTML, /data-action="championship-finish"/);
    await handlers.get('click')({ target: { closest: () => ({ dataset: {
      action: 'championship-finish', candidate: String(candidateId),
    } }) } });
    await new Promise((resolve) => setTimeout(resolve, 0));
    const decisionSave = JSON.parse(saved);
    assert.equal(decisionSave.pendingNativeChampionships[0].stage, 'resolved-partial');
    assert.equal(decisionSave.pendingNativeChampionships[0].decision, 'master-selected');
    assert.equal(decisionSave.pendingNativeChampionships[0].mainLoopRestored, true);
    assert.equal(decisionSave.pendingNativeChampionships[0].cdayRefresh.status, 'partial-cache-refresh');
    assert.match(app.innerHTML, /已更新新弟子的裝備歸屬/);
    assert.match(app.innerHTML, /大比獎品已交給新弟子並裝備/);
    assert.match(app.innerHTML, /新弟子的攻擊上限、突破率、修煉速率、死亡風險與工作分配已更新；部分特質資料仍未知，武力值採估算/);
    assert.match(app.innerHTML, /部分特質資料仍未知/);
    assert.match(app.innerHTML, /其他名冊、關係、記事與賽程效果尚未完成；本機宗門進程已恢復/);
    const decisionPrize = decisionSave.equipment.find(({ id }) => id === prize.id);
    const decisionCandidate = decisionSave.disciples.find(({ id }) => id === candidateId);
    assert.equal(decisionPrize.nativeOwner, candidateId);
    assert.equal(decisionCandidate.equipmentIds[3], prize.id,
      'the recovered callback transfers the prize and equips its matching category slot');
    assert.equal(decisionCandidate.nativeHistoryEvents.at(-1).eventId, 14);
    assert.equal(decisionSave.disciples.find(({ id }) => id === master.id).nativeHistoryEvents.at(-1).eventId, 15);
    assert.match(app.innerHTML, /已記錄大比入門與師徒贈禮記事/);
    assert.match(app.innerHTML, /甄選已完成・部分效果仍待確認/);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });
    assert.match(app.innerHTML, /data-native-sect-history="16"/);
    assert.match(app.innerHTML, /data-native-sect-history="14"/);
    assert.match(app.innerHTML, /data-native-history-segment="0">第1年 舉辦了門派大比，<\/span>/);
    assert.match(app.innerHTML, /在大比中脫穎而出，拜入/);
    assert.match(app.innerHTML, /data-native-history-segment="1">.*<\/span>/);
    assert.ok(app.innerHTML.includes(master.name) && app.innerHTML.includes(decisionCandidate.name),
      'event 16 resolves both the selected master and candidate name tokens');
    assert.match(app.innerHTML, /從自己的儲物袋中挑選了合適的法寶送給新弟子/);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'battle' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'next-season' } }) } });
    assert.doesNotMatch(app.innerHTML, /請先處理待裁決的原生事件/,
      'a completed dischampion callback restores the main loop even while remaining effects are partial');
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'next-season' } }) } });
    const readyFightButton = app.innerHTML.match(/<button[^>]*data-action="fight"[^>]*>/)?.[0] ?? '';
    assert.ok(readyFightButton && !readyFightButton.includes('hidden')
      && !readyFightButton.includes('disabled'),
    'championship cooldown does not hide or disable demon-hunt controls');
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('championship no-master prompt matches the recovered asknomaster callback flow', async () => {
  const before = saved;
  try {
    const nativeGame = createGame('大比不選師尊確認 UI 測試');
    Object.assign(nativeGame.disciples[0], {
      alive: true, guest: false, leave: false, onevent: false, isPet: false,
      nativeLevelL: 2, nativeRelationshipsKnown: true, apprenticeIds: [],
    });
    const prize = { id: 921, name: '不指定師尊測試法器', kind: '佩飾', categoryId: 3, tier: '地階', level: 2, forgeLevel: 2, nativeOwner: -1, nativeOwnerKnown: true, attack: 0, hp: 0, mar: false };
    nativeGame.equipment.push(prize);
    nativeGame.nativeSaveMaps = { ints: { waimen: 3, championtime: 1, freeequip: 1, neimen: 0, allneimen: 1 } };
    saved = JSON.stringify(nativeGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'battle' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'championship-open' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'championship-prize-select', equipment: String(prize.id) } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'championship-accept' } }) } });
    const candidateId = JSON.parse(saved).pendingNativeChampionships[0].candidateId;

    await handlers.get('click')({ target: { closest: () => ({ dataset: {
      action: 'championship-finish', candidate: String(candidateId),
    } }) } });
    assert.match(app.innerHTML, /role="dialog"[^>]*aria-labelledby="native-championship-ask-title"/);
    assert.match(app.innerHTML, /確定不選擇師尊，讓該名弟子回歸外門嗎？/);
    assert.match(app.innerHTML, /data-action="championship-no-master-confirm"/);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'championship-no-master-cancel' } }) } });
    assert.doesNotMatch(app.innerHTML, /native-championship-ask-title/,
      'the native empty negative handler simply closes the confirmation');
    assert.equal(JSON.parse(saved).pendingNativeChampionships[0].stage, 'select-master');
    assert.equal(JSON.parse(saved).pendingNativeChampionships[0].decision, undefined);

    await handlers.get('click')({ target: { closest: () => ({ dataset: {
      action: 'championship-finish', candidate: String(candidateId),
    } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: {
      action: 'championship-no-master-confirm', candidate: String(candidateId),
    } }) } });
    await new Promise((resolve) => setTimeout(resolve, 0));
    const resolvedSave = JSON.parse(saved);
    assert.equal(resolvedSave.pendingNativeChampionships[0].stage, 'resolved-partial');
    assert.equal(resolvedSave.pendingNativeChampionships[0].decision, 'no-master');
    assert.equal(resolvedSave.pendingNativeChampionships[0].mainLoopRestored, true);
    assert.equal(resolvedSave.pendingNativeChampionships[0].masterId, -1);
    assert.equal(resolvedSave.equipment.find(({ id }) => id === prize.id).nativeOwner, -2);
    assert.equal(resolvedSave.pendingNativeChampionships[0].historySettlementStatus,
      'event15-applied');
    assert.deepEqual(resolvedSave.nativeHistoryEvents, [],
      'the sect-history feed remains transient under the existing save format');
    assert.match(app.innerHTML, /大比獎品已移出庫房/);
    assert.match(app.innerHTML, /已記錄「大比未能選出足夠傑出弟子」記事/);
    assert.match(app.innerHTML, /候選人已保留為在籍、無職務、非事件中；其他記事與賽程結果尚未完成，本機宗門進程已恢復/);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'chronicle' } }) } });
    const candidateName = resolvedSave.disciples.find(({ id }) => id === candidateId).name;
    assert.match(app.innerHTML, /data-native-sect-history="15"/);
    assert.match(app.innerHTML, /data-native-history-segment="0">第1年 舉辦了門派大比，未能選拔出足夠傑出的弟子/);
    assert.doesNotMatch(app.innerHTML, /data-native-sect-history="16"/,
      'the no-master branch writes event 15; event 16 belongs to the selected-master route');
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'next-season' } }) } });
    assert.doesNotMatch(app.innerHTML, /請先處理待裁決的原生事件/,
      'a resolved partial callback does not block season progression');
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'next-season' } }) } });
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('overview reproduces the native leader and hunt actions, including direct roster entry', async () => {
  const before = saved;
  try {
    const overviewGame = createGame('行動頁掌門與討伐測試');
    delete overviewGame.disciples[0].nativeExpSpeed;
    saved = JSON.stringify(overviewGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });

    assert.doesNotMatch(app.innerHTML, /class="action-banner panel"/,
      'the native action page starts with the leader section instead of a duplicate central season-advance card');
    assert.match(app.innerHTML, /class="[^"]*home-master-overview[^"]*"[\s\S]*?掌門/);
    assert.doesNotMatch(app.innerHTML, /data-native-experience-speed=/,
      'the action page does not invent a rate while the native _expspeed cache is unknown');
    assert.match(app.innerHTML, /class="[^"]*home-combat-panel[^"]*"[\s\S]*?預期勝率/);
    assert.match(app.innerHTML, /data-action="home-battle-roster"/);
    assert.doesNotMatch(app.innerHTML, /掌門交接/,
      'the native action page shows the current leader while succession controls live with the disciple roster');

    overviewGame.disciples[0].nativeExpSpeed = 1.4;
    saved = JSON.stringify(overviewGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
    assert.match(app.innerHTML, /data-native-experience-speed="1\.4"/,
      'an imported or calculated native _expspeed cache is shown on the action page');
    assert.match(app.innerHTML, /aria-label="每旬修為增量 1\.40">\+1\.40<\/small>/,
      'the cached native rate follows the observed two-decimal home display');

    overviewGame.disciples[0].nativeExpSpeedProjectionKnown = false;
    saved = JSON.stringify(overviewGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
    assert.match(app.innerHTML, /aria-label="每旬修為增量 1\.40（估算）">\+1\.40・估算<\/small>/,
      'a numeric but explicitly unverified cday projection is disclosed as an estimate');

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'home-enemy-step', delta: '1' } }) } });
    assert.match(app.innerHTML, /data-native-home-enemy="target-1"/,
      'the main action page cycles to the next recovered fight location');

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'home-battle-roster' } }) } });
    assert.match(app.innerHTML, /data-fightteam-modal/,
      'the 編隊 control opens the existing roster directly from the main action flow');
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
  }
});

test('overview reproduces the observed block0 main-peak values and native controls', async () => {
  const before = saved;
  try {
    const freshNativeGame = createGame('新局主峰初始狀態測試', { initialTraits: [] });
    assert.equal(Object.hasOwn(freshNativeGame.nativeSaveMaps.ints, 'work0lv'), false,
      'fresh root.startgame does not materialize the missing work0lv key');
    assert.equal(getNativeMainPeakUpgrade(freshNativeGame).level, 0,
      'mydicint.get_Item still reads the missing work0lv key as zero');
    saved = JSON.stringify(freshNativeGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
    const freshHouseRow = app.innerHTML.match(/<article class="native-action-scene__row" data-native-scene-item="2"[\s\S]*?<\/article>/)?.[0] ?? '';
    assert.match(freshHouseRow, /屋舍 lv0[\s\S]*?下一階需 70 靈石[\s\S]*?data-action="upgrade-native-main-peak" disabled>耗費70靈石升級/,
      'a fresh game displays its known level and cost while leaving an unaffordable upgrade disabled');

    const sceneGame = createGame('主峰行動摘要測試');
    sceneGame.nativeSaveMaps = {
      ints: { work0lv: 56, work01lv: 16, w3: 1530, w4: 1530, work3lv: 56, work4lv: 56, waimen: 3804, w2: 0, def: 5720800 },
      floats: { money: 1200 },
      flags: {},
    };
    sceneGame.nativeFloats = { money: 1200 };
    sceneGame.workforceCounts = { herbs: 1530, mining: 1530, alchemy: 0, forge: 0 };
    sceneGame.guardFormation = { level: 16, defense: 5720800 };
    sceneGame.resources.stones = 2000000;
    sceneGame.disciples.forEach((person) => {
      person.nativeJob = 0;
      person.job = 'cultivate';
    });
    sceneGame.disciples[0].nativeJob = 30;
    sceneGame.disciples[0].job = 'herbs';
    sceneGame.disciples[0].name = '百里狐';
    sceneGame.disciples[1].nativeJob = 40;
    sceneGame.disciples[1].job = 'mining';
    sceneGame.bookWriterId = sceneGame.disciples[0].id;
    sceneGame.disciples[0].nativeBookWriteProgress = 35;
    saved = JSON.stringify(sceneGame);
    const sourceSave = JSON.stringify(sceneGame);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });

    const sceneMarkup = app.innerHTML.match(/<section class="panel native-action-scene"[\s\S]*?<\/section>/)?.[0] ?? '';
    assert.ok(sceneMarkup, 'the action page includes the native block0 scene summary');
    assert.match(sceneMarkup, /採藥人[\s\S]*?1530\/1680/);
    assert.match(sceneMarkup, /掘礦人[\s\S]*?1530\/1680/);
    assert.match(sceneMarkup, /data-action="adjust-workforce" data-job="herbs" data-delta="-1"/);
    assert.match(sceneMarkup, /data-action="adjust-workforce" data-job="herbs" data-delta="1"/);
    assert.match(sceneMarkup, /data-native-state="known"[\s\S]*?屋舍 lv56[\s\S]*?data-action="upgrade-native-main-peak" disabled>耗費10535871511靈石升級/);
    assert.match(sceneMarkup, /護山大陣 lv16[\s\S]*?防禦 5720800\/7000000[\s\S]*?data-action="repair-guard">修復/);
    assert.match(sceneMarkup, /data-tab="library" data-focus="book-writer">撰寫功法/);
    assert.match(sceneMarkup, /<b>百里狐<\/b>[\s\S]*?撰寫功法・百里狐/);
    assert.match(sceneMarkup, /功法撰寫進度 35\/360 旬/);
    const sceneText = sceneMarkup.replace(/<[^>]*>/g, '');
    assert.doesNotMatch(sceneText, /藏書閣閣主|block0|work0lv/);
    assert.doesNotMatch(sceneMarkup, /1 位弟子/);

    assert.equal(saved, sourceSave, 'rendering the summary does not change the serialized save');
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'adjust-workforce', job: 'herbs', delta: '1' } }) } });
    const incremented = JSON.parse(saved);
    assert.equal(incremented.workforceCounts.herbs, 1531, 'the main-peak plus control increments the workforce count');
    assert.equal(incremented.nativeSaveMaps.ints.w3, 1531, 'the count is synchronized to the native w3 key');
    assert.equal(incremented.nativeSaveMaps.ints.xianzhiwaimen, 744, 'the native derived outer-slot balance is refreshed by its existing controller');
    assert.equal(incremented.nativeSaveMaps.ints.w4, 1530, 'the unrelated mining count is unchanged');
    const incrementedSave = saved;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });
    assert.match(app.innerHTML.match(/<nav class="top-nav"[\s\S]*?<\/nav>/)?.[0] ?? '', /data-tab="production"[^>]*aria-current="page"/);
    assert.equal(saved, incrementedSave, 'following a facility link only changes the visible tab');
    bookWriterFocusCount = 0;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'library', focus: 'book-writer' } }) } });
    assert.match(app.innerHTML.match(/<nav class="top-nav"[\s\S]*?<\/nav>/)?.[0] ?? '', /data-tab="library"[^>]*aria-current="page"/);
    assert.match(app.innerHTML, /<select id="library-writer"[^>]*data-book-writer/);
    assert.equal(bookWriterFocusCount, 1, 'the action-scene writing entry focuses the writer selector');
    assert.equal(saved, incrementedSave, 'following the library link leaves the save unchanged');

    sceneGame.nativeSaveMaps = null;
    sceneGame.nativeFloats = null;
    saved = JSON.stringify(sceneGame);
    const unknownSourceSave = saved;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
    assert.match(app.innerHTML.match(/<article class="native-action-scene__row" data-native-scene-item="2"[\s\S]*?<\/article>/)?.[0] ?? '', /data-native-state="unknown"[\s\S]*?等級資料未載入/,
      'a save without the native work0lv ledger does not invent a house level');
    assert.match(app.innerHTML, /採藥人[\s\S]*?資料未載入/);
    assert.match(app.innerHTML, /陣法資料未載入/);
    assert.doesNotMatch(app.innerHTML, /防禦 0\/0/);
    assert.doesNotMatch((app.innerHTML.match(/<section class="panel native-action-scene"[\s\S]*?<\/section>/)?.[0] ?? '').replace(/<[^>]*>/g, ''), /1 位弟子|原生|work0lv|block0|資料映射/,
      'the fallback does not mistake roster job assignments for native work counters');
    assert.equal(saved, unknownSourceSave, 'rendering the unknown-state fallback also leaves the save unchanged');
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
  }
});

test('home exposes the native championship entry only after its gate and cancels without changing cooldown', async () => {
  const before = saved;
  try {
    const nativeGame = createGame('首頁宗門大比門檻測試');
    nativeGame.nativeSaveMaps = { ints: { waimen: 2, championtime: 1, freeequip: 1, neimen: 0, allneimen: 1 } };
    saved = JSON.stringify(nativeGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
    assert.doesNotMatch(app.innerHTML, /data-action="championship-open"/,
      'waimen below the native minimum keeps the home entry hidden');

    nativeGame.nativeSaveMaps.ints.waimen = 3;
    nativeGame.nativeSaveMaps.ints.championtime = 2;
    saved = JSON.stringify(nativeGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
    assert.doesNotMatch(app.innerHTML, /data-action="championship-open"/,
      'championtime above the native threshold keeps the home entry hidden');

    nativeGame.nativeSaveMaps.ints.championtime = 1;
    nativeGame.nativeSaveMaps.ints.neimen = 1;
    nativeGame.nativeSaveMaps.ints.allneimen = 1;
    nativeGame.equipment.push({ id: 901, name: '首頁大比測試法器', kind: '佩飾', categoryId: 3, tier: '地階', forgeLevel: 2, nativeOwner: -1, nativeOwnerKnown: true, attack: 0, hp: 0, mar: false });
    saved = JSON.stringify(nativeGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
    assert.match(app.innerHTML, /宗門大比/);
    assert.match(app.innerHTML, /data-action="championship-open" disabled/,
      'a full inner roster keeps the native entry visible but disables its button');

    nativeGame.nativeSaveMaps.ints.neimen = 0;
    nativeGame.nativeSaveMaps.ints.freeequip = 0;
    saved = JSON.stringify(nativeGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
    assert.match(app.innerHTML, /data-action="championship-open" disabled/,
      'a zero freeequip count keeps the entry visible but disables its button');

    nativeGame.nativeSaveMaps.ints.freeequip = 1;
    saved = JSON.stringify(nativeGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
    assert.match(app.innerHTML, /data-action="championship-open"(?! disabled)/,
      'the native entry button becomes interactive after both inventory and inner-capacity gates pass');

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'championship-open' } }) } });
    assert.match(app.innerHTML, /role="dialog"[^>]*aria-labelledby="native-championship-title"/,
      'the home entry opens the existing native prize-selection dialog');
    assert.match(app.innerHTML, /首頁大比測試法器/);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'championship-cancel' } }) } });
    assert.doesNotMatch(app.innerHTML, /native-championship-title/);
    assert.equal(JSON.parse(saved).nativeSaveMaps.ints.championtime, 1,
      'cancelling from home leaves the native cooldown unchanged');
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
  }
});

test('disciple roster keeps the playable sect-master handover and persists native role writes', async () => {
  const before = saved;
  try {
    const handoverGame = createGame('掌門交接 UI 測試');
    const nextMaster = handoverGame.disciples[1];
    delete handoverGame.disciples[0].age;
    handoverGame.disciples[0].nativeAgeKnown = false;
    nextMaster.nativeJob = 20;
    const markedUnknownAge = {
      ...nextMaster, id: 7001, name: '年齡標記未知者', age: 20, nativeAgeKnown: false,
      nativeJob: 0, job: 'cultivate',
    };
    const missingAge = { ...nextMaster, id: 7002, name: '缺少年齡者', nativeJob: 0, job: 'cultivate' };
    delete missingAge.age;
    handoverGame.disciples.push(markedUnknownAge, missingAge);
    handoverGame.nativeSaveMaps = {
      ints: { job1: handoverGame.disciples[0].id, work2tar0boss: nextMaster.id },
      floats: {},
    };
    saved = JSON.stringify(handoverGame);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'overview' } }) } });
    assert.match(app.innerHTML, /年齡 未知\//,
      'the sect overview preserves an unknown age instead of displaying 18');
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'disciples' } }) } });

    assert.match(app.innerHTML, /掌門交接/);
    assert.match(app.innerHTML, /完整候選名冊規則、後續事件與原畫面仍待還原/);
    assert.match(app.innerHTML, /data-sect-master/);
    assert.match(app.innerHTML, /人物選項會標示掌門；原作選單外觀仍待比對/);
    assert.doesNotMatch(app.innerHTML, /<option value="7001"|<option value="7002"/,
      'unknown and missing ages are not offered in the regular handover selector');

    await handlers.get('click')({ target: { closest: () => ({
      dataset: { action: 'select-person', id: '7001' },
    }) } });
    assert.match(app.innerHTML, /data-native-age[^>]*>[\s\S]*?未知 \/ 上限/,
      'the disciple detail preserves unknown age instead of displaying 18');

    await handlers.get('change')({ target: {
      matches: (selector) => selector === '[data-sect-master]',
      dataset: {}, value: '7001',
    } });
    assert.equal(JSON.parse(saved).sectMasterId, handoverGame.disciples[0].id,
      'directly submitting an unknown-age candidate is rejected by the handover transaction');

    await handlers.get('change')({ target: {
      matches: (selector) => selector === '[data-sect-master]',
      dataset: {}, value: String(nextMaster.id),
    } });
    await new Promise((resolve) => setTimeout(resolve, 0));
    const persisted = JSON.parse(saved);
    assert.equal(persisted.sectMasterId, nextMaster.id);
    assert.equal(persisted.nativeSaveMaps.ints.job1, nextMaster.id);
    assert.equal(persisted.nativeSaveMaps.ints.work2tar0boss, -1);
    assert.equal(persisted.disciples[1].nativeJob, 1);
    assert.equal(persisted.disciples[1].nativeDojob1, true);
    assert.deepEqual(persisted.nativeHistoryEvents, []);
  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('native fresh-start defense switches write through to saved root.flags', async () => {
  const before = saved;
  const previousIndexedDB = globalThis.indexedDB;
  try {
    globalThis.indexedDB = undefined;
    saved = JSON.stringify(createGame('護山旗標 UI 測試', { initialTraits: [] }));
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });
    assert.match(app.innerHTML, /data-native-fight-target="2"/);

    await handlers.get('change')({ target: {
      matches: (selector) => selector === '[data-native-fight-target]',
      dataset: { nativeFightTarget: '2' },
      checked: true,
    } });

    const persisted = JSON.parse(saved);
    assert.equal(persisted.nativeSaveMaps.flags.fighttar2, true);
    assert.equal(persisted.nativeFightTargets[2], true);

    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });
    assert.match(app.innerHTML, /data-native-fight-target="2" checked/,
      'the saved native target renders as checked after a full UI reload');
  } finally {
    saved = before;
    globalThis.indexedDB = previousIndexedDB;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('assignment panel shows maintenance pricing only when nativeLevelL is known', async () => {
  const before = saved;
  try {
    const fixture = structuredClone(savedGame);
    const guest = fixture.disciples.find(({ guest: isGuest }) => isGuest);
    Object.assign(guest, {
      alive: true, leave: false, fly: false, isPet: false,
      job: 'cultivate', nativeJob: 0, nativeLevelL: 0, realm: 1,
    });
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await new Promise((resolve) => setTimeout(resolve, 0));
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });

    assert.match(app.innerHTML, /旬費 0\.1 靈石\/旬/);
    assert.doesNotMatch(app.innerHTML, /旬費 1 靈石\/旬/,
      'the fee uses the saved native level index instead of the prototype realm display field');

    delete guest.nativeLevelL;
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await new Promise((resolve) => setTimeout(resolve, 0));
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });

    const assignmentPanel = app.innerHTML.indexOf('class="assignment-panel"');
    const guestName = app.innerHTML.indexOf(`<b>${guest.name}</b>`, assignmentPanel);
    assert.notEqual(guestName, -1, 'the selected person remains visible in the assignment panel');
    const feeLabelEnd = app.innerHTML.indexOf('</small>', guestName);
    const guestRowLabel = app.innerHTML.slice(guestName, feeLabelEnd);
    assert.match(guestRowLabel, /旬費未知/,
      'missing native _level_l remains unknown even when a prototype realm is present');
    assert.doesNotMatch(guestRowLabel, /旬費 [\d.]+ 靈石\/旬/);

    Object.assign(guest, {
      alive: true, leave: false, fly: false, isPet: false, guest: false,
      nativeLiveKnown: true, nativeLeaveKnown: true, nativeIsPetKnown: true,
      nativeGuestKnown: true, nativeFlyKnown: false,
      nativeOverviewEligibilityKnown: false,
      nativeLevelL: 0,
    });
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    await new Promise((resolve) => setTimeout(resolve, 0));
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'tab', tab: 'production' } }) } });

    const lifecycleAssignmentPanel = app.innerHTML.indexOf('class="assignment-panel"');
    const lifecycleGuestName = app.innerHTML.indexOf(`<b>${guest.name}</b>`, lifecycleAssignmentPanel);
    assert.notEqual(lifecycleGuestName, -1, 'the row with an unresolved fly flag remains visible');
    const lifecycleFeeLabelEnd = app.innerHTML.indexOf('</small>', lifecycleGuestName);
    const lifecycleGuestRowLabel = app.innerHTML.slice(lifecycleGuestName, lifecycleFeeLabelEnd);
    assert.match(lifecycleGuestRowLabel, /旬費未知/,
      'an unresolved ctoday lifecycle route does not display a definite maintenance fee');
    assert.doesNotMatch(lifecycleGuestRowLabel, /旬費 [\d.]+ 靈石\/旬/);

  } finally {
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('native xun completion discloses unknown experience and preserves the saved exp', async () => {
  const before = saved;
  const previousSetTimeout = globalThis.setTimeout;
  const previousClearTimeout = globalThis.clearTimeout;
  const scheduled = [];
  try {
    const fixture = createGame('未知修為提示 UI 測試', { initialTraits: [] });
    const founder = fixture.disciples[0];
    founder.exp = 0;
    founder.nativeEffectsKnown = false;
    fixture.gameSpeedIndex = 0;
    const previousSeasonCount = fixture.seasonCount;
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    globalThis.setTimeout = (callback, delay) => {
      scheduled.push({ callback, delay });
      return scheduled.length;
    };
    globalThis.clearTimeout = () => {};
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'next-season' } }) } });
    const tick = scheduled.find(({ delay }) => delay === 500);
    assert.ok(tick, 'the native fast speed queues one half-second xun update');
    tick.callback();

    const persisted = JSON.parse(saved);
    assert.equal(persisted.seasonCount, previousSeasonCount + 1);
    assert.equal(persisted.disciples[0].exp, 0,
      'the native save does not persist a local estimate for unknown cday inputs');
    assert.match(toast.textContent, /1 位人物缺少原生修為計算資料，本旬未套用估算增量/);
  } finally {
    globalThis.setTimeout = previousSetTimeout;
    globalThis.clearTimeout = previousClearTimeout;
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('native xun recovery notice names unknown age and preserves its saved placeholder', async () => {
  const before = saved;
  const previousSetTimeout = globalThis.setTimeout;
  const previousClearTimeout = globalThis.clearTimeout;
  const scheduled = [];
  try {
    const fixture = createGame('未知年齡恢復提示 UI 測試', { initialTraits: [] });
    const person = fixture.disciples[0];
    Object.assign(person, {
      age: 40,
      nativeAgeKnown: false,
      agecount: 1,
      onevent: true,
      nativeBorn: false,
      tags: [],
    });
    fixture.gameSpeedIndex = 0;
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    globalThis.setTimeout = (callback, delay) => {
      scheduled.push({ callback, delay });
      return scheduled.length;
    };
    globalThis.clearTimeout = () => {};
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'next-season' } }) } });
    const tick = scheduled.find(({ delay }) => delay === 500);
    assert.ok(tick, 'the native fast speed queues one half-second xun update');
    tick.callback();

    const persisted = JSON.parse(saved);
    assert.equal(persisted.disciples[0].age, 40,
      'the numeric placeholder marked unknown is not incremented or replaced');
    assert.equal(persisted.disciples[0].agecount, NATIVE_AGE_TICKS_PER_YEAR);
    assert.match(toast.textContent, /年齡或原生特質資料未解析.*未推定壽元上限或傷勢恢復/);
  } finally {
    globalThis.setTimeout = previousSetTimeout;
    globalThis.clearTimeout = previousClearTimeout;
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('native xun reports when an unresolved adday prefix stops the shared RNG stream', async () => {
  const before = saved;
  const previousSetTimeout = globalThis.setTimeout;
  const previousClearTimeout = globalThis.clearTimeout;
  const scheduled = [];
  let event81InvalidUsed = false;
  const rng = () => {
    if (!event81InvalidUsed && new Error().stack?.includes('advanceNativeEvent81Proposal')) {
      event81InvalidUsed = true;
      return '0.5';
    }
    return 0.99;
  };
  rng.rangeInt = (minInclusive, maxExclusive) => minInclusive === maxExclusive
    ? minInclusive
    : minInclusive + Math.floor(0.99 * (maxExclusive - minInclusive));
  rng.rangeFloat = (minInclusive, maxInclusive) => minInclusive + 0.99 * (maxInclusive - minInclusive);
  try {
    const fixture = createGame('共享亂數未知提示 UI 測試', { initialTraits: [] });
    const founder = fixture.disciples[0];
    Object.assign(founder, {
      age: 25, alive: true, fly: false, leave: false, onevent: false,
      isPet: false, guest: false, sexCode: 3, nativeLevelL: 0,
      nativeJob: 0, linggenId: 2, nativeRelationshipsKnown: true,
      nativePartnerKnown: true, partnerId: -1, nativePetIdKnown: true,
      nativePetId: -1, nativeConstructorListsKnown: true,
      apprenticeIds: [], friends: [], refriends: [], enemies: [], childrenIds: [], tags: [],
    });
    for (const person of fixture.disciples.slice(1)) {
      person.alive = false;
      person.age = 2;
    }
    fixture.gameSpeedIndex = 0;
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
    globalThis.setTimeout = (callback, delay) => {
      scheduled.push({ callback, delay });
      return scheduled.length;
    };
    globalThis.clearTimeout = () => {};
    const restoreNativeRandom = setNativeUnityRandomSource(rng);
    try {
      await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'next-season' } }) } });
      const tick = scheduled.find(({ delay }) => delay === 500);
      assert.ok(tick, 'the native fast speed queues one half-second xun update');
      tick.callback();
      assert.match(toast.textContent, /人際事件亂數前綴尚未解析/);
      assert.match(toast.textContent, /為避免錯用全域亂數/);
    } finally {
      restoreNativeRandom();
    }
  } finally {
    globalThis.setTimeout = previousSetTimeout;
    globalThis.clearTimeout = previousClearTimeout;
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('native xun completion discloses estimated W6 equipment output', async () => {
  const before = saved;
  const previousSetTimeout = globalThis.setTimeout;
  const previousClearTimeout = globalThis.clearTimeout;
  const scheduled = [];
  try {
    const fixture = createGame('W6 法器估算提示 UI 測試', { initialTraits: [] });
    fixture.workforceCounts.forge = 0;
    const floats = { money: 100, moneyspeed: 0 };
    for (let index = 0; index < 8; index += 1) {
      floats[`rock${index}`] = 1_000_000;
      floats[`rock${index}speed`] = 0;
    }
    floats.work6tar0speed = 100_000;
    floats.work6tar0time2 = 0;
    fixture.nativeSaveMaps = {
      flags: { work6build: true }, floats0: {}, floats, helps: {},
      ints: { work61lv: 1, work6tar0: 2, work6tar0lv: 1, work6tar0p0: 42, w6: 0 },
      sf: {},
    };
    fixture.nativeFloats = floats;
    fixture.gameSpeedIndex = 0;
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    globalThis.setTimeout = (callback, delay) => {
      scheduled.push({ callback, delay });
      return scheduled.length;
    };
    globalThis.clearTimeout = () => {};
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'next-season' } }) } });
    const tick = scheduled.find(({ delay }) => delay === 500);
    assert.ok(tick, 'the native fast speed queues one half-second xun update');
    tick.callback();

    assert.match(toast.textContent, /W6 本旬完成 1 件法器；類別、效果與名稱由原型估算，尚未與原 App 對照/);
  } finally {
    globalThis.setTimeout = previousSetTimeout;
    globalThis.clearTimeout = previousClearTimeout;
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

test('native xun gold-award notice reports the recovered unconstrained condition', async () => {
  const before = saved;
  const previousSetTimeout = globalThis.setTimeout;
  const previousClearTimeout = globalThis.clearTimeout;
  const scheduled = [];
  const rng = () => 0.5;
  rng.rangeInt = (minInclusive, maxExclusive) => (
    minInclusive === 7 && maxExclusive === 14 ? 10 : minInclusive
  );
  const restoreNativeRandom = setNativeUnityRandomSource(rng);
  try {
    const fixture = createGame('天梯金裝條件提示 UI 測試', {
      initialTraits: [], founderSexCode: 3,
    });
    const founder = fixture.disciples[0];
    fixture.disciples = [founder];
    Object.assign(founder, {
      nativeLevelL: 0,
      nativeLevelS: 0,
      nativeEffectsKnown: true,
      nativeRelationshipsKnown: true,
      nativePartnerKnown: true,
      partnerId: null,
      exp: 1000,
    });
    fixture.gameSpeedIndex = 0;
    saved = JSON.stringify(fixture);
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });

    globalThis.setTimeout = (callback, delay) => {
      scheduled.push({ callback, delay });
      return scheduled.length;
    };
    globalThis.clearTimeout = () => {};
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'next-season' } }) } });
    const tick = scheduled.find(({ delay }) => delay === 500);
    assert.ok(tick, 'the native fast speed queues one half-second xun update');
    tick.callback();

    assert.match(toast.textContent, /天梯修復進度 0→10\/100；新增 仙靈暖玉；新增金裝的原生佩戴條件已確認為無限制/);
    assert.doesNotMatch(toast.textContent, /金裝原生佩戴條件尚未還原|效果仍按估算處理/);
    const persisted = JSON.parse(saved);
    const awarded = persisted.equipment.find(({ name }) => name === '仙靈暖玉');
    assert.deepEqual(awarded.nativeConditions, {
      c0: [1, 1], c1: Array(8).fill(1), c2: Array(8).fill(1),
      c3: Array(9).fill(1), c4: Array(6).fill(1),
    });
  } finally {
    restoreNativeRandom();
    globalThis.setTimeout = previousSetTimeout;
    globalThis.clearTimeout = previousClearTimeout;
    saved = before;
    await handlers.get('click')({ target: { closest: () => ({ dataset: { action: 'reload' } }) } });
  }
});

const marketCases = [
  { name: 'maximum Float32 purchase', group: 'rock', index: 7, resourceId: 17, gd11: 0,
    direction: 'buy', requested: 0x7fffffff, money: 17_200_000_000, stock: 0, moneyAfter: 400_000_000, stockAfter: 42 },
  { name: 'buy with unknown Int64 sale bonus', group: 'grass', index: 0, resourceId: 2, gd11: 9_007_199_254_740_992n,
    direction: 'buy', requested: 1, money: 100.5, stock: 1, moneyAfter: 60.5, stockAfter: 2 },
  { name: 'refuse overflow sale', group: 'rock', index: 7, resourceId: 17, gd11: 900,
    direction: 'sell', requested: 1, money: 100, stock: 1, moneyAfter: 100, stockAfter: 1 },
];

for (const backend of ['localStorage', 'IndexedDB']) {
  for (const row of marketCases) {
    test(`market UI: ${row.name} using ${backend}`, async (t) => {
      const prior = saved;
      const priorDB = globalThis.indexedDB;
      const click = (dataset) => handlers.get('click')({ target: { closest: () => ({ dataset }) } });
      t.after(async () => {
        globalThis.indexedDB = priorDB;
        saved = prior;
        await click({ action: 'reload' });
        await click({ action: 'tab', tab: 'overview' });
      });
      globalThis.indexedDB = backend === 'IndexedDB' ? memoryIndexedDB : undefined;
      const key = row.group + row.index;
      const fixture = createGame('市場帳本測試');
      fixture.nativeFloats = { money: row.money, [key]: row.stock };
      fixture.nativeSaveMaps = { ints: {}, floats: { ...fixture.nativeFloats }, sf: { gd11: row.gd11 } };
      fixture.resources.stones = row.money;
      fixture.resources.nativeItems[row.resourceId] = row.stock;
      if (key === 'grass0') fixture.resources.herbs = row.stock;
      assert.ok(await saveGameAsync(fixture));
      await click({ action: 'reload' });
      await click({ action: 'tab', tab: 'market' });
      await click({ action: 'native-market-amount', amount: String(row.requested) });

      const button = (direction) => app.innerHTML.match(new RegExp(
        `<button[^>]*data-action="native-market-trade" data-direction="${direction}" data-group="${row.group}" data-index="${row.index}" data-amount="${row.requested}"[^>]*>`,
      ))?.[0];
      const tradeButton = button(row.direction);
      assert.ok(tradeButton, 'the quoted action is rendered');
      const refused = row.direction === 'sell';
      assert.equal(tradeButton.includes('disabled'), refused);
      if (typeof row.gd11 === 'bigint') {
        assert.equal((app.innerHTML.match(/data-direction="sell"[^>]*disabled/g) ?? []).length, 16);
      }
      const before = saved;
      const recordBefore = memoryIndexedDB.currentSave();
      const localWrites = t.mock.method(globalThis.localStorage, 'setItem');
      // Exercise the handler even for a stale, previously enabled sell button.
      await click({ action: 'native-market-trade', direction: row.direction, group: row.group,
        index: String(row.index), amount: String(row.requested) });
      await new Promise((resolve) => setImmediate(resolve));
      if (refused) {
        assert.match(toast.className, /warning/);
        assert.doesNotMatch(toast.textContent, /收入/);
        assert.equal(saved, before);
        assert.equal(localWrites.mock.callCount(), 0);
        assert.equal(memoryIndexedDB.currentSave(), recordBefore);
      } else {
        assert.match(toast.className, /success/);
        assert.match(toast.textContent, /買入/);
      }
      assert.ok(app.innerHTML.includes(`可用靈石</small><b>${row.moneyAfter.toLocaleString('zh-TW')}</b>`));
      const marketRow = app.innerHTML.split('<article class="native-market-row">')
        .find((markup) => markup.includes(`<small>${key}</small>`));
      assert.ok(marketRow?.includes(`庫存 <b>${row.stockAfter}</b>`));
      const copies = [parseLosslessJson(saved), loadSavedGame()];
      if (backend === 'IndexedDB') {
        // With localStorage omitted, the database read cannot fall back to its mirror.
        copies.push(parseLosslessJson(memoryIndexedDB.currentSave().serialized));
        copies.push(await loadSavedGameAsync(null, memoryIndexedDB));
      }
      for (const copy of copies) {
        for (const ledger of [copy.nativeFloats, copy.nativeSaveMaps.floats]) {
          assert.equal(ledger.money, row.moneyAfter);
          assert.equal(ledger[key], row.stockAfter);
        }
        assert.equal(copy.resources.stones, row.moneyAfter);
        assert.equal(copy.resources.nativeItems[row.resourceId], row.stockAfter);
        if (key === 'grass0') assert.equal(copy.resources.herbs, row.stockAfter);
        assert.equal(copy.nativeSaveMaps.sf.gd11, row.gd11);
      }
    });
  }
}

test('market trade restores keyboard focus and leaves mouse focus alone', async () => {
  const prior = saved;
  const priorDB = globalThis.indexedDB;
  const click = (button, detail = 0) => handlers.get('click')({ detail, target: { closest: () => button } });
  const makeFocusTarget = ({ disabled = false, tabIndex } = {}) => ({
    disabled,
    tabIndex,
    focusCalls: [],
    focus(options) { this.focusCalls.push(options); },
  });
  const keyboardButton = {
    dataset: { action: 'native-market-trade', direction: 'buy', group: 'grass', index: '0', amount: '1' },
    disabled: false,
  };
  const resetMarket = async () => {
    nativeMarketFocusButtonSelector = null;
    const fixture = createGame('市集焦點回歸測試');
    fixture.nativeFloats = { money: 100.5, grass0: 1 };
    fixture.nativeSaveMaps = { ints: {}, floats: { money: 100.5, grass0: 1 }, sf: { gd11: 0 } };
    fixture.resources.stones = 100.5;
    fixture.resources.herbs = 1;
    fixture.resources.nativeItems[2] = 1;
    saved = JSON.stringify(fixture);
    await click({ dataset: { action: 'reload' }, disabled: false });
    await click({ dataset: { action: 'tab', tab: 'market' }, disabled: false });
    assert.match(app.innerHTML, /data-action="native-market-trade" data-direction="buy" data-group="grass" data-index="0" data-amount="1"/);
  };

  try {
    globalThis.indexedDB = undefined;

    await resetMarket();
    nativeMarketFocusButton = makeFocusTarget();
    nativeMarketFocusHeading = makeFocusTarget({ tabIndex: -1 });
    await click(keyboardButton, 0);
    assert.equal(nativeMarketFocusButton.focusCalls.length, 1, 'keyboard activation restores focus to the matching trade button');
    assert.equal(nativeMarketFocusButtonSelector,
      '[data-action="native-market-trade"][data-direction="buy"][data-group="grass"][data-index="0"]');
    assert.deepEqual(nativeMarketFocusButton.focusCalls[0], { preventScroll: true });
    assert.equal(nativeMarketFocusHeading.focusCalls.length, 0);
    assert.match(app.innerHTML, /<h1 tabindex="-1">百寶閣<\/h1>/,
      'the market heading in the rendered page is programmatically focusable');

    await resetMarket();
    nativeMarketFocusButton = makeFocusTarget({ disabled: true });
    nativeMarketFocusHeading = makeFocusTarget({ tabIndex: -1 });
    await click(keyboardButton, 0);
    assert.equal(nativeMarketFocusButton.focusCalls.length, 0, 'a disabled matching button is not focused');
    assert.equal(nativeMarketFocusButtonSelector,
      '[data-action="native-market-trade"][data-direction="buy"][data-group="grass"][data-index="0"]');
    assert.equal(nativeMarketFocusHeading.tabIndex, -1, 'the fallback heading can receive programmatic focus');
    assert.equal(nativeMarketFocusHeading.focusCalls.length, 1, 'keyboard activation falls back to the market heading');
    assert.deepEqual(nativeMarketFocusHeading.focusCalls[0], { preventScroll: true });

    await resetMarket();
    nativeMarketFocusButton = makeFocusTarget();
    nativeMarketFocusHeading = makeFocusTarget({ tabIndex: -1 });
    await click(keyboardButton, 1);
    assert.equal(nativeMarketFocusButton.focusCalls.length, 0, 'mouse activation does not invoke keyboard focus restoration');
    assert.equal(nativeMarketFocusHeading.focusCalls.length, 0);
    assert.equal(nativeMarketFocusButtonSelector, null, 'mouse activation does not query keyboard focus targets');
  } finally {
    nativeMarketFocusButton = null;
    nativeMarketFocusButtonSelector = null;
    nativeMarketFocusHeading = null;
    globalThis.indexedDB = priorDB;
    saved = prior;
    await click({ dataset: { action: 'reload' }, disabled: false });
    await click({ dataset: { action: 'tab', tab: 'overview' }, disabled: false });
  }
});
