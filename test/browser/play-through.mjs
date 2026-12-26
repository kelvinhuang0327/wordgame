/**
 * Opens the real page in Chrome and plays a short game: found a sect, advance, reload,
 * use a slot, export, import, restore, survive a failing IndexedDB, and look at every
 * main tab on a phone-sized window. Any JavaScript error fails the run.
 *
 *   npm run test:browser
 *   WORDGAME_BROWSER_TEST=skip npm run test:browser   (a machine without Chrome)
 */
import assert from 'node:assert/strict';
import { mkdir, mkdtemp, readdir, readFile, rm, writeFile } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { currentSeasonLabel, isValidGameSave, SAVE_KEY } from '../../src/game.mjs';
import { browserRunMode, launchChrome, openPage, overflowProblem, startGameServer } from './chrome.mjs';

const SECT = '瀏覽器宗';
const PHONE_WIDTH = 390;
const NEXT_SEASON = '[data-action="next-season"]';
const FALLBACK_WARNING = '進度已改存在備用位置';

async function play(page, url, downloads, step) {
  const saved = async () => JSON.parse(await page.evaluate((key) => localStorage.getItem(key), SAVE_KEY));
  const toast = (text) => page.waitFor(`the message 「${text}」`,
    (expected) => document.querySelector('#toast').textContent.includes(expected), text);
  const showsGame = (game) => page.waitFor(`the page shows ${game.sectName}, ${currentSeasonLabel(game)}`,
    (sect, date) => document.querySelector('.status-sect-card h2')?.textContent === sect
      && document.querySelector('.status-sect-card p')?.textContent === date,
    game.sectName, currentSeasonLabel(game));

  async function advance(xuns) {
    for (let xun = 0; xun < xuns; xun += 1) {
      const before = (await saved()).seasonCount;
      await page.press(NEXT_SEASON);
      await page.waitFor(`xun ${before + 1} is saved`,
        (key, count) => JSON.parse(localStorage.getItem(key)).seasonCount === count, SAVE_KEY, before + 1);
      await toast('已推演完成');
    }
    return saved();
  }

  async function openTab(tab) {
    await page.press(`.top-nav__item[data-tab="${tab}"]`);
    await page.waitFor(`the ${tab} tab`,
      (id) => document.querySelector(`.top-nav__item[data-tab="${id}"]`)?.classList.contains('is-active'), tab);
    // The slots are read after the page is drawn, which then draws it again.
    if (tab === 'settings') await slotIs('slot-1');
  }

  const slotIs = (id, ...texts) => page.waitFor(`${id} shows ${texts.join(' and ') || 'its content'}`, (slot, expected) => {
    const row = document.querySelector(`[data-save-slot="${slot}"]`);
    return row && expected.every((text) => row.textContent.includes(text));
  }, id, texts);

  await step('the start page opens', async () => {
    await page.open(url);
    await page.waitFor('the start form', () => document.querySelector('#start-form'));
  });

  await step('a new sect is founded and saved', async () => {
    await page.fill('#sect-name', SECT);
    await page.press('.start-form__submit');
    await toast(`${SECT}已立下山門並儲存`);
    await showsGame(await saved());
    assert.equal((await saved()).sectName, SECT);
  });

  let exported;
  await step('progress is still there after a reload', async () => {
    const played = await advance(3);
    await page.open(url);
    await showsGame(played);
    const next = await advance(1);
    assert.equal(next.seasonCount, played.seasonCount + 1, 'the game goes on from where it was');
  });

  await step('the game is stored in a slot', async () => {
    const live = await saved();
    await openTab('settings');
    await page.press('[data-save-slot="slot-1"] [data-action="save-slot-store"]');
    await toast('已存入「存檔 1」');
    await slotIs('slot-1', `${SECT}・${currentSeasonLabel(live)}`, '讀取');
  });

  await step('the game is exported to a file', async () => {
    const live = await saved();
    await page.press('[data-action="export"]');
    const deadline = Date.now() + 15_000;
    let file;
    while (!file) {
      file = (await readdir(downloads)).find((name) => name.endsWith('.json'));
      if (!file) {
        assert.ok(Date.now() < deadline, 'the exported file was downloaded');
        await new Promise((resolve) => { setTimeout(resolve, 50); });
      }
    }
    exported = { file: path.join(downloads, file), game: JSON.parse(await readFile(path.join(downloads, file), 'utf8')) };
    assert.ok(isValidGameSave(exported.game));
    assert.deepEqual([exported.game.sectName, exported.game.seasonCount], [SECT, live.seasonCount]);
  });

  let later;
  await step('the file is imported over later progress', async () => {
    later = await advance(3);
    await openTab('settings');
    await page.chooseFile('[data-action="import"]', exported.file);
    await toast('存檔已匯入並載入');
    await showsGame(exported.game);
    assert.equal((await saved()).seasonCount, exported.game.seasonCount);
  });

  await step('the automatic backup brings the later progress back', async () => {
    await openTab('settings');
    await slotIs('auto-backup', `${SECT}・${currentSeasonLabel(later)}`, '匯入檔案前的進度');
    await page.press('[data-save-slot="auto-backup"] [data-action="save-slot-restore"]');
    await toast('已還原自動備份');
    await showsGame(later);
    assert.equal((await saved()).seasonCount, later.seasonCount);
  });

  await step('progress survives an IndexedDB that refuses writes', async () => {
    await page.evaluate(() => {
      IDBObjectStore.prototype.put = () => { throw new DOMException('Out of space.', 'QuotaExceededError'); };
    });
    await page.press(NEXT_SEASON);
    await toast(FALLBACK_WARNING);
    const latest = await saved();
    assert.equal(latest.seasonCount, later.seasonCount + 1);
    await page.open(url);
    await showsGame(latest);
    assert.equal((await advance(1)).seasonCount, latest.seasonCount + 1, 'the latest progress was opened');
    assert.equal(await page.evaluate((text) => document.querySelector('#toast').textContent.includes(text), FALLBACK_WARNING), false);
  });

  await step(`no main tab scrolls sideways at ${PHONE_WIDTH}px`, async () => {
    await page.resize(PHONE_WIDTH, 844);
    const tabs = await page.evaluate(() => [...document.querySelectorAll('.top-nav__item')].map((node) => node.dataset.tab));
    assert.ok(tabs.length >= 5, `the main tabs were found: ${tabs}`);
    const problems = [];
    for (const tab of tabs) {
      await openTab(tab);
      const problem = overflowProblem(await page.measureWidth(tab), PHONE_WIDTH);
      if (problem) problems.push(problem);
    }
    assert.deepEqual(problems, []);
  });
}

