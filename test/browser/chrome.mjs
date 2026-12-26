/**
 * Drives the Chrome that is already installed, with Node built-ins only. It speaks the
 * DevTools protocol over a pipe (`--remote-debugging-pipe`), so no port is opened.
 */
import { spawn } from 'node:child_process';
import { existsSync } from 'node:fs';
import { mkdtemp, rm } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const projectRoot = fileURLToPath(new URL('../..', import.meta.url));
const STEP_TIMEOUT_MS = 15_000;
const pause = (ms) => new Promise((resolve) => { setTimeout(resolve, ms); });

const CHROME_PATHS = Object.freeze([
  '/opt/google/chrome/chrome',
  '/usr/bin/google-chrome',
  '/usr/bin/chromium',
  '/usr/bin/chromium-browser',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
]);

/** 'run' or 'skip'. A machine without Chrome may skip; CI never may. */
export function browserRunMode(env) {
  if (env.WORDGAME_BROWSER_TEST !== 'skip') return 'run';
  if (env.CI) throw new Error('WORDGAME_BROWSER_TEST=skip is not allowed in CI.');
  return 'skip';
}

export function findChrome(env, exists = existsSync) {
  const candidates = env.CHROME_PATH ? [env.CHROME_PATH] : CHROME_PATHS;
  const found = candidates.find((candidate) => exists(candidate));
  if (found) return found;
  throw new Error(`Chrome was not found (${candidates.join(', ')}). Set CHROME_PATH, or WORDGAME_BROWSER_TEST=skip to skip outside CI.`);
}

/** Request, reply and event traffic over the two pipe ends; messages end in a zero byte. */
export function createConnection(input, output, { timeoutMs = STEP_TIMEOUT_MS } = {}) {
  const pending = new Map();
  const listeners = new Set();
  let nextId = 0;
  let closed = null;
  let chunks = [];

  function receive(message) {
    if (message.id === undefined) {
      for (const listener of [...listeners]) listener(message);
      return;
    }
    const request = pending.get(message.id);
    if (!request) return;
    if (message.error) request.reject(new Error(`${request.method}: ${message.error.message}`));
    else request.resolve(message.result);
  }

  output.on('data', (chunk) => {
    let start = 0;
    for (let end = chunk.indexOf(0); end !== -1; end = chunk.indexOf(0, start)) {
      const text = Buffer.concat([...chunks, chunk.subarray(start, end)]).toString('utf8');
      chunks = [];
      start = end + 1;
      receive(JSON.parse(text));
    }
    if (start < chunk.length) chunks.push(chunk.subarray(start));
  });
  const close = () => {
    closed ??= new Error('Chrome closed the connection.');
    for (const request of [...pending.values()]) request.reject(closed);
  };
  output.on('close', close);
  output.on('error', close);
  input.on('error', close);

  /** Settle `start`'s promise, or fail with `what` after the time limit. */
  async function withTimeout(what, start) {
    let timer;
    try {
      return await new Promise((resolve, reject) => {
        timer = setTimeout(() => reject(new Error(`${what} took longer than ${timeoutMs} ms.`)), timeoutMs);
        start(resolve, reject);
      });
    } finally {
      clearTimeout(timer);
    }
  }

  return {
    listen(listener) {
      listeners.add(listener);
      return () => listeners.delete(listener);
    },
    async send(method, params = {}, sessionId = undefined) {
      if (closed) throw closed;
      nextId += 1;
      const id = nextId;
      try {
        return await withTimeout(method, (resolve, reject) => {
          pending.set(id, { method, resolve, reject });
          input.write(`${JSON.stringify({ id, method, params, sessionId })}\0`);
        });
      } finally {
        pending.delete(id);
      }
    },
    async nextEvent(method, sessionId) {
      let stop = () => {};
      try {
        return await withTimeout(method, (resolve) => {
          stop = this.listen((message) => {
            if (message.method === method && message.sessionId === sessionId) resolve(message.params);
          });
        });
      } finally {
        stop();
      }
    },
  };
}

/** Files that only exist on a machine with the original app, so a clone never has them. */
const isMissingPrivateAsset = ({ text, url }) => /\b404\b/.test(text)
  && URL.canParse(url) && new URL(url).pathname.startsWith('/public/assets/');

