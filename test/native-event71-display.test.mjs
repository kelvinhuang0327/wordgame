import test from 'node:test';
import assert from 'node:assert/strict';
import { nativeEvent71PromptDisplay } from '../src/native-event71-display.mjs';

test('event71 uses its localized prompt resources and native name/info token rules', () => {
  const source = {
    id: 4,
    name: 'stale source label',
    nativeNameParts: { namel: '失散', namef: '母親' },
    nativeOnStar: true,
  };
  const child = {
    id: 8,
    name: 'stale child label',
    nativeNameParts: { namel: '重逢', namef: '孩子' },
    nativeOnStar: true,
  };
  const display = nativeEvent71PromptDisplay(
    { eventId: 71, sourceId: 4, childId: 8 },
    { people: [source, child] },
  );

  assert.deepEqual(display.segments, [
    '失散母親★',
    '失蹤多年之後，突然回到了宗門並產下一子',
    '重逢孩子',
    '，是否將其收入門下？',
  ]);
  assert.equal(display.text, display.segments.join(''));
  assert.equal(display.resourceKey, 'name{4} + eventt710 + info{8} + eventt711');
  assert.deepEqual(display.tokenValues, { name: '失散母親★', info: '重逢孩子' });
  assert.deepEqual(display.choiceSegments, [
    { text: '失散母親★', emphasis: true },
    { text: '失蹤多年之後，突然回到了宗門並產下一子' },
    { text: '重逢孩子', emphasis: true, infoPersonId: 8 },
    { text: '，是否將其收入門下？' },
  ]);
});

test('event71 display rejects invalid identities and resolves a missing info token to empty text', () => {
  assert.equal(nativeEvent71PromptDisplay({ eventId: 72, sourceId: 4, childId: 8 }), null);
  assert.equal(nativeEvent71PromptDisplay({ eventId: 71, sourceId: 4, childId: 4 }), null);
  const display = nativeEvent71PromptDisplay(
    { eventId: 71, sourceId: 4, childId: 8 },
    { people: [{ id: 4, nativeNameParts: { namel: '母親', namef: '' } }] },
  );
  assert.deepEqual(display.tokenValues, { name: '母親', info: '' });
  assert.equal(display.text, '母親失蹤多年之後，突然回到了宗門並產下一子，是否將其收入門下？');
});
