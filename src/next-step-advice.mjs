// Local prototype guidance, not recovered from the native app. Everything here
// only reads the game: no writes, no RNG, no storage. A rule whose inputs are
// missing from an older save returns null and is simply not shown.
import {
  EXPLORATION_TARGETS, NATIVE_FIGHT_REWARD_LEDGER_KEYS, NATIVE_GONGDE_FACILITIES, NATIVE_GAME_TABLES,
  NATIVE_MARKET_CATALOG, NATIVE_RESOURCE_LABELS, NATIVE_STATIC_FIELD_CANDIDATES,
} from './data.mjs';
import {
  getDisciple, getExplorationEligibleDisciples, getExplorationStatus, getGuardFormationUpgradePreview,
  getNativeGongdeFacilityStatus, getNativeMainPeakUpgrade, getNativeMarketPreview, getNativeW2LedgerDeltas,
  getNativeW2SlotRoleAssignments, getNativeWorkBuildingUnlock, getNativeWorkBuildingUpgrade,
  getNativeWorkshopLedgerDeltas, getNativeWorkTargetSelection, getNativeWorkTargetSlotExpansion,
  getProductionManager, getProductionTargetUnlock, getProductionXunCosts, getWorkforceCount, getWorkManager,
  hasPendingNativeChampionship,
} from './game.mjs';

export const MAX_NEXT_STEP_ADVICE = 3;
/** Warn when the balance covers fewer than this many xuns of net upkeep. */
export const LOW_STONES_RUNWAY_XUNS = 12;
/** With no upkeep and no income, a balance below this is still worth fixing. */
export const LOW_STONES_FLOOR = 20;

const WORKSHOPS = Object.freeze([
  Object.freeze({ jobId: 'herbs', workType: 3, name: '藥田' }),
  Object.freeze({ jobId: 'mining', workType: 4, name: '礦道' }),
  Object.freeze({ jobId: 'alchemy', workType: 5, name: '丹閣' }),
  Object.freeze({ jobId: 'forge', workType: 6, name: '器閣' }),
]);

const isRecord = (value) => value !== null && typeof value === 'object' && !Array.isArray(value);
const count = (value) => (Array.isArray(value) ? value.length : 0);
const joinNames = (names) => (names.length > 2 ? `${names.slice(0, 2).join('、')}等 ${names.length} 項` : names.join('、'));
const people = (game) => (Array.isArray(game?.disciples) ? game.disciples.filter(isRecord) : []);
const inSect = (person) => person.alive === true && person.leave !== true && person.fly !== true && person.isPet !== true;
const floatLedger = (game) => (isRecord(game.nativeFloats) ? game.nativeFloats
  : isRecord(game.nativeSaveMaps?.floats) ? game.nativeSaveMaps.floats : null);

/** Spendable balance by resource ID; null when the save does not record it. */
function balanceOf(game, resourceId) {
  const ledger = floatLedger(game);
  const key = NATIVE_FIGHT_REWARD_LEDGER_KEYS[resourceId];
  // A key absent from the native float dictionary reads as zero.
  if (ledger && key) return Object.hasOwn(ledger, key) ? finiteOrNull(ledger[key]) : 0;
  if (!isRecord(game.resources)) return null;
  const { nativeItems } = game.resources;
  if (resourceId !== 0 && isRecord(nativeItems) && Object.hasOwn(nativeItems, resourceId)) {
    return finiteOrNull(nativeItems[resourceId]);
  }
  const field = { 0: 'stones', 1: 'protectedPeople', 2: 'herbs', 10: 'ore' }[resourceId];
  return field ? finiteOrNull(game.resources[field]) : 0;
}

function finiteOrNull(value) {
  return Number.isFinite(value) ? value : null;
}

/** getExplorationStatus fills in missing teams, so give it its own copy. */
function readExploration(game) {
  if (!isRecord(game.exploration) || !Array.isArray(game.disciples)) return null;
  return getExplorationStatus({ ...game, exploration: structuredClone(game.exploration) });
}

