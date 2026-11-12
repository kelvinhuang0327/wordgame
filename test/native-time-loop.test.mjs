import test from 'node:test';
import assert from 'node:assert/strict';
import { createNativeTimeLoop } from '../src/native-time-loop.mjs';

function createTimerQueue() {
  const timers = [];
  let nextId = 1;
  return {
    timers,
    schedule(callback, delay) {
      const timer = { id: nextId++, callback, delay, cancelled: false };
      timers.push(timer);
      return timer.id;
    },
    cancel(id) {
      const timer = timers.find((entry) => entry.id === id);
      if (timer) timer.cancelled = true;
    },
    runNext() {
      const timer = timers.find((entry) => !entry.cancelled && !entry.ran);
      assert.ok(timer, 'a loop check should be scheduled');
      timer.ran = true;
      timer.callback();
      return timer;
    },
  };
}

test('native time loop checks synchronously before the first wait and consumes one queued xun per check', () => {
  const clock = createTimerQueue();
  let intervalMs = 1000;
  let requestPending = false;
  let advances = 0;
  const loop = createNativeTimeLoop({
    getIntervalMs: () => intervalMs,
    onCheck: () => {
      if (requestPending) {
        requestPending = false;
        advances += 1;
      }
    },
    schedule: clock.schedule,
    cancel: clock.cancel,
  });

  assert.equal(loop.start(), true);
  assert.equal(advances, 0, 'the native coroutine performs its first idle check during start');
  assert.equal(loop.start(), false, 'starting twice must not create parallel polling loops');
  assert.equal(clock.timers[0].delay, 1000, 'the first wait is scheduled after the synchronous check');

  requestPending = true;
  clock.runNext();
  assert.equal(advances, 1, 'one check consumes at most one pending xun request');
  assert.equal(requestPending, false);
  assert.equal(clock.timers[1].delay, 1000);
});

test('a speed change affects the next wait, not the wait already in progress', () => {
  const clock = createTimerQueue();
  let intervalMs = 500;
  const loop = createNativeTimeLoop({
    getIntervalMs: () => intervalMs,
    onCheck() {},
    schedule: clock.schedule,
    cancel: clock.cancel,
  });

  loop.start();
  const alreadyScheduledWait = clock.timers[0];
  intervalMs = 4000;
  assert.equal(alreadyScheduledWait.delay, 500);
  clock.runNext();
  assert.equal(clock.timers[1].delay, 4000, 'the new selection is read after the current wait finishes');
  loop.stop();
});

test('stopping the native loop cancels its wait and prevents later checks', () => {
  const clock = createTimerQueue();
  let checks = 0;
  const loop = createNativeTimeLoop({
    getIntervalMs: () => 1000,
    onCheck: () => { checks += 1; },
    schedule: clock.schedule,
    cancel: clock.cancel,
  });

  loop.start();
  const pendingWait = clock.timers[0];
  assert.equal(loop.stop(), true);
  assert.equal(loop.active, false);
  assert.equal(pendingWait.cancelled, true);
  assert.equal(loop.stop(), false);
  assert.equal(checks, 1);
});

test('invalid intervals stop the scheduler instead of creating a runaway timer', () => {
  const clock = createTimerQueue();
  const loop = createNativeTimeLoop({
    getIntervalMs: () => Number.NaN,
    onCheck() {},
    schedule: clock.schedule,
    cancel: clock.cancel,
  });

  assert.throws(() => loop.start(), /finite non-negative number/);
  assert.equal(loop.active, false);
  assert.equal(clock.timers.length, 0, 'an invalid interval prevents scheduling the first wait');
});
