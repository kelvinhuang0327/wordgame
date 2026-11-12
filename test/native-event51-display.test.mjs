import test from 'node:test';
import assert from 'node:assert/strict';
import { nativeEvent51PromptDisplay } from '../src/native-event51-display.mjs';

test('event51 uses native info/name token semantics and the five localized prompt segments', () => {
  const caller = {
    id: 4,
    name: 'stale caller label',
    nativeNameParts: { namel: '原生師', namef: '尊' },
    nativeOnStar: true,
  };
  const newcomer = {
    id: 8,
    name: 'stale newcomer label',
    nativeNameParts: { namel: '原生新', namef: '徒' },
    nativeOnStar: true,
  };

  const display = nativeEvent51PromptDisplay(
    { eventId: 51, callerId: 4, newPersonId: 8 },
    { people: [caller, newcomer] },
  );

  assert.deepEqual(display.segments, [
    '名叫',
    '原生新徒',
    '的年輕人聲稱自己曾受',
    '原生師尊★',
    '的恩惠，希望拜入他的門下，是否同意呢',
  ]);
  assert.deepEqual(display.choiceSegments, [
    { text: '名叫' },
    { text: '原生新徒', emphasis: true, infoPersonId: 8 },
    { text: '的年輕人聲稱自己曾受' },
    { text: '原生師尊★', emphasis: true },
    { text: '的恩惠，希望拜入他的門下，是否同意呢' },
  ]);
  assert.equal(display.text, display.segments.join(''));
  assert.equal(display.resourceKey, 'eventt510 + info{8} + eventt511 + name{4} + eventt512');
  assert.deepEqual(display.tokenValues, { info: '原生新徒', name: '原生師尊★' });
});

test('event51 dynamic person tokens resolve missing IDs as native empty strings', () => {
  const display = nativeEvent51PromptDisplay(
    { eventId: 51, callerId: 4, newPersonId: 8 },
    { people: [{ id: 4, nativeNameParts: { namel: '師尊', namef: '' } }] },
  );
  assert.deepEqual(display.tokenValues, { info: '', name: '師尊' });
  assert.equal(display.text, '名叫的年輕人聲稱自己曾受師尊的恩惠，希望拜入他的門下，是否同意呢');
});

test('event51 display rejects malformed event identity without inventing a prompt', () => {
  assert.equal(nativeEvent51PromptDisplay({ eventId: 52, callerId: 4, newPersonId: 8 }), null);
  assert.equal(nativeEvent51PromptDisplay({ eventId: 51, callerId: 4, newPersonId: 4 }), null);
  assert.equal(nativeEvent51PromptDisplay({ eventId: 51, callerId: -1, newPersonId: 8 }), null);
});