/** Nobody leads an expedition, though someone in the sect could. */
function lacksExplorationLeader(game, exploration) {
  if (!exploration || exploration.selectionOnly || exploration.leader) return false;
  // Imported saves can already have captains out under their own roster slots.
  const slots = getNativeWorkTargetSlotExpansion(game, 2)?.count ?? 0;
  const captained = Array.from({ length: slots }, (_, slot) => getNativeW2SlotRoleAssignments(game, slot))
    .some((slot) => Boolean(getDisciple(game, slot?.captainPersonId)));
  return !captained && getExplorationEligibleDisciples(game).length > 0;
}

/** Next xun's workshop bill in a save without native ledgers, as advanceSeason charges it. */
function classicWorkshopCosts(game) {
  return ['alchemy', 'forge'].flatMap((jobId) => {
    const target = game.productionTargets?.[jobId];
    const workers = getWorkforceCount(game, jobId);
    if (workers < 1 || !getProductionManager(game, jobId, target)
      || !getProductionTargetUnlock(game, jobId, target).unlocked) return [];
    return (getProductionXunCosts(jobId, target)?.costs ?? [])
      .map(({ resourceId, amount }) => ({ resourceId, amount: amount * workers }));
  });
}

/** Known stone spending minus known stone income for one xun. */
function netStoneDrain(game) {
  const fees = NATIVE_STATIC_FIELD_CANDIDATES.unmappedArrays.lv_money.values;
  let drain = 0;
  for (const person of people(game)) {
    const charged = person.alive === true && person.isPet !== true
      && (person.guest === true || (person.fly !== true && person.leave !== true))
      && Number.isInteger(person.nativeJob) && person.nativeJob < 1;
    if (charged) drain += fees[person.nativeLevelL] ?? 0;
  }
  const nativeFloats = floatLedger(game);
  if (nativeFloats) {
    return drain - getNativeW2LedgerDeltas(game).moneyGain
      - getNativeWorkshopLedgerDeltas({ ...game, nativeFloats }).forge.outputGain;
  }
  for (const { resourceId, amount } of classicWorkshopCosts(game)) if (resourceId === 0) drain += amount;
  return drain - 2 * people(game).filter((person) => inSect(person) && person.job === 'guard').length;
}

function pendingChoiceAdvice(game) {
  const waiting = count(game.pendingNativeAutoRecruitments) + count(game.pendingNativeBirths)
    + count(game.pendingNativeGuestRelationshipProposals) + count(game.pendingNativeRelationshipProposals)
    + (hasPendingNativeChampionship(game) ? 1 : 0);
  if (waiting > 0) {
    return {
      title: `${waiting} 件事等你決定`,
      reason: '決定之前無法推演下一旬，先把它處理掉。',
      tab: 'overview', section: 'pending-choice', cta: '前往處理',
    };
  }
  const master = people(game).find(({ id }) => id === game.sectMasterId);
  if (!master || (master.alive !== false && master.leave !== true && master.guest !== true)) return null;
  return {
    title: '掌門之位空著',
    reason: '前任掌門已不在宗門，挑一位弟子接任。',
    tab: 'disciples', section: 'sect-master', cta: '選新掌門',
  };
}