/** What one browser event says went wrong, or null when nothing did. */
export function problemFromEvent({ method, params }) {
  if (method === 'Runtime.exceptionThrown') {
    const { exception, text } = params.exceptionDetails;
    return `Uncaught error: ${exception?.description ?? text}`;
  }
  if (method === 'Runtime.consoleAPICalled' && ['error', 'assert'].includes(params.type)) {
    return `console.${params.type}: ${params.args.map((arg) => arg.description ?? String(arg.value)).join(' ')}`;
  }
  if (method === 'Log.entryAdded' && params.entry.level === 'error' && !isMissingPrivateAsset(params.entry)) {
    return `Browser error: ${params.entry.text} ${params.entry.url ?? ''}`.trim();
  }
  if (method === 'Page.javascriptDialogOpening') return `Unexpected ${params.type} dialog: ${params.message}`;
  if (method === 'Inspector.targetCrashed') return 'The page crashed.';
  return null;
}

/** Why a page that was measured at `expectedWidth` can be scrolled sideways, or null when it cannot. */
export function overflowProblem({ name, width, contentWidth, scrolled, wide }, expectedWidth) {
  if (width !== expectedWidth) return `${name}: measured at ${width}px instead of ${expectedWidth}px`;
  if (contentWidth <= width && scrolled === 0) return null;
  return `${name}: content is ${contentWidth}px wide in a ${width}px window (scrolls ${scrolled}px): ${wide.join(', ') || 'no single element'}`;
}

/** One tab. Waiting stops at once when the page reports a problem. */
export async function openPage(connection, { timeoutMs = STEP_TIMEOUT_MS, pollMs = 50 } = {}) {
  const { targetId } = await connection.send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await connection.send('Target.attachToTarget', { targetId, flatten: true });
  const send = (method, params) => connection.send(method, params, sessionId);
  const problems = [];
  connection.listen((message) => {
    if (message.sessionId !== sessionId) return;
    const problem = problemFromEvent(message);
    if (problem) problems.push(problem);
    if (message.method === 'Page.javascriptDialogOpening') {
      send('Page.handleJavaScriptDialog', { accept: false }).catch(() => {});
    }
  });
  for (const domain of ['Page', 'Runtime', 'Log', 'DOM']) await send(`${domain}.enable`);
  await send('Page.setInterceptFileChooserDialog', { enabled: true });

  const page = {
    problems,
    send,
    assertNoProblems() {
      if (problems.length) throw new Error(problems.join('\n'));
    },
    async evaluate(work, ...args) {
      const { result, exceptionDetails } = await send('Runtime.evaluate', {
        expression: `(${work})(...${JSON.stringify(args)})`, returnByValue: true, awaitPromise: true, userGesture: false,
      });
      if (exceptionDetails) throw new Error(exceptionDetails.exception?.description ?? exceptionDetails.text);
      return result.value;
    },
    /** Poll `work` in the page until it returns something truthy. */
    async waitFor(what, work, ...args) {
      const deadline = Date.now() + timeoutMs;
      let last;
      do {
        page.assertNoProblems();
        try {
          last = await page.evaluate(work, ...args);
          if (last) return last;
        } catch (error) {
          // The page can be between two documents.
          last = error.message;
        }
        await pause(pollMs);
      } while (Date.now() < deadline);
      throw new Error(`Waited ${timeoutMs} ms for: ${what} (last result: ${JSON.stringify(last)})`);
    },
    /** Click the middle of a visible, enabled element that nothing covers, like a player would. */
    async press(selector) {
      const point = await page.waitFor(`${selector} can be pressed`, (target) => {
        const node = [...document.querySelectorAll(target)].find((candidate) => candidate.getClientRects().length);
        if (!node || node.disabled) return null;
        node.scrollIntoView({ block: 'center', inline: 'nearest', behavior: 'instant' });
        const box = node.getBoundingClientRect();
        const [x, y] = [box.left + box.width / 2, box.top + box.height / 2];
        return node.contains(document.elementFromPoint(x, y)) ? { x, y } : null;
      }, selector);
      const mouse = (type, extra) => send('Input.dispatchMouseEvent', { type, ...point, ...extra });
      await mouse('mouseMoved');
      await mouse('mousePressed', { button: 'left', clickCount: 1 });
      await mouse('mouseReleased', { button: 'left', clickCount: 1 });
    },
    async fill(selector, text) {
      await page.press(selector);
      await page.evaluate((target) => document.querySelector(target).select(), selector);
      await send('Input.insertText', { text });
    },
    /** Press something that opens a file chooser, and pick `file` in it. */
    async chooseFile(selector, file) {
      const opened = connection.nextEvent('Page.fileChooserOpened', sessionId);
      const [{ backendNodeId }] = await Promise.all([opened, page.press(selector)]);
      await send('DOM.setFileInputFiles', { files: [file], backendNodeId });
    },
    async open(url) {
      await page.evaluate(() => { window.isPreviousDocument = true; });
      await send('Page.navigate', { url });
      await page.waitFor(`${url} opens`, () => !window.isPreviousDocument && document.readyState === 'complete');
    },
    async resize(width, height) {
      await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: false });
    },
    /** Try to scroll sideways, and name the elements that stick out when it works. */
    async measureWidth(name) {
      return page.evaluate((label) => {
        const root = document.scrollingElement;
        const width = root.clientWidth;
        window.scrollTo({ left: 10_000, behavior: 'instant' });
        const scrolled = window.scrollX;
        window.scrollTo({ left: 0, behavior: 'instant' });
        const wide = [...document.querySelectorAll('body *')]
          .filter((node) => node.getBoundingClientRect().right > width + 1)
          .slice(0, 8)
          .map((node) => `${node.tagName.toLowerCase()}.${[...node.classList].join('.')}`);
        return { name: label, width, contentWidth: root.scrollWidth, scrolled, wide };
      }, name);
    },
    async screenshot() {
      const { data } = await send('Page.captureScreenshot', { format: 'png' });
      return Buffer.from(data, 'base64');
    },
  };
  return page;
}

