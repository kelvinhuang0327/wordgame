import test from 'node:test';
import assert from 'node:assert/strict';
import { PassThrough } from 'node:stream';
import {
  browserRunMode, createConnection, findChrome, openPage, overflowProblem, problemFromEvent, startGameServer,
} from './browser/chrome.mjs';

const TIMES = { timeoutMs: 200, pollMs: 5 };

/**
 * A stand-in for Chrome: `answer` gets each command and returns its result. Replies
 * are cut into small pieces, because a pipe can split them anywhere.
 */
function fakeChrome(answer = () => ({})) {
  const input = new PassThrough();
  const output = new PassThrough();
  const connection = createConnection(input, output, TIMES);
  const send = (message) => {
    const bytes = Buffer.from(`${JSON.stringify(message)}\0`);
    for (let at = 0; at < bytes.length; at += 7) output.write(bytes.subarray(at, at + 7));
  };
  let received = '';
  input.on('data', (chunk) => {
    received += chunk;
    const messages = received.split('\0');
    received = messages.pop();
    for (const text of messages) {
      const { id, method, params } = JSON.parse(text);
      const reply = answer(method, params);
      if (reply) send({ id, ...(reply.error ? reply : { result: reply }) });
    }
  });
  return { connection, output, emit: (method, params, sessionId = 'tab') => send({ method, params, sessionId }) };
}

/** A tab whose scripts are answered by `run`, called with the arguments of the script. */
async function fakePage(run, commands = []) {
  const chrome = fakeChrome((method, params) => {
    commands.push([method, params]);
    if (method === 'Target.createTarget') return { targetId: 'target' };
    if (method === 'Target.attachToTarget') return { sessionId: 'tab' };
    if (method === 'Runtime.evaluate') return run(params.expression);
    return {};
  });
  return { ...chrome, page: await openPage(chrome.connection, TIMES) };
}

test('the browser test runs unless a machine outside CI skips it', () => {
  for (const [env, expected] of [
    [{}, 'run'], [{ CI: 'true' }, 'run'], [{ WORDGAME_BROWSER_TEST: '1' }, 'run'], [{ WORDGAME_BROWSER_TEST: 'skip' }, 'skip'],
  ]) assert.equal(browserRunMode(env), expected);
  assert.throws(() => browserRunMode({ CI: 'true', WORDGAME_BROWSER_TEST: 'skip' }), /not allowed in CI/);
});

test('a missing Chrome is an error, and CHROME_PATH is the only place looked at when set', () => {
  assert.equal(findChrome({}, (file) => file === '/usr/bin/chromium'), '/usr/bin/chromium');
  assert.equal(findChrome({ CHROME_PATH: '/my/chrome' }, () => true), '/my/chrome');
  assert.throws(() => findChrome({}, () => false), /Chrome was not found/);
  assert.throws(() => findChrome({ CHROME_PATH: '/my/chrome' }, (file) => file !== '/my/chrome'), /\/my\/chrome/);
});

test('replies reach their own command, even when they are split or in Chinese', async () => {
  const { connection, output } = fakeChrome((method) => ({
    Name: { sect: '瀏覽器宗' }, Refused: { error: { message: 'no such thing' } }, Silent: null,
  })[method]);
  const [name, refused] = await Promise.allSettled([connection.send('Name'), connection.send('Refused')]);
  assert.deepEqual(name.value, { sect: '瀏覽器宗' });
  assert.match(refused.reason.message, /Refused: no such thing/);
  await assert.rejects(connection.send('Silent'), /Silent took longer than 200 ms/);
  await assert.rejects(connection.nextEvent('Page.fileChooserOpened', 'tab'), /took longer/);
  const waiting = assert.rejects(connection.send('Silent'), /closed the connection/);
  output.destroy();
  await waiting;
  await assert.rejects(connection.send('Name'), /closed the connection/);
});

