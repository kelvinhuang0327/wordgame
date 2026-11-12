import test from 'node:test';
import assert from 'node:assert/strict';
import {
  advanceSeason, createGame, getExplorationStatus, setExplorationNativeW2RosterSlot,
} from '../src/game.mjs';
import { EXPLORATION_TARGETS } from '../src/data.mjs';

// UnityFramework SHA-256 4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a.
// root.cwtime: flags[work2build] at BDAFF0/BDAFF4; flags[work2tar{slot}speed]
// at BDB2F8/BDB2FC. mydicbool.get_Item returns false for an absent key.
test('imported secret-realm cwtime honors building and per-slot boolean gates before progress and rewards', () => {
  const cases = [
    { label: 'building false', flags: { work2build: false, work2tar0speed: true, work2tar1speed: true }, expected: [false, false] },
    { label: 'building absent', flags: { work2tar0speed: true, work2tar1speed: true }, expected: [false, false] },
    { label: 'slot false', flags: { work2build: true, work2tar0speed: false, work2tar1speed: true }, expected: [false, true] },
    { label: 'slot absent', flags: { work2build: true, work2tar1speed: true }, expected: [false, true] },
    { label: 'both slots enabled', flags: { work2build: true, work2tar0speed: true, work2tar1speed: true }, expected: [true, true] },
  ];
  const target = EXPLORATION_TARGETS[0];
  for (const { label, flags, expected } of cases) {
    const state = createGame('秘境旗標回歸');
    state.disciples = [];
    state.workforceCounts = { herbs: 0, mining: 0, alchemy: 0, forging: 0 };
    state.nativeSaveMaps = { ints: {
      w2: 1, w3: 0, w4: 0, w5: 0, w6: 0, work21lv: 2, work2boss: -1,
      work2tar0: 0, work2tar0boss: -1, work2tar0lv: 0,
      work2tar1: 0, work2tar1boss: -1, work2tar1lv: 0,
    }, flags };
    state.nativeFloats = {
      money: 0, people: 0, grass0: 0, rock0: 0,
      work2tar0speed: 2, work2tar1speed: 2,
      work2tar0time0: target.nativeWorktimeValue - 1,
      work2tar1time0: target.nativeWorktimeValue - 1,
    };
    state.nativeSaveMaps.floats = { ...state.nativeFloats };
    Object.assign(state.resources, { stones: 0, protectedPeople: 0, herbs: 0, ore: 0 });
    assert.equal(setExplorationNativeW2RosterSlot(state, 0).ok, true);
    assert.equal(getExplorationStatus(state).nativeW2LedgerWillUpdate, expected[0], label);
    let rewardDraws = 0;
    const rng = Object.assign(() => 0.99, {
      rangeFloat(min, max) {
        assert.deepEqual([min, max], [0, 2]);
        rewardDraws += 1;
        return 1;
      },
    });
    const result = advanceSeason(state, rng);
    const completions = expected.filter(Boolean).length;
    assert.equal(result.nativeWorkLedger.w2.cwtime.completedSlots, completions, label);
    assert.equal(result.exploration.completed, Number(expected[0]), label);
    assert.equal(rewardDraws, completions * target.nativeRewards.length, label);
    for (let slot = 0; slot < 2; slot += 1) {
      const progress = expected[slot] ? 0 : target.nativeWorktimeValue - 1;
      assert.equal(state.nativeFloats[`work2tar${slot}time0`], progress, label);
      assert.equal(state.nativeSaveMaps.floats[`work2tar${slot}time0`], progress, label);
    }
    // cw2speed's fixed income runs before cwtime and remains independent of
    // these gates. Only enabled slots add the three completion rewards.
    const fixedGain = Math.fround(0.02);
    assert.equal(state.nativeFloats.money, fixedGain + completions * 100, label);
    assert.equal(state.nativeFloats.people, fixedGain, label);
    assert.equal(state.nativeFloats.grass0, completions * 5, label);
    assert.equal(state.nativeFloats.rock0, completions * 5, label);
    assert.equal(state.resources.stones, state.nativeFloats.money, label);
    assert.equal(state.resources.herbs, state.nativeFloats.grass0, label);
    assert.equal(state.resources.ore, state.nativeFloats.rock0, label);
    const reloaded = JSON.parse(JSON.stringify(state));
    for (let slot = 0; slot < 2; slot += 1) {
      assert.equal(setExplorationNativeW2RosterSlot(reloaded, slot).ok, true);
      const status = getExplorationStatus(reloaded);
      assert.equal(status.progress, state.nativeFloats[`work2tar${slot}time0`], label);
      assert.equal(status.nativeW2LedgerWillUpdate, expected[slot], label);
    }
  }
});