/** Stop a child process and wait until it is gone. */
async function stop(child) {
  if (child.exitCode !== null || child.signalCode !== null) return;
  const exited = new Promise((resolve) => { child.once('exit', resolve); });
  child.kill();
  const timer = setTimeout(() => child.kill('SIGKILL'), 5_000);
  await exited;
  clearTimeout(timer);
}

export async function launchChrome(env, { downloadDirectory }) {
  const executable = findChrome(env);
  const profile = await mkdtemp(path.join(os.tmpdir(), 'wordgame-chrome-'));
  const child = spawn(executable, [
    '--headless=new', '--remote-debugging-pipe', `--user-data-dir=${profile}`,
    '--no-first-run', '--no-default-browser-check', '--disable-background-networking', '--disable-component-update',
    '--disable-sync', '--disable-extensions', '--hide-scrollbars', '--window-size=1280,900',
    // CI runners do not allow Chrome's sandbox, and only this repository's page is opened.
    ...(env.CI ? ['--no-sandbox'] : []),
    'about:blank',
  ], { stdio: ['ignore', 'ignore', 'pipe', 'pipe', 'pipe'] });
  let output = '';
  child.stderr.on('data', (chunk) => { output = `${output}${chunk}`.slice(-20_000); });
  const failed = new Promise((_, reject) => { child.once('error', reject); });
  failed.catch(() => {});
  const connection = createConnection(child.stdio[3], child.stdio[4]);
  const close = async () => {
    await stop(child);
    await rm(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
  };
  try {
    const { product } = await Promise.race([connection.send('Browser.getVersion'), failed]);
    await connection.send('Browser.setDownloadBehavior', { behavior: 'allow', downloadPath: downloadDirectory });
    return { connection, product, close, get output() { return output; } };
  } catch (error) {
    await close();
    throw new Error(`Chrome did not start (${executable}): ${error.message}\n${output}`);
  }
}

/** Start the same local server players use, on a free port and without any native save. */
export async function startGameServer(env) {
  const child = spawn(process.execPath, [path.join(projectRoot, 'scripts', 'serve_game.mjs')], {
    env: { ...env, PORT: '0', NATIVE_SAVE_DIRECTORY: path.join(os.tmpdir(), 'wordgame-no-native-save') },
    stdio: ['ignore', 'pipe', 'inherit'],
  });
  let output = '';
  const url = await new Promise((resolve, reject) => {
    child.once('error', reject);
    child.once('exit', (code) => reject(new Error(`The game server stopped with code ${code}.`)));
    child.stdout.on('data', (chunk) => {
      output += chunk;
      const [address] = output.match(/http:\/\/127\.0\.0\.1:\d+/) ?? [];
      if (address) resolve(address);
    });
  });
  return { url, close: () => stop(child) };
}