function lowStonesAdvice(game) {
  const balance = balanceOf(game, 0);
  if (balance === null || !Array.isArray(game.disciples)) return null;
  const drain = netStoneDrain(game);
  const runway = Math.floor(balance / drain);
  if (drain > 0 ? runway >= LOW_STONES_RUNWAY_XUNS : drain < 0 || balance >= LOW_STONES_FLOOR) return null;
  const exploration = readExploration(game);
  // A fresh founder has no attack value until the first xun is settled; that
  // is not a stalled team, and the advice would be wrong one xun later.
  const awaitingFirstXun = exploration?.leaderRealmMet === true
    && exploration.members.some((person) => person.nativeCombatStatsInitialized === false);
  const exploring = exploration?.running === true || awaitingFirstXun;
  // With nothing to pay, a team already on its way is all that is needed.
  if (drain === 0 && exploring) return null;
  // Without a leader that is the whole problem, and missing-leader says so.
  const leaderless = lacksExplorationLeader(game, exploration);
  if (drain === 0 && leaderless) return null;
  const reason = drain > 0
    ? `剩 ${Math.floor(balance)} 枚，照目前開銷${runway >= 1 ? `約撐 ${runway} 旬` : '撐不過下一旬'}。`
    : `剩 ${Math.floor(balance)} 枚，而且目前沒有固定進帳。`;
  if (!exploring) {
    return {
      title: '靈石快用完',
      reason: `${reason}${leaderless ? '秘境隊伍還沒有隊長，指定後就能去帶回靈石。' : '派隊伍去秘境可以帶回靈石。'}`,
      tab: 'exploration', section: 'exploration-team', cta: leaderless ? '指定隊長' : '安排秘境隊伍',
    };
  }
  const canSell = NATIVE_MARKET_CATALOG.some(({ group, index }) => getNativeMarketPreview(game, group, index).maxSellAmount > 0);
  return canSell
    ? { title: '靈石快用完', reason: `${reason}庫房有材料，可以賣一些換靈石。`, tab: 'market', section: 'market-goods', cta: '前往百寶閣' }
    : { title: '靈石快用完', reason: `${reason}秘境隊伍還在探索，完成後才有靈石入帳。`, tab: 'exploration', section: 'exploration-team', cta: '看秘境進度' };
}

/** Whether a running workshop has a slot on screen that still needs a manager. */
function lacksManager(game, { jobId, workType }) {
  if (isRecord(game.nativeSaveMaps?.ints) && floatLedger(game)) {
    const slots = getNativeWorkTargetSlotExpansion(game, workType)?.count ?? 0;
    const shown = ['alchemy', 'forge'].includes(jobId) ? slots : Math.min(slots, 1);
    return Array.from({ length: shown }, (_, slot) => slot).some((slot) => !getWorkManager(game, jobId, slot));
  }
  const staffed = getWorkforceCount(game, jobId) > 0
    || people(game).some((person) => inSect(person) && person.job === jobId);
  return staffed && !getProductionManager(game, jobId);
}

function missingManagerAdvice(game) {
  const vacant = WORKSHOPS.filter((workshop) => lacksManager(game, workshop));
  if (vacant.length === 0) return null;
  return {
    title: `${joinNames(vacant.map(({ name }) => name))}沒有主管`,
    reason: '要有主管在任才會開工，從弟子裡委任一位。',
    tab: 'production', section: `work-manager-${vacant[0].jobId}`, cta: '委任主管',
  };
}

function missingLeaderAdvice(game) {
  // The low-stones row already points at the empty seat when both apply.
  if (!lacksExplorationLeader(game, readExploration(game)) || lowStonesAdvice(game)) return null;
  return {
    title: '秘境隊伍還沒有隊長',
    reason: '沒有隊長就不會出發。指定一位後，每旬推演都會累積探索進度。',
    tab: 'exploration', section: 'exploration-team', cta: '指定隊長',
  };
}

function shortMaterialIds(game) {
  const short = new Set();
  const addShort = (resourceId, needed) => {
    const balance = balanceOf(game, resourceId);
    if (balance !== null && balance < needed) short.add(resourceId);
  };
  if (isRecord(game.nativeSaveMaps?.ints) && floatLedger(game)) {
    const flows = getNativeWorkshopLedgerDeltas({ ...game, nativeFloats: floatLedger(game) });
    if (flows.alchemy.affordableCount < flows.alchemy.count) short.add(2);
    if (flows.forge.affordableCount < flows.forge.count) short.add(10);
    // Alchemy slots debit dan{ID}, whose link to the shown stock is still
    // unconfirmed, so only the forge's rock{ID} costs are judged per slot.
    const slots = getNativeWorkTargetSlotExpansion(game, 6)?.count ?? 0;
    for (let slot = 0; slot < slots; slot += 1) {
      const costs = getProductionXunCosts('forge', getNativeWorkTargetSelection(game, 6, slot))?.costs ?? [];
      for (const { resourceId, amount } of costs) addShort(10 + resourceId, amount);
    }
    return [...short];
  }
  // A stone shortfall is already covered by the low-stones rule.
  for (const { resourceId, amount } of classicWorkshopCosts(game)) if (resourceId !== 0) addShort(resourceId, amount);
  return [...short];
}

