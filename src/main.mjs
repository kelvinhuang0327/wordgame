import { ENEMIES, EQUIPMENT_CATEGORIES, EQUIPMENT_TIERS, EXPLORATION_TARGETS, JOBS, NATIVE_AUTO_SAVE_INTERVALS, NATIVE_AUTOSELECT_MODE, NATIVE_FRESH_START_SF_DEFAULTS, NATIVE_RELATIONSHIP_CHOICE_COUNTDOWN_SECONDS, NATIVE_COMBAT_UI_LAYOUT, NATIVE_FAMILY_NAMES, NATIVE_FIGHT_REWARD_LEDGER_KEYS, NATIVE_GAME_SPEEDS, NATIVE_GAME_TABLES, NATIVE_GONGDE_FACILITIES, NATIVE_INITIAL_TRAIT_IDS, NATIVE_INITIAL_TRAIT_GONGDE_ADJUSTMENTS, NATIVE_MARKET_CATALOG, NATIVE_SHOP_CATEGORY_BOUNDS, NATIVE_SHOP_TITLE_RESOURCES, NATIVE_SHOPMA_REWARD_BUNDLES, NATIVE_STATIC_FIELD_CANDIDATES, NATIVE_RESOURCE_LABELS, NATIVE_WORK_TARGET_OPTIONS_BY_TYPE, NATIVE_WORK_RATES, NATIVE_WORKUNLOCK_SCENE_CONTENT, PILL_CATALOG, REALMS, REALM_STAGES, RESOURCE_META, SEASONS, SPECIAL_EXPLORATION_TARGETS, TRAITS, WORK_MANAGER_REQUIREMENTS } from './data.mjs';
import {
  advanceSeason, addNativeW2DeputySlot, addNativeWorkTargetSlot, adjustNativeWorkTargetSelection, adjustNativeW2WorkCount, adjustWorkforceCount, assignAutoFightTeam, assignJob, assignPeakMaster, assignSectMaster, assignWorkManager, applyNativeLoadRepairs, attemptBreakthrough, expelDisciple, isNativeBookWriterEligible, getNativeBookWritingCapacity, calculateNativeInitialGongdeTotal, calculateNativeInitialTraitGongdeAdjustment, resolveNativeBirthChoice, queueNativeMasterDeathPrompt, prepareNativeSectMasterReplacementCandidates,
  breakthroughRate, calculateNativeExplorationEfficiency, calculateNativeWorkEfficiency, calculateNativeWorkTeamRate, nativeBreakthroughDeathPreview, canBreakthrough, canCraftEquipment, canCraftPill, canRepairEquipment, craftPill, createEquipment, createGame, SAVE_KEY,
  currentSeasonLabel, equipItem, expThreshold, fight, acceptNativeChampionshipChallenge, NATIVE_CHAMPIONTIME_RESET_VALUE, getNativeAutoSaveInterval, getNativeAutoSaveIntervalIndex, getNativeAutoSelectMode, getNativeAssignedFightTeam, getNativeFightPreviewTeam, getDisciple, getEquipmentEffectSummary, getEquipmentOwner, getNativeEquipmentSalePreview, getNativeEquipmentSoulProgress, getFightTeamStats, getNativeFightPreview, getNativeChallengeGateStatus, getNativeChampionshipPrizeCandidates, getNativeChampionshipMasterEligibility, hasPendingNativeChampionship, setNativeChampionshipMasterSelection, resolveNativeChampionshipDecision, getNativeW2LedgerDeltas, getNativeWorkLedgerDeltas, getNativeWorkshopLedgerDeltas, getGears, isNativeFightTeamSelectable, setNativeAutoSaveInterval, setNativeAutoSelectMode, setNativeFightTeamMember, syncNativeFightAttackLedger,
  getEquipmentRecipe, getPillRecipe, getRepairRecipe, getTreatmentPreview, getWorkManager, getProductionManagerSlot, getPeakMaster, toPersonId, healAll, isValidGameSave, loadSavedGame, migrateGameSave, passLegacy,
  getProductionTargetUnlock, getProductionXunCosts, getNativeW2WorkCapacity, getNativeW2WorkCount, getNativeWorkCountCapacity, getNativeW2SlotRoleAssignments, getNativeW2RosterSlotsForTarget, getNativeWorkBuildingUnlock, getNativeMainPeakUpgrade, getNativeWorkMaterialUnlock, getNativeWorkTargetSelection, getNativeWorkTargetSlotExpansion, getWorkforceCount, NATIVE_WORK_COUNT_KEYS, getGameSpeed, getGameSpeedIndex, setGameSpeed, getGuardFormation, getGuardFormationRepairPreview,
  getExplorationEligibleDisciples, getExplorationRosterOptions, getExplorationStatus, setExplorationLeader, setExplorationDeputy, setExplorationTarget, setExplorationNativeW2RosterSlot,
  getGuardFormationUpgradePreview, maxAttackForDisciple, canUseNativeWashPill, pillInventoryCount, repairEquipment,
  repairGuardFormation, storeCurrentGameAsync, loadSavedGameAsync, loadNativeSaveArchiveAsync, setBookWriter, setNativeFightTarget, setProductionTarget, upgradeBreakthroughMerit, upgradeGuardFormation,
  unequipItem, unlockNativeWorkBuilding, upgradeNativeMainPeak, getNativeWorkBuildingUpgrade, upgradeNativeWorkBuilding, unlockNativeWorkMaterial, usePill, useLongevityPill, reviveSectMasterWithLongevityPill, nativeMaximumAgeForDisciple, getNativeKnownAge, getNativeDrugCount, isNativeDrugInventoryKnown, setNativeW2SlotRole,
  NATIVE_ADDAY_GUEST_RESOLUTION_EVENTS, NATIVE_ADDAY_GUEST_FOLLOWUP_EVENT, healDisciple,
  NATIVE_ROOT_GUESTEVENT_UNRESOLVED_EVENT_IDS,
  NATIVE_LONGEVITY_PILL_INDEX, NATIVE_BOOK_WRITE_XUNS, NATIVE_BOOK_WRITTEN_EVENT, refreshNativeBookEffectsForPerson,
  createGamePersistenceSnapshot,
  saveNewGameSnapshotAsync, loadNewGameSnapshotAsync, hasNewGameSnapshotAsync, clearNewGameSnapshotAsync,
  resolveNativeAutoRecruitment,
  resolveNativeEvent51Proposal,
  resolveNativeGuestRelationshipProposal,
  resolveNativeRelationshipProposal,
} from './game.mjs';
import { getNativeGongdeFacilityStatus, getNativeMarketPreview, getNativeMarketSaleBonusUpgradeStatus, sellNativeEquipment, tradeNativeMarketResource, upgradeNativeGongdeFacility, upgradeNativeMarketSaleBonus } from './game.mjs';
import { decodeNativeWorkRoleCode, getNativeJobRole, nativeJobCodeForAction, NATIVE_PEAK_MASTER_CODES } from './native-roles.mjs';
import { updateNativeWaimenSpeed } from './native-overview-ledgers.mjs';
import { getNativeProtectionPopulationCap } from './game.mjs';
import { getNativeUnityRandom, nativeUnityRandom } from './native-unity-rng.mjs';
import { nativePersonFaceLayers } from './native-person-face-renderer.mjs';
import { generateNativePersonAppearance, NATIVE_PERSON_FACE_TABLES } from './native-person-appearance.mjs';
import { formatNativeFixedTwo, formatNativeShownum, formatNativeShownumf } from './native-format.mjs';
import {
  NATIVE_PERSON_COLOR_PALETTES,
  NATIVE_PERSON_COLOR_SAVE_KEYS,
  nativePersonAppearanceWithColorPalette,
  nativePersonColorIndexFromAppearance,
  nativeSavedPersonColor,
} from './native-person-palette.mjs';
import { NATIVE_WORK_PAGE_GUIDES } from './native-work-page-guides.mjs';
import { NATIVE_HELP_CONTENT } from './native-help-content.mjs';
import { getNativeOverviewTooltip } from './native-overview-help.mjs';
import { convertNativeSaveToGame } from './native-save-import.mjs';
import { resolveNativeLegacyName } from './native-legacy-name.mjs';
import {
  getNativeArchiveView,
  nativeArchiveHistoryHeader,
  nativeArchivePersonalHistoryRecord,
  nativeArchiveHistoryPayload,
  nativeArchiveLivePersonRecords,
  nativeArchivePersonName,
  nativeArchiveValueText,
  projectNativeDeadPersonArchive,
} from './native-archive-view.mjs';
import {
  nativePersonHistoryDisplay,
  nativeSectBreakthroughChanceDisplay,
  nativeSectAddayGuestDisplay,
  nativeSectBookWrittenDisplay,
  nativeSectEvent110111Display,
  nativeSectEvent115Display,
  nativeSectEvent117138Display,
  nativeSectCombatVictoryDisplay,
  nativeSectChampionshipCandidateDisplay,
  nativeSectChampionshipNoMasterDisplay,
  nativeSectChampionshipGiftDisplay,
  nativeSectAutoRecruitmentAcceptanceDisplay,
  nativeSectAutoRecruitmentDeclineDisplay,
  nativeSectDeathFlyDisplay,
  nativeSectPetTransformationDisplay,
  nativeSectGuestCreationConflictDisplay,
  nativeSectGuestDepartureDisplay,
  nativeSectGuestEvent56Display,
  nativeSectGuestEvent58Display,
  nativeSectGuestEvent59Display,
  nativeSectGuestEvent60Display,
  nativeSectGuestEvent61Or62Display,
  nativeSectGuestEvent65Display,
  nativeSectEvent67MissingPersonDisplay,
  nativeSectEvent69ReturnDisplay,
  nativeSectEvent83Display,
  nativeSectReplacementSpouseDisplay,
  nativeSectMarriageOutcomeDisplay,
  nativeSectPartnerChildDisplay,
  nativeSectDaoPactBetrayalDisplay,
  nativeGuestEvent34PromptDisplay,
  nativeSectLostDiscipleReturnDisplay,
  nativeSectRelatedDeathDisplay,
  nativeSectJobVacancyDisplay,
  nativeSectLifespanPillDisplay,
  nativeSectBreakthroughSurvivalDisplay,
  nativeSectExileOutcomeDisplay,
  nativePersonName,
  nativeInfoPersonName,
} from './native-history-display.mjs';
import { getNativeFightRosterBatch, getNextNativeFightRosterVisibleCount, NATIVE_FIGHT_ROSTER_BATCH_SIZE } from './native-fight-roster.mjs';
import { createNativeTimeLoop } from './native-time-loop.mjs';
import { nativeEvent51PromptDisplay } from './native-event51-display.mjs';
import { nativeEvent71PromptDisplay } from './native-event71-display.mjs';
import { nativeEvent81PromptDisplay, nativeEvent113PromptDisplay } from './native-event81-113-display.mjs';
import { getNextStepAdvice, getStarterChecklist } from './next-step-advice.mjs';
import {
  AUTO_BACKUP_ID, clearSaveSlotAsync, listSaveSlotsAsync, loadSaveSlotAsync, renameSaveSlotAsync,
  replaceCurrentSaveAsync, SAVE_SLOT_IDS, SAVE_SLOT_NAME_LIMIT, writeSaveSlotAsync,
} from './save-slots.mjs';

const app = document.querySelector('#app');
const toast = document.querySelector('#toast');
const NATIVE_NO_LONGEVITY_PILL_PROMPT = '當前未持有仙靈延寿丹，要前往商店購買嗎？';
const NATIVE_STORE_UNAVAILABLE_MESSAGE = '測試版暫不開放這個功能';
const NATIVE_EXILE_CONFIRMATION_PROMPT = '確定要將此人逐出師門嗎？';
const nativeGuestFollowupEventIds = new Set([...NATIVE_ROOT_GUESTEVENT_UNRESOLVED_EVENT_IDS, 63, NATIVE_ADDAY_GUEST_FOLLOWUP_EVENT]);
const tabs = [
  { id: 'overview', label: '宗門總覽', navLabel: '行動', icon: '⚑' },
  { id: 'production', label: '五峰營運', navLabel: '設施', icon: '⌂' },
  { id: 'disciples', label: '弟子名冊', navLabel: '門徒', icon: '☯' },
  { id: 'library', label: '功法與傳承', navLabel: '道具', icon: '▤' },
  { id: 'settings', label: '設置與存檔', navLabel: '設置', icon: '⚙' },
];

// Display preference only: kept apart from the save so exports, imports and
// save validation never see it.
const STARTER_CHECKLIST_KEY = 'wordgame-ui-starter-checklist-v1';
// Where a data-focus jump lands; the first visible match wins.
const FOCUS_TARGETS = Object.freeze({
  'book-writer': ['[data-book-writer]'],
  'next-season': ['.app-header__mobile-action [data-action="next-season"]', '.time-control'],
  'pending-choice': ['.native-choice-panel button', '.native-championship-entered'],
  'next-steps': ['.next-step-panel'],
  'starter-checklist-setting': ['[data-starter-checklist-setting]'],
  'sect-master': ['[data-sect-master]'],
  'exploration-team': ['.exploration-party'],
  'market-goods': ['.native-market-groups'],
  assignments: ['.assignment-panel'],
  'main-peak': ['.native-main-peak-upgrade'],
  gongde: ['.native-gongde-facilities'],
  'work-unlock': ['.native-work-building-panel'],
  'guard-formation': ['.guard-formation-panel'],
  ...Object.fromEntries(['herbs', 'mining', 'alchemy', 'forge'].map((jobId) => [`work-manager-${jobId}`, [`[data-work-manager="${jobId}"]`]])),
  ...Object.fromEntries(['guard', 'alchemy', 'forge'].map((jobId) => [`work-building-${jobId}`, [`[data-job-card="${jobId}"]`]])),
});

let game = loadSavedGame();
let starterChecklistOpen = readStarterChecklistOpen();
// The native main loop redraws the calendar before root.addday increments
// ints["time"]. Keep the visible date separate from the committed save time.
let displayedNativeDate = game ? currentSeasonLabel(game) : null;
let nativeInitialTraitSelectionOrder = [];
let nativeStartSexCode = 3;
let nativeStartAppearance = null;
const NATIVE_START_FACE_SELECTORS = Object.freeze([
  Object.freeze({ label: '臉型', slot: 2, table: 'c_bodyn' }),
  Object.freeze({ label: '眉形', slot: 4, table: 'c_brown' }),
  Object.freeze({ label: '眼睛', slot: 5, table: 'c_eyen' }),
  Object.freeze({ label: '唇形', slot: 6, table: 'c_moun' }),
  Object.freeze({ label: '後髮型', slot: 7, table: 'c_bhairn' }),
  Object.freeze({ label: '前髮型', slot: 8, table: 'c_fhairn' }),
  Object.freeze({ label: '服裝', slot: 9, table: 'c_clothn' }),
]);
const NATIVE_START_FACE_SLIDERS = Object.freeze([
  Object.freeze({ label: '髮色', slot: 16, min: 0, max: 360 }),
  Object.freeze({ label: '髮灰度', slot: 17, min: 20, max: 200 }),
  Object.freeze({ label: '髮亮度', slot: 18, min: 20, max: 200 }),
  Object.freeze({ label: '服色', slot: 19, min: 0, max: 360 }),
]);
let loadingSavedGame = Boolean(globalThis.indexedDB);
let archivedNewGameSnapshotAvailable = false;
let activeTab = 'overview';
let nativeHelpOpen = false;
let nativeOverviewTooltipKey = null;
let nativeEquipmentSoulFacePreview = null;
let nativeMarketAmount = 1;
let nativeWorkPageGuideIndex = 0;
let selectedId = game?.disciples?.[0]?.id ?? 1;
let activeRosterPage = 0;
let departedRosterPage = 0;
let equipmentInventoryPage = 0;
let secondaryRoute = null;
let nativeArchiveCache = null;
let nativeArchiveLoading = false;
let nativeArchiveViewKind = 'deadPeople';
let nativeArchiveQuery = '';
let nativeArchivePageIndex = 0;
let nativeArchiveSelectedIndex = null;
let nativeImportPreview = null;
let nativeImportBusy = false;
let nativeImportConfirmOpen = false;
// Slot summaries for the settings page; null until they are first read.
let saveSlots = null;
let saveSlotsLoading = false;
let saveSlotDialog = null;
// The sect left behind by "new game", kept until the new one replaces its save.
let gameBeforeNewGame = null;
let nativeExileConfirmation = null;
let nativeMasterDeathFlow = null;
let nativeMasterReplacementSelectedId = null;
let nativeLongevityPillFlow = null;
let nativeLongevityPillTimer = null;
let nativeStoreNoticeOpen = false;
let battleEnemy = 'target-0';
let battleTeam = game ? getNativeFightPreviewTeam(game) : [];
let battleRosterOpen = false;
let battleRosterVisibleCount = NATIVE_FIGHT_ROSTER_BATCH_SIZE;
let nativeChampionshipDialogOpen = false;
let nativeChampionshipEntered = false;
let nativeChampionshipPrizeId = null;
let nativeChampionshipNoMasterAskCandidateId = null;
let seasonAdvancePending = false;
let seasonAdvanceTimer = null;
const nativeMainLoopScheduler = typeof window !== 'undefined' && window.document === document
  ? createNativeTimeLoop({
    getIntervalMs: () => getGameSpeed(game).waitSeconds * 1000,
    onCheck: () => processPendingSeasonAdvance(),
  })
  : null;
if (!loadingSavedGame) queueNativeMasterDeathCheckFromCurrentSave();
let toastTimer;
let saveQueue = Promise.resolve();
// True while saves only reach localStorage because IndexedDB refuses them.
let savingToFallback = false;
let saveNotice = '';
const NATIVE_NEWGAME_SNAPSHOT_KEY = `${SAVE_KEY}-before-newgame`;
const nativeRelationshipChoiceRemaining = new Map();
let nativeRelationshipChoiceTimer = null;
let nativeRelationshipChoiceTimerKey = null;
let nativeRelationshipImmediateTimeout = null;
let nativeRelationshipImmediateTimeoutKey = null;
let nativeChoicePausedForInfoKey = null;

/** Run storage work after every earlier save, so writes never overtake each other. */
function enqueueSave(work) {
  const run = saveQueue.catch(() => false).then(work);
  saveQueue = run;
  return run;
}

async function persistGame(source = game, nativeArchive = null) {
  if (!source) return false;
  const store = () => storeCurrentGameAsync(source, globalThis.localStorage, globalThis.indexedDB, nativeArchive);
  const { saved, usedFallback, full } = await (globalThis.indexedDB ? enqueueSave(store) : store());
  if (full) queueSaveNotice('存檔太大，瀏覽器放不下，這次沒有存成功。請到「設置」匯出存檔留一份。');
  else if (usedFallback && !savingToFallback) {
    queueSaveNotice('瀏覽器的主要存檔區寫不進去，進度已改存在備用位置，下次打開仍會是最新進度。建議到「設置」匯出存檔留一份。');
  }
  // Warn once, and again only if saving works in between.
  if (saved) savingToFallback = usedFallback;
  return saved;
}

/** Show a storage warning together with whatever the current action announces next. */
function queueSaveNotice(message) {
  saveNotice = message;
  setTimeout(() => { if (saveNotice) announce(saveNotice, 'warning'); }, 0);
}

function withNativeLoadEvent178(loadedGame) {
  if (!loadedGame) return loadedGame;
  // root.addhistorya event 178 is the fresh-cycle welcome row. A reload must
  // preserve the native sect-history feed already present in the save; only
  // seed the welcome row when the loaded state has no native history yet.
  if (!Array.isArray(loadedGame.nativeHistoryEvents) || loadedGame.nativeHistoryEvents.length === 0) {
    loadedGame.nativeHistoryEvents = [{ eventId: 178, nativeYear: loadedGame.year }];
  }
  return loadedGame;
}

function syncBattleTeamFromNative() {
  battleTeam = game ? getNativeFightPreviewTeam(game) : [];
  return battleTeam;
}

if (loadingSavedGame) {
  game = null;
  nativeExileConfirmation = null;
  displayedNativeDate = null;
  Promise.all([loadSavedGameAsync(), hasNewGameSnapshotAsync()]).then(([saved, hasSnapshot]) => {
    game = withNativeLoadEvent178(saved);
    archivedNewGameSnapshotAvailable = hasSnapshot;
    nativeExileConfirmation = null;
    displayedNativeDate = game ? currentSeasonLabel(game) : null;
    queueNativeMasterDeathCheckFromCurrentSave();
    loadingSavedGame = false;
    selectedId = game?.disciples?.[0]?.id ?? 1;
    syncBattleTeamFromNative();
    if (game?.disciples?.some((person) => person.fly && person.alive)) persistGame(game);
    render();
  }).catch(() => {
    loadingSavedGame = false;
    render();
  });
} else if (game) {
  game = withNativeLoadEvent178(game);
  if (game.disciples?.some((person) => person.fly && person.alive)) persistGame(game);
}

const escapeHtml = (value) => String(value ?? '').replace(/[&<>"']/g, (char) => ({
  '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
}[char]));
const fmt = (value) => new Intl.NumberFormat('zh-TW').format(Math.floor(Number(value) || 0));
const expThresholdLabel = (value) => Number.isFinite(value) ? fmt(value) : '未知';
const fmtEffect = (value) => Number(Number(value).toFixed(2)).toString();
const fmtNativeRate = (value) => new Intl.NumberFormat('zh-TW', { maximumFractionDigits: 6 }).format(Number(value) || 0);
const nativeCdayMaintenanceLabel = (person) => {
  if (person?.isPet === true || person?.fly === true) return '本旬不收旬費';
  const nativeJob = Number.isInteger(person?.nativeJob)
    ? person.nativeJob
    : nativeJobCodeForAction(person?.job);
  if (!Number.isInteger(nativeJob)) return '旬費未知';
  if (nativeJob >= 1) return '免收旬費';
  const fees = NATIVE_STATIC_FIELD_CANDIDATES.unmappedArrays.lv_money.values;
  const nativeLevel = person?.nativeLevelL;
  const fee = Number.isInteger(nativeLevel) ? fees[nativeLevel] : null;
  return Number.isFinite(fee) ? `旬費 ${fmtNativeRate(fee)} 靈石/旬` : '旬費未知';
};
const NATIVE_STATUS_FLOAT_KEYS = Object.freeze({ stones: 'money', protectedPeople: 'people' });
const NATIVE_RESOURCE_SPEED_KEYS = Object.freeze(Object.fromEntries(
  Object.entries(NATIVE_FIGHT_REWARD_LEDGER_KEYS).map(([id, ledgerKey]) => [
    id,
    id === '0' ? 'moneyspeed' : id === '1' ? 'peoplespeed' : `${ledgerKey}speed`,
  ]),
));
const NATIVE_OVERVIEW_INT_ROWS = Object.freeze([
  { key: 'neimen', label: '內門弟子', capacityKey: 'allneimen' },
  { key: 'waimen', label: '外門弟子', capacityKey: 'waimenmax' },
  { key: 'xianzhiwaimen', label: '閒置弟子', rateKey: 'waimenspeed', rateUnit: '年' },
  { key: 'peoples', label: '庇護人數上限', helpKey: 'peoples' },
  { key: 'fly', label: '飛升人數' },
  { key: 'tianti', label: '天梯修復進度', denominator: 100 },
]);

function nativeOverviewIntValue(ints, key) {
  const value = Object.hasOwn(ints, key) ? ints[key] : 0;
  if (key === 'tianti') return Number.isSafeInteger(value) ? `${value}/100` : '未知';
  return formatNativeShownum(value);
}

function nativeOverviewIntRows(ints, floats, helps, keys = null) {
  const waimenspeed = updateNativeWaimenSpeed(ints, floats);
  const rows = keys
    ? NATIVE_OVERVIEW_INT_ROWS.filter(({ key }) => keys.includes(key))
    : NATIVE_OVERVIEW_INT_ROWS;
  return rows.map(({ key, label, capacityKey, rateKey, rateUnit, helpKey }) => {
    const capacityTooltip = capacityKey
      ? getNativeOverviewTooltip({ nativeSaveMaps: { helps } }, capacityKey)
      : null;
    const valueTooltip = helpKey
      ? getNativeOverviewTooltip({ nativeSaveMaps: { helps } }, helpKey)
      : null;
    const capacityValue = capacityKey
      ? capacityTooltip
        ? `<button type="button" class="status-count__native-capacity status-count__native-capacity--help" data-native-overview-key="${capacityKey}" data-action="native-overview-tooltip-open" data-help-key="${capacityKey}" aria-haspopup="dialog" aria-label="查看${escapeHtml(capacityTooltip.title)}說明">/${escapeHtml(nativeOverviewIntValue(ints, capacityKey))}</button>`
        : `<span class="status-count__native-capacity" data-native-overview-key="${capacityKey}">/${escapeHtml(nativeOverviewIntValue(ints, capacityKey))}</span>`
      : '';
    const rateValue = rateKey && waimenspeed !== null
      ? `<button type="button" class="status-count__native-rate status-count__native-rate--help" data-native-overview-key="${rateKey}" data-action="native-overview-tooltip-open" data-help-key="${rateKey}" aria-haspopup="dialog" aria-label="查看外門弟子年招募說明">+${escapeHtml(String(waimenspeed))}/${rateUnit}</button>`
      : '';
    const value = valueTooltip
      ? `<button type="button" class="status-count__native-capacity status-count__native-capacity--help" data-native-overview-key="${helpKey}" data-action="native-overview-tooltip-open" data-help-key="${helpKey}" aria-haspopup="dialog" aria-label="查看${escapeHtml(valueTooltip.title)}說明">${escapeHtml(nativeOverviewIntValue(ints, key))}</button>`
      : escapeHtml(nativeOverviewIntValue(ints, key));
    const valueClass = capacityKey
      ? ' class="status-count__native-values status-count__native-values--capacity"'
      : rateKey ? ' class="status-count__native-values status-count__native-values--rate"' : '';
    return `<div class="status-count status-count--native" data-native-overview-key="${key}"><span>${label}</span><b${valueClass}>${value}${capacityValue}${rateValue}</b></div>`;
  }).join('');
}

function statusResourceAmount(item) {
  const key = NATIVE_STATUS_FLOAT_KEYS[item.id];
  const floats = game.nativeFloats ?? game.nativeSaveMaps?.floats;
  if (!key || !floats || typeof floats !== 'object' || Array.isArray(floats)) return fmt(game.resources[item.id]);
  return formatNativeShownumf(Object.hasOwn(floats, key) ? floats[key] : 0);
}

function normalizeNativeOverviewMoney(floats) {
  if (!floats || typeof floats !== 'object' || Array.isArray(floats)) return false;
  const money = Object.hasOwn(floats, 'money') ? floats.money : 0;
  if (!Number.isFinite(money) || money >= 0) return false;

  floats.money = 0;
  const savedFloats = game.nativeSaveMaps?.floats;
  if (savedFloats && typeof savedFloats === 'object' && !Array.isArray(savedFloats) && savedFloats !== floats) {
    savedFloats.money = 0;
  }
  if (game.resources && typeof game.resources === 'object') game.resources.stones = 0;
  return true;
}

function nativeStatusResourceRate(item) {
  if (item.id !== 'protectedPeople') return null;
  const floats = game.nativeFloats ?? game.nativeSaveMaps?.floats;
  if (!floats || typeof floats !== 'object' || Array.isArray(floats)) return null;
  const speed = Object.hasOwn(floats, 'peoplespeed') ? floats.peoplespeed : 0;
  return Number.isFinite(speed) ? `+${formatNativeFixedTwo(speed)}/旬` : '未知';
}

function nativeResourceTrend(resourceId, floats) {
  const speedKey = NATIVE_RESOURCE_SPEED_KEYS[resourceId];
  if (!speedKey || !floats || typeof floats !== 'object' || Array.isArray(floats)) {
    return { state: 'unknown', text: '' };
  }
  const speed = Object.hasOwn(floats, speedKey) ? floats[speedKey] : 0;
  if (!Number.isFinite(speed)) return { state: 'unknown', text: '' };
  if (speed > 0) return { state: 'positive', text: '  ▲▲' };
  if (speed < 0) return { state: 'negative', text: '  ▼▼' };
  return { state: 'zero', text: '' };
}

function nativeResourceTrendMarkup(resourceId, floats) {
  const { state, text } = nativeResourceTrend(resourceId, floats);
  return `<strong class="status-resource__trend" data-native-resource-indicator="${state}">${text}</strong>`;
}

function statusResourceRow(item, nativeLedger = false) {
  const nativeRate = nativeStatusResourceRate(item);
  // The native screen shows paired money trend markers and root.moneyspeeds()
  // maps moneyspeed's sign to those markers. Its caller was not found in the
  // inspected IL2CPP call sites, so this remains an evidence-labeled binding.
  const nativeMoneyTrendMarkup = nativeLedger && item.id === 'stones'
    ? nativeResourceTrendMarkup('0', game.nativeFloats ?? game.nativeSaveMaps?.floats)
    : '';
  const rateTooltip = item.id === 'protectedPeople'
    ? getNativeOverviewTooltip(game, 'peoplespeed')
    : null;
  const nativeRateMarkup = nativeRate === null
    ? ''
    : rateTooltip
      ? `<button type="button" class="status-resource__rate status-resource__rate--help" data-action="native-overview-tooltip-open" data-help-key="peoplespeed" aria-haspopup="dialog" aria-label="查看${escapeHtml(rateTooltip.title)}說明">${escapeHtml(nativeRate)}</button>`
      : `<small class="status-resource__rate">${escapeHtml(nativeRate)}</small>`;
  if (nativeLedger) {
    return `<div class="status-resource status-resource--native-ledger"><span>${item.name}</span><b><span class="status-resource__amount">${statusResourceAmount(item)}</span>${nativeMoneyTrendMarkup}${nativeRateMarkup}</b></div>`;
  }
  return `<div class="status-resource"><span><i>${item.id === 'pills' ? `<img class="resource-icon-image" src="${asset('pill-icon.png')}" alt="" />` : item.icon}</i>${item.name}</span><b><span class="status-resource__amount">${statusResourceAmount(item)}<small>${item.unit}</small></span>${nativeRateMarkup}</b></div>`;
}

function equipmentEffectText(item) {
  const effects = getEquipmentEffectSummary(item);
  if (effects.length) return effects.map(({ id, name, value }) => `${name} ${value > 0 ? '+' : ''}${fmtEffect(value)}${id === 0 || id === 2 || id === 8 || (id >= 4 && id <= 7) || id === 9 || id === 10 ? '%' : ''}`).join('・');
  return `武力 +${fmt(item.attack)}${item.hp ? `・氣血 +${fmt(item.hp)}` : ''}`;
}

function nativeEquipmentSoulFace(item) {
  const categoryId = Number.isInteger(item?.categoryId)
    ? item.categoryId
    : EQUIPMENT_CATEGORIES.findIndex(({ name }) => name === item?.kind);
  const nativeId = Number.isInteger(item?.nativeId) ? item.nativeId : item?.id;
  if (!Number.isSafeInteger(categoryId) || !EQUIPMENT_CATEGORIES.some(({ id }) => id === categoryId)
    || !Number.isSafeInteger(nativeId) || nativeId < 0) return null;
  const face = game?.nativeEquipmentFacesByCategory?.[String(categoryId)]?.[String(nativeId)];
  if (!Array.isArray(face) || face[0] !== nativeId) return null;
  try {
    nativePersonFaceLayers(face, 100, { allowMissingCloth: true });
  } catch {
    return null;
  }
  return { categoryId, nativeId, face };
}

function nativeEquipmentSoulFacePreviewModal() {
  if (!nativeEquipmentSoulFacePreview || !game) return '';
  const item = game.equipment.find((candidate) => {
    const face = nativeEquipmentSoulFace(candidate);
    return face?.categoryId === nativeEquipmentSoulFacePreview.categoryId
      && face.nativeId === nativeEquipmentSoulFacePreview.nativeId;
  });
  const resolved = item ? nativeEquipmentSoulFace(item) : null;
  if (!resolved) return '';
  const category = EQUIPMENT_CATEGORIES[resolved.categoryId];
  const accessibleName = `${item.name}魂相`;
  return `<div class="native-equipment-soul-face" data-native-equipment-soul-face-preview="${resolved.categoryId}:${resolved.nativeId}"><button class="native-equipment-soul-face__backdrop" data-action="native-equipment-soul-face-close" aria-label="關閉魂相"></button><section class="native-equipment-soul-face__panel" role="dialog" aria-modal="true" aria-labelledby="native-equipment-soul-face-title"><header class="native-equipment-soul-face__heading"><div><span class="eyebrow">原生 faceCamera.addface・類別 ${resolved.categoryId}／ID ${resolved.nativeId}</span><h2 id="native-equipment-soul-face-title">${escapeHtml(accessibleName)}</h2><p>${escapeHtml(category?.name ?? '法器')}・原生臉型 ${resolved.face[1]}</p></div><button class="native-equipment-soul-face__close" data-action="native-equipment-soul-face-close" aria-label="關閉魂相" title="關閉">×</button></header><div class="native-equipment-soul-face__portrait" role="img" aria-label="${escapeHtml(accessibleName)}">${avatarHtml({ color: 'blue', nativeAppearance: resolved.face, age: 100, allowMissingCloth: true }, 'portrait')}</div><p class="native-equipment-soul-face__note">依原生裝備詳情回呼，以已保存的 22 槽魂相向量和成人臉型參數生成；服裝槽 -1 會略過衣料覆寫，本地改用 faceCamera prefab 預設衣料 c4_cloth8；原生可見結果仍待比對。</p></section></div>`;
}

const money = (value) => `${fmt(value)} 枚`;
const nativeResourceLabel = (resourceId) => NATIVE_RESOURCE_LABELS[resourceId] ?? '';
const personColor = (person) => ['rose', 'green', 'blue'].includes(person?.color) ? person.color : 'blue';
const realmName = (person) => REALMS[person?.realm] ?? '飛升';
const layerName = (person) => REALM_STAGES[person?.realm]?.[person?.layer] ?? '境界未知';

function announce(message, kind = 'info') {
  if (!message) return;
  const notice = saveNotice === message ? '' : saveNotice;
  saveNotice = '';
  toast.textContent = `${message}${notice}`;
  toast.className = `toast toast--visible toast--${notice ? 'warning' : kind}`;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { toast.className = 'toast'; }, 3300);
}

function readStarterChecklistOpen() {
  try {
    return globalThis.localStorage?.getItem(STARTER_CHECKLIST_KEY) === 'open';
  } catch {
    return false;
  }
}

function setStarterChecklistOpen(open) {
  starterChecklistOpen = open;
  try {
    globalThis.localStorage?.setItem(STARTER_CHECKLIST_KEY, open ? 'open' : 'closed');
  } catch {
    // Storage is full or blocked: the choice still holds until the page reloads.
  }
}

function focusTarget(name) {
  for (const selector of FOCUS_TARGETS[name] ?? []) {
    const node = app.querySelector(selector);
    if (!node || node.offsetParent === null) continue;
    // Panels are not focusable on their own; let keyboard users continue from here.
    if (!(node.tabIndex >= 0)) node.tabIndex = -1;
    node.focus();
    node.scrollIntoView?.({ block: 'start' });
    return;
  }
}

function commit(message, kind = 'success') {
  if (game) persistGame(game).then((saved) => {
    if (!saved) announce('瀏覽器未能儲存進度；目前畫面仍保留。', 'warning');
  });
  render();
  announce(message, kind);
}

function cancelPendingSeasonAdvance() {
  if (seasonAdvanceTimer !== null) clearTimeout(seasonAdvanceTimer);
  seasonAdvanceTimer = null;
  seasonAdvancePending = false;
}

function syncNativeMainLoopScheduler() {
  if (!nativeMainLoopScheduler) return;
  if (game && !nativeImportBusy) nativeMainLoopScheduler.start();
  else nativeMainLoopScheduler.stop();
}

function processPendingSeasonAdvance() {
  if (!game || !seasonAdvancePending || nativeImportBusy) return false;
  seasonAdvancePending = false;
  // showlrect0 -> root.redate runs before root.addday in the native one-shot
  // loop, so this is the date the original screen keeps after this update.
  displayedNativeDate = currentSeasonLabel(game);
  const result = advanceSeason(game);
  const newGuestCount = result.nativeGuestCreations?.length ?? 0;
  const fallbackGuestCount = result.nativeAddayFallbackGuestCreations?.length ?? 0;
  const guestResolutions = result.nativeGuestEvent567Resolutions ?? [];
  const guestEvent60Resolutions = result.nativeGuestEvent60Resolutions ?? [];
  const guestEvent61Resolutions = result.nativeGuestEvent61Resolutions ?? [];
  const guestEvent62Resolutions = result.nativeGuestEvent62Resolutions ?? [];
  const relationshipProposals = result.nativeGuestRelationshipProposalEvents ?? [];
  const nativeRelationshipProposals = result.nativeRelationshipProposalEvents ?? [];
  const updates = [];
  const unknownNativeExperience = result.nativeExperienceUnknowns ?? [];
  if (unknownNativeExperience.length > 0) {
    updates.push(`${unknownNativeExperience.length} 位人物缺少原生修為計算資料，本旬未套用估算增量`);
  }
  const unknownNativeAgeRecovery = result.nativeAgeRecoveryUnknowns ?? [];
  if (unknownNativeAgeRecovery.length > 0) {
    updates.push(`${unknownNativeAgeRecovery.length} 位人物的年齡或原生特質資料未解析，本旬未推定壽元上限或傷勢恢復`);
  }
  const unknownNativeBreakthrough = result.nativeBreakthroughUnknowns ?? [];
  if (unknownNativeBreakthrough.length > 0) {
    updates.push(`${unknownNativeBreakthrough.length} 位人物的原生突破率、死亡率或亂數輸入未知，本旬未套用突破結果`);
  }
  if (result.nativeAddayRngOrderStop) {
    const stop = result.nativeAddayRngOrderStop;
    const skippedPeople = result.nativeAddayRngOrderSkippedPeople?.length ?? 0;
    const sourceName = getDisciple(game, stop.sourcePersonId)?.name ?? '一位弟子';
    const routeLabel = ({
      'event51-auto-recruitment': '自動招募',
      'B14344-fallback-guest': '客卿生成',
      'native-adday-partner-child': '道侶子嗣',
      'event78-relationship-proposal': '道侶事件',
      'event81-proposal': '人際事件',
      'event113-continuation': '靈寵事件',
    })[stop.callSite] ?? '原生事件';
    updates.push(`${sourceName}的${routeLabel}亂數前綴尚未解析；為避免錯用全域亂數，本旬後續 ${skippedPeople} 位人物與相鄰亂數結果暫不推演`);
  }
  if (result.nativeCombat?.status === 'unknown-native-tags') {
    const person = getDisciple(game, result.nativeCombat.personId);
    updates.push(`討伐結算暫停：${person?.name ?? '參戰人物'}的原生特質清單不完整，尚未套用戰敗結果`);
  }
  const countRewardUnknownDraws = (unknowns) => unknowns.reduce(
    (count, unknown) => count + (Array.isArray(unknown.draws) ? unknown.draws.length : 1),
    0,
  );
  const nativeW2RewardUnknownCount = countRewardUnknownDraws(
    result.nativeWorkLedger?.w2?.cwtime?.rewardUnknowns ?? [],
  );
  const explorationRewardUnknownCount = nativeW2RewardUnknownCount
    + (result.exploration?.nativeCwtimeApplied
      ? 0
      : countRewardUnknownDraws(result.exploration?.rewardUnknowns ?? []));
  if (explorationRewardUnknownCount > 0) {
    updates.push(`秘境探索有 ${explorationRewardUnknownCount} 筆獎勵亂數輸入無效，該筆未估算入帳`);
  }
  const forgeCwtimeSlots = result.nativeWorkLedger?.workshops?.cwtime?.forge?.slots ?? [];
  const estimatedForgeCount = forgeCwtimeSlots.filter(({ outputStatus }) =>
    outputStatus === 'generated-estimate').length;
  const unknownForgeCount = forgeCwtimeSlots.filter(({ outputStatus }) =>
    outputStatus === 'unknown-rng').length;
  if (unknownForgeCount > 0) {
    updates.push(`W6 有 ${unknownForgeCount} 個工作槽達到完成門檻，但原生 RNG 輸入未知，未生成估算法器`);
  } else if (estimatedForgeCount > 0) {
    updates.push(`W6 本旬完成 ${estimatedForgeCount} 件法器；類別、效果與名稱由原型估算，尚未與原 App 對照`);
  }
  if (result.nativeBookWriting?.status === 'completed') {
    const bookUpdate = result.nativeBookWriting.generationStatus === 'generated-partial'
      ? '已生成部分原生條件與效果資料'
      : '書名、條件與效果仍待考證';
    updates.push(`${getDisciple(game, result.nativeBookWriting.writerId)?.name ?? '撰寫弟子'}完成十年功法撰寫；${bookUpdate}`);
    if (result.nativeBookWriting.writerLimitReached) updates.push('撰寫者已達目前境界著作上限，停止派遣');
  }
  for (const progress of result.nativeTiantiProgressions ?? []) {
    const awardedNames = progress.awardedItems.map(({ name }) => name);
    const awardText = awardedNames.length > 0
      ? `新增 ${awardedNames.join('、')}`
      : '本次沒有新的里程碑法器';
    updates.push(`${progress.personName}突破後，天梯修復進度 ${progress.currentProgress}→${progress.effectiveProgress}/100；${awardText}。金裝原生佩戴條件尚未還原，效果仍按估算處理`);
  }
  if (newGuestCount > 0) updates.push(`新增 ${newGuestCount} 位待處理訪客（原生事件 567）`);
  if (fallbackGuestCount > 0) updates.push(`原生事件 54 路徑新增 ${fallbackGuestCount} 位客卿訪客`);
  const leaveEventResolutions = result.nativeLeaveEventResolutions ?? [];
  const pendingBirthCount = leaveEventResolutions.filter(({ status }) => status === 'event71-choice-pending').length;
  const returnedLeaveCount = leaveEventResolutions.filter(({ status }) => status === 'event69-returned'
    || status === 'event69-returned-partial').length;
  const event70ReturnedCount = leaveEventResolutions.filter(({ status }) => status === 'event70-returned-partial').length;
  const event70NoReturnCount = leaveEventResolutions.filter(({ status }) => status === 'event70-expired-no-return-partial').length;
  const unresolvedLeaveCount = leaveEventResolutions.filter(({ status }) => status === 'event70-expiry-unresolved').length;
  if (pendingBirthCount > 0) updates.push(`${pendingBirthCount} 位失散子嗣提出入門，等待掌門裁決（原生事件 71）`);
  if (returnedLeaveCount > 0) updates.push(`${returnedLeaveCount} 位離宗弟子依事件 69 回到宗門，心境下降 50`);
  if (event70ReturnedCount > 0) updates.push(`${event70ReturnedCount} 位離宗弟子依事件 70 的關係判定回到宗門`);
  if (event70NoReturnCount > 0) updates.push(`${event70NoReturnCount} 位離宗弟子的原生事件 70 到期後未觸發返宗`);
  if (unresolvedLeaveCount > 0) updates.push(`${unresolvedLeaveCount} 位離宗弟子的原生事件 70 因資料不完整，無法解析到期效果`);
  if (relationshipProposals.length > 0) updates.push(`${relationshipProposals.length} 位訪客提出原生事件 34 道侶提議，等待裁決`);
  if (nativeRelationshipProposals.length > 0) updates.push(`${nativeRelationshipProposals.length} 位弟子觸發原生事件 78 道侶提議，等待裁決`);
  if (guestResolutions.length > 0) {
    const labels = {
      'source-present': '建立者仍在本門',
      'source-departed': '建立者已離宗、訪客心境 -10',
      'source-dead': '建立者已亡、訪客心境 -10',
      'source-not-found': '查無建立者、訪客仍離宗',
    };
    const counts = guestResolutions.reduce((summary, resolution) => {
      const label = labels[resolution.outcome] ?? '結果未辨識';
      summary.set(label, (summary.get(label) ?? 0) + 1);
      return summary;
    }, new Map());
    updates.push(`事件 567 到期：${[...counts].map(([label, count]) => `${label} ${count} 位`).join('；')}`);
    const event179Count = guestResolutions.filter(({ guestEventFollowup }) => guestEventFollowup?.status === 'scheduled-event-179').length;
    if (event179Count > 0) updates.push(`其中 ${event179Count} 位排入原生事件 179`);
  }
  const guestEvent179Resolutions = result.nativeGuestEvent179Resolutions ?? [];
  const guestEvent60ScheduleUnknown = guestEvent60Resolutions.filter(
    ({ status }) => status === 'effects-applied-schedule-unknown',
  ).length;
  if (guestEvent60Resolutions.length > 0) {
    updates.push(`原生事件 60 到期：${guestEvent60Resolutions.length} 位訪客完成家族變更與已知職務清理${guestEvent60ScheduleUnknown > 0 ? `；${guestEvent60ScheduleUnknown} 位後續事件選擇仍待解析` : ''}`);
  }
  if (guestEvent61Resolutions.length > 0) {
    const bountyTotal = guestEvent61Resolutions.reduce((sum, resolution) => sum + (resolution.rawBounty ?? 0), 0);
    updates.push(`原生事件 61 到期：${guestEvent61Resolutions.length} 位魔修被剿除，懸賞增加 ${fmt(bountyTotal)} 靈石`);
  }
  const guestEvent62Count = guestEvent62Resolutions.filter(({ status }) => status === 'applied').length;
  if (guestEvent62Count > 0) updates.push(`原生事件 62 到期：${guestEvent62Count} 位訪客與弟子結下仇怨`);
  const guestEvent60GateMisses = (result.nativeGuestKnownNoopEventExpirations ?? [])
    .filter(({ eventNum }) => eventNum === 60).length;
  if (guestEvent60GateMisses > 0) updates.push(`原生事件 60 到期：${guestEvent60GateMisses} 位訪客因仍有仇敵而未觸發後續變更`);
  if (guestEvent179Resolutions.length > 0) {
    const knownRelationshipStatuses = new Set([
      'applied-known-inputs', 'known-same-sex-noop', 'source-not-live',
    ]);
    const knownRelationshipResolutions = guestEvent179Resolutions.filter(({ relationshipStatus }) =>
      knownRelationshipStatuses.has(relationshipStatus));
    const partialRelationshipResolutions = guestEvent179Resolutions.filter(({ relationshipStatus }) =>
      typeof relationshipStatus === 'string' && relationshipStatus.startsWith('partial-'));
    const unknownRelationshipCount = guestEvent179Resolutions.length
      - knownRelationshipResolutions.length - partialRelationshipResolutions.length;
    updates.push(`原生事件 179 配對到期：${guestEvent179Resolutions.length} 位訪客`);
    const pairs = knownRelationshipResolutions.reduce((summary, resolution) => {
      summary.set(resolution.friendshipAdditions, (summary.get(resolution.friendshipAdditions) ?? 0) + 1);
      return summary;
    }, new Map());
    if (pairs.size > 0) {
      updates.push(`已確認關係：${[...pairs].map(([count, people]) => `${people} 位訪客新增 ${count} 筆好友`).join('；')}`);
    }
    const partialFriendshipAdditions = partialRelationshipResolutions
      .reduce((sum, resolution) => sum + (Number.isInteger(resolution.friendshipAdditions)
        ? resolution.friendshipAdditions : 0), 0);
    if (partialRelationshipResolutions.length > 0) {
      updates.push(`${partialRelationshipResolutions.length} 位訪客關係處理未完成，已確認新增 ${partialFriendshipAdditions} 筆好友`);
    }
    if (unknownRelationshipCount > 0) {
      updates.push(`${unknownRelationshipCount} 位訪客關係資料不足，好友結果未確認`);
    }
    const giftedCount = guestEvent179Resolutions.filter(({ gift }) => gift?.status === 'gifted'
      || gift?.status === 'gifted-and-equipped').length;
    const equippedCount = guestEvent179Resolutions.filter(({ gift }) => gift?.autoEquipped).length;
    const unknownGiftCount = guestEvent179Resolutions.filter(({ gift }) => gift?.status === 'unknown-guest-level').length;
    if (giftedCount > 0) updates.push(`其中 ${giftedCount} 位訪客依原生流程贈送法器，${equippedCount} 件自動裝入恩人空槽`);
    if (unknownGiftCount > 0) updates.push(`${unknownGiftCount} 位訪客缺少可確認的法器等級，贈與效果保留未解析`);
    const unresolvedGift = ({ gift }) => gift?.status === 'unknown-guest-level'
      || gift?.status === 'not-created-inputs-unknown'
      || gift?.status === 'not-created-rng-unknown';
    const unresolvedFollowup = ({ guestEventFollowup }) =>
      guestEventFollowup?.remainingGuestEventUnknown === true;
    const giftAndFollowupUnknownCount = guestEvent179Resolutions
      .filter((resolution) => unresolvedGift(resolution) && unresolvedFollowup(resolution)).length;
    const giftOnlyUnknownCount = guestEvent179Resolutions
      .filter((resolution) => unresolvedGift(resolution) && !unresolvedFollowup(resolution)).length;
    const followupOnlyUnknownCount = guestEvent179Resolutions
      .filter((resolution) => !unresolvedGift(resolution) && unresolvedFollowup(resolution)).length;
    if (giftAndFollowupUnknownCount > 0) {
      updates.push(`${giftAndFollowupUnknownCount} 位訪客的法器贈與與後續排程仍待解析`);
    }
    if (giftOnlyUnknownCount > 0) {
      updates.push(`${giftOnlyUnknownCount} 位訪客的法器贈與仍待解析`);
    }
    if (followupOnlyUnknownCount > 0) {
      updates.push(`${followupOnlyUnknownCount} 位訪客的後續事件排程仍待解析`);
    }
  }
  const unresolvedGuestEventExpirations = result.nativeGuestUnresolvedEventExpirations ?? [];
  if (unresolvedGuestEventExpirations.length > 0) {
    const counts = unresolvedGuestEventExpirations.reduce((summary, expiration) => {
      summary.set(expiration.eventNum, (summary.get(expiration.eventNum) ?? 0) + 1);
      return summary;
    }, new Map());
    updates.push(`訪客事件到期、效果待解析：${[...counts].map(([eventNum, count]) => `${eventNum}（${count} 位）`).join('、')}`);
  }
  const guestFollowups = [...guestResolutions, ...guestEvent179Resolutions]
    .map(({ guestEventFollowup }) => guestEventFollowup)
    .filter(Boolean);
  const otherEventCounts = guestFollowups.reduce((counts, followup) => {
    if (followup.scheduled && followup.eventNum !== NATIVE_ADDAY_GUEST_FOLLOWUP_EVENT) {
      counts.set(followup.eventNum, (counts.get(followup.eventNum) ?? 0) + 1);
    }
    return counts;
  }, new Map());
  if (otherEventCounts.size > 0) {
    updates.push(`另排訪客事件 ${[...otherEventCounts].map(([eventNum, count]) => `${eventNum}（${count} 位）`).join('、')}`);
  }
  const unresolvedFollowupCount = guestFollowups.filter(({ remainingGuestEventUnknown }) => remainingGuestEventUnknown).length;
  if (unresolvedFollowupCount > 0) updates.push(`${unresolvedFollowupCount} 位訪客後續事件的敵人清單或到期效果仍未解析`);
  const soulAwakenings = result.nativeEquipmentSoulProgressions ?? [];
  if (soulAwakenings.length > 0) {
    const awakenedItems = soulAwakenings.filter(({ status }) => status === 'awakened' || status === 'awakened-partial');
    const unknownAwakenings = soulAwakenings.filter(({ status }) => status === 'unknown-rng');
    if (awakenedItems.length > 0) {
      const effectVectorsUpdated = awakenedItems.filter(({ equipmentEffectMultiplier }) => equipmentEffectMultiplier === 3).length;
      updates.push(`${awakenedItems.length} 件第五格法器達成魂值門檻並記錄原生事件 33；${effectVectorsUpdated} 件完整效果向量已乘以 3${effectVectorsUpdated < awakenedItems.length ? `，另有 ${awakenedItems.length - effectVectorsUpdated} 件效果資料不完整` : ''}`);
    }
    if (unknownAwakenings.length > 0) {
      updates.push(`${unknownAwakenings.length} 件第五格法器已達魂值門檻，但魂面隨機資料未能解析`);
    }
  }
  commit(`${displayedNativeDate ?? currentSeasonLabel(game)}已推演完成${updates.length ? `；${updates.join('；')}` : ''}。`);
  return true;
}

function toggleSeasonAdvance() {
  if (!game) return;
  if (game.pendingNativeAutoRecruitments?.length || game.pendingNativeBirths?.length || hasPendingNativeChampionship(game)
    || game.pendingNativeGuestRelationshipProposals?.length
    || game.pendingNativeRelationshipProposals?.length) {
    announce('請先處理待裁決的原生事件，再推演下一旬。', 'warning');
    return;
  }
  if (seasonAdvancePending) {
    cancelPendingSeasonAdvance();
  } else {
    seasonAdvancePending = true;
    if (!nativeMainLoopScheduler) {
      seasonAdvanceTimer = setTimeout(() => {
        seasonAdvanceTimer = null;
        processPendingSeasonAdvance();
      }, getGameSpeed(game).waitSeconds * 1000);
    }
  }
  render();
  announce(seasonAdvancePending
    ? `已排入一旬推演；將在主迴圈下次時間檢查時執行（目前間隔 ${getGameSpeed(game).waitSeconds} 秒）。`
    : '已取消待推演的一旬。', seasonAdvancePending ? 'info' : 'success');
}

function gameSpeedText() {
  const speed = getGameSpeed(game);
  return `${speed.label}・${speed.waitSeconds} 秒`;
}

function asset(name) {
  return `/public/assets/${name}`;
}

function avatarHtml(person, size = 'normal', { fami = Number.isInteger(person?.fami) ? person.fami : 1 } = {}) {
  const color = personColor(person);
  let portrait = null;
  if (Array.isArray(person?.nativeAppearance)) {
    try {
      const face = nativePersonFaceLayers(person.nativeAppearance, person.age, {
        allowMissingCloth: person.allowMissingCloth === true,
        fami,
      });
      const filterDefinitions = Object.entries(face.materialMatrices).map(([material, matrix]) => `
        <filter id="${face.materialFilterIds[material]}" color-interpolation-filters="linearRGB">
          <feColorMatrix type="matrix" values="${matrix.map((value) => String(Number(value.toPrecision(9)))).join(' ')}" />
        </filter>`).join('');
      portrait = `<span class="avatar__native-canvas" data-face-family="c${face.family}">
        <svg class="avatar__native-filters" aria-hidden="true" focusable="false"><defs>${filterDefinitions}
        </defs></svg>${face.layers.map((layer) => `
        <img class="avatar__native-layer" data-face-layer="${layer.key}" src="${asset(`face/${layer.sprite}.png`)}" alt="" style="filter:${layer.filter}" />`).join('')}
      </span>`;
    } catch {
      // Keep imported/older records visible when they contain an unsupported
      // or partially recovered native face vector.
    }
  }
  return `<div class="avatar avatar--${size} avatar--${color}" aria-hidden="true">
    ${portrait ?? `<img src="${asset(`avatar-${color}.png`)}" alt="" />`}
  </div>`;
}

function signedNativeGongde(value) {
  return value > 0 ? `+${value}` : String(value);
}

function updateNativeInitialTraitGongdePreview() {
  const output = app.querySelector('[data-native-initial-gongde-total]');
  if (output) {
    output.textContent = `建立後掌門功德：${calculateNativeInitialGongdeTotal(nativeInitialTraitSelectionOrder)}`;
  }
}

function resetNativeStartAppearance(sexCode) {
  nativeStartSexCode = sexCode === 4 ? 4 : 3;
  nativeStartAppearance = generateNativePersonAppearance(nativeStartSexCode, 0);
}

function nativeStartFacePortrait(size = 'portrait') {
  return avatarHtml({ id: 0, name: '掌門', color: 'blue', age: 15, nativeAppearance: nativeStartAppearance }, size);
}

function nativeStartFacePaletteGroup(kind, label) {
  const rows = NATIVE_PERSON_COLOR_PALETTES[kind];
  const selectedIndex = nativePersonColorIndexFromAppearance(kind, nativeStartAppearance);
  return `<section class="native-start-face__palette" data-native-start-palette="${kind}"><h3>${label}</h3><div class="native-person-palette-grid" role="group" aria-label="選擇掌門${label}">${rows.map((rgba, index) => {
    const hex = `#${rgba.slice(0, 3).map((channel) => channel.toString(16).padStart(2, '0')).join('')}`;
    return `<button type="button" class="native-person-swatch ${selectedIndex === index ? 'is-selected' : ''}" style="--swatch-color:${hex}" data-action="native-start-face-color" data-kind="${kind}" data-index="${index}" aria-label="${label}色票 ${index + 1} ${hex}" aria-pressed="${selectedIndex === index}" title="${hex}"><span></span><small>${index}</small></button>`;
  }).join('')}</div></section>`;
}

function nativeStartFaceEditorContent() {
  if (!Array.isArray(nativeStartAppearance)) return '<p>外觀向量尚未產生。</p>';
  const typeIndex = nativeStartSexCode - 3;
  const selector = ({ label, slot, table }) => {
    const maximum = NATIVE_PERSON_FACE_TABLES[table][typeIndex];
    return `<label class="native-start-face__selector">${label}<select class="select-control" data-native-start-face-selector="${slot}">${Array.from({ length: maximum + 1 }, (_, index) => `<option value="${index}" ${nativeStartAppearance[slot] === index ? 'selected' : ''}>${index + 1}</option>`).join('')}</select></label>`;
  };
  const slider = ({ label, slot, min, max }) => `<label class="native-start-face__slider">${label}<input type="range" min="${min}" max="${max}" step="1" value="${nativeStartAppearance[slot]}" data-native-start-face-slider="${slot}" aria-label="${label}"><output>${nativeStartAppearance[slot]}</output></label>`;
  return `<div class="native-start-face__layout"><div class="native-start-face__portrait">${nativeStartFacePortrait('portrait')}</div><div class="native-start-face__controls"><div class="native-start-face__selectors">${NATIVE_START_FACE_SELECTORS.map(selector).join('')}</div><div class="native-start-face__sliders">${NATIVE_START_FACE_SLIDERS.map(slider).join('')}</div></div></div><div class="native-start-face__palettes">${nativeStartFacePaletteGroup('bodycolor', '膚色')}${nativeStartFacePaletteGroup('eyecolor', '瞳色')}</div>`;
}

function refreshNativeStartFaceEditor() {
  const editor = app.querySelector('[data-native-start-face-editor]');
  if (editor) editor.innerHTML = nativeStartFaceEditorContent();
  const portrait = app.querySelector('[data-native-start-face-preview]');
  if (portrait) portrait.innerHTML = nativeStartFacePortrait('small');
}

function refreshNativeStartFacePortraits() {
  const editor = app.querySelector('[data-native-start-face-editor]');
  const editorPortrait = editor?.querySelector('.native-start-face__portrait');
  if (editorPortrait) editorPortrait.innerHTML = nativeStartFacePortrait('portrait');
  const portrait = app.querySelector('[data-native-start-face-preview]');
  if (portrait) portrait.innerHTML = nativeStartFacePortrait('small');
}

function hasNewGameSnapshotLocally() {
  try {
    const raw = globalThis.localStorage?.getItem(NATIVE_NEWGAME_SNAPSHOT_KEY);
    if (!raw) return false;
    const parsed = JSON.parse(raw);
    if (parsed?.persistenceStore === 'indexeddb') return false;
    return Boolean(migrateGameSave(parsed));
  } catch {
    return false;
  }
}

function renderStart() {
  nativeInitialTraitSelectionOrder = [];
  resetNativeStartAppearance(3);
  const saved = loadSavedGame() || archivedNewGameSnapshotAvailable || hasNewGameSnapshotLocally();
  app.innerHTML = `<main class="splash-screen">
    <div class="splash-screen__art" role="img" aria-label="原遊戲標題畫面：山水與月色"></div>
    <section class="splash-card">
      <div class="splash-card__overline"><span></span> 門派經營・修仙模擬原型</div>
      <h1>山門初立，仙途由你</h1>
      <p>培養弟子、經營五峰、累積功德，在一旬又一旬中開創自己的修仙門派。</p>
      <form id="start-form" class="start-form">
        <label for="sect-name">門派名稱</label>
        <div class="start-form__row">
          <input id="sect-name" name="sectName" maxlength="18" value="雲棲宗" autocomplete="off" />
        </div>
        <fieldset class="native-start-identity">
          <legend>請設定初始信息</legend>
          <div class="native-start-identity__portrait" data-native-start-face-preview>${nativeStartFacePortrait('small')}</div>
          <div class="native-start-identity__names">
            <label for="founder-surname">姓<input id="founder-surname" name="founderSurname" maxlength="8" value="季" autocomplete="family-name" required /></label>
            <label for="founder-given-name">名<input id="founder-given-name" name="founderGivenName" maxlength="8" value="雲岫" autocomplete="given-name" required /></label>
          </div>
          <div class="native-start-sex" role="radiogroup" aria-label="掌門性別">
            <label><input type="radio" name="founderSexCode" value="3" data-native-start-sex checked /><span>男</span></label>
            <label><input type="radio" name="founderSexCode" value="4" data-native-start-sex /><span>女</span></label>
          </div>
        </fieldset>
        <details class="native-start-face">
          <summary><span>修改相貌</span><small>臉型・膚色・眼睛・瞳色</small></summary>
          <div data-native-start-face-editor>${nativeStartFaceEditorContent()}</div>
        </details>
        <fieldset class="native-start-traits">
          <legend>掌門初始特質 <span>10 項</span></legend>
          <div class="native-start-traits__grid">${NATIVE_INITIAL_TRAIT_IDS.map((id) => {
            const nativeAdjustment = NATIVE_INITIAL_TRAIT_GONGDE_ADJUSTMENTS.find((item) => item.id === id)?.gongdeAdjustment ?? 0;
            return `<label class="native-start-trait"><input type="checkbox" name="initialTraits" value="${id}" data-native-initial-trait="${id}" /><span><b>${escapeHtml(TRAITS[id]?.name ?? `特質 ${id}`)}</b><small>${escapeHtml(TRAITS[id]?.description ?? '')}</small><small class="native-start-trait__gongde">功德 ${signedNativeGongde(nativeAdjustment)}</small></span></label>`;
          }).join('')}</div>
          <output class="native-start-traits__total" data-native-initial-gongde-total aria-live="polite"></output>
        </fieldset>
        <button class="button button--gold start-form__submit" type="submit">建立山門 <span>→</span></button>
      </form>
      <div class="splash-card__foot">
        ${saved ? '<button class="text-button" data-action="continue">繼續上次修行 <span>→</span></button>' : '<span class="local-note">進度保存在這部裝置的瀏覽器中</span>'}
        <span class="prototype-chip">復刻原型・離線可玩</span>
      </div>
    </section>
    <div class="splash-credit">原作資產僅供本機私人原型研究</div>
  </main>`;
  updateNativeInitialTraitGongdePreview();
}

function headerHtml() {
  return `<header class="app-header"><span class="app-window-controls" aria-hidden="true"></span><span class="app-window-title">建立门派</span><div class="app-header__mobile-action"><button class="button button--small button--gold" data-action="next-season" aria-pressed="${seasonAdvancePending}">${seasonAdvancePending ? '取消推演' : '推演一旬'} <span>›</span></button></div></header>`;
}

function navHtml() {
  const selectedTab = activeTab === 'market'
    ? 'library'
    : ['battle', 'chronicle', 'exploration'].includes(activeTab) ? 'overview' : activeTab;
  return `<nav class="top-nav" aria-label="宗門主分頁">${tabs.map((tab) => `<button class="top-nav__item ${selectedTab === tab.id ? 'is-active' : ''}" data-action="tab" data-tab="${tab.id}" aria-label="${tab.navLabel}" title="${tab.label}" ${selectedTab === tab.id ? 'aria-current="page"' : ''}>
    <span class="top-nav__icon" aria-hidden="true">${tab.icon}</span><span>${tab.navLabel}</span>
  </button>`).join('')}</nav>`;
}

function statusSidebar() {
  const living = game.disciples.filter((person) => person.alive && !person.leave).length;
  const nativeInts = game.nativeSaveMaps?.ints;
  const hasNativeInts = nativeInts && typeof nativeInts === 'object' && !Array.isArray(nativeInts);
  const nativeFloats = game.nativeFloats ?? game.nativeSaveMaps?.floats;
  const hasNativeFloats = nativeFloats && typeof nativeFloats === 'object' && !Array.isArray(nativeFloats);
  if (hasNativeFloats) normalizeNativeOverviewMoney(nativeFloats);
  const nativeLedgerMode = hasNativeFloats && (hasNativeInts || Object.keys(nativeFloats).length > 0);
  const nativeItems = Object.entries(game.resources.nativeItems ?? {})
    .filter(([id, amount]) => Number(id) !== 1 && amount > 0)
    .sort(([left], [right]) => Number(left) - Number(right));
  const nativeLedgerRows = nativeLedgerMode
    ? `<div class="status-resource-list status-native-ledger">${statusResourceRow(RESOURCE_META[0], true)}${hasNativeInts ? nativeOverviewIntRows(nativeInts, nativeFloats, game.nativeSaveMaps?.helps, ['neimen', 'waimen', 'xianzhiwaimen']) : ''}${statusResourceRow(RESOURCE_META.find((item) => item.id === 'protectedPeople'), true)}${hasNativeInts ? nativeOverviewIntRows(nativeInts, nativeFloats, game.nativeSaveMaps?.helps, ['peoples', 'fly', 'tianti']) : ''}${nativeItems.map(([id, amount]) => `<div class="status-resource status-resource--native status-resource--native-ledger"><span>${escapeHtml(nativeResourceLabel(id))}</span><b><span class="status-resource__amount">${formatNativeShownumf(amount)}</span>${nativeResourceTrendMarkup(id, nativeFloats)}</b></div>`).join('')}</div>`
    : `<div class="status-resource-list">${RESOURCE_META.map((item) => statusResourceRow(item)).join('')}${nativeItems.map(([id, amount]) => `<div class="status-resource status-resource--native"><span><i>◇</i>${escapeHtml(nativeResourceLabel(id))}</span><b>${fmt(amount)}<small>原生類型 ${escapeHtml(id)}</small></b></div>`).join('')}</div>`;
  return `<aside class="status-sidebar" aria-label="宗門狀態與資源">
    <section class="status-sect-card"><span class="sidebar-eyebrow">掌門道場</span><div class="status-sect-card__title"><h2>${escapeHtml(game.sectName)}</h2><button class="native-overview-help__trigger" data-action="native-help-open" aria-label="開啟宗門指南" title="指南">?</button></div><p>${escapeHtml(displayedNativeDate ?? currentSeasonLabel(game))}</p>
      <button class="time-control ${seasonAdvancePending ? 'is-pending' : ''}" data-action="next-season" aria-pressed="${seasonAdvancePending}"><span class="time-control__symbol">${seasonAdvancePending ? 'Ⅱ' : '▶'}</span><span><b>${seasonAdvancePending ? '取消推演' : '推演一旬'}</b><small>${seasonAdvancePending ? '等待原生時間檢查' : `${escapeHtml(gameSpeedText())}・單次推演`}</small></span><span class="time-control__arrow">›</span></button>
    </section>
    ${nativeLedgerMode
      ? `<section class="status-section status-section--native-ledger">${nativeLedgerRows}</section>`
      : `<section class="status-section"><div class="sidebar-section-title"><span>門派資源</span><i></i></div>${nativeLedgerRows}</section>`}
    ${!nativeLedgerMode ? `<section class="status-section status-counts"><div class="sidebar-section-title"><span>宗門概況</span><i></i></div>
      <div class="status-count"><span>在門弟子</span><b>${fmt(living)} <small>位</small></b></div>
      <div class="status-count"><span>輪迴功德</span><b>${fmt(game.resources.merit)} <small>點</small></b></div>
      ${hasNativeInts ? nativeOverviewIntRows(nativeInts, game.nativeFloats, game.nativeSaveMaps?.helps) : ''}
    </section>` : ''}
    <div class="status-sidebar__foot"><i class="online-dot"></i><span>存檔儲存在此瀏覽器</span></div>
  </aside>`;
}

function nativeOverviewSectHistoryDisplay(record) {
  const people = game.disciples;
  let display = null;
  switch (record?.eventId) {
    case 1:
      display = nativeSectCombatVictoryDisplay(record);
      break;
    case 88:
      display = nativeSectPartnerChildDisplay(record, { people });
      break;
    case 12:
      display = nativeSectBookWrittenDisplay(record, { people, books: game.techniques });
      break;
    case 14:
      display = nativeSectChampionshipCandidateDisplay(record, { people });
      break;
    case 15:
      display = nativeSectChampionshipNoMasterDisplay(record);
      break;
    case 16:
      display = nativeSectChampionshipGiftDisplay(record, { people });
      break;
    case 19:
    case 20:
      display = nativeSectDeathFlyDisplay(record, { people });
      break;
    case 29:
    case 30:
    case 31:
      display = nativeSectBreakthroughChanceDisplay(record, { people });
      break;
    case 566:
      display = nativeSectAddayGuestDisplay(record, { people });
      break;
    case 47:
    case 48:
    case 49:
      display = nativeSectRelatedDeathDisplay(record, { people });
      break;
    case 52:
      display = nativeSectAutoRecruitmentAcceptanceDisplay(record, { people });
      break;
    case 53:
      display = nativeSectAutoRecruitmentDeclineDisplay(record, { people });
      break;
    case 54:
      display = nativeSectGuestCreationConflictDisplay(record, { people });
      break;
    case 56:
      display = nativeSectGuestEvent56Display(record, { people });
      break;
    case 58:
      display = nativeSectGuestEvent58Display(record, { people });
      break;
    case 59:
      display = nativeSectGuestEvent59Display(record, { people });
      break;
    case 60:
      display = nativeSectGuestEvent60Display(record, { people });
      break;
    case 61:
    case 62:
      display = nativeSectGuestEvent61Or62Display(record, { people });
      break;
    case 63:
    case 64:
      display = nativeSectGuestDepartureDisplay(record, { people });
      break;
    case 65:
      display = nativeSectGuestEvent65Display(record, { people });
      break;
    case 67:
      display = nativeSectEvent67MissingPersonDisplay(record, { people });
      break;
    case 69:
      display = nativeSectEvent69ReturnDisplay(record, { people });
      break;
    case 70:
      display = nativeSectLostDiscipleReturnDisplay(record, { people });
      break;
    case 74:
      display = nativeSectJobVacancyDisplay(record);
      break;
    case 83:
      display = nativeSectEvent83Display(record, { people });
      break;
    case 93:
      display = nativeSectLifespanPillDisplay(record, { people });
      break;
    case 97:
      display = nativeSectBreakthroughSurvivalDisplay(record, { people });
      break;
    case 105:
    case 106:
      display = nativeSectExileOutcomeDisplay(record, { people });
      break;
    case 110:
    case 111:
      display = nativeSectEvent110111Display(record, { people });
      break;
    case 112:
      display = nativeSectPetTransformationDisplay(record, { people });
      break;
    case 115:
      display = nativeSectEvent115Display(record, { people });
      break;
    case 117:
    case 138:
      display = nativeSectEvent117138Display(record, { people });
      break;
    case 142:
    case 143:
    case 144:
      display = nativeSectReplacementSpouseDisplay(record, { people });
      break;
    case 145:
    case 146:
      display = nativeSectMarriageOutcomeDisplay(record, { people });
      break;
    case 148:
      display = nativeSectDaoPactBetrayalDisplay(record, { people });
      break;
    case 178:
      if (Number.isSafeInteger(record.nativeYear)) {
        display = {
          eventId: 178,
          segments: [`第${record.nativeYear}年 `, '宗門繼續開始了運轉'],
        };
      }
      break;
    default:
      return null;
  }
  if (!display) return null;

  let segments = Array.isArray(display.segments) ? display.segments : null;
  if (record.eventId === 1 && typeof display.nativeText === 'string') {
    segments = [display.nativeText];
  } else if (record.eventId === 12) {
    segments = [
      display.yearSegment ?? '',
      display.authorSegment ?? '',
      display.actionSegment ?? '',
      display.bookSegment ?? '',
    ];
  } else if (!segments && Array.isArray(display.nativeOutputSegments)) {
    segments = display.nativeOutputSegments;
  } else if (!segments && typeof display.text === 'string') {
    segments = [display.text];
  }
  if (!segments?.some((segment) => typeof segment === 'string' && segment.length > 0)) return null;
  return { ...display, segments };
}

function nativeOverviewSectHistoryEntries() {
  // root.show10history renders at most ten source rows; native overview order
  // is newest first, so cap before skipping any unsupported local formatter.
  return (Array.isArray(game?.nativeHistoryEvents) ? game.nativeHistoryEvents : [])
    .slice()
    .reverse()
    .slice(0, 10)
    .map((record) => ({ record, display: nativeOverviewSectHistoryDisplay(record) }))
    .filter(({ display }) => display);
}

function eventSidebar() {
  const nativeEntries = nativeOverviewSectHistoryEntries();
  if (nativeEntries.length > 0) {
    const rows = nativeEntries.map(({ record, display }) => (
      '<article class="event-entry event-entry--native" data-native-sect-history="' +
      escapeHtml(record.eventId) +
      '"><p class="event-entry__text">' +
      renderNativeHistorySegments(display) +
      '</p></article>'
    )).join('');
    return '<aside class="event-sidebar event-sidebar--native" aria-label="近期宗門記事">' +
      '<div class="event-feed">' + rows + '</div>' +
      '<div class="event-sidebar__foot"><button class="text-button" data-action="tab" data-tab="chronicle" aria-label="查看完整宗門記事">全部 <span>→</span></button></div>' +
      '</aside>';
  }
  return `<aside class="event-sidebar" aria-label="近期宗門記事"><div class="event-sidebar__heading"><div><span class="sidebar-eyebrow">門派記事</span><h2>近況</h2></div><button class="text-button" data-action="tab" data-tab="chronicle" aria-label="查看完整宗門記事">全部 <span>→</span></button></div>
    <div class="event-feed">${game.log.slice(0, 12).map((entry) => `<article class="event-entry event-entry--${escapeHtml(entry.kind)}"><span class="event-entry__mark" aria-hidden="true">${entry.kind === 'success' ? '✦' : entry.kind === 'danger' || entry.kind === 'fail' ? '!' : '·'}</span><div><time>${escapeHtml(entry.season)}</time><b>${escapeHtml(entry.title)}</b><p>${escapeHtml(entry.body)}</p></div></article>`).join('')}</div>
    <div class="event-sidebar__foot">宗門記事卡於本次遊戲暫存；弟子個人記事隨本機存檔保存</div>
  </aside>`;
}

function nativeOverviewHelpModal() {
  if (nativeOverviewTooltipKey) {
    const tooltip = getNativeOverviewTooltip(game, nativeOverviewTooltipKey);
    if (!tooltip) return '';
    const body = escapeHtml(tooltip.text).replace(/\r\n?|\n/g, '<br>');
    return `<div class="native-overview-help" data-native-help-key="${escapeHtml(tooltip.key)}"><button class="native-overview-help__backdrop" data-action="native-help-close" aria-label="關閉說明"></button><section class="native-overview-help__panel" role="dialog" aria-modal="true" aria-labelledby="native-overview-tooltip-title"><header class="native-overview-help__heading"><div><span class="sidebar-eyebrow">原生說明</span><h2 id="native-overview-tooltip-title">${escapeHtml(tooltip.title)}</h2></div><button class="native-overview-help__close" data-action="native-help-close" aria-label="關閉說明" title="關閉">×</button></header><div class="native-overview-help__body"><p>${body}</p></div></section></div>`;
  }
  const paragraphs = NATIVE_HELP_CONTENT.map((line, index) => {
    if (index !== 0) return `<p>${escapeHtml(line)}</p>`;
    const [before, after] = line.split('黃色');
    return `<p>${escapeHtml(before)}<span class="native-overview-help__highlight">黃色</span>${escapeHtml(after)}</p>`;
  }).join('');
  return `<div class="native-overview-help" data-native-help-key="helpcontent"><button class="native-overview-help__backdrop" data-action="native-help-close" aria-label="關閉宗門指南"></button><section class="native-overview-help__panel" role="dialog" aria-modal="true" aria-labelledby="native-overview-help-title"><header class="native-overview-help__heading"><div><span class="sidebar-eyebrow">原生說明・${NATIVE_HELP_CONTENT.length} 則</span><h2 id="native-overview-help-title">指南</h2></div><button class="native-overview-help__close" data-action="native-help-close" aria-label="關閉宗門指南" title="關閉">×</button></header><div class="native-overview-help__body">${paragraphs}</div></section></div>`;
}

const NATIVE_MASTER_DEATH_TEXT = Object.freeze({
  revival: [
    '是否使用九轉還魂丹復活掌門？選否則需在宗門中選擇新的掌門',
    '是否使用仙靈延壽丹復活掌門？選否則需在宗門中選擇新的掌門',
  ],
  gameOver: [
    '宗門中一個人都沒有了，是否使用九轉還魂丹復活掌門？選否則進入新的輪迴',
    '宗門中一個人都沒有了，是否使用仙靈延壽丹復活掌門？選否進入新的輪迴',
  ],
  itemConfirm: [
    '確定要消耗1枚九轉還魂丹復活此人嗎？\n持有九轉還魂丹',
    '確定要消耗1枚仙靈延壽丹增加此人的100年壽元嗎？\n持有仙靈延壽丹',
  ],
  noStock: [
    '當前未持有九轉還魂丹，要前往商店購買嗎？',
    '當前未持有仙靈延壽丹，要前往商店購買嗎？',
  ],
});

function nativeMasterDeathContext() {
  const master = getDisciple(game, game?.sectMasterId);
  if (!master || (master.alive !== false && master.guest !== true && master.leave !== true)) return null;
  const age = getNativeKnownAge(master);
  const maximumAge = nativeMaximumAgeForDisciple(master);
  const specialDeathState = master.fly === true || master.leave === true || master.guest === true;
  const pillIndex = specialDeathState
    ? 0
    : age === null || maximumAge === null
      ? null
      : age >= maximumAge ? 1 : 0;
  const candidates = game.disciples.filter((person) => {
    const candidateAge = getNativeKnownAge(person);
    return person.alive && !person.leave && !person.fly && !person.guest && !person.isPet
      && candidateAge !== null && candidateAge >= 15;
  }).slice(0, 30);
  const ints = game.nativeSaveMaps?.ints;
  const neimenKnown = ints !== null && typeof ints === 'object' && !Array.isArray(ints)
    && Number.isSafeInteger(ints.neimen);
  const hasReplacementCount = neimenKnown ? ints.neimen > 0 : candidates.length > 0;
  return {
    master,
    age,
    maximumAge,
    pillIndex,
    candidates,
    hasReplacementCount,
    neimenKnown,
    specialDeathState,
  };
}

function queueNativeMasterDeathCheckFromCurrentSave() {
  queueNativeMasterDeathPrompt(game, { dedupe: true });
}

function nativeMasterDeathModal() {
  let context = nativeMasterDeathContext();
  if (!context) {
    if (game?.pendingNativeMasterDeaths?.[0]?.eventId === 'job1dead') {
      game.pendingNativeMasterDeaths.shift();
    }
    nativeMasterDeathFlow = null;
    nativeMasterReplacementSelectedId = null;
    return '';
  }
  if (nativeMasterDeathFlow?.masterId !== context.master.id) nativeMasterDeathFlow = null;
  if (nativeMasterDeathFlow?.kind === 'closed'
    && nativeRelationshipChoiceEvent()?.action === 'native-master-death') nativeMasterDeathFlow = null;
  if (!nativeMasterDeathFlow) {
    const event = game?.pendingNativeMasterDeaths?.[0];
    if (event?.eventId !== 'job1dead'
      || nativeRelationshipChoiceEvent()?.action !== 'native-master-death') return '';
    game.pendingNativeMasterDeaths.shift();
    const initialKind = context.specialDeathState
      ? (context.hasReplacementCount ? 'replacement' : 'gameover')
      : (context.hasReplacementCount ? 'prompt' : 'gameover');
    if (initialKind === 'replacement') {
      prepareNativeSectMasterReplacementCandidates(game);
      context = nativeMasterDeathContext();
    }
    nativeMasterDeathFlow = {
      masterId: context.master.id,
      kind: initialKind,
      nativePromptOrder: event.nativePromptOrder,
    };
  }

  const { master, pillIndex, candidates } = context;
  const panel = (prompt, note, actions, label = '掌門隕落') => `<div class="native-choice-modal native-master-death-modal" data-native-master-death="${escapeHtml(nativeMasterDeathFlow.kind)}"><div class="native-choice-backdrop" aria-hidden="true"></div><section class="native-choice-panel native-master-death-panel" role="dialog" aria-modal="true" aria-label="${escapeHtml(label)}"><p class="native-choice-prompt native-master-death-prompt">${escapeHtml(prompt)}</p>${note ? `<small class="native-master-death-note">${escapeHtml(note)}</small>` : ''}<footer class="native-master-death-actions">${actions}</footer></section></div>`;

  if (nativeMasterDeathFlow.kind === 'closed') return '';
  if (pillIndex === null) {
    return panel(
      '掌門的原生特質資料不完整，無法判定壽元復活分支。',
      '目前可安排門人接任，或稍後處理；修復存檔特質資料後再判定復活方式。',
      '<button class="native-choice-button" data-action="native-master-replace">安排接任</button><button class="native-choice-button" data-action="native-master-death-close">稍後處理</button>',
    );
  }
  if (nativeMasterDeathFlow.kind === 'prompt') {
    return panel(NATIVE_MASTER_DEATH_TEXT.revival[pillIndex], '', '<button class="native-choice-button" data-action="native-master-revive">是</button><button class="native-choice-button" data-action="native-master-replace">否</button>');
  }
  if (nativeMasterDeathFlow.kind === 'gameover') {
    return panel(NATIVE_MASTER_DEATH_TEXT.gameOver[pillIndex], '', '<button class="native-choice-button" data-action="native-master-revive">是</button><button class="native-choice-button" data-action="native-master-newgame">否</button>', '宗門輪迴');
  }
  if (nativeMasterDeathFlow.kind === 'replacement') {
    if (!candidates.some((person) => String(person.id) === String(nativeMasterReplacementSelectedId))) {
      nativeMasterReplacementSelectedId = candidates[0] ? String(candidates[0].id) : null;
    }
    const options = candidates.map((person) => `<option value="${person.id}" ${String(person.id) === String(nativeMasterReplacementSelectedId) ? 'selected' : ''}>${escapeHtml(person.name)}・${escapeHtml(getNativeJobRole(person.nativeJob)?.title ?? '職務未解析')}</option>`).join('');
    return panel(`選擇新的掌門${master.name ? `，接替${master.name}` : ''}`, '', `${candidates.length ? `<label class="native-master-death-select"><span>新任掌門</span><select class="select-control" data-native-master-replacement-person aria-label="選擇新的掌門">${options}</select></label><button class="button button--gold" data-action="native-master-replacement-confirm">確認接任</button>` : '<span class="native-master-death-note">目前沒有符合條件的在籍弟子。</span>'}<button class="button button--quiet" data-action="native-master-death-close">稍後處理</button>`, '選擇新任掌門');
  }
  if (nativeMasterDeathFlow.kind === 'item-confirm') {
    return panel(NATIVE_MASTER_DEATH_TEXT.itemConfirm[nativeMasterDeathFlow.pillIndex], '', '<button class="native-choice-button" data-action="native-master-item-confirm">是</button><button class="native-choice-button" data-action="native-master-death-close">否</button>', '確認使用復活丹藥');
  }
  if (nativeMasterDeathFlow.kind === 'no-stock') {
    return panel(NATIVE_MASTER_DEATH_TEXT.noStock[nativeMasterDeathFlow.pillIndex], '', '<button class="native-choice-button" data-action="native-master-no-stock-shop">是</button><button class="native-choice-button" data-action="native-master-death-close">否</button>', '丹藥庫存不足');
  }
  if (nativeMasterDeathFlow.kind === 'shop-unavailable') {
    return panel(NATIVE_STORE_UNAVAILABLE_MESSAGE, '原生測試版商店不開放；未發出購買請求。', '<button class="native-choice-button" data-action="native-master-death-close">知道了</button>', '商店');
  }
  if (nativeMasterDeathFlow.kind === 'backend-unresolved') {
    return panel('九轉還魂丹的確認已送到原生 useitemv.php callback。', '遠端回應與成功復活效果未驗證；原型沒有連接原遊戲服務，因此不消耗丹藥、不改變掌門生命狀態。', '<button class="button button--quiet" data-action="native-master-death-close">返回門派</button>', '復活結果未解析');
  }
  if (nativeMasterDeathFlow.kind === 'newgame-confirm') {
    return panel('原生 newgame callback 會進入新的輪迴。', '上一輪會先封存；建立新門派前，原有瀏覽器存檔仍可繼續讀取。', '<button class="button button--gold" data-action="native-master-newgame-start">前往建立新門派</button><button class="button button--quiet" data-action="native-master-death-close">返回</button>', '建立新的輪迴');
  }
  return '';
}

function clearNativeLongevityPillPrompt() {
  if (nativeLongevityPillTimer !== null) clearInterval(nativeLongevityPillTimer);
  nativeLongevityPillTimer = null;
  nativeLongevityPillFlow = null;
}

function nativeLongevityPillPromptModal() {
  const flow = nativeLongevityPillFlow;
  if (!flow || !game) return '';
  if (!isNativeDrugInventoryKnown(game)) return '';
  const person = getDisciple(game, flow.personId);
  if (!person?.alive || person.leave) {
    clearNativeLongevityPillPrompt();
    return '';
  }

  const count = getNativeDrugCount(game, NATIVE_LONGEVITY_PILL_INDEX);
  const noStock = flow.kind === 'no-stock';
  const prompt = noStock
    ? NATIVE_NO_LONGEVITY_PILL_PROMPT
    : `確定要消耗1枚仙靈延壽丹增加此人的100年壽元嗎？\n持有仙靈延壽丹 ${count} 枚`;
  const countdown = getNativeAutoSelectMode(game) === NATIVE_AUTOSELECT_MODE.countdown
    ? ` <span class="native-choice-countdown">(${flow.remaining}s)</span>`
    : '';
  return `<div class="native-choice-modal native-longevity-pill-modal" data-native-lifespan-pill="${noStock ? 'no-stock' : 'item-confirm'}"><div class="native-choice-backdrop" aria-hidden="true"></div><section class="native-choice-panel native-longevity-pill-panel" role="dialog" aria-modal="true" aria-label="${noStock ? '延壽丹庫存不足' : '使用仙靈延壽丹'}"><p class="native-choice-prompt native-longevity-pill-prompt">${escapeHtml(prompt)}</p><footer class="native-choice-actions"><button class="native-choice-button" type="button" data-action="native-longevity-pill-choice" data-outcome="accept">是</button><button class="native-choice-button" type="button" data-action="native-longevity-pill-choice" data-outcome="decline">否${countdown}</button></footer></section></div>`;
}

function nativeStoreNoticeModal() {
  if (!nativeStoreNoticeOpen || !game) return '';
  return `<div class="native-choice-modal native-store-notice-modal" data-native-store-notice="lifespan-pill"><div class="native-choice-backdrop" aria-hidden="true"></div><section class="native-choice-panel" role="dialog" aria-modal="true" aria-label="商店"><span class="sidebar-eyebrow">原生商店回呼</span><p class="native-choice-prompt">${escapeHtml(NATIVE_STORE_UNAVAILABLE_MESSAGE)}</p><small>原版 no-stock 回呼會進入 showbuyfish／IAP 商品介面。本機未接入 IAP 服務，因此不會建立購買請求或變更庫存。</small><footer class="native-choice-actions"><button class="native-choice-button" type="button" data-action="native-store-notice-close">返回</button></footer></section></div>`;
}

function nativeExileConfirmationModal() {
  const person = nativeExileConfirmation ? getDisciple(game, nativeExileConfirmation.personId) : null;
  if (!person?.alive || person.leave) return '';
  return `<div class="native-choice-modal native-exile-confirm-modal" data-native-exile-confirmation>
    <div class="native-choice-backdrop" aria-hidden="true"></div>
    <section class="native-choice-panel" role="dialog" aria-modal="true" aria-labelledby="native-exile-confirm-prompt">
      <p class="native-choice-prompt" id="native-exile-confirm-prompt">${NATIVE_EXILE_CONFIRMATION_PROMPT}</p>
      <footer class="native-choice-actions">
        <button class="native-choice-button" type="button" data-action="native-exile-confirm">是</button>
        <button class="native-choice-button" type="button" data-action="native-exile-cancel">否</button>
      </footer>
    </section>
  </div>`;
}

function syncNativeLongevityPillPromptTimer() {
  const flow = nativeLongevityPillFlow;
  if (!flow || !game || getNativeAutoSelectMode(game) !== NATIVE_AUTOSELECT_MODE.countdown) {
    if (nativeLongevityPillTimer !== null) clearInterval(nativeLongevityPillTimer);
    nativeLongevityPillTimer = null;
    if (flow && game && getNativeAutoSelectMode(game) === NATIVE_AUTOSELECT_MODE.immediate) {
      nativeLongevityPillFlow = null;
    }
    return;
  }
  if (nativeLongevityPillTimer !== null) return;
  nativeLongevityPillTimer = setInterval(() => {
    if (nativeImportBusy) return;
    if (!nativeLongevityPillFlow) {
      if (nativeLongevityPillTimer !== null) clearInterval(nativeLongevityPillTimer);
      nativeLongevityPillTimer = null;
      return;
    }
    nativeLongevityPillFlow.remaining -= 1;
    if (nativeLongevityPillFlow.remaining <= 0) {
      clearNativeLongevityPillPrompt();
    }
    render();
  }, 1000);
}

function resolveNativeLongevityPillPrompt(outcome) {
  const flow = nativeLongevityPillFlow;
  if (!flow) return;
  clearNativeLongevityPillPrompt();
  if (outcome !== 'accept') {
    render();
    return;
  }
  if (flow.kind === 'no-stock') {
    nativeStoreNoticeOpen = true;
    cancelPendingSeasonAdvance();
    render();
    return;
  }
  const result = useLongevityPill(game, flow.personId);
  finishAction(result);
}

function nativeChampionshipModal() {
  if (!nativeChampionshipDialogOpen) return '';
  const candidates = getNativeChampionshipPrizeCandidates(game);
  if (!candidates.some((item) => item.id === nativeChampionshipPrizeId)) nativeChampionshipPrizeId = null;
  const prizeRows = candidates.map((item) => {
    const selected = item.id === nativeChampionshipPrizeId;
    const level = Number.isInteger(item.forgeLevel) ? item.forgeLevel : item.level;
    const details = [item.tier, item.kind, item.subtype].filter(Boolean).map(escapeHtml).join('・');
    return `<button class="native-championship-prize ${selected ? 'is-selected' : ''}" type="button" data-action="championship-prize-select" data-equipment="${item.id}" aria-pressed="${selected}"><span class="native-championship-prize__icon">${item.kind === '武器' ? '⚔' : '◇'}</span><span><b>${escapeHtml(item.name)}</b><small>${details}${Number.isInteger(level) ? `・階序 ${level}` : ''}${item.mar ? '・破損' : ''}</small></span><span class="native-championship-prize__check" aria-hidden="true">${selected ? '✓' : ''}</span></button>`;
  }).join('');
  const selectedPrize = candidates.find((item) => item.id === nativeChampionshipPrizeId);
  const selectedText = selectedPrize ? `目前選擇：${escapeHtml(selectedPrize.name)}。` : '請從宗門庫房選擇一件法器。';
  const emptyText = candidates.length ? '' : '<p class="native-championship-prize-empty">沒有持有人為 -1 且未損壞的庫房法器；目前不會虛構獎品。</p>';
  return `<div class="native-choice-modal native-championship-modal"><button class="native-choice-backdrop" data-action="championship-cancel" aria-label="取消選擇大比獎品"></button><section class="native-choice-panel native-championship-panel" role="dialog" aria-modal="true" aria-labelledby="native-championship-title"><div><span class="sidebar-eyebrow">原生 root.showchampion・setequipbts(type=3)</span><h2 id="native-championship-title">選擇大比獎品</h2><p>原生 help_champion 說明大比需以法器作為獎品，法器等級會影響甄選弟子的素質。原生清單涵蓋五類法器，僅列持有人為 -1 且未損壞的庫房法器。</p><div class="native-championship-prize-list" role="group" aria-label="宗門大比獎品">${prizeRows || emptyText}</div><small>${selectedText} 原生候選排序、入場後的法器移轉時機、對手、賽程與勝負尚未完整還原；選擇本身不會消耗法器。</small></div><footer class="native-championship-actions"><button class="button button--quiet" data-action="championship-cancel">取消</button><button class="button button--gold" data-action="championship-accept" ${selectedPrize ? '' : 'disabled'}>舉辦</button></footer></section></div>`;
}

function nativeChampionshipGateExplanation(gate) {
  if (!gate) return '大比狀態尚未載入。';
  if (gate.blockedBy === 'waimen') return `外門名額 ${gate.waimen} / ${gate.requiredWaimen}，大比入口暫未開放。`;
  if (gate.blockedBy === 'cooldown') return `大比冷卻倒數 ${gate.countdownText}。`;
  if (gate.blockedBy === 'free-equipment') return '目前可用法器計數不足，大比入口暫未開放。';
  if (gate.blockedBy === 'inner-capacity') return `內門名額已滿（${gate.neimen}/${gate.allneimen}），大比入口暫未開放。`;
  return '原生入口條件符合；宗門大比可以開始選擇獎品。';
}

function nativeChampionshipHomePanel() {
  const gate = getNativeChallengeGateStatus(game);
  const entry = gate?.entryVisible && !nativeChampionshipEntered
    ? `<section class="panel native-championship-entry-panel" aria-label="宗門大比"><h2>宗門大比 <span aria-hidden="true">?</span></h2><button class="button button--gold" data-action="championship-open" ${gate.buttonInteractable ? '' : 'disabled'}>選擇大比獎品</button>${gate.buttonInteractable ? '' : `<small>${escapeHtml(nativeChampionshipGateExplanation(gate))}</small>`}</section>`
    : '';
  // Native dischampion reaches scene cleanup and set_onloop(true); terminal
  // audit records remain saved but no longer occupy the live home screen.
  const activeEvent = game.pendingNativeChampionships?.find((event) =>
    event.stage !== 'dischampion-unmodeled' && event.stage !== 'resolved-partial');
  const followup = activeEvent
    ? nativeChampionshipCandidatePanel(activeEvent)
    : nativeChampionshipEntered
      ? `<article class="target-detail native-championship-entered" role="status"><span class="eyebrow">大比入場</span><p>大比入場冷卻已重設為 ${NATIVE_CHAMPIONTIME_RESET_VALUE}s。</p></article>`
      : '';
  return `${entry}${followup}${nativeChampionshipModal()}`;
}

function nativeChampionshipCandidatePanel(event = game?.pendingNativeChampionships?.at(-1)) {
  if (!event) return '';
  const candidate = getDisciple(game, event.candidateId);
  if (!candidate) return '';
  const eligibility = getNativeChampionshipMasterEligibility(game, candidate);
  const decisionRecorded = event.stage === 'dischampion-unmodeled' || event.stage === 'resolved-partial';
  const selectedMaster = eligibility.candidates.find(({ id }) => id === event.masterId);
  const rows = eligibility.candidates.map((master) => `<button class="native-championship-master ${master.id === event.masterId ? 'is-selected' : ''}" data-action="championship-master-select" data-candidate="${candidate.id}" data-master="${master.id}" aria-pressed="${master.id === event.masterId}" ${decisionRecorded ? 'disabled' : ''}><span><b>${escapeHtml(master.name ?? `弟子 ${master.id}`)}</b><small>內門等級 ${master.nativeLevelL}・現有徒弟 ${master.liveApprenticeCount} / ${master.apprenticeLimit}</small></span><span aria-hidden="true">${master.id === event.masterId ? '✓' : '›'}</span></button>`).join('');
  const unresolved = eligibility.unresolvedMasterIds.length
    ? `另有 ${eligibility.unresolvedMasterIds.length} 位人物因年齡、原生等級或師徒名冊資料不足而未列入。`
    : '';
  const rowLimitNote = eligibility.pickerRowLimitReached
    ? `原生師父名冊已達 ${eligibility.pickerRowLimit} 列上限；字典排序仍未確認。`
    : '';
  const empty = eligibility.candidates.length
    ? '' : '<p class="native-championship-prize-empty">目前沒有可確認符合條件的師父；完整原生 setjobbts 名冊列舉尚未還原。</p>';
  const selectionStatus = decisionRecorded && event.decision === 'no-master'
    ? '已確認不指定師尊。'
    : selectedMaster
      ? `已選擇 ${escapeHtml(selectedMaster.name ?? `弟子 ${selectedMaster.id}`)}。`
      : '請選擇一位有空缺的在籍師父。';
  const cdayStatus = event.cdayRefresh?.status === 'partial-cache-refresh'
    ? '新弟子的攻擊上限、突破率、修煉速率、死亡風險與工作分配已更新；部分特質資料仍未知，武力值採估算。'
    : '新弟子資料尚未更新。';
  const decisionStatus = decisionRecorded
    ? event.decision === 'no-master'
      ? `${event.prizeSettlementStatus === 'prize-owner-set-to-minus-two'
        ? '大比獎品已移出庫房。'
        : '大比獎品的持有人尚未確認。'} ${event.historySettlementStatus === 'event15-applied'
        ? '已記錄「大比未能選出足夠傑出弟子」記事；重載後本機記事暫存會清空。'
        : '未選師父分支的部分宗門記事尚未確認。'} 候選人已保留為在籍、無職務、非事件中；其他記事與賽程結果尚未完成，本機宗門進程已恢復。`
      : `${event.itemToHomeStatus === 'applied'
        ? '已更新新弟子的裝備歸屬。'
        : event.itemToHomeStatus
          ? '裝備資料不足，未更新新弟子的裝備。'
          : '此存檔沒有記錄裝備更新。'} ${event.historySettlementStatus === 'applied'
        ? '已記錄大比入門與師徒贈禮記事。'
        : '部分大比記事尚未確認。'} ${event.prizeSettlementStatus === 'prize-awarded-and-equipped'
        ? '大比獎品已交給新弟子並裝備。'
        : '大比獎品的裝備位置或持有人尚未確認。'} ${cdayStatus} 其他名冊、關係、記事與賽程效果尚未完成；本機宗門進程已恢復。`
    : `甄選需要可收徒的師父與年滿 15 歲的候選人。${unresolved}${rowLimitNote}選擇師父後會更新雙方關係；按「完成甄選」套用已還原的結算。`;
  const finishButton = decisionRecorded
    ? '<button class="button button--quiet" type="button" disabled>甄選已完成・部分效果仍待確認</button>'
    : `<button class="button button--gold" type="button" data-action="championship-finish" data-candidate="${candidate.id}">完成甄選</button>`;
  return `<article class="target-detail native-championship-entered" role="status"><span class="eyebrow">大比候選人</span><div class="native-championship-candidate"><span>${avatarHtml(candidate, 'small')}</span><div><h3>${escapeHtml(candidate.name)}</h3><p>${escapeHtml(realmName(candidate))}・${escapeHtml(layerName(candidate))}・${candidate.age} 歲・${escapeHtml(candidate.linggen ?? '靈根未解析')}</p><small>獎品法器已準備；新弟子的部分人物資料與效果仍待確認。</small></div></div><h3>${decisionRecorded ? '甄選決定' : '選擇師父'}</h3><p>${selectionStatus}</p><div class="native-championship-master-list" role="group" aria-label="大比候選師父">${rows || empty}</div><small>${decisionStatus}</small><div class="native-championship-actions">${finishButton}</div></article>`;
}

function nativeChampionshipNoMasterAskModal() {
  if (nativeChampionshipNoMasterAskCandidateId === null) return '';
  const event = game?.pendingNativeChampionships?.find(({ candidateId }) => candidateId === nativeChampionshipNoMasterAskCandidateId);
  if (!event || event.stage === 'dischampion-unmodeled' || event.stage === 'resolved-partial' || event.masterId !== -1) return '';
  return `<div class="native-choice-modal native-championship-ask-modal"><button class="native-choice-backdrop" type="button" data-action="championship-no-master-cancel" aria-label="取消回歸外門確認"></button><section class="native-choice-panel native-championship-ask-panel" role="dialog" aria-modal="true" aria-labelledby="native-championship-ask-title"><span class="sidebar-eyebrow">原生 root.showask・asknomaster</span><h2 id="native-championship-ask-title" class="native-choice-prompt">確定不選擇師尊，讓該名弟子回歸外門嗎？</h2><small>取消會關閉此確認並保留候選甄選；確定會進入原生 dischampion。本機會套用已確認的大比獎品移轉；候選狀態、其他法器與記事結算仍未完整還原。</small><footer class="native-championship-actions"><button class="button button--quiet" type="button" data-action="championship-no-master-cancel">取消</button><button class="button button--gold" type="button" data-action="championship-no-master-confirm" data-candidate="${event.candidateId}">確定</button></footer></section></div>`;
}

function nativeAutoRecruitmentModal() {
  const event = game?.pendingNativeAutoRecruitments?.[0];
  if (!event || (event.eventId !== 51 && event.eventId !== 164)
    || !isCurrentNativeRelationshipChoice('resolve-native-auto-recruitment', event)) return '';
  const person = getDisciple(game, event.newPersonId);
  const caller = getDisciple(game, event.callerId);
  if (event.eventId === 51) {
    const prompt = nativeEvent51PromptDisplay(event, { people: game.disciples });
    if (!person || !caller || !prompt) return '';
    return nativeRelationshipChoiceModal(
      prompt.choiceSegments,
      'native-event51-copy',
      'resolve-native-auto-recruitment',
      event,
      '拜師請求',
    );
  }
  const target = getDisciple(game, event.targetPersonId);
  if (!person || !caller || !target) return '';
  const promptText = `帶回了一名叫做${person.name}的年輕人，其全家都為魔修${target.name}所殺，他欲拜入宗門，學習功法，報仇雪恨，是否同意？`;
  return nativeRelationshipChoiceModal(promptText, 'native-auto-recruitment-copy', 'resolve-native-auto-recruitment', event, '拜師請求');
}

function nativeBirthChoiceModal() {
  const event = game?.pendingNativeBirths?.[0];
  if (!event || event.eventId !== 71
    || !isCurrentNativeRelationshipChoice('resolve-native-birth-choice', event)) return '';
  const source = getDisciple(game, event.sourceId);
  const child = getDisciple(game, event.childId);
  if (!source || !child) return '';
  const prompt = nativeEvent71PromptDisplay(event, { people: game.disciples });
  if (!prompt) return '';
  return nativeRelationshipChoiceModal(
    prompt.choiceSegments,
    'native-event71-copy',
    'resolve-native-birth-choice',
    event,
    '失散子嗣請求',
  );
}

function nativeGuestRelationshipProposalModal() {
  const event = game?.pendingNativeGuestRelationshipProposals?.[0];
  if (!event || event.eventId !== 34
    || !isCurrentNativeRelationshipChoice('resolve-native-guest-relationship', event)) return '';
  const prompt = nativeGuestEvent34PromptDisplay(event, { people: game.disciples });
  if (!prompt) return '';
  return nativeRelationshipChoiceModal(prompt.choiceSegments, 'native-relationship-copy', 'resolve-native-guest-relationship', event);
}

function nativeRelationshipProposalModal() {
  const event = game?.pendingNativeRelationshipProposals?.[0];
  if (!event || ![78, 81, 113, 145].includes(event.eventId)
    || !isCurrentNativeRelationshipChoice('resolve-native-relationship', event)) return '';
  const source = getDisciple(game, event.sourceId);
  const candidate = getDisciple(game, event.candidateId);
  if (!source || !candidate) return '';
  if (event.eventId === 81 || event.eventId === 113) {
    const prompt = event.eventId === 81
      ? nativeEvent81PromptDisplay(event, { people: game.disciples })
      : nativeEvent113PromptDisplay(event, { people: game.disciples });
    if (!prompt) return '';
    return nativeRelationshipChoiceModal(
      prompt.choiceSegments,
      `native-relationship-${event.eventId}-copy`,
      'resolve-native-relationship',
      event,
    );
  }
  if (event.eventId === 145) {
    const prompt = [
      { text: nativePersonName(source), emphasis: true },
      { text: '被' },
      { text: nativePersonName(candidate), emphasis: true },
      { text: '的溫柔所打動，心中升起了與之一生一世的想法。是否同意他們結為道侶？' },
    ];
    return nativeRelationshipChoiceModal(prompt, 'native-relationship-145-copy', 'resolve-native-relationship', event);
  }
  const familyName = event.familyCode === -1 ? '' : NATIVE_FAMILY_NAMES[event.familyCode] ?? '';
  const prompt = [
    { text: nativePersonName(source), emphasis: true },
    { text: '和' },
    ...(familyName ? [{ text: familyName }] : []),
    { text: nativePersonName(candidate), emphasis: true },
    { text: '日久生情，意欲結為道侶，是否同意？' },
  ];
  return nativeRelationshipChoiceModal(prompt, 'native-relationship-78-copy', 'resolve-native-relationship', event);
}

function nativeRelationshipChoiceKey(action, event) {
  return `${action}:${event?.eventId}:${event?.sourceId ?? event?.callerId}:${event?.candidateId ?? event?.newPersonId ?? event?.childId}`;
}

function nativeChoicePausedBanner() {
  if (!nativeChoicePausedForInfoKey) return '';
  const pending = nativeRelationshipChoiceEvent();
  if (!pending || nativeRelationshipChoiceKey(pending.action, pending.event) !== nativeChoicePausedForInfoKey) {
    nativeChoicePausedForInfoKey = null;
    return '';
  }
  const remaining = nativeRelationshipChoiceRemaining.get(nativeChoicePausedForInfoKey);
  const countdown = Number.isSafeInteger(remaining) ? `倒數 ${fmt(remaining)} 秒・` : '';
  return `<div class="native-choice-review-banner" role="status"><span>事件選擇仍待處理・${countdown}目前正在查看人物資料。</span><button type="button" class="button button--quiet button--small" data-action="native-choice-resume-prompt">返回事件選擇</button></div>`;
}

function nativeRelationshipChoiceEvent() {
  const relationship = game?.pendingNativeRelationshipProposals?.[0];
  const guest = game?.pendingNativeGuestRelationshipProposals?.[0];
  const birth = game?.pendingNativeBirths?.[0];
  const recruitment = game?.pendingNativeAutoRecruitments?.[0];
  const pendingMasterDeath = game?.pendingNativeMasterDeaths?.[0];
  const hasCurrentMasterDeath = Boolean(nativeMasterDeathContext());
  const queued = [
    hasCurrentMasterDeath && nativeMasterDeathFlow && nativeMasterDeathFlow.kind !== 'closed'
      ? {
        action: 'native-master-death',
        event: { eventId: 'job1dead', nativePromptOrder: nativeMasterDeathFlow.nativePromptOrder },
      }
      : hasCurrentMasterDeath && pendingMasterDeath?.eventId === 'job1dead'
        ? { action: 'native-master-death', event: pendingMasterDeath }
        : null,
    [78, 81, 113, 145].includes(relationship?.eventId) ? { action: 'resolve-native-relationship', event: relationship } : null,
    guest?.eventId === 34 ? { action: 'resolve-native-guest-relationship', event: guest } : null,
    birth?.eventId === 71 ? { action: 'resolve-native-birth-choice', event: birth } : null,
    recruitment?.eventId === 51 || recruitment?.eventId === 164
      ? { action: 'resolve-native-auto-recruitment', event: recruitment }
      : null,
  ].filter(Boolean);
  queued.sort((left, right) => {
    const leftOrder = left.event.nativePromptOrder;
    const rightOrder = right.event.nativePromptOrder;
    const leftKnown = Number.isSafeInteger(leftOrder);
    const rightKnown = Number.isSafeInteger(rightOrder);
    if (leftKnown && rightKnown && leftOrder !== rightOrder) return leftOrder - rightOrder;
    if (leftKnown !== rightKnown) return leftKnown ? 1 : -1;
    return 0;
  });
  return queued[0] ?? null;
}

function isCurrentNativeRelationshipChoice(action, event) {
  const pending = nativeRelationshipChoiceEvent();
  return pending?.action === action && pending.event === event;
}

function stopNativeRelationshipChoiceTimer() {
  if (nativeRelationshipChoiceTimer !== null) clearInterval(nativeRelationshipChoiceTimer);
  if (nativeRelationshipImmediateTimeout !== null) clearTimeout(nativeRelationshipImmediateTimeout);
  nativeRelationshipChoiceTimer = null;
  nativeRelationshipChoiceTimerKey = null;
  nativeRelationshipImmediateTimeout = null;
  nativeRelationshipImmediateTimeoutKey = null;
}

function cancelNativeRelationshipChoiceCountdown(action, event) {
  const key = nativeRelationshipChoiceKey(action, event);
  nativeRelationshipChoiceRemaining.delete(key);
  if (nativeRelationshipChoiceTimerKey === key || nativeRelationshipImmediateTimeoutKey === key) {
    stopNativeRelationshipChoiceTimer();
  }
}

function syncNativeRelationshipChoiceTimer() {
  const pending = nativeRelationshipChoiceEvent();
  if (!pending) {
    stopNativeRelationshipChoiceTimer();
    nativeRelationshipChoiceRemaining.clear();
    return;
  }
  const { action, event } = pending;
  if (action === 'native-master-death') {
    stopNativeRelationshipChoiceTimer();
    return;
  }
  const key = nativeRelationshipChoiceKey(action, event);
  const mode = getNativeAutoSelectMode(game);
  if (mode === NATIVE_AUTOSELECT_MODE.immediate) {
    if (nativeRelationshipChoiceTimer !== null) {
      clearInterval(nativeRelationshipChoiceTimer);
      nativeRelationshipChoiceTimer = null;
      nativeRelationshipChoiceTimerKey = null;
    }
    if (nativeRelationshipImmediateTimeoutKey !== key) {
      if (nativeRelationshipImmediateTimeout !== null) clearTimeout(nativeRelationshipImmediateTimeout);
      nativeRelationshipImmediateTimeoutKey = key;
      nativeRelationshipImmediateTimeout = setTimeout(() => {
        nativeRelationshipImmediateTimeout = null;
        nativeRelationshipImmediateTimeoutKey = null;
        resolveNativeRelationshipChoice(action, 'decline');
      }, 0);
    }
    return;
  }
  if (nativeRelationshipImmediateTimeout !== null) clearTimeout(nativeRelationshipImmediateTimeout);
  nativeRelationshipImmediateTimeout = null;
  nativeRelationshipImmediateTimeoutKey = null;
  if (!nativeRelationshipChoiceRemaining.has(key)) {
    nativeRelationshipChoiceRemaining.set(key, NATIVE_RELATIONSHIP_CHOICE_COUNTDOWN_SECONDS);
  }
  if (nativeRelationshipChoiceTimerKey === key && nativeRelationshipChoiceTimer !== null) return;
  if (nativeRelationshipChoiceTimer !== null) clearInterval(nativeRelationshipChoiceTimer);
  nativeRelationshipChoiceTimerKey = key;
  nativeRelationshipChoiceTimer = setInterval(() => {
    if (nativeImportBusy) return;
    const remaining = nativeRelationshipChoiceRemaining.get(key);
    if (!Number.isInteger(remaining)) {
      stopNativeRelationshipChoiceTimer();
      return;
    }
    const next = remaining - 1;
    nativeRelationshipChoiceRemaining.set(key, next);
    if (next <= 0) {
      nativeRelationshipChoiceRemaining.delete(key);
      stopNativeRelationshipChoiceTimer();
      resolveNativeRelationshipChoice(action, 'decline');
      return;
    }
    render();
  }, 1000);
}

function nativeRelationshipChoiceModal(promptText, promptId, action, event, dialogLabel = '道侶提議') {
  const key = nativeRelationshipChoiceKey(action, event);
  if (nativeChoicePausedForInfoKey === key) return '';
  const preserveEvent34CommaWrap = event?.eventId === 34;
  let event34CommaWrapped = false;
  const renderPromptText = (text) => {
    const characters = Array.from(String(text ?? ''));
    if (!preserveEvent34CommaWrap) return escapeHtml(characters.join(''));
    let markup = '';
    for (let index = 0; index < characters.length; index += 1) {
      if (!event34CommaWrapped && characters[index] === '，' && characters[index + 1] !== undefined) {
        markup += `<span class="native-choice-punctuation-pair">${escapeHtml(characters[index])}${escapeHtml(characters[index + 1])}</span>`;
        event34CommaWrapped = true;
        index += 1;
      } else {
        markup += escapeHtml(characters[index]);
      }
    }
    return markup;
  };
  const countdown = getNativeAutoSelectMode(game) === NATIVE_AUTOSELECT_MODE.countdown
    ? `<span class="native-choice-countdown">(${nativeRelationshipChoiceRemaining.get(key) ?? NATIVE_RELATIONSHIP_CHOICE_COUNTDOWN_SECONDS}s)</span>`
    : '';
  const capturedRelationshipChoice = [34, 78].includes(event?.eventId)
    ? ' data-native-relationship-choice'
    : '';
  const promptMarkup = Array.isArray(promptText)
    ? promptText.map(({ text, emphasis, infoPersonId }) => Number.isSafeInteger(infoPersonId)
      ? `<button type="button" class="native-info-person native-choice-person-name" data-action="native-history-person" data-person-id="${infoPersonId}" data-choice-key="${escapeHtml(key)}" aria-label="查看${escapeHtml(text)}資料">${escapeHtml(text)}</button>`
      : emphasis
        ? `<span class="native-choice-person-name">${escapeHtml(text)}</span>`
        : renderPromptText(text)).join('')
    : renderPromptText(promptText);
  return `<div class="native-choice-modal"><div class="native-choice-backdrop" aria-hidden="true"></div><section class="native-choice-panel" role="dialog" aria-modal="true" aria-label="${dialogLabel}" aria-describedby="${promptId}"><p class="native-choice-prompt" id="${promptId}">${promptMarkup}</p><footer class="native-choice-actions"${capturedRelationshipChoice}><button class="native-choice-button" data-action="${action}" data-outcome="accept">是</button><span class="native-choice-decline"><button class="native-choice-button" data-action="${action}" data-outcome="decline">否</button>${countdown}</span></footer></section></div>`;
}

function resolveNativeAutoRecruitmentChoice(outcome) {
  const event = game?.pendingNativeAutoRecruitments?.[0];
  const result = event?.eventId === 51
    ? resolveNativeEvent51Proposal(game, outcome)
    : resolveNativeAutoRecruitment(game, outcome);
  if (result.ok) {
    const person = getDisciple(game, result.personId);
    const caller = getDisciple(game, result.callerId);
    if (result.eventId === 52) {
      commit(`${person?.name ?? '年輕人'}已拜入${caller?.name ?? '弟子'}門下。`, 'success');
    } else if (result.eventId === 53) {
      commit(result.status === 'declined-to-guest'
        ? `${person?.name ?? '年輕人'}遭婉拒後暫留山門，成為訪客。`
        : `${person?.name ?? '年輕人'}遭婉拒後離開宗門。`, 'info');
    } else {
      commit(outcome === 'accept'
        ? `${person?.name ?? '新弟子'}已拜入${caller?.name ?? '掌門'}門下。`
        : `${person?.name ?? '少年'}遭婉拒，暫留為訪客。`, outcome === 'accept' ? 'success' : 'info');
    }
  } else if (result.status === 'event-person-tags-unknown') {
    announce('新弟子的原生特質清單不完整，無法安全套用拒絕結果；事件仍待處理。', 'warning');
  } else if (result.status === 'event-master-roster-unknown') {
    announce('師父的原生弟子名冊不完整，無法安全完成收徒；事件仍待處理。', 'warning');
  } else announce('此事件已失效，請重新讀取門派狀態。', 'warning');
}

function resolveNativeRelationshipChoice(action, outcome) {
  const pending = nativeRelationshipChoiceEvent();
  if (!pending || pending.action !== action) return;
  cancelNativeRelationshipChoiceCountdown(action, pending.event);
  if (action === 'resolve-native-auto-recruitment') {
    resolveNativeAutoRecruitmentChoice(outcome);
    return;
  }
  if (action === 'resolve-native-birth-choice') {
    const result = resolveNativeBirthChoice(game, outcome);
    if (!result.ok) {
      announce(result.status === 'event-master-roster-unknown'
        ? '收徒方的原生弟子名冊不完整，無法安全處理此選擇；事件仍待處理。'
        : '此事件已失效，請重新讀取門派狀態。', 'warning');
      return;
    }
    const source = getDisciple(game, result.sourceId);
    const child = getDisciple(game, result.childId);
    if (result.status === 'accepted') {
      commit(`${child?.name ?? '新弟子'}已收入門下，由${source?.name ?? '母親'}收徒。`, 'success');
    } else {
      commit(result.status === 'declined-source-became-guest'
        ? `${source?.name ?? '弟子'}帶著孩子暫留山門，成為訪客。`
        : `${source?.name ?? '弟子'}帶著孩子離開宗門。`, 'info');
    }
    return;
  }
  if (action === 'resolve-native-guest-relationship') {
    const result = resolveNativeGuestRelationshipProposal(game, outcome);
    if (result.ok) {
      const source = getDisciple(game, result.sourceId);
      const candidate = getDisciple(game, result.candidateId);
      if (outcome === 'accept') {
        commit(`${source?.name ?? '訪客'}與${candidate?.name ?? '弟子'}結為道侶，兩人道心各增 10。`);
      } else {
        const followup = result.guestEventFollowup;
        commit(`${candidate?.name ?? '弟子'}心境減少 5；訪客後續：${followup?.status ?? '效果未解析'}。`, 'info');
      }
    } else announce('此事件資料不完整或已失效，請重新讀取門派狀態。', 'warning');
    return;
  }
  const result = resolveNativeRelationshipProposal(game, outcome);
  if (!result.ok) {
    announce('此事件資料不完整或已失效，請重新讀取門派狀態。', 'warning');
    return;
  }
  const source = getDisciple(game, result.sourceId);
  const candidate = getDisciple(game, result.candidateId);
  if (outcome === 'accept') {
    commit(result.eventId === 145
      ? `${source?.name ?? '弟子'}與${candidate?.name ?? '弟子'}結為道侶，兩人道心各增 10。`
      : [81, 113].includes(result.eventId)
        ? `${source?.name ?? '弟子'}與${candidate?.name ?? '弟子'}結為道侶，兩人道心各增 10。`
        : `${source?.name ?? '弟子'}與${candidate?.name ?? '弟子'}結為道侶，${candidate?.name ?? '弟子'}以客卿身分搬入。`);
  } else {
    commit(result.eventId === 114
      ? `${source?.name ?? '弟子'}婉拒了結為道侶的提議。`
      : `${source?.name ?? '弟子'}與${candidate?.name ?? '弟子'}未能結為道侶，兩人心境各減 5。`, 'info');
  }
}

function layout(content) {
  app.innerHTML = `${headerHtml()}<div class="app-layout">${statusSidebar()}<main class="main-content">${navHtml()}<div class="main-page">${nativeChoicePausedBanner()}${content}</div></main>${eventSidebar()}</div>${nativeAutoRecruitmentModal()}${nativeBirthChoiceModal()}${nativeGuestRelationshipProposalModal()}${nativeRelationshipProposalModal()}${nativeChampionshipNoMasterAskModal()}${nativeHelpOpen || nativeOverviewTooltipKey ? nativeOverviewHelpModal() : ''}${nativeEquipmentSoulFacePreviewModal()}${nativeMasterDeathModal()}${nativeLongevityPillPromptModal()}${nativeStoreNoticeModal()}${nativeImportConfirmationModal()}${nativeExileConfirmationModal()}${saveSlotDialogModal()}`;
}

async function openNativeArchive(view = 'deadPeople') {
  nativeArchiveViewKind = view === 'history' ? 'history' : 'deadPeople';
  nativeArchiveQuery = '';
  nativeArchivePageIndex = 0;
  nativeArchiveSelectedIndex = null;
  secondaryRoute = 'native-archive';
  render();
  if (nativeArchiveCache || nativeArchiveLoading) return;
  nativeArchiveLoading = true;
  render();
  nativeArchiveCache = await loadNativeSaveArchiveAsync(globalThis.indexedDB, game);
  nativeArchiveLoading = false;
  render();
  if (!nativeArchiveCache) announce('找不到本機原生封存；請先到「設置與存檔」匯入原生存檔。', 'warning');
}

function discipleCard(person, selected = false) {
  const ready = canBreakthrough(game, person);
  const need = expThreshold(game, person);
  const percent = Number.isFinite(need) ? Math.min(100, (person.exp / need) * 100) : 0;
  return `<button class="disciple-card ${selected ? 'is-selected' : ''}" data-action="select-person" data-id="${person.id}">
    <span class="disciple-card__avatar">${avatarHtml(person, 'small', { fami: Number.isInteger(person.fami) ? person.fami : 1 })}${ready ? '<i class="ready-dot" title="可突破"></i>' : ''}</span>
    <span class="disciple-card__info"><b>${escapeHtml(person.name)}</b><small>${escapeHtml(person.linggen)}・${escapeHtml(realmName(person))} ${escapeHtml(layerName(person))}</small>
    <span class="mini-progress"><i style="width:${percent}%"></i></span><small class="muted">修為 ${fmt(person.exp)} / ${expThresholdLabel(need)}</small></span>
    <span class="disciple-card__chevron">›</span>
  </button>`;
}

function ratePanel(person, compact = false) {
  if (!person) return '<section class="panel empty-panel">尚無弟子資料。</section>';
  const rate = breakthroughRate(game, person);
  const threshold = expThreshold(game, person);
  const progress = Number.isFinite(threshold) ? Math.min(100, (person.exp / threshold) * 100) : 0;
  const ready = canBreakthrough(game, person);
  const deathRisk = nativeBreakthroughDeathPreview(game, person);
  const deathRiskDisplay = !deathRisk
    ? '未能計算'
    : !Number.isFinite(deathRisk.rate)
      ? '未知（特質或其他資料不完整）'
      : deathRisk.applies ? `${fmtEffect(deathRisk.rate)}%・估算` : '此階段不觸發';
  const realmStages = REALM_STAGES[person.realm] ?? [];
  const nextRealm = person.layer >= realmStages.length - 1
    ? (REALMS[person.realm + 1] ?? '已臻飛升')
    : `${realmName(person)}・${realmStages[person.layer + 1]}`;
  const additions = rate.additions.filter((item) => item.value !== 0);
  const breakthroughPill = PILL_CATALOG.find((pill) => pill.effect === 'breakthrough' && pill.realm === person.realm);
  const breakthroughPillCount = breakthroughPill?.effect === 'breakthrough'
    ? pillInventoryCount(game, breakthroughPill.id)
    : 0;
  return `<section class="panel breakthrough-panel ${compact ? 'breakthrough-panel--compact' : ''}">
    <div class="panel-heading"><div><span class="eyebrow">修行關鍵</span><h2>破境推演</h2></div><span class="chance-orbit"><b>${Math.round(rate.rate)}</b><small>%</small></span></div>
    <div class="breakthrough-person">${avatarHtml(person, 'detail', { fami: Number.isInteger(person.fami) ? person.fami : 1 })}<div><b>${escapeHtml(person.name)}</b><span>${escapeHtml(realmName(person))}・${escapeHtml(layerName(person))}</span><small>下一步：${escapeHtml(nextRealm)}</small></div></div>
    <div class="exp-meter"><div class="exp-meter__labels"><span>修為積累</span><b>${fmt(person.exp)} <i>/ ${expThresholdLabel(threshold)}</i></b></div><div class="meter"><i style="width:${progress}%"></i></div></div>
    <div class="rate-breakdown"><div class="rate-breakdown__title"><b>成功率構成</b>${rate.estimated ? '<span class="estimated-label" title="部分資料不足，結果僅供參考">估算</span>' : ''}</div>
      <div class="rate-row"><span>境界基礎值</span><b>${rate.base}%</b></div>
      ${additions.map((item) => `<div class="rate-row"><span>${escapeHtml(item.label)}</span><b class="${item.value > 0 ? 'positive' : ''}">${item.value > 0 ? '+' : ''}${fmtEffect(item.value)}%</b></div>`).join('')}
      ${additions.length === 0 ? '<div class="rate-row rate-row--muted"><span>其他加成</span><b>—</b></div>' : ''}
      ${rate.rawRate > 100 ? `<div class="rate-row rate-row--muted"><span>機率上限</span><b>100%</b></div>` : ''}
      <div class="rate-row"><span>下次突破死亡風險</span><b class="${deathRisk?.applies && Number.isFinite(deathRisk.rate) ? 'negative' : ''}"${deathRisk?.applies && Number.isFinite(deathRisk.rate) ? ' title="依目前資料估算"' : ''}>${deathRiskDisplay}</b></div>
    </div>
    <div class="breakthrough-actions">
      <button class="button button--gold button--wide" data-action="breakthrough" data-id="${person.id}" ${ready ? '' : 'disabled'}>${ready ? '嘗試突破' : '尚未達到突破條件'} <span>✦</span></button>
      <button class="button button--quiet" data-action="use-pill" data-id="${person.id}" ${breakthroughPillCount > 0 && !person.leave ? '' : 'disabled'}>${person.leave ? '已離宗' : breakthroughPill ? `服用${escapeHtml(breakthroughPill.name)}` : '此境界無破境丹'} <span>● ${breakthroughPillCount}</span></button>
    </div>
  </section>`;
}

function overviewMasterPanel() {
  const master = getDisciple(game, game.sectMasterId) ?? game.disciples[0];
  if (!master) return '<section class="panel home-master-overview"><p>目前沒有可顯示的掌門資料。</p></section>';
  const threshold = expThreshold(game, master);
  const maximumAge = nativeMaximumAgeForDisciple(master);
  const age = getNativeKnownAge(master);
  const rate = breakthroughRate(game, master);
  const role = getNativeJobRole(master.nativeJob)?.title ?? '掌門';
  const nativeExperienceSpeed = Number.isFinite(master.nativeExpSpeed)
    ? master.nativeExpSpeed
    : null;
  const nativeExperienceSpeedDisplay = nativeExperienceSpeed === null
    ? ''
    : `<small class="home-master-overview__exp-speed" data-native-experience-speed="${nativeExperienceSpeed}" aria-label="每旬修為增量 ${nativeExperienceSpeed.toFixed(2)}">+${nativeExperienceSpeed.toFixed(2)}</small>`;
  return `<section class="panel home-master-overview" aria-label="掌門近況">
    <div class="home-master-overview__heading"><h2>${escapeHtml(role)}</h2><span>${escapeHtml(master.name)}</span></div>
    <div class="home-master-overview__portrait">${avatarHtml(master, 'detail')}</div>
    <div class="home-master-overview__content">
      <p>${escapeHtml(realmName(master))}・${escapeHtml(layerName(master))}　年齡 ${age === null ? '未知' : fmt(age)}/${maximumAge === null ? '未知' : fmt(maximumAge)}</p>
      <div class="home-master-overview__facts"><span>靈力 <b>${fmt(master.exp)} / ${expThresholdLabel(threshold)}${nativeExperienceSpeedDisplay}</b></span><span>突破機率 <b>${formatNativeFixedTwo(rate.rate)}%${rate.estimated ? '・估算' : ''}</b></span></div>
    </div>
  </section>`;
}

function overviewCombatPanel() {
  const selectedEnemy = ENEMIES.find((item) => item.id === battleEnemy) ?? ENEMIES[0];
  if (!selectedEnemy) return '';
  const pending = game.nativeCombat;
  const enemy = Number.isInteger(pending?.targetIndex) ? ENEMIES[pending.targetIndex] ?? selectedEnemy : selectedEnemy;
  const tagGapPerson = Number.isInteger(pending?.tagProtectionUnknownPersonId)
    ? getDisciple(game, pending.tagProtectionUnknownPersonId) : null;
  const party = getFightTeamStats(game, battleTeam);
  const forecast = getNativeFightPreview(enemy, party);
  const nextDisabled = Boolean(pending) || ENEMIES.length < 2;
  return `<section class="panel home-combat-panel" aria-label="除魔衛道">
    <div class="home-combat-panel__heading"><h2>除魔衛道</h2><span class="home-combat-panel__help" aria-hidden="true">?</span></div>
    <div class="home-combat-panel__target" data-native-home-enemy="${escapeHtml(enemy.id)}">
      <span class="home-combat-panel__approach">前往</span>
      <button class="button button--quiet home-combat-panel__waypoint" data-action="home-enemy-step" data-delta="1" aria-label="更換討伐地點" ${nextDisabled ? 'disabled' : ''}><span aria-hidden="true"></span></button>
      <span class="home-combat-panel__destination"><b>${escapeHtml(enemy.name)}</b><i aria-hidden="true">?</i></span>
      <span class="home-combat-panel__forecast">預期勝率：<b>${escapeHtml(forecast?.label ?? '—')}</b></span>
    </div>
    <div class="home-combat-panel__summary"><span>武力 <b>${fmt(party.currentAttack)} / ${fmt(enemy.nativeFightAttack)}</b></span></div>
    ${pending ? `<div class="home-combat-panel__progress" role="status">${pending.tagProtectionUnknownPersonId !== undefined
      ? `結算暫停：${tagGapPerson ? `${escapeHtml(tagGapPerson.name)}的` : ''}原生特質清單不完整，尚未套用戰敗結果。`
      : `討伐進行中・尚餘 ${fmt(pending.remainingXuns)} / ${NATIVE_GAME_TABLES.fighttime} 旬；推演一旬以推進進度。`}</div>` : ''}
    <div class="home-combat-panel__actions"><button class="button button--quiet button--small" data-action="home-battle-roster" ${pending ? 'disabled' : ''}>編隊</button><button class="button button--quiet button--small" data-action="auto-team" ${pending ? 'disabled' : ''}>自動編隊</button><button class="button button--quiet button--small" data-action="heal-all">治癒全隊</button><button class="button button--gold" data-action="fight" ${party.members.length && !pending ? '' : 'disabled'}>${pending ? '出征進行中' : '出發！'} <span>✦</span></button>
    </div>
  </section>`;
}

function nextStepButton({ tab, section, cta, title }) {
  return `<button class="button button--quiet button--small" data-action="tab" data-tab="${tab}" data-focus="${section}" aria-label="${escapeHtml(`${cta}：${title}`)}">${escapeHtml(cta)} <span>→</span></button>`;
}

function nextStepPanel() {
  const rows = getNextStepAdvice(game).map((advice) => `<li class="next-step" data-next-step="${advice.id}"><div><b>${escapeHtml(advice.title)}</b><p>${escapeHtml(advice.reason)}</p></div>${nextStepButton(advice)}</li>`).join('');
  return `<section class="panel next-step-panel" aria-labelledby="next-step-title"><div class="panel-heading"><h2 id="next-step-title">接下來做什麼</h2></div><ol class="next-step-list">${rows}</ol></section>`;
}

function starterChecklistPanel() {
  if (!starterChecklistOpen) return '';
  const steps = getStarterChecklist(game);
  const doneCount = steps.filter(({ done }) => done).length;
  const rows = steps.map((step) => {
    const state = step.done ? '已完成' : step.available ? '未完成' : '此存檔沒有這項資料';
    return `<li class="next-step starter-step ${step.done ? 'is-done' : ''}" data-starter-step="${step.id}" data-done="${step.done}"><span class="starter-step__mark" aria-hidden="true">${step.done ? '✓' : '○'}</span><div><b>${escapeHtml(step.title)}<small>${state}</small></b><p>${escapeHtml(step.hint)}</p></div>${step.done || !step.available ? '' : nextStepButton(step)}</li>`;
  }).join('');
  return `<section class="panel starter-checklist" aria-labelledby="starter-checklist-title"><div class="panel-heading"><h2 id="starter-checklist-title">新手清單 ${doneCount} / ${steps.length}</h2><button class="button button--quiet button--small" data-action="starter-checklist-close" title="可在設置頁重新打開">關閉清單</button></div>${doneCount === steps.length ? '<p class="starter-checklist__done">五步都完成了，之後照「接下來做什麼」經營就好。</p>' : ''}<ol class="next-step-list">${rows}</ol></section>`;
}

function overviewPage() {
  const person = getDisciple(game, selectedId) ?? game.disciples[0];
  // The live native action capture begins with the leader, championship, and
  // hunt panels. The block0 main-peak panel was observed separately and its
  // exact position in this scroll is unknown, so it must not displace those
  // confirmed first-screen sections. The local next-step guidance sits above
  // that native block and leaves its order unchanged.
  return `<div class="page-stack page-stack--overview">${nextStepPanel()}${starterChecklistPanel()}${overviewMasterPanel()}${nativeChampionshipHomePanel()}${overviewCombatPanel()}${nativeActionScenePanel()}
    <section class="panel action-links"><div><span class="eyebrow">門派行動</span><h2>探索與磨練</h2><p>帶領門徒外出討伐，取得資源與修行機緣。</p></div><div class="action-links__actions"><button class="button button--small button--quiet" data-action="tab" data-tab="exploration">查看秘境 <span>◈</span></button><button class="button button--small button--quiet" data-action="tab" data-tab="market">前往百寶閣 <span>◈</span></button><button class="button button--small" data-action="tab" data-tab="battle">前往討伐 <span>→</span></button></div></section>
    <div class="overview-grid"><section class="panel roster-panel"><div class="panel-heading"><div><span class="eyebrow">山門名冊</span><h2>弟子近況</h2></div><button class="text-button" data-action="tab" data-tab="disciples">完整名冊 <span>→</span></button></div><div class="disciple-list">${game.disciples.filter((p) => p.alive && !p.leave).slice(0, 4).map((p) => discipleCard(p, p.id === person?.id)).join('')}</div><div class="roster-footer"><span><i class="online-dot"></i> ${game.disciples.filter((p) => p.alive && !p.leave).length} 位弟子在門中</span><span>點選弟子查看修行推演</span></div></section>
      ${ratePanel(person, true)}</div>
    </div>`;
}

function nativeActionScenePanel() {
  const sceneItems = NATIVE_WORKUNLOCK_SCENE_CONTENT[0]?.items ?? [];
  const nativeIntegerText = (value) => {
    if (typeof value === 'bigint') return value.toString();
    const numeric = Number(value);
    return Number.isSafeInteger(numeric) ? String(numeric) : '未知';
  };
  const workforceRow = (jobId, label) => {
    const capacity = getNativeWorkCountCapacity(game, jobId);
    const value = capacity ? `${nativeIntegerText(capacity.count)}/${nativeIntegerText(capacity.countCapacity)}` : '資料未載入';
    const decrementDisabled = !capacity || capacity.count < 1;
    const incrementDisabled = !capacity || capacity.canIncrement !== true;
    return `<article class="native-action-scene__row" data-native-scene-item="${jobId === 'herbs' ? 0 : 1}"${capacity ? '' : ' data-native-state="unknown"'}>
      <div class="native-action-scene__copy"><b>${escapeHtml(label)}</b><strong>${escapeHtml(value)}</strong><small>${capacity ? '目前人數／名額' : '工作名額資料目前無法取得'}</small></div>
      <div class="native-action-scene__stepper"><button class="button button--quiet button--small" data-action="adjust-workforce" data-job="${jobId}" data-delta="-1" aria-label="${escapeHtml(label)}減少一名"${decrementDisabled ? ' disabled' : ''}>−</button><button class="button button--quiet button--small" data-action="adjust-workforce" data-job="${jobId}" data-delta="1" aria-label="${escapeHtml(label)}增加一名"${incrementDisabled ? ' disabled' : ''}>＋</button></div>
    </article>`;
  };
  const house = getNativeMainPeakUpgrade(game);
  const formation = getGuardFormation(game);
  const repair = getGuardFormationRepairPreview(game);
  const guardKnown = Number.isSafeInteger(game.nativeSaveMaps?.ints?.def);
  const writer = game.bookWriterId === null || game.bookWriterId === undefined
    ? null
    : getDisciple(game, game.bookWriterId) ?? null;
  const writerProgress = writer ? Number(writer.nativeBookWriteProgress) || 0 : null;
  const houseKnown = house.known === true;
  const houseCost = houseKnown ? nativeIntegerText(house.cost) : '未知';
  const rows = [
    workforceRow('herbs', sceneItems[0] ?? '採藥人'),
    workforceRow('mining', sceneItems[1] ?? '掘礦人'),
    `<article class="native-action-scene__row" data-native-scene-item="2" data-native-state="${houseKnown ? 'known' : 'unknown'}">
      <div class="native-action-scene__copy"><b>${escapeHtml(sceneItems[2] ?? '屋舍')}</b><strong>${houseKnown ? `屋舍 lv${nativeIntegerText(house.level)}` : '等級資料未載入'}</strong><small>${houseKnown ? `下一階需 ${houseCost} 靈石` : '升級資料目前無法取得'}</small></div>
      <button class="button button--quiet button--small" data-action="upgrade-native-main-peak"${!houseKnown || house.canUpgrade !== true ? ' disabled' : ''}>${houseKnown ? `耗費${houseCost}靈石升級` : '資料未載入'}</button>
    </article>`,
    `<article class="native-action-scene__row" data-native-scene-item="3"${guardKnown ? '' : ' data-native-state="unknown"'}>
      <div class="native-action-scene__copy"><b>${escapeHtml(sceneItems[3] ?? '護山大陣')}</b><strong>${guardKnown ? `護山大陣 lv${nativeIntegerText(formation.level)}` : '陣法資料未載入'}</strong><small>${guardKnown ? `防禦 ${nativeIntegerText(formation.defense)}/${nativeIntegerText(formation.maxDefense)}` : '防禦資料目前無法取得'}</small></div>
      <button class="button button--quiet button--small" data-action="repair-guard"${!guardKnown || repair.ok !== true ? ' disabled' : ''}>修復</button>
    </article>`,
    `<article class="native-action-scene__row native-action-scene__row--writer" data-native-scene-item="4">
      <div class="native-action-scene__copy"><b>${escapeHtml(writer?.name ?? '目前無人撰寫')}</b><strong>${writer ? `撰寫功法・${escapeHtml(writer.name)}` : '撰寫功法・目前無人撰寫'}</strong>${writer ? `<progress max="${NATIVE_BOOK_WRITE_XUNS}" value="${Math.max(0, Math.min(NATIVE_BOOK_WRITE_XUNS, writerProgress))}" aria-label="功法撰寫進度 ${writerProgress}/${NATIVE_BOOK_WRITE_XUNS} 旬"></progress>` : '<small>指定撰寫者後顯示進度</small>'}</div>
      <button class="button button--quiet button--small" data-action="tab" data-tab="library" data-focus="book-writer">撰寫功法 <span>→</span></button>
    </article>`,
  ];
  return `<section class="panel native-action-scene" data-native-action-scene="block0">
    <div class="panel-heading"><div><h2>主峰</h2></div><span class="soft-count">5 項</span></div>
    <div class="native-action-scene__list">${rows.join('')}</div>
  </section>`;
}

function nativeMarketRow(item) {
  const quote = getNativeMarketPreview(game, item.group, item.index);
  if (!quote.ok) {
    return `<article class="native-market-row"><span class="native-market-row__name"><i>${item.group === 'grass' ? '❋' : '⬡'}</i><b>${escapeHtml(item.label)}</b></span><span class="native-market-row__unavailable">原生帳本資料未確認</span></article>`;
  }
  const sellPrice = Number.isFinite(quote.sellUnitPrice) ? fmt(quote.sellUnitPrice) : '—';
  return `<article class="native-market-row">
    <span class="native-market-row__name"><i>${item.group === 'grass' ? '❋' : '⬡'}</i><b>${escapeHtml(item.label)}</b><small>${item.ledgerKey}</small></span>
    <span class="native-market-row__stock">庫存 <b>${fmt(quote.materialBalance)}</b><small>份</small></span>
    <span class="native-market-row__prices"><small>買入 ${fmt(quote.buyUnitPrice)} 靈石／份</small><small>賣出 ${sellPrice} 靈石／份</small></span>
    <span class="native-market-row__actions"><button class="button button--quiet button--small" data-action="native-market-trade" data-direction="buy" data-group="${item.group}" data-index="${item.index}" data-amount="${nativeMarketAmount}" ${quote.maxBuyAmount > 0 ? '' : 'disabled'}>買入</button><button class="button button--quiet button--small" data-action="native-market-trade" data-direction="sell" data-group="${item.group}" data-index="${item.index}" data-amount="${nativeMarketAmount}" ${quote.maxSellAmount > 0 ? '' : 'disabled'}>賣出</button></span>
  </article>`;
}

function nativeShopmaRewardPanel() {
  const groups = NATIVE_SHOPMA_REWARD_BUNDLES.map((bundle) => `<section class="native-shopma-group" data-native-shopma-group="${bundle.group}">
    <div class="native-shopma-group__heading"><div><span class="eyebrow">${bundle.localizationPrefix}0–${bundle.localizationPrefix}7</span><h3>${escapeHtml(bundle.label)}</h3></div><span>包括以下物資</span></div>
    <div class="native-shopma-items">${bundle.items.map((item) => `<article class="native-shopma-item" data-native-shopma-key="${item.ledgerKey}"><span><b>${escapeHtml(item.label)}</b><small>${item.ledgerKey}</small></span><strong>${fmt(item.quantity)} 個</strong></article>`).join('')}</div>
  </section>`).join('');
  return `<section class="panel native-shopma-panel"><div class="panel-heading"><div><span class="eyebrow">root.showshop0・dns.shopma</span><h2>原生商城物資組合</h2></div><span class="soft-count">8 種物資／組</span></div>
    <div class="native-shopma-groups">${groups}</div>
    <p class="native-shopma-expiry">購買的物資僅能在這個輪回內使用，沒用完就進入下個輪回的話這些物資不會保留。</p>
    <small class="native-market-footnote">內容取自原生 shopma 贈與表與繁中資源。付款商品與收據驗證仍由原生服務處理；此原型只展示已確認的物資數量。</small>
  </section>`;
}

function nativeShopCatalogPanel() {
  const categories = NATIVE_SHOP_CATEGORY_BOUNDS.map((category) => `<article class="native-shop-category" data-native-shop-category="${category.categoryIndex}">
    <span>分類索引 ${category.categoryIndex}</span>
    <strong>排除上限 ${category.selectionUpperBound}</strong>
    <small>非負選值 ${category.nonnegativeSelections[0]}–${category.nonnegativeSelections.at(-1)}</small>
  </article>`).join('');
  return `<section class="panel native-shop-catalog-panel"><div class="panel-heading"><div><span class="eyebrow">root.showshop0・dns.shop</span><h2>原生商城分類選值上限</h2></div><span class="soft-count">5 個分類</span></div>
    <div class="native-shop-categories">${categories}</div>
    <small class="native-market-footnote">root.buydrug 會拒絕大於或等於此表值的選值。圖中非負範圍是依一般零起始選項推得；此檢查本身未證明負值如何處理。分類名稱、商品內容和付款價格尚未由此表解析。</small>
  </section>`;
}

function nativeShopTitlePanel() {
  const titles = NATIVE_SHOP_TITLE_RESOURCES.map((resource) => `<article class="native-shop-title" data-native-shop-title="${resource.key}">
    <span>${escapeHtml(resource.key)}</span>
    <strong>${escapeHtml(resource.label)}</strong>
  </article>`).join('');
  return `<section class="panel native-shop-title-panel"><div class="panel-heading"><div><span class="eyebrow">root.showshop0・Localization</span><h2>商店標題資源</h2></div><span class="soft-count">3 個字串鍵</span></div>
    <div class="native-shop-titles">${titles}</div>
    <small class="native-market-footnote">原生 showshop0 解析 buy0、buy1、buy2，並將本地化結果傳入對應 UI 目標的動態呼叫。資源文字未證明對應 dns.shop 的分類索引、商品價格或付款流程。</small>
  </section>`;
}

function marketPage() {
  const grass = NATIVE_MARKET_CATALOG.filter((item) => item.group === 'grass');
  const rock = NATIVE_MARKET_CATALOG.filter((item) => item.group === 'rock');
  const quantities = [[1, '1'], [10, '10'], [100, '100'], [1000, '1,000'], [0x7fffffff, '最大']];
  const moneyQuote = getNativeMarketPreview(game, 'grass', 0);
  const moneyBalance = moneyQuote.ok ? moneyQuote.moneyBalance : game.resources.stones;
  return `<div class="page-stack"><section class="panel native-market-hero"><div><span class="eyebrow">root.showsale・原生資源交換</span><h1>百寶閣</h1><p>以靈石交換靈草與靈材。買入金額受靈石餘額限制；賣出數量受持有量限制。</p></div><div class="native-market-currency"><small>可用靈石</small><b>${fmt(moneyBalance)}</b></div></section>
    <section class="panel native-market-quantity"><div><b>交易數量</b><small>「最大」依原生帳本自動買入可負擔數量或賣出全部庫存。</small></div><div class="speed-options" role="group" aria-label="百寶閣交易數量">${quantities.map(([amount, label]) => `<button class="speed-option ${nativeMarketAmount === amount ? 'is-selected' : ''}" data-action="native-market-amount" data-amount="${amount}" aria-pressed="${nativeMarketAmount === amount}"><b>${label}</b><small>${amount === 0x7fffffff ? '自動上限' : '份'}</small></button>`).join('')}</div></section>
    <div class="native-market-groups"><section class="panel native-market-panel"><div class="panel-heading"><div><span class="eyebrow">grass0–grass7</span><h2>靈草</h2></div><span class="soft-count">8 種</span></div><div class="native-market-list">${grass.map(nativeMarketRow).join('')}</div></section>
    <section class="panel native-market-panel"><div class="panel-heading"><div><span class="eyebrow">rock0–rock7</span><h2>靈材</h2></div><span class="soft-count">8 種</span></div><div class="native-market-list">${rock.map(nativeMarketRow).join('')}</div></section></div>
    ${nativeShopCatalogPanel()}
    ${nativeShopTitlePanel()}
    ${nativeShopmaRewardPanel()}
    <small class="native-market-footnote">單價依 build 1.368 的 saleg/saler 表列值；買入為該表值 ×10。賣出價依 root.sale 的功德第 12 項公式（每級 +6%）取整。新局使用原型資源餘額；匯入原生存檔時以 native float 帳本為準。長按連續交易的節奏與原生畫面仍未做受控比對。</small></div>`;
}

function equipmentSelect(person) {
  return EQUIPMENT_CATEGORIES.map((category) => {
    const currentId = person.equipmentIds?.[category.id] ?? null;
    const available = game.equipment.filter((gear) => {
      const gearCategory = Number.isInteger(gear.categoryId)
        ? gear.categoryId
        : EQUIPMENT_CATEGORIES.findIndex(({ name }) => name === gear.kind);
      const ownerId = getEquipmentOwner(game, gear);
      return gearCategory === category.id && (ownerId === -1 || ownerId === person.id);
    });
    return `<label class="field-label" for="gear-${person.id}-${category.id}">${escapeHtml(category.name)}</label><select class="select-control" id="gear-${person.id}-${category.id}" data-equip-person="${person.id}" data-equip-slot="${category.id}"><option value="">未裝備</option>${available.map((gear) => `<option value="${gear.id}" ${currentId === gear.id ? 'selected' : ''}>${escapeHtml(gear.name)}・${escapeHtml(equipmentEffectText(gear))}</option>`).join('')}</select>`;
  }).join('');
}

function equippedSoulProgressRow(gears) {
  const gear = gears.find((item) => (Number.isInteger(item.categoryId)
    ? item.categoryId
    : EQUIPMENT_CATEGORIES.findIndex(({ name }) => name === item.kind)) === 4);
  if (!gear) return '';
  const soul = getNativeEquipmentSoulProgress(gear);
  if (soul.status === 'not-eligible') return '';
  const status = soul.status === 'progress'
    ? `器魂 ${fmt(soul.soul)} / ${fmt(soul.threshold)}`
    : soul.status === 'awakened'
      ? '器魂已覺醒・效果向量 ×3'
      : soul.reason === 'native-soulb-source'
        ? '原生 soulb 已設定・來源未解析'
        : '器魂欄位未解析';
  return `<div class="detail-current detail-current--equipment-soul" data-native-equipped-soul="${gear.id}"><span><i class="field-dot field-dot--gold"></i> 第五格法器・${escapeHtml(gear.name)}</span><b>${escapeHtml(status)}</b></div>`;
}

function equipmentStorageRow(item) {
  const repair = canRepairEquipment(game, item.id);
  const sale = getNativeEquipmentSalePreview(game, item.id);
  const recipe = getRepairRecipe(item.forgeLevel ?? item.level ?? 0);
  const repairCost = recipe?.costs.map(({ resourceId, amount }) => `${nativeResourceLabel(resourceId)} ×${fmt(amount)}`).join('・') ?? '配方未知';
  const soul = getNativeEquipmentSoulProgress(item);
  const soulFace = nativeEquipmentSoulFace(item);
  const soulStatus = soul.status === 'progress'
    ? `<small class="equipment-soul" data-native-soul-progress="${item.id}">器魂 ${fmt(soul.soul)} / ${fmt(soul.threshold)}・需裝備第五格累積</small>`
    : soul.status === 'awakened'
      ? `<small class="equipment-soul" data-native-soul-awakened="${item.id}">器魂已覺醒・效果 ×3</small>`
      : soul.reason === 'native-soulb-source'
        ? `<small class="equipment-soul" data-native-soul-unknown="${item.id}">原生 soulb 已設定・來源未解析</small>`
        : soul.status === 'unknown'
          ? `<small class="equipment-soul" data-native-soul-unknown="${item.id}">器魂欄位未解析</small>`
          : '';
  const conditionStatus = item.nativeConditionsStatus === 'unknown'
    ? `<small class="equipment-condition-unknown" data-native-equipment-condition-unknown="${item.id}">原生佩戴條件尚未還原；效果目前按估算處理</small>`
    : '';
  return `<article class="equipment-row"><span class="equipment-row__icon">${item.kind === '武器' ? '⚔' : '◇'}</span><span><b>${escapeHtml(item.name)}</b><small>${escapeHtml(item.tier)}・${escapeHtml(item.kind)}${item.subtype ? `・${escapeHtml(item.subtype)}` : ''}${item.mar ? '・破損' : ''}</small>${conditionStatus}${soulStatus}${sale.ok ? `<small data-native-sale-estimate="${item.id}">原生回收估價：${fmt(sale.amount)} 靈石${sale.damaged ? '（破損半價）' : ''}</small>` : ''}</span><span class="equipment-stats">${escapeHtml(equipmentEffectText(item))}</span>${soulFace ? `<button class="button button--quiet button--small equipment-soul-face-action" data-action="native-equipment-soul-face-open" data-category="${soulFace.categoryId}" data-native-id="${soulFace.nativeId}" aria-label="查看${escapeHtml(item.name)}魂相">魂相</button>` : ''}${item.mar ? `<span class="equipment-repair"><small>修理消耗：${escapeHtml(repairCost)}</small><button class="button button--quiet button--small" data-action="repair-gear" data-equipment="${item.id}" ${repair.ok ? '' : 'disabled'}>修復法器</button></span>` : ''}</article>`;
}

const EQUIPMENT_INVENTORY_PAGE_SIZE = 50;

function equipmentInventoryHtml() {
  const inventory = game.equipment.filter((item) => getEquipmentOwner(game, item) !== -2);
  const pageCount = Math.max(1, Math.ceil(inventory.length / EQUIPMENT_INVENTORY_PAGE_SIZE));
  equipmentInventoryPage = Math.min(equipmentInventoryPage, pageCount - 1);
  const start = equipmentInventoryPage * EQUIPMENT_INVENTORY_PAGE_SIZE;
  const rows = inventory.slice(start, start + EQUIPMENT_INVENTORY_PAGE_SIZE)
    .map((item) => {
      const row = equipmentStorageRow(item);
      const sale = getNativeEquipmentSalePreview(game, item.id);
      if (!sale.ok) return row;
      const saleButton = `<button class="button button--quiet button--small equipment-sale-action" data-action="sell-equipment" data-equipment="${item.id}" aria-label="出售${escapeHtml(item.name)}・收入 ${fmt(sale.amount)} 靈石">出售</button>`;
      return row.replace('</article>', saleButton + '</article>');
    }).join('');
  const pagination = inventory.length > EQUIPMENT_INVENTORY_PAGE_SIZE
    ? `<div class="roster-pagination"><span>第 ${equipmentInventoryPage + 1} / ${pageCount} 頁・共 ${fmt(inventory.length)} 件</span><div><button class="button button--quiet button--small" data-action="equipment-page" data-page="${equipmentInventoryPage - 1}" ${equipmentInventoryPage === 0 ? 'disabled' : ''}>上一頁</button><button class="button button--quiet button--small" data-action="equipment-page" data-page="${equipmentInventoryPage + 1}" ${equipmentInventoryPage + 1 >= pageCount ? 'disabled' : ''}>下一頁</button></div></div>`
    : '';
  return `${rows || '<p class="equipment-footnote">目前沒有可顯示的法器紀錄。</p>'}${pagination}`;
}

function nativePersonHistoryCenturyStart(person, currentYear) {
  const events = Array.isArray(person?.nativeHistoryEvents) ? person.nativeHistoryEvents : [];
  const archiveSequence = Number.isSafeInteger(person?.nativeHistoryLatestArchiveSequence)
    ? person.nativeHistoryLatestArchiveSequence : -1;
  let latestSequence = archiveSequence;
  let latestYear = archiveSequence >= 0 && Number.isSafeInteger(person.nativeHistoryLatestArchiveYear)
    ? person.nativeHistoryLatestArchiveYear : null;
  for (const [index, record] of events.entries()) {
    const sequence = Number.isSafeInteger(record?.nativeHistorySequence)
      ? record.nativeHistorySequence
      : archiveSequence >= 0 ? archiveSequence + 1 + index : index;
    if (sequence < latestSequence) continue;
    latestSequence = sequence;
    latestYear = record?.nativeYearKnown === true && Number.isSafeInteger(record.nativeYear)
      ? record.nativeYear : null;
  }
  const year = Number.isSafeInteger(latestYear) ? latestYear : currentYear;
  return Math.floor(year / 100) * 100;
}

function nativePersonHistoryRecordYear(record) {
  if (record?.nativeYearKnown === true) {
    return Number.isSafeInteger(record.nativeYear)
      && record.nativeYear >= -0x80000000 && record.nativeYear <= 0x7fffffff
      ? record.nativeYear : null;
  }
  if (record?.nativeYearKnown !== undefined && record.nativeYearKnown !== false) return null;
  if (record?.nativeYear !== undefined && record.nativeYear !== null) return null;
  const match = typeof record?.season === 'string'
    ? record.season.match(/^\s*第\s*(-?\d+)\s*年/)
    : null;
  if (!match) return null;
  const year = Number(match[1]);
  return Number.isSafeInteger(year) && year >= -0x80000000 && year <= 0x7fffffff
    ? year : null;
}

function discipleDetail(person) {
  if (!person) return '<section class="panel empty-panel">選擇一位弟子，查看修為與裝備。</section>';
  const isNativeInt32 = (value) => Number.isInteger(value)
    && value >= -0x80000000 && value <= 0x7fffffff;
  const importedTagsKnown = !person.nativeImportedRecord
    || (Array.isArray(person.nativeImportedRecord.tags)
      && person.nativeImportedRecord.tags.every(isNativeInt32));
  const nativeTagsIncomplete = person.nativeTagsKnown === false || !importedTagsKnown
    || !Array.isArray(person.tags) || !person.tags.every(isNativeInt32);
  const threshold = expThreshold(game, person);
  const gears = getGears(game, person);
  const treatment = getTreatmentPreview(game, person.id);
  const exploration = calculateNativeExplorationEfficiency(game, person);
  const workEfficiencyRows = [
    { type: 3, label: '種植效率' },
    { type: 4, label: '採礦效率' },
    { type: 5, label: '煉丹效率' },
    { type: 6, label: '煉器效率' },
  ].map(({ type, label }) => {
    const result = calculateNativeWorkEfficiency(game, person, type);
    return `<div class="detail-current detail-current--work-rate" data-native-work="${type}"><span><i class="field-dot"></i> ${label} <small>(原生 _work[${type}])</small></span><b>${result ? `${fmtNativeRate(result.efficiency)}%${result.estimated ? '・估算' : ''}` : '未能計算'}</b></div>`;
  }).join('');
  const canManage = person.alive && !person.leave;
  const washPillCount = pillInventoryCount(game, 10);
  const longevityPillCount = getNativeDrugCount(game, NATIVE_LONGEVITY_PILL_INDEX);
  const longevityPillInventoryKnown = isNativeDrugInventoryKnown(game);
  const currentAge = getNativeKnownAge(person);
  const maximumAge = nativeMaximumAgeForDisciple(person);
  const washPillDataReady = canUseNativeWashPill(person);
  const nativeFriends = person.nativeRelationshipsKnown
    ? person.friends.map((id) => getDisciple(game, id)?.name).filter(Boolean)
    : null;
  const guestEventCountdownLabel = person.eventNum === 60
    ? '・客卿身份轉變'
    : person.eventNum === NATIVE_ADDAY_GUEST_FOLLOWUP_EVENT
    ? '・恩人配對'
    : person.eventNum === 57 ? '・客卿後續選擇'
    : person.eventNum === 56 ? '・客卿受陷害'
    : person.eventNum === 63 ? '・訪客後續' : '・到期效果待解析';
  const knownGuestEvent60GateMiss = person.guest && person.eventNum === 60 && person.eventTime === 0
    && Number.isInteger(person.enemy0) && person.enemy0 !== -1;
  const knownGuestEvent57GateMiss = person.guest && person.eventNum === 57 && person.eventTime === 0
    && Number.isInteger(person.fami) && person.fami !== 7;
  const knownGuestEvent56Resolved = person.guest && person.eventNum === 56 && person.eventTime === 0
    && person.nativeGuestEvent56Resolved === true;
  const unresolvedGuestEventExpired = person.guest
    && NATIVE_ROOT_GUESTEVENT_UNRESOLVED_EVENT_IDS.includes(person.eventNum)
    && person.eventTime === 0 && !knownGuestEvent60GateMiss && !knownGuestEvent57GateMiss
    && !knownGuestEvent56Resolved;
  const guestEventCountdown = person.guest && nativeGuestFollowupEventIds.has(person.eventNum)
    && Number.isInteger(person.eventTime) && (person.eventTime > 0 || unresolvedGuestEventExpired || knownGuestEvent60GateMiss || knownGuestEvent57GateMiss || knownGuestEvent56Resolved)
    ? `<div class="detail-current"><span><i class="field-dot field-dot--gold"></i> 原生事件 ${person.eventNum}${guestEventCountdownLabel}</span><span>${knownGuestEvent60GateMiss ? '已到期・仍有仇敵，分支停止' : knownGuestEvent57GateMiss ? '已到期・七家門派條件未達，後續分支停止' : knownGuestEvent56Resolved ? '已到期・事件分支已處理' : unresolvedGuestEventExpired ? '已到期・效果待解析' : `倒數 ${fmt(person.eventTime)} 次旬推演`}</span></div>`
    : '';
  const nativeGuestResolution = [...(person.nativeHistoryEvents ?? [])].reverse()
    .find(({ eventId }) => Object.values(NATIVE_ADDAY_GUEST_RESOLUTION_EVENTS).includes(eventId));
  const nativeGuestResolutionText = person.eventTime > 0
    ? `eventtime ${fmt(person.eventTime)}・原生倒數中`
    : nativeGuestResolution?.eventId === NATIVE_ADDAY_GUEST_RESOLUTION_EVENTS.sourceDead
      ? '來源已亡・心境 -10・原生記事 571'
      : nativeGuestResolution?.eventId === NATIVE_ADDAY_GUEST_RESOLUTION_EVENTS.sourceDeparted
        ? '來源已離宗・心境 -10・原生記事 572'
        : nativeGuestResolution?.eventId === NATIVE_ADDAY_GUEST_RESOLUTION_EVENTS.sourcePresent
          ? '來源仍在本門・原生記事 567'
          : !getDisciple(game, person.par0)
            ? 'eventtime 0・查無建立者，仍保留離宗狀態'
            : `eventtime 0・來源已匹配，記事資料未完整`;
  const nativeGuestCreationEvent = person.guest && person.eventNum === 567
    ? `<div class="detail-current"><span><i class="field-dot field-dot--gold"></i> 原生訪客事件 567</span><span>${nativeGuestResolutionText}</span></div>`
    : '';
  const latestWrittenBook = [...(person.nativeHistoryEvents ?? [])].reverse()
    .find(({ eventId }) => eventId === NATIVE_BOOK_WRITTEN_EVENT);
  const writtenBookName = latestWrittenBook
    ? game.techniques.find((book) => book.id === latestWrittenBook.bookId)?.name ?? `典籍 #${latestWrittenBook.bookId}`
    : null;
  const nativeBookWritingEvent = latestWrittenBook
    ? `<div class="detail-current" data-native-written-book="${latestWrittenBook.bookId}"><span><i class="field-dot field-dot--gold"></i> 撰寫了</span><span>${escapeHtml(writtenBookName)}</span></div>`
    : '';
  const currentNativeYear = Number.isSafeInteger(game.nativeSaveMaps?.ints?.year)
    ? game.nativeSaveMaps.ints.year
    : Number.isSafeInteger(game.nativeYearCache) ? game.nativeYearCache : game.year;
  const nativeHistoryCenturyStart = nativePersonHistoryCenturyStart(person, currentNativeYear);
  const nativePersonalHistory = [...(person.nativeHistoryEvents ?? [])]
    // root.showinfohis filters every row into the latest source year's century.
    // Keep undated rows in the raw archive, but don't leak them into this view.
    .filter((record) => {
      const year = nativePersonHistoryRecordYear(record);
      return year !== null && year >= nativeHistoryCenturyStart
        && year < nativeHistoryCenturyStart + 100;
    })
    .map((record) => nativePersonHistoryDisplay(record, {
      people: game.disciples,
      legacies: game.nativeLegacyRecords ?? [],
      books: game.techniques,
      equipment: game.equipment,
      sectName: game.sectName,
      rng: nativeUnityRandom,
    }))
    .filter(Boolean);
  if (nativePersonalHistory.some((entry) => entry.equipmentNameSource === 'native-equip-initname')) {
    void persistGame(game);
  }
  const nativePersonalHistoryDisplay = nativePersonalHistory.length
    ? `<div class="native-person-history" aria-label="已還原的原生個人記事">${nativePersonalHistory.map((entry) => {
      const yearSourceLabel = entry.yearSource === 'native-root-ints-year-cache'
        ? '年份取自原生快取'
        : entry.yearSource === 'prototype-calendar-captured-at-event'
          ? '年份取自本機事件日'
          : '年份未知';
      return `<article class="native-person-history__entry" data-native-person-history="${entry.eventId}"><div><b>原生事件 ${entry.eventId}</b><code>${escapeHtml(entry.resourceKey)}</code></div><p>${renderNativeHistorySegments(entry, { wrapPlainSegments: false })}</p><small>事件日・${escapeHtml(entry.capturedSeason || '日期未知')}；${yearSourceLabel}</small></article>`;
    }).join('')}</div>`
    : '';
  const nativeLegacyIdKnown = person.nativeLegacyIdKnown !== false
    && Number.isInteger(person.nativeLegacyId);
  const nativeLegacyRecord = nativeLegacyIdKnown && person.nativeLegacyId >= 0
    ? game.nativeLegacyRecords?.find((record) => record?.id === person.nativeLegacyId)
    : null;
  const nativeLegacyNameResult = nativeLegacyRecord
    ? resolveNativeLegacyName(nativeLegacyRecord)
    : null;
  const nativeLegacyName = nativeLegacyRecord
    ? nativeLegacyNameResult?.name ?? `記錄 #${person.nativeLegacyId}（名稱條件未完整）`
    : nativeLegacyIdKnown && person.nativeLegacyId >= 0
      ? `記錄 #${person.nativeLegacyId}（未匯入）`
      : '';
  const nativeLegacyDisplay = nativeLegacyIdKnown && person.nativeLegacyId >= 0
    ? `<div class="detail-current" data-native-legacy-name="${person.nativeLegacyId}"><span><i class="field-dot field-dot--gold"></i> 原生傳承</span><span>${escapeHtml(nativeLegacyName)}</span></div>`
    : '';
  const personStatus = person.guest && person.eventNum === 567 && person.leave
    ? '待處理訪客事件'
    : person.leave ? '已逐出師門' : person.guest ? '客卿' : '宗門弟子';
  const protectionPopulationCap = getNativeProtectionPopulationCap(person);
  return `<section class="panel disciple-detail"><div class="disciple-detail__top"><div class="disciple-detail__portrait">${avatarHtml(person, 'portrait', { fami: Number.isInteger(person.fami) ? person.fami : 1 })}</div><div><span class="eyebrow">${escapeHtml(personStatus)}</span><h2>${escapeHtml(person.name)}</h2><p>${escapeHtml(person.linggen)}・${escapeHtml(realmName(person))} ${escapeHtml(layerName(person))}</p><div class="trait-list">${person.tags.map((tag) => `<span class="trait-chip" title="${escapeHtml(TRAITS[tag]?.description ?? '')}">${escapeHtml(TRAITS[tag]?.name ?? `特質 ${tag}`)}</span>`).join('')}${nativeTagsIncomplete ? '<span class="trait-chip" title="原生特質清單缺漏或含有無法解析的值；下方只列出可解析項目。">特質清單不完整</span>' : ''}${person.legacy.map((item) => `<span class="trait-chip trait-chip--legacy">承接・${escapeHtml(item.from)}</span>`).join('')}</div></div></div>
    <div class="detail-stats"><div><small>當前修為</small><b>${fmt(person.exp)} <i>/ ${expThresholdLabel(threshold)}</i></b></div><div><small>突破機率</small><b>${Math.round(breakthroughRate(game, person).rate)}<i>%${breakthroughRate(game, person).estimated ? '・估算' : ''}</i></b></div><div><small>目前武力</small><b>${fmt(treatment.currentAttack)}<i> / ${fmt(treatment.maxAttack)}</i></b></div><div><small>還春丹</small><b>${fmt(treatment.inventory)}<i> 枚</i></b></div></div>
    <div class="detail-current" data-native-age><span><i class="field-dot field-dot--gold"></i> 壽元</span><span>${currentAge === null ? '未知' : `${fmt(currentAge)} 歲`} / 上限 ${maximumAge === null ? '未知' : `${fmt(maximumAge)} 歲`}</span></div>
    ${protectionPopulationCap === null ? '' : `<div class="detail-current" data-native-protection-capacity="${protectionPopulationCap}"><span><i class="field-dot field-dot--gold"></i> 庇護人數上限</span><span>${fmt(protectionPopulationCap)} 人</span></div>`}
    ${nativeGuestCreationEvent}
    ${guestEventCountdown}
    ${nativeBookWritingEvent}
    ${nativePersonalHistoryDisplay}
    ${nativeLegacyDisplay}
    ${equippedSoulProgressRow(gears)}
    <div class="detail-current" data-native-work="2"><span><i class="field-dot field-dot--gold"></i> 秘境探索效率 <small>(原生 _work[2])</small></span><b>${exploration ? `${fmtNativeRate(exploration.efficiency)}%${exploration.estimated ? '・估算' : ''}` : '未能計算'}</b></div>
    <div class="native-work-rates"><div class="native-work-rates__heading"><b>個人職務效率</b><small>原生 _work[3]–[6]</small></div>${workEfficiencyRows}<p>效率數值已按弟子效果、宗門效果與已確認特質加成計算；職位名額彙整、旬數與實際產量仍未完全還原。</p></div>
    ${canManage ? `<div class="treatment-control"><button class="button button--quiet button--small" data-action="heal-person" data-id="${person.id}" ${treatment.available ? '' : 'disabled'}>治療 <span>✚</span></button><small>每枚恢復 ${fmt(treatment.healPerPill)} 點武力${treatment.available ? `；預計恢復 ${fmt(treatment.restored)} 點，消耗 ${fmt(treatment.pillsUsed)} 枚` : ''}<br />武力上限${treatment.nativeFormulaAvailable ? '依原生欄位計算' : '沿用舊存檔估值'}；療傷規則依原生方法還原。</small></div>
    <div class="treatment-control"><button class="button button--quiet button--small" data-action="wash-root" data-id="${person.id}" ${washPillDataReady && washPillCount > 0 ? '' : 'disabled'}>服用洗髓丹 <span>● ${fmt(washPillCount)}</span></button><small>${washPillDataReady ? '洗去末位靈根並降低一階；單靈根不可使用。' : '需完整且一致的數值靈根等級與八格原生靈根旗標。'}</small></div>
    <div class="treatment-control"><button class="button button--quiet button--small" data-action="use-longevity-pill" data-id="${person.id}" ${longevityPillInventoryKnown ? '' : 'disabled'}>使用仙靈延壽丹 <span>◇ ${longevityPillInventoryKnown ? fmt(longevityPillCount) : '未知'}</span></button><small>${longevityPillInventoryKnown ? `每枚增加壽元上限 ${fmt(100)} 年。` : '原生存檔未包含帳戶藥品庫存；目前無法判斷是否持有。'}</small></div>
    <div class="detail-fields">${equipmentSelect(person)}</div>` : '<div class="detail-current"><span>此人已離開門中，不再參與修行與職務。</span><span>法器已解除所屬，不能再用於門中。</span></div>'}
    <div class="detail-current"><span><i class="field-dot field-dot--gold"></i> ${gears.length ? `佩戴 ${gears.map((gear) => escapeHtml(gear.name)).join('、')}` : '尚未裝備法器'}</span><span><i class="field-dot"></i> 原作功法按條件加成全宗門；效果資料仍在還原</span></div>
    ${nativeFriends ? `<div class="detail-current"><span><i class="field-dot"></i> 原生好友</span><span>${nativeFriends.length ? nativeFriends.map(escapeHtml).join('、') : '目前沒有好友'}</span></div>` : ''}
    ${canManage ? `<button class="button button--quiet button--wide" data-action="expel-person" data-id="${person.id}" hidden>逐出師門 <span>×</span></button>` : ''}
    <button class="button button--gold button--wide" data-action="focus-breakthrough" data-id="${person.id}">查看破境推演 <span>→</span></button></section>`;
}

const ROSTER_PAGE_SIZE = 50;

function rosterPageControl(listName, page, count) {
  const pageCount = Math.ceil(count / ROSTER_PAGE_SIZE);
  if (pageCount <= 1) return '';
  return `<div class="roster-pagination"><span>第 ${page + 1} / ${pageCount} 頁・共 ${count} 人</span><div><button class="button button--quiet button--small" data-action="roster-page" data-roster="${listName}" data-page="${page - 1}" ${page === 0 ? 'disabled' : ''}>上一頁</button><button class="button button--quiet button--small" data-action="roster-page" data-roster="${listName}" data-page="${page + 1}" ${page + 1 >= pageCount ? 'disabled' : ''}>下一頁</button></div></div>`;
}

function disciplesPage() {
  const person = getDisciple(game, selectedId) ?? game.disciples[0];
  const active = game.disciples.filter((p) => p.alive && !p.leave);
  const departed = game.disciples.filter((p) => p.alive && p.leave);
  const activePageCount = Math.max(1, Math.ceil(active.length / ROSTER_PAGE_SIZE));
  const departedPageCount = Math.max(1, Math.ceil(departed.length / ROSTER_PAGE_SIZE));
  activeRosterPage = Math.min(activeRosterPage, activePageCount - 1);
  departedRosterPage = Math.min(departedRosterPage, departedPageCount - 1);
  const activeRows = active.slice(activeRosterPage * ROSTER_PAGE_SIZE, (activeRosterPage + 1) * ROSTER_PAGE_SIZE);
  const departedRows = departed.slice(departedRosterPage * ROSTER_PAGE_SIZE, (departedRosterPage + 1) * ROSTER_PAGE_SIZE);
  return `<div class="page-stack"><div class="page-title"><div><span class="eyebrow">宗門人物</span><h1>弟子名冊</h1><p>觀察根骨與修行進度，調整弟子的法器與心法。</p></div><div class="page-title__actions"><div class="page-title__badge"><span>在冊弟子</span><b>${active.length}<i> 位</i></b></div><button class="button button--quiet button--small" data-action="native-person-palette-open">建立人物色票 <span>◉</span></button>${nativeArchiveOpenButton('deadPeople', '原生逝者名冊')}</div></div>${sectMasterPanel()}<div class="people-grid"><div class="page-stack"><section class="panel roster-panel"><div class="panel-heading"><div><span class="eyebrow">外門與內門</span><h2>門下弟子</h2></div><span class="soft-count">${active.length} 人</span></div><div class="disciple-list">${activeRows.map((p) => discipleCard(p, p.id === person?.id)).join('')}</div>${rosterPageControl('active', activeRosterPage, active.length)}</section>${departed.length ? `<section class="panel roster-panel"><div class="panel-heading"><div><span class="eyebrow">離宗名錄</span><h2>已逐出師門</h2></div><span class="soft-count">${departed.length} 人</span></div><div class="disciple-list">${departedRows.map((p) => discipleCard(p, p.id === person?.id)).join('')}</div>${rosterPageControl('departed', departedRosterPage, departed.length)}</section>` : ''}</div><div class="detail-column">${discipleDetail(person)}${ratePanel(person)}</div></div></div>`;
}

function nativePersonPaletteSwatches(kind, label) {
  const key = NATIVE_PERSON_COLOR_SAVE_KEYS[kind];
  const selected = nativeSavedPersonColor(kind, game.nativeSaveMaps);
  return `<section class="panel native-person-palette-group"><div class="panel-heading"><div><span class="eyebrow">${label}</span><h2>${label}</h2><p>原生存檔鍵 ${key}・色票索引 ${selected.index}</p></div><span class="native-person-palette-preview" style="--swatch-color:${selected.hex}" aria-label="目前${label}色票"></span></div><div class="native-person-palette-grid" role="group" aria-label="選擇${label}">${NATIVE_PERSON_COLOR_PALETTES[kind].map((rgba, index) => {
    const hex = `#${rgba.slice(0, 3).map((channel) => channel.toString(16).padStart(2, '0')).join('')}`;
    return `<button class="native-person-swatch ${selected.index === index ? 'is-selected' : ''}" style="--swatch-color:${hex}" data-action="native-person-palette-select" data-kind="${kind}" data-index="${index}" aria-label="${label}色票 ${index + 1} ${hex}" aria-pressed="${selected.index === index}" title="${hex}"><span></span><small>${index}</small></button>`;
  }).join('')}</div></section>`;
}

function nativePersonPalettePreview() {
  const person = getDisciple(game, selectedId)
    ?? game.disciples.find((candidate) => Array.isArray(candidate.nativeAppearance));
  if (!Array.isArray(person?.nativeAppearance)) {
    return `<section class="panel native-person-palette-live-preview"><div><span class="eyebrow">即時肖像預覽</span><h2>目前沒有可預覽的原生臉型</h2><p>選取含 22 槽外觀向量的弟子後，這裡會依原生膚色與瞳色槽位呈現預覽。</p></div></section>`;
  }
  try {
    const previewAppearance = ['bodycolor', 'eyecolor'].reduce((appearance, kind) => {
      const { index } = nativeSavedPersonColor(kind, game.nativeSaveMaps);
      return nativePersonAppearanceWithColorPalette(kind, appearance, index);
    }, person.nativeAppearance);
    const previewPerson = { ...person, nativeAppearance: previewAppearance };
    const face = nativePersonFaceLayers(previewAppearance, person.age);
    return `<section class="panel native-person-palette-live-preview" data-preview-bodycolor-index="${face.paletteIndices.bodycolor}" data-preview-eyecolor-index="${face.paletteIndices.eyecolor}"><div><span class="eyebrow">即時肖像預覽</span><h2>${escapeHtml(person.name)}</h2><p>預覽同一張臉套用目前色票；此預覽不會改動弟子外觀。</p></div>${avatarHtml(previewPerson, 'portrait')}</section>`;
  } catch {
    return `<section class="panel native-person-palette-live-preview"><div><span class="eyebrow">即時肖像預覽</span><h2>目前臉型資料無法預覽</h2><p>此弟子的外觀向量不符合已還原的 22 槽格式。</p></div></section>`;
  }
}

function nativePersonPalettePage() {
  return `<div class="page-stack"><div class="page-title"><div><span class="eyebrow">建立人物・原生色票</span><h1>膚色與瞳色</h1><p>重現 root.showcreatface 的色票選擇與臉部預覽。</p></div><button class="button button--quiet" data-action="native-person-palette-close">返回名冊 <span>↩</span></button></div><div class="native-person-palette-layout"><div class="native-person-palette-groups">${nativePersonPaletteSwatches('bodycolor', '膚色')}${nativePersonPaletteSwatches('eyecolor', '瞳色')}</div>${nativePersonPalettePreview()}</div><p class="prototype-note"><span>i</span>選擇會保存至原生整數鍵 ints.bdc／ints.ec，並以外觀向量第 10–12 槽（膚色）與第 13–15 槽（瞳色）更新臨時預覽；不會改動弟子存檔。</p></div>`;
}

function nativeArchiveOpenButton(view, label) {
  return `<button class="button button--quiet button--small" data-action="native-archive-open" data-view="${view}">${escapeHtml(label)} <span>→</span></button>`;
}

function pillRecipesPanel() {
  const recipes = PILL_CATALOG.map((pill) => {
    const recipe = getPillRecipe(pill.id);
    const check = canCraftPill(game, pill.id);
    const costs = recipe.costs.map(({ resourceId, amount }) => `${nativeResourceLabel(resourceId)} ×${fmt(amount)}`).join(' ・ ');
    return `<article class="pill-recipe"><div class="pill-recipe__heading"><span class="craft-symbol">●</span><div><b>${escapeHtml(pill.name)}</b><small>丹藥 ${pill.id}・庫存 ${fmt(pillInventoryCount(game, pill.id))}</small></div></div><p>${escapeHtml(pill.description)}</p><small class="pill-recipe__cost">配方消耗：${escapeHtml(costs || '無')}</small><button class="button button--quiet button--small" data-action="craft-pill" data-pill="${pill.id}" ${check.ok ? '' : 'disabled'}>依原生丹方煉製 <span>→</span></button></article>`;
  }).join('');
  return `<section class="panel pill-recipes-panel"><div class="panel-heading"><div><span class="eyebrow">丹鼎峰・原生配方</span><h2>丹藥與丹方</h2><p>名稱、用途與成本取自原生語系及 dns.dancost／danunlock；未解析的資源維持原始編號。</p></div><span class="soft-count">庫存 ${fmt(game.resources.pills)} 枚</span></div><div class="pill-recipe-list">${recipes}</div></section>`;
}

function equipmentRecipesPanel() {
  const recipes = NATIVE_EQUIPMENT_LEVELS.map((level) => {
    const recipe = getEquipmentRecipe(level);
    const check = canCraftEquipment(game, level);
    const costs = recipe.costs.map(({ resourceId, amount }) => `${nativeResourceLabel(resourceId)} ×${fmt(amount)}`).join(' ・ ');
    return `<article class="pill-recipe equipment-recipe"><div class="pill-recipe__heading"><span class="craft-symbol craft-symbol--jade">⬡</span><div><b>煉器階序 ${level}</b><small>原生 equipcost／equipunlock</small></div></div><p>依此階序支付原生配方，隨機打造髮冠、衣甲、鞋履、佩飾或武器。</p><small class="pill-recipe__cost">配方消耗：${escapeHtml(costs || '無')}</small><button class="button button--quiet button--small" data-action="craft-gear" data-level="${level}" ${check.ok ? '' : 'disabled'}>打造隨機法器 <span>→</span></button></article>`;
  }).join('');
  return `<section class="panel pill-recipes-panel equipment-recipes-panel"><div class="panel-heading"><div><span class="eyebrow">百器峰・原生配方</span><h2>法器打造</h2><p>八階成本、五大類別、繁中子類名稱及效果生成表已接入；Unity 隨機狀態與原生完整命名仍待比對。</p></div></div><div class="pill-recipe-list equipment-recipe-list">${recipes}</div></section>`;
}

const NATIVE_EQUIPMENT_LEVELS = Array.from({ length: 8 }, (_, level) => level);

function guardFormationPanel() {
  const formation = getGuardFormation(game);
  const upgrade = getGuardFormationUpgradePreview(game);
  const repair = getGuardFormationRepairPreview(game);
  const costText = (costs) => costs.map(({ resourceId, amount }) => `${nativeResourceLabel(resourceId)} ×${fmt(amount)}`).join('・') || '無';
  const missingText = (costs) => costs.map(({ resourceId, amount }) => `${nativeResourceLabel(resourceId)} 尚缺 ${fmt(amount)}`).join('・');
  const upgradeLabel = upgrade.atMax ? '已達最高階' : `升級至第 ${upgrade.nextLevel} 階`;
  const repairLabel = repair.missingDefense === 0
    ? '防禦已滿'
    : repair.repairAmount > 0
      ? `修復 ${fmt(repair.repairAmount)} 點・${fmt(repair.repairAmount)} 枚靈石`
      : '需要至少 1 枚靈石';
  const fightTargets = NATIVE_GAME_TABLES.fightatk.map((attack, index) => `<label class="native-fight-target"><input type="checkbox" data-native-fight-target="${index}" ${game.nativeFightTargets?.[index] === true ? 'checked' : ''}><span><b>fighttar${index}</b><small>fightatk ${fmt(attack)}</small></span></label>`).join('');
  const targetStateNote = Array.isArray(game.nativeFightTargets)
    ? '新局依 root.varinit 的空旗標表視為全關閉。'
    : '此舊存檔沒有目標旗標；第一次切換會建立本機設定，其餘目標先視為關閉。';
  return `<section class="panel guard-formation-panel"><div class="panel-heading"><div><span class="eyebrow">山門防禦・原生 protdef／protcost</span><h2>護山大陣</h2><p>逐階提升防禦上限；每消耗 1 枚靈石可修復 1 點防禦。</p></div><span class="soft-count">第 ${formation.level} 階</span></div>
    <div class="detail-stats"><div><small>目前防禦</small><b>${fmt(formation.defense)} <i>/ ${fmt(formation.maxDefense)}</i></b></div><div><small>待修復</small><b>${fmt(formation.missingDefense)}<i> 點</i></b></div><div><small>可用靈石</small><b>${fmt(repair.availableStones)}<i> 枚</i></b></div></div>
    <div class="guard-formation-panel__actions"><div><small>下一階原生消耗：${escapeHtml(costText(upgrade.costs))}</small>${upgrade.missing.length ? `<small class="job-card__manager-status is-unassigned">${escapeHtml(missingText(upgrade.missing))}</small>` : ''}<button class="button button--quiet button--small" data-action="upgrade-guard" ${upgrade.ok ? '' : 'disabled'}>${upgradeLabel} <span>↑</span></button></div><div><small>修復消耗：每點防禦 1 枚靈石，最多修復 ${fmt(repair.missingDefense)} 點</small><button class="button button--gold button--small" data-action="repair-guard" ${repair.ok ? '' : 'disabled'}>${repairLabel} <span>✚</span></button></div></div>
    <div class="native-fight-targets"><div><b>魔修來襲目標</b><small>原版僅在年末（每 36 旬）進入遭遇抽樣，再檢查 Random.value &lt; 1/3600；攻擊值採 fightatk × 0.25。</small></div><div class="native-fight-targets__grid">${fightTargets}</div><small class="job-card__native-rule">${targetStateNote} 原型依目前旬數套用年末閘門。類型 0 的原生浮點損失已模擬，但尚未對應到畫面庫存；Unity 隨機序列、原始存檔時間與實際計時仍待比對。</small></div>
    <small class="job-card__native-rule">護山大陣缺省等級與防禦依原生整數字典的缺鍵回傳值初始化為 0；超出已解析名稱範圍的原生資源標籤依原畫面留白。</small></section>`;
}

function peakMasterPanel() {
  const nativeIntMap = game.nativeSaveMaps?.ints;
  const usesNativeWorkBossKeys = nativeIntMap !== null && typeof nativeIntMap === 'object' && !Array.isArray(nativeIntMap);
  const rows = NATIVE_PEAK_MASTER_CODES.map((nativeJob) => {
    const role = getNativeJobRole(nativeJob);
    const master = getPeakMaster(game, nativeJob);
    const options = game.disciples
      .filter((person) => person.alive && !person.leave
        && (!usesNativeWorkBossKeys || (Number.isSafeInteger(person.nativeJob) && person.nativeJob >= 1)))
      .map((person) => `<option value="${person.id}" ${master?.id === person.id ? 'selected' : ''}>${escapeHtml(person.name)}${person.guest ? '・客卿' : ''}</option>`)
      .join('');
    return `<div class="peak-master-row"><label class="job-card__manager"><span>${escapeHtml(role.title)}</span><select class="select-control" data-peak-master="${nativeJob}" aria-label="${escapeHtml(role.title)}"><option value="" ${master ? '' : 'selected'}>尚未任命</option>${options}</select></label><small>${master ? `峰主：${escapeHtml(master.name)}・原生職務碼 ${nativeJob}` : `尚未任命・原生職務碼 ${nativeJob}`}</small></div>`;
  }).join('');
  const note = usesNativeWorkBossKeys
    ? '原生存檔中，各峰任命同時寫入 work2boss–work6boss，候選依 showchoosejob 的 _job ≥ 1 條件篩選；可解析的逐槽 speed 會隨任命更新。'
    : '五個峰主職稱與職務碼已確認。新局原型只保存本機任命；原生存檔鍵尚未載入。';
  return `<section class="panel peak-master-panel"><div class="panel-heading"><div><span class="eyebrow">五峰職銜・原生職務碼 2–6</span><h2>任命各峰峰主</h2><p>${note} 峰主對旬產量的其他影響仍未從原生結算路徑證實。</p></div></div><div class="peak-master-grid">${rows}</div></section>`;
}

function sectMasterPanel() {
  const currentMaster = getDisciple(game, game.sectMasterId);
  const candidates = game.disciples.filter((person) => {
    const age = getNativeKnownAge(person);
    return person.alive && !person.leave && !person.fly && !person.guest && !person.isPet
      && !person.onevent && Number.isFinite(age) && age >= 15;
  });
  const options = candidates.map((person) => `<option value="${person.id}" ${person.id === currentMaster?.id ? 'selected' : ''}>${escapeHtml(person.name)}・${escapeHtml(getNativeJobRole(person.nativeJob)?.title ?? '職務未解析')}</option>`).join('');
  const usesNativeMap = game.nativeSaveMaps?.ints !== null
    && typeof game.nativeSaveMaps?.ints === 'object'
    && !Array.isArray(game.nativeSaveMaps?.ints);
  const currentRole = currentMaster ? getNativeJobRole(currentMaster.nativeJob)?.title ?? '職務未解析' : '未解析';
  return `<section class="panel sect-master-panel"><div class="panel-heading"><div><span class="eyebrow">掌門交接</span><h2>掌門交接</h2><p>${usesNativeMap ? '交接會更新掌門、原任職務與宗門記事。' : '交接會更新掌門與職務；尚未載入可比對的原作存檔。'} 本機候選需在籍、可行動且年滿 15 歲；完整候選名冊規則、後續事件與原畫面仍待還原。</p></div><span class="soft-count">${escapeHtml(currentMaster?.name ?? '掌門未解析')}・${escapeHtml(currentRole)}</span></div><label class="job-card__manager sect-master-panel__select"><span>新任掌門</span><select class="select-control" data-sect-master aria-label="選擇新任掌門">${options}</select></label><small class="job-card__native-rule">人物選項會標示掌門；原作選單外觀仍待比對。</small></section>`;
}

const WORK_TYPE_BY_JOB = Object.freeze({ herbs: 3, mining: 4, alchemy: 5, forge: 6 });

function assignmentJobOptions(person) {
  const currentRole = person.job === 'peak-master'
    ? `<option value="peak-master" selected disabled>峰主・${escapeHtml(getNativeJobRole(person.nativeJob)?.title ?? '職稱未知')}</option>`
    : '';
  return `${currentRole}${JOBS.map((job) => {
    const workType = WORK_TYPE_BY_JOB[job.id];
    if (!workType) return `<option value="${job.id}" ${person.job === job.id ? 'selected' : ''}>${job.icon} ${escapeHtml(job.name)}</option>`;
    const path = decodeNativeWorkRoleCode(person.nativeJob);
    const selectedSlot = path?.workType === workType ? path.targetIndex : 0;
    const expansion = getNativeWorkTargetSlotExpansion(game, workType);
    const slotCount = expansion?.count ?? 1;
    const slotIndices = new Set(Array.from({ length: slotCount }, (_, index) => index));
    if (person.job === job.id) slotIndices.add(selectedSlot);
    return [...slotIndices].sort((a, b) => a - b).map((slotIndex) => {
      const value = `${job.id}|${slotIndex}`;
      const selected = person.job === job.id && selectedSlot === slotIndex;
      return `<option value="${value}" ${selected ? 'selected' : ''}>${job.icon} ${escapeHtml(job.name)}・名冊槽 ${slotIndex}</option>`;
    }).join('');
  }).join('')}`;
}

function nativeResourceLedgerPanel() {
  const floats = game.nativeFloats;
  if (!floats || typeof floats !== 'object' || Array.isArray(floats)) return '';

  const groups = [
    { label: '靈草', keyPrefix: 'grass', resourceTypeStart: 2 },
    { label: '靈材', keyPrefix: 'rock', resourceTypeStart: 10 },
  ];
  const groupHtml = groups.map(({ label, keyPrefix, resourceTypeStart }) => {
    const items = Array.from({ length: 8 }, (_, index) => {
      const key = `${keyPrefix}${index}`;
      const value = Number.isFinite(floats[key]) ? floats[key] : 0;
      const resourceType = resourceTypeStart + index;
      const indicator = nativeResourceTrend(resourceType, floats);
      return `<div class="native-resource-ledger__item" data-native-resource-key="${key}" data-native-resource-type="${resourceType}"><span><b>${escapeHtml(nativeResourceLabel(resourceType))}</b><small>${key}</small><small class="native-resource-ledger__balance">本機帳本值 ${fmtNativeRate(value)}</small></span><strong data-native-resource-indicator="${indicator.state}">${indicator.text}</strong></div>`;
    }).join('');
    return `<section class="native-resource-ledger__group" aria-label="原生${label}庫存"><h3>${label}</h3><div class="native-resource-ledger__items">${items}</div></section>`;
  }).join('');

  return `<section class="panel native-resource-ledger"><div class="panel-heading"><div><span class="eyebrow">root.showlrect0・原生逐項指示</span><h2>靈草與靈材庫存狀態</h2><p>逐列顯示 grass0–7／rock0–7。箭頭按原生 speed 浮點帳本的正負回傳；名稱依原生索引與 g0–g7／r0–r7 語系表對應。</p></div></div><div class="native-resource-ledger__groups">${groupHtml}</div><small class="job-card__native-rule">root.grassspeeds／root.rockspeeds 讀取 grass{n}speed／rock{n}speed；本機餘額 grass{n}／rock{n}只作數值參考。缺少的 speed 鍵按原生 get_Item 規則成為零值並留白。原型只讀取匯入帳本；新局尚未建立這組原生字典時不顯示此面板。</small></section>`;
}

function nativeWorkPageGuidePanel() {
  const guide = NATIVE_WORK_PAGE_GUIDES[nativeWorkPageGuideIndex] ?? NATIVE_WORK_PAGE_GUIDES[0];
  const pages = NATIVE_WORK_PAGE_GUIDES.map((item) => `<button class="native-work-page-guides__tab ${item.index === guide.index ? 'is-selected' : ''}" data-action="native-work-page-guide" data-page-index="${item.index}" aria-pressed="${item.index === guide.index}" aria-controls="native-work-page-guide-content">${escapeHtml(item.title)}</button>`).join('');
  const fragments = guide.fragments.map((fragment) => `<span data-native-help-key="${escapeHtml(fragment.key)}">${escapeHtml(fragment.text)}</span>${fragment.dynamicValueAfter ? `<b class="native-work-page-guides__dynamic" aria-label="原生動態數值 ${escapeHtml(fragment.dynamicValueText)}">${escapeHtml(fragment.dynamicValueText)}</b>` : ''}`).join('');
  return `<section class="panel native-work-page-guides" aria-labelledby="native-work-page-guides-title"><div class="panel-heading"><div><span class="eyebrow">root.showcrect1title・原生頁面導覽</span><h2 id="native-work-page-guides-title">主頁標題與原生說明</h2><p>標題按頁面索引查找 w0–w7；固定說明取自原生 helpw 語系鍵，動態數值按 dns 靜態欄位還原。</p></div></div><nav class="native-work-page-guides__tabs" aria-label="原生主頁面">${pages}</nav><article class="native-work-page-guides__content" id="native-work-page-guide-content" data-native-page-index="${guide.index}"><div class="native-work-page-guides__heading"><span>頁面 ${guide.index}</span><h3>${escapeHtml(guide.title)}</h3></div><p>${fragments}</p></article><small class="job-card__native-rule">數值由目標版本 ARM64 指令與 dns 靜態欄位初始化資料映射，未使用原版執行畫面比對。此頁索引不代表 workunlock 建築列名稱或解鎖後效果。</small></section>`;
}

function productionPage() {
  const roleCount = (id) => game.disciples.filter((person) => person.alive && !person.leave && person.job === id).length;
  const nativeW2Deltas = getNativeW2LedgerDeltas(game);
  const hasNativeW2CountMap = game.nativeSaveMaps?.ints
    && typeof game.nativeSaveMaps.ints === 'object'
    && !Array.isArray(game.nativeSaveMaps.ints);
  const hasNativeWorkPicker = Boolean(hasNativeW2CountMap);
  const isNativeWorkPickerCandidate = (person) => person.alive && !person.leave
    && Number.isSafeInteger(person.nativeJob) && person.nativeJob >= 1;
  const nativeWorkDeltas = getNativeWorkLedgerDeltas(game);
  const hasNativeWorkLedger = game.nativeFloats && typeof game.nativeFloats === 'object' && !Array.isArray(game.nativeFloats);
  const nativeWorkshopPreviewGame = hasNativeWorkLedger ? {
    ...game,
    nativeFloats: {
      ...game.nativeFloats,
      grass0: (Number.isFinite(game.nativeFloats.grass0) ? game.nativeFloats.grass0 : 0) + nativeWorkDeltas.herbs,
      rock0: (Number.isFinite(game.nativeFloats.rock0) ? game.nativeFloats.rock0 : 0) + nativeWorkDeltas.ore,
    },
  } : game;
  const nativeWorkshopDeltas = getNativeWorkshopLedgerDeltas(nativeWorkshopPreviewGame);
  const nativeW2Disclosure = hasNativeWorkLedger && hasNativeW2CountMap
    ? `伏魔峰外門弟子每旬帶回靈石並庇護民眾。本旬按 ${nativeW2Deltas.count} 人的工作配置，增加 ${fmtNativeRate(nativeW2Deltas.moneyGain)} 靈石並庇護 ${fmtNativeRate(nativeW2Deltas.peopleGain)} 人。探索隊伍需在秘境頁另行指定；調整工作人數不會更換隊員。`
    : hasNativeWorkLedger
      ? '工作人數資料尚未載入，暫時無法預覽本旬收入與庇護人數。'
      : '尚無可用的工作帳本；開始營運後會在每旬結算時更新資源。';
  const nativeMainPeakUpgrade = getNativeMainPeakUpgrade(game);
  const mainPeakUpgradePanel = nativeMainPeakUpgrade.known
    ? `<section class="panel native-main-peak-upgrade" data-native-upgrade-key="${nativeMainPeakUpgrade.key}"><div class="panel-heading"><div><span class="eyebrow">主峰設施</span><h2>主峰等級</h2><p>目前第 ${fmtNativeRate(nativeMainPeakUpgrade.level)} 階・下一階費用 ${nativeMainPeakUpgrade.cost.toLocaleString('zh-TW')} 靈石・靈石餘額 ${fmtNativeRate(nativeMainPeakUpgrade.balance)}</p></div><button class="button button--gold button--small" data-action="upgrade-native-main-peak"${nativeMainPeakUpgrade.canUpgrade ? '' : ' disabled aria-disabled="true"'}>升級主峰・${nativeMainPeakUpgrade.cost.toLocaleString('zh-TW')} 靈石</button></div></section>`
    : `<section class="panel native-main-peak-upgrade" data-native-upgrade-key="work0lv"><div class="panel-heading"><div><span class="eyebrow">主峰設施</span><h2>主峰等級</h2><p>升級資料尚未載入。</p></div></div></section>`;
  const nativeGongdeFacilityPanels = NATIVE_GONGDE_FACILITIES.map((facility) => {
    const status = getNativeGongdeFacilityStatus(game, facility.index);
    const isSaleBonus = facility.index === 11;
    const facilityName = facility.name || `未命名設施 ${facility.key}`;
    const effectDescription = facility.description
      ? escapeHtml(facility.description)
      : '原生名稱與效果說明空白・係數 0%';
    const action = isSaleBonus ? 'upgrade-native-sale-bonus' : 'upgrade-native-gongde-facility';
    const actionAttribute = isSaleBonus ? '' : ` data-gongde-index="${facility.index}"`;
    const currentEffect = status.known
      ? isSaleBonus
        ? `素材賣價加成 +${fmtNativeRate(status.currentEffectPercent)}%`
        : `帳本推算效果 ${status.currentEffectPercent > 0 ? '+' : ''}${fmtNativeRate(status.currentEffectPercent)}%`
      : '原生效果狀態未知';
    const cacheEffect = status.known && !isSaleBonus
      ? `<small class="native-gongde-facility__cache">root.rooteffect 快取：${game.nativeRootEffectKnown && Number.isFinite(game.rootEffect?.[facility.index]) ? `${game.rootEffect[facility.index] > 0 ? '+' : ''}${fmtNativeRate(game.rootEffect[facility.index])}%` : '尚未確認'}；原生旬處理時刷新。</small>`
      : '';
    const button = status.known
      ? `<button class="button button--gold button--small" data-action="${action}"${actionAttribute}${status.canUpgrade ? '' : ' disabled aria-disabled="true"'}>升級${facilityName}・${fmtNativeRate(status.cost)} 功德</button>`
      : '';
    const unavailable = status.known ? '' : '<p>原生 sf 帳本未載入或等級值無法安全讀取；升級狀態未知。</p>';
    const effectText = status.known
      ? isSaleBonus
        ? `目前第 ${fmtNativeRate(status.level)} 階・素材賣價加成 +${fmtNativeRate(status.currentEffectPercent)}%・功德 ${fmtNativeRate(status.balance)}`
        : `${effectDescription}；目前第 ${fmtNativeRate(status.level)} 階・${currentEffect}・下一階 ${status.nextEffectPercent > 0 ? '+' : ''}${fmtNativeRate(status.nextEffectPercent)}%・功德 ${fmtNativeRate(status.balance)}`
      : effectDescription;
    const saleEffectDetail = isSaleBonus && status.known
      ? `<p>每升一階，素材賣出價格增加 ${fmtNativeRate(status.effectPercent)}%；下一階加成 +${fmtNativeRate(status.nextEffectPercent)}%。</p>`
      : '';
    const rule = isSaleBonus
      ? '原生回呼按目前等級呼叫 dns.gongdecost，先檢查並扣除 sf["gongde"]，再將 sf["gd11"] 加 1；此等級會直接影響百寶閣賣價。'
      : `原生 showcrect1 共用升級回呼按目前等級計算功德費用，扣除 sf["gongde"] 並將 sf["${facility.key}"] 加 1；gd0–gd10 的效果快取於下一次已處理旬更新。`;
    return `<section class="panel native-gongde-facility${isSaleBonus ? ' native-sale-bonus-upgrade' : ''}" data-native-upgrade-key="${facility.key}"><div class="panel-heading"><div><span class="eyebrow">root.&lt;showcrect1&gt;b__16・${facility.key}</span><h2>${facilityName}</h2><p>${effectText}</p></div>${button}</div>${saleEffectDetail}${unavailable}${cacheEffect}<small class="job-card__native-rule">${rule}</small></section>`;
  }).join('');
  const nativeSaleBonusUpgradePanel = `<section class="native-gongde-facilities" aria-label="原生功德設施">${nativeGongdeFacilityPanels}</section>`;
  const workBuildingRows = NATIVE_GAME_TABLES.workunlock.map((_, workIndex) => {
    const status = getNativeWorkBuildingUnlock(game, workIndex);
    const label = `work${workIndex}build`;
    const nativeTargetPage = workIndex >= 2 && workIndex <= 6 ? `work${workIndex}` : null;
    const sceneContent = NATIVE_WORKUNLOCK_SCENE_CONTENT[workIndex];
    const scope = nativeTargetPage ? `W${workIndex} 目標名冊` : sceneContent?.label ?? '工作類別未解析';
    const sceneSummary = sceneContent ? `・同索引場景文字：${sceneContent.items.join('、')}` : '';
    const detail = !status?.known
      ? `${scope}・原生帳本未載入・狀態未知`
      : status.built
        ? `${scope}・${label} 已營建`
        : `${scope}・${label}・${status.materialKey} 餘額 ${fmtNativeRate(status.balance)} / ${fmtNativeRate(status.cost)} 青玉`;
    const action = status?.known && !status.built
      ? `<button class="button button--quiet button--small" data-action="unlock-native-work-building" data-work-index="${workIndex}"${status.nativeUpdaterInteractable ? '' : ' disabled aria-disabled="true" title="青玉不足；原版 showcrect10 會停用按鈕"'}>營建・${fmtNativeRate(status.cost)} 青玉</button>`
      : '';
    const actionSlot = action ? `<div class="native-target-slot__unlock">${action}</div>` : '';
    const targetPageAttribute = nativeTargetPage ? ` data-native-target-page="${nativeTargetPage}"` : '';
    const sceneBlockAttribute = sceneContent ? ` data-native-scene-block="${workIndex}"` : '';
    return `<li class="native-target-slot" data-native-building-key="${label}"${targetPageAttribute}${sceneBlockAttribute}><span>${String(workIndex).padStart(2, '0')}</span><b>${label}</b><small>${escapeHtml(detail + sceneSummary)}</small>${actionSlot}</li>`;
  }).join('');
  const nativeWorkBuildingsPanel = `<section class="panel native-work-building-panel"><div class="panel-heading"><div><span class="eyebrow">原生 workunlock・八列</span><h2>工作解鎖列</h2><p>按 row index 消耗 rock0（青玉），設定 workNbuild／workNlv；2–6 列會以相同索引初始化並刷新 W2–W6 目標名冊。0、1、7 列已顯示同索引原生場景文字，但單一設施名稱與解鎖後效果仍未確認。</p></div></div><ol class="native-target-slot-list" aria-label="原生 workunlock 狀態">${workBuildingRows}</ol><small class="job-card__native-rule">原版 showcrect1 先把每列 bt 設為不可互動；mainloop0 呼叫 showcrect10 後，會按 workunlock 費用與資源餘額更新同一個 bt。原型依此停用不足額列並啟用足額列。交易回呼本身沒有餘額檢查；若被直接呼叫，仍會扣除全額且可能使 rock0 成為負數。</small></section>`;
  const targetSlotControl = (workType) => {
    const expansion = getNativeWorkTargetSlotExpansion(game, workType);
    if (!expansion) return '';
    const targetPrefix = `work${workType}tar`;
    const slots = Array.from({ length: expansion.count }, (_, index) => {
      const key = `${targetPrefix}${index}`;
      const targetValue = getNativeWorkTargetSelection(game, workType, index);
      const targetCatalog = NATIVE_WORK_TARGET_OPTIONS_BY_TYPE[workType]
        ?? Array.from({ length: NATIVE_GAME_TABLES.worklock[workType]?.length ?? 0 }, (_, optionIndex) => ({
          index: optionIndex,
          name: `原生目標值 ${optionIndex}（名稱未解析）`,
        }));
      const knownTarget = targetCatalog.find((option) => option.index === targetValue);
      const currentValueOutOfRange = targetValue !== null && !knownTarget;
      const maximumTargetValue = targetCatalog[targetCatalog.length - 1]?.index ?? 0;
      const label = knownTarget?.name ?? (currentValueOutOfRange
        ? `已存值 ${targetValue}`
        : targetValue === null ? '目標值未解析' : `原生目標值 ${targetValue}`);
      const detail = currentValueOutOfRange
        ? `${key}・存值 ${targetValue} 超出 0–${maximumTargetValue}`
        : workType === 2 && knownTarget
          ? `${key}・選取值 ${targetValue}`
          : knownTarget?.localizationKey
            ? `${key}・${knownTarget.localizationKey}・選取值 ${targetValue}`
            : `${key}・名稱未解析`;
      const selector = targetValue !== null
        ? `<div class="native-target-slot__stepper" role="group" aria-label="W${workType} 名冊槽 ${index} 目標選擇"><button class="button button--quiet button--small" type="button" data-action="adjust-native-work-target" data-native-work-target="${index}" data-work-type="${workType}" data-delta="-1" aria-label="W${workType} 名冊槽 ${index} 前一個目標">−</button><b>${escapeHtml(label)}</b><button class="button button--quiet button--small" type="button" data-action="adjust-native-work-target" data-native-work-target="${index}" data-work-type="${workType}" data-delta="1" aria-label="W${workType} 名冊槽 ${index} 下一個目標">＋</button></div>`
        : '';
      const materialUnlock = [3, 4].includes(workType) && knownTarget
        ? getNativeWorkMaterialUnlock(game, workType, targetValue)
        : null;
      const materialUnlockControl = materialUnlock?.known
        ? `<div class="native-target-slot__unlock"><small>${materialUnlock.unlocked
          ? `${materialUnlock.key} 已解鎖`
          : `${materialUnlock.key} 未解鎖・餘額 ${fmtNativeRate(materialUnlock.balance)} / 1`}</small>${!materialUnlock.unlocked && materialUnlock.canUnlock
            ? `<button class="button button--quiet button--small" data-action="unlock-native-work-material" data-work-type="${workType}" data-target-index="${targetValue}">解鎖（消耗 1）</button>`
            : ''}</div>`
        : materialUnlock
          ? '<small class="native-target-slot__unlock">原生旗標／浮點帳本未載入；解鎖狀態未知。</small>'
          : '';
      const w2Roles = workType === 2 ? getNativeW2SlotRoleAssignments(game, index) : null;
      const personNames = (candidates) => candidates.length === 0
        ? '沒有對應的 _job 碼'
        : candidates.map(({ name, id }) => escapeHtml(name || `#${id}`)).join('、');
      const nativeW2RoleSelect = (label, roleKind, deputySlotIndex, selectedId) => {
        if (!w2Roles?.known) return '';
        const options = [...w2Roles.pickerCandidates];
        const selectedPerson = selectedId === null || selectedId === undefined
          ? null
          : game.disciples.find((person) => person.id === selectedId) ?? null;
        if (selectedPerson && !options.some(({ id }) => id === selectedPerson.id)) {
          options.unshift({
            id: selectedPerson.id,
            name: selectedPerson.name,
            nativeJob: selectedPerson.nativeJob,
            roleTitle: getNativeJobRole(selectedPerson.nativeJob)?.title ?? '未解析職務',
            unavailable: true,
          });
        }
        return `<label class="native-w2-role-editor__field">${escapeHtml(label)}<select class="select-control native-target-slot__select" data-native-w2-role data-native-w2-role-slot="${index}" data-native-w2-role-kind="${roleKind}"${deputySlotIndex === null ? '' : ` data-native-w2-deputy-slot="${deputySlotIndex}"`} aria-label="W2 名冊槽 ${index} ${escapeHtml(label)}"><option value="" ${selectedId === null || selectedId === undefined ? 'selected' : ''}>未指派</option>${options.map((person) => `<option value="${person.id}" ${person.id === selectedId ? 'selected' : ''} ${person.unavailable ? 'disabled' : ''}>${escapeHtml(person.name || `#${person.id}`)}（${escapeHtml(person.roleTitle)}${person.unavailable ? '・目前存值' : ''}）</option>`).join('')}</select></label>`;
      };
      const nativeW2RoleSummary = w2Roles?.known
        ? `<small class="native-target-slot__roles" data-native-w2-role-slot="${index}">原生 _job 對應：隊長 ${personNames(w2Roles.captainCandidates)}；副手 ${w2Roles.deputySlotCount
          ? w2Roles.deputies.map(({ slotIndex: pIndex, candidates }) => `p${pIndex} ${personNames(candidates)}`).join('・')
          : '尚無 p 槽'}${w2Roles.extraDeputyRoleCodes.length
            ? `；超出 lv 的 _job 槽 ${w2Roles.extraDeputyRoleCodes.map(({ slotIndex: pIndex }) => `p${pIndex}`).join('、')}`
            : ''}。此處按工作名冊槽位解碼，與所選秘境值分開。</small>`
        : w2Roles
          ? '<small class="native-target-slot__roles">副手 lv 超出已還原的 0–10 槽範圍，未展開 _job 對應。</small>'
          : '';
      const nativeW2RoleEditor = w2Roles?.known
        ? `<div class="native-w2-role-editor">${nativeW2RoleSelect('隊長', 'captain', null, w2Roles.captainPersonId)}${w2Roles.deputies.map(({ slotIndex: pIndex, personId }) => nativeW2RoleSelect(`副手 p${pIndex}`, 'deputy', pIndex, personId)).join('')}<button class="button button--quiet button--small native-w2-role-editor__add" data-action="add-native-w2-deputy-slot" data-slot-index="${index}" ${w2Roles.deputySlotCount >= 10 ? 'disabled' : ''}>新增副手槽（${w2Roles.deputySlotCount}/10）</button><small>名單按已確認的原生 _job ≥ 1 條件篩選；其他選人條件尚未確認。改派會保留副手槽空位。</small></div>`
        : '';
      return `<li class="native-target-slot" data-native-target-key="${key}" data-native-target-selection="${targetValue ?? ''}"><span>${String(index).padStart(2, '0')}</span><div class="native-target-slot__selection">${selector}<small>${escapeHtml(detail)}</small></div>${materialUnlockControl}${nativeW2RoleSummary}${nativeW2RoleEditor}</li>`;
    }).join('');
    const key = `work${workType}1lv`;
    const note = workType === 2
      ? 'work21lv 決定名冊槽位；每槽以 work2tar{槽位} 儲存選取值。原生目標回呼把 W2 選項限制在 0–7；work2tar8 本地化字樣不代表它可由選單選取。舊存檔超界值會保留供修正。鎖妖塔玩法仍待確認。'
      : workType === 3
        ? 'work3tar{槽位} 選擇 g0–g7。root.worklock 以 flags.grass{目標值} 判斷鎖定；root.unlockma 會消耗 floats.grass{目標值} 的 1 單位並寫入該旗標。旬結算仍未確認。'
        : workType === 4
          ? 'work4tar{槽位} 選擇 r0–r7。root.worklock 以 flags.rock{目標值} 判斷鎖定；root.unlockma 會消耗 floats.rock{目標值} 的 1 單位並寫入該旗標。旬結算仍未確認。'
      : workType === 5
        ? 'work5tar{槽位} 使用 0–10 目標索引；名稱對應本地化 dan0–dan10，且長度與 worklock[5]、dancost 相同。cwtime 會讀同槽 speed、累加同目標 time，達 worktime 後重設進度並增加丹藥帳本。'
        : workType === 6
          ? 'work6tar{槽位} 使用 0–7 目標索引；名稱對應本地化 mlevel0–mlevel7，且長度與 worklock[6]、equipcost 相同。cwtime 讀取同槽 speed/time 並觸發裝備生成分支；裝備生成細節仍在比對。'
          : `root.changeworktar 以槽位讀 work${workType}tar{槽位}，再用存值索引目標表。數字選單限於 worklock[${workType}] 的 0–${(NATIVE_GAME_TABLES.worklock[workType]?.length ?? 1) - 1}；名稱與選單規則未解，超界舊存值只保留顯示。`;
    const cost = expansion.cost === null ? '—' : fmt(expansion.cost);
    return `<div class="workforce-control workforce-control--target-slots" data-native-work-target-type="${workType}"><div class="workforce-control__label"><span>${key} 目標名冊槽：${fmt(expansion.count)} / 9</span><small>新增槽消耗 ${cost} 青玉（rock0）；目前帳本 ${fmt(expansion.rock0)}</small></div><button class="button button--quiet button--small" data-action="add-native-work-target-slot" data-work-type="${workType}" ${expansion.canAdd ? '' : 'disabled'}>新增目標槽</button><ol class="native-target-slot-list" aria-label="${escapeHtml(`已顯示的原生 work${workType} 目標槽`)}">${slots}</ol><small class="job-card__native-rule">${escapeHtml(note)}</small></div>`;
  };
  const workBuildingUpgradeControl = (workType) => {
    if (game.nativeSaveMaps?.flags?.[`work${workType}build`] !== true) return '';
    const status = getNativeWorkBuildingUpgrade(game, workType);
    if (!status?.known) return '';
    return `<div class="workforce-control"><div class="workforce-control__label"><span>建築等級 ${fmt(status.level)}</span><small>升級費用 ${status.cost.toLocaleString('zh-TW')} 靈石</small></div><button class="button button--quiet button--small" data-action="upgrade-native-work-building" data-work-type="${workType}"${status.canUpgrade ? '' : ' disabled'}>升級建築</button></div>`;
  };
  const workforceControl = (job) => {
    if (job.id === 'guard') {
      const count = getNativeW2WorkCount(game);
      if (count === null) return '';
      const capacity = getNativeW2WorkCapacity(game);
      const limitLabel = capacity === null
        ? !game.nativeSaveMaps?.ints || typeof game.nativeSaveMaps.ints !== 'object'
          ? '新局原生預設 w2=0；名額帳本未匯入，增額暫停'
          : '原生名額欄位無法安全計算'
        : `work21lv 目標名冊槽 ${fmt(capacity.work2TargetSlots)} · 外門餘額 ${fmt(capacity.remainingOuterSlots)} · w2 上限 ${fmt(capacity.countCapacity)}`;
      return `<div class="workforce-control__stack">${workBuildingUpgradeControl(2)}<div class="workforce-control"><div class="workforce-control__label"><span>原生 w2 工作計數</span><small>${limitLabel}</small></div><div class="workforce-control__stepper"><button class="button button--quiet button--small" data-action="adjust-native-w2-work-count" data-delta="-1" aria-label="減少伏魔峰工作計數" ${count <= 0 ? 'disabled' : ''}>−</button><output aria-live="polite" aria-label="w2 原生計數">${fmt(count)}</output><button class="button button--quiet button--small" data-action="adjust-native-w2-work-count" data-delta="1" aria-label="增加伏魔峰工作計數" ${capacity?.canIncrement !== true ? 'disabled' : ''}>＋</button></div></div>${targetSlotControl(2)}</div>`;
    }
    if (!['herbs', 'mining', 'alchemy', 'forge'].includes(job.id)) return '';
    const count = getWorkforceCount(game, job.id);
    const nativeKey = NATIVE_WORK_COUNT_KEYS[job.id];
    const workType = Number(nativeKey.slice(1));
    const hasNativeCountMap = Boolean(game.nativeSaveMaps?.ints
      && typeof game.nativeSaveMaps.ints === 'object' && !Array.isArray(game.nativeSaveMaps.ints));
    const capacity = getNativeWorkCountCapacity(game, job.id);
    const limitLabel = hasNativeCountMap
      ? capacity === null
        ? '原生名額欄位無法安全計算'
        : `外門餘額 ${fmt(capacity.remainingOuterSlots)} · ${nativeKey} 上限 ${fmt(capacity.countCapacity)}`
      : '';
    return `<div class="workforce-control__stack">${workBuildingUpgradeControl(workType)}<div class="workforce-control"><div class="workforce-control__label"><span>${nativeKey} 工作計數</span>${limitLabel ? `<small>${limitLabel}</small>` : ''}</div><div class="workforce-control__stepper"><button class="button button--quiet button--small" data-action="adjust-workforce" data-job="${job.id}" data-delta="-1" aria-label="減少${escapeHtml(job.name)}工作計數" ${count === 0 ? 'disabled' : ''}>−</button><output aria-live="polite" aria-label="${nativeKey} 計數">${fmt(count)}</output><button class="button button--quiet button--small" data-action="adjust-workforce" data-job="${job.id}" data-delta="1" aria-label="增加${escapeHtml(job.name)}工作計數" ${count >= Number.MAX_SAFE_INTEGER || (hasNativeCountMap && capacity?.canIncrement !== true) ? 'disabled' : ''}>＋</button></div></div>${targetSlotControl(workType)}</div>`;
  };
  const nativeWorkshopSlotControls = (job) => {
    if (!['alchemy', 'forge'].includes(job.id) || !hasNativeWorkLedger || !hasNativeW2CountMap) return '';
    const workType = WORK_TYPE_BY_JOB[job.id];
    const expansion = getNativeWorkTargetSlotExpansion(game, workType);
    if (!expansion) return '';
    const managerRequirement = WORK_MANAGER_REQUIREMENTS[job.id];
    const slots = Array.from({ length: expansion.count }, (_, slotIndex) => {
      const targetId = getNativeWorkTargetSelection(game, workType, slotIndex);
      const xunCostModel = Number.isInteger(targetId)
        ? getProductionXunCosts(job.id, targetId)
        : null;
      const costPrefix = workType === 5 ? 'dan' : 'rock';
      const xunCostText = xunCostModel
        ? xunCostModel.costs.map(({ resourceId, amount }) => {
          const ledgerKey = `${costPrefix}${resourceId}`;
          const cost = fmtNativeRate(amount);
          return `${ledgerKey} −${cost}；${ledgerKey}speed −${cost}`;
        }).join('、')
        : '目標或原生配方未解析';
      const targetName = workType === 5
        ? PILL_CATALOG[targetId]?.name
        : (Number.isInteger(targetId) && EQUIPMENT_TIERS[targetId] ? `${EQUIPMENT_TIERS[targetId]}階法器` : null);
      const label = targetName ?? `原生目標值 ${targetId ?? '未解析'}`;
      const threshold = NATIVE_GAME_TABLES.worktime[workType]?.[targetId];
      const rateKey = `work${workType}tar${slotIndex}speed`;
      const progressKey = `work${workType}tar${slotIndex}time${targetId}`;
      const savedRate = Number.isFinite(game.nativeFloats[rateKey]) ? game.nativeFloats[rateKey] : null;
      const progress = Number.isFinite(game.nativeFloats[progressKey]) ? game.nativeFloats[progressKey] : 0;
      const manager = getWorkManager(game, job.id, slotIndex);
      const teamRate = calculateNativeWorkTeamRate(game, job.id, slotIndex);
      const rateText = savedRate === null ? '尚無已存 speed 值' : `speed ${fmtNativeRate(savedRate)} / 旬`;
      const percent = Number.isFinite(threshold) && threshold > 0
        ? Math.max(0, Math.min(100, (progress / threshold) * 100))
        : 0;
      const rosterText = teamRate?.memberSlots.map(({ slotIndex: pIndex, personId }) => `p${pIndex}${personId === null ? '（空）' : ''}`).join('、') || '無副手槽';
      const managerOptions = game.disciples
        .filter((person) => hasNativeWorkPicker
          ? isNativeWorkPickerCandidate(person)
          : person.job === job.id)
        .map((person) => `<option value="${person.id}" ${manager?.id === person.id ? 'selected' : ''}>${escapeHtml(person.name)}</option>`)
        .join('');
      const managerControl = `<label class="job-card__manager"><span>${escapeHtml(managerRequirement.title)}・槽位 ${slotIndex}</span><select class="select-control" data-work-manager="${job.id}" data-work-target="${slotIndex}" data-work-target-name="槽位 ${slotIndex}・${escapeHtml(label)}" aria-label="${escapeHtml(job.name)}槽位 ${slotIndex}・${escapeHtml(managerRequirement.title)}"><option value="" ${manager ? '' : 'selected'}>尚未委任</option>${managerOptions}</select></label>`;
      const progressLabel = Number.isFinite(threshold)
        ? `原生進度 ${fmtNativeRate(progress)} / ${fmtNativeRate(threshold)}・${percent.toFixed(1)}%`
        : `進度 ${fmtNativeRate(progress)}・門檻未解析`;
      const teamLabel = teamRate
        ? `retarspeed 候選 ${fmtNativeRate(teamRate.rate)}%・${rosterText}${teamRate.estimated ? '・含估值' : ''}`
        : 'retarspeed 團隊分數未能計算';
      return `<li class="workshop-slot"><div class="workshop-slot__heading"><b>槽位 ${slotIndex}・${escapeHtml(label)}</b><small>${escapeHtml(rateText)}</small></div>${managerControl}<div class="workshop-slot__progress"><div class="meter"><i style="width:${percent.toFixed(2)}%"></i></div><small>${escapeHtml(progressLabel)}</small></div><small class="job-card__native-rule">cwtime 每旬配方帳本扣款：${escapeHtml(xunCostText)}</small><small class="job-card__native-rule">${escapeHtml(teamLabel)}</small></li>`;
    }).join('');
    return `<section class="native-workshop-slots" aria-label="原生 work${workType} 逐槽旬結算">${expansion.count ? `<ol>${slots}</ol>` : '<small class="job-card__native-rule">尚無原生工坊名冊槽；先新增目標槽後再派任。</small>'}<small class="job-card__native-rule">每槽以工作類別索引作角色槽位，產品目標另存於 work${workType}tar{槽位}。speed 由 flashworknum 寫入同一鍵族，cwtime 讀取該值推進同槽進度。</small></section>`;
  };
  const targetOptions = (jobId, options) => options.map((option, id) => {
    const targetId = option.id ?? id;
    const access = getProductionTargetUnlock(game, jobId, targetId);
    const selected = game.productionTargets[jobId] === targetId;
    const label = option.name ?? `${option.tier}階`;
    const lockedHint = access.unlocked ? '' : `（需${access.controller}${access.controllerId !== null ? `達到${REALMS[access.requirement]}` : `受任並達到${REALMS[access.requirement]}`}）`;
    return `<option value="${targetId}" ${selected ? 'selected' : ''} ${access.unlocked ? '' : 'disabled'}>${escapeHtml(label)}${lockedHint}</option>`;
  }).join('');
  const targetUnlockNote = (jobId) => {
    const targetId = game.productionTargets[jobId];
    const access = getProductionTargetUnlock(game, jobId, targetId);
    if (access.unlocked) return access.requirement === 0
      ? '原生境界門檻：已開放。'
      : `原生境界門檻：${access.controller}已達${REALMS[access.requirement]}。`;
    return access.controllerId !== null
      ? `尚未開放：${access.controller}需達到${REALMS[access.requirement]}；目前進度會保留。`
      : `尚未開放：先委任${access.controller}，並達到${REALMS[access.requirement]}；目前進度會保留。`;
  };
  const jobCards = JOBS.map((job) => {
    const managerRequirement = WORK_MANAGER_REQUIREMENTS[job.id];
    const importedNativeCwtime = ['alchemy', 'forge'].includes(job.id) && hasNativeWorkLedger && hasNativeW2CountMap;
    const selectedOutputTarget = ['alchemy', 'forge'].includes(job.id) ? game.productionTargets[job.id] : 0;
    const workTargetIndex = ['alchemy', 'forge'].includes(job.id) ? getProductionManagerSlot(game, job.id) : 0;
    const workTargetLabel = `角色名冊槽 ${workTargetIndex}`;
    const workTargetPathAvailable = true;
    const manager = managerRequirement ? getWorkManager(game, job.id, workTargetIndex) : null;
    const teamRate = managerRequirement ? calculateNativeWorkTeamRate(game, job.id, workTargetIndex) : null;
    const teamRateDelta = teamRate?.contributors.reduce((sum, contributor) => sum + contributor.delta, 0) ?? 0;
    const signedTeamRateDelta = teamRateDelta >= 0 ? `+${fmtNativeRate(teamRateDelta)}` : fmtNativeRate(teamRateDelta);
    const rosterSlots = teamRate?.memberSlots.map(({ slotIndex, personId }) => `p${slotIndex}${personId === null ? '（空）' : ''}`).join('、') || '無副手槽';
    const teamRateNote = teamRate && !importedNativeCwtime
       ? `<small class="job-card__native-rule">root.retarspeed 槽位 ${workTargetIndex} 候選：${fmtNativeRate(teamRate.rate)}%（基準 work${teamRate.workType}boss ${fmtNativeRate(teamRate.baseRate)}%；boss／p 槽差值 ${signedTeamRateDelta}）。此名冊按已解出的 lv 迴圈顯示 ${teamRate.memberSlotCount} 格（${escapeHtml(rosterSlots)}）；新增副手從當前 lv 追加並遞增，改派清除舊槽，已確認路徑保留空位。此為新局原型預覽，不參與原生旬結算。</small>`
      : '';
    const managerSelect = managerRequirement && !importedNativeCwtime ? `<label class="job-card__manager"><span>${escapeHtml(managerRequirement.title)}・${escapeHtml(workTargetLabel)}</span><select class="select-control" data-work-manager="${job.id}" data-work-target="${workTargetIndex}" data-work-target-name="${escapeHtml(workTargetLabel)}" aria-label="${escapeHtml(job.name)}・${escapeHtml(managerRequirement.title)}・${escapeHtml(workTargetLabel)}"><option value="" ${manager ? '' : 'selected'}>尚未委任</option>${game.disciples.filter((person) => hasNativeWorkPicker
      ? isNativeWorkPickerCandidate(person)
      : person.alive && !person.leave && person.job === job.id).map((person) => `<option value="${person.id}" ${manager?.id === person.id ? 'selected' : ''}>${escapeHtml(person.name)}</option>`).join('')}</select></label><small class="job-card__manager-status ${manager ? '' : 'is-unassigned'}">${manager ? `主管：${escapeHtml(manager.name)}；原生職稱：${escapeHtml(getNativeJobRole(manager.nativeJob)?.title)}（職務碼 ${manager.nativeJob}，${escapeHtml(workTargetLabel)}）；產量仍用原型估值。` : `尚未委任${escapeHtml(managerRequirement.title)}（${escapeHtml(workTargetLabel)}）；新局原型工作停滯。`}</small>` : '';
    const xunCostModel = job.id === 'alchemy' || job.id === 'forge'
      ? (importedNativeCwtime ? null : getProductionXunCosts(job.id, selectedOutputTarget))
      : null;
    const nativeWorkFlow = job.id === 'alchemy'
      ? `work5_grass ${fmtNativeRate(NATIVE_WORK_RATES.work5_grass)} 靈草支出、work5_drug ${fmtNativeRate(NATIVE_WORK_RATES.work5_drug)} 還春丹 ledger 入帳`
      : `work6_rock ${fmtNativeRate(NATIVE_WORK_RATES.work6_rock)} 靈材支出、work6_money ${fmtNativeRate(NATIVE_WORK_RATES.work6_money)} 靈石 ledger 入帳`;
    const nativeWorkshopDelta = nativeWorkshopDeltas[job.id];
    const nativeWorkshopSettlementNote = hasNativeWorkLedger && nativeWorkshopDelta
      ? `依本旬先結算 w3/w4 後預覽：配置計數 ${nativeWorkshopDelta.count}，可支付 ${nativeWorkshopDelta.affordableCount}；輸入帳本 -${fmtNativeRate(nativeWorkshopDelta.inputDebit)}（speed ledger -${fmtNativeRate(nativeWorkshopDelta.inputFlowDebit)}），輸出 +${fmtNativeRate(nativeWorkshopDelta.outputGain)}。匯入浮點帳本時每旬套用此固定流；cwtime 逐槽進度已接入，煉器產物細節仍估算。`
      : `固定流公式已還原，但新局沒有原生浮點帳本可結算；此進度條是原型估值，原生旬速未解。`;
    const xunCostNote = xunCostModel
      ? `<small class="job-card__native-rule">原生配方旬耗材基準（cwtime／每份計數）：${escapeHtml(xunCostModel.costs.map(({ resourceId, amount }) => `${fmtNativeRate(amount)} ${nativeResourceLabel(resourceId)}`).join('、'))}；原生門檻 worktime[${xunCostModel.workType}][${xunCostModel.targetId}]=${fmtNativeRate(xunCostModel.worktime)}（單位未解）。進度鍵 work${xunCostModel.workType}tar{槽位}speed → work${xunCostModel.workType}tar{槽位}time{原生目標值}；本頁百分比與旬速為估值。</small>`
      : '';
    const nativeWorkshopLedgerNote = ['alchemy', 'forge'].includes(job.id)
      ? `<small class="job-card__native-rule">cw${job.id === 'alchemy' ? 5 : 6}speed 固定倍率：${escapeHtml(nativeWorkFlow)} × 可支付計數／原生更新。${escapeHtml(nativeWorkshopSettlementNote)}</small>`
      : '';
    const nativeAlchemyLedgerBoundaryNote = job.id === 'alchemy'
      ? '<small class="job-card__native-rule">原生成本預覽以 rereward(ID) 顯示名稱，ID 0 顯示「靈石」；W5 cwtime 則以 dan{成本ID} 作輸入鍵，完成時寫 dan{目標ID}。繁中語系的 dan0 名稱是「還春丹」。原型保留這兩條原生路徑，兩者是否共用同一庫存尚未確認。</small>'
      : '';
    const productionTarget = job.id === 'alchemy' || job.id === 'forge'
      ? importedNativeCwtime
        ? `<small class="job-card__native-rule">已匯入原生存檔：各槽產品目標由 work${WORK_TYPE_BY_JOB[job.id]}tar{槽位} 分別設定；上方單一原型目標選擇器不適用。</small>`
        : job.id === 'alchemy'
        ? `<label class="job-card__target"><span>煉丹目標</span><select class="select-control" data-production-target="alchemy" aria-label="煉丹目標">${targetOptions('alchemy', PILL_CATALOG)}</select></label><small class="job-card__native-rule">${escapeHtml(targetUnlockNote('alchemy'))}</small>`
        : `<label class="job-card__target"><span>煉器階序</span><select class="select-control" data-production-target="forge" aria-label="煉器階序">${targetOptions('forge', EQUIPMENT_TIERS.map((tier) => ({ tier, name: `${tier}階` })))}</select></label><small class="job-card__native-rule">${escapeHtml(targetUnlockNote('forge'))}</small>`
      : '';
    const rate = job.id === 'herbs' ? (hasNativeWorkLedger
      ? `原生帳本 +${fmtNativeRate(nativeWorkDeltas.herbs)} 靈草 / 旬`
      : `原型估產 +${manager ? 4 : 0} 靈草 / 旬・每人`)
      : job.id === 'mining' ? (hasNativeWorkLedger
        ? `原生帳本 +${fmtNativeRate(nativeWorkDeltas.ore)} 靈材 / 旬`
        : `原型估產 +${manager ? 3 : 0} 靈材 / 旬・每人`)
        : job.id === 'guard' ? hasNativeWorkLedger && hasNativeW2CountMap
          ? `原生帳本 w2=${nativeW2Deltas.count}・靈石 +${fmtNativeRate(nativeW2Deltas.moneyGain)}、庇護民眾 +${fmtNativeRate(nativeW2Deltas.peopleGain)} / 旬`
          : hasNativeWorkLedger ? '原生 w2 計數缺鍵按 0；民眾帳本流為 0 / 旬，金錢流停用'
            : '原型估產 +2 靈石與庇護百姓 / 旬・每人'
          : job.id === 'alchemy' ? (importedNativeCwtime ? `原生工坊・${getNativeWorkTargetSlotExpansion(game, 5)?.count ?? 0} 個名冊槽` : `${PILL_CATALOG[game.productionTargets.alchemy].name}・原型進度 ${Math.min(100, game.production.alchemy)}%`)
            : job.id === 'forge' ? (importedNativeCwtime ? `原生工坊・${getNativeWorkTargetSlotExpansion(game, 6)?.count ?? 0} 個名冊槽` : `${EQUIPMENT_TIERS[game.productionTargets.forge]}階法器・原型進度 ${Math.min(100, game.production.forge)}%`) : '修為穩定增長';
    const nativeRateNote = job.id === 'herbs'
      ? `cw3speed 每次 mainloop0 的 ctoday 將 work3_grass=${fmtNativeRate(NATIVE_WORK_RATES.work3_grass)} × w3 寫入 grass0 與 grass0speed；乘積先以 float32 計算。新局原生 w3 初值為 0，匯入且有原生浮點帳本時按每旬一次套用；名額到弟子映射、整數畫面換算及原型產量與原作的差異仍未驗證。`
      : job.id === 'mining'
        ? `cw4speed 每次 mainloop0 的 ctoday 將 work4_rock=${fmtNativeRate(NATIVE_WORK_RATES.work4_rock)} × w4 寫入 rock0 與 rock0speed；乘積先以 float32 計算。新局原生 w4 初值為 0，匯入且有原生浮點帳本時按每旬一次套用；名額到弟子映射、整數畫面換算及原型產量與原作的差異仍未驗證。`
        : job.id === 'guard'
          ? `原生 helpw20 描述伏魔峰外門弟子每旬帶回靈石與庇護民眾；匯入存檔時可調整已知 ints.w2，cw2speed 每旬套用 work2_money/work2_people × w2 的 float32 帳本流。原作加號路徑會先更新外門名額，再依 work2lv×30 與剩餘名額閘門增加彙總 w2；已確認的增減回呼本身不會替弟子派職。探索隊長與副手由獨立 W2 名冊職務欄位保存；其他間接關聯，以及 floats.people 缺鍵時的畫面轉換仍未觀測。`
          : '';
    return `<article class="job-card panel" data-job-card="${job.id}"><div class="job-card__top"><span class="job-icon">${job.icon}</span><span class="soft-count">${roleCount(job.id)} 位職務人員</span></div><h3>${escapeHtml(job.name)}</h3><p>${escapeHtml(job.description)}</p><div class="job-card__rate">${rate}</div>${workforceControl(job)}${job.nativeRule ? `<small class="job-card__native-rule">${escapeHtml(job.nativeRule)}</small>` : ''}${nativeRateNote ? `<small class="job-card__native-rule">${escapeHtml(nativeRateNote)}</small>` : ''}${teamRateNote}${productionTarget}${xunCostNote}${nativeWorkshopLedgerNote}${nativeAlchemyLedgerBoundaryNote}${managerSelect}${nativeWorkshopSlotControls(job)}
      ${['alchemy', 'forge'].includes(job.id) && !importedNativeCwtime ? `<div class="meter job-meter"><i style="width:${Math.min(100, game.production[job.id])}%"></i></div>` : ''}</article>`;
  }).join('');
  return `<div class="page-stack"><div class="page-title"><div><span class="eyebrow">資源與工坊</span><h1>五峰營運</h1><p>匯入存檔時，w2 金錢／民眾流及 w3–w6 固定帳本流依原生旬順序更新；W2–W6 逐槽進度與目標帳本已接入 cwtime；W5 完成會增加丹藥，W2 獎勵抽樣與 W6 法器隨機結果仍為估算。新局延用標示清楚的原型產量模型。</p></div><button class="button button--gold" data-action="next-season" aria-pressed="${seasonAdvancePending}">${seasonAdvancePending ? '取消推演' : '推演一旬'} <span>→</span></button></div>${nativeWorkPageGuidePanel()}<section class="panel production-ledger-disclosure"><div class="panel-heading"><div><span class="eyebrow">原生 cw2speed・每旬一次</span><h2>w2 金錢與庇護民眾帳本</h2></div></div><p>${escapeHtml(nativeW2Disclosure)}</p></section>${nativeResourceLedgerPanel()}${mainPeakUpgradePanel}${nativeSaleBonusUpgradePanel}${nativeWorkBuildingsPanel}${peakMasterPanel()}<div class="jobs-grid">${jobCards}</div>
    ${guardFormationPanel()}
    <section class="panel assignment-panel"><div class="panel-heading"><div><span class="eyebrow">人員調度</span><h2>安排弟子職務</h2></div><span class="soft-count">原生職務代碼 &lt; 1：依境界計算旬費；餘額需高於費用才扣款</span></div><div class="assignment-table"><div class="assignment-table__head"><span>弟子</span><span>靈根與境界</span><span>目前職務與原生名冊槽</span></div>${game.disciples.filter((person) => person.alive && !person.leave).map((person) => `<div class="assignment-row"><span class="assignment-person-block"><span class="assignment-person">${avatarHtml(person, 'tiny')}<b>${escapeHtml(person.name)}</b></span><small class="assignment-person__native-role">原生職稱：${escapeHtml(getNativeJobRole(person.nativeJob)?.title)}・${escapeHtml(nativeCdayMaintenanceLabel(person))}</small></span><span>${escapeHtml(person.linggen)}・${escapeHtml(realmName(person))}</span><select class="select-control" data-job-person="${person.id}" aria-label="${escapeHtml(person.name)}的職務與名冊槽">${assignmentJobOptions(person)}</select></div>`).join('')}</div></section>
    ${pillRecipesPanel()}
    ${equipmentRecipesPanel()}
    </div>`;
}

function battlePage() {
  const enemy = ENEMIES.find((item) => item.id === battleEnemy) ?? ENEMIES[0];
  const pendingCombat = game.nativeCombat;
  const tagGapPerson = Number.isInteger(pendingCombat?.tagProtectionUnknownPersonId)
    ? getDisciple(game, pendingCombat.tagProtectionUnknownPersonId) : null;
  const nativeChallengeGate = getNativeChallengeGateStatus(game);
  const nativeChallengeGateMessage = nativeChampionshipGateExplanation(nativeChallengeGate);
  const pendingEnemy = Number.isInteger(pendingCombat?.targetIndex) ? ENEMIES[pendingCombat.targetIndex] : null;
  const combatProgress = pendingCombat
    ? Math.min(100, Math.max(0, (1 - pendingCombat.remainingXuns / NATIVE_GAME_TABLES.fighttime) * 100))
    : 0;
  const combatProgressLabel = pendingCombat
    ? `本機討伐推演 ${Math.floor(combatProgress)}%，尚餘 ${pendingCombat.remainingXuns} / ${NATIVE_GAME_TABLES.fighttime} 旬`
    : `尚未出征的討伐進度`;
  const nativeFightbarWidthVw = NATIVE_COMBAT_UI_LAYOUT.fightbar.width
    / NATIVE_COMBAT_UI_LAYOUT.canvasScaler.referenceResolution[0] * 100;
  const nativeFightbarHeightVw = NATIVE_COMBAT_UI_LAYOUT.fightbar.height
    / NATIVE_COMBAT_UI_LAYOUT.canvasScaler.referenceResolution[0] * 100;
  const nativeFightbarStyle = `--native-fightbar-width:${nativeFightbarWidthVw.toFixed(6)}vw;--native-fightbar-height:${nativeFightbarHeightVw.toFixed(6)}vw`;
  const previewTeam = getNativeFightPreviewTeam(game);
  const party = getFightTeamStats(game, battleTeam);
  const forecast = getNativeFightPreview(enemy, party);
  const selectedFightMembers = party.members.filter((person) => battleTeam.includes(person.id)
    && isNativeFightTeamSelectable(person, game));
  const eligibleCount = game.disciples.filter((person) => isNativeFightTeamSelectable(person, game)).length
    + (previewTeam.includes(game.sectMasterId) ? 1 : 0);
  const rewardSummary = enemy.nativeRewards.map(({ resourceId, amount }) => `${nativeResourceLabel(resourceId)} ×${fmt(amount)}`).join(' ・ ');
  const pillCount = pillInventoryCount(game, 0);
  const partyNames = party.members.map((person) => escapeHtml(person.name)).join('、') || '尚未選擇隊員';
  const visibleRoster = getNativeFightRosterBatch(game.disciples, battleRosterVisibleCount);
  const squadRows = visibleRoster.map((person) => {
    const maxAttack = maxAttackForDisciple(person, game.rootEffect);
    const treatment = getTreatmentPreview(game, person.id);
    const nativeJob = Number.isInteger(person.nativeJob) ? person.nativeJob : null;
    const specialLeader = person.id === game.sectMasterId && nativeJob === 1;
    const leaderIncluded = specialLeader && previewTeam.includes(person.id);
    const eligible = specialLeader ? leaderIncluded : isNativeFightTeamSelectable(person, game);
    const injured = person.attack < maxAttack;
    const age = getNativeKnownAge(person);
    const status = person.fly ? '已飛升' : !person.alive ? '不在門' : person.isPet ? '靈寵' : person.leave ? '離宗中' : person.guest ? '客卿' : specialLeader ? '' : nativeJob > 0 ? '特殊職務' : person.job !== 'cultivate' && person.job !== 'guard' ? '職務中' : age === null ? '年齡未解析' : age < 15 ? '未滿 15 歲' : injured ? '負傷' : '';
    const leaderLabel = specialLeader ? '<span class="squad-person__leader" data-native-label="leader">領隊</span>' : '';
    const selectionControl = specialLeader
      ? `<span class="squad-person__fixed ${leaderIncluded ? '' : 'is-unavailable'}" aria-label="掌門固定計入戰力預覽">${leaderIncluded ? '計入預覽' : '暫不可戰'}</span>`
      : `<label class="squad-person__choice"><input type="checkbox" data-team="${person.id}" aria-label="${battleTeam.includes(person.id) ? '移出' : '加入'}除魔隊：${escapeHtml(person.name)}" ${battleTeam.includes(person.id) ? 'checked' : ''} ${eligible ? '' : 'disabled'} /><span>出戰</span></label>`;
    return `<div class="squad-person ${injured ? 'is-injured' : ''} ${eligible ? '' : 'is-unavailable'}">${selectionControl}<button type="button" class="squad-person__identity" data-action="select-person" data-id="${person.id}" aria-label="查看${escapeHtml(person.name)}資料"><span class="squad-person__avatar">${avatarHtml(person, 'tiny')}</span><span><b>${escapeHtml(person.name)}</b><small>${escapeHtml(realmName(person))} ${escapeHtml(layerName(person))}</small></span></button><strong>${fmt(person.attack)} / ${fmt(maxAttack)}</strong>${leaderLabel}${status ? `<i class="injury-label">${status}</i>` : ''}<button type="button" class="button button--quiet button--small squad-person__heal" data-action="battle-heal-person" data-id="${person.id}" aria-label="治療${escapeHtml(person.name)}" ${treatment?.available ? '' : 'disabled'}>治療</button></div>`;
  }).join('');
  return `<div class="page-stack"><div class="page-title"><div><span class="eyebrow">護境與歷練</span><h1>伏魔討伐</h1><p>每旬推進一段戰鬥進度；完成後依隊伍實力與目標強度結算勝負，失利時可能造成人員受傷。</p></div><div class="page-title__badge battle-forecast" aria-label="預期勝率"><span>預期勝率</span><b>${escapeHtml(forecast?.label ?? '—')}</b><small>隊伍戰力 ${fmt(party.currentAttack)} / ${fmt(party.maxAttack)}</small></div></div>${nativeChallengeGate ? `<article class="target-detail native-challenge-gate" id="native-challenge-gate" role="status"><span class="eyebrow">宗門大比</span><p>${escapeHtml(nativeChallengeGateMessage)}</p><small>原生 showcrect00 僅在 waimen ≥ 3 且 championtime ≤ 1 時顯示入口；freeequip ≥ 1 且 neimen &lt; allneimen 時才可互動。實際獎品清單仍按庫房法器持有人與損壞狀態篩選；候選、賽制與結算尚未完整還原。此入口與除魔討伐分開。</small></article>` : ''}${nativeChallengeGate?.entryVisible && !nativeChampionshipEntered ? `<section class="panel native-championship-entry-panel"><div><span class="eyebrow">大比入口</span><h2>宗門大比</h2><p>${nativeChallengeGate.buttonInteractable ? '入口條件符合，可以選擇大比獎品。' : escapeHtml(nativeChallengeGateMessage)}</p></div><button class="button button--gold" data-action="championship-open" ${nativeChallengeGate.buttonInteractable ? '' : 'disabled'}>選擇大比獎品 <span>✦</span></button></section>` : ''}${game.pendingNativeChampionships?.length ? nativeChampionshipCandidatePanel() : nativeChampionshipEntered ? `<article class="target-detail native-championship-entered" role="status"><span class="eyebrow">大比入場</span><p>大比入場冷卻已重設為 ${NATIVE_CHAMPIONTIME_RESET_VALUE}s。</p></article>` : ''}
    <div class="battle-grid"><section class="panel enemy-panel"><div class="panel-heading"><div><span class="eyebrow">山外威脅</span><h2>選擇討伐目標</h2></div></div><div class="enemy-list">${ENEMIES.map((item) => {
    const tone = item.index < 3 ? 'easy' : item.index < 6 ? 'medium' : 'hard';
    const crest = item.index < 3 ? '♧' : item.index < 6 ? '✧' : '✥';
    return `<button class="enemy-card ${item.id === enemy.id ? 'is-selected' : ''} enemy-card--${tone}" data-action="enemy-pick" data-enemy="${item.id}" ${pendingCombat ? 'disabled' : ''}><span class="enemy-card__crest">${crest}</span><span><b>${escapeHtml(item.name)}</b><small>原作地點・${item.index + 1}</small></span><span class="enemy-card__power">${fmt(item.nativeFightAttack)}<small>fightatk</small></span></button>`;
  }).join('')}</div><article class="target-detail"><span class="eyebrow">地點描述</span><p>${escapeHtml(enemy.description)}</p></article><article class="target-detail"><span class="eyebrow">討伐進度</span><p>出發後進度會逐旬累積，進度完成時結算勝負。畫面中的進度依本機模型推演；原作動畫與實際結果尚未比對。</p><div class="native-fightbar-reference" role="img" aria-label="${escapeHtml(combatProgressLabel)}" style="${nativeFightbarStyle}"><span style="width:${combatProgress}%"></span></div></article><div class="reward-preview"><span>可能獲得的獎勵</span><p>${escapeHtml(rewardSummary)}</p><small>獎勵依本機模型估算；原作掉落亂數與畫面呈現尚未比對。</small></div></section>
    <section class="panel squad-panel"><div class="panel-heading"><div><span class="eyebrow">出征隊伍</span><h2>目前編隊</h2></div><span class="soft-count">隊伍 ${party.members.length} 人 · 可選 ${eligibleCount} 人</span></div><p class="squad-summary">${partyNames}</p><div class="squad-actions"><button class="button button--quiet button--small" data-action="battle-roster-open" aria-expanded="${battleRosterOpen}" aria-controls="fightteam-modal" ${pendingCombat ? 'disabled' : ''}>編隊</button><button class="button button--quiet button--small" data-action="auto-team" ${pendingCombat ? 'disabled' : ''}>自動編隊</button><button class="button button--quiet button--small" data-action="heal-all">治癒全隊</button><button class="button button--gold button--wide" data-action="fight" ${party.members.length && !pendingCombat ? '' : 'disabled'}>${pendingCombat ? '出征進行中' : '出發！'} <span>✦</span></button></div>${pendingCombat ? `<article class="target-detail native-fight-progress" role="status"><span class="eyebrow">討伐進度</span><p>目標：${escapeHtml(pendingEnemy?.name ?? '未知目標')}・本機推演 ${Math.floor(combatProgress)}%・尚餘 ${pendingCombat.remainingXuns} / ${NATIVE_GAME_TABLES.fighttime} 旬</p><small>${pendingCombat.tagProtectionUnknownPersonId !== undefined
      ? `結算暫停：${tagGapPerson ? `${escapeHtml(tagGapPerson.name)}的` : ''}原生特質清單不完整，尚未套用戰敗結果。`
      : '每旬推進一段進度，完成後結算本次討伐。'}</small></article>` : ''}</section></div>
    ${battleRosterOpen ? `<div class="fightteam-modal" id="fightteam-modal" data-fightteam-modal><div class="fightteam-backdrop" aria-hidden="true"></div><section class="fightteam-panel" role="dialog" aria-modal="true" aria-labelledby="fightteam-title" style="--fightteam-width:${NATIVE_COMBAT_UI_LAYOUT.fightteam.width}px;--fightteam-scroll-delta:${NATIVE_COMBAT_UI_LAYOUT.fightteam.scrollDeltaHeight}px;--fightteam-footer-height:${NATIVE_COMBAT_UI_LAYOUT.fightteam.footerHeight.toFixed(2)}px;--fightteam-helper-width:${NATIVE_COMBAT_UI_LAYOUT.fightteam.helperWidth.toFixed(2)}px;--fightteam-helper-height:${NATIVE_COMBAT_UI_LAYOUT.fightteam.helperHeight.toFixed(2)}px;--fightteam-button-width:${NATIVE_COMBAT_UI_LAYOUT.fightteam.buttonWidth}px;--fightteam-button-height:${NATIVE_COMBAT_UI_LAYOUT.fightteam.buttonHeight}px" data-native-roster-content-height="${NATIVE_COMBAT_UI_LAYOUT.fightteam.rosterContentHeight.toFixed(2)}"><div class="fightteam-heading"><b id="fightteam-title">編隊名冊</b><span class="soft-count">隊伍 ${party.members.length} 人 · 可選 ${eligibleCount} 人</span></div><div class="fightteam-roster" data-fightteam-roster role="region" aria-label="可捲動的編隊名冊" tabindex="0"><div class="squad-list">${squadRows}</div>${visibleRoster.length < game.disciples.length ? `<p class="fightteam-batch-status" role="status">已顯示 ${visibleRoster.length} / ${game.disciples.length} 人；捲到底部載入下一批，每批 ${NATIVE_FIGHT_ROSTER_BATCH_SIZE} 人。</p>` : ''}<div class="battle-warning"><span>!</span><p>一般隊員需可出戰且年滿 15 歲才會預選；掌門也會計入隊伍戰力。失利時可能影響符合參戰條件的弟子；年齡門檻不會移除已保存的隊伍成員。原作戰鬥動畫仍待比對。</p></div></div><footer class="fightteam-footer" aria-label="隊伍治療與確認"><p class="fightteam-help">點擊治療按鈕會消耗還春丹恢復武力值，還春丹尚有 ${fmt(pillCount)} 個</p><div class="fightteam-footer__actions"><button class="button button--quiet" data-action="heal-all" ${pillCount >= 1 && selectedFightMembers.some((person) => person.attack < maxAttackForDisciple(person, game.rootEffect)) ? '' : 'disabled'}>治療全部</button><button class="button button--gold" data-action="battle-roster-close">確定</button></div></footer></section></div>` : ''}
    <section class="panel battle-guide"><span class="guide-icon">i</span><p>本機每旬推進戰鬥進度，並依隊伍與目標強度估算勝負和傷亡；保命特質會降低死亡風險。原作動畫、隨機結果與戰鬥記事仍待比對。</p></section>${nativeChampionshipModal()}</div>`;
}

function explorationTowerPreviewPage(status) {
  const target = status.target;
  const roster = getExplorationRosterOptions(game, target.id);
  const deputyIds = new Set(status.deputies.map((person) => person.id));
  const deputySlotsFull = status.deputySlotCount >= status.deputySlotLimit;
  const personLabel = (person) => person.name
    + (person.guest ? '・客卿' : person.isPet ? '・靈寵' : person.leave ? '・已離宗' : person.fly ? '・已飛升' : '');
  const partyPreview = status.members.length
    ? status.members.map((person) => escapeHtml(personLabel(person))).join('、')
    : '尚未選擇角色';
  const targetButton = (id, index, name, detail) => '<button class="exploration-target '
    + (id === target.id ? 'is-selected' : '')
    + '" data-action="exploration-pick" data-target="' + escapeHtml(id) + '" aria-pressed="' + (id === target.id) + '"><span class="exploration-target__index">'
    + String(index).padStart(2, '0') + '</span><span><b>' + escapeHtml(name) + '</b><small>' + escapeHtml(detail)
    + '</small></span><span class="exploration-target__arrow">›</span></button>';
  const ordinaryButtons = EXPLORATION_TARGETS.map((item) => targetButton(
    item.id,
    item.index + 1,
    item.name,
    '隊長 ' + (REALMS[item.nativeLeaderRealm] ?? '未知') + ' 以上・最低武力 ' + fmt(item.nativeMinimumAttack)
      + '・進度 ' + fmtNativeRate(game.exploration.progressByTarget[item.id] ?? 0),
  )).join('');
  const specialButtons = SPECIAL_EXPLORATION_TARGETS.map((item, index) => targetButton(
    item.id,
    EXPLORATION_TARGETS.length + index + 1,
    item.name,
    '目前僅能預覽隊伍',
  )).join('');
  const leaderOptions = roster.map((person) => '<option value="' + person.id + '"'
    + (status.leader?.id === person.id ? ' selected' : '') + '>' + escapeHtml(personLabel(person))
    + '・' + escapeHtml(REALMS[person.realm] ?? '未知') + '・武力 ' + fmt(person.attack) + '</option>').join('');
  const deputyOptions = roster.filter((person) => person.id !== status.leader?.id).map((person) => {
    const selected = deputyIds.has(person.id);
    const disabled = !selected && deputySlotsFull;
    return '<label class="exploration-deputy"><input type="checkbox" data-exploration-deputy="' + person.id + '"'
      + (selected ? ' checked' : '') + (disabled ? ' disabled' : '') + '><span><b>'
      + escapeHtml(personLabel(person)) + '</b><small>' + escapeHtml(REALMS[person.realm] ?? '未知')
      + '・武力 ' + fmt(person.attack) + '</small></span></label>';
  }).join('');
  return '<div class="page-stack"><div class="page-title"><div><span class="eyebrow">鎖妖塔隊伍預覽</span>'
    + '<h1>秘境名錄</h1><p>鎖妖塔目前僅供隊伍預覽，尚未開放探索。</p></div><div class="page-title__badge">'
    + '<span>可探索秘境</span><b>' + EXPLORATION_TARGETS.length + '<i> 處</i></b></div></div>'
    + '<section class="panel exploration-disclosure"><span class="guide-icon">i</span><p>鎖妖塔目前只提供隊伍編組預覽，尚未連接探索流程；推進時間不會增加進度或發放獎勵。</p></section>'
    + '<section class="panel exploration-party"><div class="panel-heading"><div><span class="eyebrow">鎖妖塔編組預覽</span><h2>隊長與副手</h2></div><span class="soft-count is-stalled">不會派遣</span></div>'
    + '<div class="exploration-party__fields"><label class="field-label">隊長・編組預覽<select class="select-control" data-exploration-leader>'
    + '<option value=""' + (status.leader ? '' : ' selected') + '>尚未指定</option>' + leaderOptions + '</select></label>'
    + '<div class="exploration-deputies"><span class="field-label">副手・可複選・預覽槽位 '
    + status.deputySlotCount + '/' + status.deputySlotLimit + '（探索規則尚未完成）</span>'
    + (deputyOptions || '<small class="exploration-empty">目前沒有可供預覽的角色。</small>') + '</div></div>'
    + '<div class="exploration-status is-stalled" aria-live="polite"><div class="exploration-status__copy"><b>僅保存編組預覽</b>'
    + '<span>目前選擇：' + partyPreview + '。此處只保存隊伍預覽，不會開始探索。</span></div>'
    + '<dl class="exploration-facts exploration-facts--compact"><div><dt>探索資格</dt><dd>尚未完成</dd></div>'
    + '<div><dt>隊伍條件</dt><dd>尚未完成</dd></div><div><dt>旬推進／獎勵</dt><dd>不觸發</dd></div></dl></div></section>'
    + '<div class="exploration-grid"><section class="panel exploration-target-panel"><div class="panel-heading"><div>'
    + '<span class="eyebrow">秘境目標</span><h2>選擇探索目標</h2></div></div>'
    + '<div class="exploration-target-list">' + ordinaryButtons + specialButtons + '</div></section>'
    + '<section class="panel exploration-detail"><div class="panel-heading"><div><span class="eyebrow">特殊秘境預覽</span><h2>'
    + escapeHtml(target.name) + '</h2></div><span class="soft-count">尚未開放探索</span></div>'
    + '<dl class="exploration-facts"><div><dt>目前功能</dt><dd>僅供隊伍預覽</dd></div>'
    + '<div><dt>目前預覽隊伍</dt><dd>' + partyPreview + '</dd></div><div><dt>境界與武力門檻</dt><dd>未確認</dd></div>'
    + '<div><dt>戰鬥、進度與獎勵</dt><dd>未確認</dd></div></dl><div class="exploration-special"><p>'
    + '鎖妖塔目前只提供隊伍編組預覽；探索資格、進度、戰鬥與獎勵尚未實作。'
    + '</p></div></section></div>'
    + '<section class="panel exploration-special"><div class="panel-heading"><div><span class="eyebrow">鎖妖塔</span>'
    + '<h2>目前狀態</h2></div><span class="soft-count">尚未開放探索</span></div><p>'
    + '此處只提供隊伍預覽，不會派遣或產生探索進度與獎勵。</p></section></div>';
}

function explorationPage() {
  const status = getExplorationStatus(game);
  if (status.selectionOnly) return explorationTowerPreviewPage(status);
  const target = status.target;
  const eligible = getExplorationEligibleDisciples(game);
  const nativeW2Slots = getNativeW2RosterSlotsForTarget(game, target.index);
  const nativeW2SlotLinked = status.nativeW2RosterSlotIndex !== null
    && status.nativeW2RosterSlotIndex !== undefined;
  const nativeW2Roles = status.nativeW2RosterRoles;
  const nativeW2SlotStale = status.nativeW2RosterSlotStale === true;
  const nativeRosterCandidates = nativeW2Roles
    ? nativeW2Roles.pickerCandidates.map(({ id }) => getDisciple(game, id)).filter(Boolean)
    : eligible;
  const selectedLeaderId = nativeW2Roles?.captainPersonId ?? status.leader?.id ?? null;
  const deputyIds = new Set(nativeW2Roles
    ? nativeW2Roles.deputies.map(({ personId }) => personId).filter((id) => Number.isSafeInteger(id) && id >= 0)
    : status.deputies.map((person) => person.id));
  const hasNativeDeputyHole = nativeW2Roles?.deputies.some(({ slotIndex: pIndex, personId }) => personId === null
    && game.nativeSaveMaps?.ints?.[`work2tar${status.nativeW2RosterSlotIndex}p${pIndex}`] === -1) ?? false;
  const deputySlotsFull = status.deputySlotCount >= status.deputySlotLimit && !hasNativeDeputyHole;
  const nativeW2SlotLabel = (slot) => {
    const captain = slot.roles?.captainPersonId === null
      ? null
      : getDisciple(game, slot.roles?.captainPersonId)?.name;
    const assignedDeputies = slot.roles?.deputies.filter(({ personId }) => Number.isSafeInteger(personId) && personId >= 0).length ?? 0;
    return `槽 ${slot.slotIndex}・隊長 ${captain ?? '未指派'}・副手 ${assignedDeputies}/${slot.roles?.deputySlotCount ?? 0}`;
  };
  const nativeW2SlotPicker = nativeW2Slots !== null || nativeW2SlotLinked
    ? `<label class="field-label exploration-native-slot-picker">已保存隊伍（依探索目標篩選）<select class="select-control" data-exploration-w2-roster-slot><option value="" ${nativeW2SlotLinked ? '' : 'selected'}>自行編組</option>${(nativeW2Slots ?? []).map((slot) => `<option value="${slot.slotIndex}" ${slot.slotIndex === status.nativeW2RosterSlotIndex ? 'selected' : ''}>${escapeHtml(nativeW2SlotLabel(slot))}</option>`).join('')}${nativeW2SlotStale ? `<option value="${status.nativeW2RosterSlotIndex}" selected disabled>槽 ${status.nativeW2RosterSlotIndex}・已改選其他目標</option>` : ''}</select><small>同一秘境可保存多支隊伍；選擇後即可編輯隊長與副手。</small></label>`
    : '';
  const explorationRoleControls = nativeW2SlotStale
    ? '<p class="exploration-native-slot-warning">此槽已改選其他目標。請選一個目前匹配的 已保存隊伍，或切回本機模擬隊伍後再編輯。</p>'
    : `<div class="exploration-party__fields"><label class="field-label">隊長・必須<select class="select-control" data-exploration-leader><option value="" ${selectedLeaderId === null ? 'selected' : ''}>尚未指定</option>${nativeRosterCandidates.map((person) => `<option value="${person.id}" ${selectedLeaderId === person.id ? 'selected' : ''}>${escapeHtml(person.name)}・${escapeHtml(REALMS[person.realm] ?? '未知')}・武力 ${fmt(person.attack)}</option>`).join('')}</select></label>
      <div class="exploration-deputies"><span class="field-label">副手・可複選・槽位 ${status.deputySlotCount}/${status.deputySlotLimit}${nativeW2Roles ? '・已保存名單' : ''}</span>${nativeRosterCandidates.filter((person) => person.id !== selectedLeaderId).map((person) => `<label class="exploration-deputy"><input type="checkbox" data-exploration-deputy="${person.id}" ${deputyIds.has(person.id) ? 'checked' : ''} ${!deputyIds.has(person.id) && deputySlotsFull ? 'disabled' : ''}><span><b>${escapeHtml(person.name)}</b><small>${escapeHtml(REALMS[person.realm] ?? '未知')}・武力 ${fmt(person.attack)}</small></span></label>`).join('') || `<small class="exploration-empty">${nativeW2Roles ? '目前沒有符合隊伍條件的候選人。' : '目前沒有可派遣的內門弟子。'}</small>`}</div></div>`;
  const progressByTarget = game.exploration.progressByTarget;
  const displayedProgressForTarget = (item) => item.id === target.id
    ? status.progress
    : (progressByTarget[item.id] ?? 0);
  const rewardSummary = target.nativeRewards.map(({ resourceId, amount }) => `${nativeResourceLabel(resourceId)} ×${fmt(amount)}`).join(' ・ ');
  const statusActive = status.nativeW2ProgressLedger ? status.nativeW2LedgerWillUpdate : status.running;
  const nativeW2GateConflict = status.nativeW2ProgressLedger
    && status.nativeW2LedgerWillUpdate
    && !status.nativeW2EligibilityMet;
  const statusLabel = status.nativeW2ProgressLedger
    ? nativeW2GateConflict
      ? '已有進度仍會增加・隊伍條件不足'
      : status.nativeW2LedgerWillUpdate ? '探索進行中・獎勵為估算' : '探索暫停・進度未增加'
    : status.running ? '探索進行中・獎勵為估算' : '尚未開始探索';
  const statusText = nativeW2GateConflict
    ? `${status.blockedReason} 已保存的進度仍會沿用隊伍速度更新，請檢查隊伍設定。`
    : status.nativeW2ProgressLedger
      ? '目前顯示已保存的隊伍速度與各目標進度。'
      : status.running ? '隊長境界與隊伍武力已達門檻；本旬進度依估算模型推進。' : status.blockedReason;

  return `<div class="page-stack"><div class="page-title"><div><span class="eyebrow">秘境探索</span><h1>秘境名錄</h1><p>八個一般秘境的境界門檻、最低武力、累積進度門檻與可能獎勵。</p></div><div class="page-title__badge"><span>已映射目標</span><b>${EXPLORATION_TARGETS.length}<i> 處</i></b></div></div>
    <section class="panel exploration-disclosure"><span class="guide-icon">i</span><p>派遣內門弟子、安排隊長並達到所選秘境的境界與武力門檻後，即可探索。進度按旬累積；切換目標時各地進度分開保存，離隊後也不會清除。本機版的探索速度與獎勵為估算值，尚未與原作逐項比對；副手最多 10 位。</p></section>
    <section class="panel exploration-party"><div class="panel-heading"><div><span class="eyebrow">秘境探索隊伍</span><h2>隊長與副手</h2></div><span class="soft-count ${statusActive ? 'is-active' : 'is-stalled'}">${statusLabel}</span></div>
      ${nativeW2SlotPicker}${nativeW2Slots?.length === 0 ? '<small class="exploration-native-slot-note">目前沒有探索隊伍選擇此秘境；可在五峰營運頁設定，或使用本機模擬隊伍。</small>' : ''}
      ${nativeW2Roles ? '<small class="exploration-native-slot-note">此編組使用已保存的隊長與副手名單；更改人選後會同步保存。</small>' : ''}
      ${explorationRoleControls}
      <div class="exploration-status ${statusActive ? 'is-running' : 'is-stalled'}" aria-live="polite"><div class="exploration-status__copy"><b>${escapeHtml(statusLabel)}</b><span>${escapeHtml(statusText)}</span></div><div class="exploration-progress"><div class="exploration-progress__bar"><span style="width:${status.progressPercent.toFixed(2)}%"></span></div><small>${status.nativeW2ProgressLedger ? '已保存進度' : '本旬估算進度'} ${fmtNativeRate(status.progress)} / ${fmtNativeRate(status.requiredProgress)}（完成所需進度）</small></div><dl class="exploration-facts exploration-facts--compact"><div><dt>隊伍效率</dt><dd>${fmtNativeRate(status.roleScore)} <small>${status.nativeW2ProgressLedger ? `已保存速度增量 ${fmtNativeRate(status.efficiency)} / 旬` : `估算速度 ${fmtNativeRate(status.efficiency)} / 旬`}</small></dd></div><div><dt>隊伍總武力</dt><dd>${fmtNativeRate(status.totalAttack)} <small>/ ${fmt(status.minimumAttack)}</small></dd></div><div><dt>${status.nativeW2ProgressLedger ? '完成次數' : '已完成次數'}</dt><dd>${fmt(status.completionCount)} <small>次</small></dd></div></dl></div>
    </section>
    <div class="exploration-grid"><section class="panel exploration-target-panel"><div class="panel-heading"><div><span class="eyebrow">一般秘境</span><h2>選擇探索目標</h2></div></div><div class="exploration-target-list">${EXPLORATION_TARGETS.map((item) => `<button class="exploration-target ${item.id === target.id ? 'is-selected' : ''}" data-action="exploration-pick" data-target="${item.id}" aria-pressed="${item.id === target.id}"><span class="exploration-target__index">${String(item.index + 1).padStart(2, '0')}</span><span><b>${escapeHtml(item.name)}</b><small>隊長 ${escapeHtml(REALMS[item.nativeLeaderRealm] ?? '未知')} 以上・最低武力 ${fmt(item.nativeMinimumAttack)}・進度 ${fmtNativeRate(displayedProgressForTarget(item))}</small></span><span class="exploration-target__arrow">›</span></button>`).join('')}</div></section>
      <section class="panel exploration-detail"><div class="panel-heading"><div><span class="eyebrow">秘境資料・第 ${target.index + 1} 項</span><h2>${escapeHtml(target.name)}</h2></div><span class="soft-count">可能獎勵</span></div><dl class="exploration-facts"><div><dt>隊長境界門檻</dt><dd>${escapeHtml(REALMS[target.nativeLeaderRealm] ?? '未知')} 以上</dd></div><div><dt>最低武力值</dt><dd>${fmt(target.nativeMinimumAttack)}</dd></div><div><dt>完成門檻</dt><dd>${fmtNativeRate(target.nativeWorktimeValue)} <small>每旬增加</small></dd></div><div><dt>${status.nativeW2ProgressLedger ? '隊伍已保存進度' : '此目標探索進度'}</dt><dd>${fmtNativeRate(status.progress)} <small>/ 所需進度</small></dd></div></dl><div class="reward-preview exploration-rewards"><span>可能獲得的資源</span><p>${escapeHtml(rewardSummary)}</p><small>獎勵數量依本機原型估算；原作實際掉落與亂數仍未比對。</small></div></section></div>
    <section class="panel exploration-special"><div class="panel-heading"><div><span class="eyebrow">鎖妖塔</span><h2>${escapeHtml(SPECIAL_EXPLORATION_TARGETS[0].name)}</h2></div><span class="soft-count">尚未開放探索</span></div><p>鎖妖塔目前只完成隊伍編組預覽，探索資格、進度、戰鬥與獎勵尚未實作。選擇本項不會開始探索。</p><button class="button button--quiet button--small" data-action="exploration-pick" data-target="lock-tower">開啟鎖妖塔編組預覽 <span>→</span></button></section>
  </div>`;
}

function nativeBookDetails(technique) {
  const record = technique.nativeBookRecord;
  if (!record) {
    const missingLabels = {
      nativeLinggenFlags: '八格原生靈根旗標',
      linggenId: '原生靈根索引',
      nativeLevelL: '原生等級欄位',
      rng: '可用亂數來源',
    };
    const missing = missingLabels[technique.nativeGenerationReason] ?? '原生生成輸入';
    return `原生書名、條件與效果尚未生成；缺少${missing}，沒有套用加成。`;
  }
  const requiredRoots = record.cond.c1.flatMap((value, index) => value === 2 ? [index] : []);
  const requiredLinggenIds = record.cond.c2.flatMap((value, index) => value === 2 ? [index] : []);
  const requiredLevelSlots = record.cond.c3.flatMap((value, index) => value === 2 ? [index] : []);
  const effectIndex = record.selectedEffectIndex;
  const effectValue = record.effect[effectIndex];
  const recipients = technique.nativeEffectRecipients;
  const recipientSummary = recipients
    ? `套用結果：${recipients.applied} 人符合、${recipients.conditionMismatch} 人條件不符、${recipients.unknown} 人資料不足。`
    : '';
  const titleSummary = record.titleKnown ? '原生書名與卷號規則已還原' : '舊版書名待還原';
  const scaleSummary = record.effectScaleConfidence === 'hash-pinned-arm64-field-load'
    ? '作者 _level_l（+0xD8）欄位讀取與乘入效果公式已由雜湊固定的 ARM64／IL2CPP 資料確認'
    : '舊存檔作者等級倍率沿用資料流推論標記';
  return `${titleSummary}・條件槽 c1[${requiredRoots.join(',')}] / c2[${requiredLinggenIds.join(',')}] / c3[${requiredLevelSlots.join(',')}] 要求值為 2・effect[${effectIndex}] ${fmtEffect(effectValue)}（${scaleSummary}）・Unity 隨機狀態與原作輸出未比對。${recipientSummary}`;
}

function bookWriterOption(person, retained = false) {
  const capacity = getNativeBookWritingCapacity(person);
  const capacityText = capacity.status === 'known' ? `著作 ${capacity.count}/${capacity.limit} 卷` : '著作上限未核實';
  return `<option value="${person.id}" ${game.bookWriterId === person.id ? 'selected' : ''} ${retained ? 'disabled' : ''}>${retained ? '既有派遣・' : ''}${escapeHtml(person.name)}・${escapeHtml(realmName(person))}（已累積 ${person.nativeBookWriteProgress}/360 旬・${capacityText}）</option>`;
}

function libraryPage() {
  const mentors = game.disciples.filter((item) => item.alive && !item.leave && item.realm >= 1 && !item.legacyPassed);
  const heirs = game.disciples.filter((item) => item.alive && !item.leave);
  const writers = game.disciples.filter((person) => isNativeBookWriterEligible(person, game));
  const writer = game.bookWriterId === null ? null : getDisciple(game, game.bookWriterId) ?? null;
  const retainedWriter = writer && !writers.some((person) => person.id === writer.id);
  const retainedWriterOption = retainedWriter ? bookWriterOption(writer, true) : '';
  const progress = writer?.nativeBookWriteProgress ?? 0;
  const remainingXuns = Math.max(0, 360 - progress);
  return `<div class="page-stack"><div class="page-title"><div><span class="eyebrow">道統延續</span><h1>功法與傳承</h1><p>派遣內門弟子常駐藏書閣撰寫功法；成書後依原生條件惠及宗門弟子。</p></div><div class="page-title__actions"><button class="button button--quiet button--small" data-action="tab" data-tab="market">前往百寶閣 <span>→</span></button><div class="page-title__badge"><span>藏經閣卷目</span><b>${game.techniques.length}<i> 卷</i></b></div></div></div>
    <div class="library-grid"><section class="panel library-panel"><div class="panel-heading"><div><span class="eyebrow">典籍珍藏</span><h2>藏書閣</h2></div><span class="soft-count">撰寫需 10 年</span></div><div class="book-writer-control"><label class="field-label" for="library-writer">常駐撰寫者</label><select id="library-writer" class="select-control" data-book-writer><option value="-1" ${game.bookWriterId === null ? 'selected' : ''}>不派遣（暫停撰寫，保留所有進度）</option>${retainedWriterOption}${writers.map((person) => bookWriterOption(person)).join('')}</select>${writer ? `<div class="book-writing-status"><div><b>${escapeHtml(writer.name)}正在撰寫</b><span>${progress} / 360 旬・尚餘 ${remainingXuns} 旬</span></div><progress max="360" value="${progress}" aria-label="功法撰寫進度"></progress></div>` : '<p class="library-footnote">目前無人撰寫；更換撰寫者不會清除任何人的進度。</p>'}</div><div class="technique-list">${game.techniques.map((technique) => `<article class="technique-card ${technique.nativeWritten ? 'technique-card--written' : ''}"><span class="technique-card__seal">經</span><div><b>${escapeHtml(technique.name)}</b><small>${escapeHtml(technique.description)}</small><span>${technique.nativeImportedRecord ? '原生存檔典籍・匯入時依全域條件重算；效果索引未命名' : technique.nativeWritten ? escapeHtml(nativeBookDetails(technique)) : `原型估算卷目・修煉效率 +${Math.round(technique.cultivation * 100)}%・突破效果 +${technique.effects.reduce((a, b) => a + b, 0)}%`}</span></div></article>`).join('')}</div></section>
      <section class="panel legacy-panel"><div class="panel-heading"><div><span class="eyebrow">師承與衣缽</span><h2>修行傳承</h2></div><span class="legacy-symbol">∞</span></div><p>築基以上的弟子可將心得傳給門中後輩，增進其心境與突破效果。</p><form id="legacy-form" class="legacy-form"><label>傳承者<select class="select-control" name="mentor">${mentors.map((item) => `<option value="${item.id}">${escapeHtml(item.name)}・${escapeHtml(realmName(item))}</option>`).join('')}</select></label><span class="legacy-arrow">→</span><label>承接弟子<select class="select-control" name="heir">${heirs.map((item) => `<option value="${item.id}">${escapeHtml(item.name)}・${escapeHtml(realmName(item))}</option>`).join('')}</select></label><button class="button button--quiet button--wide" type="submit" ${mentors.length ? '' : 'disabled'}>託付衣缽 <span>→</span></button></form><div class="legacy-footnote">傳承會記入宗門記事，並保存在存檔中。</div></section>
      <section class="panel merit-panel"><div class="merit-panel__icon">✹</div><div class="merit-panel__content"><span class="eyebrow">輪迴功德台</span><h2>突破護持・第 ${game.meritLevels.breakthrough} 階</h2><p>每次升級，宗門弟子突破成功率增加 1%。新輪迴中可保留設施等級。</p><small>下一階消耗：${5 + game.meritLevels.breakthrough * 5} 點功德</small></div><div class="merit-panel__action"><b>${fmt(game.resources.merit)}<i> 功德</i></b><button class="button button--gold button--small" data-action="upgrade-merit">升級 <span>→</span></button></div></section>
      <section class="panel equipment-panel"><div class="panel-heading"><div><span class="eyebrow">宗門庫房</span><h2>法器清單</h2></div><button class="button button--quiet button--small" data-action="craft-gear" data-level="0">隨機打造階序 0 法器 <span>＋</span></button></div><div class="equipment-list">${equipmentInventoryHtml()}</div><p class="equipment-footnote">選擇弟子名冊中的弟子，即可為其更換法器；解除所屬的法器不列入庫房。</p></section></div>
    <p class="prototype-note"><span>i</span> 已還原 360 旬撰寫週期、條件槽生成路徑、單一效果槽抽樣、書名卷號與境界著作上限；作者 _level_l（+0xD8）欄位讀取及乘入效果公式已由雜湊固定的 ARM64／IL2CPP 資料確認。Unity 隨機狀態、原作生成結果及部分作者欄位仍待核實。</p></div>`;
}

function nativeArchiveFieldList(record) {
  return `<dl class="native-archive-fields">${Object.entries(record ?? {}).map(([key, value]) => `<div><dt>${escapeHtml(key)}</dt><dd>${escapeHtml(nativeArchiveValueText(value))}</dd></div>`).join('')}</dl>`;
}

function nativeArchiveHistoryDisplayContext(archive, sourceArchive = archive) {
  const byId = new Map();
  for (const source of [nativeArchiveLivePersonRecords(archive), archive?.deadpersons_n_value?.records]) {
    if (!Array.isArray(source)) continue;
    for (const person of source) {
      if (!Number.isSafeInteger(person?.id)) continue;
      const rows = byId.get(person.id) ?? [];
      rows.push(person);
      byId.set(person.id, rows);
    }
  }
  const people = new Map([...byId.entries()]
    .filter(([, rows]) => rows.length === 1)
    .map(([personId, [person]]) => [personId, {
      ...person,
      fami: Number.isSafeInteger(person._fami) ? person._fami : person.fami,
      nativeOnStar: Boolean(person._onstar),
    }]));
  const books = (Array.isArray(archive?.books_n_value?.records) ? archive.books_n_value.records : [])
    .filter((book) => Number.isSafeInteger(book?.id) && typeof book._name === 'string' && book._name.length > 0)
    .map((book) => ({ id: book.id, name: book._name }));
  const equipment = Array.from({ length: 5 }, (_, categoryId) => {
    const records = Array.isArray(archive?.[`equips${categoryId}_n_value`]?.records)
      ? archive[`equips${categoryId}_n_value`].records : [];
    const lastRecordById = new Map();
    for (const item of records) {
      if (Number.isSafeInteger(item?.id) && item.id >= 0) lastRecordById.set(item.id, item);
    }
    const sourceRecords = Array.isArray(sourceArchive?.[`equips${categoryId}_n_value`]?.records)
      ? sourceArchive[`equips${categoryId}_n_value`].records : [];
    const sourceLastRecordById = new Map();
    for (const item of sourceRecords) {
      if (Number.isSafeInteger(item?.id) && item.id >= 0) sourceLastRecordById.set(item.id, item);
    }
    return [...lastRecordById.entries()].map(([nativeId, item]) => ({
      categoryId,
      nativeId,
      nativeName: typeof item._name === 'string' ? item._name : null,
      nativeNameKnown: typeof item._name === 'string' && item._name.length > 0,
      nativeColorLevel: Number.isSafeInteger(item.level) ? item.level : null,
      nativeType1: Number.isSafeInteger(item.type1) ? item.type1 : null,
      subtypeId: Number.isSafeInteger(item.type1) ? item.type1 : null,
      nativeRecord: sourceLastRecordById.get(nativeId) ?? null,
      nativeArchiveManaged: true,
    }));
  }).flat();
  const legacies = Array.isArray(archive?.legacys_n_value?.records) ? archive.legacys_n_value.records : [];
  const archiveSectName = archive?.maps?.helps?.homename;
  const importedSectName = game?.nativeSaveMaps?.helps?.homename;
  const sectName = [archiveSectName, importedSectName]
    .find((value) => typeof value === 'string' && value.length > 0) ?? null;
  return { people, books, equipment, legacies, sectName };
}

function nativeArchiveHistoryDisplay(record, context) {
  const historyRecord = nativeArchivePersonalHistoryRecord(record);
  if (!historyRecord) return null;
  const display = nativePersonHistoryDisplay(historyRecord, {
    ...context,
    includeYearPrefix: true,
    rng: nativeUnityRandom,
  });
  if (display?.equipmentNameSource === 'native-equip-initname') {
    context.archiveNameCacheDirty = true;
  }
  return display ? {
    ...display,
    capturedSeason: historyRecord.season,
    yearSource: 'native-persons-log-row',
    timeSource: 'native-persons-log-row',
  } : null;
}

function nativeArchivePage() {
  if (nativeArchiveLoading) {
    return '<div class="page-stack"><div class="page-title"><div><span class="eyebrow">唯讀原生資料</span><h1>原生封存查閱</h1><p>正在從此瀏覽器的 IndexedDB 載入本機封存。</p></div></div><section class="panel empty-panel">載入 18 張原生表格…</section></div>';
  }
  if (!nativeArchiveCache) {
    return `<div class="page-stack"><div class="page-title"><div><span class="eyebrow">唯讀原生資料</span><h1>原生封存查閱</h1><p>逝者名冊與原生記事保留於原始表；先匯入原生存檔才能在此瀏覽。</p></div><button class="button button--quiet" data-action="native-archive-close">返回 <span>↩</span></button></div><section class="panel empty-panel">沒有可讀取的本機原生封存。請先到「設置與存檔」預覽並匯入原生存檔。</section></div>`;
  }

  const deathProjection = projectNativeDeadPersonArchive(nativeArchiveCache, game);
  const archive = deathProjection.archive;
  const historyDisplayContext = nativeArchiveViewKind === 'history'
    ? nativeArchiveHistoryDisplayContext(archive, nativeArchiveCache)
    : null;
  const view = getNativeArchiveView(archive, {
    view: nativeArchiveViewKind,
    query: nativeArchiveQuery,
    page: nativeArchivePageIndex,
    historyTextForRecord: historyDisplayContext
      ? (record) => nativeArchiveHistoryDisplay(record, historyDisplayContext)?.text ?? ''
      : null,
  });
  nativeArchivePageIndex = view.page;
  const selected = view.records.find(({ sourceIndex }) => sourceIndex === nativeArchiveSelectedIndex) ?? null;
  const count = view.filteredTotal;
  const searchLabel = view.view === 'deadPeople' ? '姓名、人物 ID、境界或事件號' : '人物 ID、姓名、原生記事 payload 或已確認文案';
  const recordRows = view.records.map(({ record, sourceIndex, personCandidate }) => {
    const isSelected = sourceIndex === nativeArchiveSelectedIndex;
    if (view.view === 'history') {
      const payload = nativeArchiveHistoryPayload(record);
      const event = nativeArchiveHistoryHeader(record);
      const historyDisplay = event ? nativeArchiveHistoryDisplay(record, historyDisplayContext) : null;
      const formatterBindings = event?.personalFormatterResourceBindings ?? [];
      const formatterKeys = formatterBindings.map(({ key }) => key).join('、');
      const resourceCandidateCount = event?.localizedTextResourceCandidates?.length ?? 0;
      const historyReferenceUnresolved = historyDisplay && [
        historyDisplay.partnerPersonResolved,
        historyDisplay.sourcePersonResolved,
        historyDisplay.heirPersonResolved,
      ].some((resolved) => resolved === false);
      const candidatePersonText = personCandidate?.status === 'unique'
        ? `・${personCandidate.candidates[0].source === 'live-roster' ? '現存' : '逝者'}名冊唯一 ID 對應 ${escapeHtml(personCandidate.candidates[0].name)}`
        : personCandidate?.status === 'ambiguous'
          ? `・人物 ID 命中 ${personCandidate.candidates.length} 筆名冊，保留原始欄位`
          : personCandidate?.status === 'unmatched'
            ? '・名冊中沒有此 ID 的名稱候選'
            : '';
      const eventLabel = event
        ? `記事列格式已確認・人物 ID #${event.personId}・原生年份 ${event.nativeYear}・事件碼 #${event.eventCode}${historyDisplay ? `・${historyDisplay.segments ? 'formatter 段落已重建' : '已確認文案片段'}${historyReferenceUnresolved ? '・部分人物參照未命中' : ''}` : ''}${formatterKeys ? `・個人 formatter 鍵 ${escapeHtml(formatterKeys)}` : ''}${resourceCandidateCount ? `・eventt 文字候選 ${resourceCandidateCount} 段` : ''}${candidatePersonText}`
        : '欄位格式待確認';
      const rowTitle = historyDisplay?.text || `原生記事・payload ${nativeArchiveValueText(payload)}`;
      return `<button class="native-archive-row ${isSelected ? 'is-selected' : ''}" data-action="native-archive-select" data-index="${sourceIndex}" aria-pressed="${isSelected}"><span class="native-archive-row__index">#${fmt(sourceIndex + 1)}</span><span><b>${escapeHtml(rowTitle)}</b><small>persons_log 第 ${fmt(sourceIndex + 1)} 列・${eventLabel}</small></span></button>`;
    }
    const name = nativeArchivePersonName(record);
    const realm = REALMS[record?._level_l] ?? `境界索引 ${nativeArchiveValueText(record?._level_l)}`;
    const stage = REALM_STAGES[record?._level_l]?.[record?._level_s] ?? `層級 ${nativeArchiveValueText(record?._level_s)}`;
    const status = [record?._live === false ? '非存活' : 'live 欄位為真', record?._leave ? '已離宗' : '', record?._fly ? '已飛升' : '']
      .filter(Boolean).join('・');
    const projectedLabel = deathProjection.projectedIds.has(record?.id) ? '・本機死亡狀態投影' : '';
    return `<button class="native-archive-row ${isSelected ? 'is-selected' : ''}" data-action="native-archive-select" data-index="${sourceIndex}" aria-pressed="${isSelected}"><span class="native-archive-row__index">#${fmt(record?.id)}</span><span><b>${escapeHtml(name)}</b><small>${escapeHtml(realm)}・${escapeHtml(stage)}・${fmt(record?._age)} 歲・${escapeHtml(status)}${projectedLabel}</small></span></button>`;
  }).join('');
  const details = selected
    ? view.view === 'history'
      ? (() => {
        const event = nativeArchiveHistoryHeader(selected.record);
        const historyDisplay = event ? nativeArchiveHistoryDisplay(selected.record, historyDisplayContext) : null;
        const personCandidate = selected.personCandidate;
        const personalPayloadDetails = event
          ? `<p class="native-archive-unknown">person.history formatter 輸入：${escapeHtml(nativeArchiveValueText(event.personalHistoryPayload))}；infohistory.re 以索引 ${event.personalHistoryEventIndex} 讀取事件碼。原始尾欄仍完整保留；只有已確認欄位映射才用於下方文案。</p>`
          : '';
        const historyDisplayDetails = historyDisplay
          ? `<section class="native-archive-history-preview"><span>個人記事・${historyDisplay.segments ? '原生 formatter 段落' : '已確認文案片段'}</span><p>${renderNativeHistorySegments(historyDisplay, { wrapPlainSegments: false })}</p><small>年份取自 persons_log 原生列；文字依已確認分支重建。缺失或重複人物 ID 不會猜姓名，未解析 token 會保留空值。</small></section>`
          : event
            ? '<p class="native-archive-unknown">尚未重建此列文案：事件分支、尾欄格式或需要的原生人物／典籍參照尚未全部確認。</p>'
            : '';
        const resourceCandidates = event?.localizedTextResourceCandidates ?? [];
        const formatterBindings = event?.personalFormatterResourceBindings ?? [];
        const personCandidateDetails = personCandidate?.status === 'unique'
          ? `<p class="native-archive-unknown">原生記事首欄已由 person.addhistory 的 ID 前綴確認為 person.id；人物 ID #${fmt(personCandidate.personId)} 在本次匯入的${personCandidate.candidates[0].source === 'live-roster' ? '現存' : '逝者'}名冊中唯一對應「${escapeHtml(personCandidate.candidates[0].name)}」。</p>`
          : personCandidate?.status === 'ambiguous'
            ? `<p class="native-archive-unknown">人物 ID #${fmt(personCandidate.personId)} 同時命中多筆名冊記錄，保留原始欄位，不選定人物。</p>`
            : personCandidate?.status === 'unmatched'
              ? `<p class="native-archive-unknown">人物 ID #${fmt(personCandidate.personId)} 在匯入的現存與逝者名冊中均無名稱候選；原始欄位照常保留。</p>`
              : '';
        const formatterBindingsDetails = formatterBindings.length
          ? `<details class="native-history-resource-candidates"><summary>個人 formatter 已確認資源鍵 ${formatterBindings.length} 個</summary><p>person.addhistory 把同一個帶年份的 payload 加入 person.history，並另加 person.id 後寫入 persons_log；下列 infohistory.re 分支鍵可對應此列事件。原生版面與換行仍未比對。</p><ul>${formatterBindings.map(({ key, text, condition }) => `<li><code>${escapeHtml(key)}</code><span>${escapeHtml(condition)}・${escapeHtml(text)}</span></li>`).join('')}</ul></details>`
          : '';
        const resourceCandidatesDetails = resourceCandidates.length
          ? `<details class="native-history-resource-candidates"><summary>eventt 文字欄位候選 ${resourceCandidates.length} 段</summary><p>依欄位名稱 eventt＋事件碼＋variant 數字篩選；只有上方列出的 formatter 綁定鍵有分支讀取證據，其餘仍是資源候選。</p><ul>${resourceCandidates.map(({ key, variant, text }) => `<li><code>${escapeHtml(key)}</code><span>variant ${fmt(variant)}・${escapeHtml(text)}</span></li>`).join('')}</ul></details>`
          : '';
        const note = event
          ? `原作 person.addhistory 會從 root.ints["year"] 讀取年份，將 [year, event-code, tail...] 加入 person.history，再另加 person.id 組成 [person.id, year, event-code, tail...] JSON 列。root.qsavegame 已由原始 ARM64 確認會把 dns.saveinfolog 寫入 persons_log.sa；欄位格式、表格綁定及年份精度因此已確認。root.redate 依 time 推導 year = floor(time / 36) + 1，所以記事列只有年份，不含月份或旬。證據見 native-person-history-year-analysis.json。此頁保留完整原始陣列；只有個人 formatter 分支、尾欄順序及所需參照均確認的事件才重建文案，事件呼叫前年份刷新時機與原生版面仍待比對。`
          : '原始數值陣列照原順序保留；目前沒有足夠證據判定此列是否符合已解出的記事格式。';
        return `<section class="panel native-archive-detail"><div class="panel-heading"><div><span class="eyebrow">persons_log 第 ${fmt(selected.sourceIndex + 1)} 列</span><h2>原生記事列・人物 ID #${event ? fmt(event.personId) : '未解析'}</h2></div></div>${personCandidateDetails}${personalPayloadDetails}${historyDisplayDetails}<p class="native-archive-unknown">${escapeHtml(note)}</p>${formatterBindingsDetails}${resourceCandidatesDetails}${nativeArchiveFieldList(selected.record)}</section>`;
      })()
      : `<section class="panel native-archive-detail"><div class="panel-heading"><div><span class="eyebrow">原生逝者・ID ${fmt(selected.record?.id)}</span><h2>${escapeHtml(nativeArchivePersonName(selected.record))}</h2></div><span class="soft-count">${deathProjection.projectedIds.has(selected.record?.id) ? '本機投影' : '唯讀'}</span></div><p class="native-archive-unknown">${deathProjection.projectedIds.has(selected.record?.id) ? '以匯入時的原生人物列為底，投影已確認的 _live、_exp、_level_l、_level_s、_atk、_feel、_job、onchange、equip 五槽清空，以及可確認的原生法器 _owner 轉交；本輪死亡影響到的關係對象也會投影已確認的 _feel、_level_s 與 onchange。來源欄位不完整或本機持有人未知時會保留原始值；死亡原因、原生記事年份與其他未映射副作用仍未重建。' : '此檢視讀取 deadpersons_n_value 原始記錄，不會把逝者加入可操作弟子或重算死亡原因。'}</p>${nativeArchiveFieldList(selected.record)}</section>`
    : '<section class="panel native-archive-detail empty-panel">選取左側一筆原生記錄，檢視其完整欄位。</section>';
  const pagination = `<div class="roster-pagination"><span>第 ${view.page + 1} / ${view.pageCount} 頁・顯示 ${fmt(view.records.length)} / ${fmt(count)} 筆${nativeArchiveQuery ? `（原表 ${fmt(view.total)} 筆）` : ''}</span><div><button class="button button--quiet button--small" data-action="native-archive-page" data-page="${view.page - 1}" ${view.page === 0 ? 'disabled' : ''}>上一頁</button><button class="button button--quiet button--small" data-action="native-archive-page" data-page="${view.page + 1}" ${view.page + 1 >= view.pageCount ? 'disabled' : ''}>下一頁</button></div></div>`;
  const skippedProjectionNote = deathProjection.skippedIds.size
    ? `另有 ${fmt(deathProjection.skippedIds.size)} 筆死亡 ID 因缺少匯入時保存的原生來源列而未投影。`
    : '';
  const limitation = view.view === 'deadPeople'
    ? `逝者原始欄位可查閱；本機現存人物與死亡投影涵蓋來源欄位完整時已確認的 _exp、境界、層級、攻擊、心情、職業與存活狀態，以及死亡佇列中的 onchange、五個 equip 空槽與可確認的裝備持有人轉交；關係變更、其他副作用與原生歷史時間仍未映射。${skippedProjectionNote}`
    : 'person.addhistory 到 persons_log.sa 的序列化鏈已確認；已確認欄位與資源的個人記事會重建文字，其餘列保留原始 payload。事件前年份刷新順序與原生版面仍待還原。';
  if (historyDisplayContext?.archiveNameCacheDirty) {
    historyDisplayContext.archiveNameCacheDirty = false;
    void persistGame(game, nativeArchiveCache);
  }
  return `<div class="page-stack"><div class="page-title"><div><span class="eyebrow">${view.view === 'deadPeople' && deathProjection.projectedIds.size ? '原生資料與本機投影' : '唯讀原生資料'}・${escapeHtml(view.tableName)}</span><h1>原生封存查閱</h1><p>${escapeHtml(limitation)}</p></div><button class="button button--quiet" data-action="native-archive-close">返回 <span>↩</span></button></div><div class="native-archive-tabs" role="group" aria-label="封存資料類型"><button class="button ${view.view === 'deadPeople' ? 'button--gold' : 'button--quiet'}" data-action="native-archive-kind" data-view="deadPeople">逝者名冊 <span>${fmt(getNativeArchiveView(archive, { view: 'deadPeople' }).total)}</span></button><button class="button ${view.view === 'history' ? 'button--gold' : 'button--quiet'}" data-action="native-archive-kind" data-view="history">原生記事 <span>${fmt(getNativeArchiveView(archive, { view: 'history' }).total)}</span></button></div><section class="panel native-archive-search"><form id="native-archive-search"><label class="field-label" for="native-archive-query">搜尋${escapeHtml(searchLabel)}</label><div><input id="native-archive-query" name="query" value="${escapeHtml(nativeArchiveQuery)}" autocomplete="off" placeholder="輸入${escapeHtml(searchLabel)}" /><button class="button button--small button--gold" type="submit">搜尋</button><button class="button button--small button--quiet" type="button" data-action="native-archive-clear">清除</button></div></form></section><div class="native-archive-layout"><section class="panel native-archive-list"><div class="native-archive-records">${recordRows || `<p class="empty-panel">沒有符合條件的${view.descriptor.emptyLabel}。</p>`}</div>${pagination}</section>${details}</div><p class="prototype-note"><span>i</span>本頁以 IndexedDB 原始 JSON 為底；現存人物欄位與死亡佇列會投影到副本。事件14首次顯示空裝備名稱時，依原生 getter 惰性生成並快取 _name／soulname 至本機封存；這不修改原 App 存檔。匯出為 decoded JSON，並非可直接還原到原 App 的存檔；其他未映射欄位保留來源值。</p></div>`;
}

function renderNativeHistorySegments(entry, { wrapPlainSegments = true } = {}) {
  const renderNativeRichText = (value) => escapeHtml(value)
    .replace(/&lt;color=(#[\da-f]{6})&gt;/gi, '<span style="color:$1">')
    .replace(/&lt;\/color&gt;/gi, '</span>');
  const infoReferences = new Map((entry.infoPersonReferences ?? [])
    .filter((reference) => Number.isSafeInteger(reference?.segmentIndex)
      && Number.isSafeInteger(reference?.personId))
    .map((reference) => [reference.segmentIndex, reference.personId]));
  const segments = Array.isArray(entry?.segments) ? entry.segments : [entry?.text ?? ''];
  return segments.map((segment, index) => {
    const personId = infoReferences.get(index);
    const person = personId === undefined ? null : getDisciple(game, personId);
    if (!person) return wrapPlainSegments
      ? `<span data-native-history-segment="${index}">${renderNativeRichText(segment)}</span>`
      : renderNativeRichText(segment);
    return `<button type="button" class="native-info-person" data-action="native-history-person" data-person-id="${person.id}" data-native-history-segment="${index}" aria-label="查看${escapeHtml(segment)}資料">${renderNativeRichText(segment)}</button>`;
  }).join('');
}

function chroniclePage() {
  const archiveCount = game.nativeImportMetadata?.historyRecordsAvailable ?? 0;
  const nativeCombatVictoryEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 1)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectCombatVictoryDisplay(entry))
    .filter(Boolean);
  const nativeCombatVictoryHistory = nativeCombatVictoryEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 1</span><h2>討伐勝利與戰利品</h2></div><span class="soft-count">${fmt(nativeCombatVictoryEntries.length)} 則</span></div><div class="native-chronicle-list">${nativeCombatVictoryEntries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="1"><p class="native-chronicle-entry__text">${escapeHtml(entry.nativeText)}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 1 文字依原生 history.re 分段重建，戰利品格式為「資源X數量 」並保留零數量項。原版歷史頁的換行與版面尚未核對。</p></section>`
    : '';
  const nativeBreakthroughChanceEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => [29, 30, 31].includes(entry?.eventId))
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectBreakthroughChanceDisplay(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeBreakthroughChanceHistory = nativeBreakthroughChanceEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 29／30／31</span><h2>修煉頓悟與突破機率</h2></div><span class="soft-count">${fmt(nativeBreakthroughChanceEntries.length)} 則</span></div><div class="native-chronicle-list">${nativeBreakthroughChanceEntries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="${entry.eventId}"><p class="native-chronicle-entry__text">${renderNativeHistorySegments(entry)}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 29–31 的宗門記事依 person.adday 的 root.addhistorya payload 與 history.re 分支重建；年份取 addhistorya 同步格式化時的 root.ints["year"] 快照。原 App 換行與受控顯示尚未比對。</p></section>`
    : '';
  const nativeCombatAndBreakthroughHistory = nativeCombatVictoryHistory + nativeBreakthroughChanceHistory;
  const nativeGuestDepartureEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 63 || entry?.eventId === 64)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectGuestDepartureDisplay(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeGuestDepartureHistory = nativeGuestDepartureEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 63／64</span><h2>魔修闖山與弟子被擄</h2></div><span class="soft-count">${fmt(nativeGuestDepartureEntries.length)} 則</span></div><div class="native-chronicle-list">${nativeGuestDepartureEntries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="${entry.eventId}"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${renderNativeHistorySegments(entry)}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 63／64 依原生五段／七段順序顯示；來源人物使用 info 姓名欄位並提供本機詳情入口，目標使用 name token 並保留 on-star。64 會再次輸出被擄弟子姓名；原生點擊後面板與版面仍未確認。年份採本機事件日曆，原生 root.ints["year"] 刷新時序仍未知。</p></section>`
    : '';
  const nativeGuestCreationConflictEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 54)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectGuestCreationConflictDisplay(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeGuestCreationConflictHistory = nativeGuestCreationConflictEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 54</span><h2>訪客搶奪秘境機緣</h2></div><span class="soft-count">${fmt(nativeGuestCreationConflictEntries.length)} 則</span></div><div class="native-chronicle-list">${nativeGuestCreationConflictEntries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="54"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${renderNativeHistorySegments(entry)}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 54 的五格輸出、目標 name 與訪客 info 依固定版本 history.re 分支還原；info 姓名可開啟本機詳情。年份取記事格式化當下保存的原生快取；原 App 實際換行與面板行為尚未比對。</p></section>`
    : '';
  const nativeGuestEvent59Entries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 59)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectGuestEvent59Display(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeGuestEvent59History = nativeGuestEvent59Entries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 59</span><h2>客卿關係糾紛</h2></div><span class="soft-count">${fmt(nativeGuestEvent59Entries.length)} 則</span></div><div class="native-chronicle-list">${nativeGuestEvent59Entries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="59"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${renderNativeHistorySegments(entry)}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 59 的六欄 payload、發起者/對象 token 與條件式賠償段落依原生 addday 與 history.re 反組譯還原；info 發起者提供本機詳情入口，原生點擊後面板與畫面版面仍未確認；Unity RNG 狀態與全域呼叫順序也尚未確認。</p></section>`
    : '';
  const nativeGuestEvent60Entries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 60)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectGuestEvent60Display(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeGuestEvent60History = nativeGuestEvent60Entries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 60</span><h2>客卿墮為魔修</h2></div><span class="soft-count">${fmt(nativeGuestEvent60Entries.length)} 則</span></div><div class="native-chronicle-list">${nativeGuestEvent60Entries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="60"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${renderNativeHistorySegments(entry)}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 60 的家族代碼取狀態變更前值；日期、三段 history.re 輸出、info 姓名與懸賞文案依同一原生版本重建。年份使用本機事件快照，原生 formatter 讀取 root.ints["year"] 的時點仍未確認；原生頁面換行、點擊面板與 Unity RNG 狀態也尚未比對。</p></section>`
    : '';
  const nativeGuestEvent61Or62Entries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 61 || entry?.eventId === 62)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectGuestEvent61Or62Display(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeGuestEvent61Or62History = nativeGuestEvent61Or62Entries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 61／62</span><h2>魔修懸賞與剿除結仇</h2></div><span class="soft-count">${fmt(nativeGuestEvent61Or62Entries.length)} 則</span></div><div class="native-chronicle-list">${nativeGuestEvent61Or62Entries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="${entry.eventId}"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${renderNativeHistorySegments(entry)}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 61／62 的五段記事、勝者姓名與來源者 info token，以及懸賞金單位依固定版 ARM64 分支重建；本機推演只在輸入狀態已知時套用關係及懸賞效果，Unity RNG 全域狀態和原生頁面排版仍未比對。</p></section>`
    : '';
  const nativeGuestEvent65Entries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 65)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectGuestEvent65Display(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeGuestEvent65History = nativeGuestEvent65Entries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 65</span><h2>遊歷遇險獲救</h2></div><span class="soft-count">${fmt(nativeGuestEvent65Entries.length)} 則</span></div><div class="native-chronicle-list">${nativeGuestEvent65Entries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="65"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${renderNativeHistorySegments(entry)}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 65 依固定版 history.re 的五格輸出與 fami=-1 token 分支重建；候選名冊順序和原生記事頁排版尚未比對。</p></section>`
    : '';
  const nativeGuestEvent56Entries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 56)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectGuestEvent56Display(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeGuestEvent56History = nativeGuestEvent56Entries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 56</span><h2>客卿遭設計陷害</h2></div><span class="soft-count">${fmt(nativeGuestEvent56Entries.length)} 則</span></div><div class="native-chronicle-list">${nativeGuestEvent56Entries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="56"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${renderNativeHistorySegments(entry)}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 56 的五段順序、受害者 name token、陷害者 info token 與家族文句依固定版 ARM64 分派及本機化資源重建；原生記事頁的年份刷新時點、換行與點擊面板仍未比對。</p></section>`
    : '';
  const nativeGuestEvent58Entries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 58)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectGuestEvent58Display(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeGuestEvent58History = nativeGuestEvent58Entries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 58</span><h2>客卿情深而無果</h2></div><span class="soft-count">${fmt(nativeGuestEvent58Entries.length)} 則</span></div><div class="native-chronicle-list">${nativeGuestEvent58Entries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="58"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${renderNativeHistorySegments(entry)}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 58 的門派記事七段輸出、兩次 selected person name token、expiring person info token 與家族文句依固定版 ARM64 分派及本機化資源重建；原生 root.ints["year"] 刷新時點、換行與點擊面板仍未比對。</p></section>`
    : '';
  const nativeSectEvent83Entries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 83)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectEvent83Display(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeSectEvent83History = nativeSectEvent83Entries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 83</span><h2>擄人遁入魔域</h2></div><span class="soft-count">${fmt(nativeSectEvent83Entries.length)} 則</span></div><div class="native-chronicle-list">${nativeSectEvent83Entries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="83"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${renderNativeHistorySegments(entry)}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>原生 history.re 的七段順序與 eventt830／831／832 已依 ARM64 分派及字串 literal 還原；W22 人名索引受 ASLR 影響而未知，目前以空姓名標記呈現，記事版面仍待與原 App 比對。</p></section>`
    : '';
  const nativePetUnrequitedLoveEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 117 || entry?.eventId === 138)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectEvent117138Display(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativePetUnrequitedLoveHistory = nativePetUnrequitedLoveEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 117／138</span><h2>靈寵情深未果</h2></div><span class="soft-count">${fmt(nativePetUnrequitedLoveEntries.length)} 則</span></div><div class="native-chronicle-list">${nativePetUnrequitedLoveEntries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="${entry.eventId}"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${renderNativeHistorySegments(entry)}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>原生 adday 分支依伴侶存活／飛升欄位選擇事件 117／138，七段記事使用同版資源；原生換行與日期快取更新時點尚未比對。</p></section>`
    : '';
  const nativeReplacementSpouseEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 143 || entry?.eventId === 144)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectReplacementSpouseDisplay(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeReplacementSpouseHistory = nativeReplacementSpouseEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 143／144</span><h2>道侶替身與反目</h2></div><span class="soft-count">${fmt(nativeReplacementSpouseEntries.length)} 則</span></div><div class="native-chronicle-list">${nativeReplacementSpouseEntries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="${entry.eventId}"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${renderNativeHistorySegments(entry)}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>五段 history.re 輸出、候選與發起者姓名 token，以及事件 143／144 的亡妻／亡夫文案已依 ARM64 分派與 literal 確認；年份取本機事件快照，原生刷新時點、完整版面與 Unity RNG 尚未比對。</p></section>`
    : '';
  const nativeMarriageOutcomeEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 145 || entry?.eventId === 146)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectMarriageOutcomeDisplay(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeMarriageOutcomeHistory = nativeMarriageOutcomeEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 145／146</span><h2>結為道侶與掌門拒絕</h2></div><span class="soft-count">${fmt(nativeMarriageOutcomeEntries.length)} 則</span></div><div class="native-chronicle-list">${nativeMarriageOutcomeEntries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="${entry.eventId}"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${renderNativeHistorySegments(entry)}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 145／146 的五段順序、兩個姓名 token 與接受／拒絕文案依原生 history.re 分支及字串資源確認；姓名可開啟人物資料。年份快取時點與原生記事版面仍待比對。</p></section>`
    : '';
  const nativeDaoPactBetrayalEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 148)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectDaoPactBetrayalDisplay(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeDaoPactBetrayalHistory = nativeDaoPactBetrayalEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 148</span><h2>道侶替身與斷契</h2></div><span class="soft-count">${fmt(nativeDaoPactBetrayalEntries.length)} 則</span></div><div class="native-chronicle-list">${nativeDaoPactBetrayalEntries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="148"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${renderNativeHistorySegments(entry)}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>記事五段順序、來源者與候選者姓名 token、發現與斷契文案依 hash-pinned history.re 證據還原；事件觸發條件、Unity RNG 順序、年份快取時點與原生版面仍未確認。</p></section>`
    : '';
  const nativeEvent67Entries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 67)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectEvent67MissingPersonDisplay(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeEvent67History = nativeEvent67Entries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 67</span><h2>門人行旅失蹤</h2></div><span class="soft-count">${fmt(nativeEvent67Entries.length)} 則</span></div><div class="native-chronicle-list">${nativeEvent67Entries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="67"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${renderNativeHistorySegments(entry)}</p></article>`).join('')}</div></section>`
    : '';
  const nativeExileReturnEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 69)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectEvent69ReturnDisplay(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeExileReturnHistory = nativeExileReturnEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 69</span><h2>離宗弟子失蹤歸來</h2></div><span class="soft-count">${fmt(nativeExileReturnEntries.length)} 則</span></div><div class="native-chronicle-list">${nativeExileReturnEntries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="69"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${renderNativeHistorySegments(entry)}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 69 的宗門記事按三段 history.re 輸出與 eventt690 重建；年份保留本機 root 年份快照，人物 name token 與文案已按原生 literal 確認。個人記事的完整串接與年份來源、原生 UI 排版及事件 persistence/runtime 對照仍未確認。</p></section>`
    : '';
  const nativeLostDiscipleReturnEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 70)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectLostDiscipleReturnDisplay(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeLostDiscipleReturnHistory = nativeLostDiscipleReturnEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 70</span><h2>魔域尋回失蹤弟子</h2></div><span class="soft-count">${fmt(nativeLostDiscipleReturnEntries.length)} 則</span></div><div class="native-chronicle-list">${nativeLostDiscipleReturnEntries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="70"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${entry.segments.map((segment, index) => `<span data-native-history-segment="${index}">${escapeHtml(segment)}</span>`).join('')}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 70 的 payload [70, 候選弟子, 失蹤弟子]、五段輸出、兩個 eventt 文案及姓名 token 依原始 ARM64 分支確認；年份保留事件當下快取，原生刷新時序與完整畫面仍待對照。</p></section>`
    : '';
  const nativeRelatedDeathEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 47 || entry?.eventId === 48 || entry?.eventId === 49)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectRelatedDeathDisplay(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeRelatedDeathHistory = nativeRelatedDeathEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 47／48／49</span><h2>親屬隕落後的宗門記錄</h2></div><span class="soft-count">${fmt(nativeRelatedDeathEntries.length)} 則</span></div><div class="native-chronicle-list">${nativeRelatedDeathEntries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="${entry.eventId}"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${entry.segments.map((segment, index) => `<span data-native-history-segment="${index}">${escapeHtml(segment)}</span>`).join('')}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 47／48／49 依原生五段輸出順序顯示關係、逝者、受影響弟子與分支文案；有年份快照時使用模型保存的 root.ints["year"]，原生 App 刷新時點仍待受控比對。</p></section>`
    : '';
  const nativeDeathFlyEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 19 || entry?.eventId === 20)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectDeathFlyDisplay(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeDeathFlyHistory = nativeDeathFlyEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 19／20</span><h2>逝者法器流向</h2></div><span class="soft-count">${fmt(nativeDeathFlyEntries.length)} 則</span></div><div class="native-chronicle-list">${nativeDeathFlyEntries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="${entry.eventId}"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${entry.segments.map((segment, index) => `<span data-native-history-segment="${index}">${escapeHtml(segment)}</span>`).join('')}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 19／20 的四段／三段順序及 eventt190／eventt200 取自原生 history.re 分支；姓名由原生 name{ID} 顯示路徑解析。有年份快照時使用模型保存的 root.ints["year"]；原生 App 刷新時點仍待受控比對。</p></section>`
    : '';
  const nativeJobVacancyEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 74)
    .slice(-20)
    .reverse()
    .map(nativeSectJobVacancyDisplay)
    .filter(Boolean);
  const nativeJobVacancyHistory = nativeJobVacancyEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 74</span><h2>職務空缺</h2></div><span class="soft-count">${fmt(nativeJobVacancyEntries.length)} 則</span></div><div class="native-chronicle-list">${nativeJobVacancyEntries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="74"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${entry.segments.map((segment, index) => `<span data-native-history-segment="${index}"${index >= 3 ? ` style="color:${entry.emphasisColor}"` : ''}>${escapeHtml(segment)}</span>`).join('')}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 74 的 payload 與職務解除順序由 person.deadfly 的 hash-pinned 證據確認；職稱依 history.re 呼叫 root.rejob，文案色彩依原生 colorred／color 資源還原。只顯示已解碼職務碼；有年份快照時使用模型保存的 root.ints["year"]，原生 App 刷新時點仍待受控比對。</p></section>`
    : '';
  const nativeLifespanPillEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 93)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectLifespanPillDisplay(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeLifespanPillHistory = nativeLifespanPillEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 93</span><h2>延壽丹使用記錄</h2></div><span class="soft-count">${fmt(nativeLifespanPillEntries.length)} 則</span></div><div class="native-chronicle-list">${nativeLifespanPillEntries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="93"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${entry.segments.map((segment, index) => `<span data-native-history-segment="${index}">${escapeHtml(segment)}</span>`).join('')}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 93 的日期、使用弟子姓名與文案順序依原生 history.re 分支還原；姓名由原生 name{ID} 路徑解析。有年份快照時使用模型保存的 root.ints["year"]，原生 App 刷新時點仍待受控比對。</p></section>`
    : '';
  const nativeBreakthroughSurvivalEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 97)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectBreakthroughSurvivalDisplay(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeBreakthroughSurvivalHistory = nativeBreakthroughSurvivalEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 97</span><h2>劫後保命記錄</h2></div><span class="soft-count">${fmt(nativeBreakthroughSurvivalEntries.length)} 則</span></div><div class="native-chronicle-list">${nativeBreakthroughSurvivalEntries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="97"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${entry.segments.map((segment, index) => `<span data-native-history-segment="${index}">${escapeHtml(segment)}</span>`).join('')}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 97 的 writer payload 與 history.re 三段輸出已由 hash-pinned 證據確認；有年份快照時使用模型保存的 root.ints["year"]，原生 App 刷新時點仍待受控比對。</p></section>`
    : '';
  const nativeExileOutcomeEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 105 || entry?.eventId === 106)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectExileOutcomeDisplay(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeExileOutcomeHistory = nativeExileOutcomeEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 105／106</span><h2>逐出師門記錄</h2></div><span class="soft-count">${fmt(nativeExileOutcomeEntries.length)} 則</span></div><div class="native-chronicle-list">${nativeExileOutcomeEntries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="${entry.eventId}"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${entry.segments.map((segment, index) => `<span data-native-history-segment="${index}">${escapeHtml(segment)}</span>`).join('')}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 105／106 分別使用 eventt1050／eventt1060；日期、姓名與文案順序由原生分支確認。有年份快照時使用模型保存的 root.ints["year"]，原生 App 刷新時點仍待受控比對。</p></section>`
    : '';
  const nativeBookEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === NATIVE_BOOK_WRITTEN_EVENT)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectBookWrittenDisplay(entry, { people: game.disciples, books: game.techniques }))
    .filter(Boolean);
  const nativeBookHistory = nativeBookEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 12</span><h2>典籍撰成記錄</h2></div><span class="soft-count">${fmt(nativeBookEntries.length)} 則</span></div><div class="native-chronicle-list">${nativeBookEntries.map((entry) => `<article class="native-chronicle-entry"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${entry.yearSegment === null ? '' : `<span>${escapeHtml(entry.yearSegment)}</span>`}<span>${escapeHtml(entry.authorSegment)}</span><span>${escapeHtml(entry.actionSegment)}</span><span>${escapeHtml(entry.bookSegment)}</span></p></article>`).join('')}</div><p class="prototype-note"><span>i</span>四段順序依原生 history.re 的 event 12 還原；年份使用事件當下快取的 root.ints["year"]，舊存檔缺少快取時回退到當時推演日期。censor 詞表與「***」及呼叫路徑已還原；原生丟棄 Replace 回傳值，正常顯示保留原文。persons_log 序列化鏈已確認；此推演列表的原生讀取、排序及版面仍未比對。</p></section>`
    : '';
  const nativeChampionshipCandidateEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 14)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectChampionshipCandidateDisplay(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeChampionshipCandidateHistory = nativeChampionshipCandidateEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 14</span><h2>門派大比弟子拜師記錄</h2></div><span class="soft-count">${fmt(nativeChampionshipCandidateEntries.length)} 則</span></div><div class="native-chronicle-list">${nativeChampionshipCandidateEntries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="14"><time>本機事件日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${entry.segments.map((segment, index) => `<span data-native-history-segment="${index}">${escapeHtml(segment)}</span>`).join('')}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>五段順序依原生 history.re 的 event 14 分支還原；年份使用事件當下快取或本機日期。候選弟子與師父姓名依事件 ID 解析；個人記事格式及原生記事持久化仍待確認。</p></section>`
    : '';
  const nativeChampionshipNoMasterEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 15)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectChampionshipNoMasterDisplay(entry))
    .filter(Boolean);
  const nativeChampionshipNoMasterHistory = nativeChampionshipNoMasterEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 15</span><h2>門派大比未選出弟子</h2></div><span class="soft-count">${fmt(nativeChampionshipNoMasterEntries.length)} 則</span></div><div class="native-chronicle-list">${nativeChampionshipNoMasterEntries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="15"><time>本機事件日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${entry.segments.map((segment, index) => `<span data-native-history-segment="${index}">${escapeHtml(segment)}</span>`).join('')}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>原生 history.re 的單段文案由 eventt150 組成；年份使用事件當下 root.ints["year"] 或本機日期。記事持久化與候選人回歸外門流程仍未確認。</p></section>`
    : '';
  const nativeChampionshipGiftEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 16)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectChampionshipGiftDisplay(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeChampionshipGiftHistory = nativeChampionshipGiftEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 16</span><h2>師父贈新弟子見面禮</h2></div><span class="soft-count">${fmt(nativeChampionshipGiftEntries.length)} 則</span></div><div class="native-chronicle-list">${nativeChampionshipGiftEntries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="16"><time>本機事件日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${entry.segments.map((segment, index) => `<span data-native-history-segment="${index}">${escapeHtml(segment)}</span>`).join('')}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>原生 history.re 的五段順序、eventt160／eventt161 與師父及弟子 name{ID} 已還原；記事持久化與原生 UI 版面仍未比對。</p></section>`
    : '';
  const nativeAutoRecruitmentAcceptanceEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 52)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectAutoRecruitmentAcceptanceDisplay(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeAutoRecruitmentAcceptanceHistory = nativeAutoRecruitmentAcceptanceEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 52</span><h2>掌門接納少年拜入</h2></div><span class="soft-count">${fmt(nativeAutoRecruitmentAcceptanceEntries.length)} 則</span></div><div class="native-chronicle-list">${nativeAutoRecruitmentAcceptanceEntries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="52"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${renderNativeHistorySegments(entry)}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 52 的五段輸出、info 少年姓名與 name 掌門姓名依 history.re 分支還原；info 少年提供本機詳情入口。年份快取在 callback 時保存；原生點擊後面板與畫面版面仍未比對。</p></section>`
    : '';
  const nativeAutoRecruitmentDeclineEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 53)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectAutoRecruitmentDeclineDisplay(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeAutoRecruitmentDeclineHistory = nativeAutoRecruitmentDeclineEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 53</span><h2>掌門拒絕少年拜入</h2></div><span class="soft-count">${fmt(nativeAutoRecruitmentDeclineEntries.length)} 則</span></div><div class="native-chronicle-list">${nativeAutoRecruitmentDeclineEntries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="53"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${renderNativeHistorySegments(entry)}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 53 的五段輸出、info 少年姓名與 name 掌門姓名依 history.re 分支還原；info 少年提供本機詳情入口。年份採 formatter 呼叫時的原生 year 快取；原生點擊後面板與版面仍未比對。</p></section>`
    : '';
  const nativePetMarrowEntries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => [110, 111, 112].includes(entry?.eventId))
    .slice(-20)
    .reverse()
    .map((entry) => entry.eventId === 112
      ? nativeSectPetTransformationDisplay(entry, { people: game.disciples })
      : nativeSectEvent110111Display(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativePetMarrowHistory = nativePetMarrowEntries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 110／111／112</span><h2>靈寵尋髓與化形記事</h2></div><span class="soft-count">${fmt(nativePetMarrowEntries.length)} 則</span></div><div class="native-chronicle-list">${nativePetMarrowEntries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="${entry.eventId}"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${entry.segments.map((segment, index) => `<span data-native-history-segment="${index}">${escapeHtml(segment)}</span>`).join('')}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 110／111 的資源鍵和段序由固定版本 ARM64、metadata 與繁中資源交叉確認；事件 112 已依 hash-pinned 分派和四格組字串路徑接入，化形文案鍵依同版唯一候選推定。原 App 實際換行及刷新時點仍待受控比對。</p></section>`
    : '';
  const nativeEvent115Entries = (game.nativeHistoryEvents ?? [])
    .filter((entry) => entry?.eventId === 115)
    .slice(-20)
    .reverse()
    .map((entry) => nativeSectEvent115Display(entry, { people: game.disciples }))
    .filter(Boolean);
  const nativeEvent115History = nativeEvent115Entries.length
    ? `<section class="panel native-chronicle-panel"><div class="panel-heading"><div><span class="eyebrow">原生事件 115</span><h2>靈寵相關記事</h2></div><span class="soft-count">${fmt(nativeEvent115Entries.length)} 則</span></div><div class="native-chronicle-list">${nativeEvent115Entries.map((entry) => `<article class="native-chronicle-entry" data-native-sect-history="115"><time>本機推演日期・${escapeHtml(entry.capturedSeason || '日期未知')}</time><p class="native-chronicle-entry__text">${renderNativeHistorySegments(entry)}</p></article>`).join('')}</div><p class="prototype-note"><span>i</span>事件 115 的七段記事及三個繁中資源鍵依固定版本 ARM64 與資源資料確認；原 App 的換行、刷新時點與觸發實例仍待受控比對。</p></section>`
    : '';
  return `<div class="page-stack"><div class="page-title"><div><span class="eyebrow">雲棲宗史冊</span><h1>宗門記事</h1><p>記錄突破、討伐、傳承，以及每一旬的山門日常。</p></div><div class="page-title__actions"><div class="page-title__badge"><span>記事總數</span><b>${game.log.length}<i> 則</i></b></div>${nativeArchiveOpenButton('history', `查閱原生記事 ${fmt(archiveCount)} 筆`)}</div></div>${nativeCombatAndBreakthroughHistory}${nativeGuestDepartureHistory}${nativeGuestCreationConflictHistory}${nativeGuestEvent56History}${nativeGuestEvent58History}${nativeGuestEvent59History}${nativeGuestEvent60History}${nativeGuestEvent61Or62History}${nativeGuestEvent65History}${nativeSectEvent83History}${nativePetUnrequitedLoveHistory}${nativeReplacementSpouseHistory}${nativeDaoPactBetrayalHistory}${nativeMarriageOutcomeHistory}${nativeEvent67History}${nativeExileReturnHistory}${nativeLostDiscipleReturnHistory}${nativeRelatedDeathHistory}${nativeDeathFlyHistory}${nativeJobVacancyHistory}${nativeLifespanPillHistory}${nativeBreakthroughSurvivalHistory}${nativeExileOutcomeHistory}${nativeBookHistory}${nativeChampionshipCandidateHistory}${nativeChampionshipNoMasterHistory}${nativeChampionshipGiftHistory}${nativeAutoRecruitmentAcceptanceHistory}${nativeAutoRecruitmentDeclineHistory}${nativePetMarrowHistory}${nativeEvent115History}<section class="panel chronicle-panel"><div class="chronicle-timeline">${game.log.map((entry, index) => `<article class="chronicle-entry"><div class="chronicle-entry__rail"><i class="chronicle-entry__dot chronicle-entry__dot--${escapeHtml(entry.kind)}"></i>${index < game.log.length - 1 ? '<span></span>' : ''}</div><div class="chronicle-entry__body"><time>${escapeHtml(entry.season)}</time><h3>${escapeHtml(entry.title)}</h3><p>${escapeHtml(entry.body)}</p></div></article>`).join('')}</div></section><p class="prototype-note"><span>i</span>本機事件敘述仍未逐項對照原作；未還原的原生記事保留唯讀封存，可由上方按鈕查閱原始欄位。</p></div>`;
}

function nativeImportPanel() {
  const current = game.nativeImportMetadata;
  const report = nativeImportPreview?.report;
  const repairPlan = report?.nativeLoadRepairPlan;
  const repairBlocked = repairPlan?.status === 'unresolved';
  const repairInfo = repairPlan?.status === 'pending' && report.peopleLoadRepairPlanned > 0
    ? `<div><b>缺號補建</b><span>${fmt(report.peopleLoadRepairPlanned)} 人；完成後名冊 ${fmt(report.peopleAfterNativeLoadRepair)} 人</span></div>`
    : repairBlocked
      ? '<div><b>缺號補建</b><span>來源人物列未能確認全為在籍人物，無法安全重現原生載入</span></div>'
      : '';
  const archiveStatus = current?.archiveStored ? '原始表已封存・存檔未含宗門近況' : current ? '玩法資料已匯入・宗門近況未載入' : '尚未匯入';
  const duplicateInfo = report?.equipmentDuplicateRowsCollapsed
    ? ` 原生法器表有 ${fmt(report.equipmentDuplicateRowsCollapsed)} 筆重複 ID，會依載入時字典覆寫順序合併。`
    : '';
  const unmappedEquipmentInfo = report?.equipmentUnimported
    ? `另有 ${fmt(report.equipmentUnimported)} 件法器紀錄只保留在封存中。`
    : '所有有效法器 ID 均會映射到原型庫存。';
  const writing = report?.bookWriting;
  const importedWriterText = writing?.status === 'restored' ? `作者：${writing.writerName ?? `#${writing.writerId}`}`
    : writing?.status === 'paused' ? '原生狀態：未派遣作者'
      : `作者 #${writing?.requestedPersonId} 未能對應，原始引用已保留`;
  const writingInfo = writing
    ? `<div><b>功法撰寫</b><span>已還原 ${fmt(writing.progressRecords)} 人進度・${fmt(writing.progressingPeople)} 人有累積</span><span>${escapeHtml(importedWriterText)}</span></div>`
    : '';
  const bookEffectRefresh = report?.bookEffectRefresh;
  const bookEffectInfo = bookEffectRefresh
    ? `<div><b>功法效果</b><span>${fmt(bookEffectRefresh.refreshedPeople)} 人依原生典籍條件重算・${fmt(bookEffectRefresh.unresolvedPeople)} 人因欄位未知保留原效果</span></div>`
    : '';
  const equipmentFaceInfo = Number.isInteger(report?.nativeEquipmentFacesImported)
    ? `<span>已載入 ${fmt(report.nativeEquipmentFacesImported)} 件存檔魂相</span>`
    : '';
  const preview = report ? `<div class="native-import-report">${writingInfo}${bookEffectInfo}${repairInfo}<div><b>存檔人物</b><span>${fmt(report.peopleImported)} 人</span></div><div><b>人物記事</b><span>還原 ${fmt(report.historyRecordsImported)} / ${fmt(report.historyRecordsAvailable)} 筆</span></div><div><b>法器紀錄</b><span>${fmt(report.equipmentImported)} 件</span>${equipmentFaceInfo}</div><div><b>典籍／傳承</b><span>${fmt(report.booksImported)} 卷・${fmt(report.legacyRecordsImported)} 筆</span></div><div><b>唯讀原始封存</b><span>${fmt(report.decodedTables)} 表・${fmt(report.archiveRecordCount)} 筆</span></div></div><p class="native-import-warning">${unmappedEquipmentInfo}${duplicateInfo}${repairPlan?.status === 'pending' ? '缺號人物會按原生 root.creatperson(3,1) 路徑補建已映射欄位；存檔未保存原始 Unity RNG 狀態，人物完整欄位、臉部快取重鍵及候選資格仍未證明。' : ''}${repairBlocked ? '此存檔缺號補建條件無法確認，匯入按鈕已停用。' : ''}逝者 ${fmt(report.deadPeopleAvailable)} 位與 ${fmt(report.historyRecordsAvailable)} 筆原始個人記事仍保存在唯讀封存；其中 ${fmt(report.historyRecordsImported)} 筆已載入人物記事，人物詳情依最新記事所在的 100 年範圍顯示，其餘只保留於封存。原生存檔未提供可辨識的宗門近況列表，匯入後不補造宗門歷史。確認後會取代目前瀏覽器存檔；原生 App 存檔保持唯讀。</p><button class="button button--gold button--small" data-action="native-import-confirm" ${nativeImportBusy || repairBlocked ? 'disabled' : ''}>${nativeImportBusy ? '正在匯入…' : '確認匯入此原生存檔'} <span>⇧</span></button>` : '';
  return `<section class="panel settings-panel native-import-panel"><div class="panel-heading"><div><span class="eyebrow">原生存檔・唯讀匯入</span><h2>載入《建立門派》進度</h2></div><span class="soft-count">${archiveStatus}</span></div><p class="settings-panel__intro">從這台 Mac 的原生 App Documents 讀取存檔，先顯示可匯入摘要。完整解碼表與玩法資料保存在此瀏覽器，原生存檔不會被修改。</p><div class="native-import-actions"><button class="button button--quiet button--small" data-action="native-import-preview" ${nativeImportBusy ? 'disabled' : ''}>${nativeImportPreview ? '重新讀取摘要' : '預覽原生存檔'} <span>⌕</span></button>${current ? `<small>已匯入 ${fmt(current.peopleImported)} 位人物；${current.archiveStored ? `另封存 ${fmt(current.archiveRecordCount)} 筆原生資料。` : '原始資料封存尚未完成。'}</small>${current.archiveStored ? '<button class="button button--quiet button--small" data-action="native-archive-export">匯出 JSON 封存 <span>⇩</span></button><button class="button button--gold button--small" data-action="native-save-zip-export">匯出原生 .sa ZIP <span>⇩</span></button><small>ZIP 可供手動還原；加密資料使用匯出端 App UUID，目標安裝的 UUID 不同時可能無法解密。匯出不會覆寫 App Documents；原 App 載入驗收尚未完成。</small>' : ''}` : ''}</div>${nativeImportPreview?.available === false ? `<p class="native-import-error">${escapeHtml(nativeImportPreview.message ?? '目前無法讀取原生存檔。')}</p>` : preview}</section>`;
}

function nativeImportConfirmationModal() {
  const summary = nativeImportPreview?.report;
  if (!nativeImportConfirmOpen || !nativeImportPreview?.available || !summary) return '';
  const repairPlan = summary.nativeLoadRepairPlan;
  const repairBlocked = repairPlan?.status === 'unresolved';
  const expectedPeople = Number.isInteger(summary.peopleAfterNativeLoadRepair)
    ? summary.peopleAfterNativeLoadRepair
    : summary.peopleImported;
  const repairCount = summary.peopleLoadRepairPlanned ?? 0;
  const repairSentence = repairCount > 0
    ? `其中 ${fmt(repairCount)} 人會依已映射的原生建立流程補建；亂數起點、完整人物欄位和臉部快取重鍵未確認。`
    : '';
  const duplicateInfo = summary.equipmentDuplicateRowsCollapsed
    ? ` 法器表有 ${fmt(summary.equipmentDuplicateRowsCollapsed)} 筆重複 ID，會依原生字典覆寫順序合併。`
    : '';
  const unimportedInfo = summary.equipmentUnimported
    ? ` 另有 ${fmt(summary.equipmentUnimported)} 件無法映射的法器紀錄只封存在原始表。`
    : '';
  const faceInfo = Number.isInteger(summary.nativeEquipmentFacesImported)
    ? `另載入 ${fmt(summary.nativeEquipmentFacesImported)} 件存檔魂相。`
    : '';
  return `<div class="native-choice-modal native-import-confirm-modal"><button class="native-choice-backdrop" type="button" data-action="native-import-cancel" aria-label="取消原生存檔匯入"></button><section class="native-choice-panel native-import-confirm-panel" role="dialog" aria-modal="true" aria-labelledby="native-import-confirm-title"><span class="sidebar-eyebrow">原生存檔・匯入確認</span><h2 id="native-import-confirm-title">取代目前瀏覽器存檔？</h2><p class="native-choice-prompt">完成後名冊 ${fmt(expectedPeople)} 人（存檔 ${fmt(summary.peopleImported)} 人）。${repairSentence}將匯入 ${fmt(summary.equipmentImported)} 件法器、${fmt(summary.booksImported)} 卷典籍及 ${fmt(summary.legacyRecordsImported)} 筆傳承。${faceInfo}逝者 ${fmt(summary.deadPeopleAvailable)} 位；${fmt(summary.historyRecordsAvailable)} 筆個人記事原始列會保留在唯讀封存，其中 ${fmt(summary.historyRecordsImported)} 筆可在人物詳情按記事年份範圍查看。${duplicateInfo}${unimportedInfo}${repairBlocked ? '缺號人物補建條件無法確認，不能安全匯入此存檔。' : ''}</p><small>確認後會取代目前瀏覽器存檔；原生 App 存檔保持唯讀。</small><footer class="native-choice-actions"><button class="button button--quiet" type="button" data-action="native-import-cancel">取消</button><button class="button button--gold" type="button" data-action="native-import-accept" ${repairBlocked ? 'disabled' : ''}>確認匯入</button></footer></section></div>`;
}

const saveSlotTitle = (slot) => (slot.id === AUTO_BACKUP_ID
  ? '自動備份'
  : slot.name || `存檔 ${SAVE_SLOT_IDS.indexOf(slot.id) + 1}`);
const saveSlotTime = (slot) => (slot.savedAt > 0
  ? new Date(slot.savedAt).toLocaleString('zh-TW', { dateStyle: 'medium', timeStyle: 'short' })
  : '時間不明');
const saveSlotProgress = (slot) => `${slot.sectName}・${slot.date}・在門 ${fmt(slot.people)} 人`;
const findSaveSlot = (id) => [...(saveSlots?.slots ?? []), saveSlots?.backup].find((slot) => slot?.id === id) ?? null;

function saveSlotDataLabel(slot) {
  if (slot.native) return '含原生資料表';
  return slot.nativeImport ? '原生匯入，缺原生資料表' : '不含原生資料';
}

function saveSlotRow(slot) {
  const isBackup = slot.id === AUTO_BACKUP_ID;
  const ready = slot.status === 'ready';
  const lines = ready
    ? [saveSlotProgress(slot), `${isBackup && slot.note ? `${slot.note}・` : ''}${saveSlotTime(slot)}・${saveSlotDataLabel(slot)}`]
    : [slot.status === 'broken' ? '資料已損壞，無法讀取。' : isBackup ? '讀取欄位、匯入或開新局前，會自動存一份在這裡。' : '空的'];
  const button = (action, label, { gold = false } = {}) => `<button class="button button--small${gold ? ' button--gold' : ''}" data-action="save-slot-${action}" data-slot="${slot.id}" aria-label="${escapeHtml(`${label}：${saveSlotTitle(slot)}`)}">${label}</button>`;
  const buttons = isBackup
    ? (ready ? button('restore', '還原', { gold: true }) : '')
    : slot.status === 'empty'
      ? button('store', '存入', { gold: true })
      : `${ready ? button('load', '讀取', { gold: true }) : ''}${button('store', '覆蓋')}${ready ? button('rename', '改名') : ''}${button('clear', '清除')}`;
  return `<article class="settings-action save-slot" data-save-slot="${slot.id}" data-status="${slot.status}"><span class="settings-action__icon">${isBackup ? '↺' : SAVE_SLOT_IDS.indexOf(slot.id) + 1}</span><div><h3>${escapeHtml(saveSlotTitle(slot))}</h3>${lines.map((line) => `<p>${escapeHtml(line)}</p>`).join('')}</div><div class="save-slot__actions">${buttons}</div></article>`;
}

function saveSlotsPanel() {
  const heading = '<div class="panel-heading"><div><span class="eyebrow">多份進度</span><h2>存檔欄位</h2></div></div>';
  let content = '<p class="settings-panel__intro">正在讀取存檔欄位…</p>';
  if (saveSlots?.ok) {
    content = `<p class="settings-panel__intro">把目前的門派另存在三個欄位，隨時換回來。讀取欄位、匯入或開新局前，目前進度會先放進自動備份。</p><div class="settings-actions">${[...saveSlots.slots, saveSlots.backup].map(saveSlotRow).join('')}</div>`;
  } else if (saveSlots) {
    content = `<p class="settings-panel__intro" data-save-slots-unavailable>${escapeHtml(saveSlots.message)}。目前進度照常儲存；要保留多份進度，請用「匯出存檔」。</p>`;
  }
  return `<section class="panel settings-panel save-slots-panel">${heading}${content}</section>`;
}

async function refreshSaveSlots() {
  if (saveSlotsLoading) return;
  saveSlotsLoading = true;
  try {
    // Wait for queued writes, so the list never shows an older slot.
    saveSlots = await enqueueSave(() => listSaveSlotsAsync());
  } finally {
    saveSlotsLoading = false;
  }
  if (game && activeTab === 'settings' && !secondaryRoute && !saveSlotDialog && !nativeImportBusy) render();
}

function saveSlotDialogModal() {
  if (!saveSlotDialog || !game) return '';
  const { kind, slotId } = saveSlotDialog;
  const slot = findSaveSlot(slotId);
  const title = slot ? saveSlotTitle(slot) : '';
  const stored = slot?.status === 'ready' ? `「${saveSlotProgress(slot)}」（${saveSlotTime(slot)}）` : '損壞的資料';
  const current = `「${game.sectName}・${currentSeasonLabel(game)}」`;
  const oldBackup = saveSlots?.backup?.status === 'ready'
    ? `自動備份原有的「${saveSlotProgress(saveSlots.backup)}」會被取代。`
    : '';
  const dialog = {
    store: {
      heading: `覆蓋「${title}」？`, confirm: '覆蓋',
      body: `這一格的${stored}會被目前進度${current}取代，之後無法復原。`,
    },
    load: {
      heading: `讀取「${title}」？`, confirm: '讀取',
      body: `會換成${stored}。目前進度${current}會先放進自動備份，可以一鍵還原。${oldBackup}`,
    },
    clear: {
      heading: `清除「${title}」？`, confirm: '清除',
      body: `這一格的${stored}會從此瀏覽器刪除，之後無法復原。目前進度不受影響。`,
    },
    rename: { heading: `「${title}」改名`, confirm: '改名' },
    'replace-without-backup': {
      heading: '無法自動備份，仍要繼續？', confirm: '不備份，直接取代',
      body: `${saveSlotDialog.message}，沒辦法先備份。繼續的話，目前進度${current}會被取代，之後無法復原。建議先取消，再用「匯出存檔」留一份。`,
    },
  }[kind];
  const actions = `<footer class="native-choice-actions"><button class="button button--quiet" type="button" data-action="save-slot-cancel">取消</button><button class="button button--gold" type="${kind === 'rename' ? 'submit' : 'button'}"${kind === 'rename' ? '' : ' data-action="save-slot-confirm"'}>${dialog.confirm}</button></footer>`;
  const body = kind === 'rename'
    ? `<form id="save-slot-rename-form" class="save-slot-rename"><label class="field-label" for="save-slot-name">欄位名稱（最多 ${SAVE_SLOT_NAME_LIMIT} 字）</label><input id="save-slot-name" class="select-control" name="slotName" maxlength="${SAVE_SLOT_NAME_LIMIT * 2}" value="${escapeHtml(saveSlotDialog.value ?? title)}" autocomplete="off" />${saveSlotDialog.message ? `<p class="native-import-error" role="alert">${escapeHtml(saveSlotDialog.message)}</p>` : ''}${actions}</form>`
    : `<p class="native-choice-prompt">${escapeHtml(dialog.body)}</p>${actions}`;
  return `<div class="native-choice-modal save-slot-modal" data-save-slot-dialog="${kind}"><button class="native-choice-backdrop" type="button" data-action="save-slot-cancel" aria-label="取消"></button><section class="native-choice-panel native-import-confirm-panel" role="dialog" aria-modal="true" aria-labelledby="save-slot-dialog-title"><span class="sidebar-eyebrow">存檔欄位</span><h2 id="save-slot-dialog-title">${escapeHtml(dialog.heading)}</h2>${body}</section></div>`;
}

/** Hold every other action and timer while saves are being moved around. */
async function runSaveTask(work) {
  nativeImportBusy = true;
  stopNativeRelationshipChoiceTimer();
  syncNativeMainLoopScheduler();
  try {
    return await enqueueSave(work);
  } finally {
    nativeImportBusy = false;
  }
}

/** Show a different save: clear everything on screen that belonged to the previous one. */
function enterReplacedGame(nextGame, nativeArchive = null) {
  clearNativeLongevityPillPrompt();
  stopNativeRelationshipChoiceTimer();
  nativeRelationshipChoiceRemaining.clear();
  nativeChoicePausedForInfoKey = null;
  nativeMasterDeathFlow = null;
  nativeMasterReplacementSelectedId = null;
  nativeStoreNoticeOpen = false;
  nativeChampionshipDialogOpen = false;
  nativeChampionshipEntered = false;
  nativeChampionshipPrizeId = null;
  nativeExileConfirmation = null;
  nativeImportPreview = null;
  saveSlotDialog = null;
  saveSlots = null;
  cancelPendingSeasonAdvance();
  game = withNativeLoadEvent178(nextGame);
  displayedNativeDate = currentSeasonLabel(game);
  queueNativeMasterDeathCheckFromCurrentSave();
  syncBattleTeamFromNative();
  nativeArchiveCache = nativeArchive;
  secondaryRoute = null;
  selectedId = game.disciples[0]?.id ?? 1;
  activeRosterPage = 0;
  departedRosterPage = 0;
  equipmentInventoryPage = 0;
  activeTab = 'overview';
  render();
}

/**
 * Replace the current save with an imported one after backing it up. When the
 * backup cannot be made nothing changes, and the player decides whether to go on.
 */
async function importGameWithBackup(incoming, { backup = true } = {}) {
  const result = await runSaveTask(() => replaceCurrentSaveAsync(incoming.game, game, {
    backup, note: incoming.note, nativeArchive: incoming.nativeArchive ?? null,
  }));
  if (result.ok) {
    incoming.onStored?.();
    enterReplacedGame(incoming.game, incoming.nativeArchive ?? null);
    announce(`${incoming.message}${result.archiveMissing ? '檔案不含原生資料表，原生封存與原生匯出不能使用。' : ''}${result.backedUp ? '原本的進度在「設置」的自動備份，可以一鍵還原。' : ''}`);
    return;
  }
  cancelPendingSeasonAdvance();
  saveSlotDialog = backup ? { kind: 'replace-without-backup', message: result.message, incoming } : null;
  render();
  announce(`${result.message}，未替換目前進度。`, 'warning');
}

async function switchToSaveSlot(slot) {
  const isBackup = slot.id === AUTO_BACKUP_ID;
  const title = saveSlotTitle(slot);
  const result = await runSaveTask(() => loadSaveSlotAsync(slot.id, game, {
    note: isBackup ? '還原前的進度' : `讀取「${title}」前的進度`,
  }));
  if (!result.ok) {
    saveSlotDialog = null;
    render();
    announce(`${result.message}；目前進度與存檔欄位都沒有變更。`, 'warning');
    return;
  }
  enterReplacedGame(result.game);
  announce(`已${isBackup ? '還原自動備份' : `讀取「${title}」`}：${game.sectName}。${result.archiveMissing ? '這份存檔缺少原生資料表。' : ''}${result.backedUp ? '換下來的進度在自動備份，可以再換回來。' : ''}`);
}

/** Store, rename or clear one slot, then show what is really stored. */
async function changeSaveSlot(work, message) {
  const result = await runSaveTask(work);
  if (!result.ok && result.reason === 'name') {
    saveSlotDialog = { ...saveSlotDialog, message: result.message };
    render();
    return;
  }
  saveSlotDialog = null;
  render();
  await refreshSaveSlots();
  announce(result.ok ? message : `${result.message}；這一格保持原樣。`, result.ok ? 'success' : 'warning');
}

function storeInSaveSlot(slot) {
  return changeSaveSlot(() => writeSaveSlotAsync(slot.id, game, slot.savedAt ?? null), `目前進度已存入「${saveSlotTitle(slot)}」。`);
}

async function handleSaveSlotAction(action, slotId) {
  if (action === 'cancel') {
    saveSlotDialog = null;
    render();
    return;
  }
  if (action === 'confirm') {
    if (!saveSlotDialog) return;
    const { kind, incoming } = saveSlotDialog;
    if (kind === 'replace-without-backup') {
      await importGameWithBackup(incoming, { backup: false });
      return;
    }
    const target = findSaveSlot(saveSlotDialog.slotId);
    if (!target) return;
    if (kind === 'store') await storeInSaveSlot(target);
    else if (kind === 'load') await switchToSaveSlot(target);
    else if (kind === 'clear') await changeSaveSlot(() => clearSaveSlotAsync(target.id, target.savedAt ?? null), `「${saveSlotTitle(target)}」已清除。`);
    return;
  }
  const slot = findSaveSlot(slotId);
  if (!slot) return;
  if (action === 'restore') await switchToSaveSlot(slot);
  else if (action === 'store' && slot.status === 'empty') await storeInSaveSlot(slot);
  else if (['store', 'load', 'clear', 'rename'].includes(action)) {
    saveSlotDialog = { kind: action, slotId };
    render();
    if (action === 'rename') app.querySelector('#save-slot-name')?.focus?.();
  }
}

function settingsPage() {
  const autoSaveIndex = getNativeAutoSaveIntervalIndex(game);
  const autoSelectMode = getNativeAutoSelectMode(game);
  const backsUp = saveSlots?.ok !== false;
  return `<div class="page-stack"><div class="page-title"><div><span class="eyebrow">本機資料</span><h1>設置與存檔</h1><p>管理目前瀏覽器中的門派進度，或匯出檔案以備份與轉移。</p></div><div class="page-title__badge"><span>儲存位置</span><b>此瀏覽器</b></div></div>
    <section class="panel settings-panel time-speed-panel"><div class="panel-heading"><div><span class="eyebrow">推演節奏</span><h2>時間速度</h2></div><span class="speed-current">目前：${escapeHtml(gameSpeedText())}</span></div><p class="settings-panel__intro">原作會依所選速度輪詢一次旬推演旗標；推演一旬後會自動停止。選擇速度只影響下一次時間檢查。</p><div class="speed-options" role="group" aria-label="推演速度">${NATIVE_GAME_SPEEDS.map((speed) => `<button class="speed-option ${getGameSpeedIndex(game) === speed.index ? 'is-selected' : ''}" data-action="game-speed" data-speed="${speed.index}" aria-pressed="${getGameSpeedIndex(game) === speed.index}"><b>${speed.label}</b><small>${speed.waitSeconds} 秒</small></button>`).join('')}</div><small class="speed-note">原作新局預設「普通」；四種速度對應 0.5、1、2、4 秒。</small><small class="speed-note">startgame9 與 newgame 兩條新局候選路徑都會經 startgame 重建時間字典；缺鍵回傳 0，因此日期初值推得「第 1 年 1 月上旬」。場景進入回呼仍未映射。</small></section>
    <section class="panel settings-panel time-speed-panel"><div class="panel-heading"><div><span class="eyebrow">原生存檔設定</span><h2>存檔時間</h2></div><span class="speed-current">${autoSaveIndex === null ? '原生索引未解析' : `目前：${escapeHtml(getNativeAutoSaveInterval(game).displayLabel)}`}</span></div><p class="settings-panel__intro">原作以 savetime 選項設定 savegameloop 倒數；每年推演 36 次，倒數在 root.dayevent 呼叫時遞減，歸零後排入快速存檔。</p><div class="speed-options" role="group" aria-label="存檔時間">${NATIVE_AUTO_SAVE_INTERVALS.map((interval) => `<button class="speed-option ${autoSaveIndex === interval.index ? 'is-selected' : ''}" data-action="native-autosave-interval" data-index="${interval.index}" aria-pressed="${autoSaveIndex === interval.index}"><b>${interval.displayLabel}</b><small>${interval.dayEventCalls} 次推演</small></button>`).join('')}</div><small class="speed-note">新局預設索引 1，即每5年（180次 root.dayevent 呼叫）。此原型仍在每次狀態變化後儲存瀏覽器存檔；此選項還原原生設定與匯入值。</small></section>
    <section class="panel settings-panel time-speed-panel"><div class="panel-heading"><div><span class="eyebrow">原生彈框設定</span><h2>自動選擇</h2></div><span class="speed-current">${autoSelectMode === NATIVE_AUTOSELECT_MODE.countdown ? `目前：${NATIVE_RELATIONSHIP_CHOICE_COUNTDOWN_SECONDS} 秒後拒絕` : '目前：立即拒絕'}</span></div><p class="settings-panel__intro">原生 helpconfig6 說明彈框選項會在一分鐘後自動選擇拒絕。原生倒數顯示在「否」選項旁；另一路徑會立即呼叫拒絕回呼。</p><div class="speed-options" role="group" aria-label="原生彈框自動選擇">${[
      { mode: NATIVE_AUTOSELECT_MODE.countdown, label: `${NATIVE_RELATIONSHIP_CHOICE_COUNTDOWN_SECONDS} 秒後拒絕`, detail: '顯示逐秒倒數' },
      { mode: NATIVE_AUTOSELECT_MODE.immediate, label: '立即拒絕', detail: '不等待倒數' },
    ].map(({ mode, label, detail }) => `<button class="speed-option ${autoSelectMode === mode ? 'is-selected' : ''}" data-action="native-autoselect-mode" data-mode="${mode}" aria-pressed="${autoSelectMode === mode}"><b>${label}</b><small>${detail}</small></button>`).join('')}</div><small class="speed-note">新局的原生 ints["autoselect"] 預設為 1（立即拒絕）；值 0 對應 60 秒倒數。</small></section>
    <section class="panel settings-panel time-speed-panel"><div class="panel-heading"><div><span class="eyebrow">新手引導</span><h2>新手清單</h2></div><button class="button button--small" data-action="starter-checklist-toggle" data-starter-checklist-setting aria-pressed="${starterChecklistOpen}">${starterChecklistOpen ? '隱藏清單' : '重新打開清單'}</button></div><p class="settings-panel__intro">在行動頁上方顯示開局五步，完成後自動打勾。這項設定只存在此瀏覽器，不會寫進遊戲存檔。</p></section>
    <section class="panel settings-panel"><div class="panel-heading"><div><span class="eyebrow">進度管理</span><h2>存檔操作</h2></div></div><div class="settings-actions">
      <article class="settings-action"><span class="settings-action__icon">▣</span><div><h3>儲存進度</h3><p>將目前門派狀態儲存在此瀏覽器。</p></div><button class="button button--small button--gold" data-action="save">儲存</button></article>
      <article class="settings-action"><span class="settings-action__icon">↻</span><div><h3>讀取本機存檔</h3><p>以最近一次儲存的進度取代目前狀態。</p></div><button class="button button--small" data-action="reload">讀取</button></article>
      <article class="settings-action"><span class="settings-action__icon">⇩</span><div><h3>匯出存檔</h3><p>下載 JSON 備份，可在其他瀏覽器匯入。</p></div><button class="button button--small" data-action="export">匯出</button></article>
      <article class="settings-action"><span class="settings-action__icon">⇧</span><div><h3>匯入存檔</h3><p>從有效的門派 JSON 存檔載入進度${backsUp ? '；目前進度會先放進自動備份' : ''}。</p></div><button class="button button--small" data-action="import">選擇檔案</button></article>
      <article class="settings-action"><span class="settings-action__icon">✦</span><div><h3>建立新門派</h3><p>目前門派會先封存；建立新局前仍可從起始畫面繼續原有進度${backsUp ? '，建立後移到自動備份' : ''}。</p></div><button class="button button--small" data-action="new-game-start">建立</button></article>
    </div><input id="import-save" type="file" accept="application/json,.json" hidden /></section>${saveSlotsPanel()}${nativeImportPanel()}
    <p class="prototype-note"><span>i</span>存檔資料只存於本機瀏覽器，不會上傳伺服器。</p></div>`;
}

function render() {
  syncNativeMainLoopScheduler();
  if (loadingSavedGame) {
    clearNativeLongevityPillPrompt();
    nativeStoreNoticeOpen = false;
    app.innerHTML = '<main class="splash-screen"><section class="splash-card"><h1>讀取本機存檔</h1><p>正在載入瀏覽器中的門派進度。</p></section></main>';
    return;
  }
  if (!game) {
    clearNativeLongevityPillPrompt();
    nativeStoreNoticeOpen = false;
    nativeExileConfirmation = null;
    renderStart();
    return;
  }
  if (nativeExileConfirmation) {
    const person = getDisciple(game, nativeExileConfirmation.personId);
    if (!person?.alive || person.leave) nativeExileConfirmation = null;
  }
  if (!getDisciple(game, selectedId)) selectedId = game.disciples[0]?.id ?? 1;
  const pages = {
    overview: overviewPage,
    disciples: disciplesPage,
    production: productionPage,
    market: marketPage,
    battle: battlePage,
    exploration: explorationPage,
    library: libraryPage,
    chronicle: chroniclePage,
    settings: settingsPage,
  };
  const hadLiveAscendedDisciple = activeTab === 'battle'
    && game.disciples.some((person) => person.fly && person.alive);
  layout(secondaryRoute === 'native-archive'
    ? nativeArchivePage()
    : secondaryRoute === 'native-person-palette'
      ? nativePersonPalettePage()
      : pages[activeTab]?.() ?? overviewPage());
  syncNativeRelationshipChoiceTimer();
  syncNativeLongevityPillPromptTimer();
  if (hadLiveAscendedDisciple) persistGame(game);
  if (activeTab === 'settings' && !saveSlots) void refreshSaveSlots();
}

function finishAction(result, successMessage) {
  commit(result.message || successMessage, result.ok === false ? 'warning' : result.success === false ? 'warning' : 'success');
}

function exportSave() {
  const blob = new Blob([JSON.stringify(createGamePersistenceSnapshot(game), null, 2)], { type: 'application/json' });
  const link = document.createElement('a');
  const url = URL.createObjectURL(blob);
  link.href = url;
  link.download = `${game.sectName}-save.json`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 0);
  announce('存檔檔案已匯出。');
}

async function exportNativeArchive() {
  const sourceArchive = await loadNativeSaveArchiveAsync(globalThis.indexedDB, game);
  if (!sourceArchive) {
    announce('找不到原生資料封存，請重新匯入原生存檔。', 'warning');
    return;
  }
  const {
    archive, projectedIds, skippedIds,
    projectedLivePersonIds, projectedPartialLivePersonIds, skippedLivePersonIds,
    projectedLiveEquipmentSlotIds, skippedLiveEquipmentSlotIds,
    projectedEquipmentSlotIds, skippedEquipmentSlotIds,
    projectedEquipmentOwnerKeys, skippedEquipmentOwnerKeys,
    projectedNewEquipmentKeys, skippedNewEquipmentKeys,
    projectedEquipmentFaceKeys, skippedEquipmentFaceKeys,
    projectedDeathRelationPersonIds, skippedDeathRelationPersonIds,
    projectedPersonalHistoryRows, skippedPersonalHistoryRows,
    projectedPersonFaceIds, skippedPersonFaceIds,
  } = projectNativeDeadPersonArchive(sourceArchive, game);
  const blob = new Blob([JSON.stringify(archive)], { type: 'application/json' });
  const link = document.createElement('a');
  const url = URL.createObjectURL(blob);
  link.href = url;
  link.download = `${game.sectName}-原生資料封存.json`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 0);
  announce(projectedIds.size || projectedLivePersonIds.size || projectedPartialLivePersonIds.size || projectedDeathRelationPersonIds.size
    || projectedNewEquipmentKeys.size || projectedEquipmentFaceKeys.size || projectedPersonalHistoryRows.size
    || projectedPersonFaceIds.size
    ? `原生資料封存 JSON 已匯出：${projectedLivePersonIds.size} 筆現存人物欄位、${projectedPartialLivePersonIds.size} 筆稀疏載入修復人物的部分候選列、${projectedLiveEquipmentSlotIds.size} 位現存人物有裝備槽投影、${projectedNewEquipmentKeys.size} 件新造法器列、${projectedEquipmentFaceKeys.size} 組法器外觀向量、${projectedPersonFaceIds.size} 筆人物外觀向量、${projectedIds.size} 筆死亡列、${projectedEquipmentSlotIds.size} 位死亡人物空槽、${projectedEquipmentOwnerKeys.size} 件法器持有人及 ${projectedDeathRelationPersonIds.size} 位死亡關係對象欄位已投影；另有 ${projectedPersonalHistoryRows.size} 筆個人記事列已投影。${skippedNewEquipmentKeys.size ? `另有 ${skippedNewEquipmentKeys.size} 件新造法器缺少完整欄位或來源表，未投影。` : ''}${skippedEquipmentFaceKeys.size ? `另有 ${skippedEquipmentFaceKeys.size} 組法器外觀向量缺少可信來源或資料表，未投影。` : ''}${skippedPersonFaceIds.size ? `另有 ${skippedPersonFaceIds.size} 筆人物外觀因格式、向量或 ID 未確認而略過。` : ''}${skippedLivePersonIds.size || skippedIds.size ? `另有 ${skippedLivePersonIds.size} 筆現存人物與 ${skippedIds.size} 筆死亡 ID 缺少原生來源列未投影。` : ''}${skippedLiveEquipmentSlotIds.size || skippedEquipmentSlotIds.size || skippedEquipmentOwnerKeys.size || skippedDeathRelationPersonIds.size ? `另有 ${skippedLiveEquipmentSlotIds.size} 位現存人物與 ${skippedEquipmentSlotIds.size} 位死亡人物的裝備槽、${skippedEquipmentOwnerKeys.size} 件法器持有人及 ${skippedDeathRelationPersonIds.size} 位關係對象因來源欄位不完整而保留原值。` : ''}${skippedPersonalHistoryRows.size ? `另有 ${skippedPersonalHistoryRows.size} 筆個人記事因排序、年份、欄位或 persons_log 格式未確認而略過。` : ''}${projectedPartialLivePersonIds.size ? '部分候選列只含已確認欄位。' : ''}此 JSON 並非可直接還原到原 App 的原生存檔。`
    : skippedIds.size || skippedLivePersonIds.size || skippedLiveEquipmentSlotIds.size || skippedEquipmentOwnerKeys.size
      || skippedNewEquipmentKeys.size || skippedEquipmentFaceKeys.size || skippedPersonalHistoryRows.size || skippedPersonFaceIds.size
      ? `原生資料封存 JSON 已匯出，但 ${skippedLivePersonIds.size} 筆現存人物、${skippedIds.size} 筆本機死亡 ID、${skippedLiveEquipmentSlotIds.size} 位現存人物的裝備槽、${skippedNewEquipmentKeys.size} 件新造法器、${skippedEquipmentFaceKeys.size} 組法器外觀、${skippedPersonFaceIds.size} 筆人物外觀或 ${skippedPersonalHistoryRows.size} 筆個人記事缺少足夠原生來源資料，未投影。此 JSON 並非可直接還原到原 App 的原生存檔。`
      : '原生資料封存 JSON 已匯出。此 JSON 並非可直接還原到原 App 的原生存檔。');
}

async function exportNativeSaveZip() {
  const sourceArchive = await loadNativeSaveArchiveAsync(globalThis.indexedDB, game);
  if (!sourceArchive) {
    announce('找不到原生資料封存，請重新匯入原生存檔。', 'warning');
    return;
  }
  const exportGame = structuredClone(game);
  const {
    archive, projectedNewEquipmentKeys, skippedNewEquipmentKeys,
    projectedEquipmentFaceKeys, skippedEquipmentFaceKeys,
    projectedPersonalHistoryRows, skippedPersonalHistoryRows,
    projectedPersonFaceIds, skippedPersonFaceIds,
    skippedIds, projectedPartialLivePersonIds, skippedLivePersonIds,
    skippedLiveEquipmentSlotIds, skippedEquipmentSlotIds,
    skippedEquipmentOwnerKeys, skippedDeathRelationPersonIds,
  } = projectNativeDeadPersonArchive(sourceArchive, exportGame);
  if (projectedPartialLivePersonIds.size > 0) {
    announce(`原生存檔 ZIP 未匯出：${projectedPartialLivePersonIds.size} 位稀疏載入修復人物只有部分候選列，建立器的其他欄位仍未確認。請保留目前本機進度；目前尚不支援把這些部分人物列寫回原生格式。`, 'warning');
    return;
  }
  if (skippedLivePersonIds.size > 0 || skippedIds.size > 0) {
    announce(`原生存檔 ZIP 未匯出：${skippedLivePersonIds.size} 位現存人物、${skippedIds.size} 位新逝人物缺少可信的原生來源列，匯出會漏掉人物資料。請保留目前本機進度；目前尚不支援把這些人物列寫回原生格式。`, 'warning');
    return;
  }
  const skippedProjectionCounts = [
    ['現存人物裝備槽', skippedLiveEquipmentSlotIds.size],
    ['死亡人物裝備槽', skippedEquipmentSlotIds.size],
    ['法器持有人', skippedEquipmentOwnerKeys.size],
    ['新造法器', skippedNewEquipmentKeys.size],
    ['法器外觀', skippedEquipmentFaceKeys.size],
    ['死亡關係欄位', skippedDeathRelationPersonIds.size],
    ['個人記事', skippedPersonalHistoryRows.size],
  ].filter(([, count]) => count > 0);
  if (skippedProjectionCounts.length > 0) {
    const skippedSummary = skippedProjectionCounts
      .map(([label, count]) => `${label} ${count} 項`).join('、');
    announce(`原生存檔 ZIP 未匯出：${skippedSummary}缺少可信資料，匯出會漏掉本機變更。請保留目前本機進度，並先補齊原生來源資料。`, 'warning');
    return;
  }
  if (skippedPersonFaceIds.size > 0) {
    announce(`原生存檔 ZIP 未匯出：${skippedPersonFaceIds.size} 筆已排入的人物外觀無法依已確認的資料表格式與向量投影；匯出會漏掉外觀變更。請保留目前本機進度，並先確認 persons_face 來源表與佇列資料。`, 'warning');
    return;
  }

  const flushedDeadPersonCount = Array.isArray(exportGame.nativeDeadPersonIds)
    ? exportGame.nativeDeadPersonIds.length : 0;
  const flushedFaceEntries = Array.isArray(exportGame.nativeFaceSaveQueue)
    ? structuredClone(exportGame.nativeFaceSaveQueue)
    : exportGame.disciples
      .filter((person) => person?.nativeFaceSaveQueued === true)
      .map((person) => ({ personId: person.id, vector: person.nativeAppearance }));
  const flushedFacePersonIds = new Set(flushedFaceEntries
    .map(({ personId }) => personId).filter(Number.isInteger));
  nativeImportBusy = true;
  syncNativeMainLoopScheduler();
  try {
    const response = await fetch('/api/native-save/export', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ tables: archive, maps: exportGame.nativeSaveMaps ?? {} }),
    });
    if (!response.ok) {
      const result = await response.json().catch(() => ({}));
      throw new Error(result.message ?? '原生存檔 ZIP 匯出失敗。');
    }
    const blob = await response.blob();
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    const filenamePrefix = String(exportGame.sectName ?? '宗門').replace(/[\\/:*?"<>|]/g, '_').trim() || '宗門';
    link.href = url;
    link.download = `${filenamePrefix}-原生存檔.zip`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 0);

    // qsavegame clears the transient death and face queues after their rows
    // have been written. Persist the new archive and the same cleared queue
    // state together so the next save appends only newly queued changes.
    const flushedGame = structuredClone(game);
    if (flushedDeadPersonCount > 0) {
      flushedGame.nativeDeadPersonIds = (flushedGame.nativeDeadPersonIds ?? [])
        .slice(flushedDeadPersonCount);
    }
    const currentFaceQueue = Array.isArray(flushedGame.nativeFaceSaveQueue)
      ? flushedGame.nativeFaceSaveQueue : [];
    flushedGame.nativeFaceSaveQueue = currentFaceQueue.slice(flushedFaceEntries.length);
    const pendingFacePersonIds = new Set(flushedGame.nativeFaceSaveQueue
      .map(({ personId }) => personId).filter(Number.isInteger));
    for (const person of flushedGame.disciples) {
      if (flushedFacePersonIds.has(person.id)) {
        person.nativeFaceSaveQueued = pendingFacePersonIds.has(person.id);
      }
    }
    if (!await persistGame(flushedGame, archive)) {
      announce('ZIP 已匯出，但瀏覽器未能同步本機封存與存檔佇列；目前進度保留，待存佇列仍在。', 'warning');
      return;
    }
    game = flushedGame;
    nativeArchiveCache = archive;
    render();

    const fileCount = Number(response.headers.get('X-Native-Save-File-Count')) || 0;
    announce(`已匯出 ${fileCount} 個原生 .sa 檔案的 ZIP，包含 ${projectedNewEquipmentKeys.size} 件新造法器列、${projectedEquipmentFaceKeys.size} 組法器外觀向量、${projectedPersonFaceIds.size} 筆人物外觀向量與 ${projectedPersonalHistoryRows.size} 筆個人記事列${skippedNewEquipmentKeys.size || skippedEquipmentFaceKeys.size || skippedPersonFaceIds.size || skippedPersonalHistoryRows.size ? `；另有 ${skippedNewEquipmentKeys.size} 件法器列、${skippedEquipmentFaceKeys.size} 組法器外觀、${skippedPersonFaceIds.size} 筆人物外觀及 ${skippedPersonalHistoryRows.size} 筆記事因順序、欄位或來源表不完整而略過` : ''}。本機封存與已寫入佇列已同步；內容尚未由原 App 載入驗收，匯出未修改 App Documents。`);
  } catch (error) {
    announce(error instanceof Error ? error.message : '原生存檔 ZIP 匯出失敗。', 'warning');
  } finally {
    nativeImportBusy = false;
    syncNativeMainLoopScheduler();
    render();
  }
}

app.addEventListener('scroll', (event) => {
  if (!battleRosterOpen || !game) return;
  const roster = event.target.closest?.('[data-fightteam-roster]');
  if (!roster || roster.scrollTop + roster.clientHeight < roster.scrollHeight - 4) return;
  const nextVisibleCount = getNextNativeFightRosterVisibleCount(
    battleRosterVisibleCount,
    game.disciples.length,
  );
  if (nextVisibleCount === battleRosterVisibleCount) return;
  const previousScrollTop = roster.scrollTop;
  battleRosterVisibleCount = nextVisibleCount;
  render();
  const updatedRoster = app.querySelector('[data-fightteam-roster]');
  if (updatedRoster) updatedRoster.scrollTop = previousScrollTop;
}, true);

app.addEventListener('submit', async (event) => {
  if (nativeImportBusy) {
    event.preventDefault();
    return;
  }
  if (event.target.id === 'save-slot-rename-form') {
    event.preventDefault();
    const slot = findSaveSlot(saveSlotDialog?.slotId);
    if (!slot) return;
    const value = String(event.target.querySelector('[name="slotName"]')?.value ?? '');
    saveSlotDialog = { ...saveSlotDialog, value };
    await changeSaveSlot(() => renameSaveSlotAsync(slot.id, value), '欄位名稱已更新。');
    return;
  }
  if (event.target.id === 'native-archive-search') {
    event.preventDefault();
    nativeArchiveQuery = String(event.target.querySelector('[name="query"]')?.value ?? '').trim();
    nativeArchivePageIndex = 0;
    nativeArchiveSelectedIndex = null;
    render();
    return;
  }
  if (event.target.id === 'start-form') {
    event.preventDefault();
    const form = new FormData(event.target);
    cancelPendingSeasonAdvance();
    const selectedTraitIds = form.getAll('initialTraits').map((value) => Number(value));
    const selectedTraitSet = new Set(selectedTraitIds);
    const initialTraits = nativeInitialTraitSelectionOrder.filter((id) => selectedTraitSet.has(id));
    for (const id of selectedTraitIds) {
      if (!initialTraits.includes(id)) initialTraits.push(id);
    }
    const founderSurname = String(form.get('founderSurname') ?? '季').trim().slice(0, 8) || '季';
    const founderGivenName = String(form.get('founderGivenName') ?? '雲岫').trim().slice(0, 8) || '雲岫';
    const selectedSexCode = Number(form.get('founderSexCode'));
    const selectedFounderSexCode = selectedSexCode === 4 ? 4 : 3;
    if (nativeStartSexCode !== selectedFounderSexCode) resetNativeStartAppearance(selectedFounderSexCode);
    game = createGame(String(form.get('sectName') ?? '雲棲宗'), {
      initialTraits,
      founderNameParts: { namel: founderSurname, namef: founderGivenName },
      founderSexCode: selectedFounderSexCode,
      founderAppearance: [...nativeStartAppearance],
    });
    setStarterChecklistOpen(true);
    nativeExileConfirmation = null;
    displayedNativeDate = currentSeasonLabel(game);
    syncBattleTeamFromNative();
    nativeArchiveCache = null;
    secondaryRoute = null;
    nativeChampionshipDialogOpen = false;
    nativeChampionshipEntered = false;
    nativeChampionshipPrizeId = null;
    selectedId = game.disciples[0].id;
    activeTab = 'overview';
    const createdGame = game;
    const outgoing = gameBeforeNewGame;
    gameBeforeNewGame = null;
    saveSlots = null;
    render();
    let saved = false;
    let backup = null;
    try {
      // The old sect moves to the automatic backup as the new one takes its place.
      if (outgoing) backup = await enqueueSave(() => replaceCurrentSaveAsync(createdGame, outgoing, { note: '開新局前的進度' }));
      saved = backup?.ok || await persistGame(createdGame);
    } catch {
      saved = false;
    }
    if (!saved) {
      announce('新門派已建立，但瀏覽器未能儲存；舊門派仍可從起始畫面繼續。', 'warning');
      return;
    }
    if (!await clearNewGameSnapshotAsync()) {
      announce('新門派已儲存，但舊門派續玩快照未能清除。', 'warning');
      return;
    }
    archivedNewGameSnapshotAvailable = false;
    saveSlots = null;
    if (activeTab === 'settings') void refreshSaveSlots();
    const backupMessage = backup?.ok
      ? '上一個門派在「設置」的自動備份，可以一鍵還原。'
      : backup ? `${backup.message}，上一個門派沒有自動備份。` : '';
    announce(`${createdGame.sectName}已立下山門並儲存。${backupMessage}`);
  }
  if (event.target.id === 'legacy-form') {
    event.preventDefault();
    const form = new FormData(event.target);
    finishAction(passLegacy(game, form.get('mentor'), form.get('heir')));
  }
});

app.addEventListener('change', async (event) => {
  if (nativeImportBusy) return;
  const target = event.target;
  if (target.matches('[data-native-start-sex]')) {
    if (!target.checked) return;
    resetNativeStartAppearance(Number(target.value));
    refreshNativeStartFaceEditor();
    return;
  }
  if (target.matches('[data-native-start-face-selector]')) {
    const slot = Number(target.dataset.nativeStartFaceSelector);
    const field = NATIVE_START_FACE_SELECTORS.find((item) => item.slot === slot);
    const maximum = field ? NATIVE_PERSON_FACE_TABLES[field.table][nativeStartSexCode - 3] : -1;
    const value = Number(target.value);
    if (Array.isArray(nativeStartAppearance) && field
      && Number.isInteger(value) && value >= 0 && value <= maximum) {
      nativeStartAppearance = [...nativeStartAppearance];
      nativeStartAppearance[slot] = value;
      refreshNativeStartFaceEditor();
    }
    return;
  }
  if (target.matches('[data-native-initial-trait]')) {
    const id = Number(target.value);
    if (target.checked) {
      if (!nativeInitialTraitSelectionOrder.includes(id)) nativeInitialTraitSelectionOrder.push(id);
    } else {
      nativeInitialTraitSelectionOrder = nativeInitialTraitSelectionOrder.filter((selectedId) => selectedId !== id);
    }
    updateNativeInitialTraitGongdePreview();
  } else if (target.matches('[data-sect-master]')) {
    const assigned = assignSectMaster(game, target.value);
    syncBattleTeamFromNative();
    commit(assigned ? '掌門交接已完成；job1、原職務釋出與事件 139 已記錄。' : '無法交接掌門：候選需為在門、可行動且年滿 15 歲的弟子。');
  } else if (target.matches('[data-native-master-replacement-person]')) {
    nativeMasterReplacementSelectedId = target.value || null;
  } else if (target.matches('[data-job-person]')) {
    const [jobId, slotValue] = target.value.split('|', 2);
    const targetIndex = slotValue === undefined ? 0 : Number(slotValue);
    const assigned = assignJob(game, target.dataset.jobPerson, jobId, targetIndex);
    syncBattleTeamFromNative();
    commit(assigned ? `弟子職務已調整至名冊槽 ${targetIndex}；副手名冊按原生 lv 追加。` : '無法派任：請確認弟子狀態與該目標尚有可用副手名額。');
  } else if (target.matches('[data-work-manager]')) {
    const jobId = target.dataset.workManager;
    const targetIndex = Number(target.dataset.workTarget ?? 0);
    const assigned = assignWorkManager(game, jobId, target.value, targetIndex);
    const targetLabel = target.dataset.workTargetName ? `（${target.dataset.workTargetName}）` : '';
    commit(assigned ? `${WORK_MANAGER_REQUIREMENTS[jobId].title}${targetLabel}已更新。` : '請先將該弟子派任到對應職務。');
  } else if (target.matches('[data-peak-master]')) {
    const nativeJob = Number(target.dataset.peakMaster);
    const assigned = assignPeakMaster(game, nativeJob, target.value || null);
    const title = getNativeJobRole(nativeJob)?.title ?? '峰主';
    const nativeBossKey = `work${nativeJob}boss`;
    const nativeRoleSuffix = game.nativeSaveMaps?.ints
      && typeof game.nativeSaveMaps.ints === 'object'
      && !Array.isArray(game.nativeSaveMaps.ints)
      ? `；${nativeBossKey} 已同步` : '';
    commit(assigned ? `${title}任命已更新${nativeRoleSuffix}；其他產量影響仍待確認。` : '無法更新此峰峰主任命。');
  } else if (target.matches('[data-production-target]')) {
    const result = setProductionTarget(game, target.dataset.productionTarget, target.value);
    commit(result.ok ? `已切換至${result.targetName}，未完成進度已保留。` : result.message);
  } else if (target.matches('[data-native-w2-role]')) {
    const deputySlotIndex = target.dataset.nativeW2DeputySlot === undefined
      ? null
      : Number(target.dataset.nativeW2DeputySlot);
    const result = setNativeW2SlotRole(
      game,
      Number(target.dataset.nativeW2RoleSlot),
      target.dataset.nativeW2RoleKind,
      deputySlotIndex,
      target.value,
    );
    if (result.ok) {
      syncBattleTeamFromNative();
      const personName = result.personId === null ? null : getDisciple(game, result.personId)?.name;
      commit(result.cleared
        ? `${result.key} 已清空；原副手 lv 槽數保留，空位不重排。`
        : `${personName ?? '弟子'}已派任至 ${result.key}；其原職位已釋出。`);
    } else {
      announce(result.message, 'warning');
      render();
    }
  } else if (target.matches('[data-exploration-w2-roster-slot]')) {
    const result = setExplorationNativeW2RosterSlot(game, target.value);
    if (result.ok) commit(result.message);
    else {
      announce(result.message, 'warning');
      render();
    }
  } else if (target.matches('[data-exploration-leader]')) {
    const result = setExplorationLeader(game, target.value);
    if (result.ok) syncBattleTeamFromNative();
    finishAction(result);
  } else if (target.matches('[data-exploration-deputy]')) {
    const result = setExplorationDeputy(game, target.dataset.explorationDeputy, target.checked);
    if (result.ok) syncBattleTeamFromNative();
    finishAction(result);
  } else if (target.matches('[data-equip-person]')) {
    const id = target.value;
    if (!id) {
      finishAction(unequipItem(game, target.dataset.equipPerson, Number(target.dataset.equipSlot)));
    } else finishAction(equipItem(game, target.dataset.equipPerson, id));
  } else if (target.matches('[data-book-writer]')) {
    finishAction(setBookWriter(game, target.value === '-1' ? null : target.value));
  } else if (target.matches('[data-team]')) {
    const id = toPersonId(target.dataset.team);
    if (!setNativeFightTeamMember(game, id, target.checked)) {
      announce('無法調整此隊員；名冊只接受原生職務 0／-1 且年滿 15 歲的合格弟子。', 'warning');
      render();
      return;
    }
    syncBattleTeamFromNative();
    const persisted = await persistGame(game);
    render();
    announce(persisted
      ? `${getDisciple(game, id)?.name ?? '隊員'}已${target.checked ? '加入' : '退出'}除魔隊。`
      : '隊伍已更新，但本機存檔失敗。', persisted ? 'success' : 'warning');
  } else if (target.matches('[data-native-fight-target]')) {
    const targetIndex = Number(target.dataset.nativeFightTarget);
    if (setNativeFightTarget(game, targetIndex, target.checked)) {
      commit(`魔修來襲目標 fighttar${targetIndex} 已${target.checked ? '啟用' : '停用'}。`);
    } else announce('無法更新此魔修目標。', 'warning');
  } else if (target.matches('[data-enemy]')) {
    battleEnemy = target.value;
    render();
  }
});

app.addEventListener('input', (event) => {
  const target = event.target;
  if (!target.matches('[data-native-start-face-slider]')) return;
  const slot = Number(target.dataset.nativeStartFaceSlider);
  const field = NATIVE_START_FACE_SLIDERS.find((item) => item.slot === slot);
  const value = Number(target.value);
  if (!Array.isArray(nativeStartAppearance) || !field
    || !Number.isInteger(value) || value < field.min || value > field.max) return;
  nativeStartAppearance = [...nativeStartAppearance];
  nativeStartAppearance[slot] = value;
  const output = target.parentElement?.querySelector('output');
  if (output) output.textContent = String(value);
  refreshNativeStartFacePortraits();
});

app.addEventListener('click', async (event) => {
  const button = event.target.closest('[data-action]');
  if (!button || button.disabled) return;
  const { action } = button.dataset;
  if (nativeImportBusy && action !== 'native-import-accept' && action !== 'native-import-cancel') return;
  if (action === 'native-start-face-color') {
    const { kind } = button.dataset;
    const index = Number(button.dataset.index);
    if (!Array.isArray(nativeStartAppearance)) return;
    try {
      nativeStartAppearance = nativePersonAppearanceWithColorPalette(kind, nativeStartAppearance, index);
      refreshNativeStartFaceEditor();
    } catch {
      // Ignore malformed controls; the palette helper validates kind and index.
    }
    return;
  }
  if (action === 'continue') {
    cancelPendingSeasonAdvance();
    const hasArchivedSnapshot = archivedNewGameSnapshotAvailable || hasNewGameSnapshotLocally();
    if (hasArchivedSnapshot) {
      const archivedGame = await loadNewGameSnapshotAsync();
      if (archivedGame) {
        const promoted = await persistGame(archivedGame);
        if (!promoted) {
          announce('無法安全恢復封存門派；現有進度未切換。', 'warning');
          return;
        }
        if (!await clearNewGameSnapshotAsync()) {
          announce('封存門派已恢復，但續玩快照無法清除；請稍後重試。', 'warning');
          return;
        }
        archivedNewGameSnapshotAvailable = false;
        game = archivedGame;
      }
    }
    gameBeforeNewGame = null;
    game ??= await loadSavedGameAsync();
    game = withNativeLoadEvent178(game);
    nativeChoicePausedForInfoKey = null;
    nativeExileConfirmation = null;
    displayedNativeDate = game ? currentSeasonLabel(game) : null;
    queueNativeMasterDeathCheckFromCurrentSave();
    if (game) {
      nativeChampionshipDialogOpen = false;
      nativeChampionshipEntered = false;
      nativeChampionshipPrizeId = null;
      syncBattleTeamFromNative();
      selectedId = game.disciples[0]?.id ?? 1;
      nativeArchiveCache = null;
      secondaryRoute = null;
      activeTab = 'overview';
      render();
      announce(`歡迎回到${game.sectName}。`);
    }
    return;
  }
  if (!game) return;
  if (action === 'native-choice-resume-prompt') {
    nativeChoicePausedForInfoKey = null;
    render();
    return;
  }
  if (action === 'native-history-person') {
    const personId = toPersonId(button.dataset.personId);
    const person = getDisciple(game, personId);
    if (!person) return;
    const choiceKey = button.dataset.choiceKey;
    const pendingChoice = choiceKey ? nativeRelationshipChoiceEvent() : null;
    if (pendingChoice
      && nativeRelationshipChoiceKey(pendingChoice.action, pendingChoice.event) === choiceKey) {
      nativeChoicePausedForInfoKey = choiceKey;
    }
    selectedId = personId;
    activeTab = 'disciples';
    secondaryRoute = null;
    if (person.alive && !person.leave) {
      const index = game.disciples.filter((candidate) => candidate.alive && !candidate.leave)
        .findIndex((candidate) => candidate.id === personId);
      if (index >= 0) activeRosterPage = Math.floor(index / ROSTER_PAGE_SIZE);
    } else if (person.alive && person.leave) {
      const index = game.disciples.filter((candidate) => candidate.alive && candidate.leave)
        .findIndex((candidate) => candidate.id === personId);
      if (index >= 0) departedRosterPage = Math.floor(index / ROSTER_PAGE_SIZE);
    }
    render();
    return;
  }
  if (action === 'native-master-revive') {
    const context = nativeMasterDeathContext();
    if (!context) return;
    if (context.pillIndex === null) {
      announce('掌門的原生特質資料不完整，無法判定復活分支。', 'warning');
      return;
    }
    const stock = getNativeDrugCount(game, context.pillIndex);
    nativeMasterDeathFlow = {
      ...nativeMasterDeathFlow,
      masterId: context.master.id,
      kind: stock > 0 ? 'item-confirm' : 'no-stock',
      pillIndex: context.pillIndex,
    };
    render();
    return;
  }
  if (action === 'native-master-replace') {
    const context = nativeMasterDeathContext();
    if (!context) return;
    const kind = context.hasReplacementCount ? 'replacement' : 'newgame-confirm';
    if (kind === 'replacement') prepareNativeSectMasterReplacementCandidates(game);
    nativeMasterDeathFlow = {
      ...nativeMasterDeathFlow,
      masterId: context.master.id,
      kind,
    };
    render();
    return;
  }
  if (action === 'native-master-newgame') {
    const context = nativeMasterDeathContext();
    if (!context) return;
    nativeMasterDeathFlow = { ...nativeMasterDeathFlow, masterId: context.master.id, kind: 'newgame-confirm' };
    render();
    return;
  }
  if (action === 'native-master-newgame-start' || action === 'new-game-start') {
    if (!game) return;
    cancelPendingSeasonAdvance();
    let archived = false;
    try {
      archived = await saveNewGameSnapshotAsync(game);
    } catch {
      archived = false;
    }
    if (!archived) {
      announce('無法安全封存目前門派；原有進度未變更。', 'warning');
      return;
    }
    archivedNewGameSnapshotAvailable = true;
    gameBeforeNewGame = game;
    game = null;
    nativeExileConfirmation = null;
    displayedNativeDate = null;
    nativeMasterDeathFlow = null;
    nativeMasterReplacementSelectedId = null;
    nativeArchiveCache = null;
    secondaryRoute = null;
    selectedId = 1;
    activeTab = 'overview';
    render();
    announce(saveSlots?.ok === false
      ? '上一輪已封存；這個瀏覽器不能自動備份，建立新門派後舊進度會被取代。要保留請先按「繼續上次修行」再匯出存檔。'
      : '上一輪已封存；建立新門派後才會取代目前存檔。');
    return;
  }
  if (action === 'native-master-item-confirm') {
    const flow = nativeMasterDeathFlow;
    if (!flow || flow.kind !== 'item-confirm') return;
    if (flow.pillIndex === 0) {
      nativeMasterDeathFlow = { ...flow, kind: 'backend-unresolved' };
      render();
      announce('原生九轉還魂丹需要 useitemv.php 回應；本機沒有送出交易。', 'warning');
      return;
    }
    const result = reviveSectMasterWithLongevityPill(game, flow.masterId);
    if (!result.ok) {
      nativeMasterDeathFlow = result.status === 'no-stock'
        ? { ...flow, kind: 'no-stock' }
        : { ...flow, kind: 'closed' };
      render();
      announce(result.message, 'warning');
      return;
    }
    syncBattleTeamFromNative();
    nativeMasterDeathFlow = null;
    commit(result.message);
    return;
  }
  if (action === 'native-master-no-stock-shop') {
    if (!nativeMasterDeathFlow || nativeMasterDeathFlow.kind !== 'no-stock') return;
    nativeMasterDeathFlow = { ...nativeMasterDeathFlow, kind: 'shop-unavailable' };
    render();
    return;
  }
  if (action === 'native-master-replacement-confirm') {
    const assigned = assignSectMaster(game, nativeMasterReplacementSelectedId);
    if (!assigned) {
      announce('無法接任掌門：原生候選需為在門、可行動且年滿 15 歲的弟子。', 'warning');
      render();
      return;
    }
    nativeMasterDeathFlow = null;
    syncBattleTeamFromNative();
    commit('新掌門已接任；job1、原職務釋出與事件 139 已記錄。');
    return;
  }
  if (action === 'native-master-death-close') {
    if (nativeMasterDeathFlow) nativeMasterDeathFlow = { ...nativeMasterDeathFlow, kind: 'closed' };
    render();
    return;
  }
  if (action === 'native-help-open') {
    nativeHelpOpen = true;
    nativeOverviewTooltipKey = null;
    render();
    return;
  }
  if (action === 'native-equipment-soul-face-open') {
    const categoryId = Number(button.dataset.category);
    const nativeId = Number(button.dataset.nativeId);
    const hasSoulFace = game.equipment.some((item) => {
      const face = nativeEquipmentSoulFace(item);
      return face?.categoryId === categoryId && face.nativeId === nativeId;
    });
    if (!hasSoulFace) return;
    nativeEquipmentSoulFacePreview = { categoryId, nativeId };
    render();
    return;
  }
  if (action === 'native-equipment-soul-face-close') {
    nativeEquipmentSoulFacePreview = null;
    render();
    return;
  }
  if (action === 'native-overview-tooltip-open') {
    const key = button.dataset.helpKey;
    if (!getNativeOverviewTooltip(game, key)) return;
    nativeHelpOpen = false;
    nativeOverviewTooltipKey = key;
    render();
    return;
  }
  if (action === 'native-help-close') {
    nativeHelpOpen = false;
    nativeOverviewTooltipKey = null;
    render();
    return;
  }
  if (action === 'resolve-native-auto-recruitment') {
    cancelNativeRelationshipChoiceCountdown(action, game.pendingNativeAutoRecruitments?.[0]);
    resolveNativeAutoRecruitmentChoice(button.dataset.outcome);
    return;
  }
  if (action === 'resolve-native-birth-choice') {
    resolveNativeRelationshipChoice(action, button.dataset.outcome);
    return;
  }
  if (action === 'resolve-native-guest-relationship') {
    resolveNativeRelationshipChoice(action, button.dataset.outcome);
    return;
  }
  if (action === 'resolve-native-relationship') {
    resolveNativeRelationshipChoice(action, button.dataset.outcome);
    return;
  }
  if (action === 'championship-open') {
    const gate = getNativeChallengeGateStatus(game);
    if (!gate?.buttonAvailable) {
      announce(nativeChampionshipGateExplanation(gate), 'warning');
      render();
      return;
    }
    nativeChampionshipDialogOpen = true;
    nativeChampionshipPrizeId = null;
    render();
    return;
  }
  if (action === 'championship-prize-select') {
    if (!nativeChampionshipDialogOpen) return;
    const selectedId = Number(button.dataset.equipment);
    const candidate = getNativeChampionshipPrizeCandidates(game)
      .find((item) => item.id === selectedId);
    if (!candidate) {
      nativeChampionshipPrizeId = null;
      announce('此法器已不在庫房，請重新選擇大比獎品。', 'warning');
      render();
      return;
    }
    nativeChampionshipPrizeId = candidate.id;
    render();
    return;
  }
  if (action === 'championship-cancel') {
    nativeChampionshipDialogOpen = false;
    nativeChampionshipPrizeId = null;
    render();
    return;
  }
  if (action === 'championship-accept') {
    if (!nativeChampionshipDialogOpen) return;
    const result = acceptNativeChampionshipChallenge(game, nativeChampionshipPrizeId);
    if (!result.ok) {
      if (!result.gate?.buttonAvailable) nativeChampionshipDialogOpen = false;
      announce(result.message, 'warning');
      render();
      return;
    }
    nativeChampionshipDialogOpen = false;
    nativeChampionshipPrizeId = null;
    nativeChampionshipEntered = true;
    commit(`已選擇法器作為宗門大比獎品。${result.message} 請從已解析的候選師父中選擇；賽程與最終結算尚未還原。`);
    return;
  }
  if (action === 'championship-finish') {
    const candidateId = toPersonId(button.dataset.candidate);
    const event = game?.pendingNativeChampionships?.find(({ candidateId: id }) => id === candidateId);
    if (!event || event.stage === 'dischampion-unmodeled' || event.stage === 'resolved-partial') return;
    if (event.masterId === -1) {
      nativeChampionshipNoMasterAskCandidateId = candidateId;
      render();
      return;
    }
    const result = resolveNativeChampionshipDecision(game, candidateId, 'master-selected');
    if (!result.ok) {
      announce('這位候選師父的原生資格已改變，請重新選擇。', 'warning');
      render();
      return;
    }
    nativeChampionshipEntered = false;
    commit('已套用可確認的大比師徒、記事與法器效果。其他候選名冊效果仍待確認；原生結算回呼已恢復宗門主迴圈。');
    return;
  }
  if (action === 'championship-no-master-cancel') {
    nativeChampionshipNoMasterAskCandidateId = null;
    render();
    return;
  }
  if (action === 'championship-no-master-confirm') {
    const result = resolveNativeChampionshipDecision(
      game, button.dataset.candidate, 'no-master',
    );
    nativeChampionshipNoMasterAskCandidateId = null;
    if (!result.ok) {
      announce('候選甄選狀態已改變，沒有套用這次決定。', 'warning');
      render();
      return;
    }
    nativeChampionshipEntered = false;
    commit('已依原生 dischampion 套用不指定師尊的獎品與記事效果。其他候選名冊效果仍待確認；原生結算回呼已恢復宗門主迴圈。');
    return;
  }
  if (action === 'championship-master-select') {
    const result = setNativeChampionshipMasterSelection(
      game, button.dataset.candidate, button.dataset.master,
    );
    if (!result.ok) {
      announce('此師父的原生資格資料不足或已不符合條件。', 'warning');
      render();
      return;
    }
    commit('已依 dischoosemaster 的 +0x98 直接欄位寫入選擇師父；收徒與獎品結算仍待還原。');
    return;
  }
  if (action === 'championship-entry-close') {
    nativeChampionshipEntered = false;
    nativeChampionshipPrizeId = null;
    render();
    return;
  }
  if (action === 'tab') {
    secondaryRoute = null;
    nativeChampionshipDialogOpen = false;
    nativeChampionshipPrizeId = null;
    if (button.dataset.tab !== 'battle') {
      battleRosterOpen = false;
    }
    activeTab = button.dataset.tab;
    if (activeTab === 'battle') syncBattleTeamFromNative();
    // Going to a waiting choice also reopens it if it was set aside.
    if (button.dataset.focus === 'pending-choice') nativeChoicePausedForInfoKey = null;
    render();
    // Another tab may have changed the slots since they were last read.
    if (activeTab === 'settings') void refreshSaveSlots();
    focusTarget(button.dataset.focus);
  } else if (action === 'starter-checklist-close') {
    setStarterChecklistOpen(false);
    render();
    focusTarget('next-steps');
    announce('已關閉新手清單，可在設置頁重新打開。', 'info');
  } else if (action === 'starter-checklist-toggle') {
    setStarterChecklistOpen(!starterChecklistOpen);
    render();
    focusTarget('starter-checklist-setting');
    announce(starterChecklistOpen ? '新手清單已放回行動頁。' : '已隱藏新手清單。', 'info');
  } else if (action === 'native-work-page-guide') {
    const pageIndex = Number(button.dataset.pageIndex);
    if (Number.isInteger(pageIndex) && pageIndex >= 0 && pageIndex < NATIVE_WORK_PAGE_GUIDES.length) {
      nativeWorkPageGuideIndex = pageIndex;
      render();
    }
  } else if (action === 'battle-roster-open') {
    battleRosterOpen = true;
    battleRosterVisibleCount = NATIVE_FIGHT_ROSTER_BATCH_SIZE;
    render();
  } else if (action === 'home-battle-roster') {
    if (game.nativeCombat) return;
    secondaryRoute = null;
    activeTab = 'battle';
    syncBattleTeamFromNative();
    battleRosterOpen = true;
    battleRosterVisibleCount = NATIVE_FIGHT_ROSTER_BATCH_SIZE;
    render();
  } else if (action === 'home-enemy-step') {
    if (game.nativeCombat) return;
    const currentIndex = Math.max(0, ENEMIES.findIndex((item) => item.id === battleEnemy));
    const delta = Number(button.dataset.delta);
    if (!Number.isInteger(delta) || delta === 0 || ENEMIES.length === 0) return;
    const nextIndex = (currentIndex + delta % ENEMIES.length + ENEMIES.length) % ENEMIES.length;
    battleEnemy = ENEMIES[nextIndex].id;
    render();
  } else if (action === 'battle-roster-close') {
    battleRosterOpen = false;
    const ledgerUpdated = syncNativeFightAttackLedger(game, battleTeam);
    const saved = ledgerUpdated ? await persistGame(game) : true;
    render();
    if (!saved) announce('隊伍已確認，但本機存檔失敗。', 'warning');
  } else if (action === 'native-archive-open') {
    await openNativeArchive(button.dataset.view);
  } else if (action === 'native-archive-close') {
    secondaryRoute = null;
    render();
  } else if (action === 'native-person-palette-open') {
    secondaryRoute = 'native-person-palette';
    render();
  } else if (action === 'native-person-palette-close') {
    secondaryRoute = null;
    render();
  } else if (action === 'native-person-palette-select') {
    const { kind } = button.dataset;
    const index = Number(button.dataset.index);
    if (!Object.hasOwn(NATIVE_PERSON_COLOR_PALETTES, kind)
      || !Number.isInteger(index)
      || index < 0
      || index >= NATIVE_PERSON_COLOR_PALETTES[kind].length) {
      announce('無法更新這個原生色票。', 'warning');
      return;
    }
    if (!game.nativeSaveMaps || typeof game.nativeSaveMaps !== 'object' || Array.isArray(game.nativeSaveMaps)) {
      game.nativeSaveMaps = {};
    }
    if (!game.nativeSaveMaps.ints || typeof game.nativeSaveMaps.ints !== 'object' || Array.isArray(game.nativeSaveMaps.ints)) {
      game.nativeSaveMaps.ints = {};
    }
    const key = NATIVE_PERSON_COLOR_SAVE_KEYS[kind];
    game.nativeSaveMaps.ints[key] = index;
    commit(`${kind === 'bodycolor' ? '膚色' : '瞳色'}已設為色票 ${index + 1}。`);
  } else if (action === 'native-archive-kind') {
    nativeArchiveViewKind = button.dataset.view === 'history' ? 'history' : 'deadPeople';
    nativeArchiveQuery = '';
    nativeArchivePageIndex = 0;
    nativeArchiveSelectedIndex = null;
    render();
  } else if (action === 'native-archive-page') {
    nativeArchivePageIndex = Number(button.dataset.page);
    nativeArchiveSelectedIndex = null;
    render();
  } else if (action === 'native-archive-select') {
    nativeArchiveSelectedIndex = Number(button.dataset.index);
    render();
  } else if (action === 'native-archive-clear') {
    nativeArchiveQuery = '';
    nativeArchivePageIndex = 0;
    nativeArchiveSelectedIndex = null;
    render();
  } else if (action === 'select-person') {
    selectedId = toPersonId(button.dataset.id);
    const selectedPerson = getDisciple(game, selectedId);
    const previousBookEffects = Array.isArray(selectedPerson?.effects?.[0]) ? [...selectedPerson.effects[0]] : null;
    const bookRefresh = selectedPerson ? refreshNativeBookEffectsForPerson(game, selectedPerson) : null;
    if (bookRefresh?.status === 'applied' && previousBookEffects
      && previousBookEffects.some((value, index) => value !== selectedPerson.effects[0][index])) {
      await persistGame(game);
    }
    if (selectedPerson?.alive && !selectedPerson.leave) {
      const activeIndex = game.disciples.filter((person) => person.alive && !person.leave).findIndex((person) => person.id === selectedId);
      if (activeIndex >= 0) activeRosterPage = Math.floor(activeIndex / ROSTER_PAGE_SIZE);
    }
    if (activeTab === 'overview' || activeTab === 'disciples' || activeTab === 'library') render();
    else {
      activeTab = 'disciples';
      render();
    }
  } else if (action === 'focus-breakthrough') {
    selectedId = toPersonId(button.dataset.id);
    activeTab = 'overview';
    render();
    announce('已將弟子破境推演置於宗門總覽。');
  } else if (action === 'next-season') {
    toggleSeasonAdvance();
  } else if (action === 'game-speed') {
    const index = Number(button.dataset.speed);
    if (setGameSpeed(game, index)) commit(`推演速度已設為「${getGameSpeed(game).label}・${getGameSpeed(game).waitSeconds} 秒」。`);
    else announce('無法設定此推演速度。', 'warning');
  } else if (action === 'native-autosave-interval') {
    const index = Number(button.dataset.index);
    if (setNativeAutoSaveInterval(game, index)) {
      const interval = getNativeAutoSaveInterval(game);
      commit(`存檔時間已設為${interval.displayLabel}（${interval.dayEventCalls} 次 root.dayevent 處理）。`);
    } else announce('無法設定原生自動存檔週期。', 'warning');
  } else if (action === 'native-autoselect-mode') {
    const mode = Number(button.dataset.mode);
    if (setNativeAutoSelectMode(game, mode)) {
      commit(`原生彈框自動選擇已設為${mode === NATIVE_AUTOSELECT_MODE.countdown ? ' 60 秒倒數後拒絕' : '立即拒絕'}。`);
    } else announce('無法設定原生彈框自動選擇。', 'warning');
  } else if (action === 'adjust-workforce') {
    const jobId = button.dataset.job;
    const result = adjustWorkforceCount(game, jobId, Number(button.dataset.delta));
    if (result.ok) {
      const hasNativeCountMap = Boolean(game.nativeSaveMaps?.ints
        && typeof game.nativeSaveMaps.ints === 'object' && !Array.isArray(game.nativeSaveMaps.ints));
      commit(`${result.key}計數已調整為 ${fmt(result.count)}${hasNativeCountMap ? '，已同步原生帳本並套用外門名額與職務上限' : ''}。`);
    }
    else announce(result.message, 'warning');
  } else if (action === 'adjust-native-w2-work-count') {
    const result = adjustNativeW2WorkCount(game, Number(button.dataset.delta));
    if (result.ok) commit(`原生 ${result.key} 工作計數已調整為 ${fmt(result.count)}；外門名額與 work2lv×30 上限已套用，個人派工映射仍未確認。`);
    else announce(result.message, 'warning');
  } else if (action === 'adjust-native-work-target') {
    const workType = Number(button.dataset.workType);
    const slotIndex = Number(button.dataset.nativeWorkTarget);
    const result = adjustNativeWorkTargetSelection(game, workType, slotIndex, Number(button.dataset.delta));
    if (result.ok) {
      const maximum = NATIVE_WORK_TARGET_OPTIONS_BY_TYPE[workType]?.at(-1)?.index ?? result.targetValue;
      commit(`${result.key} 已設為${result.targetName}（原生選項 ${result.targetValue}/${maximum}）。`);
    } else announce(result.message, 'warning');
  } else if (action === 'add-native-work-target-slot' || action === 'add-native-w2-target-slot') {
    const workType = action === 'add-native-w2-target-slot' ? 2 : Number(button.dataset.workType);
    const result = addNativeWorkTargetSlot(game, workType);
    if (result.ok) commit(`${result.key} 目標名冊槽已增加至 ${fmt(result.count)}，扣除 ${fmt(result.cost)} 青玉（rock0）；不變更弟子職務或人員對應。`);
    else announce(result.message, 'warning');
  } else if (action === 'add-native-w2-deputy-slot') {
    const result = addNativeW2DeputySlot(game, Number(button.dataset.slotIndex));
    if (result.ok) commit(`${result.key} 已建立並設為 -1，${result.countKey} 更新為 ${result.deputySlotCount}；副手由 p${result.slotIndex} 起追加。`);
    else announce(result.message, 'warning');
  } else if (action === 'unlock-native-work-material') {
    const result = unlockNativeWorkMaterial(game, Number(button.dataset.workType), Number(button.dataset.targetIndex));
    if (result.ok) commit(`原生 ${result.key} 已解鎖，扣除 1 單位並更新對應浮點帳本。`);
    else announce(result.message, 'warning');
  } else if (action === 'unlock-native-work-building') {
    const result = unlockNativeWorkBuilding(game, Number(button.dataset.workIndex));
    if (result.ok) commit(`原生 ${result.flagKey} 已營建，扣除 ${fmtNativeRate(result.cost)} 青玉並更新工作等級旗標。`);
    else announce(result.message, 'warning');
  } else if (action === 'upgrade-native-work-building') {
    const result = upgradeNativeWorkBuilding(game, Number(button.dataset.workType));
    if (result.ok) commit(`建築升至第 ${fmt(result.level)} 階，消耗 ${result.cost.toLocaleString('zh-TW')} 靈石。`);
    else announce('建築升級條件未滿足。', 'warning');
  } else if (action === 'upgrade-native-sale-bonus') {
    const result = upgradeNativeMarketSaleBonus(game);
    if (result.ok) commit(`鑒寶堂升至第 ${fmtNativeRate(result.level)} 階，扣除 ${fmtNativeRate(result.cost)} 功德；素材賣價加成 +${fmtNativeRate(result.saleBonusPercent)}%。`);
    else announce(result.message, 'warning');
  } else if (action === 'upgrade-native-gongde-facility') {
    const result = upgradeNativeGongdeFacility(game, Number(button.dataset.gongdeIndex));
    if (result.ok) commit(`${result.name}升至第 ${fmtNativeRate(result.level)} 階，扣除 ${fmtNativeRate(result.cost)} 功德；效果帳本值 ${result.effectPercent > 0 ? '+' : ''}${fmtNativeRate(result.effectPercent)}%。`);
    else announce(result.message, 'warning');
  } else if (action === 'upgrade-native-main-peak') {
    const result = upgradeNativeMainPeak(game);
    if (result.ok) commit(`主峰升至第 ${fmtNativeRate(result.level)} 階，扣除 ${result.cost.toLocaleString('zh-TW')} 靈石。`);
    else announce(result.message, 'warning');
  } else if (action === 'save') {
    const saved = await persistGame(game);
    announce(saved ? '宗門進度已儲存在此瀏覽器。' : '瀏覽器未能儲存進度。', saved ? 'success' : 'warning');
  } else if (action === 'export') {
    exportSave();
  } else if (action === 'native-archive-export') {
    await exportNativeArchive();
  } else if (action === 'native-save-zip-export') {
    await exportNativeSaveZip();
  } else if (action === 'reload') {
    cancelPendingSeasonAdvance();
    game = withNativeLoadEvent178(await loadSavedGameAsync());
    nativeChoicePausedForInfoKey = null;
    nativeExileConfirmation = null;
    displayedNativeDate = game ? currentSeasonLabel(game) : null;
    queueNativeMasterDeathCheckFromCurrentSave();
    nativeChampionshipDialogOpen = false;
    nativeChampionshipEntered = false;
    nativeChampionshipPrizeId = null;
    syncBattleTeamFromNative();
    nativeArchiveCache = null;
    secondaryRoute = null;
    render();
    announce(game ? '已讀取本機存檔。' : '找不到可讀取的存檔。', game ? 'success' : 'warning');
  } else if (action === 'breakthrough') {
    finishAction(attemptBreakthrough(game, button.dataset.id));
  } else if (action === 'heal-person') {
    finishAction(usePill(game, button.dataset.id, 0));
  } else if (action === 'wash-root') {
    const person = getDisciple(game, button.dataset.id);
    if (!person || !canUseNativeWashPill(person) || pillInventoryCount(game, 10) < 1) return;
    if (globalThis.confirm?.(`確定要為${person.name}使用 1 枚洗髓丹嗎？`) === false) return;
    finishAction(usePill(game, person.id, 10));
  } else if (action === 'native-longevity-pill-choice') {
    resolveNativeLongevityPillPrompt(button.dataset.outcome);
  } else if (action === 'native-store-notice-close') {
    nativeStoreNoticeOpen = false;
    render();
  } else if (action === 'use-longevity-pill') {
    const person = getDisciple(game, button.dataset.id);
    if (!isNativeDrugInventoryKnown(game)) return;
    const count = getNativeDrugCount(game, NATIVE_LONGEVITY_PILL_INDEX);
    if (!person?.alive || person.leave) return;
    if (getNativeAutoSelectMode(game) === NATIVE_AUTOSELECT_MODE.immediate) return;
    nativeLongevityPillFlow = {
      kind: count < 1 ? 'no-stock' : 'item-confirm',
      personId: person.id,
      remaining: NATIVE_RELATIONSHIP_CHOICE_COUNTDOWN_SECONDS,
    };
    render();
  } else if (action === 'expel-person') {
    const person = getDisciple(game, button.dataset.id);
    if (!person?.alive || person.leave) return;
    nativeExileConfirmation = { personId: person.id };
    render();
  } else if (action === 'native-exile-cancel') {
    if (!nativeExileConfirmation) return;
    nativeExileConfirmation = null;
    render();
  } else if (action === 'native-exile-confirm') {
    const person = nativeExileConfirmation ? getDisciple(game, nativeExileConfirmation.personId) : null;
    nativeExileConfirmation = null;
    if (!person?.alive || person.leave) {
      render();
      return;
    }
    const result = expelDisciple(game, person.id);
    if (result.ok) battleTeam = battleTeam.filter((id) => id !== person.id);
    finishAction(result);
  } else if (action === 'heal-all') {
    finishAction(healAll(game, getNativeAssignedFightTeam(game)));
  } else if (action === 'battle-heal-person') {
    finishAction(healDisciple(game, button.dataset.id));
  } else if (action === 'auto-team') {
    assignAutoFightTeam(game);
    syncBattleTeamFromNative();
    const saved = await persistGame(game);
    render();
    const assignedCount = getNativeAssignedFightTeam(game).length;
    const message = assignedCount
      ? `依自動編隊條件選出 ${assignedCount} 名弟子。`
      : '目前沒有符合自動編隊條件的弟子。';
    announce(saved ? message : `${message}（本機存檔失敗）`, saved && assignedCount ? 'success' : 'warning');
  } else if (action === 'use-pill') {
    finishAction(usePill(game, button.dataset.id));
  } else if (action === 'craft-pill') {
    finishAction(craftPill(game, button.dataset.pill ?? 1));
  } else if (action === 'craft-gear') {
    finishAction(createEquipment(game, -1, button.dataset.level ?? 0));
  } else if (action === 'repair-gear') {
    finishAction(repairEquipment(game, button.dataset.equipment));
  } else if (action === 'native-market-amount') {
    const amount = Number(button.dataset.amount);
    if ([1, 10, 100, 1000, 0x7fffffff].includes(amount)) {
      nativeMarketAmount = amount;
      render();
    }
  } else if (action === 'native-market-trade') {
    finishAction(tradeNativeMarketResource(
      game,
      button.dataset.group,
      Number(button.dataset.index),
      button.dataset.direction,
      Number(button.dataset.amount),
    ));
  } else if (action === 'sell-equipment') {
    finishAction(sellNativeEquipment(game, button.dataset.equipment));
  } else if (action === 'upgrade-guard') {
    finishAction(upgradeGuardFormation(game));
  } else if (action === 'repair-guard') {
    finishAction(repairGuardFormation(game));
  } else if (action === 'upgrade-merit') {
    finishAction(upgradeBreakthroughMerit(game));
  } else if (action === 'enemy-pick') {
    battleEnemy = button.dataset.enemy;
    render();
  } else if (action === 'exploration-pick') {
    finishAction(setExplorationTarget(game, button.dataset.target));
  } else if (action === 'fight') {
    finishAction(fight(game, battleEnemy, battleTeam));
  } else if (action === 'roster-page') {
    const page = Number(button.dataset.page);
    if (!Number.isInteger(page) || page < 0) return;
    if (button.dataset.roster === 'active') activeRosterPage = page;
    else if (button.dataset.roster === 'departed') departedRosterPage = page;
    render();
  } else if (action === 'equipment-page') {
    const page = Number(button.dataset.page);
    if (!Number.isInteger(page) || page < 0) return;
    equipmentInventoryPage = page;
    render();
  } else if (action.startsWith('save-slot-')) {
    await handleSaveSlotAction(action.slice('save-slot-'.length), button.dataset.slot);
  } else if (action === 'import') {
    document.querySelector('#import-save')?.click();
  } else if (action === 'native-import-preview') {
    nativeImportBusy = true;
    nativeImportConfirmOpen = false;
    nativeImportPreview = null;
    render();
    try {
      const response = await fetch('/api/native-save/summary', { cache: 'no-store' });
      const result = await response.json();
      nativeImportPreview = result;
      if (!response.ok && !result.message) nativeImportPreview.message = '無法讀取原生存檔摘要。';
      render();
      announce(result.available ? '已讀取原生存檔摘要；尚未更動本機進度。' : result.message, result.available ? 'success' : 'warning');
    } catch {
      nativeImportPreview = { available: false, message: '無法連線到本機原生存檔讀取服務。' };
      render();
      announce(nativeImportPreview.message, 'warning');
    } finally {
      nativeImportBusy = false;
      if (activeTab === 'settings') render();
    }
  } else if (action === 'native-import-confirm') {
    const summary = nativeImportPreview?.report;
    if (!nativeImportPreview?.available || !summary || nativeImportBusy
      || summary.nativeLoadRepairPlan?.status === 'unresolved') return;
    nativeImportConfirmOpen = true;
    render();
  } else if (action === 'native-import-cancel') {
    nativeImportConfirmOpen = false;
    render();
  } else if (action === 'native-import-accept') {
    const summary = nativeImportPreview?.report;
    if (!nativeImportPreview?.available || !summary || nativeImportBusy || !nativeImportConfirmOpen) return;
    nativeImportConfirmOpen = false;
    nativeImportBusy = true;
    render();
    try {
      const response = await fetch('/api/native-save/import', { method: 'POST', cache: 'no-store' });
      const payload = await response.json();
      if (!response.ok || !isValidGameSave(payload.game)) throw new Error(payload.message ?? 'Native import response is invalid.');

      let repairResult = { status: 'not-required', game: payload.game, rngStateAfter: null };
      const repairPlan = payload.game.nativeImportMetadata?.nativeLoadRepairPlan;
      if (repairPlan?.status === 'pending') {
        const randomSource = getNativeUnityRandom();
        if (typeof randomSource.clone !== 'function' || typeof randomSource.setState !== 'function') {
          throw new Error('native-load-repair-rng-state-unavailable');
        }
        repairResult = applyNativeLoadRepairs(payload.game, randomSource.clone());
        if (repairResult.status !== 'applied-partial') {
          throw new Error(`native-load-repair-${repairResult.reason ?? repairResult.status}`);
        }
        if (!isValidGameSave(repairResult.game)) {
          throw new Error('native-load-repair-output-invalid');
        }
      } else if (repairPlan?.status === 'unresolved') {
        throw new Error(`native-load-repair-${repairPlan.reason ?? 'source-rows-unresolved'}`);
      }

      payload.game = repairResult.game;
      payload.game.nativeImportMetadata = {
        ...(payload.game.nativeImportMetadata ?? {}),
        archiveStored: Boolean(payload.archive),
      };
      payload.report = { ...payload.report, ...payload.game.nativeImportMetadata };
      const repairedPeople = payload.report.peopleLoadRepairApplied ?? 0;
      const message = `已載入 ${fmt(payload.game.disciples.length)} 位人物${repairedPeople ? `，其中 ${fmt(repairedPeople)} 位依已映射的原生補建切片建立` : ''}、還原 ${fmt(payload.report.historyRecordsImported)} 筆個人記事；宗門記事未從存檔匯入，原生存檔未修改。${repairedPeople ? '補建人物的原生亂數起點、次級欄位與臉部快取重鍵仍未確認。' : ''}`;
      await importGameWithBackup({
        game: payload.game,
        nativeArchive: payload.archive ?? null,
        note: '匯入原生存檔前的進度',
        message,
        onStored() {
          if (repairResult.rngStateAfter) getNativeUnityRandom().setState(repairResult.rngStateAfter);
        },
      });
    } catch (error) {
      nativeImportBusy = false;
      render();
      announce(error.message.startsWith('native-load-repair-')
          ? '原生人物缺號補建所需資料無法確認；目前瀏覽器進度未變更。'
          : '原生存檔匯入失敗；目前瀏覽器進度未變更。', 'warning');
      return;
    } finally {
      nativeImportBusy = false;
      if (activeTab === 'settings') render();
    }
  }
});

document.addEventListener('change', async (event) => {
  if (nativeImportBusy) return;
  if (event.target.id !== 'import-save' || !event.target.files?.[0]) return;
  try {
    const imported = migrateGameSave(JSON.parse(await event.target.files[0].text()));
    if (!imported || !isValidGameSave(imported)) throw new Error('save shape mismatch');
    await importGameWithBackup({ game: imported, note: '匯入檔案前的進度', message: '存檔已匯入並載入。' });
  } catch {
    announce('檔案不是有效的門派存檔。', 'warning');
  } finally {
    event.target.value = '';
  }
});

render();