/** Keep what is needed to understand a failure: the picture, the page and the logs. */
async function keepEvidence(directory, { page, chrome, log }) {
  await mkdir(directory, { recursive: true });
  const attempts = {
    'log.txt': async () => [...log, '', 'Page problems:', ...(page?.problems ?? []), '', 'Chrome:', chrome?.output ?? ''].join('\n'),
    ...(page && {
      'screenshot.png': () => page.screenshot(),
      'page.html': () => page.evaluate(() => document.documentElement.outerHTML),
    }),
  };
  for (const [name, read] of Object.entries(attempts)) {
    try {
      await writeFile(path.join(directory, name), await read());
    } catch (error) {
      console.error(`Could not keep ${name}: ${error.message}`);
    }
  }
  console.error(`Failure evidence: ${directory}`);
}

async function main(env) {
  if (browserRunMode(env) === 'skip') {
    console.log('NOT RUN: browser test skipped by WORDGAME_BROWSER_TEST=skip');
    return;
  }
  const downloads = await mkdtemp(path.join(os.tmpdir(), 'wordgame-downloads-'));
  const log = [];
  const note = (line) => { log.push(line); console.log(line); };
  let chrome;
  let server;
  let page;
  try {
    chrome = await launchChrome(env, { downloadDirectory: downloads });
    note(chrome.product);
    server = await startGameServer(env);
    page = await openPage(chrome.connection);
    let steps = 0;
    await play(page, server.url, downloads, async (name, work) => {
      const startedAt = Date.now();
      try {
        await work();
        page.assertNoProblems();
      } catch (error) {
        note(`not ok - ${name}\n${error.stack}`);
        throw error;
      }
      steps += 1;
      note(`ok ${steps} - ${name} (${Date.now() - startedAt} ms)`);
    });
    note(`PASS: ${steps} browser steps`);
  } catch (error) {
    if (!log.some((line) => line.startsWith('not ok'))) note(error.stack);
    await keepEvidence(env.BROWSER_FAILURE_DIR ?? path.join(os.tmpdir(), 'wordgame-browser-failure'), { page, chrome, log });
    process.exitCode = 1;
  } finally {
    await chrome?.close();
    await server?.close();
    await rm(downloads, { recursive: true, force: true });
  }
}

await main(process.env);
