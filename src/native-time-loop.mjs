/**
 * Model the native coroutine's recurring check -> wait -> check cycle.
 * Each check can consume at most one queued update; idle checks never advance
 * game state. The first check runs immediately, then the current delay is read
 * after every check, matching the native loop's wait placement.
 */
export function createNativeTimeLoop({ getIntervalMs, onCheck, schedule = setTimeout, cancel = clearTimeout }) {
  if (typeof getIntervalMs !== 'function' || typeof onCheck !== 'function'
    || typeof schedule !== 'function' || typeof cancel !== 'function') {
    throw new TypeError('Native time loop requires interval, check, schedule, and cancel functions.');
  }

  let active = false;
  let timer = null;

  function runCheck() {
    timer = null;
    if (!active) return;
    try {
      onCheck();
    } finally {
      if (active) {
        const interval = getIntervalMs();
        if (!Number.isFinite(interval) || interval < 0) {
          active = false;
          throw new RangeError('Native time loop interval must be a finite non-negative number.');
        }
        scheduleNext(interval);
      }
    }
  }

  function scheduleNext(delay) {
    if (!active) return;
    timer = schedule(runCheck, delay);
  }

  return {
    start() {
      if (active) return false;
      active = true;
      // Unity starts the coroutine synchronously through its first yield; the
      // first mainloop0 check therefore precedes the first WaitForSeconds.
      runCheck();
      return true;
    },
    stop() {
      if (!active) return false;
      active = false;
      if (timer !== null) cancel(timer);
      timer = null;
      return true;
    },
    get active() {
      return active;
    },
  };
}
