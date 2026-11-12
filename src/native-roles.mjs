/**
 * Native `person._job` titles recovered from root.rejob in the shipped
 * UnityFramework. Ranges are exact title families. root.setjob splits role
 * codes into work type, target digit, and person slot; this matches the
 * `work...boss` and `work...p...` keys read by root.retarspeed. The user-facing
 * meaning of every target and the original allocation order remain unknown.
 */
export const NATIVE_JOB_ROLE_FAMILIES = Object.freeze([
  { id: 'exorcism-member', start: -1, end: -1, title: '除魔隊隊員', jobId: 'guard', rank: 'member' },
  { id: 'unassigned', start: 0, end: 0, title: '無', jobId: 'cultivate', rank: 'none' },
  { id: 'sect-master', start: 1, end: 1, title: '掌門', rank: 'sect-master' },
  { id: 'peak-master', start: 2, end: 6, titleFor: (code) => `${['伏魔', '神藥', '靈礦', '丹鼎', '百器'][code - 2]}峰峰主`, rank: 'peak-master' },
  { id: 'exorcism-leader', start: 20, end: 29, title: '伏魔峰領隊', jobId: 'guard', rank: 'leader' },
  { id: 'herb-manager', start: 30, end: 39, title: '神藥峰藥田總管', jobId: 'herbs', rank: 'manager' },
  { id: 'mine-manager', start: 40, end: 49, title: '靈礦峰礦道總管', jobId: 'mining', rank: 'manager' },
  { id: 'alchemy-head', start: 50, end: 59, title: '丹鼎峰丹閣閣主', jobId: 'alchemy', rank: 'manager' },
  { id: 'forge-head', start: 60, end: 69, title: '百器峰器樓樓主', jobId: 'forge', rank: 'manager' },
  { id: 'exorcism-assistant', start: 200, end: 299, title: '伏魔峰副手', jobId: 'guard', rank: 'assistant' },
  { id: 'herb-assistant', start: 300, end: 399, title: '神藥峰藥田副手', jobId: 'herbs', rank: 'assistant' },
  { id: 'mine-assistant', start: 400, end: 499, title: '靈礦峰礦道副手', jobId: 'mining', rank: 'assistant' },
  { id: 'alchemy-assistant', start: 500, end: 599, title: '丹鼎峰丹閣副手', jobId: 'alchemy', rank: 'assistant' },
  { id: 'forge-assistant', start: 600, end: 699, title: '百器峰器樓副手', jobId: 'forge', rank: 'assistant' },
]);

// Direct native role codes 2–6 map one-to-one to the five peak-master titles.
// The mapping is recovered; what those appointments do to work output remains
// unresolved and is intentionally not simulated here.
export const NATIVE_PEAK_MASTER_CODES = Object.freeze([2, 3, 4, 5, 6]);

export function isNativePeakMasterCode(code) {
  return NATIVE_PEAK_MASTER_CODES.includes(code);
}

const ACTION_JOB_CODES = Object.freeze({
  cultivate: 0,
  guard: -1,
  herbs: 300,
  mining: 400,
  alchemy: 500,
  forge: 600,
});

const ACTION_ASSISTANT_FAMILIES = Object.freeze({
  herbs: 'herb-assistant',
  mining: 'mine-assistant',
  alchemy: 'alchemy-assistant',
  forge: 'forge-assistant',
});

export function getNativeJobRole(code) {
  if (!Number.isInteger(code)) return null;
  const family = NATIVE_JOB_ROLE_FAMILIES.find(({ start, end }) => code >= start && code <= end);
  if (!family) return { id: 'unknown', nativeJob: code, title: `未解析職務（${code}）`, rank: 'unknown' };
  const { titleFor, ...descriptor } = family;
  return { ...descriptor, nativeJob: code, title: titleFor ? titleFor(code) : descriptor.title };
}

/**
 * Decode the decimal path shape consumed by root.setjob in the shipped binary.
 * This exposes observed indices only; it does not guess what each index means.
 */
