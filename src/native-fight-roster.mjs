export const NATIVE_FIGHT_ROSTER_BATCH_SIZE = 30;

export function getNativeFightRosterBatch(roster, visibleCount) {
  if (!Array.isArray(roster)) return [];
  const requestedCount = Number.isFinite(visibleCount)
    ? Math.max(0, Math.trunc(visibleCount))
    : NATIVE_FIGHT_ROSTER_BATCH_SIZE;
  return roster.slice(0, requestedCount);
}

export function getNextNativeFightRosterVisibleCount(currentCount, totalCount) {
  if (!Number.isFinite(totalCount) || totalCount <= 0) return 0;
  const total = Math.trunc(totalCount);
  const current = Number.isFinite(currentCount) ? Math.max(0, Math.trunc(currentCount)) : 0;
  if (current >= total) return current;
  return Math.min(total, current + NATIVE_FIGHT_ROSTER_BATCH_SIZE);
}
