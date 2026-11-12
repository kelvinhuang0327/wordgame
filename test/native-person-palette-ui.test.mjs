import test from 'node:test';
import assert from 'node:assert/strict';
import { createGame, SAVE_KEY } from '../src/game.mjs';
import { generateNativePersonAppearance } from '../src/native-person-appearance.mjs';

const handlers = new Map();
const app = {
  innerHTML: '',
  addEventListener(type, handler) { handlers.set(type, handler); },
};
const toast = { textContent: '', className: '' };
const savedGame = createGame('人物色票介面測試');
savedGame.disciples[0].nativeAppearance = generateNativePersonAppearance(3, savedGame.disciples[0].id, (minimum) => minimum);
const originalAppearance = [...savedGame.disciples[0].nativeAppearance];
let serialized = JSON.stringify(savedGame);

globalThis.indexedDB = undefined;
globalThis.localStorage = {
  getItem(key) { return key === SAVE_KEY ? serialized : null; },
  setItem(key, value) { if (key === SAVE_KEY) serialized = value; },
};
globalThis.document = {
  querySelector(selector) {
    if (selector === '#app') return app;
    if (selector === '#toast') return toast;
    return null;
  },
  addEventListener() {},
};

await import('../src/main.mjs');

async function click(dataset) {
  await handlers.get('click')({ target: { closest: () => ({ dataset, disabled: false }) } });
}

test('creator palette page renders exact native swatches and saves body and eye indices', async () => {
  await click({ action: 'tab', tab: 'disciples' });
  assert.match(app.innerHTML, /建立人物色票/);
  await click({ action: 'native-person-palette-open' });

  assert.match(app.innerHTML, /原生存檔鍵 bdc/);
  assert.match(app.innerHTML, /原生存檔鍵 ec/);
  assert.match(app.innerHTML, /--swatch-color:#fff8ee/);
  assert.match(app.innerHTML, /--swatch-color:#e8605b/);
  assert.match(app.innerHTML, /data-kind="bodycolor" data-index="0"[^>]+aria-pressed="true"/);
  assert.match(app.innerHTML, /data-kind="eyecolor" data-index="0"[^>]+aria-pressed="true"/);
  assert.match(app.innerHTML, /data-preview-bodycolor-index="0" data-preview-eyecolor-index="0"/);
  assert.match(app.innerHTML, /data-face-layer="eye-detail"/);

  await click({ action: 'native-person-palette-select', kind: 'bodycolor', index: '3' });
  await new Promise((resolve) => setImmediate(resolve));
  assert.match(app.innerHTML, /data-kind="bodycolor" data-index="3"[^>]+aria-pressed="true"/);
  assert.match(app.innerHTML, /data-preview-bodycolor-index="3" data-preview-eyecolor-index="0"/);
  assert.equal(JSON.parse(serialized).nativeSaveMaps.ints.bdc, 3);

  await click({ action: 'native-person-palette-select', kind: 'eyecolor', index: '6' });
  await new Promise((resolve) => setImmediate(resolve));
  assert.match(app.innerHTML, /data-kind="eyecolor" data-index="6"[^>]+aria-pressed="true"/);
  assert.match(app.innerHTML, /data-preview-bodycolor-index="3" data-preview-eyecolor-index="6"/);
  assert.deepEqual(JSON.parse(serialized).nativeSaveMaps.ints, { bdc: 3, ec: 6 });
  assert.match(app.innerHTML, /不會改動弟子存檔/);
  assert.deepEqual(JSON.parse(serialized).disciples[0].nativeAppearance, originalAppearance);
});