export function decodeNativeJobPath(code) {
  if (!Number.isInteger(code)) return null;
  if (code < 2) return { kind: 'sentinel', code };
  if (code <= 9) return { kind: 'direct', index: code };
  if (code <= 99) {
    return { kind: 'two-level', group: Math.trunc(code / 10), slot: code % 10 };
  }
  if (code <= 999) {
    return {
      kind: 'three-level',
      group: Math.trunc(code / 100),
      subgroup: Math.trunc(code / 10) % 10,
      slot: code % 10,
    };
  }
  return { kind: 'out-of-range', code };
}

/**
 * Decode the native work-roster key represented by a person._job code.
 * root.setjob writes direct work leaders as `work{type}boss`, target-specific
 * leaders as `work{type}tar{target}boss`, and target-specific members as
 * `work{type}tar{target}p{slot}`. This describes the stored path; it does not
 * establish which visible product name a target digit represents.
 */
export function decodeNativeWorkRoleCode(code) {
  if (!Number.isInteger(code)) return null;
  if (code >= 2 && code <= 9) {
    return { kind: 'base-boss', workType: code, key: `work${code}boss` };
  }
  if (code >= 10 && code <= 99) {
    const workType = Math.trunc(code / 10);
    const targetIndex = code % 10;
    return {
      kind: 'target-boss', workType, targetIndex,
      key: `work${workType}tar${targetIndex}boss`,
    };
  }
  if (code >= 100 && code <= 999) {
    const workType = Math.trunc(code / 100);
    const targetIndex = Math.trunc(code / 10) % 10;
    const personIndex = code % 10;
    return {
      kind: 'target-person', workType, targetIndex, personIndex,
      key: `work${workType}tar${targetIndex}p${personIndex}`,
    };
  }
  return null;
}

/** Encode one of the three work-roster paths consumed by root.setjob. */
export function encodeNativeWorkRoleCode(workType, targetIndex = null, personIndex = null) {
  if (!Number.isInteger(workType) || workType < 1 || workType > 9) return null;
  if (targetIndex === null && personIndex === null) {
    return workType >= 2 ? workType : null;
  }
  if (!Number.isInteger(targetIndex) || targetIndex < 0 || targetIndex > 9) return null;
  if (personIndex === null) return workType * 10 + targetIndex;
  if (!Number.isInteger(personIndex) || personIndex < 0 || personIndex > 9) return null;
  return workType * 100 + targetIndex * 10 + personIndex;
}

/** Return the family representative used by this prototype for a work action. */
export function nativeJobCodeForAction(jobId) {
  return ACTION_JOB_CODES[jobId] ?? null;
}

/**
 * Legacy helper for picking an unused role path from a family. Active work
 * assignments use the recovered per-target lv append order in game.mjs;
 * this first-free utility does not describe the native showworktar lifecycle.
 */
export function allocateNativeJobCodeForAction(jobId, people = [], releaseIds = [], preferredCode = null, targetIndex = null) {
  const familyId = ACTION_ASSISTANT_FAMILIES[jobId];
  if (!familyId) return nativeJobCodeForAction(jobId);
  const family = NATIVE_JOB_ROLE_FAMILIES.find(({ id }) => id === familyId);
  if (!family) return null;
  if (targetIndex !== null && (!Number.isInteger(targetIndex) || targetIndex < 0 || targetIndex > 9)) return null;
  const firstCode = targetIndex === null ? family.start : family.start + targetIndex * 10;
  const lastCode = targetIndex === null ? family.end : firstCode + 9;
  const released = new Set(releaseIds);
  const occupied = new Set(people
    .filter((person) => person && !released.has(person.id) && Number.isInteger(person.nativeJob))
    .map((person) => person.nativeJob)
    .filter((code) => code >= firstCode && code <= lastCode));
  if (Number.isInteger(preferredCode)
    && preferredCode >= firstCode && preferredCode <= lastCode
    && !occupied.has(preferredCode)) return preferredCode;
  for (let code = firstCode; code <= lastCode; code += 1) {
    if (!occupied.has(code)) return code;
  }
  return null;
}

/** Return the first code in a verified title family, used as a representative slot. */
export function nativeJobCodeForFamily(familyId) {
  return NATIVE_JOB_ROLE_FAMILIES.find(({ id }) => id === familyId)?.start ?? null;
}