const consoleCall = (type) => ({ method: 'Runtime.consoleAPICalled', params: { type, args: [{ value: 'broken' }, { description: 'Error: x' }] } });
const logEntry = (level, text, url) => ({ method: 'Log.entryAdded', params: { entry: { level, text, url } } });
const notFound = 'Failed to load resource: the server responded with a status of 404 (Not Found)';
for (const [name, event, expected] of [
  ['an uncaught exception', { method: 'Runtime.exceptionThrown', params: { exceptionDetails: { text: 'Uncaught', exception: { description: 'TypeError: game is null' } } } }, /game is null/],
  ['a thrown value without a description', { method: 'Runtime.exceptionThrown', params: { exceptionDetails: { text: 'Uncaught (in promise)' } } }, /in promise/],
  ['console.error', consoleCall('error'), /console\.error: broken Error: x/],
  ['console.assert', consoleCall('assert'), /console\.assert/],
  ['console.warn', consoleCall('warning'), null],
  ['a script that is missing', logEntry('error', notFound, 'http://127.0.0.1:1/src/main.mjs'), /main\.mjs/],
  ['a private picture that a clone does not have', logEntry('error', notFound, 'http://127.0.0.1:1/public/assets/pill-icon.png'), null],
  ['a private picture that fails in another way', logEntry('error', 'Failed to load resource: net::ERR_FAILED', 'http://127.0.0.1:1/public/assets/a.png'), /ERR_FAILED/],
  ['an error without an address', logEntry('error', 'Refused to run a 404 script'), /Refused/],
  ['a warning in the log', logEntry('warning', 'slow'), null],
  ['a dialog nobody asked for', { method: 'Page.javascriptDialogOpening', params: { type: 'confirm', message: '確定？' } }, /confirm dialog: 確定？/],
  ['a crash', { method: 'Inspector.targetCrashed', params: {} }, /crashed/],
  ['ordinary traffic', { method: 'Page.loadEventFired', params: {} }, null],
]) {
  test(`${name} ${expected ? 'fails the run' : 'is fine'}`, async () => {
    const problem = problemFromEvent(event);
    if (expected) assert.match(problem, expected);
    else assert.equal(problem, null);

    const { page, emit } = await fakePage(() => ({ result: { value: true } }));
    emit(event.method, event.params, 'another tab');
    emit(event.method, event.params);
    await page.evaluate(() => true);
    assert.equal(page.problems.length, expected ? 1 : 0);
    if (expected) await assert.rejects(page.waitFor('anything', () => true), expected);
    else assert.equal(await page.waitFor('anything', () => true), true);
  });
}

test('a page that can be scrolled sideways is reported with what sticks out', () => {
  const measured = { name: 'settings', width: 390, contentWidth: 390, scrolled: 0, wide: [] };
  assert.equal(overflowProblem(measured, 390), null);
  assert.equal(overflowProblem({ ...measured, wide: ['div.row'] }, 390), null, 'a list that scrolls inside the page is fine');
  assert.match(overflowProblem({ ...measured, contentWidth: 431, scrolled: 41, wide: ['div.row'] }, 390), /settings: content is 431px wide.*div\.row/);
  assert.match(overflowProblem({ ...measured, scrolled: 1 }, 390), /scrolls 1px/);
  assert.match(overflowProblem({ ...measured, width: 1280, contentWidth: 1280 }, 390), /measured at 1280px/);
});

test('waiting survives a page change, and gives up with what it was waiting for', async () => {
  let asked = 0;
  const { page } = await fakePage(() => {
    asked += 1;
    if (asked === 1) return { error: { message: 'Execution context was destroyed.' } };
    if (asked === 2) return { exceptionDetails: { text: 'Uncaught', exception: { description: 'TypeError: null' } }, result: {} };
    return { result: { value: asked > 3 && asked < 5 } };
  });
  assert.equal(await page.waitFor('the page', () => true), true);
  assert.equal(asked, 4);
  await assert.rejects(page.waitFor('xun 9 is saved', () => false), /Waited 200 ms for: xun 9 is saved \(last result: false\)/);
});

test('only something a player could click is pressed', async () => {
  const commands = [];
  let point = null;
  const { page } = await fakePage(() => ({ result: { value: point } }), commands);
  await assert.rejects(page.press('[data-action="save"]'), /\[data-action="save"\] can be pressed/);
  assert.equal(commands.some(([method]) => method.startsWith('Input.')), false);
  point = { x: 12, y: 34 };
  await page.press('[data-action="save"]');
  assert.deepEqual(commands.filter(([method]) => method === 'Input.dispatchMouseEvent').map(([, { type, x, y }]) => [type, x, y]),
    [['mouseMoved', 12, 34], ['mousePressed', 12, 34], ['mouseReleased', 12, 34]]);
});

test('the game server starts on a free port and stops', async () => {
  const servers = await Promise.all([startGameServer(process.env), startGameServer(process.env)]);
  try {
    assert.notEqual(servers[0].url, servers[1].url);
    const response = await fetch(servers[0].url);
    assert.match(await response.text(), /<div id="app"/);
  } finally {
    await Promise.all(servers.map((server) => server.close()));
  }
  await assert.rejects(fetch(servers[0].url));
});