function shortMaterialsAdvice(game) {
  const short = shortMaterialIds(game);
  if (short.length === 0) return null;
  const names = joinNames(short.map((id) => NATIVE_RESOURCE_LABELS[id] ?? '材料'));
  // The market trades herbs and ores; protected people come from patrols.
  const tradable = short.some((id) => NATIVE_MARKET_CATALOG.some((item) => item.resourceId === id));
  return {
    title: `工坊缺${names}`,
    reason: '存量不夠付下一旬的用料，工坊會停下或減產。',
    ...(tradable
      ? { tab: 'market', section: 'market-goods', cta: '前往百寶閣' }
      : { tab: 'production', section: 'assignments', cta: '安排巡守' }),
  };
}

function idleDisciplesAdvice(game) {
  // Code 0 is "no role"; patrols are -1 and still count as assigned.
  const idle = people(game).filter((person) => inSect(person) && person.guest !== true && person.nativeJob === 0);
  if (idle.length === 0) return null;
  const subject = idle.length === 1 && idle[0].name ? idle[0].name : `${idle.length} 位弟子`;
  return {
    title: `${subject}還沒有職務`,
    reason: '沒有職務的弟子每旬要付旬費，派到各峰工作就能省下來。',
    tab: 'production', section: 'assignments', cta: '安排職務',
  };
}

function upgradeAdvice(game) {
  const options = [];
  // Never suggest spending stones that the next few xuns of upkeep need.
  const spare = (balanceOf(game, 0) ?? 0) - Math.max(0, netStoneDrain(game)) * LOW_STONES_RUNWAY_XUNS;
  const affordable = (status) => status?.known === true && status.canUpgrade === true && Number(status.cost) <= spare;

  if (affordable(getNativeMainPeakUpgrade(game))) options.push({ name: '主峰', section: 'main-peak' });
  for (const [workType, name, jobId] of [[2, '伏魔峰', 'guard'], [5, '丹鼎峰', 'alchemy'], [6, '百器峰', 'forge']]) {
    if (game.nativeSaveMaps?.flags?.[`work${workType}build`] === true
      && affordable(getNativeWorkBuildingUpgrade(game, workType))) {
      options.push({ name, section: `work-building-${jobId}` });
    }
  }
  if (NATIVE_GAME_TABLES.workunlock.some((_, index) => getNativeWorkBuildingUnlock(game, index)?.nativeUpdaterInteractable === true)) {
    options.push({ name: '營建新工作峰', section: 'work-unlock' });
  }
  if (isRecord(game.guardFormation) && isRecord(game.resources)) {
    const guard = getGuardFormationUpgradePreview(game);
    const stones = guard.costs.filter(({ resourceId }) => resourceId === 0).reduce((sum, { amount }) => sum + amount, 0);
    if (guard.ok && (stones === 0 || stones <= spare)) options.push({ name: '護山大陣', section: 'guard-formation' });
  }
  if (NATIVE_GONGDE_FACILITIES.some(({ index, name }) => name && getNativeGongdeFacilityStatus(game, index).canUpgrade === true)) {
    options.push({ name: '功德設施', section: 'gongde' });
  }
  if (options.length === 0) return null;
  return {
    title: `可以升級：${joinNames(options.map(({ name }) => name))}`,
    reason: '手上的資源已經夠付，早點升級早點受益。',
    tab: 'production', section: options[0].section, cta: '前往升級',
  };
}

