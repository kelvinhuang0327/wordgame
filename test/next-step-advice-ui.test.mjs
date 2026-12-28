import test from 'node:test';
import assert from 'node:assert/strict';
import { advanceSeason, assignJob, createGame, SAVE_KEY } from '../src/game.mjs';
import { getNextStepAdvice, getStarterChecklist } from '../src/next-step-advice.mjs';
import { freshGame, SCENARIOS } from './helpers/next-step-scenarios.mjs';

const CHECKLIST_KEY = 'wordgame-ui-starter-checklist-v1';
const handlers = new Map();
const storage = new Map();
let focused = null;

/** Finds the first element whose own tag matches the last part of a selector. */
function findTag(markup, selector) {
  const last = selector.trim().split(/\s+/).at(-1);
  const wanted = [...last.matchAll(/\.([\w-]+)|\[([\w-]+)(?:="([^"]*)")?\]|^([a-z]+)/g)];
  assert.ok(wanted.length > 0, `selector is understood: ${selector}`);
  return [...markup.matchAll(/<([a-z][\w-]*)((?:\s+[\w-]+(?:="[^"]*")?)*)\s*\/?>/g)].find(([, tag, attributes]) =>
    wanted.every(([, className, attribute, value, tagName]) => {
      if (tagName) return tag === tagName;
      if (className) return attributes.match(/\sclass="([^"]*)"/)?.[1].split(/\s+/).includes(className);
      return value === undefined
        ? new RegExp(`\\s${attribute}(?:=|\\s|$)`).test(attributes)
        : attributes.includes(` ${attribute}="${value}"`);
    }))?.[0] ?? null;
}

const app = {
  innerHTML: '',
  addEventListener(type, handler) { handlers.set(type, handler); },
  querySelector(selector) {
    const tag = findTag(this.innerHTML, selector);
    if (!tag) return null;
    return {
      tabIndex: /^<(button|select|input)\b/.test(tag) ? 0 : -1,
      // The mobile header button is display:none at desktop width.
      offsetParent: selector.startsWith('.app-header__mobile-action') ? null : {},
      focus() { focused = { selector, tag }; },
    };
  },
};

globalThis.localStorage = {
  getItem: (key) => storage.get(key) ?? null,
  setItem: (key, value) => { storage.set(key, value); },
  removeItem: (key) => { storage.delete(key); },
};
globalThis.document = {
  querySelector: (selector) => (selector === '#app' ? app : selector === '#toast' ? { textContent: '', className: '' } : null),
  addEventListener() {},
};
globalThis.FormData = class {
  get(name) {
    return { sectName: '新手宗', founderSurname: '新', founderGivenName: '手', founderSexCode: '3' }[name] ?? null;
  }

  getAll() { return []; }
};

// The page only offers in-game actions once it starts with a readable save.
storage.set(SAVE_KEY, JSON.stringify(freshGame()));
await import('../src/main.mjs');

const click = (dataset) => handlers.get('click')({ target: { closest: () => ({ dataset, disabled: false }) } });
const settle = () => new Promise((resolve) => { setTimeout(resolve, 0); });
const savedText = () => storage.get(SAVE_KEY);

/** Picks an option in the rendered select that carries `attribute`. */
async function choose(attribute, value) {
  const tag = app.innerHTML.match(new RegExp(`<select[^>]*\\sdata-${attribute}[^>]*>`))?.[0];
  assert.ok(tag, `a select with data-${attribute} is rendered`);
  const dataset = Object.fromEntries([...tag.matchAll(/\sdata-([\w-]+)(?:="([^"]*)")?/g)]
    .map(([, name, text]) => [name.replace(/-(\w)/g, (_, letter) => letter.toUpperCase()), text ?? '']));
  await handlers.get('change')({ target: { dataset, value: String(value), matches: (selector) => selector === `[data-${attribute.replace(/=.*/, '')}]` } });
  await settle();
}

const selectedIn = (attribute) => app.innerHTML
  .match(new RegExp(`<select[^>]*\\sdata-${attribute}[^>]*>[\\s\\S]*?</select>`))?.[0]
  .match(/<option value="([^"]*)" selected\s*>/)?.[1];

async function load(game) {
  storage.set(SAVE_KEY, JSON.stringify(game));
  await click({ action: 'reload' });
  await click({ action: 'tab', tab: 'overview' });
  await settle();
  focused = null;
}

async function startNewSect() {
  await click({ action: 'new-game-start' });
  assert.match(app.innerHTML, /<form id="start-form"/);
  handlers.get('submit')({ target: { id: 'start-form' }, preventDefault() {} });
  await settle();
}

/** Reads a real button out of the markup, so a click can only use what is rendered. */
function buttonIn(markup, pattern) {
  const tag = [...markup.matchAll(/<button\b[^>]*>/g)].map(([text]) => text).find((text) => pattern.test(text));
  assert.ok(tag, `a button matching ${pattern} is rendered`);
  // A plain enabled <button> is what makes Tab, Enter and Space work.
  assert.doesNotMatch(tag, /\sdisabled|tabindex=/);
  return Object.fromEntries([...tag.matchAll(/\sdata-([\w-]+)="([^"]*)"/g)]
    .map(([, name, value]) => [name.replace(/-(\w)/g, (_, letter) => letter.toUpperCase()), value]));
}

const panel = (name) => app.innerHTML.match(new RegExp(`<section class="panel ${name}"[\\s\\S]*?</section>`))?.[0] ?? '';

for (const { name, build, expect } of SCENARIOS) {
  test(`overview shows and opens each advice: ${name}`, async () => {
    const game = build();
    await load(game);
    const shown = panel('next-step-panel');
    assert.ok(app.innerHTML.indexOf('next-step-panel') < app.innerHTML.indexOf('home-master-overview'), 'advice comes first');
    assert.deepEqual([...shown.matchAll(/data-next-step="([\w-]+)"/g)].map(([, id]) => id), expect);

    for (const [index, id] of expect.entries()) {
      await load(game);
      const advice = getNextStepAdvice(game)[index];
      const row = panel('next-step-panel').match(new RegExp(`<li class="next-step" data-next-step="${id}">[\\s\\S]*?</li>`))[0];
      assert.ok(row.includes(advice.title) && row.includes(advice.reason));
      const saveBefore = savedText();
      await click(buttonIn(row, /data-action="tab"/));
      assert.match(app.innerHTML, advice.tab === 'market' || advice.tab === 'exploration'
        ? new RegExp(advice.tab === 'market' ? '<h1>百寶閣' : '<h1>秘境名錄')
        : new RegExp(`data-tab="${advice.tab}"[^>]*aria-current="page"`));
      assert.ok(focused, `${id} lands on a section of the ${advice.tab} page`);
      assert.equal(savedText(), saveBefore, 'opening advice does not write the save');
    }
  });
}

test('every starter step opens the section it names', async () => {
  const game = freshGame();
  for (const step of getStarterChecklist(game)) {
    await load(game);
    await click({ action: 'tab', tab: step.tab, focus: step.section });
    assert.ok(focused, `${step.id} lands on ${step.section}`);
  }
});

test('a choice set aside to read a profile reopens from its advice', async () => {
  await load(SCENARIOS.find(({ expect }) => expect[0] === 'pending-choice').build());
  assert.match(app.innerHTML, /native-choice-panel/);
  const key = app.innerHTML.match(/data-choice-key="([^"]+)"/)?.[1];
  await click({ action: 'native-history-person', personId: '2', choiceKey: key ?? 'resolve-native-auto-recruitment:164:1:5' });
  await click({ action: 'tab', tab: 'overview' });
  assert.doesNotMatch(app.innerHTML, /native-choice-panel/);
  await click(buttonIn(panel('next-step-panel'), /data-focus="pending-choice"/));
  assert.match(app.innerHTML, /native-choice-panel/);
  assert.match(focused.tag, /^<button/);
});

test('starter checklist appears for a new sect, closes, and reopens from settings', async () => {
  storage.clear();
  await load(freshGame('舊有宗門'));
  assert.equal(panel('starter-checklist'), '', 'an existing save is not given the beginner list');

  await startNewSect();
  assert.match(app.innerHTML, /新手宗/);
  let list = panel('starter-checklist');
  assert.match(list, /新手清單 0 \/ 5/);
  assert.equal((list.match(/data-starter-step=/g) ?? []).length, 5);
  assert.equal(storage.get(CHECKLIST_KEY), 'open');
  assert.doesNotMatch(savedText(), /starter|checklist/i, 'the display setting stays out of the save');

  await click(buttonIn(list, /starter-checklist-close/));
  assert.equal(panel('starter-checklist'), '');
  assert.equal(storage.get(CHECKLIST_KEY), 'closed');
  assert.equal(focused.selector, '.next-step-panel', 'keyboard focus moves to what replaced the list');
  assert.notEqual(panel('next-step-panel'), '', 'closing the list keeps the advice');

  await click({ action: 'tab', tab: 'settings' });
  await click(buttonIn(app.innerHTML, /data-starter-checklist-setting aria-pressed="false"/));
  assert.match(app.innerHTML, /data-starter-checklist-setting aria-pressed="true"/);
  assert.equal(focused.selector, '[data-starter-checklist-setting]');
  assert.equal(storage.get(CHECKLIST_KEY), 'open');
  await click({ action: 'tab', tab: 'overview' });
  list = panel('starter-checklist');
  assert.match(list, /新手清單 0 \/ 5/);

  const played = JSON.parse(savedText());
  Object.assign(played, { seasonCount: 5, month: 2, xun: 3, bookWriterId: 0 });
  await load(played);
  list = panel('starter-checklist');
  assert.match(list, /新手清單 2 \/ 5/, 'progress is read back from the game state');
  assert.match(list, /data-starter-step="first-xun" data-done="true"/);
  assert.match(list, /data-starter-step="first-merit" data-done="false"/);
});

test('blocked browser storage does not break closing the list', async () => {
  const { setItem } = globalThis.localStorage;
  await load(freshGame());
  await startNewSect();
  globalThis.localStorage.setItem = () => { throw new Error('blocked'); };
  try {
    await click(buttonIn(panel('starter-checklist'), /starter-checklist-close/));
    assert.equal(panel('starter-checklist'), '');
  } finally {
    globalThis.localStorage.setItem = setItem;
  }
});

test('a new sect is led to name its exploration leader', async () => {
  storage.clear();
  await load(freshGame());
  await startNewSect();
  const step = panel('starter-checklist').match(/<li[^>]*data-starter-step="first-exploration"[\s\S]*?<\/li>/)[0];
  assert.match(step, /先指定隊長/);
  await click(buttonIn(step, /data-action="tab"/));
  assert.equal(selectedIn('exploration-leader'), '', 'nobody is preselected');
  assert.match(app.innerHTML, /尚未指定隊長，探索停滯/);

  await choose('exploration-leader', 0);
  assert.equal(selectedIn('exploration-leader'), '0', 'the founder is person 0 and can lead');
  assert.doesNotMatch(app.innerHTML, /尚未指定隊長/);
  await click({ action: 'tab', tab: 'overview' });
  assert.doesNotMatch(panel('next-step-panel'), /missing-leader/);
  await click({ action: 'tab', tab: 'exploration' });
  await choose('exploration-leader', '');
  assert.equal(selectedIn('exploration-leader'), '');
  assert.match(app.innerHTML, /尚未指定隊長/);
});

for (const [jobId, lastTarget] of [['alchemy', 10], ['forge', 7]]) {
  test(`the workshop page appoints a manager who works on any ${jobId} target`, async () => {
    for (const targetId of [0, 1, lastTarget]) {
      const game = createGame('工坊宗');
      for (const person of game.disciples.slice(0, 2)) Object.assign(person, { realm: 9, layer: 0 });
      assignJob(game, 2, jobId);
      game.workforceCounts[jobId] = 1;
      Object.assign(game.resources, { stones: 9999, herbs: 9999, ore: 9999 });
      for (let id = 0; id < 64; id += 1) game.resources.nativeItems[id] = 9999;
      await load(game);
      await click({ action: 'tab', tab: 'production' });
      const manager = `work-manager="${jobId}"`;
      assert.equal(selectedIn(manager), '');
      await choose(manager, 2);
      await choose(`production-target="${jobId}"`, targetId);
      assert.equal(selectedIn(`production-target="${jobId}"`), String(targetId));
      assert.equal(selectedIn(manager), '2', 'changing the target keeps the manager');

      const saved = JSON.parse(savedText());
      advanceSeason(saved, () => 0.99);
      assert.ok(saved.production[jobId] > 0, `target ${targetId} makes progress`);
    }
  });
}
