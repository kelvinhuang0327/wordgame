import test from 'node:test';
import assert from 'node:assert/strict';
import { advanceSeason, createGame, isValidGameSave, setBookWriter, setExplorationLeader, upgradeNativeGongdeFacility, upgradeNativeMainPeak } from '../src/game.mjs';
import { getNextStepAdvice, getStarterChecklist, MAX_NEXT_STEP_ADVICE } from '../src/next-step-advice.mjs';
import { freshGame, SCENARIOS } from './helpers/next-step-scenarios.mjs';

function deepFreeze(value) {
  if (value !== null && typeof value === 'object' && !Object.isFrozen(value)) {
    Object.freeze(value);
    Object.values(value).forEach(deepFreeze);
  }
  return value;
}

function seededRng(seed) {
  let state = seed;
  const rng = () => {
    state = (state * 16807) % 2147483647;
    return state / 2147483647;
  };
  rng.rangeInt = (min, max) => (min === max ? min : min + Math.floor(rng() * (max - min)));
  return rng;
}

const doneSteps = (game) => getStarterChecklist(game).filter(({ done }) => done).map(({ id }) => id);

for (const { name, build, expect, first } of SCENARIOS) {
  test(`advice: ${name}`, () => {
    const game = build();
    assert.ok(isValidGameSave(game), 'the scenario is a save the game itself accepts');
    const before = structuredClone(game);
    const advice = getNextStepAdvice(deepFreeze(game));
    getStarterChecklist(game);
    assert.deepEqual(game, before, 'reading advice leaves the game untouched');

    assert.deepEqual(advice.map(({ id }) => id), expect);
    assert.ok(advice.length <= MAX_NEXT_STEP_ADVICE);
    const priorities = advice.map(({ priority }) => priority);
    assert.deepEqual(priorities, [...new Set(priorities)].sort((a, b) => a - b), 'most urgent first');
    for (const row of advice) {
      for (const key of ['title', 'reason', 'tab', 'section', 'cta']) assert.ok(row[key], `${row.id} has ${key}`);
      assert.doesNotMatch(`${row.title}${row.reason}`, /undefined|NaN|null/);
    }
    assert.equal(advice[0].tab, first.tab);
    assert.equal(advice[0].section, first.section);
    if (first.title) assert.match(advice[0].title, first.title);
    if (first.reason) assert.match(advice[0].reason, first.reason);
  });
}

test('no rule relies on the malformed-save guard to hide a write or a crash', () => {
  // getNextStepAdvice drops a rule that throws, and writing to a frozen game
  // throws, so a rule that writes would answer differently here.
  for (const { build } of SCENARIOS) {
    assert.deepEqual(getNextStepAdvice(deepFreeze(build())), getNextStepAdvice(build()));
  }
});

for (const [label, build] of [['新局', freshGame], ['舊制開局', () => createGame('推演比對')]]) {
  test(`36 xuns with the same seed end identically with and without advice: ${label}`, () => {
    for (const seed of [7, 20261225]) {
      const plain = build();
      const advised = build();
      const plainRng = seededRng(seed);
      const advisedRng = seededRng(seed);
      for (let xun = 0; xun < 36; xun += 1) {
        advanceSeason(plain, plainRng);
        getNextStepAdvice(advised);
        getStarterChecklist(advised);
        advanceSeason(advised, advisedRng);
      }
      assert.deepEqual(advised, plain);
      assert.equal(advisedRng(), plainRng(), 'advice drew no random numbers');
    }
  });
}

test('saves missing any one field still get readable advice', () => {
  for (const { name, build } of SCENARIOS) {
    for (const field of Object.keys(build())) {
      const game = build();
      delete game[field];
      const advice = getNextStepAdvice(game);
      assert.equal(advice.length > 0, field !== 'disciples', `${name} without ${field}`);
      assert.doesNotMatch(JSON.stringify(advice), /undefined|NaN|null/, `${name} without ${field}`);
      assert.equal(getStarterChecklist(game).length, 5);
    }
  }
});

test('each missing input only hides its own advice', () => {
  const cases = [
    ['low-stones', (game) => { delete game.resources; delete game.nativeFloats; delete game.nativeSaveMaps; }],
    ['pending-choice', (game) => { delete game.pendingNativeAutoRecruitments; }],
    ['missing-leader', (game) => { delete game.exploration; }],
    ['missing-manager', (game) => { delete game.workforceCounts; game.disciples.forEach((person) => { delete person.job; }); }],
    ['short-materials', (game) => { delete game.productionTargets; delete game.workforceCounts; }],
    ['idle-disciples', (game) => { game.disciples.forEach((person) => { delete person.nativeJob; }); }],
    ['upgrade-available', (game) => { delete game.nativeSaveMaps; delete game.guardFormation; }],
  ];
  for (const [id, strip] of cases) {
    const { build } = SCENARIOS.find(({ expect }) => expect.includes(id));
    const game = build();
    assert.ok(getNextStepAdvice(game).some((row) => row.id === id));
    strip(game);
    assert.ok(!getNextStepAdvice(game).some((row) => row.id === id), id);
  }
  for (const nothing of [null, undefined, {}, [], { disciples: null }]) assert.deepEqual(getNextStepAdvice(nothing), []);
  assert.deepEqual(getStarterChecklist(null), []);
  assert.doesNotThrow(() => getNextStepAdvice({ disciples: [null, {}, 3] }));
});

test('starter checklist ticks off through real play in a fresh sect', () => {
  const game = freshGame();
  const rng = seededRng(7);
  assert.deepEqual(doneSteps(game), []);
  assert.ok(getStarterChecklist(game).every(({ available }) => available), 'every step is doable in a new sect');

  advanceSeason(game, rng);
  assert.deepEqual(doneSteps(game), ['first-xun']);
  assert.equal(upgradeNativeGongdeFacility(game, 0).ok, true);
  assert.deepEqual(doneSteps(game), ['first-xun', 'first-merit']);
  assert.equal(setBookWriter(game, 0).ok, true);
  assert.deepEqual(doneSteps(game), ['first-xun', 'first-merit', 'first-writer']);

  assert.equal(setExplorationLeader(game, 0).ok, true, 'the checklist asks for a leader first');
  while (!doneSteps(game).includes('first-exploration') && game.seasonCount < 72) advanceSeason(game, rng);
  assert.ok(game.seasonCount <= 36, 'the first exploration pays out within the first year');
  while (!upgradeNativeMainPeak(game).ok && game.seasonCount < 180) advanceSeason(game, rng);
  assert.equal(doneSteps(game).length, 5);
});

test('starter checklist marks steps an older save cannot take as unavailable', () => {
  const steps = Object.fromEntries(getStarterChecklist(createGame('舊存檔')).map((step) => [step.id, step]));
  assert.equal(steps['first-merit'].available, false);
  assert.equal(steps['first-peak'].available, false);
  assert.equal(steps['first-exploration'].available, true);
});