// Array order is display order: choices block time, money and stalled work come
// before unused people, and optional spending comes last.
const RULES = Object.freeze([
  ['pending-choice', pendingChoiceAdvice],
  ['low-stones', lowStonesAdvice],
  ['missing-leader', missingLeaderAdvice],
  ['missing-manager', missingManagerAdvice],
  ['short-materials', shortMaterialsAdvice],
  ['idle-disciples', idleDisciplesAdvice],
  ['upgrade-available', upgradeAdvice],
]);

/**
 * Up to three things worth doing now, most urgent first. Each row is
 * { id, priority, title, reason, tab, section, cta }; priority 1 is the most
 * urgent. The game object is never modified.
 */
export function getNextStepAdvice(game) {
  if (!isRecord(game) || !Array.isArray(game.disciples)) return [];
  const advice = [];
  RULES.forEach(([id, rule], index) => {
    if (advice.length === MAX_NEXT_STEP_ADVICE) return;
    let result = null;
    try {
      result = rule(game);
    } catch {
      // A malformed older save must not take the overview page down with it.
    }
    if (result) advice.push({ id, priority: index + 1, ...result });
  });
  return advice.length > 0 ? advice : [{
    id: 'all-clear',
    priority: RULES.length + 1,
    title: '目前沒有急事',
    reason: '宗門運作正常，可以放心推演下一旬。',
    tab: 'overview', section: 'next-season', cta: '前往推演',
  }];
}

const hasPositive = (record, keys) => isRecord(record) && keys.some((key) => Number(record[key]) > 0);

/**
 * The five first steps for a new sect, ticked off from the game state alone.
 * `available` is false when an older save lacks the ledger that step uses.
 */
export function getStarterChecklist(game) {
  if (!isRecord(game)) return [];
  const { nativeSaveMaps: maps, exploration, bookWriterId, techniques } = game;
  const leaderless = lacksExplorationLeader(game, readExploration(game));
  return [
    {
      id: 'first-xun', title: '推演第一旬', hint: '時間往前走，弟子才會修煉、隊伍才會前進。',
      tab: 'overview', section: 'next-season', cta: '前往推演',
      available: true, done: Number(game.seasonCount) > 0,
    },
    {
      id: 'first-merit', title: '升級一項功德設施', hint: '開局就有一點功德，任選一項長期加成。',
      tab: 'production', section: 'gongde', cta: '前往升級',
      available: isRecord(maps?.sf), done: hasPositive(maps?.sf, NATIVE_GONGDE_FACILITIES.map(({ key }) => key)),
    },
    {
      id: 'first-writer', title: '指派一位弟子撰寫功法', hint: '寫一卷要十年，越早開始越好。',
      tab: 'library', section: 'book-writer', cta: '選撰寫者',
      available: true,
      done: (Number.isInteger(bookWriterId) && Array.isArray(game.disciples) && Boolean(getDisciple(game, bookWriterId)))
        || (Array.isArray(techniques) && techniques.some((technique) => technique?.nativeWritten === true)),
    },
    {
      id: 'first-exploration', title: '完成一次秘境探索', hint: leaderless
        ? '最早的靈石來源。先指定隊長，隊伍才會出發。'
        : '最早的靈石來源；推演到進度滿就有收穫。',
      tab: 'exploration', section: 'exploration-team', cta: leaderless ? '指定隊長' : '看秘境隊伍',
      available: isRecord(exploration), done: hasPositive(exploration?.completionsByTarget, EXPLORATION_TARGETS.map(({ id }) => id)),
    },
    {
      id: 'first-peak', title: '把主峰升到第 1 階', hint: '擴建主峰，宗門才容得下更多人。',
      tab: 'production', section: 'main-peak', cta: '前往升級',
      available: isRecord(maps?.ints), done: hasPositive(maps?.ints, ['work0lv']),
    },
  ];
}
