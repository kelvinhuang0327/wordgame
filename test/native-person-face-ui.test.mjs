import test from 'node:test';
import assert from 'node:assert/strict';
import { createGame, SAVE_KEY } from '../src/game.mjs';
import { generateNativePersonAppearance } from '../src/native-person-appearance.mjs';

const app = {
  innerHTML: '',
  addEventListener() {},
};
const toast = { textContent: '', className: '' };
const savedGame = createGame('人物圖層測試宗');
savedGame.disciples[0].sexCode = 3;
savedGame.disciples[0].nativeAppearance = generateNativePersonAppearance(3, 1, (minimum) => minimum);
const saved = JSON.stringify(savedGame);

globalThis.localStorage = {
  getItem(key) { return key === SAVE_KEY ? saved : null; },
  setItem() {},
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

test('the playable UI renders recovered sprite layers for supported native appearance vectors', () => {
  assert.match(app.innerHTML, /data-face-family="c3"/);
  for (const sprite of [
    'c3_body0', 'c3_bhair0', 'c3_ear0', 'c3_cloth0', 'c3_brow0',
    'c3_eye0', 'c3_eyeb0', 'c3_mou0', 'c3_fhair0',
  ]) {
    assert.match(app.innerHTML, new RegExp(`/public/assets/face/${sprite}\\.png`));
  }
  assert.match(app.innerHTML, /data-face-layer="ear-back"/);
  assert.match(app.innerHTML, /color-interpolation-filters="linearRGB"/);
  assert.match(app.innerHTML, /<feColorMatrix type="matrix" values="/);
  assert.match(app.innerHTML, /style="filter:url\(#native-face-c3-1-body\)"/);
});

test('unsupported or absent native vectors retain the existing static avatar fallback', () => {
  assert.match(app.innerHTML, /src="\/public\/assets\/avatar-rose\.png"/);
  assert.match(app.innerHTML, /src="\/public\/assets\/avatar-green\.png"/);
});
