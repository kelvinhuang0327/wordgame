import assert from 'node:assert/strict';
import { writeFile } from 'node:fs/promises';
import { createGame, SAVE_KEY } from '../../../../src/game.mjs';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require('../../../../node_modules/playwright-core');
const executablePath = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const baseUrl = process.env.E2E_BASE_URL ?? 'http://127.0.0.1:4174/';
const outputDir = new URL('./artifacts/', import.meta.url);
const browserErrors = [];
const game = createGame('瀏覽器隔離測試門派');
const maxId = Math.max(...game.disciples.map(({ id }) => Number(id) || 0));
const candidate = {
  ...game.disciples[0], id: maxId + 100, name: '端到端測試弟子', age: 18,
  alive: true, leave: false, guest: false, isPet: false, onevent: false, fly: false,
  nativeJob: -1, job: 'guard', attack: 0, maxAttack: 12, injury: 1,
};
game.disciples.push(candidate);
game.resources.pillItems[0] = 20;
game.resources.pills = Object.values(game.resources.pillItems).reduce((sum, count) => sum + count, 0);
const browser = await chromium.launch({ headless: true, executablePath, args: ['--no-sandbox'] });
try {
  const context = await browser.newContext({ viewport: { width: 1440, height: 1000 }, deviceScaleFactor: 1 });
  const page = await context.newPage();
  page.on('pageerror', (error) => browserErrors.push(String(error)));
  page.on('console', (message) => { if (message.type() === 'error') browserErrors.push(message.text()); });
  await page.addInitScript(({ key, value }) => localStorage.setItem(key, value), { key: SAVE_KEY, value: JSON.stringify(game) });
  const response = await page.goto(baseUrl, { waitUntil: 'networkidle' });
  assert.equal(response?.status(), 200, 'application entry must load');
  await page.locator('[data-action="tab"][data-tab="battle"]').click();
  await page.locator('[data-action="battle-roster-open"]').click();
  assert.equal(await page.locator('[data-fightteam-modal]').count(), 1, 'team roster modal opens');
  assert.equal(await page.locator(`[data-team="${candidate.id}"]`).isChecked(), true, 'native -1 candidate is selected on entry');
  const before = await page.evaluate((key) => JSON.parse(localStorage.getItem(key)), SAVE_KEY);
  await page.screenshot({ path: new URL('./artifacts/combat-roster-before-heal.png', import.meta.url).pathname, fullPage: true });
  await page.locator('[data-action="heal-all"]').click();
  await page.waitForFunction(({ key, id }) => {
    const state = JSON.parse(localStorage.getItem(key) ?? 'null');
    const person = state?.disciples?.find(({ id: personId }) => personId === id);
    return person?.attack > 0 && state?.resources?.pillItems?.[0] < 20;
  }, { key: SAVE_KEY, id: candidate.id }, { timeout: 5000 });
  const after = await page.evaluate((key) => JSON.parse(localStorage.getItem(key)), SAVE_KEY);
  assert.ok(after.disciples.find(({ id }) => id === candidate.id).attack > 0, 'healing control restores selected injured member');
  assert.ok(after.resources.pillItems[0] < before.resources.pillItems[0], 'healing consumes restorative stock');
  assert.equal(await page.locator('[data-fightteam-modal]').count(), 1, 'modal remains open after healing');
  assert.match(await page.locator('#toast').textContent(), /已治療 1 名弟子/);
  await page.locator('[data-action="battle-roster-close"]').click();
  assert.equal(await page.locator('[data-fightteam-modal]').count(), 0, 'confirm closes the roster modal');
  assert.deepEqual(browserErrors, [], 'browser emits no page or console errors');
  await page.screenshot({ path: new URL('./artifacts/combat-after-confirm.png', import.meta.url).pathname, fullPage: true });
  await context.close();

  const mobileGame = structuredClone(game);
  for (let index = 0; index < 15; index += 1) {
    mobileGame.disciples.push({
      ...mobileGame.disciples[0], id: maxId + 200 + index, name: `捲動測試弟子${index + 1}`,
      nativeJob: -1, job: 'guard', age: 18, alive: true, leave: false, guest: false,
      isPet: false, onevent: false, fly: false,
    });
  }
  const mobileContext = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  const mobilePage = await mobileContext.newPage();
  mobilePage.on('pageerror', (error) => browserErrors.push(String(error)));
  mobilePage.on('console', (message) => { if (message.type() === 'error') browserErrors.push(message.text()); });
  await mobilePage.addInitScript(({ key, value }) => localStorage.setItem(key, value), { key: SAVE_KEY, value: JSON.stringify(mobileGame) });
  const mobileResponse = await mobilePage.goto(baseUrl, { waitUntil: 'networkidle' });
  assert.equal(mobileResponse?.status(), 200, 'mobile emulation entry must load');
  await mobilePage.locator('[data-action="tab"][data-tab="battle"]').click();
  await mobilePage.locator('[data-action="battle-roster-open"]').click();
  const mobileMetrics = await mobilePage.evaluate(() => {
    const panel = document.querySelector('[data-fightteam-modal] .fightteam-panel');
    const roster = document.querySelector('[data-fightteam-modal] .fightteam-roster');
    const rect = panel.getBoundingClientRect();
    return { viewportWidth: innerWidth, documentWidth: document.documentElement.scrollWidth, panelWidth: rect.width, panelLeft: rect.left, rosterClientHeight: roster.clientHeight, rosterScrollHeight: roster.scrollHeight, rosterOverflowY: getComputedStyle(roster).overflowY };
  });
  assert.ok(mobileMetrics.documentWidth <= mobileMetrics.viewportWidth, 'mobile layout has no horizontal page overflow');
  assert.ok(mobileMetrics.panelWidth <= mobileMetrics.viewportWidth, 'roster panel fits the mobile viewport');
  assert.ok(mobileMetrics.rosterScrollHeight > mobileMetrics.rosterClientHeight, 'long roster scrolls inside its viewport');
  assert.ok(['auto', 'scroll'].includes(mobileMetrics.rosterOverflowY), 'roster exposes a scrollable overflow mode');
  await mobilePage.screenshot({ path: new URL('./artifacts/combat-roster-mobile.png', import.meta.url).pathname, fullPage: true });
  await mobileContext.close();
  assert.deepEqual(browserErrors, [], 'browser emits no page or console errors');
  const result = { status: 'PASS_REAL_BROWSER_FUNCTIONAL', browser: 'Google Chrome via playwright-core', route: 'battle roster', desktop: { viewport: '1440x1000', assertions: ['HTTP 200 entry','native -1 roster selection','team heal changes attack and inventory','modal remains open after treatment','treatment toast','confirm closes modal','no browser errors'] }, mobile: { viewport: '390x844', metrics: mobileMetrics, assertions: ['no horizontal overflow','panel fits viewport','long roster scrolls inside modal'] }, browserErrors };
  await writeFile(new URL('./artifacts/browser-e2e.json', import.meta.url), JSON.stringify(result, null, 2) + '\n');
  console.log(JSON.stringify(result));
  await context.close();
} finally { await browser.close(); }
