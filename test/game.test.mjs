import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import * as nativeGameApi from '../src/game.mjs';
// Private research samples are gitignored and absent from a clean checkout;
// tests that need them skip explicitly instead of failing with ENOENT.
const PRIVATE_LOCALE_URL = new URL('../research/private/samples/resources.assets-40-af.json', import.meta.url);
function readPrivateLocale(t) {
  if (!existsSync(PRIVATE_LOCALE_URL)) {
    t.skip('private research sample not present in this checkout');
    return null;
  }
  return JSON.parse(readFileSync(PRIVATE_LOCALE_URL, 'utf8'));
}

import { generateNativePersonName, NATIVE_PERSON_NAME_LISTS } from '../src/native-person-names.mjs';
import { generateNativeBeanFace, generateNativeEquipmentSoulFace, generateNativePersonAppearance, NATIVE_PERSON_FACE_TABLES } from '../src/native-person-appearance.mjs';
import { generateNativePersonTags, NATIVE_PERSON_TAG_CHANCES, NATIVE_PERSON_TAG_IDS } from '../src/native-person-tags.mjs';
import { refreshNativeLinggenWork } from '../src/game.mjs';
import { queueNativeMasterDeathPrompt } from '../src/game.mjs';
import { acceptNativeChampionshipChallenge as nativeAcceptNativeChampionshipChallenge, createNativeChampionshipCandidate as nativeCreateNativeChampionshipCandidate, getNativeChallengeGateStatus, getNativeChampionshipMasterEligibility, getNativeChampionshipPrizeCandidates, resolveNativeChampionshipDecision, setNativeChampionshipMasterSelection } from '../src/game.mjs';
import { NATIVE_AUTO_SAVE_INTERVALS, NATIVE_AUTOSELECT_MODE } from '../src/data.mjs';
import { NATIVE_FRESH_START_INT_DEFAULTS, NATIVE_FRESH_START_SF_DEFAULTS } from '../src/data.mjs';
import { NATIVE_EQUIPMENT_NAME_SUFFIX_POOL } from '../src/data.mjs';
import { NATIVE_DEFAULT_AUTO_SAVE_INTERVAL_INDEX, getNativeAutoSaveInterval, getNativeAutoSaveIntervalIndex, getNativeAutoSelectMode, setNativeAutoSaveInterval, setNativeAutoSelectMode } from '../src/game.mjs';
import { refreshNativeFreeEquipmentCount } from '../src/game.mjs';
import {
  ENEMIES, EQUIPMENT_CATEGORIES, EQUIPMENT_EFFECTS, EQUIPMENT_TIERS, EXPLORATION_TARGETS, NATIVE_COMBAT_UI_LAYOUT,
  LINGGEN_GRADES,
  NATIVE_EQUIPMENT_EFFECT_BASE, NATIVE_EQUIPMENT_EFFECT_LENGTH, NATIVE_EQUIPMENT_EFFECT_MULTIPLIER, NATIVE_PERSON_EFFECT_LENGTH, NATIVE_ROOT_EFFECT_LENGTH, NATIVE_FIGHT_REWARD_LEDGER_KEYS, NATIVE_SECRET_REALM_REWARD_LEDGER_KEYS, SPECIAL_EXPLORATION_TARGETS,
  NATIVE_GAME_SPEEDS, NATIVE_GAME_TABLES, NATIVE_INITIAL_TRAIT_IDS, NATIVE_RESOURCE_LABELS, NATIVE_REWARD_RESOURCE_LABELS, NATIVE_STATIC_FIELD_CANDIDATES, NATIVE_WORK_RATES, NATIVE_WORK_TARGET_OPTIONS_BY_TYPE, PILL_CATALOG, PROTOTYPE_CONFIG, REALM_STAGES, REALMS, TRAITS, WORK_MANAGER_REQUIREMENTS,
} from '../src/data.mjs';
import {
  LEGACY_SAVE_KEY, NATIVE_AGE_TICKS_PER_YEAR, NATIVE_BOOK_WRITE_XUNS, NATIVE_BOOK_EFFECT_BASE, NATIVE_BOOK_EFFECT_MULTIPLIER, NATIVE_DEFAULT_GAME_SPEED_INDEX, NATIVE_INITIAL_TIME_ASSUMPTION, NATIVE_XUNS_PER_YEAR, NATIVE_EQUIPMENT_SLOT_COUNT, NATIVE_FIGHT_TARGET_COUNT, NATIVE_TYPE0_CHECKPROT_TRIGGER_RATE, NATIVE_ADDAY_GUEST_MIN_AGE, NATIVE_ADDAY_GUEST_SPAWN_CHANCE, NATIVE_ADDAY_GUEST_EVENT, NATIVE_ADDAY_GUEST_FOLLOWUP_EVENT, NATIVE_ADDAY_GUEST_RESOLUTION_EVENTS, NATIVE_TAG12_SURVIVAL_EVENT, NATIVE_WORK_COUNT_KEYS, OLDER_SAVE_KEY, PREVIOUS_SAVE_KEY, SAVE_KEY, SAVE_VERSION, VERSION_2_SAVE_KEY, VERSION_3_SAVE_KEY, VERSION_4_SAVE_KEY, VERSION_5_SAVE_KEY, VERSION_9_SAVE_KEY, VERSION_10_SAVE_KEY, VERSION_11_SAVE_KEY, VERSION_12_SAVE_KEY, VERSION_13_SAVE_KEY, VERSION_14_SAVE_KEY, VERSION_15_SAVE_KEY, VERSION_16_SAVE_KEY, VERSION_17_SAVE_KEY, VERSION_18_SAVE_KEY, VERSION_19_SAVE_KEY, VERSION_20_SAVE_KEY, VERSION_21_SAVE_KEY, VERSION_22_SAVE_KEY, VERSION_23_SAVE_KEY, VERSION_24_SAVE_KEY, VERSION_25_SAVE_KEY,
  applyNativeLoadRepairs,
  advanceNativeRelationshipProposalEvent78, advanceNativeType0CheckprotEvent as nativeAdvanceType0CheckprotEvent, advanceSeason as nativeAdvanceSeason, createNativeAddayGuest as nativeCreateNativeAddayGuest, addNativeW2DeputySlot, addNativeW2TargetSlot, addNativeWorkTargetSlot, adjustNativeW2WorkCount, adjustWorkforceCount, assignAutoFightTeam, assignJob, assignPeakMaster, assignWorkManager, assignTechnique, attemptBreakthrough, currentSeasonLabel, getGameSpeed, getGameSpeedIndex, setGameSpeed, setNativeFightTarget, setNativeW2SlotRole, setExplorationNativeW2RosterSlot, getNativeW2RosterSlotsForTarget, expelDisciple as nativeExpelDisciple, getEquipmentOwner, getGears, getNativeFightPreview, getNativeFightPreviewTeam, getNativeCombatSettlementThreshold, getNativeTargetSlotExpansionCost, getNativeW2LedgerDeltas, getNativeW2TargetSlotExpansion, getNativeW2WorkCapacity, getNativeW2WorkCount, getNativeWorkCountCapacity, getNativeW2SlotRoleAssignments, getNativeWorkMaterialUnlock, getNativeWorkTargetSelection, getNativeWorkTargetSlotExpansion, getNativeWorkTargetSlotKey, getNativeWorkLedgerDeltas, getNativeWorkshopLedgerDeltas, getNativeWorkRosterSlotCount, getWorkforceCount,
  breakthroughRate, calculateNativeBreakthroughDeathRate, calculateNativeExplorationEfficiency, calculateNativeWorkAggregateRate, calculateNativeWorkEfficiency, calculateNativeWorkTeamRate, nativeBreakthroughDeathGate, nativeBreakthroughDeathPreview,
  calculateNativeExperienceSpeed, calculateNativeMaxAttack, canBreakthrough, canCraftEquipment, canCraftPill, createEquipment as nativeCreateEquipment, createGame, createTechnique,
  applyNativeType0CheckprotBreachLoss, canRepairEquipment, clearNativeFriends, clearNativeRefriends, craftPill, equipItem, fight, getAutoFightTeam, getNativeAssignedFightTeam, getEquipmentAttackBonus, getEquipmentEffectSummary, getEquipmentRecipe, getNativeEquipmentSalePreview, getNativeEquipmentSaleValue, sellNativeEquipment, getFightTeamStats, syncNativeFightAttackLedger, getGuardFormation, getGuardFormationRepairPreview, getGuardFormationUpgradePreview, getPillRecipe, getProductionTargetRequirement, getProductionTargetUnlock, getRepairRecipe, getTreatmentPreview, getWorkManager, getPeakMaster, isFightTeamEligible, isNativeFightTeamSelectable, setNativeFightTeamMember, isNativeCheckliveEligible, isValidGameSave, loadSavedGame, passLegacy, processNativePar0RelationshipsForDisciple, repairEquipment, repairGuardFormation, setProductionTarget, setExplorationLeader, setExplorationDeputy, setExplorationTarget, getExplorationEligibleDisciples, getExplorationRosterOptions, getExplorationStatus, unequipItem, upgradeGuardFormation,
  getProductionXunCosts, allocateNativePersonId, setBookWriter, setNativeWorkTargetSelection, setNativeW2TargetSelection, getNativeWorkBuildingUnlock, unlockNativeWorkBuilding, unlockNativeWorkMaterial, getNativeBookWritingCapacity, isNativeBookWriterEligible, NATIVE_BOOK_WRITING_LIMITS,
  healAll, maxAttackForDisciple, migrateGameSave, nativeDailyRecoveryAmount, nativeMaximumAgeForDisciple, pillInventoryCount, resolveNativeGuestRelationshipProposal, resolveNativeRelationshipProposal, saveGame,
  applyNativeBookEffectRefresh, applyNativeCdayRefresh, applyNativeLegacyEffects, calculateNativeBookEffectRefresh, calculateNativeLegacyEffects, generateNativeBookRecord, generateNativeEquipmentConditionC1, generateNativeLegacyRecord, generateNativeLinggenFlags, generateNativeLinggenId, getNativeEquipmentEffectTotals, getNativeEquipmentLinggenFactor, nativePersonMatchesCondition, refreshNativePersonEffectVectors, upgradeBreakthroughMerit, usePill,
} from '../src/game.mjs';
import { allocateNativeJobCodeForAction, decodeNativeJobPath, decodeNativeWorkRoleCode, encodeNativeWorkRoleCode, getNativeJobRole, nativeJobCodeForAction, NATIVE_PEAK_MASTER_CODES } from '../src/native-roles.mjs';
import { NATIVE_W2_TARGET_SLOTS } from '../src/data.mjs';
import { createNativeUnityRandom } from '../src/native-unity-rng.mjs';
import { decodeNativeSaveDirectory, encodeNativeSaveDirectory } from '../scripts/native_save_format.mjs';
import { withExplicitTestIntegerRange } from './helpers/native-rng-fixtures.mjs';

function game() {
  return createGame('測試宗門');
}

function advanceSeason(state, rng) {
  return nativeAdvanceSeason(state, rng === undefined ? undefined : withExplicitTestIntegerRange(rng));
}

function advanceNativeType0CheckprotEvent(state, rng) {
  return nativeAdvanceType0CheckprotEvent(
    state, rng === undefined ? undefined : withExplicitTestIntegerRange(rng),
  );
}

function expelDisciple(state, personId, rng) {
  return nativeExpelDisciple(
    state, personId, rng === undefined ? undefined : withExplicitTestIntegerRange(rng),
  );
}

function createNativeAddayGuest(state, source, rng, reservedPeople) {
  return nativeCreateNativeAddayGuest(
    state, source, rng === undefined ? undefined : withExplicitTestIntegerRange(rng), reservedPeople,
  );
}

function createNativeChampionshipCandidate(state, prizeId, rng) {
  return nativeCreateNativeChampionshipCandidate(
    state, prizeId, rng === undefined ? undefined : withExplicitTestIntegerRange(rng),
  );
}

function acceptNativeChampionshipChallenge(state, prizeId, rng) {
  return nativeAcceptNativeChampionshipChallenge(
    state, prizeId, rng === undefined ? undefined : withExplicitTestIntegerRange(rng),
  );
}

function createEquipment(state, category, level, rng) {
  return nativeCreateEquipment(
    state, category, level, rng === undefined ? undefined : withExplicitTestIntegerRange(rng),
  );
}

const testIntegerRangeArgumentIndex = new Map([
  ['acceptNativeChampionshipChallenge', 2],
  ['advanceNativeAddaySpouseRelationshipEvents', 2],
  ['advanceNativeAutoLegacyCreation', 2],
  ['advanceNativeBreakthroughChanceHistory', 2],
  ['advanceNativeEquipmentSoulProgression', 2],
  ['advanceNativeGuestEvent55Expiry', 2],
  ['advanceNativeGuestEvent56Expiry', 2],
  ['advanceNativeGuestEvent58Expiry', 2],
  ['advanceNativeGuestEvent61Expiry', 3],
  ['advanceNativeGuestEvent62Expiry', 3],
  ['advanceNativeGuestEvent66Expiry', 3],
  ['advanceNativeGuestEvent59', 2],
  ['advanceNativeRareAwakening', 2],
  ['advanceNativeType0CheckprotEvent', 1],
  ['advanceSeason', 1],
  ['createEquipment', 3],
  ['createNativeAddayGuest', 2],
  ['createNativeChampionshipCandidate', 2],
  ['expelDisciple', 2],
]);

const gameApi = new Proxy(nativeGameApi, {
  get(target, property, receiver) {
    const value = Reflect.get(target, property, receiver);
    const rngIndex = testIntegerRangeArgumentIndex.get(property);
    if (typeof value !== 'function' || rngIndex === undefined) return value;
    return (...args) => {
      if (args[rngIndex] !== undefined) args[rngIndex] = withExplicitTestIntegerRange(args[rngIndex]);
      return Reflect.apply(value, target, args);
    };
  },
});

function markKnownNoPartner(person) {
  Object.assign(person, {
    nativeRelationshipsKnown: true,
    nativePartnerKnown: true,
    nativePartner0Known: true,
    nativePar0Known: true,
    nativeEnemy0Known: true,
    sexCode: person.sexCode === 3 || person.sexCode === 4
      ? person.sexCode : person.color === 'rose' ? 3 : 4,
    partnerId: null,
    partner0: -1,
    fatherId: -1,
    motherId: -1,
    masterId: -1,
    enemy0: -1,
    fami: 2,
    friends: [],
    refriends: [],
    enemies: [],
    childrenIds: [],
    apprenticeIds: [],
    nativeEnemyListKnown: true,
  });
  return person;
}

function markCompleteNativeRelationships(person) {
  markKnownNoPartner(person);
  Object.assign(person, {
    nativePartner0Known: true,
    nativePar0Known: true,
    nativeEnemy0Known: true,
    nativeMasterKnown: true,
    nativeFatherKnown: true,
    nativeMotherKnown: true,
    nativeChildrenKnown: true,
    nativeApprenticesKnown: true,
    nativeFriendsKnown: true,
  });
  return person;
}

function markPartnerUnresolved(person) {
  person.nativePartnerKnown = false;
  person.partnerId = null;
  return person;
}

function guestEvent56Fixture(fami = 3) {
  const state = game();
  const [actor, target, rescuer] = state.disciples;
  for (const person of [actor, target, rescuer]) {
    Object.assign(person, {
      alive: true,
      fly: false,
      isPet: false,
      leave: false,
      onevent: false,
      guest: false,
      nativeLevelL: 1,
      tags: [],
      friends: [],
      refriends: [],
      enemies: [],
      nativeRelationshipsKnown: true,
      nativePar0Known: true,
      nativeEnemy0Known: true,
      nativeEnemyListKnown: true,
      nativeHistoryEvents: [],
      attack: 40,
      maxAttack: 40,
      injury: 0,
    });
  }
  Object.assign(actor, {
    guest: true,
    fami,
    nativeFlags: [],
    eventNum: 56,
    eventTime: 0,
    enemies: [target.id],
  });
  target.fami = 2;
  rescuer.fami = 5;
  state.nativeHistoryEvents = [];
  state.nativeFloats = { money: 100 };
  state.resources.stones = 100;
  return { state, actor, target, rescuer };
}

test('fresh games apply only the selected native initial-trait IDs to the starting leader', () => {
  assert.deepEqual(NATIVE_INITIAL_TRAIT_IDS, [0, 1, 2, 3, 4, 5, 6, 7, 8, 19]);
  assert.deepEqual(gameApi.calculateNativeInitialTraitGongdeAdjustment([19, 4, 4, 21]), -33);
  assert.equal(gameApi.calculateNativeInitialTraitGongdeAdjustment([]), 0);
  assert.equal(gameApi.calculateNativeInitialTraitGongdeAdjustment(null), 0);
  assert.deepEqual(createGame('一般新局').disciples[0].tags, [17], 'existing callers keep the prototype fixture defaults');
  const selected = createGame('特質新局', { initialTraits: [8, 4, 19, 4, 21, -1] });
  assert.deepEqual(selected.disciples[0].tags, [8, 4, 19], 'native option IDs keep input order and duplicate or unsupported IDs are dropped');
  assert.equal(selected.disciples.length, 1, 'a clean native startup starts with only the sect master, without prototype sample disciples');
  assert.equal(selected.disciples[0].id, 0, 'root.startgame inserts the sect master under native dictionary key 0');
  assert.equal(selected.sectMasterId, 0, 'the native sect-master reference preserves native person ID 0');
  assert.equal(selected.disciples[0].nativeDojob1, true,
    'root.startgame sets the fresh sect-master dojob1 flag before inserting the founder');
  assert.equal(selected.disciples[0].nativeEffectsKnown, true,
    'fresh root.startgame founder effect vectors are known zero-initialized constructor arrays');
  assert.deepEqual(selected.disciples[0].nativeFlags, [],
    'person..ctor initializes an empty flags list before any route-specific flag additions');
  assert.deepEqual(selected.disciples[0].nativeWork, Array(8).fill(0),
    'person..ctor allocates an eight-entry zero-filled _work vector');
  assert.equal(selected.disciples[0].nativeWorkProjectionStatus, 'constructor-default',
    'raw constructor zeros are not mistaken for cday-derived efficiency values');
  assert.deepEqual(selected.disciples[0].nativeLinggenWork, Array(8).fill(0),
    'person..ctor allocates an eight-entry zero-filled _lg_work vector');
  assert.equal(selected.disciples[0].nativePartnerKnown, true,
    'the fresh person constructor proves the native person.partner field default');
  assert.equal(selected.disciples[0].partnerId, -1,
    'the constructor pair store covers person.partner and leaves its native no-partner sentinel');
  assert.deepEqual([
    selected.disciples[0].masterId,
    selected.disciples[0].fatherId,
    selected.disciples[0].motherId,
  ], [-1, -1, -1], 'the same constructor pair store initializes master/father/mother to -1');
  assert.deepEqual([
    selected.disciples[0].nativeMasterKnown,
    selected.disciples[0].nativeFatherKnown,
    selected.disciples[0].nativeMotherKnown,
  ], [true, true, true], 'constructor-proven relationship IDs keep independent knownness');
  assert.equal(selected.nativeRootEffectKnown, true,
    'only root.startgame proves the fresh zero-filled root effect vector');
  assert.equal(isValidGameSave(selected), true,
    'fresh constructor-default work arrays satisfy the local save shape');
  assert.equal(calculateNativeExperienceSpeed(selected, selected.disciples[0]),
    Math.fround(Math.fround(Math.fround(NATIVE_GAME_TABLES.lg_exp[6] / 100) * 120) / 100),
    'the constructor partner sentinel fails checklive, so the exact fresh founder rate has no living-partner bonus');
  assert.equal(game().nativeRootEffectKnown, false,
    'the seeded prototype zero array is not native root-effect evidence');
  assert.equal(game().disciples[0].nativeEffectsKnown, false,
    'sample fixture founders retain estimated effect provenance');
  assert.equal(Object.hasOwn(game().disciples[0], 'nativeDojob1'), false,
    'the non-native sample roster keeps the unobserved native dojob1 value unknown');
  const freshExploration = calculateNativeExplorationEfficiency(selected, selected.disciples[0]);
  assert.equal(freshExploration.efficiency, 100);
  assert.equal(freshExploration.estimated, false,
    'the fresh founder exploration rate is exact within the mapped per-person cday formula');
  assert.deepEqual([3, 4, 5, 6].map((workType) => {
    const { efficiency, estimated } = calculateNativeWorkEfficiency(selected, selected.disciples[0], workType);
    assert.equal(estimated, false, `fresh founder work type ${workType} uses known constructor inputs`);
    return efficiency;
  }), [100, 100, 200, 100], 'fresh founder cday work rates include the selected native trait 8 bonus');
  const prototypeFixture = createGame('展示範例');
  assert.equal(prototypeFixture.disciples.length, 4, 'the non-native prototype fixture keeps its sample roster');
  assert.equal(prototypeFixture.equipment.length, 2, 'the non-native prototype fixture keeps its demo equipment');
  assert.equal(prototypeFixture.techniques.length, 2, 'the non-native prototype fixture keeps its demo books');
  const freshSfSelectorDefaults = nativeFreshStartWorkDefaults.fresh_root_sf_selector_defaults;
  assert.equal(freshSfSelectorDefaults.map, 'root.sf');
  assert.equal(freshSfSelectorDefaults.map_field_offset, '0xB0');
  assert.equal(freshSfSelectorDefaults.values.autoselect.value, nativeAutoSelectEvidence.mode_mapping.fresh_game_default);
  assert.equal(freshSfSelectorDefaults.values.gamespeed.value, nativeTimeLoopEvidence.native_selection.fresh_game_default_index);
  assert.equal(freshSfSelectorDefaults.values.savetime.value, nativeAutoSaveEvidence.selector.fresh_game_default_index);
  assert.deepEqual(selected.nativeSaveMaps.sf, NATIVE_FRESH_START_SF_DEFAULTS,
    'native fresh start stores the verified root.sf base and selector defaults');
  assert.deepEqual(selected.nativeSaveMaps.ints, NATIVE_FRESH_START_INT_DEFAULTS,
    'native fresh start stores only the verified direct root.ints defaults');
  assert.equal(gameApi.getNativeAutoSelectMode(selected), NATIVE_AUTOSELECT_MODE.immediate,
    'fresh native auto-select uses the root.startgame setting default');
  assert.equal(gameApi.getGameSpeedIndex(selected), 1,
    'fresh native game speed uses the root.startgame setting default');
  assert.equal(gameApi.getNativeAutoSaveIntervalIndex(selected), 1,
    'fresh native save interval uses the root.startgame setting default');
  assert.deepEqual(selected.nativeSaveMaps.floats, {},
    'fresh native startup creates a known-empty mydicfloat');
  assert.deepEqual({
    stones: selected.resources.stones,
    herbs: selected.resources.herbs,
    ore: selected.resources.ore,
    protectedPeople: selected.resources.protectedPeople,
  }, { stones: 0, herbs: 0, ore: 0, protectedPeople: 0 },
  'fresh native resource projections use zero for absent money, grass0, rock0, and people keys');
  assert.deepEqual({
    stones: game().resources.stones,
    herbs: game().resources.herbs,
    ore: game().resources.ore,
    protectedPeople: game().resources.protectedPeople,
  }, { stones: 160, herbs: 28, ore: 18, protectedPeople: 60 },
  'local fixture resource balances keep their existing demo defaults');
  assert.deepEqual(selected.nativeFloats, {},
    'a native fresh start keeps the constructor-created empty root.floats ledger known');
  assert.deepEqual(selected.equipment, [], 'the native fresh start has no seeded owned equipment');
  assert.deepEqual(selected.techniques, [], 'the native fresh start has no generated books');
  assert.equal(selected.nativeBookCollectionKnown, true,
    'the native fresh start knows its generated-book collection is empty');
  assert.equal(selected.nextEquipmentId, 1);
  assert.equal(selected.nextTechniqueId, 1);
  assert.equal(selected.resources.nativeDrugInventoryKnown, true,
    'fresh root.drugs is a constructor-created zero-filled Int32[2]');
  assert.equal(Object.hasOwn(selected.nativeSaveMaps.ints, 'peoples'), false,
    'native fresh start leaves ints.peoples absent until the first ctoday update');
  assert.equal(selected.disciples[0].linggenId, 6, 'native fresh start applies root.startgame founder linggen');
  assert.equal(selected.disciples[0].linggen, LINGGEN_GRADES[6]);
  assert.deepEqual(selected.disciples[0].nativeLinggenFlags, Array(8).fill(false),
    'the constructor-created native lgs array starts with eight false Boolean values');
  const founderWriter = setBookWriter(selected, selected.disciples[0].id);
  assert.equal(founderWriter.ok, true, 'the fresh founder can be selected as a sect-wide book writer');
  const founderBookDraws = [0.99, 0.999, 0.75];
  const founderBook = generateNativeBookRecord(selected.disciples[0], () => founderBookDraws.shift());
  assert.equal(founderBook.status, 'generated-partial',
    'the fresh founder now has complete native linggen inputs for the recovered book generator');
  assert.equal(founderBook.record.selectedEffectIndex, 0);
  assert.equal(selected.disciples[0].nativeJob, 1, 'native fresh start retains the verified sect-master role');
  assert.equal(selected.disciples[0].exp, 0, 'native fresh start retains the zero-initialized person._exp field');
  assert.equal(selected.disciples[0].eventNum, -1, 'native fresh start retains the constructor eventnum sentinel');
  assert.deepEqual({
    nativeOnChange: selected.disciples[0].nativeOnChange,
    nativeType1: selected.disciples[0].nativeType1,
    nativeOnStar: selected.disciples[0].nativeOnStar,
    nativePetId: selected.disciples[0].nativePetId,
    nativeBorn: selected.disciples[0].nativeBorn,
    nativeLvupTime: selected.disciples[0].nativeLvupTime,
    nativeExpSpeed: selected.disciples[0].nativeExpSpeed,
  }, { nativeOnChange: true, nativeType1: 0, nativeOnStar: false, nativePetId: -1, nativeBorn: true, nativeLvupTime: 0, nativeExpSpeed: 0 },
  'native fresh start projects the hash-pinned person constructor fields');
  assert.deepEqual({
    realm: selected.disciples[0].realm,
    layer: selected.disciples[0].layer,
    nativeLevelL: selected.disciples[0].nativeLevelL,
    nativeLevelS: selected.disciples[0].nativeLevelS,
    age: selected.disciples[0].age,
    fami: selected.disciples[0].fami,
  }, { realm: 1, layer: 0, nativeLevelL: 1, nativeLevelS: 0, age: 15, fami: 0 },
  'native fresh start projects the verified founder setter values into the person model');
  assert.equal(gameApi.calculateNativeInitialGongdeTotal([]), 3, 'the founder linggen table contributes zero');
  assert.equal(gameApi.calculateNativeInitialGongdeTotal([8, 4, 19]), -40, 'full total includes base, founder linggen, and selected traits');
  selected.sectMasterId = selected.disciples[0].id;
  assert.equal(gameApi.getNativeGongdeTotal(selected), -40, 'full native total uses the verified founder linggen index');
  assert.equal(selected.disciples.some((person) => ['沈令儀', '陸知遠', '白聽瀾'].includes(person.name)), false,
    'prototype-only sample disciples are absent from a native fresh start');
  assert.equal(isValidGameSave(selected), true, 'the native constructor eventnum sentinel remains a valid save value');
  const reloadedFreshStart = migrateGameSave(JSON.parse(JSON.stringify(selected)));
  assert.equal(reloadedFreshStart.disciples[0].exp, 0, 'fresh founder experience survives save reload');
  assert.equal(reloadedFreshStart.disciples[0].partnerId, -1, 'fresh founder native partner sentinel survives save reload');
  assert.deepEqual([
    reloadedFreshStart.disciples[0].masterId,
    reloadedFreshStart.disciples[0].fatherId,
    reloadedFreshStart.disciples[0].motherId,
  ], [-1, -1, -1], 'fresh constructor relationship sentinels survive save reload');
  assert.equal(reloadedFreshStart.disciples[0].nativePartnerKnown, true, 'fresh founder partner provenance survives save reload');
  assert.equal(reloadedFreshStart.disciples[0].eventNum, -1, 'fresh founder eventnum sentinel survives save reload');
  const invalidEventNum = JSON.parse(JSON.stringify(selected));
  invalidEventNum.disciples[0].eventNum = -2;
  assert.equal(isValidGameSave(invalidEventNum), false, 'save validation rejects values below the native -1 sentinel');
  assert.deepEqual(createGame('空特質新局', { initialTraits: [] }).disciples[0].tags, []);
  assert.equal(createGame('一般新局').disciples[0].linggenId, undefined, 'prototype fixture callers keep their previous unknown native linggen');
  assert.equal(createGame('一般新局').disciples[0].nativeLinggenFlags, undefined,
    'the prototype fixture roster does not fabricate native constructor arrays');
  assert.equal(createGame('一般新局').disciples[0].nativeExpSpeed, undefined,
    'the prototype fixture roster does not fabricate a native constructor cache');
});

test('fresh startup queues the supplied founder face for native persistence', () => {
  const founderAppearance = generateNativePersonAppearance(3, 0, (min) => min);
  const selected = createGame('自訂創派新局', {
    initialTraits: [],
    founderSexCode: 3,
    founderAppearance,
  });

  assert.deepEqual(selected.disciples[0].nativeAppearance, founderAppearance);
  assert.equal(selected.disciples[0].nativeFaceSaveQueued, true,
    'root.disstartgame sends the selected founder appearance through savenewface');
});

test('fresh native founder attack remains zero until its first completed cday', () => {
  const state = createGame('新建門派', { initialTraits: [] });
  const founder = state.disciples[0];

  assert.equal(founder.attack, 0, 'person..ctor leaves fresh _atk zero before the first cday');
  assert.equal(founder.maxAttack, 0, 'person..ctor leaves fresh atkmax zero before the first cday');
  assert.equal(founder.nativeCombatStatsInitialized, false);
  assert.equal(maxAttackForDisciple(founder, state.rootEffect), 0,
    'the overview phase must not invent a combat cap before native cday runs');
  assert.equal(isValidGameSave(state), true, 'the exact pre-cday state remains persistable');

  const reloaded = migrateGameSave(JSON.parse(JSON.stringify(state)));
  const reloadedFounder = reloaded.disciples[0];
  assert.equal(reloadedFounder.nativeCombatStatsInitialized, false,
    'save reload preserves the pre-cday phase marker');
  assert.equal(reloadedFounder.attack, 0);
  assert.equal(reloadedFounder.maxAttack, 0);

  const result = advanceSeason(reloaded, () => 0.99);
  const cday = result.nativeCdayPathResults.find((path) => path.personId === reloadedFounder.id);
  assert.equal(cday?.status, 'continue-cday', 'the first xun reaches the ordinary native cday path');
  assert.equal(reloadedFounder.nativeCombatStatsInitialized, true);
  assert.equal(reloadedFounder.maxAttack, 20, 'the mapped first cday computes the native founder cap');
  assert.equal(reloadedFounder.attack, 20,
    'born=true copies the newly computed cap into _atk during native cday');
  assert.equal(reloadedFounder.injury, 0);
  assert.equal(isValidGameSave(reloaded), true, 'the post-cday combat state remains persistable');
});

test('native gongde total uses the exact root base, linggen table, and selected trait terms', () => {
  assert.equal(gameApi.calculateNativeGongdeTotal({ baseGongde: 100, linggenId: 0, traitIds: [1, 4, 4, 21] }), 48);
  assert.equal(gameApi.calculateNativeGongdeTotal({ baseGongde: 100, linggenId: 7, traitIds: [19] }), 97);
  assert.equal(gameApi.calculateNativeGongdeTotal({ baseGongde: 0, linggenId: 6, traitIds: [] }), 0);
  assert.equal(gameApi.calculateNativeGongdeTotal({ baseGongde: 0, linggenId: 8, traitIds: [] }), null);
  assert.equal(gameApi.calculateNativeGongdeTotal({ baseGongde: Number.MAX_SAFE_INTEGER + 1, linggenId: 0, traitIds: [] }), null);

  const imported = createGame('原生存檔');
  imported.sectMasterId = imported.disciples[0].id;
  imported.disciples[0].linggenId = 0;
  imported.disciples[0].tags = [1, 4];
  imported.nativeSaveMaps = { sf: { gongde: 100 } };
  assert.equal(gameApi.getNativeGongdeTotal(imported), 48);
  imported.nativeSaveMaps.sf = {};
  assert.equal(gameApi.getNativeGongdeTotal(imported), -52, 'missing mydicint key resolves to native zero');
  delete imported.nativeSaveMaps;
  assert.equal(gameApi.getNativeGongdeTotal(imported), null, 'prototype-only saves do not invent native root inputs');
});

function prepareEvent34KnownScenario() {
  const state = game();
  const source = state.disciples[2];
  const candidate = state.disciples[0];
  for (const person of state.disciples) {
    Object.assign(person, {
      nativeRelationshipsKnown: true,
      nativePartnerKnown: true,
      partnerId: null,
      sexCode: person.id === source.id ? 3 : 4,
      nativeLevelL: 1,
      nativeJob: 0,
      partner0: -1,
      fatherId: -1,
      motherId: -1,
      enemy0: -1,
      fami: 2,
      friends: [],
      refriends: [],
      enemies: [],
      childrenIds: [],
      nativeEnemyListKnown: true,
    });
    markCompleteNativeRelationships(person);
  }
  Object.assign(source, {
    guest: true,
    age: 17,
    nativeLevelL: 2,
    tags: [1],
    fami: 1,
    eventNum: 34,
    eventTime: 1,
    refriends: [candidate.id],
  });
  Object.assign(candidate, {
    age: 17,
    sexCode: 4,
    fami: 2,
    friends: [source.id],
  });
  return { state, source, candidate };
}

function prepareIsolatedEvent34ExpiryScenario(route) {
  const state = createGame('事件34抽樣測試', { initialTraits: [] });
  const candidate = state.disciples[0];
  Object.assign(candidate, {
    id: 0,
    age: 17,
    sexCode: 4,
    partnerId: null,
    nativePartnerKnown: true,
    nativeRelationshipsKnown: true,
    nativeLevelL: 1,
    nativeJob: 0,
    job: 'idle',
    fami: 2,
    tags: [],
    friends: [],
    refriends: [],
    enemies: [],
    childrenIds: [],
    apprenticeIds: [],
    nativeEnemyListKnown: true,
    alive: true,
    guest: false,
    leave: false,
    onevent: false,
    isPet: false,
    fly: false,
  });
  const source = structuredClone(candidate);
  Object.assign(source, {
    id: 1,
    name: '到期訪客',
    sexCode: 3,
    guest: true,
    nativeLevelL: 2,
    nativeJob: 0,
    fami: 1,
    tags: [1],
    friends: [],
    refriends: route === 'refriends' ? [candidate.id] : [],
    enemies: [],
    childrenIds: [],
    apprenticeIds: [],
    eventNum: 34,
    eventTime: 1,
    partnerId: null,
    nativePartnerKnown: true,
    nativeRelationshipsKnown: true,
    alive: true,
    leave: false,
    onevent: false,
  });
  candidate.friends = route === 'refriends' ? [source.id] : [];
  state.disciples = [source, candidate];
  state.nextDiscipleId = 2;
  return { state, source, candidate };
}

function addNativeSoulTestGear(state, person, { level = 6, soul = 0, soulb = false, effects = null, nativeId } = {}) {
  const item = {
    id: state.nextEquipmentId++,
    ...(Number.isInteger(nativeId) ? { nativeId } : {}),
    name: '測試魂器',
    kind: EQUIPMENT_CATEGORIES[4].name,
    subtype: EQUIPMENT_CATEGORIES[4].subtypes[0],
    categoryId: 4,
    subtypeId: 0,
    nativeType1: 0,
    attack: 0,
    hp: 0,
    effects: effects ?? Array(NATIVE_EQUIPMENT_EFFECT_LENGTH).fill(0),
    effectKeys: [],
    level,
    forgeLevel: level,
    tier: EQUIPMENT_TIERS[level],
    nativeConditionC1: Array(8).fill(1),
    nativeConditions: {
      c0: Array(2).fill(1),
      c1: Array(8).fill(1),
      c2: Array(8).fill(1),
      c3: Array(9).fill(1),
      c4: Array(6).fill(1),
    },
    nativeOwner: person.id,
    mar: false,
    soul,
    soulb,
  };
  state.equipment.push(item);
  person.equipmentIds[4] = item.id;
  person.nativeLinggenFlags = Array(8).fill(false);
  return item;
}

function setXunCount(state, count) {
  state.seasonCount = count;
  const xunOfYear = count % NATIVE_XUNS_PER_YEAR;
  state.year = Math.floor(count / NATIVE_XUNS_PER_YEAR) + 1;
  state.month = Math.floor(xunOfYear / 3) + 1;
  state.xun = (xunOfYear % 3) + 1;
  state.season = Math.floor((state.month - 1) / 3);
}

const nativeDataEvidence = JSON.parse(readFileSync(new URL('../research/evidence/recovered-static-game-data.json', import.meta.url), 'utf8'));
const nativeStaticCandidateEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-static-data-candidates.json', import.meta.url), 'utf8'));
const nativeUnmappedStaticTableEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-unmapped-static-table-analysis.json', import.meta.url), 'utf8'));
const nativeDnsStaticFieldScan = JSON.parse(readFileSync(new URL('../research/evidence/native-dns-static-typeinfo-scan.json', import.meta.url), 'utf8'));
const nativeFreshStartEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-fresh-start-work-defaults-analysis.json', import.meta.url), 'utf8'));
const nativeChampiontimeEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-championtime-controls-analysis.json', import.meta.url), 'utf8'));
const nativeCombatTreatmentEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-combat-treatment-analysis.json', import.meta.url), 'utf8'));
const nativeCombatGofightEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-combat-gofight-analysis.json', import.meta.url), 'utf8'));
const nativeCombatFightbarLayoutEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-combat-fightbar-layout.json', import.meta.url), 'utf8'));
const nativeCombatFightbarRenderingEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-combat-fightbar-rendering-analysis.json', import.meta.url), 'utf8'));
const nativeCombatSettlementEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-combat-settlement-analysis.json', import.meta.url), 'utf8'));
const nativePersonDeathEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-person-death-analysis.json', import.meta.url), 'utf8'));
const nativeCombatEligibilityEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-combat-eligibility-analysis.json', import.meta.url), 'utf8'));
const nativeCombatTeamSelectionEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-combat-team-selection-analysis.json', import.meta.url), 'utf8'));
const nativeWorkTargetHandlerAnalysis = JSON.parse(readFileSync(new URL('../research/evidence/native-work-target-handler-analysis.json', import.meta.url), 'utf8'));
const nativeMainPeakUpgradeAnalysis = JSON.parse(readFileSync(new URL('../research/evidence/native-main-peak-upgrade-analysis.json', import.meta.url), 'utf8'));
const nativeOverviewLedgersAnalysis = JSON.parse(readFileSync(new URL('../research/evidence/native-overview-ledgers-analysis.json', import.meta.url), 'utf8'));
const nativeWorkMaterialUnlockAnalysis = JSON.parse(readFileSync(new URL('../research/evidence/native-work-material-unlock-analysis.json', import.meta.url), 'utf8'));
const nativeWorkunlockConsumerAnalysis = JSON.parse(readFileSync(new URL('../research/evidence/native-workunlock-consumer-analysis.json', import.meta.url), 'utf8'));
const nativeWorkTargetCatalogAnalysis = JSON.parse(readFileSync(new URL('../research/evidence/native-work-target-catalog-analysis.json', import.meta.url), 'utf8'));
const nativeCombatPreviewEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-combat-preview-analysis.json', import.meta.url), 'utf8'));
const nativeRewardResourceEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-reward-resource-ids-analysis.json', import.meta.url), 'utf8'));
const nativePersonEffectEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-person-effect-vectors-analysis.json', import.meta.url), 'utf8'));
const nativeBookWritingEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-book-writing-analysis.json', import.meta.url), 'utf8'));
const nativeBookGenerationEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-book-generation-analysis.json', import.meta.url), 'utf8'));
const nativeLegacyCreationEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-legacy-creation-analysis.json', import.meta.url), 'utf8'));
const nativeRareAwakeningEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-rare-awakening-analysis.json', import.meta.url), 'utf8'));
const nativeWorkConstantsEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-work-global-constants-analysis.json', import.meta.url), 'utf8'));
const nativeWorkResourceEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-work-resource-keys.json', import.meta.url), 'utf8'));
const nativeWorkSpeedEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-work-speed-generation.json', import.meta.url), 'utf8'));
const nativeWorkCountControlAnalysis = JSON.parse(readFileSync(new URL('../research/evidence/native-work-count-controls-analysis.json', import.meta.url), 'utf8'));
const nativeWorkCountControlCodeEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-work-count-controls-code-evidence.json', import.meta.url), 'utf8'));
const nativeTimeLoopEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-time-loop-analysis.json', import.meta.url), 'utf8'));
const nativeSecretRealmWorkflowEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-secret-realm-workflow-analysis.json', import.meta.url), 'utf8'));
const nativeAutoSaveEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-autosave-interval-analysis.json', import.meta.url), 'utf8'));
const nativeAutoSelectEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-autoselect-analysis.json', import.meta.url), 'utf8'));
const nativeCalendarEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-calendar-analysis.json', import.meta.url), 'utf8'));
const nativeInitialTimeEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-time-initial-state-analysis.json', import.meta.url), 'utf8'));
const nativeFreshStartWorkDefaults = JSON.parse(readFileSync(new URL('../research/evidence/native-fresh-start-work-defaults-analysis.json', import.meta.url), 'utf8'));
const nativeWorkRolePathEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-work-role-paths.json', import.meta.url), 'utf8'));
const nativeW2TeamSlotMappingEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-w2-team-slot-mapping-analysis.json', import.meta.url), 'utf8'));
const nativeWorkEquipmentCreationEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-work-equipment-creation-analysis.json', import.meta.url), 'utf8'));
const nativeLinggenWorkDistributionEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-lg-work-distribution-analysis.json', import.meta.url), 'utf8'));
const nativeEquipmentSoulProgressionEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-equipment-soul-progression-analysis.json', import.meta.url), 'utf8'));
const nativeEquipmentSoulFaceEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-equipment-soul-face-analysis.json', import.meta.url), 'utf8'));
const nativePersonCcondEvidence = JSON.parse(readFileSync(new URL('../research/evidence/native-person-ccond-analysis.json', import.meta.url), 'utf8'));

test('native speed polling intervals and one-step time control match static evidence', () => {
  assert.deepEqual(NATIVE_GAME_SPEEDS.map(({ label, waitSeconds }) => ({ label, waitSeconds })),
    nativeTimeLoopEvidence.native_speed_options.map(({ label, wait_seconds }) => ({ label, waitSeconds: wait_seconds })));
  assert.equal(nativeTimeLoopEvidence.native_selection.dictionary_key, 'gamespeed');
  assert.equal(nativeTimeLoopEvidence.native_selection.selection_callback.native_map_field, 'root.sf');
  assert.equal(nativeTimeLoopEvidence.native_selection.selection_callback.native_map_field_type, 'mydicint');
  assert.equal(nativeTimeLoopEvidence.native_selection.selection_callback.native_map_field_offset, '0xB0');
  assert.equal(nativeTimeLoopEvidence.native_selection.fresh_game_default_index, NATIVE_DEFAULT_GAME_SPEED_INDEX);
  assert.equal(nativeTimeLoopEvidence.prototype.default_index_status, 'verified_from_root.startgame_initialization');
  assert.equal(nativeTimeLoopEvidence.native_selection.page0_distinction.not_the_speed_key, true);
  assert.equal(nativeTimeLoopEvidence.mainloop.tick_is_single_step, true);
  assert.equal(nativeTimeLoopEvidence.mainloop.clears_pending_flag_before_calendar_update, true);
  assert.equal(nativeSecretRealmWorkflowEvidence.native_tick_path.one_w2_cwtime_call_per_processed_xun, true);
  assert.deepEqual(nativeSecretRealmWorkflowEvidence.native_tick_path.wait_intervals_seconds_by_gamespeed,
    nativeTimeLoopEvidence.native_speed_options.map(({ wait_seconds }) => wait_seconds));

  const state = game();
  assert.equal(getGameSpeedIndex(state), nativeTimeLoopEvidence.prototype.default_index);
  assert.deepEqual(getGameSpeed(state), NATIVE_GAME_SPEEDS[NATIVE_DEFAULT_GAME_SPEED_INDEX]);
  assert.equal(setGameSpeed(state, 0), true);
  assert.equal(getGameSpeed(state).waitSeconds, 0.5);
  assert.equal(setGameSpeed(state, 4), false);
  assert.equal(state.gameSpeedIndex, 0);
  const importedSpeedMaps = {
    ...game(),
    nativeSaveMaps: { sf: { gamespeed: 2 }, ints: { gamespeed: 1 } },
  };
  assert.equal(setGameSpeed(importedSpeedMaps, 3), true);
  assert.deepEqual([importedSpeedMaps.gameSpeedIndex, importedSpeedMaps.nativeSaveMaps.sf.gamespeed,
    importedSpeedMaps.nativeSaveMaps.ints.gamespeed], [3, 3, 1], 'the native speed callback writes root.sf only');
  assert.equal(isValidGameSave(state), true);
  assert.equal(isValidGameSave({ ...state, gameSpeedIndex: -1 }), false);
  const storage = new Map();
  const browserStorage = { getItem: (key) => storage.get(key) ?? null, setItem: (key, value) => storage.set(key, value) };
  assert.equal(saveGame(state, browserStorage), true);
  assert.equal(loadSavedGame(browserStorage).gameSpeedIndex, 0);
  const legacyTimeSetting = { ...state };
  delete legacyTimeSetting.gameSpeedIndex;
  assert.equal(isValidGameSave(legacyTimeSetting), true, 'existing saves without a speed field keep the native new-game default fallback');
});

test('native autosave interval table, default, imported selector, and save validation match pinned analysis', () => {
  assert.equal(nativeAutoSaveEvidence.status, 'PASS_HASH_PINNED_NATIVE_AUTOSAVE_SELECTOR_AND_COUNTDOWN');
  assert.ok(Object.values(nativeAutoSaveEvidence.countdown.control_flow_checks).every(Boolean));
  assert.deepEqual(NATIVE_AUTO_SAVE_INTERVALS.map(({ index, key, displayLabel, dayEventCalls }) => ({ index, key, displayLabel, dayEventCalls })),
    nativeAutoSaveEvidence.selector.options);
  assert.equal(nativeAutoSaveEvidence.selector.localized_setting_label, '存檔時間');
  assert.equal(nativeAutoSaveEvidence.selector.key, 'savetime');
  assert.equal(nativeAutoSaveEvidence.selector.fresh_game_default_index, NATIVE_DEFAULT_AUTO_SAVE_INTERVAL_INDEX);
  assert.deepEqual(nativeAutoSaveEvidence.selector.options.map(({ dayEventCalls }) => dayEventCalls), [36, 180, 1080, 3600]);

  const state = game();
  assert.equal(getNativeAutoSaveIntervalIndex(state), 1);
  assert.deepEqual(getNativeAutoSaveInterval(state), NATIVE_AUTO_SAVE_INTERVALS[1]);
  assert.equal(setNativeAutoSaveInterval(state, 2), true);
  assert.equal(getNativeAutoSaveInterval(state).dayEventCalls, 1080);
  assert.equal(isValidGameSave(state), true);
  state.nativeAutoSaveIntervalIndex = 4;
  assert.equal(isValidGameSave(state), false);

  const imported = { nativeSaveMaps: { ints: { savetime: 0 } } };
  assert.equal(getNativeAutoSaveIntervalIndex(imported), 0);
  assert.equal(setNativeAutoSaveInterval(imported, 3), true);
  assert.equal(imported.nativeSaveMaps.ints.savetime, 3);
  assert.equal(getNativeAutoSaveInterval(imported).dayEventCalls, 3600);
  imported.nativeSaveMaps.ints.savetime = 9;
  assert.equal(getNativeAutoSaveIntervalIndex(imported), null, 'invalid imported native indices remain unresolved');
});

test('native selector callbacks write root.sf and retain an ints-only legacy fallback', () => {
  const autosave = {
    nativeSaveMaps: { sf: { savetime: 2 }, ints: { savetime: 0 } },
  };
  assert.equal(getNativeAutoSaveIntervalIndex(autosave), 2);
  assert.equal(setNativeAutoSaveInterval(autosave, 3), true);
  assert.deepEqual([autosave.nativeSaveMaps.sf.savetime, autosave.nativeSaveMaps.ints.savetime], [3, 0]);

  const autoSelect = {
    nativeSaveMaps: { sf: { autoselect: NATIVE_AUTOSELECT_MODE.countdown }, ints: { autoselect: NATIVE_AUTOSELECT_MODE.countdown } },
  };
  assert.equal(getNativeAutoSelectMode(autoSelect), NATIVE_AUTOSELECT_MODE.countdown);
  assert.equal(setNativeAutoSelectMode(autoSelect, NATIVE_AUTOSELECT_MODE.immediate), true);
  assert.deepEqual([autoSelect.nativeSaveMaps.sf.autoselect, autoSelect.nativeSaveMaps.ints.autoselect], [1, 0]);

  const legacyFallback = { nativeSaveMaps: { sf: { savetime: 8, autoselect: 8 }, ints: { savetime: 1, autoselect: 0 } } };
  assert.equal(getNativeAutoSaveIntervalIndex(legacyFallback), 1);
  assert.equal(getNativeAutoSelectMode(legacyFallback), NATIVE_AUTOSELECT_MODE.countdown);

  const sfOnly = { nativeSaveMaps: { sf: {} } };
  assert.equal(setNativeAutoSaveInterval(sfOnly, 2), true);
  assert.equal(setNativeAutoSelectMode(sfOnly, NATIVE_AUTOSELECT_MODE.countdown), true);
  assert.deepEqual(sfOnly.nativeSaveMaps.sf, { savetime: 2, autoselect: 0 });

  const intsOnly = { nativeSaveMaps: { ints: {} } };
  assert.equal(setNativeAutoSaveInterval(intsOnly, 1), true);
  assert.equal(setNativeAutoSelectMode(intsOnly, NATIVE_AUTOSELECT_MODE.immediate), true);
  assert.deepEqual(intsOnly.nativeSaveMaps.ints, { savetime: 1, autoselect: 1 });
});

test('native static work-rate constants match the dns constructor evidence', () => {
  assert.deepEqual(NATIVE_WORK_RATES, nativeWorkConstantsEvidence.static_constructor.work_rate_values);
  assert.deepEqual(Object.fromEntries(Object.entries(nativeWorkResourceEvidence.field_layout_evidence.fields)
    .map(([name, field]) => [name, field.offset])), nativeWorkConstantsEvidence.static_constructor.field_offsets);
  assert.equal(nativeWorkConstantsEvidence.static_constructor.vector_store.address, '0x00B30EE4');
  assert.equal(nativeWorkConstantsEvidence.static_constructor.vector_store.field_mapping_verified, true);
  assert.deepEqual(nativeWorkResourceEvidence.native_update_context.calls
    .filter(({ method }) => method === 'System.Void ctoday()')
    .map(({ address, target }) => [address, target]), [
    ['0x00BCDCB8', 'cw2speed'],
    ['0x00BCDCC0', 'cw3speed'],
    ['0x00BCDCC8', 'cw4speed'],
    ['0x00BCDCD0', 'cw5speed'],
    ['0x00BCDCD8', 'cw6speed'],
  ]);
  assert.equal(nativeWorkResourceEvidence.pinned_cw5_cw6_ghidra_disassembly.source_sha256,
    'de7f47c88756f99d47437ff3099ed327f6eb9f577aa6e004d2c1f3bc1beda441');
  assert.equal(nativeWorkResourceEvidence.pinned_cw2_disassembly.source_sha256,
    '07f63943e2a7d99382cebcc5d5ca5dabb51c899e58e696ee4bc7a6407558b836');
  assert.deepEqual(nativeWorkResourceEvidence.pinned_ctoday_dispatch.ordered_calls,
    ['cw2speed', 'cw3speed', 'cw4speed', 'cw5speed', 'cw6speed']);
  assert.equal(nativeWorkResourceEvidence.pinned_cw2_disassembly.raw_instruction_checks.work2_people_load.raw_instruction,
    '0xbd42a901');
  assert.match(nativeWorkResourceEvidence.observed_flows.find(({ method }) => method === 'cw2speed').operation,
    /money and moneyspeed.*people and peoplespeed/);
  assert.match(nativeWorkResourceEvidence.observed_flows.find(({ method }) => method === 'cw5speed').operation,
    /configured w5 count/);
  assert.equal(nativeWorkResourceEvidence.cwtime_progress.native_work_rate_key_pattern, 'work{type}tar{slot}speed');
  assert.equal(nativeWorkResourceEvidence.cwtime_progress.native_work_progress_key_pattern,
    'work{type}tar{slot}time{selectedTarget}');
  const inventoryIndicators = nativeWorkResourceEvidence.native_indexed_inventory_display.value_display;
  assert.deepEqual(inventoryIndicators.rendered_indicators, {
    negative: '  ▼▼', positive: '  ▲▲', zero: '',
  });
  assert.equal(inventoryIndicators.missing_key_result,
    'mydicfloat.get_Item returns 0 for a missing key; the native zero-value indicator is an empty string');
  assert.deepEqual(Object.keys(inventoryIndicators.literal_references).sort(), [
    'grass_negative', 'grass_positive', 'grass_zero', 'rock_negative', 'rock_positive', 'rock_zero',
  ]);
  const rewardLedgerEvidence = nativeWorkResourceEvidence.secret_realm_reward_ledger;
  assert.equal(rewardLedgerEvidence.method, 'root.cwtime(System.Int32 type)');
  assert.deepEqual(rewardLedgerEvidence.mapping, {
    0: { ledger_key: 'money', operation: 'add truncated reward amount to root.mydicfloat' },
    1: { ledger_key: 'people', operation: 'add truncated reward amount to root.mydicfloat' },
    '2-9': { ledger_key_pattern: 'grass{resourceId - 2}', indices: Array.from({ length: 8 }, (_, i) => i), operation: 'add truncated reward amount to root.mydicfloat' },
    '10-17': { ledger_key_pattern: 'rock{resourceId - 10}', indices: Array.from({ length: 8 }, (_, i) => i), operation: 'add truncated reward amount to root.mydicfloat' },
    '18+': { operation: 'skipped by the native range branch' },
  });
  const expectedSecretRealmLedgerKeys = {
    0: 'money', 1: 'people',
    ...Object.fromEntries(Array.from({ length: 8 }, (_, index) => [index + 2, `grass${index}`])),
    ...Object.fromEntries(Array.from({ length: 8 }, (_, index) => [index + 10, `rock${index}`])),
  };
  assert.deepEqual(NATIVE_SECRET_REALM_REWARD_LEDGER_KEYS, expectedSecretRealmLedgerKeys);
  assert.deepEqual(rewardLedgerEvidence.work2reward_unique_resource_ids, [0, ...Array.from({ length: 16 }, (_, i) => i + 2)]);
  assert.equal(rewardLedgerEvidence.resource_key_literals.grass_prefix.literal, 'grass');
  assert.equal(rewardLedgerEvidence.resource_key_literals.rock_prefix.literal, 'rock');
  assert.equal(rewardLedgerEvidence.resource_key_literals.money.literal, 'money');
  assert.equal(rewardLedgerEvidence.resource_key_literals.people.literal, 'people');
  assert.deepEqual(nativeWorkResourceEvidence.cwtime_progress.native_worktime_thresholds, {
    5: { values: [3, 10, 30, 60, 300, 600, 900, 1200, 2400, 3600, 7200], native_array_length: 11, field_rva: nativeDataEvidence.nested_tables.worktime.rows[5].field_rva },
    6: { values: [60, 300, 1200, 2400, 4500, 9000, 18000, 36000], native_array_length: 8, field_rva: nativeDataEvidence.nested_tables.worktime.rows[6].field_rva },
  });
  assert.match(nativeWorkResourceEvidence.cwtime_progress.per_xun_rule, /adds it to the slot\/selected-target time value/);
  assert.match(nativeWorkResourceEvidence.cwtime_progress.completion_rule, /writes 0 to that progress key/);
  assert.equal(nativeWorkResourceEvidence.decoded_string_globals.work_speed_suffix.literal, 'speed');
  assert.equal(nativeWorkResourceEvidence.decoded_string_globals.work_time_suffix.literal, 'time');
  assert.equal(nativeWorkSpeedEvidence.flashworknum.rate_key, 'work{num}tar{slot}speed');
  assert.deepEqual(nativeWorkSpeedEvidence.flashworknum.rate_key_components,
    ['work', 'num string', 'tar', 'slot string', 'speed']);
  assert.equal(nativeWorkSpeedEvidence.flashworknum.stored_value, 'float32(retarspeed(num, slot) / 100.0f)');
  assert.equal(nativeWorkSpeedEvidence.cwtime.speed_key,
    nativeWorkSpeedEvidence.flashworknum.rate_key.replace('{num}', '{type}'),
  'flashworknum num and cwtime type identify the same native work-category digit');
  assert.equal(nativeWorkSpeedEvidence.cwtime.progress_key, 'work{type}tar{slot}time{selectedTarget}');
  assert.equal(nativeWorkSpeedEvidence.cwtime.slot_count_key, 'work{type}1lv');
  assert.match(nativeWorkSpeedEvidence.cwtime.slot_iteration, /slot < count/);
  assert.match(nativeWorkSpeedEvidence.cwtime.missing_speed_key, /returns initialized zero/);
});

test('native static field candidates preserve exact values and identify recovered consumers', () => {
  assert.deepEqual(Object.keys(NATIVE_STATIC_FIELD_CANDIDATES.arrays).sort(), ['book', 'bookeffectbase', 'lv_soul', 'peoples', 'soul', 'tag_start']);
  assert.deepEqual(Object.keys(NATIVE_STATIC_FIELD_CANDIDATES.scalars).sort(), [
    'bookeffectbasem', 'championtime', 'infopn', 'lg_work6', 'shopmoney',
  ]);
  const expectedScalarTypes = {
    infopn: 'Int32',
    championtime: 'Int32',
    lg_work6: 'Single',
    shopmoney: 'Int64',
    bookeffectbasem: 'Single',
  };

  for (const [name, candidate] of Object.entries(NATIVE_STATIC_FIELD_CANDIDATES.arrays)) {
    const directField = nativeStaticCandidateEvidence.direct_field_candidates.find((field) => field.name === name);
    const recoveredArray = nativeDataEvidence.static_arrays[name];
    const recoveredNamedField = nativeDataEvidence.named_direct_dns_fields.find((field) => field.name === name);
    const recovered = recoveredArray ?? recoveredNamedField;
    assert.ok(directField, `${name} has a direct native FieldRVA candidate`);
    assert.ok(recovered, `${name} has a decoded static array or direct-field record`);
    const recoveredConsumers = {
      book: 'showchoosewriter.author_book_limit; ccrect1.stop_writer_at_limit',
      bookeffectbase: 'root.creatbook.effect_generation.base_by_effect_index',
      soul: 'person.addday.slot4.soul_threshold_by_equipment_level',
      lv_soul: 'person.addday.slot4.soul_gain_by_person_level',
      peoples: 'root.showinfo0.person._level_l.protected_population_cap',
      tag_start: 'root.startgame.initial_trait_button_ids_and_localized_labels',
    };
    assert.equal(candidate.runtimeUse, recoveredConsumers[name] ?? 'unresolved');
    assert.equal(candidate.declaredType, directField.declared_type);
    assert.equal(candidate.declaredType, recoveredArray?.declared_dns_type ?? recoveredNamedField?.declared_type);
    assert.equal(candidate.nativeFieldOffset, directField.native_field_offset);
    assert.equal(candidate.nativeFieldOffset, recoveredArray?.dns_field_offset ?? recoveredNamedField?.native_field_offset);
    assert.equal(candidate.fieldRvaSha256, directField.field_rva_sha256);
    assert.equal(candidate.fieldRvaSha256, recoveredArray?.field_rva?.sha256 ?? recoveredNamedField?.field_rva_sha256);
    assert.deepEqual(candidate.values, directField.typed_values);
    assert.deepEqual(candidate.values, recoveredArray?.field_rva?.values_int32 ?? recoveredNamedField?.typed_values);
  }

  assert.equal(NATIVE_BOOK_WRITING_LIMITS, NATIVE_STATIC_FIELD_CANDIDATES.arrays.book.values,
    'the writer-cap gate consumes the exact decoded dns.book array');
  assert.equal(NATIVE_BOOK_EFFECT_BASE, NATIVE_STATIC_FIELD_CANDIDATES.arrays.bookeffectbase.values,
    'book generation consumes the exact decoded dns.bookeffectbase array');
  assert.match(NATIVE_STATIC_FIELD_CANDIDATES.arrays.book.staticConsumer, /person\.books\.Count < dns\.book/);
  assert.match(NATIVE_STATIC_FIELD_CANDIDATES.arrays.bookeffectbase.staticConsumer, /rerolls zero-valued slots/);
  assert.equal(nativeBookWritingEvidence.author_book_limit.native_field, 'dns.book @ +0x268');
  assert.match(nativeBookWritingEvidence.author_book_limit.selection, /count < dns\.book\[_level_l\]/);
  assert.equal(nativeBookGenerationEvidence.effect_generation.effect_base_field, 'dns.bookeffectbase @ +0x360');
  assert.deepEqual(NATIVE_BOOK_EFFECT_BASE, nativeBookGenerationEvidence.effect_generation.effect_base);
  assert.match(nativeBookGenerationEvidence.effect_generation.selection, /zero-valued base entries are rerolled/);
  const scaleTrace = nativeBookGenerationEvidence.effect_generation.level_scale_trace;
  assert.equal(scaleTrace.confidence, 'hash-pinned-static-field-load');
  assert.equal(scaleTrace.field_identity.level.field_offset, '0xD8');
  assert.equal(scaleTrace.getter_cross_check.instruction, 'LDR W0, [X0 + 0xD8]');
  assert.equal(scaleTrace.formula_use.at(-1).instruction, 'FMUL S1, S1, S2');
  assert.equal(scaleTrace.person_reference.dictionary_get_item.method_entry, '0x00CC027C');
  assert.equal(scaleTrace.person_reference.dictionary_get_item.method_signature, 'TValue get_Item(TKey key)');
  assert.ok(nativeBookGenerationEvidence.sources.some((source) => source.path.endsWith('Dictionary`2.txt')));
  assert.ok(nativeBookGenerationEvidence.sources.some((source) => source.path.endsWith('/person.cs')));

  const populationCap = NATIVE_STATIC_FIELD_CANDIDATES.arrays.peoples.values;
  assert.deepEqual(NATIVE_GAME_TABLES.peoples, populationCap);
  assert.match(NATIVE_STATIC_FIELD_CANDIDATES.arrays.peoples.staticConsumer, /root\.showlrect0.*root\.shownum/);
  assert.match(NATIVE_STATIC_FIELD_CANDIDATES.arrays.peoples.staticConsumer, /root\.ctl/);
  assert.doesNotMatch(NATIVE_STATIC_FIELD_CANDIDATES.arrays.peoples.staticConsumer, /workpeople\[index\]\.Count/);
  assert.deepEqual([0, 6, 9, 10].map((level) => gameApi.getNativeProtectionPopulationCap({ nativeLevelL: level })),
    [100, 32000, 300000, 300000]);
  assert.equal(gameApi.getNativeProtectionPopulationCap({}), null);
  assert.equal(gameApi.getNativeProtectionPopulationCap({ nativeLevelL: -1 }), null);
  assert.equal(gameApi.getNativeProtectionPopulationCap({ nativeLevelL: populationCap.length }), null);
  const eligible = (nativeLevelL, overrides = {}) => ({
    alive: true, isPet: false, guest: false, fly: false, leave: false, nativeLevelL, ...overrides,
  });
  assert.equal(gameApi.calculateNativeProtectionPopulationContribution([
    eligible(0), eligible(6), eligible(9, { onevent: true }),
    eligible(1, { isPet: true }), eligible(1, { guest: true }), eligible(1, { fly: true }),
    eligible(1, { leave: true }), eligible(1, { alive: false }),
  ]), 100 + 32000 + 300000,
  'ctoday sums native per-level caps for live, non-pet, non-guest, non-flying, non-leaving persons');
  assert.equal(gameApi.calculateNativeProtectionPopulationContribution([eligible(1, { nativeLevelL: undefined })]), null,
    'an eligible person without a known native level leaves the aggregate unresolved');
  assert.equal(gameApi.calculateNativeProtectionPopulationContribution([eligible(1, { fly: undefined })]), null,
    'an unknown native filter flag leaves the aggregate unresolved');
  const widePopulation = [
    ...Array.from({ length: 7000 }, () => eligible(9)),
    ...Array.from({ length: 1000 }, () => eligible(10)),
  ];
  assert.equal(gameApi.calculateNativeProtectionPopulationContribution(widePopulation), 2400000000,
    'ctoday sign-extends each Int32 product and accumulates the result in the Int64 mydicint map');
  assert.deepEqual(NATIVE_STATIC_FIELD_CANDIDATES.arrays.tag_start.values, [0, 1, 2, 3, 4, 5, 6, 7, 8, 19]);
  assert.equal(NATIVE_STATIC_FIELD_CANDIDATES.arrays.tag_start.nativeFieldOffset, '0x288');

  for (const [name, candidate] of Object.entries(NATIVE_STATIC_FIELD_CANDIDATES.scalars)) {
    const recoveredScalar = nativeDataEvidence.static_scalars[name];
    assert.ok(recoveredScalar, `${name} has a decoded static scalar record`);
    assert.equal(candidate.declaredType, expectedScalarTypes[name]);
    const recoveredConsumers = {
      bookeffectbasem: 'root.creatbook.effect_generation.multiplier',
      championtime: 'root.startgame.initial_native_save_int.championtime; root.showchampion1.reset; root.showcrect00.entry_visibility_and_button_interactability_gates; root.ccrect0.per_xun_decrement_and_floor',
      lg_work6: 'person.cday._lg_work[6].linggen_share',
      shopmoney: 'root.buydrug0.backend_response.adjustment',
    };
    assert.equal(candidate.runtimeUse, recoveredConsumers[name] ?? 'unresolved');
    assert.equal(candidate.nativeFieldOffset, recoveredScalar.native_field_offset);
    assert.equal(candidate.value, recoveredScalar.value);
  }
  const championtime = nativeFreshStartEvidence.championtime_default;
  assert.equal(championtime.source_field, 'dns.championtime');
  assert.equal(championtime.source_field_offset, NATIVE_STATIC_FIELD_CANDIDATES.scalars.championtime.nativeFieldOffset);
  assert.equal(championtime.value, NATIVE_STATIC_FIELD_CANDIDATES.scalars.championtime.value);
  assert.equal(championtime.load_instruction, '0xb570b8');
  assert.equal(championtime.dictionary_key, 'championtime');
  assert.equal(championtime.set_item_instruction, '0xb570d0');
  assert.match(championtime.semantics, /fresh root\.ints dictionary/);
  assert.equal(nativeChampiontimeEvidence.status, 'PASS_HASH_PINNED_CHAMPIONSHIP_ENTRY_VISIBILITY_INTERACTABILITY_AND_COUNTDOWN');
  assert.equal(nativeChampiontimeEvidence.static_field.initialized_value, 360);
  assert.equal(nativeChampiontimeEvidence.static_field.showchampion1_reset.dictionary_key_literal, '0x00B82750');
  assert.equal(nativeChampiontimeEvidence.static_field.showchampion1_reset.set_item_instruction, '0x00B82770');
  assert.equal(nativeChampiontimeEvidence.showcrect00_control.comparison, 'championtime <= 1');
  assert.equal(nativeChampiontimeEvidence.showcrect00_control.preceding_gate.dictionary_key, 'waimen');
  assert.equal(nativeChampiontimeEvidence.showcrect00_control.preceding_gate.comparison, 'prior lookup value < 3');
  assert.equal(nativeChampiontimeEvidence.showcrect00_control.threshold_path.button_gameobject_active, true);
  assert.equal(nativeChampiontimeEvidence.showcrect00_control.threshold_path.countdown_gameobject_active, false);
  assert.equal(nativeChampiontimeEvidence.showcrect00_control.remaining_path.button_gameobject_active, false);
  assert.equal(nativeChampiontimeEvidence.showcrect00_control.remaining_path.countdown_gameobject_active, true);
  assert.equal(nativeChampiontimeEvidence.showcrect00_control.interactability_controls.entry_visible_when,
    'waimen >= 3 and championtime <= 1');
  assert.equal(nativeChampiontimeEvidence.showcrect00_control.interactability_controls.freeequipment_counter.comparison,
    'freeequip >= 1');
  assert.equal(nativeChampiontimeEvidence.showcrect00_control.interactability_controls.inner_door_capacity.comparison,
    'allneimen > neimen');
  assert.match(nativeChampiontimeEvidence.showcrect00_control.interactability_controls.result, /does not hide the entry/);
  assert.deepEqual(nativeChampiontimeEvidence.showcrect00_control.interactability_controls.freeequipment_counter.recount, {
    method: 'root.ctoday',
    categories: 'dns.equips[0] through dns.equips[4]',
    predicate: 'equip.mar == false',
    mar_field_offset: '0x40',
    owner_filter: 'none in the counter predicate',
    after_callbacks: ['root.ccrect0', 'root.ccrect1'],
    call_instructions: ['0x00BCDCE8', '0x00BCDCF0'],
    set_item_instruction: '0x00BCFD90',
  });
  assert.equal(nativeChampiontimeEvidence.ccrect0_secondary_control.comparison, 'championtime < 2');
  assert.equal(nativeChampiontimeEvidence.ccrect0_secondary_control.countdown_update.decrement, 'championtime -= 1');
  assert.match(nativeChampiontimeEvidence.ccrect0_secondary_control.countdown_update.low_value_behavior.when_waimen_below_3, /values <= 0 are still set to 1/);
  assert.equal(nativeChampiontimeEvidence.countdown_tick_path.ctoday_to_ccrect0_calls, 1);
  assert.deepEqual(Object.values(nativeChampiontimeEvidence.waimen_literal_reference_sites).map((refs) => refs.length), [2, 2]);
  assert.deepEqual(Object.values(nativeChampiontimeEvidence.championtime_literal_reference_sites).map((refs) => refs.length), [2, 2, 2, 2]);
  assert.deepEqual(Object.values(nativeChampiontimeEvidence.championship_entry_literal_reference_sites).map((refs) => refs.length), [2, 2, 2]);
  assert.equal(nativeChampiontimeEvidence.freeequip_recount_literal_reference_sites.length, 2);
});

test('advanceSeason adds the verified native protected-population aggregate to ints.peoples', () => {
  const state = game();
  state.nativeSaveMaps = { ints: { peoples: 7 } };
  for (const person of state.disciples) person.fly = false;
  state.disciples[0].nativeLevelL = 0;
  state.disciples[1].nativeLevelL = 1;
  state.disciples[2].nativeLevelL = 1;
  state.disciples[3].nativeLevelL = 6;

  const result = advanceSeason(state, () => 0.99);
  assert.deepEqual(result.nativeProtectionPopulation, {
    status: 'applied', current: 7, contribution: 100 + 1000 + 32000, next: 33107,
  });
  assert.equal(state.nativeSaveMaps.ints.peoples, 33107);

  const incomplete = game();
  incomplete.nativeSaveMaps = { ints: { peoples: 12 } };
  const skipped = advanceSeason(incomplete, () => 0.99).nativeProtectionPopulation;
  assert.equal(skipped.status, 'unknown-native-inputs');
  assert.equal(incomplete.nativeSaveMaps.ints.peoples, 12,
    'missing native person fields keep the imported balance unchanged');

  const freshNativeGame = createGame('原生新局', { initialTraits: [] });
  const populationFixture = createGame('人口彙總獨立測例');
  freshNativeGame.disciples.push(...populationFixture.disciples.slice(1));
  for (const person of freshNativeGame.disciples) person.fly = false;
  freshNativeGame.disciples[0].nativeLevelL = 0;
  freshNativeGame.disciples[1].nativeLevelL = 1;
  freshNativeGame.disciples[2].nativeLevelL = 1;
  freshNativeGame.disciples[3].nativeLevelL = 6;
  const firstUpdate = advanceSeason(freshNativeGame, () => 0.99).nativeProtectionPopulation;
  assert.deepEqual(firstUpdate, {
    status: 'applied', current: 0, contribution: 100 + 1000 + 32000, next: 33100,
  }, 'the native missing-key zero becomes a stored balance on the first xun');

  freshNativeGame.nativeSaveMaps.ints.peoples = 2_500_000_000;
  const wideBalanceUpdate = advanceSeason(freshNativeGame, () => 0.99).nativeProtectionPopulation;
  assert.deepEqual(wideBalanceUpdate, {
    status: 'applied', current: 2_500_000_000, contribution: 100 + 1000 + 32000, next: 2_500_033_100,
  }, 'Int64 population balances do not wrap at the Int32 boundary');
});

test('native equipment sale quotes use the exact Int64 tier table and damage halving', () => {
  const candidate = NATIVE_STATIC_FIELD_CANDIDATES.int64Arrays.equipsale;
  const directField = nativeStaticCandidateEvidence.direct_field_candidates.find((field) => field.name === 'equipsale');
  assert.ok(directField);
  assert.equal(candidate.declaredType, directField.declared_type);
  assert.equal(candidate.nativeFieldOffset, directField.native_field_offset);
  assert.equal(candidate.fieldRvaSha256, directField.field_rva_sha256);
  assert.equal(candidate.fieldRvaSha256, '0cad2ce69449f534c699febfe2c5e194d68c61c5f7a2b86863d8dc03749c2c59');
  assert.equal(candidate.runtimeUse, 'root.saleequip.gross_price_by_equipment_level');
  assert.deepEqual(candidate.values, directField.typed_values);
  assert.deepEqual(NATIVE_GAME_TABLES.equipsale, candidate.values);

  for (let level = 0; level < candidate.values.length; level += 1) {
    assert.equal(getNativeEquipmentSaleValue(level, false), candidate.values[level]);
    assert.equal(getNativeEquipmentSaleValue(level, true), candidate.values[level] / 2);
  }
  assert.equal(getNativeEquipmentSaleValue(-1, false), null);
  assert.equal(getNativeEquipmentSaleValue(8, false), null);
  assert.equal(getNativeEquipmentSaleValue(0.5, false), null);
  assert.equal(getNativeEquipmentSaleValue(0, undefined), null);
});

test('unmapped native static arrays retain exact values and FieldRVA identity', () => {
  const candidates = NATIVE_STATIC_FIELD_CANDIDATES.unmappedArrays;
  assert.deepEqual(Object.keys(candidates).sort(), [
    'eids', 'equiptime', 'etypes', 'gongdeeffect', 'lg_gd', 'lv_money',
    'saleg', 'saler', 'shop', 'shopma', 'tag_gd',
  ]);
  assert.equal(nativeStaticCandidateEvidence.target.app_version, '1.368');
  assert.equal(nativeStaticCandidateEvidence.target.unityframework_sha256,
    '4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a');
  const unmappedSummary = nativeUnmappedStaticTableEvidence.summary;
  assert.equal(unmappedSummary.unmapped_primitive_tables_in_prototype_data, 1);
  assert.equal(unmappedSummary.exact_values_preserved, 8);
  assert.equal(unmappedSummary.full_managed_isil_files_scanned, 6500);
  assert.equal(unmappedSummary.equiptime_named_references_in_full_managed_isil_corpus, 0);
  assert.equal(unmappedSummary.equiptime_native_dns_typeinfo_functions_scanned, 409);
  assert.equal(unmappedSummary.equiptime_native_dns_typeinfo_reference_pairs, 1264);
  assert.equal(unmappedSummary.equiptime_direct_native_reads_in_dns_typeinfo_functions, 0);
  assert.equal(unmappedSummary.native_il2cpp_plus_328_load_instructions_scanned, 272);
  assert.equal(unmappedSummary.native_il2cpp_plus_328_unique_functions_mapped, 193);
  assert.equal(unmappedSummary.native_il2cpp_plus_328_exact_virtual_dispatch_patterns, 95);
  assert.equal(unmappedSummary.native_il2cpp_plus_328_functions_mapped_to_managed_isil, 193);
  assert.equal(unmappedSummary.assembly_csharp_plus_328_candidate_functions, 1);
  assert.equal(unmappedSummary.equiptime_numeric_values_match_worktime6, true);
  assert.deepEqual(nativeUnmappedStaticTableEvidence.tables.map(({ name }) => name), ['equiptime']);
  assert.match(nativeUnmappedStaticTableEvidence.tables[0].consumer_scan, /161-file Assembly-CSharp ISIL.*6500-file managed ISIL.*reflection or runtime-generated access remains possible/);
  assert.equal(nativeUnmappedStaticTableEvidence.consumer_trace.equiptime.full_managed_isil_name_scan.status,
    'PASS_NO_NAMED_EQUIPTIME_REFERENCES');
  const nativeEquiptimeTrace = nativeUnmappedStaticTableEvidence.consumer_trace.equiptime.native_dns_typeinfo_scan;
  assert.equal(nativeDnsStaticFieldScan.target.unityframework_sha256,
    nativeUnmappedStaticTableEvidence.target.unityframework_sha256);
  assert.equal(nativeEquiptimeTrace.report, 'research/evidence/native-dns-static-typeinfo-scan.json');
  assert.equal(nativeEquiptimeTrace.functions_referencing_dns_typeinfo, 409);
  assert.equal(nativeEquiptimeTrace.dns_typeinfo_reference_pairs, 1264);
  assert.equal(nativeEquiptimeTrace.direct_loads, 0);
  assert.equal(nativeEquiptimeTrace.initializer_store.address,
    nativeDnsStaticFieldScan.conclusion.equiptime.initializer_store.address);
  assert.match(nativeEquiptimeTrace.interpretation, /bounded negative evidence, not proof of global non-use/);
  const nativeOffsetCensus = nativeUnmappedStaticTableEvidence.consumer_trace.equiptime.native_il2cpp_offset_328_census;
  assert.equal(nativeOffsetCensus.section, '__TEXT,il2cpp');
  assert.equal(nativeOffsetCensus.load_instruction_count, 272);
  assert.equal(nativeOffsetCensus.unique_function_count, 193);
  assert.equal(nativeOffsetCensus.exact_virtual_dispatch_pattern_count, 95);
  assert.equal(nativeOffsetCensus.loads_not_matching_exact_virtual_dispatch_pattern, 177);
  assert.equal(nativeOffsetCensus.functions_mapped_to_managed_isil, 193);
  assert.equal(nativeOffsetCensus.managed_method_map.length, 193);
  assert.equal(nativeOffsetCensus.assembly_function_counts['Assembly-CSharp'], 1);
  const assemblyCSharpOffsetCollision = nativeOffsetCensus.managed_method_map
    .filter(({ assembly }) => assembly === 'Assembly-CSharp');
  assert.deepEqual(assemblyCSharpOffsetCollision.map(({ file, method, native_load_addresses, exact_virtual_dispatch_pattern_count }) => ({
    file, method, native_load_addresses, exact_virtual_dispatch_pattern_count,
  })), [{
    file: 'Assembly-CSharp/resizew.txt',
    method: 'System.Void SetLayoutHorizontal()',
    native_load_addresses: ['0x00be6d84'],
    exact_virtual_dispatch_pattern_count: 1,
  }]);
  assert.match(nativeOffsetCensus.interpretation, /not classified as equiptime field reads by offset alone/);
  const equiptimeIdentity = nativeUnmappedStaticTableEvidence.consumer_trace.equiptime.value_identity;
  assert.deepEqual(candidates.equiptime.values, NATIVE_GAME_TABLES.worktime[6]);
  assert.equal(candidates.equiptime.valueRelationship.numericValuesMatch, 'dns.worktime[6]');
  assert.equal(equiptimeIdentity.status, 'EXACT_NUMERIC_SEQUENCE_MATCH_SEPARATE_NATIVE_FIELDS');
  assert.notEqual(equiptimeIdentity.equiptime_field.field_rva_sha256,
    equiptimeIdentity.worktime_field.row_field_rva_sha256);
  assert.match(equiptimeIdentity.interpretation, /does not prove an alias, shared consumer, or runtime role/);
  assert.equal(nativeUnmappedStaticTableEvidence.source_hashes.isil_full_managed_corpus,
    'a0136556ce7cdb3119aaf02d952c25479b6c3fc39711addda90ae1dd60298416');
  const managedHashScope = nativeUnmappedStaticTableEvidence.source_hash_scope.full_managed_isil;
  assert.equal(managedHashScope.root, '.research-cache/cpp2il-isil/IsilDump');
  assert.equal(managedHashScope.included_files, '**/*.txt only');
  assert.equal(managedHashScope.file_count, 6500);
  assert.equal(managedHashScope.sha256, nativeUnmappedStaticTableEvidence.source_hashes.isil_full_managed_corpus);
  assert.equal(managedHashScope.excluded_artifacts[0].path_pattern, '<pinned-source>/**/__pycache__/**');
  assert.equal(managedHashScope.excluded_artifacts[0].recorded_creation_time_local, '2026-10-30 11:29 (Owner-provided)');
  assert.equal(managedHashScope.excluded_artifacts[0].included_in_full_managed_isil_hash, false);

  for (const [name, candidate] of Object.entries(candidates)) {
    const source = nativeStaticCandidateEvidence.direct_field_candidates.find((field) => field.name === name);
    assert.ok(source, `${name} is tied to a direct native field candidate`);
    assert.equal(source.field_rva_status, 'resolved');
    if (name === 'tag_gd') {
      assert.match(candidate.runtimeUse, /root\.cgongde/);
    } else if (name === 'lg_gd') {
      assert.match(candidate.runtimeUse, /root\.cgongde/);
      assert.match(candidate.staticConsumer, /fresh-start base and leader linggen inputs remain unknown/);
    } else if (name === 'lv_money') {
      assert.match(candidate.runtimeUse, /person\.addday event 59/);
      assert.match(candidate.staticConsumer, /Random\.Range\(0\.8f, 1\.2f\)/);
    } else if (name === 'eids' || name === 'etypes') {
      assert.match(candidate.runtimeUse, /dns\.goldequip/);
    } else if (name === 'shop') {
      assert.match(candidate.runtimeUse, /root\.buydrug indexes dns\.shop by its parsed category value.*no negative-value rejection is established/);
      assert.match(candidate.staticConsumer, /compares the root\.fishes selection.*selection >= table value/);
    } else if (name === 'shopma') {
      assert.match(candidate.runtimeUse, /root\.showshop0 b__0\/b__1 display shopma\[index\].*root\.buydrug0 adds shopma\[index\]/);
      assert.match(candidate.staticConsumer, /localized g\{index\}\/r\{index\}.*grass\{index\}\/rock\{index\}.*expire at reincarnation/);
    } else if (name === 'saleg' || name === 'saler') {
      assert.match(candidate.runtimeUse, /dns\.cctor initializes dns\.sale[gr] and root\.ctor initializes root\.nsale[gr] from the same FieldRVA source/);
      assert.match(candidate.staticConsumer, /same ARM64 metadata usage slot at 0x1e57128 and use the same FieldRVA blob/);
    } else if (name === 'gongdeeffect') {
      assert.match(candidate.runtimeUse, /root\.sale reads gd11.*dns\.gongdeeffect\[11\] = 6.*length must exceed 11/);
      assert.match(candidate.staticConsumer, /root\.sale reads the gd11 string key.*dns static_fields \+0x350 and element 11.*shared TypeInfo slot is anchored through root\.creatbook/);
    } else {
      assert.equal(candidate.runtimeUse, 'unresolved');
    }
    assert.equal(candidate.declaredType, source.declared_type);
    assert.equal(candidate.nativeFieldOffset, source.native_field_offset);
    assert.equal(candidate.fieldRvaSha256, source.field_rva_sha256);
    assert.equal(candidate.values.length, source.native_array_length);
    assert.deepEqual(candidate.values, source.typed_values);
    assert.ok(Object.isFrozen(candidate.values), `${name} values are immutable`);
  }
});

test('native event 59 compensation helper reproduces the lv_money float and truncation formula', () => {
  const calculate = gameApi.calculateNativeGuestEvent59CompensationAmount;
  assert.equal(typeof calculate, 'function');
  assert.equal(calculate(0, () => 0), 0, 'native 0.1f table entry truncates to zero');
  assert.equal(calculate(1, () => 0), 120,
    'the recovered native float Range uses min*r + max*(1-r)');
  assert.equal(calculate(1, () => 0.5), 100);
  assert.equal(calculate(1, () => 1), 80);
  assert.equal(calculate(2, () => 0.5), 1000);
  assert.equal(calculate(9, () => 1), 800_000_000);
  assert.equal(calculate(-1, () => 0.5), null);
  assert.equal(calculate(10, () => 0.5), null);
  assert.equal(calculate(1, () => Number.NaN), null);
  assert.equal(calculate(1, () => 1.01), null);
  assert.equal(calculate(1, null), null);
});

test('native event 59 applies the lv_money compensation entry for every realm', () => {
  const expectedAmounts = [0, 100, 1_000, 10_000, 100_000, 1_000_000,
    10_000_000, 100_000_000, 1_000_000_000, 1_000_000_000];

  for (const [level, amount] of expectedAmounts.entries()) {
    const state = game();
    const [actor, target] = state.disciples;
    for (const [person, sexCode] of [[actor, 3], [target, 4]]) {
      Object.assign(person, {
        alive: true, leave: false, nativeRelationshipsKnown: true, sexCode,
        nativeLevelL: level, fami: person === actor ? 4 : 2, tags: [],
        par0: -1, partner0: -1, partnerId: null, masterId: -1,
        fatherId: -1, motherId: -1, enemy0: -1,
        friends: [], refriends: [], enemies: [], childrenIds: [], apprenticeIds: [],
      });
    }
    actor.friends = [target.id];
    state.nativeFloats = { money: 2_000_000_000 };
    state.resources.stones = 2_000_000_000;
    const draws = [0, 0.5, 0.99];

    const result = gameApi.advanceNativeGuestEvent59(state, actor, () => draws.shift());

    assert.equal(result.status, 'applied', `realm ${level} applies event 59`);
    assert.equal(result.amount, amount, `realm ${level} uses its exact lv_money entry`);
    assert.equal(result.moneyBefore, 2_000_000_000);
    assert.equal(result.moneyAfter, 2_000_000_000 - amount);
    assert.equal(state.nativeFloats.money, 2_000_000_000 - amount,
      `realm ${level} debits the imported money ledger`);
    assert.equal(state.resources.stones, 2_000_000_000 - amount,
      `realm ${level} mirrors the visible money balance`);
    assert.deepEqual(result.payload, [59, 4, actor.id, target.id, amount, 0]);
    assert.equal(draws.length, 0, `realm ${level} consumes the three mapped event draws`);
  }
});

test('native event 59 selects a known friend, deducts compensation, and writes its confirmed history payloads', () => {
  const state = game();
  const [actor, target] = state.disciples;
  for (const [person, sexCode] of [[actor, 3], [target, 4]]) {
    Object.assign(person, {
      alive: true,
      leave: false,
      nativeRelationshipsKnown: true,
      sexCode,
      nativeLevelL: 1,
      fami: person === actor ? 4 : 2,
      tags: [],
      par0: -1,
      partner0: -1,
      partnerId: null,
      masterId: -1,
      fatherId: -1,
      motherId: -1,
      enemy0: -1,
      friends: [],
      refriends: [],
      enemies: [],
      childrenIds: [],
      apprenticeIds: [],
    });
    markCompleteNativeRelationships(person);
    person.fami = person === actor ? 4 : 2;
  }
  actor.friends = [target.id];
  state.resources.stones = 150;
  state.nativeFloats = { money: 150 };
  state.nativeSaveMaps = { floats: { money: 150 } };
  const draws = [0, 0, 0.99];
  const result = gameApi.advanceNativeGuestEvent59(state, actor, () => draws.shift());

  assert.equal(result.status, 'applied');
  assert.equal(result.amount, 120);
  assert.equal(result.moneyBefore, 150);
  assert.equal(result.moneyAfter, 30);
  assert.equal(state.resources.stones, 30);
  assert.equal(state.nativeFloats.money, 30);
  assert.equal(state.nativeSaveMaps.floats.money, 30);
  assert.deepEqual(result.payload, [59, 4, actor.id, target.id, 120, 0]);
  assert.deepEqual(target.nativeHistoryEvents.at(-1).nativeInputPayload, [1, 59, 4, actor.id, target.id, 120, 0]);
  assert.equal(target.nativeHistoryEvents.at(-1).nativeYear, 1);
  assert.equal(target.nativeHistoryEvents.at(-1).nativeYearKnown, true);
  assert.deepEqual(state.nativeHistoryEvents.at(-1).payload, [59, 4, actor.id, target.id, 120, 0]);
  assert.equal(result.becameEnemies, false);
  assert.equal(gameApi.isValidGameSave(JSON.parse(JSON.stringify(state))), true,
    'the newly written sect and personal history records survive save validation');
});

test('native event 59 keeps the post-history breakup roll and relationship effect in order', () => {
  const state = game();
  const [actor, target] = state.disciples;
  for (const [person, sexCode] of [[actor, 3], [target, 4]]) {
    Object.assign(person, {
      alive: true, leave: false, nativeRelationshipsKnown: true, sexCode,
      nativeLevelL: 1, fami: person === actor ? 6 : 2, tags: [],
      par0: -1, partner0: -1, partnerId: null, masterId: -1,
      fatherId: -1, motherId: -1, enemy0: -1,
      friends: [], refriends: [], enemies: [], childrenIds: [], apprenticeIds: [],
    });
  }
  actor.friends = [target.id];
  const draws = [0, 0.5, 0.1];
  const result = gameApi.advanceNativeGuestEvent59(state, actor, () => draws.shift());

  assert.equal(result.status, 'applied');
  assert.equal(result.becameEnemies, true);
  assert.deepEqual(actor.friends, []);
  assert.ok(actor.enemies.includes(target.id));
  assert.ok(target.enemies.includes(actor.id));
  assert.equal(draws.length, 0, 'the final Unity Random.value draw happens after both history writes');
});

test('native event 59 defriends one duplicate per side before setenemy checks each relationship list', () => {
  const state = game();
  const [actor, target] = state.disciples;
  for (const [person, sexCode] of [[actor, 3], [target, 4]]) {
    Object.assign(person, {
      alive: true, leave: false, nativeRelationshipsKnown: true, sexCode,
      nativeLevelL: 1, fami: person === actor ? 6 : 2, tags: [],
      par0: -1, partner0: -1, partnerId: null, masterId: -1,
      fatherId: -1, motherId: -1, enemy0: -1,
      friends: [], refriends: [], enemies: [], childrenIds: [], apprenticeIds: [],
    });
  }
  actor.friends = [target.id, target.id];
  target.refriends = [actor.id, actor.id];
  state.resources.stones = 150;
  state.nativeFloats = { money: 150 };
  state.nativeSaveMaps = { floats: { money: 150 } };
  const draws = [0, 0.5, 0.1];

  const result = gameApi.advanceNativeGuestEvent59(state, actor, () => draws.shift());

  assert.equal(result.becameEnemies, true);
  assert.deepEqual(actor.friends, [target.id], 'person.defriends removes only one source occurrence');
  assert.deepEqual(target.refriends, [actor.id], 'person.defriends removes only one reciprocal occurrence');
  assert.deepEqual(actor.enemies, [], 'setenemy preserves the remaining source-side friendship');
  assert.deepEqual(target.enemies, [actor.id], 'setenemy independently adds the target-side enemy');
  assert.equal(draws.length, 0);
});

test('native event 59 rejects invalid raw friend-selection samples before compensation or histories', () => {
  for (const invalidSample of ['0.5', null, true, -0.01, 1.00000001]) {
    const state = game();
    const [actor, target] = state.disciples;
    for (const [person, sexCode] of [[actor, 3], [target, 4]]) {
      Object.assign(person, {
        alive: true, leave: false, nativeRelationshipsKnown: true, sexCode,
        nativeLevelL: 1, fami: person === actor ? 4 : 2, tags: [],
        par0: -1, partner0: -1, partnerId: null, masterId: -1,
        fatherId: -1, motherId: -1, enemy0: -1,
        friends: [], refriends: [], enemies: [], childrenIds: [], apprenticeIds: [],
      });
    }
    actor.friends = [target.id];
    state.resources.stones = 150;
    state.nativeFloats = { money: 150 };

    const result = gameApi.advanceNativeGuestEvent59(state, actor, () => invalidSample);

    assert.equal(result.status, 'unknown-inputs');
    assert.equal(result.reason, 'friend-selection-rng');
    assert.equal(result.invalidRandomValue, invalidSample);
    assert.equal(result.randomSampleReason, 'random-value-out-of-range');
    assert.equal(state.nativeFloats.money, 150);
    assert.equal(state.resources.stones, 150);
    assert.deepEqual(target.nativeHistoryEvents, []);
    assert.deepEqual(state.nativeHistoryEvents, []);
  }
});

test('native event 59 reports unknown post-history RNG after preserving completed debit and histories', () => {
  const state = game();
  const [actor, target] = state.disciples;
  for (const [person, sexCode] of [[actor, 3], [target, 4]]) {
    Object.assign(person, {
      alive: true, leave: false, nativeRelationshipsKnown: true, sexCode,
      nativeLevelL: 1, fami: person === actor ? 4 : 2, tags: [],
      par0: -1, partner0: -1, partnerId: null, masterId: -1,
      fatherId: -1, motherId: -1, enemy0: -1,
      friends: [], refriends: [], enemies: [], childrenIds: [], apprenticeIds: [],
    });
  }
  actor.friends = [target.id];
  state.resources.stones = 150;
  state.nativeFloats = { money: 150 };
  state.nativeSaveMaps = { floats: { money: 150 } };
  const draws = [0, 0.5, '0.1'];

  const result = gameApi.advanceNativeGuestEvent59(state, actor, () => draws.shift());

  assert.equal(result.status, 'partial-posthistory-rng-unknown');
  assert.equal(result.invalidRandomValue, '0.1');
  assert.equal(result.randomSampleReason, 'random-value-out-of-range');
  assert.equal(result.becameEnemies, null);
  assert.equal(result.amount, 100);
  assert.equal(state.nativeFloats.money, 50);
  assert.equal(state.resources.stones, 50);
  assert.equal(state.nativeSaveMaps.floats.money, 50);
  assert.equal(target.nativeHistoryEvents.at(-1).eventId, 59);
  assert.equal(state.nativeHistoryEvents.at(-1).eventId, 59);
  assert.deepEqual(actor.friends, [target.id]);
  assert.equal(actor.enemies.includes(target.id), false);
  assert.equal(target.enemies.includes(actor.id), false);
});

test('native event 59 fails closed when friend relationship fields are incomplete', () => {
  const state = game();
  const [actor, target] = state.disciples;
  Object.assign(actor, { fami: 4, tags: [], nativeLevelL: 1, friends: [target.id] });
  const result = gameApi.advanceNativeGuestEvent59(state, actor, () => 0);
  assert.deepEqual(result, { status: 'unknown-inputs', reason: 'actor-relationships' });
  assert.deepEqual(actor.friends, [target.id]);
  assert.deepEqual(state.nativeHistoryEvents, []);
});

test('advanceSeason dispatches native event 59 for a live person with complete eligible friendships', () => {
  const state = game();
  const [actor, target] = state.disciples;
  for (const [person, sexCode] of [[actor, 3], [target, 4]]) {
    Object.assign(person, {
      alive: true, leave: false, guest: false, isPet: false,
      nativeRelationshipsKnown: true, sexCode, nativeLevelL: 1,
      fami: person === actor ? 4 : 2, tags: [],
      par0: -1, partner0: -1, partnerId: null, masterId: -1,
      fatherId: -1, motherId: -1, enemy0: -1,
      friends: [], refriends: [], enemies: [], childrenIds: [], apprenticeIds: [],
    });
  }
  actor.friends = [target.id];
  state.resources.stones = 10_000;
  state.nativeFloats = { money: 10_000 };

  const result = advanceSeason(state, () => 0.99);
  assert.equal(result.nativeGuestEvent59Resolutions.length, 1);
  assert.equal(result.nativeGuestEvent59Resolutions[0].personId, actor.id);
  assert.equal(result.nativeGuestEvent59Resolutions[0].targetPersonId, target.id);
  assert.equal(state.nativeHistoryEvents.some((entry) => entry.eventId === 59), true);
});

test('advanceSeason exposes event 59 partial post-history RNG outcomes in its resolution summary', () => {
  const state = game();
  const [actor, target] = state.disciples;
  for (const [person, sexCode] of [[actor, 3], [target, 4]]) {
    Object.assign(person, {
      alive: true, leave: false, guest: false, isPet: false,
      nativeRelationshipsKnown: true, sexCode, nativeLevelL: 1,
      fami: person === actor ? 4 : 2, tags: [],
      par0: -1, partner0: -1, partnerId: null, masterId: -1,
      fatherId: -1, motherId: -1, enemy0: -1,
      friends: [], refriends: [], enemies: [], childrenIds: [], apprenticeIds: [],
    });
  }
  actor.friends = [target.id];
  state.resources.stones = 10_000;
  state.nativeFloats = { money: 10_000 };
  const draws = [0.99, 0.99, 0.00001, 0.5, '0.1'];

  const result = advanceSeason(state, () => draws.shift());

  assert.equal(result.nativeGuestEvent59Resolutions.length, 1);
  assert.equal(result.nativeGuestEvent59Resolutions[0].status, 'partial-posthistory-rng-unknown');
  assert.equal(result.nativeGuestEvent59Resolutions[0].becameEnemies, null);
  assert.equal(state.nativeHistoryEvents.some((entry) => entry.eventId === 59), true);
  assert.equal(actor.enemies.includes(target.id), false);
  assert.equal(target.enemies.includes(actor.id), false);
});

test('advanceSeason consumes event 59 randomness before the later automatic-recruitment gate', () => {
  const state = game();
  const [actor, target] = state.disciples;
  for (const [person, sexCode] of [[actor, 3], [target, 4]]) {
    Object.assign(person, {
      alive: true, leave: false, guest: false, isPet: false,
      nativeRelationshipsKnown: true, sexCode, nativeLevelL: 1,
      fami: person === actor ? 4 : 2, tags: [],
      par0: -1, partner0: -1, partnerId: null, masterId: -1,
      fatherId: -1, motherId: -1, enemy0: -1,
      friends: [], refriends: [], enemies: [], childrenIds: [], apprenticeIds: [],
    });
  }
  actor.friends = [target.id];
  state.resources.stones = 10_000;
  state.nativeFloats = { money: 10_000 };

  let drawIndex = 0;
  const rolls = [0.99, 0.99, 0.99, 0.00001, 0.999, 0.999, 0.999];
  const result = advanceSeason(state, () => rolls[drawIndex++] ?? 0.999);

  assert.equal(result.nativeGuestEvent59Resolutions.length, 1);
  assert.equal(result.nativeGuestEvent59Resolutions[0].targetPersonId, target.id);
  assert.equal(result.nativeAutoRecruitmentCreations.length, 0,
    'the first 1/7200 roll belongs to event 59 friend selection, not automatic recruitment');
});

test('native event 59 captures the prior root year cache before the year-boundary redate', () => {
  const state = game();
  const [actor, target] = state.disciples;
  for (const [person, sexCode] of [[actor, 3], [target, 4]]) {
    Object.assign(person, {
      alive: true, leave: false, guest: false, isPet: false,
      nativeRelationshipsKnown: true, sexCode, nativeLevelL: 1,
      fami: person === actor ? 4 : 2, tags: [],
      par0: -1, partner0: -1, partnerId: null, masterId: -1,
      fatherId: -1, motherId: -1, enemy0: -1,
      friends: [], refriends: [], enemies: [], childrenIds: [], apprenticeIds: [],
    });
    markCompleteNativeRelationships(person);
    person.fami = person === actor ? 4 : 2;
  }
  actor.friends = [target.id];
  state.seasonCount = 360;
  state.year = 11;
  state.month = 1;
  state.xun = 1;
  state.season = 0;
  state.nativeYearCache = 9;
  state.nativeSaveMaps = { ints: { time: 360, year: 10 }, floats: { money: 10_000 } };
  state.nativeFloats = state.nativeSaveMaps.floats;
  state.resources.stones = 10_000;

  const result = advanceSeason(state, () => 0.99);
  const personal = target.nativeHistoryEvents.find((event) => event.eventId === 59);
  const sect = state.nativeHistoryEvents.find((event) => event.eventId === 59);

  assert.equal(result.nativeGuestEvent59Resolutions.length, 1);
  assert.equal(personal.nativeYear, 10, 'the personal writer reads root.ints[year] before this tick calls redate');
  assert.equal(personal.nativeYearKnown, true);
  assert.deepEqual(personal.nativeInputPayload, [10, ...personal.payload]);
  assert.equal(sect.nativeYear, 10);
  assert.equal(sect.nativeYearKnown, true);
  assert.equal(state.nativeYearCache, 11, 'redate refreshes the year from time 360 after ctoday');
  assert.equal(state.nativeSaveMaps.ints.year, 11);
  assert.equal(state.nativeSaveMaps.ints.time, 361);
  assert.equal(isValidGameSave(state), true);

  const malformedYear = structuredClone(state);
  malformedYear.disciples.find((person) => person.id === target.id)
    .nativeHistoryEvents.find((event) => event.eventId === 59).nativeYear = 10.5;
  assert.equal(isValidGameSave(malformedYear), false, 'captured cached years must remain signed Int32 values');
});

test('native event 148 personal and sect history rows preserve source/candidate payload order in saves', () => {
  const state = game();
  const [source, candidate] = state.disciples;
  const payload = [148, source.id, candidate.id];
  const capturedYear = 20;
  const personalRecord = (historyPersonId) => ({
    eventId: 148,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第21年 1月上旬',
    nativeYearKnown: true,
    nativeYear: capturedYear,
    historyPersonId,
    sourcePersonId: source.id,
    candidatePersonId: candidate.id,
    payload: [...payload],
    payloadOffset: 1,
    nativeInputPayload: [capturedYear, ...payload],
  });
  source.nativeHistoryEvents = [personalRecord(source.id)];
  candidate.nativeHistoryEvents = [personalRecord(candidate.id)];
  state.nativeHistoryEvents = [{
    eventId: 148,
    relatedPersonId: source.id,
    sourcePersonId: source.id,
    candidatePersonId: candidate.id,
    payload: [...payload],
    nativeYearKnown: true,
    nativeYear: capturedYear,
    season: '第21年 1月上旬',
  }];

  assert.equal(isValidGameSave(state), true);
  const wrongSectOwner = structuredClone(state);
  wrongSectOwner.nativeHistoryEvents[0].relatedPersonId = candidate.id;
  assert.equal(isValidGameSave(wrongSectOwner), false, 'event 148 uses source then candidate in the native row');
  const wrongPersonalPayload = structuredClone(state);
  wrongPersonalPayload.disciples[0].nativeHistoryEvents[0].nativeInputPayload[2] = candidate.id;
  assert.equal(isValidGameSave(wrongPersonalPayload), false, 'personal rows must match the formatter input order');
});

test('native gold-equipment level indexes resolve the exact dns.goldequip type and ID pair', () => {
  const expected = [
    [0, 99999], [3, 99999], [4, 99999], [0, 99999], [1, 99999],
    [2, 99999], [3, 99998], [3, 99997], [1, 99998], [4, 99998],
  ];
  const expectedEffects = [
    {}, { 0: 1000 }, { 2: 500 }, { 8: 70 }, { 9: -100 }, { 10: 800 },
    { 6: 800, 7: 800 }, { 4: 400, 5: 400 }, { 0: 500, 8: 70 }, { 0: 500, 2: 500 },
  ];
  const expectedNames = [
    null, '仙靈暖玉', '混元破天劍', '清心冠', '萬鸞金衣', '乘風仙履',
    '異火靈佩', '息壤玉環', '曦光靈甲', '太一劍',
  ];
  const expectedSoulNames = [
    null, '開陽', '瑤光', '玉衡', '天權', '天璣', '天璇', '天樞', '天乙', '紫微',
  ];
  const unconstrainedConditions = {
    c0: [1, 1], c1: Array(8).fill(1), c2: Array(8).fill(1),
    c3: Array(9).fill(1), c4: Array(6).fill(1),
  };
  for (let level = 0; level < expected.length; level += 1) {
    const identity = gameApi.getNativeGoldEquipmentIdentity(level);
    assert.equal(identity.type, expected[level][0]);
    assert.equal(identity.id, expected[level][1]);
    assert.equal(identity.nameKey, expectedNames[level] ? `tianti${level}` : null);
    assert.equal(identity.name, expectedNames[level]);
    assert.equal(identity.soulNameKey, expectedSoulNames[level] ? `tiantis${level}` : null);
    assert.equal(identity.soulName, expectedSoulNames[level]);
    const payload = gameApi.getNativeGoldEquipmentKnownPayload(level);
    assert.equal(payload.type, expected[level][0]);
    assert.equal(payload.id, expected[level][1]);
    assert.equal(payload.type1, 0);
    assert.equal(payload.level, 7);
    assert.equal(payload.maker, -2);
    assert.equal(payload.nameKey, expectedNames[level] ? `tianti${level}` : null);
    assert.equal(payload.name, expectedNames[level]);
    assert.equal(payload.soulNameKey, expectedSoulNames[level] ? `tiantis${level}` : null);
    assert.equal(payload.soulName, expectedSoulNames[level]);
    assert.equal(payload.effects.length, NATIVE_EQUIPMENT_EFFECT_LENGTH);
    assert.deepEqual(payload.effects, Array.from({ length: NATIVE_EQUIPMENT_EFFECT_LENGTH }, (_, index) => expectedEffects[level][index] ?? 0));
    assert.deepEqual(payload.nativeConditions, unconstrainedConditions,
      'gold equipment inherits the all-one condition arrays from cond..ctor');
  }
  assert.equal(gameApi.getNativeGoldEquipmentIdentity(-1), null);
  assert.equal(gameApi.getNativeGoldEquipmentIdentity(10), null);
  assert.equal(gameApi.getNativeGoldEquipmentIdentity(0.5), null);
  assert.equal(gameApi.getNativeGoldEquipmentKnownPayload(-1), null);
  assert.equal(gameApi.getNativeGoldEquipmentKnownPayload(10), null);
});

test('native gold-equipment award plan follows the lvup counter range and category/id duplicate gate', () => {
  const plan = gameApi.getNativeGoldEquipmentAwardPlan;
  assert.deepEqual(plan(9), {
    counterValue: 9, effectiveCounterValue: 9, maximumLevelIndex: 0, levelIndexes: [], identities: [],
  });
  assert.deepEqual(plan(10).levelIndexes, [1]);
  assert.deepEqual(plan(29).levelIndexes, [1, 2]);
  assert.deepEqual(plan(100).levelIndexes, [1, 2, 3, 4, 5, 6, 7, 8, 9]);
  assert.deepEqual(plan(101).levelIndexes, [1, 2, 3, 4, 5, 6, 7, 8, 9]);
  assert.equal(plan(101).effectiveCounterValue, 100);
  assert.deepEqual(plan(100, [{ type: 3, id: 99999 }, { type: 0, id: 99999 }]).levelIndexes,
    [2, 4, 5, 6, 7, 8, 9], 'a matching existing category/id pair suppresses only that level index');
  assert.deepEqual(plan(100, [{ type: 3, id: 99998 }]).levelIndexes,
    [1, 2, 3, 4, 5, 7, 8, 9], 'the same ID in a different category does not suppress an award');
  assert.equal(plan(-1), null);
  assert.equal(plan(1.5), null);
  assert.equal(plan(Number.MAX_SAFE_INTEGER + 1), null);
  assert.equal(plan(10, null), null);
});

test('native tianti level-up progress caps at 100 and awards only missing milestones', () => {
  const plan = gameApi.getNativeTiantiProgressPlan;
  assert.deepEqual(plan(0, 7), {
    key: 'tianti', currentProgress: 0, progressGain: 7, progressAfterIncrement: 7,
    effectiveProgress: 7, completed: false,
    awardPlan: {
      counterValue: 7, effectiveCounterValue: 7, maximumLevelIndex: 0, levelIndexes: [], identities: [],
    },
  });
  const completion = plan(95, 7);
  assert.equal(completion.progressAfterIncrement, 102);
  assert.equal(completion.effectiveProgress, 100);
  assert.equal(completion.completed, true);
  assert.deepEqual(completion.awardPlan.levelIndexes, [1, 2, 3, 4, 5, 6, 7, 8, 9]);
  assert.deepEqual(plan(99, 13, [{ type: 3, id: 99999 }]).awardPlan.levelIndexes,
    [2, 3, 4, 5, 6, 7, 8, 9]);
  assert.equal(plan(100, 13).effectiveProgress, 100);
  assert.equal(plan(0, 6), null);
  assert.equal(plan(0, 14), null);
  assert.equal(plan(-1, 7), null);
});

test('native person.lvup stores tianti progress and gold gear with unconstrained constructor conditions', () => {
  const state = game();
  const person = state.disciples[0];
  state.nativeSaveMaps = { ints: {} };
  Object.assign(person, {
    fu: 6,
    nativeFuKnown: true,
    nativeLvupTime: 7,
    nativeOnChange: false,
    nativeLevelL: 0,
    nativeLevelS: 0,
    nativeLinggenFlags: [true, false, false, false, false, false, false, false],
    nativeEffectsKnown: true,
    nativeRelationshipsKnown: true,
    nativePartnerKnown: true,
    partnerId: null,
    exp: 1000,
  });
  markCompleteNativeRelationships(person);
  const draws = [0.25];
  const rangeCalls = [];
  const rng = () => draws.shift();
  rng.rangeInt = (minInclusive, maxExclusive) => {
    rangeCalls.push([minInclusive, maxExclusive]);
    return 12;
  };

  const result = gameApi.attemptBreakthrough(state, person.id, 0, rng, { nativeLevelUp: true });

  assert.equal(result.success, true);
  assert.equal(person.fu, 0, 'the accepted native lvup path clears _fu');
  assert.equal(person.nativeFuKnown, true);
  assert.equal(person.nativeLvupTime, 0, 'the accepted native lvup path clears lvuptime');
  assert.equal(person.nativeOnChange, true, 'the accepted native lvup path marks the person changed');
  assert.equal(result.nativeLevelUpRate.source, 'cday-matched-recalculation');
  assert.equal(result.nativeTiantiProgress.status, 'applied');
  assert.equal(result.nativeTiantiProgress.progressGain, 12,
    'tianti uses the integer Range result rather than scaling the next Random.value sample');
  assert.deepEqual(rangeCalls, [[7, 14]], 'native lvup calls Random.Range(int 7, int 14) exactly once');
  assert.deepEqual(draws, [0.25], 'the accepted-rate path does not draw again before the integer tianti Range');
  assert.equal(result.nativeOutcomeHistory.status, 'unknown-native-level-history-projection',
    'the local stage and native stage differ, so the prototype does not write a stale event-22 payload');
  assert.equal(state.nativeSaveMaps.ints.tianti, 12);
  assert.equal(result.nativeTiantiProgress.conditionPayloadStatus, 'known-unconstrained-constructor-defaults');
  assert.deepEqual(result.nativeTiantiProgress.awardedItems.map(({ name, type, nativeId }) => ({ name, type, nativeId })), [
    { name: '仙靈暖玉', type: 3, nativeId: 99999 },
  ]);
  const item = state.equipment.find(({ name }) => name === '仙靈暖玉');
  assert.equal(item.nativeOwner, -1);
  assert.equal(item.maker, -2);
  assert.equal(item.level, 7);
  assert.deepEqual(item.nativeConditions, {
    c0: [1, 1], c1: Array(8).fill(1), c2: Array(8).fill(1),
    c3: Array(9).fill(1), c4: Array(6).fill(1),
  });
  assert.deepEqual(item.nativeConditionC1, item.nativeConditions.c1);
  assert.equal(item.effects.length, 11);
  assert.equal(item.effects[0], 1000);
  const effectTotals = gameApi.getNativeEquipmentEffectTotals(person, [item]);
  assert.equal(effectTotals.conditionResults[0].result, true,
    'all-one native conditions pass person.ccond without requiring person fields');
  assert.equal(effectTotals.complete, true,
    'known linggen flags and constructor conditions make equipment effect aggregation complete');
  assert.equal(gameApi.isValidGameSave(state), true);
  const reloaded = migrateGameSave(JSON.parse(JSON.stringify(state)));
  assert.deepEqual(reloaded.equipment.find(({ name }) => name === '仙靈暖玉').nativeConditions, item.nativeConditions,
    'the local save round trip retains the recovered condition arrays');
});

test('native accepted lvup skips the rejection death gate and proceeds to tianti', () => {
  const state = game();
  const person = state.disciples[0];
  state.nativeSaveMaps = { ints: { tianti: 95 } };
  Object.assign(person, {
    realm: 2,
    layer: 1,
    nativeLevelL: 2,
    nativeLevelS: 1,
    fu: 0,
    nativeFuKnown: true,
    nativeEffectsKnown: true,
    partnerId: null,
    exp: PROTOTYPE_CONFIG.expThresholds[2],
  });
  person.effects[0][9] = 100;
  const draws = [];
  let rangeCalls = 0;
  const rng = () => {
    const draw = draws.length === 0 ? 0 : 0.25;
    draws.push(draw);
    return draw;
  };
  rng.rangeInt = () => {
    rangeCalls += 1;
    return 7;
  };

  const result = gameApi.attemptBreakthrough(state, person.id, 0, rng, {
    nativeLevelUp: true,
  });

  assert.equal(result.success, true);
  assert.equal(result.died, undefined,
    'the native death check belongs to a rejected rate roll, even when the death rate is high');
  assert.equal(result.deathRisk.status, 'skipped-native-success-path');
  assert.equal(result.nativeTiantiProgress.status, 'applied');
  assert.deepEqual(draws, [], 'accepted lvup consumes no second Random.value sample');
  assert.equal(rangeCalls, 1, 'the non-guest accepted path reaches Random.Range(7, 14)');
  assert.equal(state.nativeSaveMaps.ints.tianti, 100,
    'the native counter caps after applying the successful level-up gain');
});

test('advanceSeason queues job1dead from the current sect master after ctoday person processing', () => {
  const queueFor = (changes) => {
    const state = createGame('掌門事件排程測試');
    Object.assign(state.disciples[0], changes);
    return advanceSeason(state, () => 0.99).nativeJob1DeathCheckQueued;
  };

  assert.equal(queueFor({ alive: false }), true, 'a dead sect master queues the sentinel');
  assert.equal(queueFor({ alive: true, guest: true }), true, 'an alive guest sect master queues the sentinel');
  assert.equal(queueFor({ alive: true, leave: true }), true, 'an alive departing sect master queues the sentinel');
  assert.equal(queueFor({ alive: true }), false, 'an ordinary living sect master does not queue the sentinel');
});

test('repeated job1dead sentinels persist in FIFO prompt order', () => {
  assert.equal(queueNativeMasterDeathPrompt(null), null,
    'the startup save check is safe when no browser save exists');
  const state = createGame('掌門重複事件 FIFO 測試');
  state.disciples[0].alive = false;

  const first = advanceSeason(state, () => 0.99);
  const second = advanceSeason(state, () => 0.99);

  assert.equal(first.nativeJob1DeathCheckQueued, true);
  assert.equal(second.nativeJob1DeathCheckQueued, true);
  assert.deepEqual(state.pendingNativeMasterDeaths.map(({ eventId }) => eventId), ['job1dead', 'job1dead']);
  const promptOrders = state.pendingNativeMasterDeaths.map(({ nativePromptOrder }) => nativePromptOrder);
  assert.equal(promptOrders[1], promptOrders[0] + 1,
    'both death sentinels receive consecutive sequence positions after any earlier prompt producers');
  assert.equal(queueNativeMasterDeathPrompt(state, { dedupe: true }), state.pendingNativeMasterDeaths[0],
    'loading an already queued dead master does not add a duplicate seed event');
  assert.equal(isValidGameSave(JSON.parse(JSON.stringify(state))), true,
    'the FIFO sentinels and shared sequence survive save validation');
});

test('native tag-12 failed lvup records event 21 for non-guests and skips the guest tail', () => {
  const protectedState = game();
  const protectedPerson = protectedState.disciples[0];
  protectedState.nativeSaveMaps = { ints: { year: 12, tianti: 0 } };
  Object.assign(protectedPerson, {
    realm: 2,
    layer: 2,
    nativeLevelL: 2,
    nativeLevelS: 2,
    nativeEffectsKnown: true,
    nativeRelationshipsKnown: true,
    partnerId: null,
    tags: [12],
    exp: PROTOTYPE_CONFIG.expThresholds[2],
  });
  protectedPerson.effects[0][9] = 100;
  const protectedDraws = [];
  const protectedRangeCalls = [];
  const protectedRng = () => {
    const draw = protectedDraws.length === 0 ? 0 : 0.25;
    protectedDraws.push(draw);
    return draw;
  };
  protectedRng.rangeInt = (minInclusive, maxExclusive) => {
    protectedRangeCalls.push([minInclusive, maxExclusive]);
    return 8;
  };
  const protectedRate = gameApi.calculateNativeLevelUpSuccessRate(protectedState, protectedPerson).rate;
  const protectedResult = gameApi.attemptBreakthrough(
    protectedState, protectedPerson.id, protectedRate, protectedRng, { nativeLevelUp: true },
  );

  assert.equal(protectedResult.success, false, 'an equal native rate roll enters the rejected-rate path');
  assert.equal(protectedResult.protected, true);
  assert.equal(protectedResult.nativeOutcomeHistory.status, 'recorded-native-lvup-history');
  assert.equal(protectedResult.nativeOutcomeHistory.eventId, 21);
  assert.deepEqual(protectedPerson.nativeHistoryEvents.map(({ eventId }) => eventId), [97, 21]);
  assert.deepEqual(protectedPerson.nativeHistoryEvents.at(-1).payload, [21, 2, 3]);
  assert.deepEqual(protectedDraws, [0], 'the rejected-rate path consumes one follow-up death Random.value');
  assert.deepEqual(protectedRangeCalls, [], 'ordinary failed lvup returns before the tianti Range');

  const guestState = game();
  const guest = guestState.disciples[0];
  guestState.nativeSaveMaps = { ints: { year: 12, tianti: 20 } };
  Object.assign(guest, {
    realm: 2,
    layer: 2,
    nativeLevelL: 2,
    nativeLevelS: 2,
    nativeEffectsKnown: true,
    nativeRelationshipsKnown: true,
    partnerId: null,
    guest: true,
    exp: PROTOTYPE_CONFIG.expThresholds[2],
    tags: [12],
  });
  guest.effects[0][9] = 100;
  const guestDraws = [];
  let guestRangeCalls = 0;
  const guestRng = () => {
    guestDraws.push(0.25);
    return 0.25;
  };
  guestRng.rangeInt = () => {
    guestRangeCalls += 1;
    return 7;
  };
  const guestRate = gameApi.calculateNativeLevelUpSuccessRate(guestState, guest).rate;
  const guestResult = gameApi.attemptBreakthrough(guestState, guest.id, guestRate, guestRng, { nativeLevelUp: true });

  assert.equal(guestResult.success, false);
  assert.equal(guestResult.protected, true);
  assert.equal(guestResult.nativeOutcomeHistory.status, 'skipped-native-guest');
  assert.deepEqual(guest.nativeHistoryEvents.map(({ eventId }) => eventId), [97],
    'guest tag-12 survival skips the non-guest event-21 writer');
  assert.deepEqual(guestDraws, [0.25], 'the guest rejection path consumes its death sample before returning');
  assert.equal(guestRangeCalls, 0, 'guests skip Random.Range(7, 14)');
  assert.equal(guestState.nativeSaveMaps.ints.tianti, 20);
});

test('native lvup fails closed when its tianti integer Range draw is unavailable or invalid', () => {
  const run = (rng) => {
    const state = game();
    const person = state.disciples[0];
    const initialEquipmentCount = state.equipment.length;
    state.nativeSaveMaps = { ints: {} };
    Object.assign(person, {
      nativeLevelL: 0,
      nativeLevelS: 0,
      nativeEffectsKnown: true,
      nativeRelationshipsKnown: true,
      partnerId: null,
      exp: 1000,
    });
    const result = gameApi.attemptBreakthrough(state, person.id, 0, rng, { nativeLevelUp: true });
    return { state, result, initialEquipmentCount };
  };

  const valueOnly = [0.25, 0.5];
  const unavailable = run(() => valueOnly.shift());
  assert.equal(unavailable.result.nativeTiantiProgress.status, 'unknown-native-tianti-random-draw');
  assert.equal(unavailable.result.nativeTiantiProgress.reason, 'raw-uint32-source-unavailable');
  assert.deepEqual(valueOnly, [0.25, 0.5],
    'the caller supplied the success roll, so a missing integer Range leaves the Unity float stream untouched');
  assert.equal(unavailable.state.nativeSaveMaps.ints.tianti, undefined,
    'Random.value cannot be substituted for the missing integer Range draw');
  assert.equal(unavailable.state.equipment.length, unavailable.initialEquipmentCount,
    'unknown progress cannot award milestone equipment');

  const invalidRng = () => 0.25;
  invalidRng.rangeInt = () => 14;
  const invalid = run(invalidRng);
  assert.equal(invalid.result.nativeTiantiProgress.status, 'unknown-native-tianti-random-draw');
  assert.equal(invalid.result.nativeTiantiProgress.reason, 'range-int-result-invalid');
  assert.equal(invalid.state.nativeSaveMaps.ints.tianti, undefined);
  assert.equal(invalid.state.equipment.length, invalid.initialEquipmentCount,
    'an out-of-range result cannot award milestone equipment');
});

test('native season progression connects successful lvup results to tianti and gold rewards', () => {
  const state = game();
  const person = state.disciples[0];
  state.disciples = [person];
  const family = person.fami;
  markCompleteNativeRelationships(person);
  person.fami = family;
  state.nativeSaveMaps = { ints: {} };
  Object.assign(person, {
    nativeLevelL: 0,
    nativeLevelS: 0,
    nativeEffectsKnown: true,
    nativeRelationshipsKnown: true,
    partnerId: null,
    exp: 1000,
  });

  const rangeCalls = [];
  const rng = () => 0.5;
  rng.rangeInt = (minInclusive, maxExclusive) => {
    if (minInclusive === 7 && maxExclusive === 14) {
      rangeCalls.push([minInclusive, maxExclusive]);
      return 10;
    }
    return minInclusive;
  };
  const result = gameApi.advanceSeason(state, rng);

  assert.equal(state.nativeSaveMaps.ints.tianti, 10);
  assert.deepEqual(rangeCalls, [[7, 14]], 'the season integration preserves the native integer Range overload');
  assert.equal(result.nativeTiantiProgressions.length, 1);
  assert.equal(result.nativeTiantiProgressions[0].personId, person.id);
  assert.deepEqual(result.nativeTiantiProgressions[0].awardedItems.map(({ name }) => name), ['仙靈暖玉']);
  assert.equal(gameApi.isValidGameSave(state), true);
});

test('native equipment sale preview only quotes known unassigned equipment', () => {
  const state = game();
  const item = {
    id: 901, name: '庫房法器', level: 3, mar: false, nativeOwner: -1,
  };
  state.equipment.push(item);
  assert.deepEqual(getNativeEquipmentSalePreview(state, item.id), {
    ok: true, item, level: 3, damaged: false, amount: 100000, reason: null,
  });

  item.mar = true;
  assert.equal(getNativeEquipmentSalePreview(state, item.id).amount, 50000);
  item.nativeOwner = state.disciples[0].id;
  assert.equal(getNativeEquipmentSalePreview(state, item.id).reason, 'not-in-storage');
  item.nativeOwnerKnown = false;
  assert.equal(getNativeEquipmentSalePreview(state, item.id).reason, 'unknown-owner');
  item.nativeOwnerKnown = true;
  item.nativeOwner = -1;
  item.level = undefined;
  assert.equal(getNativeEquipmentSalePreview(state, item.id).reason, 'unknown-level');
  item.level = 8;
  assert.equal(getNativeEquipmentSalePreview(state, item.id).reason, 'unknown-level');
  item.level = 3;
  item.mar = undefined;
  assert.equal(getNativeEquipmentSalePreview(state, item.id).reason, 'unknown-condition');
  assert.equal(getNativeEquipmentSalePreview(state, 999999).reason, 'missing-equipment');
});

test('native equipment sale credits money and marks the retained item owner -2', () => {
  const state = game();
  state.resources.stones = 123;
  state.nativeFloats = { money: 123 };
  state.nativeSaveMaps = { floats: { money: 123 } };
  const item = { id: 902, name: '天階破損測試法器', level: 7, mar: true, nativeOwner: -1 };
  state.equipment.push(item);

  const result = sellNativeEquipment(state, item.id);
  assert.equal(result.ok, true);
  assert.equal(result.amount, 500000000);
  assert.equal(item.nativeOwner, -2);
  assert.equal(item.nativeOwnerKnown, true);
  assert.equal(state.equipment.includes(item), true, 'native sale preserves the equipment record');
  assert.equal(state.resources.stones, 500000123);
  assert.equal(state.nativeFloats.money, 500000123);
  assert.equal(state.nativeSaveMaps.floats.money, 500000123);
  assert.equal(getNativeEquipmentSalePreview(state, item.id).reason, 'not-in-storage');

  const repeated = sellNativeEquipment(state, item.id);
  assert.equal(repeated.ok, false);
  assert.equal(state.resources.stones, 500000123);
});

test('native championship gate and championtime countdown follow ccrect0 per-xun branches', () => {
  const eligible = game();
  for (const person of eligible.disciples) person.job = 'cultivate';
  eligible.nativeSaveMaps = { ints: { waimen: 3, championtime: 2, freeequip: 1, neimen: 0, allneimen: 1 } };
  assert.deepEqual(getNativeChallengeGateStatus(eligible), {
    championtime: 2,
    waimen: 3,
    freeequip: 1,
    neimen: 0,
    allneimen: 1,
    requiredWaimen: 3,
    outerGatePassed: true,
    cooldownReady: false,
    freeEquipmentAvailable: true,
    innerVacancyAvailable: true,
    blockedBy: 'cooldown',
    entryVisible: false,
    buttonInteractable: false,
    buttonAvailable: false,
    countdownVisible: true,
    countdownText: '2s',
  });
  advanceSeason(eligible, () => 0.5);
  assert.equal(eligible.nativeSaveMaps.ints.championtime, 1);
  assert.equal(getNativeChallengeGateStatus(eligible).buttonAvailable, true,
    'waimen >= 3, championtime <= 1, freeequip >= 1, and an inner vacancy enable the championship entry');

  const fullInnerRoster = game();
  fullInnerRoster.nativeSaveMaps = { ints: { waimen: 3, championtime: 1, freeequip: 1, neimen: 4, allneimen: 4 } };
  assert.deepEqual(
    (({ entryVisible, buttonInteractable, countdownVisible, blockedBy, innerVacancyAvailable }) => ({ entryVisible, buttonInteractable, countdownVisible, blockedBy, innerVacancyAvailable }))(getNativeChallengeGateStatus(fullInnerRoster)),
    { entryVisible: true, buttonInteractable: false, countdownVisible: false, blockedBy: 'inner-capacity', innerVacancyAvailable: false },
    'a full inner roster leaves the native entry visible but disables its button without showing cooldown text',
  );
  const blockedByInnerRoster = acceptNativeChampionshipChallenge(fullInnerRoster, 1);
  assert.equal(blockedByInnerRoster.ok, false);
  assert.match(blockedByInnerRoster.message, /內門名額已滿/);
  assert.equal(fullInnerRoster.nativeSaveMaps.ints.championtime, 1,
    'an inner-capacity rejection preserves the championship cooldown');

  const noFreeEquipment = game();
  noFreeEquipment.nativeSaveMaps = { ints: { waimen: 3, championtime: 1, freeequip: 0, neimen: 0, allneimen: 1 } };
  const noFreeEquipmentGate = getNativeChallengeGateStatus(noFreeEquipment);
  assert.equal(noFreeEquipmentGate.entryVisible, true);
  assert.equal(noFreeEquipmentGate.buttonInteractable, false);
  assert.equal(noFreeEquipmentGate.countdownVisible, false);
  assert.equal(noFreeEquipmentGate.blockedBy, 'free-equipment');

  const overCapacity = game();
  overCapacity.nativeSaveMaps = { ints: { waimen: 3, championtime: 1, freeequip: 1, neimen: 5, allneimen: 4 } };
  assert.equal(getNativeChallengeGateStatus(overCapacity).innerVacancyAvailable, false,
    'allneimen <= neimen also fails closed when the imported counters are over capacity');
  const storedPrize = { id: 901, name: '入庫測試法器', kind: '佩飾', attack: 0, hp: 0, nativeOwner: -1, nativeOwnerKnown: true, level: 2, forgeLevel: 2, mar: false };
  const damagedStoredGear = { id: 9000, name: '破損庫房法器', kind: '佩飾', attack: 0, hp: 0, nativeOwner: -1, nativeOwnerKnown: true, level: 2, forgeLevel: 2, mar: true };
  const ownedGear = { id: 902, name: '在門弟子法器', kind: '佩飾', attack: 0, hp: 0, nativeOwner: eligible.disciples[0].id, nativeOwnerKnown: true };
  const unknownGear = { id: 903, name: '來源未知法器', kind: '佩飾', attack: 0, hp: 0, nativeOwner: null, nativeOwnerKnown: false };
  const earlierCategoryPrize = { id: 9500, name: '髮冠獎品', kind: EQUIPMENT_CATEGORIES[0].name, categoryId: 0, nativeOwner: -1, nativeOwnerKnown: true, mar: false };
  const laterSameCategoryPrize = { id: 9501, name: '後入庫佩飾', kind: EQUIPMENT_CATEGORIES[3].name, categoryId: 3, nativeOwner: -1, nativeOwnerKnown: true, mar: false };
  const laterCategoryPrize = { id: 9502, name: '武器獎品', kind: EQUIPMENT_CATEGORIES[4].name, categoryId: 4, nativeOwner: -1, nativeOwnerKnown: true, mar: false };
  const invalidCategoryGear = { id: 9503, name: '不存在類別法器', kind: EQUIPMENT_CATEGORIES[4].name, categoryId: 5, nativeOwner: -1, nativeOwnerKnown: true, mar: false };
  eligible.equipment.push(storedPrize, damagedStoredGear, ownedGear, unknownGear);
  const candidates = getNativeChampionshipPrizeCandidates({
    ...eligible,
    equipment: [...eligible.equipment, laterSameCategoryPrize, laterCategoryPrize, invalidCategoryGear, earlierCategoryPrize],
  });
  assert.ok(candidates.includes(storedPrize), 'known storehouse equipment is offered as a prize candidate');
  assert.equal(candidates.includes(damagedStoredGear), false,
    'native showchampion skips storehouse equipment whose mar damage flag is true');
  assert.equal(candidates.includes(ownedGear), false, 'equipment assigned to a disciple is excluded');
  assert.equal(candidates.includes(unknownGear), false, 'equipment with unknown ownership is excluded');
  assert.equal(candidates.includes(invalidCategoryGear), false,
    'native showchampion only scans its five equip category dictionaries');
  assert.deepEqual(candidates.filter(({ id }) => [9500, 901, 9501, 9502].includes(id)).map(({ id }) => id),
    [9500, 901, 9501, 9502], 'prize rows follow category 0–4 order and preserve each category insertion order');
  const missingPrize = acceptNativeChampionshipChallenge(eligible);
  assert.equal(missingPrize.ok, false);
  assert.equal(eligible.nativeSaveMaps.ints.championtime, 1,
    'the challenge does not start without a selected storehouse prize');
  const entered = acceptNativeChampionshipChallenge(eligible, storedPrize.id, () => 0.5);
  assert.equal(entered.ok, true);
  assert.equal(entered.championtime, 360);
  assert.equal(entered.prizeEquipmentId, storedPrize.id);
  assert.ok(Number.isInteger(entered.candidateId));
  assert.equal(eligible.nativeSaveMaps.ints.championtime, 360,
    'accepting the verified championship entry applies showchampion1 reset');
  assert.equal(storedPrize.nativeOwner, -1, 'the unresolved native prize transfer is not guessed');
  const createdCandidate = eligible.disciples.find(({ id }) => id === entered.candidateId);
  assert.equal(createdCandidate.nativeChampionshipCreatorLevel, 5);
  assert.equal(createdCandidate.fami, 2);
  assert.equal(createdCandidate.age, 27);
  assert.equal(createdCandidate.nativeLevelS, 3);
  assert.equal(createdCandidate.alive, true, 'person..ctor sets _live before the contest callback');
  assert.equal(createdCandidate.nativeJob, 0, 'fresh person._job remains the zero-valued unassigned role');
  assert.equal(createdCandidate.onevent, false, 'showchampion1 does not schedule a person event');
  assert.equal(eligible.pendingNativeChampionships[0].candidateId, entered.candidateId);
  assert.equal(eligible.equipment.some((item) => item.id === createdCandidate.equipmentIds.find(Number.isInteger)
    && item.level === 2 && item.nativeOwner === -1), true);
  assert.equal(isValidGameSave(eligible), true, 'the pending candidate and generated prize-level equipment survive save validation');

  const locked = game();
  locked.nativeSaveMaps = { ints: { waimen: 2, championtime: 12 } };
  const rejectedEntry = acceptNativeChampionshipChallenge(locked);
  assert.equal(rejectedEntry.ok, false);
  assert.equal(locked.nativeSaveMaps.ints.championtime, 12,
    'a locked championship entry does not modify the cooldown');

  const hunt = game();
  for (const person of hunt.disciples) person.job = 'cultivate';
  hunt.nativeSaveMaps = { ints: { waimen: 2, championtime: 360 } };
  const started = fight(hunt, 'target-0', [1, 2, 3, 4], () => 0.5);
  assert.equal(started.ok, true,
    'demon-hunt launch does not depend on the separate championship entry gate');
  assert.equal(hunt.nativeSaveMaps.ints.championtime, 360,
    'launching demon-hunt combat leaves the championship countdown untouched');

  const belowMinimum = game();
  belowMinimum.nativeSaveMaps = { ints: { waimen: 2, championtime: 1 } };
  advanceSeason(belowMinimum, () => 0.5);
  assert.equal(belowMinimum.nativeSaveMaps.ints.championtime, 1,
    'waimen < 3 skips the native low-value guard, but the post-decrement floor still writes 1');
  advanceSeason(belowMinimum, () => 0.5);
  assert.equal(belowMinimum.nativeSaveMaps.ints.championtime, 1);
  assert.equal(getNativeChallengeGateStatus(belowMinimum).buttonAvailable, false);

  const heldAtOne = game();
  heldAtOne.nativeSaveMaps = { ints: { waimen: 3, championtime: 1, freeequip: 1, neimen: 0, allneimen: 1 } };
  advanceSeason(heldAtOne, () => 0.5);
  assert.equal(heldAtOne.nativeSaveMaps.ints.championtime, 1,
    'when waimen >= 3, ccrect0 holds championtime at the ready value 1');
});

test('native freeequip recount counts undamaged equipment across all five categories', () => {
  const state = game();
  state.nativeSaveMaps = { ints: { freeequip: 99 } };
  state.nativeImportMetadata = { equipmentCollectionKnown: true };
  state.equipment = [
    { id: 1, categoryId: 0, mar: false, nativeOwner: 0 },
    { id: 2, categoryId: 1, mar: true, nativeOwner: -1 },
    { id: 3, categoryId: 2, mar: false, nativeOwner: -1 },
    { id: 4, categoryId: 3, mar: false, nativeOwner: -2 },
    { id: 5, categoryId: 4, mar: true, nativeOwner: 1 },
  ];
  assert.equal(refreshNativeFreeEquipmentCount(state), 3,
    'the native counter counts mar=false across categories regardless of owner');
  assert.equal(state.nativeSaveMaps.ints.freeequip, 3);

  const xunState = game();
  xunState.nativeSaveMaps = { ints: { waimen: 3, championtime: 1, freeequip: 99 } };
  xunState.nativeImportMetadata = { equipmentCollectionKnown: true };
  xunState.equipment = state.equipment.map((item) => ({ ...item }));
  advanceSeason(xunState, () => 0.5);
  assert.equal(xunState.nativeSaveMaps.ints.freeequip, 3,
    'the native-map xun refresh writes the recount after person processing');

  state.nativeSaveMaps.ints.freeequip = 99;
  state.equipment[0].nativeMarKnown = false;
  assert.equal(refreshNativeFreeEquipmentCount(state), null,
    'an equipment row with an explicitly unknown native mar flag prevents a guessed recount');
  assert.equal(state.nativeSaveMaps.ints.freeequip, 99);

  state.nativeImportMetadata.equipmentCollectionKnown = false;
  assert.equal(refreshNativeFreeEquipmentCount(state), null,
    'an incomplete imported collection preserves the previously saved native counter');
  assert.equal(state.nativeSaveMaps.ints.freeequip, 99);
});

test('championship master eligibility uses the strict candidate age and live apprentice cap gates', () => {
  const state = game();
  const [master, liveApprentice, departedApprentice] = state.disciples;
  state.disciples = [master, liveApprentice, departedApprentice];
  Object.assign(master, {
    alive: true, guest: false, leave: false, onevent: false, isPet: false,
    nativeLevelL: 2, nativeRelationshipsKnown: true,
    apprenticeIds: [liveApprentice.id, departedApprentice.id],
  });
  Object.assign(liveApprentice, {
    alive: true, guest: false, leave: false, onevent: false, isPet: false,
    nativeLevelL: 0, nativeRelationshipsKnown: true, apprenticeIds: [],
  });
  Object.assign(departedApprentice, { alive: false, guest: false, leave: false, onevent: false, isPet: false });
  const candidate = { id: 99, age: 15 };

  const underAge = getNativeChampionshipMasterEligibility(state, { ...candidate, age: 14 });
  assert.equal(underAge.status, 'candidate-age-ineligible', 'the chooser requires age > 14');
  assert.deepEqual(underAge.candidates, []);
  assert.equal(getNativeChampionshipMasterEligibility(state, { ...candidate, nativeAgeKnown: false }).status,
    'unknown-candidate-age', 'an explicit unknown-age marker prevents the candidate from passing the age gate');

  const hasVacancy = getNativeChampionshipMasterEligibility(state, candidate);
  assert.equal(hasVacancy.status, 'known');
  assert.deepEqual(hasVacancy.candidates, [{
    id: master.id,
    name: master.name,
    nativeLevelL: 2,
    liveApprenticeCount: 1,
    apprenticeLimit: 2,
    remainingSlots: 1,
  }], 'only live apprentices count against the exact level-L cap');
  assert.equal(hasVacancy.rosterEnumeration, 'setjobbts-filter-not-fully-reconstructed');

  master.nativeAgeKnown = false;
  const unknownMasterAge = getNativeChampionshipMasterEligibility(state, candidate);
  assert.deepEqual(unknownMasterAge.unresolvedMasterIds, [{ id: master.id, reason: 'unknown-master-age' }],
    'a potentially eligible master with explicitly unknown age remains unresolved');
  delete master.nativeAgeKnown;

  master.nativeLevelL = 1;
  assert.deepEqual(getNativeChampionshipMasterEligibility(state, candidate).candidates, [],
    'the comparison is strict: one live apprentice at a level-1 cap of one leaves no vacancy');

  master.nativeLevelL = 2;
  master.nativeRelationshipsKnown = false;
  master.nativeApprenticesKnown = false;
  const unknownRoster = getNativeChampionshipMasterEligibility(state, candidate);
  assert.equal(unknownRoster.status, 'partial-master-roster');
  assert.deepEqual(unknownRoster.unresolvedMasterIds, [{ id: master.id, reason: 'unknown-apprentice-roster' }],
    'missing native relationship data stays unresolved instead of inventing an empty roster');
});

test('championship candidate uses the recovered creator, family, equipment, age, and level_s branches', () => {
  const state = game();
  const [master] = state.disciples;
  Object.assign(master, {
    alive: true, guest: false, leave: false, onevent: false, isPet: false,
    nativeLevelL: 2, nativeRelationshipsKnown: true, apprenticeIds: [],
    friends: [], refriends: [], enemies: [], childrenIds: [],
  });
  markCompleteNativeRelationships(master);
  const prize = { id: 910, name: '大比階級法器', kind: '佩飾', attack: 0, hp: 0, level: 6, forgeLevel: 6, nativeOwner: -1, nativeOwnerKnown: true, mar: false };
  state.equipment.push(prize);

  const generated = createNativeChampionshipCandidate(state, prize.id, () => 0.5);
  assert.equal(generated.status, 'partial-candidate-created');
  assert.equal(generated.prizeLevel, 6);
  assert.equal(generated.candidate.nativeChampionshipCreatorLevel, 1,
    'root.creatperson receives 7 - prize.level');
  assert.equal(generated.candidate.sexCode, 3, 'a Random.value of 0.5 selects type 3');
  assert.equal(generated.candidate.age, 27, 'Random.Range(15,40) uses an exclusive upper bound');
  assert.equal(generated.candidate.fami, 2, 'the loaded second family threshold always chooses family 2');
  assert.equal(generated.candidate.nativeChampionshipBonusTag5Applied, false);
  assert.equal(generated.equipment.level, 6, 'the second createquip call uses the selected prize level');
  assert.equal(generated.equipment.nativeOwner, -1);
  assert.equal(generated.candidate.nativeLevelS, 3, 'the truncated 0.0–7.99 range gives an ordinary level from 0 through 7');
  assert.equal(generated.candidate.alive, true, 'person..ctor explicitly initializes _live to true');
  assert.equal(generated.candidate.nativeJob, 0, 'person._job remains zero through candidate generation');
  assert.equal(generated.candidate.onevent, false, 'no candidate-generation path writes onevent');
  assert.equal(generated.candidate.guest, false, 'the fresh constructor leaves _guest zero-initialized');
  assert.equal(generated.candidate.eventNum, -1, 'person..ctor retains its eventnum sentinel until a creator schedules an event');
  assert.notEqual(generated.candidate.nativeFaceSaveQueued, true,
    'showchampion1 creates the candidate before the later dischampion saveface call');
  assert.equal(generated.unityRngParity, false);
  assert.equal(getNativeChampionshipMasterEligibility(state, generated.candidate).candidates[0].id, master.id);

  const selection = setNativeChampionshipMasterSelection(state, generated.candidate.id, master.id);
  assert.deepEqual({ ok: selection.ok, status: selection.status, candidateId: selection.candidateId, masterId: selection.masterId }, {
    ok: true, status: 'master-selected', candidateId: generated.candidate.id, masterId: master.id,
  });
  assert.equal(generated.candidate.masterId, master.id);
  assert.notEqual(generated.candidate.nativeFaceSaveQueued, true,
    'selecting a master does not itself call dischampion or queue the face');
  assert.equal(state.pendingNativeChampionships[0].selectionCoverage, 'direct-dischoosemaster-field-write-at-person-plus-0x98');
  assert.equal(isValidGameSave(state), true, 'the direct selected-master field write remains serializable');
});

test('championship candidate follows creatperson linggen, lgs, and tag random draw order', () => {
  const state = game();
  const prize = { id: 919, name: '亂數順序法器', kind: '佩飾', attack: 0, hp: 0, level: 6, forgeLevel: 6, nativeOwner: -1, nativeOwnerKnown: true, mar: false };
  state.equipment.push(prize);
  let drawIndex = 0;
  const generated = createNativeChampionshipCandidate(state, prize.id, () => {
    const index = drawIndex++;
    if (index === 21) return 0;    // weighted scalar linggen selects creator level 1
    if (index === 22) return 0.5;  // ordinary lgs start range selects index 2
    if (index === 23) return 0;    // first tag draw admits tag 0
    return 0.5;
  });

  assert.equal(generated.status, 'partial-candidate-created');
  assert.equal(generated.candidate.linggenId, 1,
    'the scalar linggen draw follows the type, 18 appearance, and two name draws');
  assert.deepEqual(generated.candidate.nativeLinggenFlags, [false, false, true, false, false, false, false, false],
    'lgs composition consumes the next draw after scalar linggen');
  assert.deepEqual(generated.candidate.tags, [0],
    'the random-tag loop starts after scalar linggen selection and lgs composition');
});

test('showchampion keeps creator-time book effects after its later slot-four equip', () => {
  const state = game();
  state.nativeBookCollectionKnown = true;
  const condition = {
    c0: Array(2).fill(1), c1: Array(8).fill(1), c2: Array(8).fill(1),
    c3: Array(9).fill(1), c4: Array(6).fill(1),
  };
  condition.c4[5] = 2;
  const effect = Array(NATIVE_PERSON_EFFECT_LENGTH).fill(0);
  effect[0] = 12;
  state.techniques[0].nativeBookRecord = { cond: condition, effect };
  const prize = {
    id: 929, name: '第五格測試法器', kind: '佩飾', categoryId: 3,
    attack: 0, hp: 0, level: 6, forgeLevel: 6, nativeOwner: -1, nativeOwnerKnown: true, mar: false,
  };
  state.equipment.push(prize);
  const rng = () => 0.5;
  rng.rangeFloat = (_min, max) => max;

  const generated = createNativeChampionshipCandidate(state, prize.id, rng);

  assert.equal(generated.equipment.categoryId, 4);
  assert.equal(generated.equipment.nativeType1, 5);
  assert.equal(generated.candidate.equipmentIds[4], generated.equipment.id);
  assert.equal(generated.candidate.effects[0][0], 0,
    'addbookeff ran with an empty slot four, and the later setequip does not call it again');
  assert.equal(generated.candidate.effects[1][0], 0,
    'the equipment refresh still runs after the generated item is equipped');
});

test('championship decision callbacks apply verified prize writes and preserve unresolved outcomes', () => {
  const state = game();
  const [master] = state.disciples;
  Object.assign(master, {
    alive: true, guest: false, leave: false, onevent: false, isPet: false,
    nativeLevelL: 2, nativeRelationshipsKnown: true, apprenticeIds: [],
  });
  markCompleteNativeRelationships(master);
  const prize = { id: 911, name: '甄選回呼測試法器', kind: '佩飾', attack: 0, hp: 0, level: 2, forgeLevel: 2, nativeOwner: -1, nativeOwnerKnown: true, mar: false };
  state.equipment.push(prize);

  const noMaster = createNativeChampionshipCandidate(state, prize.id, () => 0.5);
  const candidate = noMaster.candidate;
  const accepted = resolveNativeChampionshipDecision(state, candidate.id, 'no-master');
  assert.equal(accepted.status, 'decision-resolved-with-partial-native-effects');
  assert.equal(noMaster.event.stage, 'resolved-partial');
  assert.equal(noMaster.event.decision, 'no-master');
  assert.equal(noMaster.event.mainLoopRestored, true);
  assert.equal(gameApi.hasPendingNativeChampionship(state), false,
    'the resolved partial record no longer blocks normal gameplay progression');
  assert.equal(candidate.masterId, -1, 'confirming the prompt records the decision without fabricating a master');
  assert.equal(candidate.alive, true, 'the no-master callback preserves the constructor live flag');
  assert.equal(candidate.onevent, false, 'the callback does not invent a person event state');
  assert.equal(candidate.nativeFaceSaveQueued, true,
    'confirming the no-master callback reaches the shared dischampion savenewface call');
  assert.equal(noMaster.event.faceSaveQueueCoverage, 'verified-root-dischampion-savenewface-callsite');
  assert.equal(accepted.noMasterHistory.status, 'event15-applied');
  assert.deepEqual(accepted.noMasterHistory.eventIds, [15]);
  assert.deepEqual(accepted.noMasterHistory.event15Payload, [15]);
  assert.deepEqual(state.nativeHistoryEvents.slice(-1).map(({ eventId, payload }) => ({ eventId, payload })), [
    { eventId: 15, payload: [15] },
  ]);
  assert.equal(noMaster.event.historySettlementStatus, 'event15-applied');
  assert.equal(accepted.itemToHome, null, 'the native -1 master branch skips the itemtohome call');
  assert.equal(noMaster.equipment.nativeOwner, -1, 'the no-master branch leaves candidate equipment ownership unresolved');
  assert.equal(accepted.prizeSettlement.status, 'prize-owner-set-to-minus-two');
  assert.equal(prize.nativeOwner, -2, 'the no-master branch removes the selected prize from storage with owner -2');
  assert.equal(noMaster.event.prizeSettlementStatus, 'prize-owner-set-to-minus-two');
  assert.deepEqual(master.apprenticeIds, [], 'the no-master route does not append the candidate to any master');
  assert.equal(resolveNativeChampionshipDecision(state, candidate.id, 'no-master').status, 'decision-already-recorded');
  assert.equal(setNativeChampionshipMasterSelection(state, candidate.id, master.id).status, 'decision-already-recorded');
  assert.equal(isValidGameSave(state), true, 'the resolved partial callback state survives save validation');
  const invalidRawHistory = structuredClone(state);
  invalidRawHistory.nativeHistoryEvents.at(-1).payload.push(0);
  assert.equal(isValidGameSave(invalidRawHistory), false,
    'event 15 accepts only its verified single-field payload');
  const nextPrize = { ...prize, id: 913, nativeOwner: -1, nativeOwnerKnown: true };
  state.equipment.push(nextPrize);
  const nextCandidate = createNativeChampionshipCandidate(state, nextPrize.id, () => 0.5);
  assert.equal(nextCandidate.status, 'partial-candidate-created',
    'a completed callback no longer blocks a later candidate generation');
  assert.equal(state.pendingNativeChampionships.length, 1,
    'the newest active decision replaces the previous terminal record');
  assert.equal(state.pendingNativeChampionships[0].candidateId, nextCandidate.candidate.id);

  const withMaster = game();
  const [eligibleMaster] = withMaster.disciples;
  Object.assign(eligibleMaster, {
    alive: true, guest: false, leave: false, onevent: false, isPet: false,
    nativeLevelL: 1, nativeRelationshipsKnown: true, apprenticeIds: [],
  });
  markCompleteNativeRelationships(eligibleMaster);
  const secondPrize = { ...prize, id: 912, nativeOwner: -1, nativeOwnerKnown: true };
  withMaster.equipment.push(secondPrize);
  const generated = createNativeChampionshipCandidate(withMaster, secondPrize.id, () => 0.5);
  assert.equal(generated.candidate.nativeWork.length, 8,
    'person..ctor allocates an eight-entry _work vector before root.dischampion calls cday');
  assert.deepEqual(generated.candidate.nativeWork, Array(8).fill(0));
  assert.equal(setNativeChampionshipMasterSelection(withMaster, generated.candidate.id, eligibleMaster.id).ok, true);
  generated.candidate.nativeAgeKnown = false;
  const unknownAgeCandidateState = structuredClone(withMaster);
  const unknownAgeDecision = resolveNativeChampionshipDecision(
    withMaster, generated.candidate.id, 'master-selected',
  );
  assert.equal(unknownAgeDecision.status, 'master-no-longer-eligible',
    'championship confirmation rechecks a candidate age that became explicitly unknown');
  assert.deepEqual(withMaster, unknownAgeCandidateState,
    'an incomplete-age championship candidate does not queue a face, append history, or settle equipment');
  delete generated.candidate.nativeAgeKnown;
  const masterDecision = resolveNativeChampionshipDecision(withMaster, generated.candidate.id, 'master-selected');
  assert.equal(masterDecision.ok, true);
  assert.equal(generated.candidate.nativeFaceSaveQueued, true,
    'the selected-master callback reaches the same dischampion savenewface call');
  assert.equal(masterDecision.status, 'decision-resolved-with-partial-native-effects');
  assert.deepEqual(masterDecision.masterApprenticeAppend, {
    status: 'appended', masterId: eligibleMaster.id, apprenticeId: generated.candidate.id,
  });
  assert.deepEqual(eligibleMaster.apprenticeIds, [generated.candidate.id],
    'the selected-master route directly appends the candidate ID to person.apprentices');
  assert.equal(generated.event.masterApprenticeAppendStatus, 'appended');
  const futureMasterEligibility = getNativeChampionshipMasterEligibility(withMaster, { id: -999, age: 30 });
  assert.equal(futureMasterEligibility.candidates.some(({ id }) => id === eligibleMaster.id), false,
    'a level-1 master at the one-apprentice cap is excluded after the candidate is appended');
  assert.equal(generated.event.stage, 'resolved-partial');
  assert.equal(generated.event.mainLoopRestored, true);
  assert.equal(gameApi.hasPendingNativeChampionship(withMaster), false);
  assert.equal(masterDecision.itemToHome.status, 'applied');
  assert.deepEqual(masterDecision.itemToHome.equipmentIds, [generated.equipment.id]);
  assert.equal(masterDecision.masterHistory.status, 'applied');
  assert.deepEqual(masterDecision.masterHistory.eventIds, [14, 16]);
  assert.deepEqual(generated.candidate.nativeHistoryEvents.at(-1).payload, [14, 3, secondPrize.id, eligibleMaster.id, generated.candidate.age]);
  assert.deepEqual(eligibleMaster.nativeHistoryEvents.at(-1).payload, [15, generated.candidate.id]);
  assert.deepEqual(withMaster.nativeHistoryEvents.slice(-2).map(({ eventId, payload }) => ({ eventId, payload })), [
    { eventId: 14, payload: [14, generated.candidate.id, eligibleMaster.id] },
    { eventId: 16, payload: [16, eligibleMaster.id, generated.candidate.id] },
  ]);
  assert.equal(generated.candidate.nativeHistoryEvents.at(-1).nativeInputPayload[1], 14);
  assert.equal(eligibleMaster.nativeHistoryEvents.at(-1).nativeInputPayload[1], 15);
  assert.equal(generated.event.historySettlementStatus, 'applied');
  assert.equal(generated.equipment.nativeOwner, generated.candidate.id,
    'the selected-master fallthrough applies the verified person.itemtohome ownership write');
  assert.equal(masterDecision.prizeSettlement.status, 'prize-awarded-and-equipped');
  assert.equal(masterDecision.prizeSettlement.slot, 3);
  assert.equal(generated.candidate.equipmentIds[3], secondPrize.id,
    'person.setequip writes the selected prize into the matching category slot');
  assert.equal(secondPrize.nativeOwner, generated.candidate.id,
    'the selected-master route transfers the prize owner to the candidate');
  assert.equal(generated.equipment.nativeOwner, generated.candidate.id,
    'replacing an equipped slot does not release the prior item after itemtohome');
  assert.equal(generated.event.decision, 'master-selected');
  assert.equal(generated.event.itemToHomeStatus, 'applied');
  assert.deepEqual(generated.event.itemToHomeEquipmentIds, [generated.equipment.id]);
  assert.equal(generated.event.prizeSettlementStatus, 'prize-awarded-and-equipped');
  assert.equal(generated.event.prizeSettlementSlot, 3);
  assert.equal(masterDecision.cdayRefresh.status, 'partial-cache-refresh');
  assert.deepEqual(masterDecision.cdayRefresh.workRates.map(({ workType }) => workType), [2, 3, 4, 5, 6]);
  assert.equal(masterDecision.cdayRefresh.experienceSpeed.status, 'unknown-native-experience-inputs',
    'the candidate lacks verified effect, relationship, or root inputs for the cday experience formula');
  assert.equal('value' in masterDecision.cdayRefresh.experienceSpeed, false,
    'the partial candidate does not receive a guessed experience rate');
  assert.equal(masterDecision.cdayRefresh.levelUpDeathRate.staticFuEffect, -1,
    'dns.cctor initializes the adjacent dns.fueffect field to -1');
  assert.equal(generated.candidate.nativeLvupdrate, masterDecision.cdayRefresh.levelUpDeathRate.value);
  assert.equal(generated.candidate.nativeLvupdrateKnown, false,
    'the cday-derived value remains estimated while the runtime fueffect is unverified');
  assert.equal(masterDecision.cdayRefresh.levelUpDeathRate.runtimeFuEffectVerified, false,
    'the static initializer is pinned, while runtime mutation has not been observed');
  assert.equal(masterDecision.cdayRefresh.levelUpSuccessRate.status, 'calculated',
    'the constructor-backed candidate has enough local values to calculate an estimated rate');
  assert.equal(masterDecision.cdayRefresh.levelUpSuccessRate.estimated, true,
    'the partial creator provenance keeps the calculated success rate estimated');
  assert.equal(masterDecision.cdayRefresh.levelUpSuccessRate.value, generated.candidate.nativeLvupsrate);
  assert.equal(generated.candidate.nativeLvupsrateKnown, false,
    'the estimated cday success rate is not a confirmed native archive value');
  assert.deepEqual(masterDecision.cdayRefresh.attack, {
    status: 'refreshed',
    current: generated.candidate.attack,
    maximum: generated.candidate.maxAttack,
    bornReset: true,
    estimated: true,
  });
  assert.equal(generated.candidate.nativeBorn, false,
    'person.cday clears born after copying the recalculated native max attack');
  assert.equal(generated.candidate.attack, generated.candidate.maxAttack);
  assert.equal(generated.candidate.nativeOnChange, true);
  assert.equal(generated.candidate.nativeMaxAttackEstimated, true,
    'candidate effect-vector aggregation remains partial');
  assert.equal(generated.candidate.realm, 0,
    'showchampion1 calls set_level_l(0) after creator-level fields are generated');
  assert.equal(generated.candidate.nativeLevelL, 0,
    'the candidate keeps the native level written by showchampion1');
  assert.notEqual(generated.candidate.nativeChampionshipCreatorLevel, generated.candidate.realm,
    'the creator level is only a creatperson generation argument');
  assert.equal(generated.candidate.maxAttack, calculateNativeMaxAttack({
    ...generated.candidate,
    realm: generated.candidate.nativeLevelL,
    layer: generated.candidate.nativeLevelS,
    nativeLevelL: undefined,
    nativeLevelS: undefined,
  }, withMaster.rootEffect), 'the cday result follows baseatk[_level_l][_level_s]');
  assert.equal(generated.candidate.nativeWorkProjectionStatus, 'partial-cday-refresh');
  assert.equal(calculateNativeExplorationEfficiency(withMaster, generated.candidate).estimated, true,
    'cached prototype cday rates retain their partial provenance');
  assert.equal(masterDecision.cdayRefresh.nativeLinggenWork.status, 'updated');
  assert.equal(masterDecision.cdayRefresh.nativeLinggenWork.candidateInputsPartial, true);
  assert.equal(isValidGameSave(withMaster), true);
  const reloadedSelectedMaster = JSON.parse(JSON.stringify(withMaster));
  assert.equal(isValidGameSave(reloadedSelectedMaster), true,
    'the appended apprentice relationship remains valid after JSON save/load');
  assert.deepEqual(
    reloadedSelectedMaster.disciples.find(({ id }) => id === eligibleMaster.id).apprenticeIds,
    [generated.candidate.id],
  );
  const invalidAttackProvenance = structuredClone(withMaster);
  invalidAttackProvenance.disciples.find(({ id }) => id === generated.candidate.id).nativeMaxAttackEstimated = 'maybe';
  assert.equal(isValidGameSave(invalidAttackProvenance), false,
    'the estimated maximum-attack provenance flag must remain boolean in saves');
});

test('championship callback rejects a selected master whose apprentice completeness became unknown', () => {
  const state = game();
  const [master] = state.disciples;
  Object.assign(master, {
    alive: true, guest: false, leave: false, onevent: false, isPet: false,
    nativeLevelL: 1, nativeRelationshipsKnown: true, nativeApprenticesKnown: true, apprenticeIds: [],
  });
  const prize = {
    id: 918, name: '未知徒弟名單測試法器', kind: '佩飾', attack: 0, hp: 0,
    level: 2, forgeLevel: 2, nativeOwner: -1, nativeOwnerKnown: true, mar: false,
  };
  state.equipment.push(prize);
  const generated = createNativeChampionshipCandidate(state, prize.id, () => 0.5);

  assert.equal(setNativeChampionshipMasterSelection(state, generated.candidate.id, master.id).ok, true);
  master.nativeRelationshipsKnown = false;
  master.nativeApprenticesKnown = false;
  master.nativeImportedRecord = { id: master.id, apprentices: ['malformed'] };
  const apprenticeIdsBefore = structuredClone(master.apprenticeIds);

  const decision = resolveNativeChampionshipDecision(state, generated.candidate.id, 'master-selected');

  assert.equal(decision.ok, false);
  assert.equal(decision.status, 'master-no-longer-eligible');
  assert.deepEqual(master.apprenticeIds, apprenticeIdsBefore,
    'the callback must not append into a filtered projection of an incomplete imported list');
  assert.equal(generated.event.stage, 'master-selected',
    'the rejected callback remains pending until its master inputs become known');
  assert.notEqual(generated.candidate.nativeFaceSaveQueued, true,
    'the rejected callback does not enter the confirmation writes');
});

test('person.addday maps soul tables and records the recovered fifth-slot consumer', () => {
  const evidence = nativeEquipmentSoulProgressionEvidence.person_addday_equipment_soul_progression;
  assert.equal(evidence.method, 'person.addday()');
  assert.equal(evidence.slot_index, 4);
  assert.equal(evidence.native_gate, 'non-guest person; equip[4] exists; equipment.level >= 6; equipment.soulb == false');
  assert.equal(evidence.per_call_update, 'equipment.soul += dns.lv_soul[person._level_l]');
  assert.equal(evidence.completion_gate, 'updated equipment.soul >= dns.soul[equipment.level]');
  assert.equal(evidence.completion_write, 'equipment.soulb = true');
  assert.deepEqual(evidence.tables.soul.values, NATIVE_STATIC_FIELD_CANDIDATES.arrays.soul.values);
  assert.deepEqual(evidence.tables.lv_soul.values, NATIVE_STATIC_FIELD_CANDIDATES.arrays.lv_soul.values);
  assert.equal(evidence.verified_instructions['0x00b0d500'], 'ADD W9, W9, W22');
  assert.equal(evidence.verified_instructions['0x00b0d528'], 'CMP W9, W8');
  const refresh = evidence.completion_branch.equipment_panel_refresh;
  assert.equal(refresh.method, 'root.flashequipbt(type, num)');
  assert.deepEqual(refresh.arguments, { type: 4, num: 'equipment.id at +0x10' });
  assert.equal(refresh.instructions.at(-1), '0x00B0D6AC');
  assert.match(nativeEquipmentSoulProgressionEvidence.prototype.runtime_behavior, /^PARTIALLY_MODELED/);
});

test('dns.randomsoulface maps its selector code separately from the category-indexed save queue', () => {
  assert.equal(nativeEquipmentSoulFaceEvidence.status, 'PASS_HASH_PINNED_SOUL_FACE_GENERATION_AND_QUEUE');
  assert.equal(nativeEquipmentSoulFaceEvidence.dns_randomsoulface.result_vector.type, 'Int32[22]');
  assert.equal(nativeEquipmentSoulFaceEvidence.dns_randomsoulface.result_vector.equipment_id_index, 0);
  assert.deepEqual(nativeEquipmentSoulFaceEvidence.dns_randomsoulface.table_draws.map(({ table, output_index }) => [table, output_index]), [
    ['c_bodyn', 2], ['c_bhairn', 7], ['c_fhairn', 8], ['c_brown', 4], ['c_eyen', 5], ['c_moun', 6],
  ]);
  assert.equal(nativeEquipmentSoulFaceEvidence.person_addday_completion.equipment_id_source, 'equip.id at +0x10 (prototype nativeId when present)');
  assert.equal(nativeEquipmentSoulFaceEvidence.person_addday_completion.save_queue_category_source, 'equip.type at +0x2C');
  assert.equal(nativeEquipmentSoulFaceEvidence.native_save_queue.target_collection, 'dns.saveequipsface[equip.type]');
  assert.equal(nativeEquipmentSoulFaceEvidence.runtime_face_dictionary.target_collection, 'dns.equipsface[equip.type][equip.id]');
  assert.match(nativeEquipmentSoulFaceEvidence.native_save_queue.behavior, /JsonUtility\.ToJson/);
  assert.deepEqual(nativeEquipmentSoulFaceEvidence.dns_randomsoulface.fixed_vector_values, {
    index_3: 1,
    index_9: -1,
    indices_10_11_raw_int32: [0x52800028, 0x3937a6c8],
    indices_10_11_literal_va: '0x00F6E698',
    index_12: 140,
    indices_16_17: [0, 0],
    index_18: 190,
    other_unwritten_slots_default_to_zero: [13, 14, 15, 19, 20, 21],
  }, 'saved soul-face vectors keep the recovered fixed native layout');
  assert.deepEqual(nativeEquipmentSoulFaceEvidence.equipment_detail_renderer_bridge.call_arguments, { age: 100, fami: 1 });
  assert.equal(nativeEquipmentSoulFaceEvidence.equipment_detail_renderer_bridge.addface_target_va, '0x00B38374');
  const rendererSlot9 = nativeEquipmentSoulFaceEvidence.equipment_detail_renderer_bridge.native_renderer_slot9_guard;
  assert.equal(rendererSlot9.method, 'faceCamera+<creatface>d__46.MoveNext()');
  assert.equal(rendererSlot9.vector_slot, 9);
  assert.deepEqual(rendererSlot9.branch, { address: '0x00B39B08', target: '0x00B39BA8' });
  assert.equal(rendererSlot9.cloth_material_field, 'faceCamera.clothm at +0x38');
  assert.match(rendererSlot9.behavior, /slot 9 is -1.*skips.*cloth material parameters/);
  const rendererSpriteGuard = nativeEquipmentSoulFaceEvidence.equipment_detail_renderer_bridge.native_renderer_slot9_sprite_guard;
  assert.deepEqual(rendererSpriteGuard.branch, { address: '0x00B3AEE4', target: '0x00B3B020' });
  assert.equal(rendererSpriteGuard.sprite_setter_va, '0x016F952C');
  assert.match(rendererSpriteGuard.behavior, /bypasses the clothing sprite override.*does not itself hide or clear clothRenderer.*c4_cloth8/);
  assert.match(rendererSpriteGuard.sentinel_tail, /does not call SpriteRenderer\.set_sprite or disable clothRenderer.*enabled cloth renderer with c4_cloth8/);
  assert.equal(nativeEquipmentSoulFaceEvidence.equipment_detail_renderer_bridge.native_face_assets.prefab_default_cloth.sprite, 'c4_cloth8');
  assert.match(nativeEquipmentSoulFaceEvidence.equipment_detail_renderer_bridge.slot_9_minus_one_handling, /starts with enabled c4_cloth8.*preview uses that evidence-backed default/);
  assert.ok(nativeEquipmentSoulFaceEvidence.known_limits.some((limit) => limit.includes('original-app pixel/layout parity')));
});

test('person.addday advances fifth-slot soul and triples native equipment effects once at threshold', () => {
  const state = game();
  const person = state.disciples[0];
  person.nativeLevelL = 0;
  const effects = Array(NATIVE_EQUIPMENT_EFFECT_LENGTH).fill(0);
  effects[10] = 2.5;
  const item = addNativeSoulTestGear(state, person, { soul: 119_999, effects, nativeId: 42004 });
  let randomDraws = 0;

  const result = gameApi.advanceNativeEquipmentSoulProgression(state, person, () => {
    randomDraws += 1;
    return 0.51;
  });

  assert.equal(result.status, 'awakened');
  assert.equal(result.previousSoul, 119_999);
  assert.equal(result.gain, 1);
  assert.equal(result.soul, 120_000);
  assert.equal(result.selectorEventCode, 4, 'native selector chooses 4 only when Unity Random.value > 0.5');
  assert.equal(result.historyEventId, 33);
  assert.deepEqual(result.soulFacePayload.slice(0, 2), [item.nativeId, 4],
    'slot zero stores the native equip ID while slot one stores the separate 3/4 face selector');
  assert.equal(result.equipmentCategoryId, 4);
  assert.equal(result.soulFaceQueueStatus, 'queued');
  assert.deepEqual(state.nativeEquipmentFacesByCategory['4'][String(item.nativeId)], result.soulFacePayload,
    'native equipsface is updated through Dictionary.set_Item by category and native equip ID');
  assert.deepEqual(state.nativeEquipmentSoulFacesByCategory['4'], [JSON.stringify(result.soulFacePayload)],
    'savenewequipface serializes the payload and appends the string under equip.type, not selector code');
  assert.equal(result.equipmentEffectMultiplier, 3);
  assert.equal(item.soul, 120_000);
  assert.equal(item.soulb, true);
  assert.equal(item.effects[10], 7.5);
  assert.equal(person.effects[1][10], 7.5, 'known equipped totals refresh after soul completion');
  assert.equal(randomDraws, 7, 'one selector draw precedes the six randomsoulface table draws');
  assert.deepEqual(person.nativeHistoryEvents.at(-1).nativeInputPayload, [0, 33, item.nativeId]);
  assert.deepEqual(state.nativeHistoryEvents.at(-1).payload, [33, person.id, item.nativeId]);
  assert.equal(gameApi.getNativeEquipmentSoulProgress(item).status, 'awakened');
  assert.equal(gameApi.isValidGameSave(state), true);
  const invalidQueueSave = structuredClone(state);
  invalidQueueSave.nativeEquipmentSoulFacesByCategory['4'].push('[0,4]');
  assert.equal(gameApi.isValidGameSave(invalidQueueSave), false, 'native save queue entries must decode to 22-slot vectors');
  const invalidSoulFaceState = structuredClone(state);
  const invalidSoulFace = invalidSoulFaceState.nativeEquipmentFacesByCategory['4'][String(item.nativeId)];
  invalidSoulFace[3] = 0;
  assert.equal(gameApi.isValidGameSave(invalidSoulFaceState), false, 'soul-face vector ear slot must retain its native value 1');
  const invalidSoulFaceIndexState = structuredClone(state);
  const invalidSoulFaceIndex = invalidSoulFaceIndexState.nativeEquipmentFacesByCategory['4'][String(item.nativeId)];
  invalidSoulFaceIndex[2] = nativeEquipmentSoulFaceEvidence.dns_randomsoulface.table_draws
    .find(({ table }) => table === 'c_bodyn').values_by_type_3_then_4[1] + 1;
  assert.equal(gameApi.isValidGameSave(invalidSoulFaceIndexState), false, 'soul-face selectors must fit the selected native type table');
  const mismatchedSoulFaceKeyState = structuredClone(state);
  const faceMap = mismatchedSoulFaceKeyState.nativeEquipmentFacesByCategory['4'];
  const face = faceMap[String(item.nativeId)];
  delete faceMap[String(item.nativeId)];
  faceMap[String(item.nativeId + 1)] = face;
  assert.equal(gameApi.isValidGameSave(mismatchedSoulFaceKeyState), false, 'runtime face dictionary key must match the equipment ID in slot zero');
  const invalidFixedQueueState = structuredClone(state);
  const queuedFace = JSON.parse(invalidFixedQueueState.nativeEquipmentSoulFacesByCategory['4'][0]);
  queuedFace[12] = 141;
  invalidFixedQueueState.nativeEquipmentSoulFacesByCategory['4'][0] = JSON.stringify(queuedFace);
  assert.equal(gameApi.isValidGameSave(invalidFixedQueueState), false, 'serialized soul-face queue must preserve its native fixed values');
  const invalidCategorySave = structuredClone(state);
  invalidCategorySave.nativeEquipmentFacesByCategory['5'] = {};
  assert.equal(gameApi.isValidGameSave(invalidCategorySave), false, 'runtime face dictionaries accept only native categories 0–4');

  const alreadyComplete = gameApi.advanceNativeEquipmentSoulProgression(state, person, () => {
    randomDraws += 1;
    return 0.1;
  });
  assert.equal(alreadyComplete.status, 'not-eligible');
  assert.equal(item.effects[10], 7.5, 'the completed vector is never multiplied again');
  assert.equal(randomDraws, 7, 'the completed gate consumes no selector or soul-face draws');
});

test('advanceSeason wires native fifth-slot soul progression into the xun update', () => {
  const state = game();
  const person = state.disciples[0];
  person.nativeLevelL = 0;
  const item = addNativeSoulTestGear(state, person, { soul: 119_999 });

  const result = advanceSeason(state, () => 0.99);

  assert.equal(item.soul, 120_000);
  assert.equal(item.soulb, true);
  assert.equal(result.nativeEquipmentSoulProgressions.length, 1);
  assert.equal(result.nativeEquipmentSoulProgressions[0].personId, person.id);
  assert.equal(result.nativeEquipmentSoulProgressions[0].equipmentId, item.id);
  assert.equal(gameApi.isValidGameSave(state), true);
});

test('advanceSeason spends soul-awakening RNG before automatic-recruitment gates', () => {
  const state = game();
  const caller = state.disciples[0];
  caller.nativeLevelL = 1;
  caller.nativeRelationshipsKnown = true;
  caller.apprenticeIds = [];
  state.disciples[1].fami = 7;
  const item = addNativeSoulTestGear(state, caller, { soul: 119_998 });
  let draw = 0;
  const rng = () => {
    draw += 1;
    if (draw <= 7) return 0.75; // Soul selector and six randomsoulface table draws.
    if (draw <= 9) return 0; // The following two draws pass automatic recruitment gates.
    return 0;
  };

  const result = advanceSeason(state, rng);

  assert.equal(item.soulb, true);
  assert.equal(result.nativeEquipmentSoulProgressions[0]?.status, 'awakened');
  assert.ok(result.nativeAutoRecruitmentCreations.some(({ callerId }) => callerId === caller.id),
    'the two gate values must reach automatic recruitment after the seven soul-face draws');
});

test('native equipment soul progression preserves guest and unknown fifth-slot gates', () => {
  const guestState = game();
  const guest = guestState.disciples[0];
  const guestItem = addNativeSoulTestGear(guestState, guest);
  guest.guest = true;
  assert.equal(gameApi.advanceNativeEquipmentSoulProgression(guestState, guest).status, 'not-eligible');
  assert.equal(guestItem.soul, 0);

  const unknownState = game();
  const unknownPerson = unknownState.disciples[0];
  const unknownItem = addNativeSoulTestGear(unknownState, unknownPerson);
  unknownPerson.nativeEquipmentSlotsKnown[4] = false;
  const result = gameApi.advanceNativeEquipmentSoulProgression(unknownState, unknownPerson);
  assert.equal(result.status, 'unknown-native-equipment-soul-inputs');
  assert.equal(result.reason, 'fifth-equipment-slot');
  assert.equal(unknownItem.soul, 0);

  const levelState = game();
  const levelPerson = levelState.disciples[0];
  const levelItem = addNativeSoulTestGear(levelState, levelPerson);
  delete levelPerson.nativeLevelL;
  const unknownLevel = gameApi.advanceNativeEquipmentSoulProgression(levelState, levelPerson);
  assert.equal(unknownLevel.status, 'unknown-native-equipment-soul-inputs');
  assert.equal(unknownLevel.reason, 'person-native-level');
  assert.equal(levelItem.soul, 0, 'prototype realm does not stand in for the missing native _level_l field');
});

test('person.cday divides lg_work6 across active lgs and writes only gated _lg_work slots', () => {
  const evidence = nativeLinggenWorkDistributionEvidence.person_cday_lg_work_distribution;
  assert.equal(evidence.field, 'dns.lg_work6');
  assert.equal(evidence.static_value, NATIVE_STATIC_FIELD_CANDIDATES.scalars.lg_work6.value);
  assert.equal(evidence.flag_gate, 'person.lgs[0] == true');
  assert.equal(evidence.divisor, 'count(person.lgs == true)');
  assert.equal(evidence.target_vector, 'person._lg_work');
  assert.equal(evidence.root_ctoday_call_gates.prototype_gate,
    'person.isPet !== true && person.alive === true && (person.guest === true || (person.fly !== true && person.leave !== true))');
  assert.equal(evidence.root_ctoday_call_gates.verified_instructions['0x00bcebc4'], 'BL 0xB41070');
  assert.equal(evidence.root_ctoday_call_gates.verified_instructions['0x00bcede4'], 'BL 0xB41070');

  const person = {
    nativeLinggenFlags: [true, true, true, true, true, false, false, false],
    nativeLinggenWork: Array(8).fill(99),
  };
  const updated = refreshNativeLinggenWork(person);
  assert.equal(updated.status, 'updated');
  assert.equal(updated.activeLinggenCount, 5);
  assert.deepEqual(updated.updatedIndexes, [2, 3, 4, 5, 6]);
  assert.deepEqual(person.nativeLinggenWork, [99, 99, 0, 0, 0, 0, 6, 99]);

  person.nativeLinggenFlags[0] = false;
  const gated = refreshNativeLinggenWork(person);
  assert.deepEqual(gated.updatedIndexes, [2, 3, 4, 5]);
  assert.equal(person.nativeLinggenWork[6], 6, 'cday leaves a slot unchanged when its lgs gate is false');

  person.nativeLinggenFlags = Array(8).fill(false);
  const empty = refreshNativeLinggenWork(person);
  assert.equal(empty.status, 'no-active-native-linggen-flags');
  assert.deepEqual(empty.updatedIndexes, []);

  const state = game();
  const disciple = state.disciples[0];
  disciple.nativeLinggenFlags = [true, true, false, false, false, false, false, false];
  disciple.nativeLinggenWork = Array(8).fill(0);
  advanceSeason(state, () => 0.99);
  assert.equal(disciple.nativeLinggenWork[6], 15,
    'one native time update refreshes the cday-derived work share before adday effects');

  for (const exclusion of [{ isPet: true }, { alive: false }, { fly: true }, { leave: true }]) {
    const guardedState = game();
    const guardedPerson = guardedState.disciples[0];
    guardedPerson.nativeLinggenFlags = [true, true, false, false, false, false, false, false];
    guardedPerson.nativeLinggenWork = Array(8).fill(77);
    Object.assign(guardedPerson, exclusion);
    advanceSeason(guardedState, () => 0.99);
    assert.equal(guardedPerson.nativeLinggenWork[6], 77,
      `root.ctoday skips cday for ${Object.keys(exclusion)[0]}`);
  }

  const guestState = createGame('訪客 cday 測試', { initialTraits: [] });
  const guest = guestState.disciples[0];
  guest.guest = true;
  guest.nativeLinggenFlags = [true, true, false, false, false, false, false, false];
  guest.nativeLinggenWork = Array(8).fill(0);
  advanceSeason(guestState, () => 0.99);
  assert.equal(guest.nativeLinggenWork[6], 15,
    'a live guest receives cday before its own adday branch');
});

test('native person effect vectors and equipment tail accumulation match the recovered constructor and method', () => {
  assert.equal(NATIVE_PERSON_EFFECT_LENGTH, nativePersonEffectEvidence.person_effect_vectors.length);
  assert.deepEqual(nativePersonEffectEvidence.person_effect_vectors.fields.map(({ name, offset, allocation_length_immediate }) => [name, offset, allocation_length_immediate]), [
    ['_effect0', '0xF8', '0xB'],
    ['_effect1', '0x100', '0xB'],
    ['_effect2', '0x108', '0xB'],
  ]);
  assert.deepEqual(nativePersonEffectEvidence.equipment_effect_accumulation.indices, [8, 9, 10]);
  assert.equal(nativePersonEffectEvidence.equipment_effect_accumulation.effectlength, NATIVE_EQUIPMENT_EFFECT_LENGTH);
  assert.equal(NATIVE_ROOT_EFFECT_LENGTH, nativePersonEffectEvidence.root_effect_vector.length);
  assert.equal(nativePersonEffectEvidence.root_effect_vector.offset, '0xA0');
  // This pinned effect-vector analysis records the prototype schema at the
  // time it was generated; newer save migrations are verified separately.
  assert.ok(nativePersonEffectEvidence.prototype.save_version <= SAVE_VERSION);
});

test('native death rate follows danger/effect/tag/family terms and excludes sect effect for guests', () => {
  const state = game();
  const person = state.disciples[0];
  Object.assign(person, { realm: 2, fami: 7, tags: [5], fu: 2 });
  person.effects[0][9] = 0.5;
  person.effects[1][9] = 1;
  person.effects[2][9] = 1.5;
  state.rootEffect[9] = 9;

  const result = calculateNativeBreakthroughDeathRate(state, person);
  assert.equal(result.rate, 4, 'dns.fueffect=-1 scales fu before tag 5 subtraction and family-7 doubling');
  assert.equal(result.staticFuEffect, -1);
  assert.equal(result.nativeFuKnown, true);
  assert.equal(result.fuUsed, 2);
  assert.equal(result.estimated, true, 'runtime mutation and incomplete native inputs remain possible');
  assert.equal(result.runtimeFuEffectVerified, false);

  person.tags = [];
  person.guest = true;
  assert.equal(calculateNativeBreakthroughDeathRate(state, person).rate, 6,
    'guests exclude root.rooteffect[9], apply fueffect=-1, clamp, then family 7 doubles');

  const gearState = game();
  const geared = gearState.disciples[0];
  Object.assign(geared, { realm: 2, fu: 0, nativeFuKnown: true });
  geared.nativeLinggenFlags = [true, false, false, false, false, false, false, false];
  const item = {
    id: 900, categoryId: 0, mar: false,
    nativeConditionC1: [2, 1, 1, 1, 1, 1, 1, 1],
    nativeConditions: {
      c0: Array(2).fill(1), c1: [2, 1, 1, 1, 1, 1, 1, 1],
      c2: Array(8).fill(1), c3: Array(9).fill(1), c4: Array(6).fill(1),
    },
    effects: Array(NATIVE_EQUIPMENT_EFFECT_LENGTH).fill(0),
  };
  item.effects[9] = 4;
  gearState.equipment.push(item);
  geared.equipmentIds[0] = item.id;
  geared.effects[0][9] = 1;
  assert.equal(calculateNativeBreakthroughDeathRate(gearState, geared).rate, 7,
    'equipped effect 9 is accumulated through the exact c1/linggen factor');
  assert.equal(calculateNativeBreakthroughDeathRate(gearState, geared).equipmentComplete, true);
});

test('native breakthrough does not substitute zero for an unknown _fu death-rate input', () => {
  const state = game();
  const person = state.disciples[0];
  Object.assign(person, {
    realm: 2,
    layer: 2,
    nativeLevelL: 2,
    nativeLevelS: 2,
    exp: state.config.expThresholds[2],
    feel: 8,
    dan: 2,
    injury: 0,
    attack: person.maxAttack,
    tags: [],
    nativeTagsKnown: true,
    nativeFuKnown: false,
    nativeEffectsKnown: true,
    nativeRelationshipsKnown: true,
    nativePartnerKnown: true,
    partnerId: null,
    effects: Array.from({ length: 3 }, () => Array(10).fill(0)),
  });
  delete person.fu;

  const missingFuRate = calculateNativeBreakthroughDeathRate(state, person);
  assert.equal(missingFuRate.status, 'unknown-native-breakthrough-death-rate-inputs');
  assert.equal(missingFuRate.reason, 'fu');
  assert.equal(missingFuRate.rate, null);
  const localEstimate = calculateNativeBreakthroughDeathRate(state, person, { allowMissingFuEstimate: true });
  assert.equal(localEstimate.nativeFuKnown, false);
  assert.equal(localEstimate.fuUsed, 0);
  assert.equal(localEstimate.estimated, true,
    'the explicitly requested prototype estimate remains available for local-only play');

  const acceptedState = structuredClone(state);
  let acceptedFollowupDraws = 0;
  const acceptedRng = () => { acceptedFollowupDraws += 1; return 0.5; };
  acceptedRng.rangeInt = () => 7;
  const accepted = attemptBreakthrough(acceptedState, person.id, 0, acceptedRng, { nativeLevelUp: true });
  assert.equal(accepted.success, true,
    'an accepted native lvup does not require the failure-only death-rate input');
  assert.equal(accepted.deathRisk.status, 'skipped-native-success-path');
  assert.equal(acceptedFollowupDraws, 0);

  person.fu = 0;
  assert.equal(calculateNativeBreakthroughDeathRate(state, person).reason, 'fu',
    'an explicit unknown marker remains authoritative over a synthesized zero');
  delete person.fu;

  const before = structuredClone(person);
  const transition = attemptBreakthrough(state, person.id, 100, () => 0, { nativeLevelUp: true });
  assert.equal(transition.status, 'unknown-native-breakthrough-death-rate-inputs');
  assert.equal(transition.reason, 'fu');
  assert.deepEqual(person, before, 'native breakthrough does not mutate the person using a guessed death rate');
});

test('native secret-realm exploration efficiency follows _work[2] terms and equipment scaling', () => {
  const state = game();
  const person = state.disciples[0];
  person.effects[0][10] = 4.25;
  person.effects[1][10] = 1.25;
  person.effects[2][10] = 0.5;
  state.rootEffect[10] = 7.5;
  state.nativeRootEffectKnown = true;

  assert.equal(calculateNativeExplorationEfficiency(state, person).estimated, true,
    'seeded prototype people do not have verified original effect vectors');
  person.nativeEffectsKnown = true;
  let result = calculateNativeExplorationEfficiency(state, person);
  assert.equal(result.efficiency, 113.5);
  assert.equal(result.estimated, false);
  assert.equal(result.vectorsComplete, true);
  assert.equal(result.equipmentComplete, true);

  person.nativeLinggenFlags = [true, true, false, false, false, false, false, false];
  const item = {
    id: 901,
    categoryId: 0,
    mar: false,
    nativeConditionC1: [2, 1, 1, 1, 1, 1, 1, 1],
    nativeConditions: {
      c0: Array(2).fill(1), c1: [2, 1, 1, 1, 1, 1, 1, 1],
      c2: Array(8).fill(1), c3: Array(9).fill(1), c4: Array(6).fill(1),
    },
    effects: Array(NATIVE_EQUIPMENT_EFFECT_LENGTH).fill(0),
  };
  item.effects[10] = 6;
  state.equipment.push(item);
  person.equipmentIds[0] = item.id;
  person.nativeEffectsKnown = false;
  result = calculateNativeExplorationEfficiency(state, person);
  assert.equal(result.efficiency, 116.5, 'one matched linggen scales the gear effect by one half');

  person.guest = true;
  result = calculateNativeExplorationEfficiency(state, person);
  assert.equal(result.efficiency, 109, 'guests exclude root.rooteffect[10]');

  item.mar = true;
  result = calculateNativeExplorationEfficiency(state, person);
  assert.equal(result.efficiency, 106, 'damaged gear contributes no exploration effect');
});

test('native cday does not add equipment twice after its effect vector is refreshed', () => {
  const state = game();
  const person = state.disciples[0];
  person.nativeLinggenFlags = [true, true, false, false, false, false, false, false];
  const item = {
    id: 902,
    categoryId: 0,
    mar: false,
    nativeConditionC1: [2, 1, 1, 1, 1, 1, 1, 1],
    nativeConditions: {
      c0: Array(2).fill(1), c1: [2, 1, 1, 1, 1, 1, 1, 1],
      c2: Array(8).fill(1), c3: Array(9).fill(1), c4: Array(6).fill(1),
    },
    effects: Array(NATIVE_EQUIPMENT_EFFECT_LENGTH).fill(0),
  };
  item.effects[10] = 6;
  state.equipment.push(item);
  person.equipmentIds[0] = item.id;

  const refreshed = refreshNativePersonEffectVectors(state, person);
  assert.equal(refreshed.equipment.complete, true);
  assert.equal(person.nativeEquipmentEffectsSynchronized, true);
  assert.equal(person.effects[1][10], 3,
    'person.addequipeff stores the one-of-two active-linggen share in _effect1');
  assert.equal(calculateNativeExplorationEfficiency(state, person).efficiency, 103,
    'cday sums the stored equipment effect vector once instead of re-adding gear records');
});

test('native _work[2] certainty requires a complete person refresh and known non-guest root vector', () => {
  const state = game();
  const person = state.disciples[0];
  person.guest = true;
  person.nativeEquipmentSlotsKnown = Array(NATIVE_EQUIPMENT_SLOT_COUNT).fill(true);
  person.equipmentIds = Array(NATIVE_EQUIPMENT_SLOT_COUNT).fill(null);
  person.nativeLegacyId = -1;
  person.nativeLegacyIdKnown = true;
  state.nativeBookCollectionKnown = true;

  const refreshed = refreshNativePersonEffectVectors(state, person);
  assert.equal(refreshed.book.status, 'applied');
  assert.equal(refreshed.equipment.complete, true);
  assert.equal(refreshed.legacy.status, 'no-native-legacy');
  assert.equal(refreshed.effectsComplete, true);
  assert.equal(person.nativeEffectsRefreshComplete, true,
    'successful book, equipment, and empty-legacy rebuilds establish current effect-vector certainty');
  assert.equal(person.nativeEffectsKnown, false,
    'refresh certainty stays separate from the imported source-snapshot marker');
  assert.deepEqual(calculateNativeExplorationEfficiency(state, person), {
    efficiency: 100,
    estimated: false,
    vectorsComplete: true,
    equipmentComplete: true,
  });

  person.guest = false;
  state.rootEffect[10] = 5;
  let result = calculateNativeExplorationEfficiency(state, person);
  assert.equal(result.efficiency, 105);
  assert.equal(result.estimated, true,
    'a finite display fallback does not prove imported root.rooteffect[10]');
  state.nativeRootEffectKnown = true;
  result = calculateNativeExplorationEfficiency(state, person);
  assert.equal(result.estimated, false);

  person.guest = true;
  person.nativeWork = Array(8).fill(0);
  const cday = gameApi.applyNativeCdayRefresh(state, person);
  assert.equal(cday.workRates.find(({ workType }) => workType === 2).estimated, false,
    'the cday result records W2 certainty independently from other partial cday outputs');
  assert.equal(calculateNativeExplorationEfficiency(state, person).estimated, false,
    'the saved _work[2] value retains its exact per-rate provenance');
});

test('advanceSeason applies exact person.cday work-rate writes before adday', () => {
  const state = createGame('旬內原生工作率', { initialTraits: [3, 8] });
  const founder = state.disciples[0];

  advanceSeason(state, () => 0.99);

  assert.deepEqual(founder.nativeWork.slice(2, 7), [100, 110, 110, 200, 100],
    'person.cday writes _work[2] and _work[3..6] from known vectors and selected traits');
  assert.equal(founder.nativeWorkProjectionStatus, 'partial-cday-refresh');
  assert.deepEqual(founder.nativeWorkProjectionEstimates.slice(2, 7),
    [false, false, false, false, false],
    'the exact fresh-start cday rates are not labeled as estimates');
});

test('native _work[2] stays estimated when the global book collection is unknown', () => {
  const state = game();
  const person = state.disciples[0];
  person.guest = true;
  person.nativeEquipmentSlotsKnown = Array(NATIVE_EQUIPMENT_SLOT_COUNT).fill(true);
  person.equipmentIds = Array(NATIVE_EQUIPMENT_SLOT_COUNT).fill(null);
  person.nativeLegacyId = -1;
  person.nativeLegacyIdKnown = true;

  const refreshed = refreshNativePersonEffectVectors(state, person);
  assert.equal(refreshed.book.status, 'no-native-books');
  assert.equal(refreshed.effectsComplete, false);
  assert.equal(person.nativeEffectsRefreshComplete, false);
  assert.equal(calculateNativeExplorationEfficiency(state, person).estimated, true);
});

test('native cday preserves an imported _work[2] when its refresh inputs are incomplete', () => {
  const state = game();
  const person = state.disciples[0];
  person.guest = false;
  person.nativeEffectsKnown = true;
  person.nativeEffectsRefreshComplete = true;
  person.nativeEquipmentEffectsSynchronized = true;
  state.nativeRootEffectKnown = false;
  person.nativeWork = Array(8).fill(100);
  person.nativeWork[2] = 137.5;
  person.nativeImportedRecord = { _work: [...person.nativeWork] };
  delete person.nativeWorkProjectionStatus;
  delete person.nativeWorkProjectionEstimates;

  const cday = applyNativeCdayRefresh(state, person);
  const work2 = cday.workRates.find(({ workType }) => workType === 2);

  assert.equal(person.nativeWork[2], 137.5,
    'an incomplete local formula must not replace the exact imported native cache with a guessed value');
  assert.deepEqual(work2, { workType: 2, efficiency: 137.5, estimated: true },
    'the preserved prior value is explicitly stale/estimated after the modeled cday');
  assert.equal(person.nativeWorkProjectionStatus, 'partial-cday-refresh');
  assert.equal(person.nativeWorkProjectionEstimates[2], true);
  assert.deepEqual(calculateNativeExplorationEfficiency(state, person), {
    efficiency: 137.5,
    estimated: true,
    vectorsComplete: true,
    equipmentComplete: true,
    source: 'partial-cday-projection',
  });
});

test('native personal work efficiencies follow cday effect vectors and confirmed trait bonuses', () => {
  const state = game();
  const person = state.disciples[0];
  person.nativeEffectsKnown = true;
  state.nativeRootEffectKnown = true;
  person.effects[0][4] = 1.25;
  person.effects[1][4] = -2.5;
  person.effects[2][4] = 3.75;
  state.rootEffect[4] = 4.5;
  person.effects[0][5] = 1;
  person.effects[1][5] = 2;
  person.effects[2][5] = 3;
  state.rootEffect[5] = 4;
  for (const index of [6, 7]) {
    person.effects[0][index] = 1;
    person.effects[1][index] = 2;
    person.effects[2][index] = 3;
    state.rootEffect[index] = 4;
  }
  person.tags = [3, 8];

  assert.deepEqual(calculateNativeWorkEfficiency(state, person, 3), {
    workType: 3, effectIndex: 4, efficiency: 117, traitBonus: 10,
    estimated: false, vectorsComplete: true, rootEffectComplete: true,
  }, 'tag 3 adds ten percentage points to both planting and mining');
  assert.equal(calculateNativeWorkEfficiency(state, person, 4).efficiency, 120);
  assert.equal(calculateNativeWorkEfficiency(state, person, 5).efficiency, 210,
    'tag 8 adds 100 to alchemy efficiency');
  assert.equal(calculateNativeWorkEfficiency(state, person, 6).efficiency, 110,
    'tag 8 does not affect forging efficiency');
  assert.equal(calculateNativeWorkEfficiency(state, person, 7), null);

  person.guest = true;
  assert.equal(calculateNativeWorkEfficiency(state, person, 5).efficiency, 206,
    'guests omit the sect-wide effect vector');
  person.guest = false;
  person.effects[2] = [0];
  const incomplete = calculateNativeWorkEfficiency(state, person, 3);
  assert.equal(incomplete.estimated, true);
  assert.equal(incomplete.vectorsComplete, false);
  person.nativeTagsKnown = false;
  const unknownTraits = calculateNativeWorkEfficiency(state, person, 5);
  assert.equal(unknownTraits.estimated, true,
    'a sanitized tag projection cannot claim an exact trait bonus when the source list is incomplete');
  assert.equal(breakthroughRate(state, person).estimated, true,
    'a breakthrough preview labels the omitted tag bonuses as an estimate');
});

test('native retarspeed aggregation truncates each resolved rate before adding its delta from 100', () => {
  assert.deepEqual(calculateNativeWorkAggregateRate(130.9, [125.9, 80.9]), {
    baseRate: 130,
    contributors: [
      { rate: 125.9, truncatedRate: 125, delta: 25 },
      { rate: 80.9, truncatedRate: 80, delta: -20 },
    ],
    rate: 135,
  });
  assert.equal(calculateNativeWorkAggregateRate(null, [110.9, 89.9]).rate, 99,
    'an absent base entry starts at 100 and each contributor is truncated independently');
  assert.equal(calculateNativeWorkAggregateRate(100, [Number.NaN]), null);
});

test('native work team preview follows the base role and target-specific native roster codes', () => {
  const state = game();
  state.nativeRootEffectKnown = true;
  const [manager, assistant, , peakMaster] = state.disciples;
  manager.job = 'herbs';
  manager.nativeJob = 30;
  assistant.job = 'herbs';
  assistant.nativeJob = 300;
  peakMaster.job = 'peak-master';
  peakMaster.nativeJob = 3;
  for (const [person, value] of [[manager, 10.9], [peakMaster, 20.6], [assistant, 5.6]]) {
    person.nativeEffectsKnown = true;
    person.effects = Array.from({ length: 3 }, () => Array(11).fill(0));
    person.effects[0][4] = value;
    person.tags = [];
  }
  const targetManager = { ...manager, id: -1, nativeJob: 31 };
  const targetAssistant = { ...assistant, id: -2, nativeJob: 310 };
  state.nativeWorkRosterCounts.herbs['1'] = 1;
  for (const [person, value] of [[targetManager, 40.4], [targetAssistant, 50.8]]) {
    person.nativeEffectsKnown = true;
    person.effects = Array.from({ length: 3 }, () => Array(11).fill(0));
    person.effects[0][4] = value;
    person.tags = [];
  }
  state.disciples.push(targetManager, targetAssistant);

  const targetZero = calculateNativeWorkTeamRate(state, 'herbs', 0);
  assert.equal(targetZero.basePersonId, peakMaster.id);
  assert.equal(targetZero.targetBossPersonId, manager.id);
  assert.equal(targetZero.baseRate, 120);
  assert.equal(targetZero.rate, 135);
  assert.deepEqual(targetZero.contributors.map(({ personId, role, delta }) => ({ personId, role, delta })), [
    { personId: manager.id, role: 'herb-manager', delta: 10 },
    { personId: assistant.id, role: 'herb-assistant', delta: 5 },
  ]);
  const targetOne = calculateNativeWorkTeamRate(state, 'herbs', 1);
  assert.equal(targetOne.targetBossPersonId, targetManager.id);
  assert.equal(targetOne.baseRate, 120);
  assert.equal(targetOne.rate, 210);
  assert.deepEqual(targetOne.contributors.map(({ personId }) => personId), [targetManager.id, targetAssistant.id]);
  assert.equal(targetOne.estimated, false,
    'complete native effect vectors make the role aggregation exact even without an imported roster bound');
  assert.equal(targetOne.roleSelectionComplete, false);
  assert.equal(targetOne.settlementLinked, true);
  assert.equal(calculateNativeWorkTeamRate(state, 'herbs', 10), null,
    'the statically decoded native role code has one target digit only');
  assert.equal(calculateNativeWorkTeamRate(state, 'guard'), null);
});

test('native retarspeed uses imported _work values and flashworknum stores the per-slot rate divided by 100', () => {
  const state = game();
  const [manager, assistant, , peakMaster] = state.disciples;
  manager.job = 'alchemy';
  manager.nativeJob = 50;
  assistant.job = 'alchemy';
  assistant.nativeJob = 500;
  state.nativeWorkRosterCounts.alchemy['0'] = 1;
  state.nativeSaveMaps = { ints: {
    work51lv: 1, work5boss: peakMaster.id, work5tar0boss: manager.id,
    work5tar0lv: 1, work5tar0p0: assistant.id,
  } };
  state.nativeFloats = {};
  for (const [person, value] of [[manager, 120.9], [assistant, 95.8], [peakMaster, 111.9]]) {
    person.nativeWork = Array(8).fill(0);
    person.nativeWork[5] = value;
  }

  assert.equal(assignPeakMaster(state, 5, peakMaster.id), true);
  const rate = calculateNativeWorkTeamRate(state, 'alchemy', 0);

  assert.equal(rate.rate, 126, 'each saved _work[5] contribution is truncated before subtracting 100');
  assert.equal(rate.estimated, false, 'imported _work vectors provide the native values');
  assert.equal(rate.roleSelectionComplete, true, 'the native per-slot lv key establishes the loop bound');
  assert.equal(state.nativeFloats.work5tar0speed, Math.fround(1.26));
});

test('native retarspeed uses imported p-slot IDs instead of rebuilding them from current role codes', () => {
  const state = game();
  const [roleCodedMember, mappedMember] = state.disciples;
  for (const person of state.disciples) {
    person.job = 'cultivate';
    person.nativeJob = 0;
    person.nativeWork = Array(8).fill(100);
    person.nativeWorkProjectionStatus = 'saved-native-work';
  }
  roleCodedMember.job = 'herbs';
  roleCodedMember.nativeJob = 300;
  roleCodedMember.nativeWork[3] = 180;
  mappedMember.nativeWork[3] = 125;
  state.nativeWorkRosterCounts.herbs['0'] = 1;
  state.nativeSaveMaps = { ints: {
    work31lv: 0,
    work3tar0boss: -1,
    work3tar0lv: 1,
    work3tar0p0: mappedMember.id,
  } };

  const rate = calculateNativeWorkTeamRate(state, 'herbs', 0);

  assert.deepEqual(rate.memberSlots, [{ slotIndex: 0, personId: mappedMember.id }]);
  assert.deepEqual(rate.contributors.map(({ personId }) => personId), [mappedMember.id]);
  assert.equal(rate.rate, 125,
    'retarspeed resolves the imported work3tar0p0 person ID even when that person has a different _job code');
});

test('native retarspeed resolves the imported base-boss ID and its missing-key default', () => {
  const state = game();
  const [roleCodedMaster, mappedMaster] = state.disciples;
  for (const person of state.disciples) {
    person.job = 'cultivate';
    person.nativeJob = 0;
    person.nativeWork = Array(8).fill(100);
    person.nativeWorkProjectionStatus = 'saved-native-work';
  }
  roleCodedMaster.job = 'peak-master';
  roleCodedMaster.nativeJob = 3;
  roleCodedMaster.nativeWork[3] = 180;
  mappedMaster.nativeWork[3] = 130;
  state.nativeSaveMaps = { ints: {
    work3boss: mappedMaster.id, work3tar0boss: -1, work3tar0lv: 0,
  } };

  const mapped = calculateNativeWorkTeamRate(state, 'herbs', 0);
  assert.equal(mapped.basePersonId, mappedMaster.id);
  assert.equal(mapped.baseRate, 130,
    'the saved work3boss person ID controls the base _work[3] input even when role codes differ');
  assert.equal(mapped.rate, 130);

  state.nativeSaveMaps.ints = { work3tar0boss: -1, work3tar0lv: 0 };
  const missing = calculateNativeWorkTeamRate(state, 'herbs', 0);
  assert.equal(missing.basePersonId, null);
  assert.equal(missing.baseRate, 100,
    'a missing work3boss key takes root.retarspeed’s native base value of 100');
});

test('native retarspeed resolves the imported target-boss ID instead of the role-code match', () => {
  const state = game();
  const [roleCodedManager, mappedManager] = state.disciples;
  for (const person of state.disciples) {
    person.job = 'cultivate';
    person.nativeJob = 0;
    person.nativeWork = Array(8).fill(100);
    person.nativeWorkProjectionStatus = 'saved-native-work';
  }
  roleCodedManager.job = 'herbs';
  roleCodedManager.nativeJob = 30;
  roleCodedManager.nativeWork[3] = 180;
  mappedManager.nativeWork[3] = 125;
  state.nativeWorkRosterCounts.herbs['0'] = 0;
  state.nativeSaveMaps = { ints: {
    work3boss: -1,
    work3tar0boss: mappedManager.id,
    work3tar0lv: 0,
  } };

  const rate = calculateNativeWorkTeamRate(state, 'herbs', 0);

  assert.equal(rate.targetBossPersonId, mappedManager.id);
  assert.deepEqual(rate.contributors.map(({ personId }) => personId), [mappedManager.id]);
  assert.equal(rate.rate, 125,
    'the saved work3tar0boss person ID controls the target manager input when role codes disagree');
});

test('native retarspeed treats a missing imported target-boss key as the native zero ID', () => {
  const state = game();
  state.disciples.forEach((person, index) => {
    person.id = index;
    person.job = 'cultivate';
    person.nativeJob = 0;
    person.nativeWork = Array(8).fill(100);
    person.nativeWorkProjectionStatus = 'saved-native-work';
  });
  const personZero = state.disciples[0];
  personZero.nativeWork[3] = 145;
  state.nativeSaveMaps = { ints: {
    work3boss: -1,
    work3tar0lv: 0,
  } };

  const rate = calculateNativeWorkTeamRate(state, 'herbs', 0);

  assert.equal(rate.targetBossPersonId, personZero.id);
  assert.deepEqual(rate.contributors.map(({ personId }) => personId), [personZero.id]);
  assert.equal(rate.rate, 145,
    'mydicint.get_Item supplies zero when work3tar0boss is absent, so native ID 0 is the target manager');
});

test('native retarspeed treats a missing imported p-slot key as the native zero ID', () => {
  const state = game();
  state.disciples.forEach((person, index) => {
    person.id = index;
    person.job = 'cultivate';
    person.nativeJob = 0;
    person.nativeWork = Array(8).fill(100);
    person.nativeWorkProjectionStatus = 'saved-native-work';
  });
  const personZero = state.disciples[0];
  personZero.nativeWork[3] = 115;
  state.nativeWorkRosterCounts.herbs['0'] = 1;
  state.nativeSaveMaps = { ints: { work3tar0boss: -1, work3tar0lv: 1 } };

  const rate = calculateNativeWorkTeamRate(state, 'herbs', 0);

  assert.deepEqual(rate.memberSlots, [{ slotIndex: 0, personId: personZero.id }]);
  assert.deepEqual(rate.contributors.map(({ personId }) => personId), [personZero.id]);
  assert.equal(rate.rate, 115);
});

test('native retarspeed uses the saved zero default when the imported lv bound is absent', () => {
  const state = game();
  const roleCodedMember = state.disciples[0];
  for (const person of state.disciples) {
    person.job = 'cultivate';
    person.nativeJob = 0;
    person.nativeWork = Array(8).fill(100);
    person.nativeWorkProjectionStatus = 'saved-native-work';
  }
  roleCodedMember.job = 'herbs';
  roleCodedMember.nativeJob = 300;
  roleCodedMember.nativeWork[3] = 160;
  state.nativeWorkRosterCounts.herbs['0'] = 1;
  state.nativeSaveMaps = { ints: { work3tar0boss: -1 } };

  assert.equal(getNativeWorkRosterSlotCount(state, 'herbs', 0), 0,
    'the imported page uses the native zero default instead of an _job-derived slot count');
  const rate = calculateNativeWorkTeamRate(state, 'herbs', 0);

  assert.equal(rate.memberSlotCount, 0);
  assert.deepEqual(rate.memberSlots, []);
  assert.deepEqual(rate.contributors, []);
  assert.equal(rate.rate, 100,
    'mydicint.get_Item returns zero when work3tar0lv is missing, so inferred _job codes do not extend the loop');
  assert.equal(rate.roleSelectionComplete, true);
});

test('native death gates use the post-breakthrough realm and layer, including special realm eight', () => {
  assert.equal(nativeBreakthroughDeathGate(0, 7), false);
  assert.equal(nativeBreakthroughDeathGate(0, 8), true);
  assert.equal(nativeBreakthroughDeathGate(1, 8), true);
  assert.equal(nativeBreakthroughDeathGate(2, 1), false);
  assert.equal(nativeBreakthroughDeathGate(2, 2), true);
  assert.equal(nativeBreakthroughDeathGate(8, 9), false);

  const state = game();
  const person = state.disciples[0];
  Object.assign(person, { realm: 2, layer: 1 });
  assert.equal(nativeBreakthroughDeathPreview(state, person).applies, true,
    'a successful move from layer 1 to layer 2 reaches the native death check');
  person.layer = 0;
  assert.equal(nativeBreakthroughDeathPreview(state, person).applies, false);
});

test('successful breakthrough applies death and tag-12 survival outcomes with an injectable random draw', () => {
  const deadState = game();
  deadState.nativeYearCache = 10;
  const doomed = deadState.disciples[0];
  Object.assign(doomed, { realm: 2, layer: 1, exp: PROTOTYPE_CONFIG.expThresholds[2] });
  Object.assign(doomed, { job: 'herbs', nativeJob: 300 });
  const survivingPartner = deadState.disciples[1];
  markCompleteNativeRelationships(doomed);
  Object.assign(doomed, { sexCode: 3, partnerId: survivingPartner.id, apprenticeIds: [] });
  markCompleteNativeRelationships(survivingPartner);
  Object.assign(survivingPartner, { sexCode: 4, partnerId: doomed.id });
  assert.equal(equipItem(deadState, doomed.id, 1).ok, true);
  doomed.effects[0][9] = 100;
  const death = attemptBreakthrough(deadState, doomed.id, 0, () => 0);
  assert.equal(death.success, true);
  assert.equal(death.died, true);
  assert.equal(death.deathRisk.checked, true);
  assert.equal(doomed.realm, 2);
  assert.equal(doomed.layer, 2);
  assert.equal(doomed.alive, false);
  assert.equal(death.deathSideEffects.status, 'applied-known-death-side-effects');
  assert.equal(death.deathSideEffects.legacyEffect.status, 'no-native-legacy');
  assert.deepEqual(doomed.equipmentIds, Array(NATIVE_EQUIPMENT_SLOT_COUNT).fill(null));
  assert.equal(getEquipmentOwner(deadState, deadState.equipment.find(({ id }) => id === 1)), -1,
    'the verified no-apprentice deadfly path returns the deceased person’s equipment to stock');
  assert.equal(doomed.nativeJob, 0, 'deadfly clears native role codes at or above 2');
  assert.equal(doomed.job, 'cultivate', 'cleared native roles map to the prototype unassigned role');
  assert.deepEqual(deadState.nativeHistoryEvents.find(({ eventId }) => eventId === 74)?.payload, [74, 300],
    'deadfly records the vacant native role code');
  assert.ok(deadState.nativeHistoryEvents.filter(({ eventId }) => [20, 48, 74].includes(eventId))
    .every(({ nativeYear, nativeYearKnown }) => nativeYear === 10 && nativeYearKnown === true),
  'death, relation, and vacancy records capture the same event-time year cache');
  assert.deepEqual(deadState.nativeHistoryEvents.filter(({ relatedPersonId }) => relatedPersonId === doomed.id)
    .map(({ eventId }) => eventId), [20], 'breakthrough death calls dead(-1) without checkprot’s caller-owned event 2');
  assert.deepEqual(deadState.nativeHistoryEvents.filter(({ relatedPersonId }) => relatedPersonId === survivingPartner.id)
    .map(({ eventId }) => eventId), [48], 'known partner relations receive the native low-roll death effect');
  assert.equal(isValidGameSave(deadState), true);

  const rebirthState = game();
  rebirthState.nativeYearCache = 12;
  const reborn = rebirthState.disciples[0];
  Object.assign(reborn, { realm: 2, layer: 1, exp: PROTOTYPE_CONFIG.expThresholds[2], tags: [12] });
  reborn.effects[0][9] = 100;
  const protectedResult = attemptBreakthrough(rebirthState, reborn.id, 0, () => 0);
  assert.equal(protectedResult.ok, true);
  assert.equal(protectedResult.success, true, 'tag-12 protection continues as a successful breakthrough outcome');
  assert.equal(protectedResult.protected, true);
  assert.equal(reborn.alive, true);
  assert.equal(reborn.attack, 1);
  assert.equal(reborn.injury, 1);
  assert.deepEqual(protectedResult.survivalEvent, {
    eventId: NATIVE_TAG12_SURVIVAL_EVENT,
    personalHistoryRecorded: true,
    sectHistoryRecorded: true,
  });
  assert.deepEqual(reborn.nativeHistoryEvents.map(({ eventId }) => eventId), [NATIVE_TAG12_SURVIVAL_EVENT]);
  assert.deepEqual(rebirthState.nativeHistoryEvents.map(({ eventId, relatedPersonId, payload }) => ({ eventId, relatedPersonId, payload })), [
    { eventId: NATIVE_TAG12_SURVIVAL_EVENT, relatedPersonId: reborn.id, payload: [NATIVE_TAG12_SURVIVAL_EVENT, reborn.id] },
  ]);
  assert.ok(reborn.nativeHistoryEvents.at(-1).nativeYear === 12
    && reborn.nativeHistoryEvents.at(-1).nativeYearKnown === true);
  assert.ok(rebirthState.nativeHistoryEvents.at(-1).nativeYear === 12
    && rebirthState.nativeHistoryEvents.at(-1).nativeYearKnown === true);
  assert.equal(rebirthState.nativeHistoryEvents.some(({ eventId }) => [20, 47, 48, 49, 74].includes(eventId)), false,
    'the tag-12 branch records survival and does not enter person.dead fallout');
  assert.match(protectedResult.message, /重生特質使其保命/);
  assert.equal(isValidGameSave(rebirthState), true);
});

test('person.deadfly inherits from an independently known apprentice list and writes native events 7, 17', () => {
  const state = game();
  const deceased = state.disciples[0];
  const heir = state.disciples[1];
  const condition = {
    c0: Array(2).fill(1),
    c1: Array(8).fill(1),
    c2: Array(8).fill(1),
    c3: Array(9).fill(1),
    c4: Array(6).fill(1),
  };
  const effect = Array(NATIVE_PERSON_EFFECT_LENGTH).fill(0);
  effect[8] = 30;
  effect[9] = -10;
  effect[10] = 100;
  state.nativeLegacyRecords = [{ id: 41, cond: condition, effect }];
  Object.assign(deceased, {
    realm: 2, layer: 1, exp: PROTOTYPE_CONFIG.expThresholds[2], tags: [],
    nativeJob: 0, nativeLegacyId: 41,
    nativeRelationshipsKnown: false, nativeConstructorListsKnown: false,
    nativeApprenticesKnown: true, sexCode: 3, apprenticeIds: [heir.id],
  });
  Object.assign(heir, {
    nativeLegacyId: -1,
    nativeLinggenFlags: [true, true, false, false, false, false, false, false],
    linggenId: 0,
    nativeLevelL: 0,
  });
  deceased.effects[0][9] = 100;

  const result = attemptBreakthrough(state, deceased.id, 0, () => 0);

  assert.equal(result.died, true);
  assert.equal(result.deathSideEffects.legacyEffect.status, 'inherited');
  assert.deepEqual(result.deathSideEffects.legacyEffect.inheritedPersonIds, [heir.id]);
  assert.equal(heir.nativeLegacyId, 41);
  assert.deepEqual(heir.effects[2], [0, 0, 0, 0, 0, 0, 0, 0, 30, -10, 100]);
  assert.ok(deceased.nativeHistoryEvents.some((entry) => entry.eventId === 17
    && entry.heirPersonId === heir.id && entry.legacyId === 41));
  assert.ok(heir.nativeHistoryEvents.some((entry) => entry.eventId === 7
    && entry.sourcePersonId === deceased.id && entry.legacyId === 41));
  assert.deepEqual(state.nativeHistoryEvents.find((entry) => entry.eventId === 17)?.payload,
    [17, deceased.id, heir.id, 41]);
  assert.equal(state.nativeHistoryEvents.some((entry) => entry.eventId === 18), false,
    'one successful inheritance prevents the no-recipient event');
  assert.ok(state.log.some((entry) => entry.title === '傳承承接' && entry.body.includes(heir.name)),
    'the chronicle displays the resolved inheritance outcome');
  assert.equal(isValidGameSave(state), true);
});

test('native accepted lvup records personal event 22 with the known post-level and stage', () => {
  const state = game();
  const person = state.disciples[0];
  state.nativeSaveMaps = { ints: { year: 12, tianti: 20 } };
  Object.assign(person, {
    realm: 2,
    layer: 1,
    nativeLevelL: 2,
    nativeLevelS: 1,
    exp: PROTOTYPE_CONFIG.expThresholds[2],
    fu: 0,
    nativeFuKnown: true,
    nativeLinggenFlags: Array(8).fill(false),
    nativeEffectsKnown: true,
    nativeRelationshipsKnown: true,
    nativePartnerKnown: true,
    partnerId: null,
    tags: [],
  });
  markCompleteNativeRelationships(person);
  let valueDraws = 0;
  const rng = () => { valueDraws += 1; return 0.5; };
  rng.rangeInt = () => 7;

  const result = gameApi.attemptBreakthrough(state, person.id, 0, rng, { nativeLevelUp: true });

  assert.equal(result.success, true);
  assert.deepEqual(result.nativeOutcomeHistory, {
    status: 'recorded-native-lvup-history', eventId: 22, payload: [22, 2, 2],
  });
  assert.deepEqual(person.nativeHistoryEvents.at(-1).nativeInputPayload, [12, 22, 2, 2]);
  assert.equal(gameApi.isValidNativePersonHistoryRecord(person.nativeHistoryEvents.at(-1)), true);
  assert.equal(valueDraws, 0, 'accepted lvup uses the supplied rate roll and consumes no follow-up Random.value');
});

test('person.deadfly emits event 18 only after a known roster has no matching empty-legacy apprentice', () => {
  const state = game();
  const deceased = markCompleteNativeRelationships(state.disciples[0]);
  const occupiedApprentice = state.disciples[1];
  const conditionMismatch = state.disciples[3];
  const condition = {
    c0: Array(2).fill(1),
    c1: Array(8).fill(1),
    c2: Array(8).fill(1),
    c3: Array(9).fill(1),
    c4: Array(6).fill(1),
  };
  condition.c1[0] = 2;
  state.nativeLegacyRecords = [{ id: 42, cond: condition, effect: Array(NATIVE_PERSON_EFFECT_LENGTH).fill(0) }];
  Object.assign(deceased, {
    realm: 2, layer: 1, exp: PROTOTYPE_CONFIG.expThresholds[2], tags: [],
    nativeJob: 0, nativeLegacyId: 42,
    nativeRelationshipsKnown: true, sexCode: 3, apprenticeIds: [occupiedApprentice.id, conditionMismatch.id],
  });
  occupiedApprentice.nativeLegacyId = 5;
  conditionMismatch.nativeLegacyId = -1;
  conditionMismatch.nativeLinggenFlags = Array(8).fill(false);
  deceased.effects[0][9] = 100;

  const result = attemptBreakthrough(state, deceased.id, 0, () => 0);

  assert.equal(result.deathSideEffects.legacyEffect.status, 'no-eligible-apprentice');
  assert.deepEqual(deceased.nativeHistoryEvents.find((entry) => entry.eventId === 18)?.legacyId, 42);
  assert.deepEqual(state.nativeHistoryEvents.find((entry) => entry.eventId === 18)?.payload,
    [18, deceased.id, 42]);
  assert.ok(state.log.some((entry) => entry.title === '傳承無人承接'),
    'the chronicle displays a fully resolved no-recipient outcome');
  assert.equal(state.nativeHistoryEvents.some((entry) => entry.eventId === 17), false);
  assert.equal(isValidGameSave(state), true);
});

test('person.deadfly leaves missing legacy inputs unknown and does not invent event 18', () => {
  const state = game();
  const deceased = markCompleteNativeRelationships(state.disciples[0]);
  const apprentice = state.disciples[1];
  const condition = {
    c0: Array(2).fill(1),
    c1: Array(8).fill(1),
    c2: Array(8).fill(1),
    c3: Array(9).fill(1),
    c4: Array(6).fill(1),
  };
  state.nativeLegacyRecords = [{ id: 43, cond: condition, effect: Array(NATIVE_PERSON_EFFECT_LENGTH).fill(0) }];
  Object.assign(deceased, {
    realm: 2, layer: 1, exp: PROTOTYPE_CONFIG.expThresholds[2], tags: [],
    nativeJob: 0, nativeLegacyId: 43,
    nativeRelationshipsKnown: true, sexCode: 3, apprenticeIds: [apprentice.id],
  });
  delete apprentice.nativeLegacyId;
  deceased.effects[0][9] = 100;

  const result = attemptBreakthrough(state, deceased.id, 0, () => 0);

  assert.equal(result.deathSideEffects.legacyEffect.status, 'unknown-inheritance-outcome');
  assert.deepEqual(result.deathSideEffects.unresolvedLegacyPersonIds, [apprentice.id]);
  assert.equal(apprentice.nativeLegacyId, undefined);
  assert.equal(state.nativeHistoryEvents.some((entry) => [17, 18].includes(entry.eventId)), false);
  assert.equal(isValidGameSave(state), true, 'older saves may omit the native legacy ID and remain loadable');

  const invalidRecordSave = structuredClone(state);
  invalidRecordSave.nativeLegacyRecords[0].cond.c4.pop();
  assert.equal(isValidGameSave(invalidRecordSave), false, 'malformed native condition vectors are rejected');

  const version20Save = game();
  version20Save.version = 20;
  for (const person of version20Save.disciples) {
    delete person.nativeLegacyId;
    delete person.nativeLegacyIdKnown;
  }
  delete version20Save.nativeLegacyRecords;
  const olderSaveCase = migrateGameSave(version20Save);
  assert.ok(olderSaveCase, 'v20 data with no native legacy fields remains a valid migrated save');
  const olderSource = olderSaveCase.disciples[0];
  markCompleteNativeRelationships(olderSource);
  Object.assign(olderSource, {
    realm: 2, layer: 1, exp: PROTOTYPE_CONFIG.expThresholds[2], tags: [],
    nativeJob: 0, sexCode: 3, apprenticeIds: [],
  });
  olderSource.effects[0][9] = 100;
  const olderDeath = attemptBreakthrough(olderSaveCase, olderSource.id, 0, () => 0);
  assert.equal(olderDeath.deathSideEffects.legacyEffect.status, 'unknown-source-legacy-id');
  assert.equal(olderSource.nativeLegacyId, undefined,
    'loading an older prototype save must not infer that its native legacy field was -1');
  assert.equal(olderSaveCase.nativeHistoryEvents.some((entry) => [17, 18].includes(entry.eventId)), false);
  assert.equal(isValidGameSave(olderSaveCase), true);
});

test('lvup consumes one local risk draw only after a successful breakthrough', () => {
  const state = game();
  const person = state.disciples[0];
  person.exp = PROTOTYPE_CONFIG.expThresholds[0];
  let draws = 0;
  assert.equal(attemptBreakthrough(state, person.id, 0, () => { draws += 1; return 0.5; }).success, true);
  assert.equal(draws, 1, 'native Random.get_value is fetched before the post-lvup stage gate');

  const failed = game();
  failed.disciples[0].exp = PROTOTYPE_CONFIG.expThresholds[0];
  failed.disciples[0].tags = [];
  failed.config.breakthroughRates[0][failed.disciples[0].layer] = 0;
  draws = 0;
  assert.equal(attemptBreakthrough(failed, 1, 0, () => { draws += 1; return 0; }).success, false);
  assert.equal(draws, 0, 'failed breakthroughs never enter the post-success death branch');
});

test('breakthrough rejects invalid percentage rolls without changing the disciple', () => {
  for (const invalidRoll of [null, '0', true, Number.NaN, Number.POSITIVE_INFINITY, -0.01, 100.01]) {
    const state = game();
    const person = state.disciples[0];
    person.exp = PROTOTYPE_CONFIG.expThresholds[0];
    const before = structuredClone(person);

    const result = attemptBreakthrough(state, person.id, invalidRoll, () => 0);

    assert.equal(result.status, 'unknown-rng', `invalid roll ${String(invalidRoll)} remains unknown`);
    assert.equal(result.reason, 'breakthrough-roll-out-of-range');
    assert.match(result.message, /隨機結果無法確認/);
    assert.deepEqual(person, before, 'an invalid gate must not choose success or failure mutations');
  }
});

test('advanceSeason stops the disciple tail when the automatic breakthrough roll is invalid', () => {
  const state = game();
  const person = state.disciples[0];
  state.disciples = [person];
  person.exp = PROTOTYPE_CONFIG.expThresholds[0];
  const originalLayer = person.layer;
  const originalAge = person.age;
  let draws = 0;
  const rng = () => {
    draws += 1;
    return draws === 1 ? null : 0.99;
  };

  const result = nativeAdvanceSeason(state, rng);

  assert.deepEqual(result.nativeBreakthroughUnknowns.map(({ personId, stage, randomFailure }) => ({
    personId, stage, randomFailure,
  })), [{
    personId: person.id,
    stage: 'automatic-breakthrough-roll',
    randomFailure: { ok: false, reason: 'random-value-out-of-range', sample: null },
  }]);
  assert.equal(person.layer, originalLayer, 'the malformed draw cannot fabricate breakthrough success');
  assert.ok(person.exp > PROTOTYPE_CONFIG.expThresholds[0],
    'the known experience prefix before lvup remains applied');
  assert.equal(person.age, originalAge, 'the unknown lvup branch does not run its mutually exclusive suffix');
  assert.equal(draws, 1, 'the invalid breakthrough gate runs before later adday RNG routes');
});

test('native person.lvup fails on an equal 100 roll and applies mapped failure resets', () => {
  const state = game();
  const person = state.disciples[0];
  state.nativeRootEffectKnown = true;
  state.rootEffect = Array(11).fill(0);
  Object.assign(person, {
    alive: true,
    leave: false,
    guest: false,
    fly: false,
    realm: 0,
    layer: 0,
    nativeLevelL: 0,
    nativeLevelS: 0,
    exp: state.config.expThresholds[0],
    feel: 7,
    fu: 4,
    nativeFuKnown: true,
    nativeLvupTime: 11,
    nativeOnChange: false,
    dan: 2,
    tags: [],
    effects: Array.from({ length: 3 }, () => Array(10).fill(0)),
    nativeEffectsKnown: true,
    nativeRelationshipsKnown: true,
    nativePartnerKnown: true,
    partnerId: null,
  });

  const rate = gameApi.calculateNativeLevelUpSuccessRate(state, person);
  assert.equal(rate.rate, 100);
  assert.equal(rate.estimated, false);
  let riskDraws = 0;
  const result = attemptBreakthrough(state, person.id, 100, () => {
    riskDraws += 1;
    return 0;
  }, { nativeLevelUp: true });

  assert.equal(result.success, false,
    'the shipped lvup failure branch includes equality: the random roll is at least the cached rate');
  assert.equal(person.exp, 0, 'the native failure branch clears experience');
  assert.equal(person.dan, 2, 'the native failure branch does not clear the pill bonus');
  assert.equal(person.feel, 0, 'the common native failure tail clears feel');
  assert.equal(person.fu, 0, 'the common native failure tail clears _fu');
  assert.equal(person.nativeFuKnown, true);
  assert.equal(person.nativeOnChange, true, 'the common native failure tail marks the person changed');
  assert.equal(person.nativeLvupTime, 11, 'the failure tail does not clear lvuptime');
  assert.equal(result.nativeFailureTail.stage.status, 'known-unchanged');
  assert.equal(riskDraws, 1,
    'the native failure branch still consumes Random.value before checking the current death gate');
});

test('native failed lvup consumes its post-roll sample and can trigger the current death gate', () => {
  const state = game();
  const person = state.disciples[0];
  state.nativeRootEffectKnown = true;
  state.rootEffect = Array(11).fill(0);
  Object.assign(person, {
    alive: true,
    leave: false,
    guest: false,
    fly: false,
    realm: 2,
    layer: 2,
    nativeLevelL: 2,
    nativeLevelS: 2,
    exp: state.config.expThresholds[2],
    feel: 6,
    fu: 5,
    nativeFuKnown: true,
    dan: 2,
    tags: [],
    effects: Array.from({ length: 3 }, () => Array(10).fill(0)),
    nativeEffectsKnown: true,
    nativeRelationshipsKnown: true,
    nativePartnerKnown: true,
    partnerId: null,
    nativeLegacyId: -1,
  });
  person.effects[0][9] = 100;
  const successRate = gameApi.calculateNativeLevelUpSuccessRate(state, person);
  const deathRate = gameApi.calculateNativeBreakthroughDeathRate(state, person);
  assert.ok(successRate.rate > 0 && successRate.rate < 100);
  assert.ok(deathRate.rate > 0);

  const samples = [0, 0.99, 0.99, 0.99];
  const result = attemptBreakthrough(state, person.id, successRate.rate, () => samples.shift() ?? 0.99,
    { nativeLevelUp: true });

  assert.equal(result.success, false, 'an equal lvup-rate roll is rejected');
  assert.equal(result.died, true);
  assert.equal(result.deathRisk.status, 'native-failure-death-triggered');
  assert.equal(person.alive, false);
  assert.equal(person.exp, state.config.expThresholds[2],
    'the native death return occurs before the common failed-exp reset');
  assert.equal(person.feel, 6, 'the non-guest death return bypasses the failure-tail feel reset');
  assert.equal(person.fu, 5, 'the non-guest death return bypasses the failure-tail _fu reset');
  assert.equal(person.dan, 2, 'the failure path does not clear _dan');
});

test('native failed lvup tag 12 survival rejoins the mapped stage and scalar reset tail', () => {
  const state = game();
  const person = state.disciples[0];
  state.nativeRootEffectKnown = true;
  state.rootEffect = Array(11).fill(0);
  Object.assign(person, {
    alive: true,
    leave: false,
    guest: false,
    fly: false,
    realm: 2,
    layer: 2,
    nativeLevelL: 2,
    nativeLevelS: 2,
    exp: state.config.expThresholds[2],
    feel: 8,
    fu: 5,
    nativeFuKnown: true,
    nativeLvupTime: 13,
    dan: 2,
    tags: [12],
    effects: Array.from({ length: 3 }, () => Array(10).fill(0)),
    nativeEffectsKnown: true,
    nativeRelationshipsKnown: true,
    nativePartnerKnown: true,
    partnerId: null,
  });
  person.effects[0][9] = 100;
  const rate = gameApi.calculateNativeLevelUpSuccessRate(state, person).rate;
  let draws = 0;
  const result = attemptBreakthrough(state, person.id, rate, () => {
    draws += 1;
    return 0;
  }, { nativeLevelUp: true });

  assert.equal(result.success, false);
  assert.equal(result.protected, true);
  assert.equal(result.died, undefined);
  assert.equal(person.alive, true);
  assert.equal(person.attack, 1);
  assert.equal(person.nativeLevelS, 3);
  assert.equal(person.layer, 3);
  assert.equal(person.exp, 0);
  assert.equal(person.feel, 0);
  assert.equal(person.fu, 0);
  assert.equal(person.dan, 2);
  assert.equal(person.nativeLvupTime, 13);
  assert.equal(person.nativeOnChange, true);
  assert.equal(result.nativeFailureTail.stage.finalStage, 3);
  assert.equal(draws, 1);
});

test('native lvup with an incomplete tag list reports unknown without applying either outcome', () => {
  const state = game();
  const person = state.disciples[0];
  Object.assign(person, {
    alive: true,
    leave: false,
    guest: false,
    fly: false,
    realm: 2,
    layer: 2,
    nativeLevelL: 2,
    nativeLevelS: 2,
    exp: state.config.expThresholds[2],
    feel: 8,
    fu: 5,
    nativeFuKnown: true,
    nativeLvupTime: 13,
    dan: 2,
    tags: [12],
    nativeTagsKnown: false,
  });
  const before = structuredClone({ person, resources: state.resources, log: state.log });
  let deathDraws = 0;

  const result = attemptBreakthrough(state, person.id, 0, () => {
    deathDraws += 1;
    return 0;
  }, { nativeLevelUp: true });

  assert.equal(result.status, 'unknown-native-tags');
  assert.equal(result.success, false);
  assert.equal(deathDraws, 0);
  assert.deepEqual({ person, resources: state.resources, log: state.log }, before);
  assert.equal(calculateNativeBreakthroughDeathRate(state, person).rate, null);

  const incompleteRateState = game();
  const incompleteRatePerson = incompleteRateState.disciples[0];
  Object.assign(incompleteRatePerson, {
    nativeTagsKnown: true,
    realm: 2,
    layer: 2,
    nativeLevelL: 2,
    nativeLevelS: 2,
    exp: incompleteRateState.config.expThresholds[2],
    feel: 8,
    dan: 2,
    injury: 0,
    attack: incompleteRatePerson.maxAttack,
    effects: [[], [], []],
  });
  const incompleteRateBefore = structuredClone(incompleteRatePerson);
  const incompleteRateResult = attemptBreakthrough(
    incompleteRateState, incompleteRatePerson.id, 0, () => 0, { nativeLevelUp: true },
  );
  assert.equal(incompleteRateResult.status, 'unknown-native-level-up-success-rate-inputs');
  assert.deepEqual(incompleteRatePerson, incompleteRateBefore,
    'missing native rate inputs do not fall back to the estimated prototype chance');
});

test('native failed lvup normalizes low native levels from stage 8 or higher to stage 9', () => {
  const state = game();
  const person = state.disciples[0];
  state.nativeRootEffectKnown = true;
  state.rootEffect = Array(11).fill(0);
  Object.assign(person, {
    alive: true,
    leave: false,
    guest: false,
    fly: false,
    realm: 0,
    layer: 8,
    nativeLevelL: 0,
    nativeLevelS: 8,
    exp: state.config.expThresholds[0],
    feel: 4,
    fu: 100,
    nativeFuKnown: true,
    dan: 1,
    tags: [],
    effects: Array.from({ length: 3 }, () => Array(10).fill(0)),
    nativeEffectsKnown: true,
    nativeRelationshipsKnown: true,
    nativePartnerKnown: true,
    partnerId: null,
  });
  const rate = gameApi.calculateNativeLevelUpSuccessRate(state, person).rate;
  const deathRate = gameApi.calculateNativeBreakthroughDeathRate(state, person);
  assert.equal(deathRate.rate, 0, 'the large _fu term clamps the death rate to zero for this branch fixture');

  const result = attemptBreakthrough(state, person.id, rate, () => 0, { nativeLevelUp: true });

  assert.equal(result.success, false, 'equality with the computed rate takes the failed branch');
  assert.equal(result.died, undefined);
  assert.equal(person.nativeLevelS, 9);
  assert.equal(person.layer, 9);
  assert.equal(person.exp, 0);
  assert.equal(person.feel, 0);
  assert.equal(person.fu, 0);
  assert.equal(person.dan, 1);
});

test('native guest failed lvup death uses set_live and rejoins the common failure tail', () => {
  const state = game();
  const person = state.disciples[0];
  state.nativeRootEffectKnown = true;
  state.rootEffect = Array(11).fill(0);
  Object.assign(person, {
    alive: true,
    leave: false,
    guest: true,
    fly: false,
    realm: 2,
    layer: 2,
    nativeLevelL: 2,
    nativeLevelS: 2,
    exp: state.config.expThresholds[2],
    feel: 8,
    fu: 5,
    nativeFuKnown: true,
    dan: 2,
    tags: [],
    effects: Array.from({ length: 3 }, () => Array(10).fill(0)),
    nativeEffectsKnown: true,
    nativeRelationshipsKnown: true,
    nativePartnerKnown: true,
    partnerId: null,
  });
  person.effects[0][9] = 100;
  const rate = gameApi.calculateNativeLevelUpSuccessRate(state, person).rate;
  const result = attemptBreakthrough(state, person.id, rate, () => 0, { nativeLevelUp: true });

  assert.equal(result.success, false);
  assert.equal(result.died, true);
  assert.equal(result.deathSideEffects.status, 'applied-known-deadperson-append');
  assert.equal(person.alive, false);
  assert.equal(person.nativeLevelS, 3);
  assert.equal(person.exp, 0);
  assert.equal(person.feel, 0);
  assert.equal(person.fu, 0);
  assert.equal(person.dan, 2);
  assert.equal(person.nativeOnChange, true);
  assert.deepEqual(state.nativeDeadPersonIds, [person.id],
    'the post-load death setter queues the person in the native deadperson list');
});

test('automatic xun breakthrough carries the supplied RNG through death resolution and skips dead-person recovery', () => {
  const state = game();
  const person = markPartnerUnresolved(markKnownNoPartner(state.disciples[0]));
  state.disciples = [person];
  Object.assign(person, {
    realm: 2,
    layer: 1,
    exp: PROTOTYPE_CONFIG.expThresholds[2],
    age: 40,
    agecount: 1,
    tags: [],
  });
  person.effects[0][9] = 100;
  const rolls = [0, 0, 0];

  advanceSeason(state, () => rolls.shift() ?? 0.99);

  assert.equal(person.realm, 2);
  assert.equal(person.layer, 2);
  assert.equal(person.alive, false);
  assert.equal(person.age, 40, 'successful lvup returns before death handling, and dead records are not aged');
  assert.equal(person.agecount, 1);
});

test('all disciple trait labels and descriptions match the native Traditional Chinese localization', (t) => {
  const locale = readPrivateLocale(t);
  if (locale === null) return;
  const traitIds = Object.keys(locale)
    .filter((key) => /^tag\d+$/.test(key))
    .map((key) => Number(key.slice(3)))
    .sort((left, right) => left - right);

  assert.deepEqual(Object.keys(TRAITS).map(Number).sort((left, right) => left - right), traitIds);
  for (const id of traitIds) {
    assert.deepEqual(TRAITS[id], {
      name: locale[`tag${id}`],
      description: locale[`tag${id}c`],
    }, `trait ${id} must keep the original displayed name and description`);
  }
});

test('native job code families decode to the exact localized title at every range boundary', (t) => {
  const locale = readPrivateLocale(t);
  if (locale === null) return;
  const expected = [
    [-1, '除魔隊隊員'], [0, '無'], [1, '掌門'],
    [2, '伏魔峰峰主'], [3, '神藥峰峰主'], [4, '靈礦峰峰主'], [5, '丹鼎峰峰主'], [6, '百器峰峰主'],
    [20, '伏魔峰領隊'], [29, '伏魔峰領隊'],
    [30, '神藥峰藥田總管'], [39, '神藥峰藥田總管'],
    [40, '靈礦峰礦道總管'], [49, '靈礦峰礦道總管'],
    [50, '丹鼎峰丹閣閣主'], [59, '丹鼎峰丹閣閣主'],
    [60, '百器峰器樓樓主'], [69, '百器峰器樓樓主'],
    [200, '伏魔峰副手'], [299, '伏魔峰副手'],
    [300, '神藥峰藥田副手'], [399, '神藥峰藥田副手'],
    [400, '靈礦峰礦道副手'], [499, '靈礦峰礦道副手'],
    [500, '丹鼎峰丹閣副手'], [599, '丹鼎峰丹閣副手'],
    [600, '百器峰器樓副手'], [699, '百器峰器樓副手'],
  ];
  for (const [code, title] of expected) assert.equal(getNativeJobRole(code).title, title, `native _job=${code}`);
  assert.equal(getNativeJobRole(30).title, `${locale.w3}${locale.job7}${locale.job8}`);
  assert.equal(getNativeJobRole(40).title, `${locale.w4}${locale.job11}${locale.job8}`);
  assert.equal(getNativeJobRole(50).title, `${locale.w5}${locale.job12}${locale.job13}`);
  assert.equal(getNativeJobRole(60).title, `${locale.w6}${locale.job14}${locale.job15}`);
  assert.equal(getNativeJobRole(300).title, `${locale.w3}${locale.job7}${locale.job9}`);
  assert.equal(getNativeJobRole(400).title, `${locale.w4}${locale.job11}${locale.job9}`);
  assert.equal(getNativeJobRole(500).title, `${locale.w5}${locale.job12}${locale.job9}`);
  assert.equal(getNativeJobRole(600).title, `${locale.w6}${locale.job14}${locale.job9}`);
  assert.equal(getNativeJobRole(30).id, 'herb-manager');
  assert.equal(getNativeJobRole(300).id, 'herb-assistant');
  assert.equal(getNativeJobRole(700).id, 'unknown');
  assert.deepEqual(['cultivate', 'guard', 'herbs', 'mining', 'alchemy', 'forge'].map(nativeJobCodeForAction), [0, -1, 300, 400, 500, 600]);
  assert.equal(allocateNativeJobCodeForAction('herbs', [{ id: 1, nativeJob: 300 }]), 301);
  assert.equal(allocateNativeJobCodeForAction('herbs', [{ id: 1, nativeJob: 300 }], [1]), 300);
  assert.equal(allocateNativeJobCodeForAction('cultivate', []), 0);
  assert.equal(allocateNativeJobCodeForAction('herbs', Array.from({ length: 100 }, (_, id) => ({ id, nativeJob: 300 + id }))), null);
  assert.deepEqual(decodeNativeJobPath(-1), { kind: 'sentinel', code: -1 });
  assert.deepEqual(decodeNativeJobPath(6), { kind: 'direct', index: 6 });
  assert.deepEqual(decodeNativeJobPath(39), { kind: 'two-level', group: 3, slot: 9 });
  assert.deepEqual(decodeNativeJobPath(349), { kind: 'three-level', group: 3, subgroup: 4, slot: 9 });
  assert.deepEqual(decodeNativeJobPath(999), { kind: 'three-level', group: 9, subgroup: 9, slot: 9 });
  assert.deepEqual(decodeNativeJobPath(1000), { kind: 'out-of-range', code: 1000 });
  assert.deepEqual(decodeNativeWorkRoleCode(3), { kind: 'base-boss', workType: 3, key: 'work3boss' });
  assert.deepEqual(decodeNativeWorkRoleCode(35), {
    kind: 'target-boss', workType: 3, targetIndex: 5, key: 'work3tar5boss',
  });
  assert.deepEqual(decodeNativeWorkRoleCode(357), {
    kind: 'target-person', workType: 3, targetIndex: 5, personIndex: 7, key: 'work3tar5p7',
  });
  assert.equal(encodeNativeWorkRoleCode(3), 3);
  assert.equal(encodeNativeWorkRoleCode(3, 5), 35);
  assert.equal(encodeNativeWorkRoleCode(3, 5, 7), 357);
  assert.equal(encodeNativeWorkRoleCode(3, 10), null);
  assert.equal(allocateNativeJobCodeForAction('herbs', [], [], null, 1), 310);
});

test('native work role keys and retarspeed slot iteration match pinned analysis', () => {
  const evidence = nativeWorkRolePathEvidence.method;
  assert.equal(evidence.managed_signature, 'System.Void setjob(System.Int32 num, System.Int32 p0n)');
  assert.deepEqual(evidence.range_dispatch.map(({ range, builder }) => ({ range, builder })), [
    { range: '2-9', builder: 'work{code}boss' },
    { range: '10-99', builder: 'work{workType}tar{target}boss' },
    { range: '100-999', builder: 'work{workType}tar{target}p{member}' },
    { range: 'below 2 or above 999', builder: undefined },
  ]);
  assert.deepEqual(decodeNativeWorkRoleCode(30), {
    kind: 'target-boss', workType: 3, targetIndex: 0, key: 'work3tar0boss',
  });
  assert.deepEqual(decodeNativeWorkRoleCode(310), {
    kind: 'target-person', workType: 3, targetIndex: 1, personIndex: 0, key: 'work3tar1p0',
  });
  assert.equal(evidence.decoded_examples.find(({ code }) => code === 357)?.key, 'work3tar5p7');
  assert.ok(nativeWorkRolePathEvidence.scope_limits.some((limit) => limit.includes('visible products')));

  const baseBossPicker = nativeWorkRolePathEvidence.base_boss_picker;
  assert.equal(baseBossPicker.render_method.entry_address, '0xba77dc');
  assert.equal(baseBossPicker.render_method.callee, 'root.showworkboss(num)');
  assert.equal(baseBossPicker.chooser_callback.role_code_capture_instruction, '0xbee6b0');
  assert.equal(baseBossPicker.chooser_callback.sort_argument, 0);
  assert.equal(baseBossPicker.shared_chooser.entry_address, '0xbb3770');
  assert.match(baseBossPicker.shared_chooser.candidate_gate, /_job >= 1/);

  const iteration = nativeWorkRolePathEvidence.retarspeed_slot_iteration;
  assert.equal(iteration.managed_signature, 'System.Int32 retarspeed(System.Int32 num, System.Int32 tar)');
  assert.equal(iteration.entry_address, '0xbafacc');
  assert.equal(iteration.observed_iteration.index_range, 'zero-based index i while i < lv');
  assert.equal(iteration.observed_iteration.unresolved_member_path.sentinel_value, -1);
  assert.match(iteration.conclusion, /advances without compacting/);
  const lifecycle = nativeWorkRolePathEvidence.member_slot_lifecycle;
  assert.equal(lifecycle.slot_add_callbacks.length, 2);
  assert.equal(lifecycle.slot_departure.old_role_value_set_to, -1);
  assert.equal(lifecycle.slot_departure.direct_lv_literal_references, 0);
  assert.match(lifecycle.native_post_transition, /append at the current lv index and raise lv/);
  assert.ok(lifecycle.scope_limits.some((limit) => limit.includes('visible target label')));
});

test('native W2 picker role codes map to roster slots independently from selected options', () => {
  assert.equal(nativeW2TeamSlotMappingEvidence.captain_picker.w2_role_code_formula, '20 + rosterSlot');
  assert.equal(nativeW2TeamSlotMappingEvidence.deputy_picker.w2_role_code_formula,
    '200 + rosterSlot * 10 + deputySlot');
  assert.match(nativeW2TeamSlotMappingEvidence.index_semantics.exploration_option, /stored separately/);
  assert.deepEqual(nativeW2TeamSlotMappingEvidence.role_change_transaction.instruction_addresses, {
    vacate_destination: '0x00BB62F0',
    release_previous_role: '0x00BB6354',
    set_selected_person_role: '0x00BB638C',
    write_destination_role: '0x00BB639C',
    refresh: '0x00BB63A4',
    clear_vacated_person_role: '0x00BB67C8',
  });
  assert.match(nativeW2TeamSlotMappingEvidence.role_change_transaction.observed_assignment_order[0], /person\._job to 0/);
  assert.match(nativeW2TeamSlotMappingEvidence.role_change_transaction.clear_path[0], /skips selected-person mutation/);

  const state = game();
  assert.ok(state.disciples.length >= 4, 'fixture has enough records to exercise two W2 slot roles');
  state.nativeSaveMaps = { ints: {
    work21lv: 2,
    work2tar0: 1,
    work2tar0lv: 3,
    work2tar1: 1,
    work2tar1lv: 0,
  } };
  state.disciples[0].nativeJob = 20;
  state.disciples[1].nativeJob = 200;
  state.disciples[2].nativeJob = 202;
  state.disciples[3].nativeJob = 21;

  const first = getNativeW2SlotRoleAssignments(state, 0);
  assert.equal(first.targetValue, 1);
  assert.equal(first.targetName, EXPLORATION_TARGETS[1].name);
  assert.equal(first.captainCandidates[0].id, state.disciples[0].id);
  assert.deepEqual(first.deputies.map(({ slotIndex, candidates }) => [slotIndex, candidates[0]?.id ?? null]), [
    [0, state.disciples[1].id],
    [1, null],
    [2, state.disciples[2].id],
  ], 'p slots retain their native indices and a missing p1 remains a hole');
  const second = getNativeW2SlotRoleAssignments(state, 1);
  assert.equal(second.targetValue, first.targetValue, 'two work slots may select the same visible option');
  assert.equal(second.captainCandidates[0].id, state.disciples[3].id, 'role codes still distinguish roster slots');

  state.nativeSaveMaps.ints.work2tar0lv = 11;
  assert.equal(getNativeW2SlotRoleAssignments(state, 0).reason, 'invalid-deputy-slot-count');
});

test('native W2 role editor follows dischoosejob clearing, reassignment, and append order', () => {
  const state = game();
  const [captain, deputy, replacement] = state.disciples;
  state.nativeSaveMaps = { ints: {
    work21lv: 1,
    work2boss: -1,
    work2tar0: 1,
    work2tar0boss: captain.id,
    work2tar0lv: 1,
    work2tar0p0: deputy.id,
    work3tar0boss: replacement.id,
    work31lv: 1,
    work3tar0lv: 0,
    work5tar0boss: deputy.id,
  }, floats: { work3tar0speed: 1.25, work2tar0speed: 1 } };
  state.nativeFloats = { ...state.nativeSaveMaps.floats };
  captain.nativeJob = 20;
  captain.job = 'guard';
  deputy.nativeJob = 200;
  deputy.job = 'guard';
  replacement.nativeJob = 30;
  replacement.job = 'herbs';
  replacement.nativeWork = Array(7).fill(100);
  replacement.nativeWork[3] = 125;

  const added = addNativeW2DeputySlot(state, 0);
  assert.deepEqual(added, {
    ok: true, key: 'work2tar0p1', countKey: 'work2tar0lv', slotIndex: 1, deputySlotCount: 2,
  });
  assert.equal(state.nativeSaveMaps.ints.work2tar0p1, -1,
    'the native callback initializes the current p slot before incrementing lv');
  assert.equal(state.nativeSaveMaps.ints.work2tar0lv, 2);

  const assigned = setNativeW2SlotRole(state, 0, 'captain', null, replacement.id);
  assert.equal(assigned.ok, true);
  assert.equal(state.nativeSaveMaps.ints.work2tar0boss, replacement.id);
  assert.equal(state.nativeSaveMaps.ints.work3tar0boss, -1,
    'the selected person’s previous role key is released');
  assert.equal(state.nativeSaveMaps.floats.work3tar0speed, 1,
    'moving a W3 manager into W2 refreshes the vacated W3 speed');
  assert.equal(state.nativeFloats.work3tar0speed, 1,
    'the refreshed W3 speed is mirrored into the runtime float projection');
  assert.equal(captain.nativeJob, 0,
    'the previous mapped occupant is cleared by disjob before the new mapping is written');
  assert.equal(replacement.nativeJob, 20);

  const deputyAssigned = setNativeW2SlotRole(state, 0, 'deputy', 1, replacement.id);
  assert.equal(deputyAssigned.ok, true);
  assert.equal(state.nativeSaveMaps.ints.work2tar0p1, replacement.id);
  assert.equal(state.nativeSaveMaps.ints.work2tar0boss, -1);
  assert.equal(replacement.nativeJob, 201);

  const cleared = setNativeW2SlotRole(state, 0, 'deputy', 1, '');
  assert.equal(cleared.ok, true);
  assert.equal(cleared.cleared, true);
  assert.equal(state.nativeSaveMaps.ints.work2tar0p1, -1);
  assert.equal(replacement.nativeJob, 0,
    'clearing a populated role resets its mapped person’s native _job');
  assert.equal(state.nativeSaveMaps.ints.work2tar0lv, 2,
    'clearing a role preserves the native deputy lv and its slot index');

  const lastDeputyCleared = setNativeW2SlotRole(state, 0, 'deputy', 0, '');
  assert.equal(lastDeputyCleared.ok, true);
  assert.equal(state.nativeSaveMaps.ints.work2tar0p0, -1);
  assert.equal(state.nativeSaveMaps.ints.work2tar0boss, -1);
  assert.equal(state.nativeFloats.work2tar0speed, 1,
    'an empty W2 team refreshes to the recovered default retarspeed base 100 / 100');
  assert.equal(state.nativeSaveMaps.floats.work2tar0speed, 1,
    'the baseline speed refresh is written through to the retained native float map');

  const invalidCandidate = setNativeW2SlotRole(state, 0, 'captain', null, captain.id);
  assert.equal(invalidCandidate.ok, false,
    'the recovered chooser excludes people whose native _job is below one');
});

test('fresh-start work boss defaults match the pinned startgame loop', () => {
  const defaults = nativeFreshStartWorkDefaults.work_boss_defaults;
  assert.equal(nativeFreshStartWorkDefaults.status,
    'VERIFIED_STARTGAME_WORK_BOSS_COUNTS_AND_W2_TARGET_DEPUTY_PROGRESS_DEFAULTS');
  assert.equal(nativeFreshStartWorkDefaults.startup.varinit_call_target, '0x00B4EE50');
  assert.equal(defaults.key_pattern, 'work{index}boss');
  assert.equal(defaults.initial_index, 2);
  assert.equal(defaults.exclusive_end, 7);
  assert.deepEqual(defaults.defaults, [2, 3, 4, 5, 6].map((index) => ({ key: `work${index}boss`, value: -1 })));
  assert.match(defaults.fresh_w2_interpretation, /base 100/);
  assert.equal(nativeFreshStartWorkDefaults.fresh_w2_count_default.effective_native_value, 0);
  assert.equal(nativeFreshStartWorkDefaults.fresh_w2_count_default.missing_getter.missing_key_value, 0);
  assert.deepEqual(
    nativeFreshStartWorkDefaults.fresh_w2_w6_count_defaults.effective_native_values_after_direct_startgame_writes,
    { w2: 0, w3: 0, w4: 0, w5: 0, w6: 0 },
  );
  assert.deepEqual(nativeFreshStartWorkDefaults.fresh_w2_w6_count_defaults.direct_w2_w6_key_writes, []);
  assert.match(nativeFreshStartWorkDefaults.fresh_w2_w6_count_defaults.scope, /count-to-disciple mapping are outside this default audit/);
  assert.deepEqual(gameApi.NATIVE_FRESH_START_WORK_INT_DEFAULTS, {
    w2: nativeFreshStartWorkDefaults.fresh_w2_count_default.effective_native_value,
    w3: 0,
    w4: 0,
    w5: 0,
    w6: 0,
    ...Object.fromEntries(defaults.defaults.map(({ key, value }) => [key, value])),
    writer: nativeFreshStartWorkDefaults.other_direct_default.value,
  });
  assert.ok(nativeFreshStartWorkDefaults.limitations.some((limit) => limit.includes('person picker')));
});

test('fresh-start W2 target, deputy and progress maps use the verified zero defaults', () => {
  const evidence = nativeFreshStartWorkDefaults.fresh_w2_target_deputy_progress_defaults;
  assert.equal(evidence.fresh_dictionary_fields.ints.field_offset, '0xA8');
  assert.equal(evidence.fresh_dictionary_fields.floats.field_offset, '0xC8');
  assert.deepEqual(evidence.direct_startgame_setup.direct_target_setup_key_literals, []);
  assert.deepEqual(evidence.direct_startgame_setup.direct_w2_float_setter_instructions, []);
  assert.deepEqual(evidence.missing_key_read_defaults.effective_defaults, {
    work21lv: 0,
    'work2tar{slot}': 0,
    'work2tar{slot}lv': 0,
    'work2tar{slot}speed': 0,
    'work2tar{slot}time{target}': 0,
  });

  const state = game();
  state.nativeSaveMaps = { ints: {}, floats: {} };
  state.nativeFloats = {};
  assert.equal(getNativeWorkTargetSlotExpansion(state, 2).count, 0,
    'an absent work21lv key starts with no active target slots');
  assert.equal(getNativeWorkTargetSelection(state, 2, 0), null,
    'a target choice is not exposed outside an active target slot');
  assert.deepEqual(getNativeW2RosterSlotsForTarget(state, 0), []);

  state.nativeSaveMaps.ints.work21lv = 1;
  assert.equal(getNativeWorkTargetSelection(state, 2, 0), 0,
    'an active slot with no saved selection uses the native integer getter zero');
  const roles = getNativeW2SlotRoleAssignments(state, 0);
  assert.equal(roles.deputySlotCount, 0,
    'an absent deputy count creates no deputy rows');
  assert.deepEqual(roles.deputies, []);

  const update = advanceSeason(state, () => 0.99);
  assert.equal(update.nativeWorkLedger.w2.cwtime.applied, true);
  assert.deepEqual(update.nativeWorkLedger.w2.cwtime.slots.map(({ slotIndex, rate, beforeProgress, progress }) => (
    { slotIndex, rate, beforeProgress, progress }
  )), [{ slotIndex: 0, rate: 0, beforeProgress: 0, progress: 0 }],
  'missing speed and target progress keys read as zero during cwtime');
  assert.equal(state.nativeFloats.work2tar0time0, 0,
    'the normal cwtime write records zero progress for the first active default target');
});

test('peak-master appointments use the five verified direct codes and vacate prior roles', () => {
  const state = game();
  assert.deepEqual(NATIVE_PEAK_MASTER_CODES, [2, 3, 4, 5, 6]);
  assert.equal(assignWorkManager(state, 'herbs', 2), true);
  assert.equal(getWorkManager(state, 'herbs')?.id, 2);

  assert.equal(assignPeakMaster(state, 3, 2), true);
  assert.equal(state.disciples[1].job, 'peak-master');
  assert.equal(state.disciples[1].nativeJob, 3);
  assert.equal(getNativeJobRole(state.disciples[1].nativeJob).title, '神藥峰峰主');
  assert.equal(getPeakMaster(state, 3)?.id, 2);
  assert.equal(getWorkManager(state, 'herbs'), null, 'one native _job code replaces the former manager role');
  assert.equal(isValidGameSave(state), true);

  assert.equal(assignPeakMaster(state, 3, 1), true);
  assert.equal(getPeakMaster(state, 3)?.id, 1);
  assert.equal(state.disciples[1].job, 'cultivate');
  assert.equal(state.disciples[1].nativeJob, 0);
  assert.equal(assignPeakMaster(state, 6, 1), true);
  assert.equal(getPeakMaster(state, 3), null);
  assert.equal(getPeakMaster(state, 6)?.id, 1);
  assert.equal(assignPeakMaster(state, 6, null), true);
  assert.equal(getPeakMaster(state, 6), null);
  assert.equal(state.disciples[0].job, 'cultivate');
  assert.equal(state.disciples[0].nativeJob, 0);
  assert.equal(assignPeakMaster(state, 7, 1), false);

  state.disciples[0].job = 'peak-master';
  state.disciples[0].nativeJob = 6;
  state.disciples[1].job = 'peak-master';
  state.disciples[1].nativeJob = 6;
  assert.equal(isValidGameSave(state), false, 'a peak-master role requires a unique native code');

  const replacementState = game();
  assert.equal(assignPeakMaster(replacementState, 3, 2), true);
  replacementState.disciples[1].alive = false;
  assert.equal(assignPeakMaster(replacementState, 3, 1), true);
  assert.equal(getPeakMaster(replacementState, 3)?.id, 1);
  assert.equal(isValidGameSave(replacementState), true, 'departed historical role holders do not block an active appointment');
});

test('imported peak appointments synchronize native base-boss keys and release prior roles', () => {
  const state = game();
  const [candidate, previousBoss, invalidCandidate] = state.disciples;
  candidate.nativeJob = 50;
  candidate.job = 'alchemy';
  previousBoss.nativeJob = 3;
  previousBoss.job = 'peak-master';
  invalidCandidate.nativeJob = 0;
  invalidCandidate.job = 'cultivate';
  state.nativeFloats = {};
  state.nativeSaveMaps = { ints: {
    work3boss: previousBoss.id,
    work31lv: 0,
    work5tar0boss: candidate.id,
    work51lv: 1,
    work5tar0lv: 0,
    work5tar0: 0,
  } };

  assert.equal(assignPeakMaster(state, 3, candidate.id), true);
  assert.equal(state.nativeSaveMaps.ints.work3boss, candidate.id,
    'the imported role writes the direct work{type}boss map entry');
  assert.equal(state.nativeSaveMaps.ints.work5tar0boss, -1,
    'the candidate’s former native role key is released');
  assert.equal(candidate.nativeJob, 3);
  assert.equal(candidate.job, 'peak-master');
  assert.equal(previousBoss.nativeJob, 0,
    'the previous mapped base boss is released before replacement');
  assert.equal(previousBoss.job, 'cultivate');

  assert.equal(assignPeakMaster(state, 4, invalidCandidate.id), false,
    'the imported native chooser rejects candidates below _job 1');
  assert.equal(assignPeakMaster(state, 3, ''), true);
  assert.equal(state.nativeSaveMaps.ints.work3boss, -1);
  assert.equal(candidate.nativeJob, 0);
});

test('imported target-work managers synchronize role keys and speed ledgers', () => {
  const state = game();
  const [candidate, previousBoss] = state.disciples;
  candidate.nativeJob = 2;
  candidate.job = 'peak-master';
  candidate.nativeWork = Array(7).fill(100);
  candidate.nativeWork[5] = 108;
  previousBoss.nativeJob = 50;
  previousBoss.job = 'alchemy';
  previousBoss.nativeWork = Array(7).fill(100);
  previousBoss.nativeWork[5] = 103;
  state.nativeWorkRosterCounts.alchemy['0'] = 0;
  state.nativeFloats = { work5tar0speed: 0 };
  state.nativeSaveMaps = {
    ints: {
      work2boss: candidate.id,
      work51lv: 1,
      work5tar0: 0,
      work5tar0boss: previousBoss.id,
      work5tar0lv: 0,
    },
    floats: { work5tar0speed: 0 },
  };

  assert.equal(assignWorkManager(state, 'alchemy', candidate.id, 0), true,
    'imported picker candidates follow native _job >= 1 rather than the prototype job label');
  assert.equal(state.nativeSaveMaps.ints.work5tar0boss, candidate.id);
  assert.equal(state.nativeSaveMaps.ints.work2boss, -1,
    'the selected candidate’s previous native role mapping is released');
  assert.equal(candidate.nativeJob, 50);
  assert.equal(candidate.job, 'alchemy');
  assert.equal(previousBoss.nativeJob, 0,
    'the previous mapped manager is cleared by the native role replacement');
  assert.equal(previousBoss.job, 'cultivate');
  assert.equal(state.nativeFloats.work5tar0speed, Math.fround(1.08));
  assert.equal(state.nativeSaveMaps.floats.work5tar0speed, Math.fround(1.08),
    'the refreshed native speed is retained in the serialized source ledger');

  const invalidCandidate = state.disciples[2];
  invalidCandidate.nativeJob = 0;
  invalidCandidate.job = 'alchemy';
  assert.equal(assignWorkManager(state, 'alchemy', invalidCandidate.id, 0), false,
    'imported target pickers reject candidates whose native _job is below one');
  assert.equal(assignWorkManager(state, 'alchemy', '', 0), true);
  assert.equal(state.nativeSaveMaps.ints.work5tar0boss, -1);
  assert.equal(candidate.nativeJob, 0);
  assert.equal(state.nativeFloats.work5tar0speed, 1);
  assert.equal(state.nativeSaveMaps.floats.work5tar0speed, 1,
    'clearing the local manager control refreshes both native speed views');
});

test('generic imported work assignment preserves the independent job1 leader mapping', () => {
  const state = game();
  const [sectMaster, displacedManager] = state.disciples;
  sectMaster.nativeJob = 1;
  sectMaster.job = 'cultivate';
  sectMaster.nativeWork = Array(7).fill(100);
  displacedManager.nativeJob = 50;
  displacedManager.job = 'alchemy';
  displacedManager.nativeWork = Array(7).fill(100);
  state.nativeFloats = {};
  state.nativeSaveMaps = {
    ints: {
      job1: sectMaster.id,
      work51lv: 1,
      work5tar0: 0,
      work5tar0boss: displacedManager.id,
      work5tar0lv: 0,
    },
    floats: {},
  };

  assert.equal(assignWorkManager(state, 'alchemy', sectMaster.id, 0), true);
  assert.equal(state.nativeSaveMaps.ints.job1, sectMaster.id,
    'the shared generic role transition does not clear the dedicated job1 mapping');
  assert.equal(state.sectMasterId, sectMaster.id,
    'the imported sect-master projection remains attached to job1');
  assert.equal(state.nativeSaveMaps.ints.work5tar0boss, sectMaster.id);
  assert.equal(sectMaster.nativeJob, 50);
  assert.equal(displacedManager.nativeJob, 0,
    'the previous target manager is still released through the ordinary role path');
});

test('imported target manager reassignment refreshes every slot after a same-family base boss moves', () => {
  const state = game();
  const [candidate, , previousBoss] = state.disciples;
  candidate.nativeJob = 3;
  candidate.job = 'peak-master';
  candidate.nativeWork = Array(7).fill(100);
  candidate.nativeWork[3] = 120;
  previousBoss.nativeJob = 30;
  previousBoss.job = 'herbs';
  previousBoss.nativeWork = Array(7).fill(100);
  previousBoss.nativeWork[3] = 105;
  state.disciples[1].nativeWork = Array(7).fill(100);
  state.nativeWorkRosterCounts.herbs['0'] = 1;
  state.nativeWorkRosterCounts.herbs['1'] = 0;
  state.nativeFloats = { work3tar0speed: 1.25, work3tar1speed: 1.2 };
  state.nativeSaveMaps = {
    ints: {
      work3boss: candidate.id,
      work31lv: 2,
      work3tar0: 0,
      work3tar0boss: previousBoss.id,
      work3tar0lv: 1,
      work3tar0p0: -1,
      work3tar1: 0,
      work3tar1boss: -1,
      work3tar1lv: 0,
    },
    floats: { work3tar0speed: 1.25, work3tar1speed: 1.2 },
  };

  assert.equal(assignWorkManager(state, 'herbs', candidate.id, 0), true);
  assert.equal(state.nativeSaveMaps.ints.work3boss, -1);
  assert.equal(state.nativeSaveMaps.ints.work3tar0boss, candidate.id);
  assert.equal(state.nativeSaveMaps.floats.work3tar0speed, Math.fround(1.2));
  assert.equal(state.nativeSaveMaps.floats.work3tar1speed, 1,
    'removing the base boss refreshes other same-family slots as well as the selected target');
  assert.equal(state.nativeFloats.work3tar1speed, 1);
});

test('breakthrough rate follows the recovered term flow and excludes conditional bonuses', () => {
  const state = game();
  const person = state.disciples[0];
  person.feel = 3;
  person.effects[0][8] = 1;
  person.effects[1][8] = 2;
  person.effects[2][8] = 3;
  person.dan = 2;
  person.partnerId = 2;
  person.tags = [17];
  state.config.breakthroughRates[0][person.layer] = 50;
  state.config.danBuff = 4;
  state.config.partnerBuff = 5;
  state.rootEffect[8] = 7;

  assert.equal(breakthroughRate(state, person).rawRate, 89);
  assert.equal(breakthroughRate(state, person).rate, 89);
  assert.equal(breakthroughRate(state, person).estimated, false);

  person.guest = true;
  assert.equal(breakthroughRate(state, person).rate, 82);
  state.disciples[1].alive = false;
  assert.equal(breakthroughRate(state, person).rate, 77);

  person.guest = false;
  person.tags = [18];
  state.rootEffect[8] = 200;
  assert.equal(breakthroughRate(state, person).rate, 100);
});

test('person.getlvupsrate uses native level indexes, effect vectors, guest/root, dan, tag, partner, and upper clamp', () => {
  const state = game();
  const person = state.disciples[0];
  Object.assign(person, {
    nativeLevelL: 1, nativeLevelS: 2, nativeEffectsKnown: true,
    nativeRelationshipsKnown: true, feel: 3, dan: 2, guest: false,
    partnerId: state.disciples[1].id, tags: [17],
  });
  person.effects[0][8] = 1;
  person.effects[1][8] = 2;
  person.effects[2][8] = 3;
  state.rootEffect[8] = 7;

  const full = gameApi.calculateNativeLevelUpSuccessRate(state, person);
  assert.equal(full.status, 'calculated');
  assert.equal(full.baseRate, 56, 'dns.lvup uses nativeLevelL/nativeLevelS, not realm/layer');
  assert.equal(full.rate, 97);
  assert.equal(full.estimated, false);

  person.guest = true;
  assert.equal(gameApi.calculateNativeLevelUpSuccessRate(state, person).rate, 90,
    'guests exclude root.rooteffect[8] but keep dan, tag, and living-partner terms');
  person.guest = false;
  state.disciples[1].alive = false;
  assert.equal(gameApi.calculateNativeLevelUpSuccessRate(state, person).rate, 92,
    'a dead partner does not contribute dns.parbuff');
  state.rootEffect[8] = 200;
  assert.equal(gameApi.calculateNativeLevelUpSuccessRate(state, person).rate, 100,
    'native code clamps only the upper bound');
  assert.equal(gameApi.calculateNativeLevelUpSuccessRate(state, { ...person, nativeLevelL: undefined }).reason, 'nativeLevelL');
});

test('advanceSeason refreshes the per-person native lvupsrate cache during cday before adday', () => {
  const state = game();
  const [known, unknown] = state.disciples;
  Object.assign(known, {
    alive: true, guest: true, isPet: false, fly: false, leave: false,
    eventNum: 0, eventTime: 0,
    nativeLevelL: 1, nativeLevelS: 2, nativeEffectsKnown: true,
    nativeRelationshipsKnown: true, nativeLvupsrate: -49,
    feel: 3, dan: 2, partnerId: null, tags: [],
  });
  known.effects = Array.from({ length: 3 }, () => Array(11).fill(0));
  const expected = gameApi.calculateNativeLevelUpSuccessRate(state, known);
  assert.equal(expected.rate, 69);
  assert.equal(expected.estimated, false);

  Object.assign(unknown, {
    alive: true, guest: true, isPet: false, fly: false, leave: false,
    eventNum: 0, eventTime: 0,
    nativeLevelL: 1, nativeLevelS: 2, nativeLvupsrate: 42,
    nativeRelationshipsKnown: true, feel: 3, dan: 2, partnerId: null, tags: [],
  });
  unknown.effects = [];

  advanceSeason(state, () => 0.99);

  assert.equal(known.nativeLvupsrate, expected.rate,
    'a complete cday formula overwrites the imported cache before this person’s adday path');
  assert.equal(unknown.nativeLvupsrate, 42,
    'an incomplete source formula leaves the prior native cache untouched');
});

test('advanceSeason applies the native cday high-realm forced lvup and early-return gates', () => {
  const makeHighRealmGuest = (nativeLevelL, nativeLevelS, overrides = {}) => {
    const state = game();
    const person = state.disciples[1];
    Object.assign(person, {
      alive: true, guest: true, isPet: false, fly: false, leave: false,
      eventNum: 0, eventTime: 0,
      nativeLevelL, nativeLevelS, nativeLvupsrate: -17, nativeLvupTime: 23,
      nativeEffectsKnown: true, nativeRelationshipsKnown: true,
      feel: 0, dan: 0, partnerId: null, tags: [],
      exp: 36,
      ...overrides,
    });
    person.effects = Array.from({ length: 3 }, () => Array(11).fill(0));
    return { state, person };
  };

  const forced = makeHighRealmGuest(8, 10);
  const forcedResult = advanceSeason(forced.state, () => 0.99);
  assert.equal(forced.person.nativeLvupsrate, 100,
    'cday stores float32 100 before calling person.lvup');
  assert.equal(forcedResult.nativeCdayHighRealmBreakthroughs.length, 1);
  assert.equal(forcedResult.nativeCdayHighRealmBreakthroughs[0].personId, forced.person.id);
  assert.equal(forcedResult.nativeCdayHighRealmBreakthroughs[0].levelUp.success, true,
    'the mapped forced-rate lvup runs even without the ordinary experience gate');
  assert.equal(forced.person.nativeLevelL, 9);
  assert.equal(forced.person.nativeLevelS, 9);
  assert.equal(forced.person.realm, 9);
  assert.equal(forced.person.layer, 9);
  assert.equal(forced.person.nativeLvupTime, 0,
    'the native ascension store clears person.lvuptime at +0x168');
  assert.equal(forced.person.alive, false);
  assert.equal(forced.person.fly, true);
  assert.equal(forced.person.exp, 36,
    'the native high-realm ascension tail returns before the common _exp reset');
  assert.equal(forced.state.nativeDeadPersonIds.includes(forced.person.id), true,
    'the ascended person is queued for native dead-person persistence');
  assert.equal(forcedResult.nativeCdayHighRealmBreakthroughs[0].levelUp.ascended, true);

  const directAscension = makeHighRealmGuest(8, 2, { realm: 8, layer: 2 });
  let lvupRandomDraws = 0;
  const directAscensionResult = gameApi.attemptBreakthrough(
    directAscension.state,
    directAscension.person.id,
    0,
    () => { lvupRandomDraws += 1; return 0.75; },
    { nativeLevelUp: true, nativeCdaySpecialLvup: true },
  );
  assert.equal(directAscensionResult.ascended, true,
    'native level 8 above stage 1 takes the same person.lvup ascension tail');
  assert.equal(lvupRandomDraws, 0,
    'the supplied roll is the pre-gate sample; accepted guest ascension draws no second Random.value');
  assert.equal(directAscension.person.exp, 36);
  assert.equal(directAscension.person.nativeLvupTime, 0);
  assert.equal(directAscensionResult.nativeAscension.status, 'guest-early-return-mapped');
  assert.equal(directAscensionResult.deathRisk.checked, false,
    'the ascension branch consumes the death-risk sample without running the ordinary death comparison');
  assert.equal(directAscensionResult.nativeTiantiProgress.status, 'skipped-native-high-realm-guest-return');

  const directNonGuestAscension = makeHighRealmGuest(8, 2, {
    guest: false, realm: 8, layer: 2,
    apprenticeIds: [], nativeLegacyId: -1, nativeLegacyIdKnown: true, nativeJob: 1,
  });
  directNonGuestAscension.person.effects[1].fill(9);
  directNonGuestAscension.person.effects[2].fill(6);
  directNonGuestAscension.state.nativeSaveMaps = { ints: { tianti: 0 } };
  const nonGuestSamples = [0.75, 0.25];
  const nonGuestRangeCalls = [];
  let nonGuestRandomDraws = 0;
  const nonGuestRng = () => {
    nonGuestRandomDraws += 1;
    return nonGuestSamples.shift();
  };
  nonGuestRng.rangeInt = (minInclusive, maxExclusive) => {
    nonGuestRangeCalls.push([minInclusive, maxExclusive]);
    return 8;
  };
  const directNonGuestResult = gameApi.attemptBreakthrough(
    directNonGuestAscension.state,
    directNonGuestAscension.person.id,
    0,
    nonGuestRng,
    { nativeLevelUp: true, nativeCdaySpecialLvup: true },
  );
  assert.equal(nonGuestRandomDraws, 0,
    'the supplied roll is the pre-gate sample; accepted ascension reaches tianti without another value draw');
  assert.deepEqual(nonGuestRangeCalls, [[7, 14]], 'the non-guest ascension then consumes the integer tianti Range');
  assert.deepEqual(nonGuestSamples, [0.75, 0.25], 'the integer Range does not consume a Random.value sample');
  assert.equal(directNonGuestResult.deathRisk.checked, false);
  assert.equal(directNonGuestResult.deathRisk.status, 'skipped-native-high-realm-ascension');
  assert.equal(directNonGuestResult.nativeTiantiProgress.status, 'applied');
  assert.equal(directNonGuestResult.nativeTiantiProgress.progressGain, 8);
  assert.equal(directNonGuestAscension.state.nativeSaveMaps.ints.tianti, 8);
  assert.equal(directNonGuestResult.nativeDeathFly.status, 'applied-known-deadfly-side-effects');
  assert.equal(directNonGuestResult.nativeDeathFly.equipmentEffect.eventId, 20,
    'tianti progress below 10 reaches deadfly and records the no-apprentice event');
  assert.equal(directNonGuestResult.nativeDeathFly.legacyEffect.status, 'no-native-legacy');
  assert.equal(directNonGuestAscension.person.equipmentIds.every((id) => id === null), true);
  assert.equal(directNonGuestAscension.person.effects[1].every((value) => value === 0), true,
    'deadfly clears and refreshes the equipment effect vector');
  assert.equal(directNonGuestAscension.person.effects[2].every((value) => value === 0), true,
    'deadfly refreshes a known empty legacy effect vector');
  assert.equal(directNonGuestResult.nativeAscension.status, 'non-guest-tail-partial',
    'unmapped history/relationship effects remain explicitly partial');
  assert.equal(directNonGuestAscension.person.exp, 36);

  const independentKnownApprentices = makeHighRealmGuest(8, 2, {
    guest: false, realm: 8, layer: 2,
    nativeRelationshipsKnown: false, nativeConstructorListsKnown: false,
    nativeApprenticesKnown: true, apprenticeIds: [],
    nativeLegacyId: -1, nativeLegacyIdKnown: true, nativeJob: 1,
  });
  independentKnownApprentices.state.nativeSaveMaps = { ints: { tianti: 0 } };
  const independentKnownSamples = [0.75, 0.25];
  const independentKnownRng = () => independentKnownSamples.shift();
  independentKnownRng.rangeInt = () => 8;
  const independentKnownResult = gameApi.attemptBreakthrough(
    independentKnownApprentices.state,
    independentKnownApprentices.person.id,
    0,
    independentKnownRng,
    { nativeLevelUp: true, nativeCdaySpecialLvup: true },
  );
  assert.equal(independentKnownResult.nativeDeathFly.equipmentEffect.status, 'applied-known-apprentice-roster',
    'deadfly uses an independently complete apprentice list when unrelated relationships are unknown');
  assert.equal(independentKnownResult.nativeDeathFly.legacyEffect.status, 'no-native-legacy');

  const tiantiThresholdAscension = makeHighRealmGuest(8, 2, {
    guest: false, realm: 8, layer: 2,
  });
  tiantiThresholdAscension.state.nativeSaveMaps = { ints: { tianti: 3 } };
  const thresholdSamples = [0.75];
  const thresholdRangeCalls = [];
  const thresholdRng = () => thresholdSamples.shift();
  thresholdRng.rangeInt = (minInclusive, maxExclusive) => {
    thresholdRangeCalls.push([minInclusive, maxExclusive]);
    return minInclusive;
  };
  const thresholdResult = gameApi.attemptBreakthrough(
    tiantiThresholdAscension.state,
    tiantiThresholdAscension.person.id,
    0,
    thresholdRng,
    { nativeLevelUp: true, nativeCdaySpecialLvup: true },
  );
  assert.equal(thresholdResult.nativeTiantiProgress.effectiveProgress, 10);
  assert.deepEqual(thresholdRangeCalls, [[7, 14]]);
  assert.equal(thresholdResult.nativeDeathFly.status, 'skipped-native-tianti-progress-at-least-10',
    'the pinned B.GE 10 gate skips deadfly at the exact threshold');

  const invalidRangeAscension = makeHighRealmGuest(8, 2, {
    guest: false, realm: 8, layer: 2,
  });
  invalidRangeAscension.state.nativeSaveMaps = { ints: { tianti: 0 } };
  const invalidRangeRng = () => 0.75;
  invalidRangeRng.rangeInt = () => 14;
  const invalidRangeResult = gameApi.attemptBreakthrough(
    invalidRangeAscension.state,
    invalidRangeAscension.person.id,
    0,
    invalidRangeRng,
    { nativeLevelUp: true, nativeCdaySpecialLvup: true },
  );
  assert.equal(invalidRangeResult.nativeTiantiProgress.status, 'unknown-native-tianti-random-draw');
  assert.equal(invalidRangeResult.nativeTiantiProgress.reason, 'range-int-result-invalid');
  assert.equal(invalidRangeResult.nativeDeathFly.status, 'unknown-native-tianti-progress',
    'an invalid integer Range cannot choose the subsequent deadfly branch');
  assert.equal(invalidRangeAscension.state.nativeSaveMaps.ints.tianti, 0);

  const earlyReturn = makeHighRealmGuest(9, 9, { nativeLvupsrate: 42 });
  const earlyReturnResult = advanceSeason(earlyReturn.state, () => 0.99);
  assert.equal(earlyReturn.person.nativeLvupsrate, 42,
    'the native high-realm cday return occurs before getlvupsrate');
  assert.equal(earlyReturnResult.nativeCdayHighRealmBreakthroughs.length, 0);
  assert.equal(earlyReturnResult.nativeCdayPathResults.some((path) => (
    path.personId === earlyReturn.person.id && path.status === 'native-cday-high-realm-early-return'
  )), true, 'the test observes the cday early-return branch itself');

  const levelEightEarlyStage = makeHighRealmGuest(8, 3, { nativeLvupsrate: 42 });
  const levelEightResult = advanceSeason(levelEightEarlyStage.state, () => 0.99);
  assert.equal(levelEightEarlyStage.person.nativeLvupsrate, 11,
    'level 8 below stage 4 falls through to the normal cday formula');
  assert.equal(levelEightResult.nativeCdayPathResults.some((path) => (
    path.personId === levelEightEarlyStage.person.id && path.status === 'continue-cday'
  )), true);
});

test('breakthrough gate uses the native experience threshold and does not block wounded disciples', () => {
  const state = game();
  const person = state.disciples[0];
  assert.deepEqual(REALMS, ['練氣', '築基', '金丹', '元嬰', '出竅', '分神', '合體', '渡劫', '大乘', '飛升']);
  assert.deepEqual(state.config.expThresholds, [100, 218, 810, 1260, 2520, 6480, 10040, 43200, 144000, 144000]);
  assert.deepEqual(state.config.breakthroughRates, [
    [100, 95, 90, 85, 80, 75, 70, 65, 60, 65],
    [60, 58, 56, 54, 52, 50, 48, 46, 44, 50],
    [40, 35, 30, 35], [30, 25, 20, 25], [20, 16, 12, 17], [15, 13, 11, 16],
    [10, 9, 8, 13], [9, 8, 7, 12], [8, 7, 6, 11], [8, 7, 6, 11],
  ]);
  assert.deepEqual(REALM_STAGES.map((stages) => stages.length), [10, 10, 4, 4, 4, 4, 4, 4, 4, 4]);
  assert.deepEqual(PROTOTYPE_CONFIG.expThresholds, nativeDataEvidence.exp_thresholds);
  assert.deepEqual(NATIVE_GAME_TABLES.exp, nativeDataEvidence.exp_thresholds,
    'the exact dns.exp FieldRVA values are available to native-level progression gates');
  assert.deepEqual(PROTOTYPE_CONFIG.breakthroughRates, nativeDataEvidence.breakthrough_rates);
  assert.equal(PROTOTYPE_CONFIG.danBuff, nativeDataEvidence.static_scalars.danbuff.value);
  assert.equal(PROTOTYPE_CONFIG.partnerBuff, nativeDataEvidence.static_scalars.parbuff.value);
  assert.equal(PROTOTYPE_CONFIG.danBuff, 5);
  assert.equal(PROTOTYPE_CONFIG.partnerBuff, 5);
  assert.equal(nativeDataEvidence.initializer_coverage.native_runtimehelpers_initializearray_calls, 147);
  assert.equal(nativeDataEvidence.initializer_coverage.field_rva_blobs_resolved, 147);
  assert.equal(nativeDataEvidence.initializer_coverage.direct_field_stores_verified_against_raw_arm64, 40);
  assert.deepEqual(nativeDataEvidence.named_direct_dns_fields.find((field) => field.name === 'waittime').typed_values, [0.5, 1, 2, 4]);
  assert.deepEqual(nativeDataEvidence.named_direct_dns_fields.find((field) => field.name === 'equipsale').typed_values,
    [100, 1000, 10000, 100000, 1000000, 10000000, 100000000, 1000000000]);
  assert.deepEqual(nativeDataEvidence.named_direct_dns_fields.find((field) => field.name === 'equipeffectbase').typed_values,
    [3, 0, 3, 5, 3, 3, 3, 3, 0.5, -0.05000000074505806, 3, 2, 2]);
  assert.equal(person.exp, 84);
  assert.equal(canBreakthrough(state, person), false);
  person.exp = 99;
  assert.equal(canBreakthrough(state, person), false);
  person.exp = 100;
  assert.equal(canBreakthrough(state, person), true);
  person.injury = 1;
  assert.equal(canBreakthrough(state, person), true);
  person.injury = 0;
  person.alive = false;
  assert.equal(canBreakthrough(state, person), false);
});

test('native canlvup gate indexes dns.exp by nativeLevelL and fails closed for unknown native inputs', () => {
  const state = game();
  const person = state.disciples[0];
  person.nativeLevelL = 2;
  person.exp = NATIVE_GAME_TABLES.exp[0];

  assert.deepEqual(gameApi.getNativeLevelUpGate(person), {
    status: 'below-threshold', nativeLevelL: 2, experience: 100, requiredExperience: 810,
  });
  assert.equal(gameApi.expThreshold(state, person), 810,
    'the displayed progress threshold uses the same native level index as canlvup');
  assert.equal(gameApi.canBreakthrough(state, person), false,
    'native _level_l=2 uses dns.exp[2] even while the prototype realm is still 0');

  person.exp = NATIVE_GAME_TABLES.exp[2];
  assert.equal(gameApi.getNativeLevelUpGate(person).status, 'ready');
  assert.equal(gameApi.canBreakthrough(state, person), true);

  person.nativeLevelL = 99;
  person.exp = Number.MAX_SAFE_INTEGER;
  assert.deepEqual(gameApi.getNativeLevelUpGate(person), { status: 'unknown', reason: 'nativeLevelL' });
  assert.equal(gameApi.expThreshold(state, person), Infinity);
  assert.equal(gameApi.canBreakthrough(state, person), false,
    'an invalid explicit native index must not fall back to the prototype realm threshold');

  delete person.nativeLevelL;
  state.nativeSaveMaps = { ints: {} };
  person.exp = state.config.expThresholds[person.realm];
  assert.equal(gameApi.getNativeLevelUpGate(person).status, 'unknown');
  assert.equal(gameApi.expThreshold(state, person), Infinity,
    'a prototype realm does not stand in for the missing native level index');
  assert.equal(gameApi.canBreakthrough(state, person), false,
    'missing native _level_l leaves the exact canlvup result unknown and cannot authorize a breakthrough');
});

test('native combat locations, attack values, reward pairs, and cost tables match extracted evidence', (t) => {
  const locale = readPrivateLocale(t);
  if (locale === null) return;
  const rows = (name) => nativeDataEvidence.nested_tables[name].rows.map((row) => row.values);
  const groups3d = (name) => nativeDataEvidence.nested_tables[name].groups.map((group) => group.rows.map((row) => row.values));
  const fightAttack = nativeDataEvidence.named_direct_dns_fields.find((field) => field.name === 'fightatk').typed_values;
  const fightTime = nativeDataEvidence.static_scalars.fighttime;
  const explorationMinimumAttack = nativeDataEvidence.named_direct_dns_fields.find((field) => field.name === 'work2atk').typed_values;

  assert.equal(NATIVE_GAME_TABLES.fighttime, fightTime.value);
  assert.equal(fightTime.value, 6);
  assert.equal(fightTime.native_field_offset, '0x1e8');
  assert.equal(nativeCombatGofightEvidence.analysis.progress_normalization.field_offset, fightTime.native_field_offset);
  assert.equal(nativeCombatGofightEvidence.analysis.progress_normalization.field_name, 'dns.fighttime');
  assert.equal(nativeCombatGofightEvidence.analysis.progress_normalization.fighttime_value, fightTime.value);
  assert.equal(nativeCombatGofightEvidence.analysis.progress_normalization.native_time_unit, 'unknown');
  assert.equal(nativeCombatGofightEvidence.analysis.progress_initialization.value, fightTime.value);
  assert.equal(nativeCombatGofightEvidence.analysis.progress_initialization.fighttime_field_name, 'dns.fighttime');
  assert.equal(nativeCombatGofightEvidence.analysis.progress_initialization.remaining_fraction, '1 - 6 / 6 = 0');
  assert.deepEqual(nativeCombatGofightEvidence.analysis.gofight.dns_static_fields, {
    fighttime: { name: 'dns.fighttime', type: 'System.Int32', offset: '0x1E8', value: 6 },
    vector_return_storage: {
      name: 'dns.v2', type: 'UnityEngine.Vector2', offset: '0x108', component_offsets: ['0x108', '0x10C'],
    },
  });
  const fightbarLayout = nativeCombatFightbarLayoutEvidence.analysis.preview_fightbar;
  const rootFightbarCanvasScaler = nativeCombatFightbarLayoutEvidence.analysis.canvas_scalers
    .find(({ game_object_name }) => game_object_name === 'Canvas');
  assert.equal(rootFightbarCanvasScaler.hierarchy, NATIVE_COMBAT_UI_LAYOUT.canvasScaler.hierarchy);
  assert.deepEqual(rootFightbarCanvasScaler.settings.ui_scale_mode,
    { value: 1, name: NATIVE_COMBAT_UI_LAYOUT.canvasScaler.scaleMode });
  assert.deepEqual(rootFightbarCanvasScaler.settings.reference_resolution,
    NATIVE_COMBAT_UI_LAYOUT.canvasScaler.referenceResolution);
  assert.deepEqual(rootFightbarCanvasScaler.settings.screen_match_mode,
    { value: 0, name: NATIVE_COMBAT_UI_LAYOUT.canvasScaler.screenMatchMode });
  assert.equal(rootFightbarCanvasScaler.settings.match_width_or_height,
    NATIVE_COMBAT_UI_LAYOUT.canvasScaler.matchWidthOrHeight);
  assert.equal(rootFightbarCanvasScaler.canvas.render_mode, NATIVE_COMBAT_UI_LAYOUT.canvasScaler.renderMode);
  assert.equal(nativeCombatFightbarLayoutEvidence.analysis.canvas_scalers.length, 7);
  assert.equal(nativeCombatFightbarLayoutEvidence.analysis.fightbar_scale.formula,
    'screen_width / reference_resolution_width');
  assert.equal(nativeCombatFightbarLayoutEvidence.analysis.fightbar_scale.runtime_screen_width, null);
  assert.equal(fightbarLayout.hierarchy, NATIVE_COMBAT_UI_LAYOUT.fightbar.hierarchy);
  assert.deepEqual(fightbarLayout.size_delta, [NATIVE_COMBAT_UI_LAYOUT.fightbar.width, NATIVE_COMBAT_UI_LAYOUT.fightbar.height]);
  assert.deepEqual(fightbarLayout.graphic, {
    class: 'Image', namespace: 'UnityEngine.UI', assembly: 'UnityEngine.UI',
    source_pointer: { file_id: 1, path_id: 2050 },
  });
  assert.deepEqual(fightbarLayout.serialized_image.color_rgba, [1, 1, 1, 1]);
  assert.equal(fightbarLayout.serialized_image.sprite_assigned, false);
  assert.deepEqual(fightbarLayout.serialized_image.sprite_pointer, { file_id: 0, path_id: 0 });
  assert.deepEqual(fightbarLayout.serialized_image.image_type, { value: 1, name: 'Sliced' });
  assert.equal(fightbarLayout.serialized_image.fill_amount, 1);
  assert.equal(fightbarLayout.serialized_image.raycast_target, false);
  assert.equal(fightbarLayout.serialized_image.maskable, true);
  const fightbarRendering = nativeCombatFightbarRenderingEvidence.analysis;
  assert.equal(nativeCombatFightbarRenderingEvidence.target.unity_version, '2022.3.62f3');
  assert.equal(fightbarRendering.compiled_image_fallback.null_active_sprite_path,
    'calls UnityEngine.UI.Graphic.OnPopulateMesh');
  assert.equal(fightbarRendering.compiled_image_fallback.native_address, '0x01791358');
  assert.equal(fightbarRendering.compiled_image_fallback.base_graphic_native_address, '0x0178BC40');
  assert.deepEqual(fightbarRendering.compiled_image_fallback.default_texture_initialization_method,
    { name: 'UnityEngine.UI.Graphic.OnEnable', native_address: '0x0178A3C0', call: 'Texture2D.get_whiteTexture' });
  const fightbarNativeBranches = fightbarRendering.compiled_image_fallback.verified_arm64_branches;
  assert.deepEqual(fightbarNativeBranches.image_to_graphic_on_populate_mesh,
    { instruction_address: '0x017913F8', instruction_word: '0x17ffea12', target: '0x178bc40' });
  assert.ok(fightbarNativeBranches.graphic_vertex_add_calls.every(({ target }) => target === '0x1945370'));
  assert.ok(fightbarNativeBranches.graphic_triangle_add_calls.every(({ target }) => target === '0x19455b4'));
  assert.equal(fightbarNativeBranches.graphic_vertex_add_calls.length, 4);
  assert.equal(fightbarNativeBranches.graphic_triangle_add_calls.length, 2);
  assert.deepEqual(fightbarNativeBranches.graphic_white_texture_call,
    { instruction_address: '0x0178A54C', instruction_word: '0x97fd28ff', target: '0x16d4948' });
  assert.deepEqual(fightbarRendering.compiled_image_fallback.base_quad,
    { vertices: 4, triangles: 2, color_source: 'Graphic.color' });
  assert.equal(fightbarRendering.compiled_image_fallback.default_texture, 'Texture2D.get_whiteTexture');
  assert.deepEqual(fightbarRendering.sprite_assignment_audit.call_sites_by_file,
    { 'FaceCacheBinding.txt': 3, 'root.txt': 2 });
  assert.equal(fightbarRendering.sprite_assignment_audit.serialized_external_component_reference_count, 0);
  assert.ok(fightbarRendering.sprite_assignment_audit.fightbar_image_components.every(({ types }) =>
    JSON.stringify(types) === JSON.stringify(['RectTransform', 'CanvasRenderer', 'MonoBehaviour'])));
  assert.equal(fightbarRendering.sprite_assignment_audit.direct_override_sprite_setter_calls, 0);
  assert.equal(fightbarRendering.sprite_assignment_audit.direct_image_color_setter_calls, 0);
  assert.equal(fightbarRendering.sprite_assignment_audit.refreshdisplay.game_object_find_literal, 'allbgImage');
  assert.deepEqual(fightbarRendering.sprite_assignment_audit.refreshdisplay.resources_load_literals, ['bg1', 'bg']);
  assert.equal(fightbarRendering.sprite_assignment_audit.fightbar_targeted_direct_calls, 0);
  assert.equal(fightbarRendering.animation_audit.animation_clip_count, 37);
  assert.equal(fightbarRendering.animation_audit.sprite_reference_curve_count, 0);
  assert.equal(fightbarRendering.animation_audit.fightbar_bound_float_curve_count, 0);
  assert.deepEqual(fightbarRendering.remaining_visual_limits, [
    'original runtime Screen.width and its device-pixel mapping',
    'controlled original-app screenshot and input/output parity',
  ]);
  assert.equal(NATIVE_COMBAT_UI_LAYOUT.fightbar.color, '#ffffff');
  assert.equal(NATIVE_COMBAT_UI_LAYOUT.fightbar.spriteAssigned, false);
  assert.equal(nativeCombatFightbarLayoutEvidence.analysis.instances.length, 7);
  assert.ok(nativeCombatFightbarLayoutEvidence.analysis.instances.every(({ serialized_image }) =>
    serialized_image.color_rgba.every((channel) => channel === 1)
      && !serialized_image.sprite_assigned));
  assert.deepEqual(NATIVE_GAME_TABLES.fightatk, fightAttack);
  assert.deepEqual(NATIVE_GAME_TABLES.fightreward, rows('fightreward'));
  assert.deepEqual(NATIVE_REWARD_RESOURCE_LABELS, NATIVE_RESOURCE_LABELS);
  assert.deepEqual(NATIVE_RESOURCE_LABELS, Object.fromEntries(Object.entries(nativeRewardResourceEvidence.root_rereward.resource_labels)
    .map(([id, label]) => [id, label.localized])));
  assert.deepEqual(Object.keys(NATIVE_RESOURCE_LABELS).map(Number), Array.from({ length: 18 }, (_, id) => id));
  assert.deepEqual(nativeRewardResourceEvidence.root_rereward.selector.dispatch_type_partition_0_to_17, {
    direct: [0, 1], g: [2, 3, 4, 5, 6, 7, 8, 9], r: [10, 11, 12, 13, 14, 15, 16, 17],
  });
  assert.deepEqual(nativeRewardResourceEvidence.root_rereward.selector.out_of_range_examples, [-1, 18, 19, 1000]);
  assert.equal(nativeRewardResourceEvidence.root_rereward.out_of_range_native_label.literal, '');
  assert.deepEqual(nativeRewardResourceEvidence.root_rereward.resource_pair_table_ids, {
    fightreward: Array.from({ length: 18 }, (_, id) => id),
    work2reward: [0, ...Array.from({ length: 16 }, (_, index) => index + 2)],
    protcost: Array.from({ length: 8 }, (_, index) => index + 10),
    dancost: Array.from({ length: 8 }, (_, id) => id),
    equipcost: Array.from({ length: 8 }, (_, id) => id),
    repaircost: Array.from({ length: 8 }, (_, id) => id),
    workunlock: [8],
  });
  assert.equal(nativeRewardResourceEvidence.root_rereward.resource_labels['0'].localized, '靈石');
  assert.equal(nativeRewardResourceEvidence.root_rereward.resource_labels['1'].localized, '庇護民眾');
  assert.equal(nativeRewardResourceEvidence.root_rereward.resource_labels['2'].localized, '月下草');
  assert.equal(nativeRewardResourceEvidence.root_rereward.resource_labels['9'].localized, '七寶靈枝');
  assert.equal(nativeRewardResourceEvidence.root_rereward.resource_labels['10'].localized, '青玉');
  assert.equal(nativeRewardResourceEvidence.root_rereward.resource_labels['17'].localized, '九棱玄晶');
  assert.deepEqual(nativeRewardResourceEvidence.root_rereward.pinned_root_isil_direct_call_inventory.map(({ method }) => method), [
    'System.Void changeworktar(System.Int32 num, System.Int32 tar)',
    'System.Void changeworktar(System.Int32 num, System.Int32 tar)',
    'System.String recosts(System.Int32[] l0, System.Int32 type = 0)',
    'System.Void showcrect1title()',
    'System.Void showcrect1title()',
    'System.Void <showfighttar>b__134_0()',
  ]);
  const allRewardLabelCalls = nativeRewardResourceEvidence.root_rereward.pinned_assembly_isil_direct_call_inventory;
  assert.equal(allRewardLabelCalls.length, 11);
  assert.equal(allRewardLabelCalls.filter(({ dump }) => dump === 'history.txt').length, 4,
    'the full managed dump inventory includes the four history string-formatting calls');
  assert.equal(allRewardLabelCalls.filter(({ dump }) => dump === 'root_NestedType___c__DisplayClass179_0.txt').length, 1,
    'equipment-button label formatting is included in the full managed dump inventory');
  assert.deepEqual(allRewardLabelCalls.filter(({ method }) => method === 'System.Void <showfighttar>b__134_0()')
    .map(({ dump }) => dump), ['root.txt'], 'the battle-related rereward call remains scoped to target-preview formatting');
  assert.equal(nativeRewardResourceEvidence.root_rereward.assembly_dump_scope.text_dump_count, 161);
  assert.equal(nativeRewardResourceEvidence.root_rereward.fightreward_symbol_reference_count_in_assembly_isil, 0);
  assert.match(nativeRewardResourceEvidence.root_rereward.callsite_boundary, /contains no reward-ledger write/);
  assert.deepEqual(nativeRewardResourceEvidence.native_cost_display_ledger_boundary.display_path.example_pair,
    { table: 'dancost', target_index: 0, values: [0, 3] });
  assert.equal(nativeRewardResourceEvidence.native_cost_display_ledger_boundary.display_path.resource_id_0_label, '靈石');
  assert.equal(nativeRewardResourceEvidence.native_cost_display_ledger_boundary.w5_transaction_path.input_key_pattern, 'dan{resourceId}');
  assert.equal(nativeRewardResourceEvidence.native_cost_display_ledger_boundary.w5_transaction_path.completion_output_key_pattern,
    'dan{selectedTarget}');
  assert.equal(nativeRewardResourceEvidence.native_cost_display_ledger_boundary.w5_transaction_path.dan0_localized, '還春丹');
  assert.match(nativeRewardResourceEvidence.native_cost_display_ledger_boundary.interpretation,
    /separate observed paths.*unresolved/);
  assert.deepEqual(nativeRewardResourceEvidence.fightreward_type_1_amounts.map(({ amount }) => amount),
    NATIVE_GAME_TABLES.fightreward.map((row) => row[row.indexOf(1) + 1]));
  assert.deepEqual(NATIVE_GAME_TABLES.work2reward, rows('work2reward'));
  assert.deepEqual(NATIVE_GAME_TABLES.work2atk, explorationMinimumAttack);
  assert.deepEqual(NATIVE_GAME_TABLES.baseatk, rows('baseatk'));
  assert.deepEqual(NATIVE_GAME_TABLES.lg_atkmax, nativeDataEvidence.static_arrays.lg_atkmax.field_rva.values_int32);
  assert.deepEqual(NATIVE_GAME_TABLES.lg_exp, nativeDataEvidence.static_arrays.lg_exp.field_rva.values_int32);
  assert.deepEqual(NATIVE_GAME_TABLES.danger, nativeDataEvidence.static_arrays.danger.field_rva.values_int32);
  const nativeProtdef = nativeStaticCandidateEvidence.direct_field_candidates.find((field) => field.name === 'protdef');
  assert.deepEqual(NATIVE_GAME_TABLES.protdef, nativeProtdef.typed_values);
  assert.deepEqual(LINGGEN_GRADES, Array.from({ length: 8 }, (_, i) => locale[`linggen${i}`]));
  assert.deepEqual(NATIVE_GAME_TABLES.age, rows('age'));
  assert.deepEqual(NATIVE_GAME_TABLES.worktime, rows('worktime'));
  assert.deepEqual(NATIVE_GAME_TABLES.worklock, rows('worklock'));
  for (const name of ['bodycolor', 'eyecolor', 'protcost', 'danunlock', 'repaircost', 'equipunlock', 'workunlock']) {
    assert.deepEqual(NATIVE_GAME_TABLES[name], rows(name), `${name} must match its extracted native rows`);
  }
  assert.deepEqual(NATIVE_GAME_TABLES.dancost, rows('dancost'));
  assert.deepEqual(NATIVE_GAME_TABLES.equipcost, rows('equipcost'));
  assert.deepEqual(NATIVE_GAME_TABLES.equipeffectrange, groups3d('equipeffectrange'));
  assert.equal(nativeDataEvidence.nested_tables.equipeffectrange.field_rva_initializer_calls.length, 38);
  assert.equal(nativeDataEvidence.nested_tables.eyecolor.field_rva_initializer_calls.length, 7);
  assert.equal(nativeDataEvidence.initializer_coverage.initializer_calls_mapped_to_typed_named_table_slots, 147);
  assert.equal(nativeDataEvidence.initializer_coverage.initializer_calls_still_without_typed_table_slot_mapping, 0);
  assert.match(locale.help_fight, /只有掌門和不擔任宗門職務的弟子可以編入除魔隊伍/);
  assert.match(locale.help_fight, /武力值不足60%的人員會緩慢的自動恢復武力值/);
  assert.equal(nativeCombatTreatmentEvidence.localization.help_fight, locale.help_fight);
  assert.equal(ENEMIES.length, 8);
  assert.deepEqual(ENEMIES.map((target) => target.name), Array.from({ length: 8 }, (_, i) => locale[`fighttar${i}`]));
  assert.deepEqual(ENEMIES.map((target) => target.description), Array.from({ length: 8 }, (_, i) => locale[`fighttar${i}c`].split('\n')[0]));
  assert.deepEqual(ENEMIES.map((target) => target.nativeFightAttack), fightAttack);
  assert.deepEqual(ENEMIES.map((target) => target.nativeRewards.map(({ resourceId, amount }) => [resourceId, amount])),
    rows('fightreward').map((row) => Array.from({ length: row.length / 2 }, (_, i) => [row[i * 2], row[i * 2 + 1]])));
  assert.equal(EXPLORATION_TARGETS.length, 8);
  assert.deepEqual(EXPLORATION_TARGETS.map((target) => target.name), Array.from({ length: 8 }, (_, i) => locale[`work2tar${i}`]));
  assert.deepEqual(EXPLORATION_TARGETS.map((target) => target.nativeMinimumAttack), explorationMinimumAttack);
  assert.deepEqual(EXPLORATION_TARGETS.map((target) => target.nativeLeaderRealm), rows('worklock')[2]);
  assert.deepEqual(EXPLORATION_TARGETS.map((target) => target.nativeWorktimeValue), rows('worktime')[2]);
  assert.deepEqual(EXPLORATION_TARGETS.map((target) => target.nativeRewards.map(({ resourceId, amount }) => [resourceId, amount])),
    rows('work2reward').map((row) => Array.from({ length: row.length / 2 }, (_, i) => [row[i * 2], row[i * 2 + 1]])));
  assert.equal(SPECIAL_EXPLORATION_TARGETS[0].name, locale.work2tar8);
  assert.equal(SPECIAL_EXPLORATION_TARGETS[0].mechanicStatus, 'native-route-confirmed-mechanics-unresolved');
});

test('native combat settlement rules and prototype boundaries match pinned Cpp2IL evidence', () => {
  const analysis = nativeCombatSettlementEvidence.method;
  assert.equal(nativeCombatSettlementEvidence.source_hashes['root.txt'],
    '04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4');
  assert.equal(nativeCombatSettlementEvidence.source_hashes['recovered-static-game-data.json'],
    'e43ee214737cbae40f7df08afbac1a08d47baf2c0910b9c9bb22a7895eed6246');
  assert.equal(nativeCombatSettlementEvidence.source_hashes['native-time-loop-analysis.json'],
    '6892b9aa77d3f2ae0465c2e1415ff1ab7c93cc5b6d7fb6d4fd0940b7b64b1925');
  assert.equal(nativeCombatSettlementEvidence.source_hashes['native-person-death-analysis.json'],
    'f596006056773893dd847575fe18a88f52943e39ec5a25f37aeee073891527b8');
  assert.equal(nativeCombatSettlementEvidence.source_hashes['native-population-capacity-analysis.json'],
    '1682720183a7e43d4de6d791375507a2205e197bd9e84d558e9f54cc656dde6b');
  assert.deepEqual(analysis.native_save_key_references.population_and_capacity_separation, {
    ccrect0_people_key_literal_references: 2,
    ccrect0_population_key_literal_references: 0,
    ccrect0_outer_capacity_key_literal_references: 2,
    population_evidence: 'native-population-capacity-analysis.json',
    population_formula_status: 'PASS_HASH_PINNED_NATIVE_PEOPLES_SIDEBAR_SHOWNUM_AND_INT64_XUN_UPDATE',
    population_formula_method: 'root.ctoday()',
    verified_boundary: "The separate dns.peoples table and root.ctoday ints[peoples] aggregate are independently hash-pinned. The fightreward ID-1 dispatch uses float key 'people'; the complete pinned ccrect0 literal inventory contains no 'peoples' key. Controlled original-app evidence for any indirect/runtime-only interaction remains unavailable.",
  });
  assert.equal(analysis.settlement, 'root.ccrect0 @ 0x00BD1224');
  assert.equal(analysis.caller, 'root.ctoday @ 0x00BCDCE8');
  assert.equal(analysis.timer.initial_value, NATIVE_GAME_TABLES.fighttime);
  assert.equal(analysis.timer.time_unit, 'one processed mainloop0 step is one xun update');
  assert.equal(analysis.timer.calls_per_processed_xun, 1);
  assert.deepEqual(analysis.outcome.random_integer_range, { min_inclusive: 80, max_exclusive: 120 });
  assert.equal(analysis.outcome.quotient_conversion_instruction.word, '0x1E624000');
  assert.equal(analysis.outcome.quotient_conversion_instruction.instruction, 'FCVT S0, D0');
  assert.match(analysis.outcome.comparison_threshold, /float32\(float64\(float32/);
  assert.equal(analysis.outcome.unity_rng_parity, 'unverified');
  assert.equal(analysis.defeat.population_scan.enumerator_advance, '0x00BD189C BL 0xCD65B0');
  assert.equal(analysis.defeat.population_scan.enumerator_end_branch, '0x00BD18A0 TBZ X0, 0x0, 0xBD1C38');
  assert.deepEqual(analysis.defeat.population_scan.role_filter.included_native_job_codes, [-1, 1]);
  assert.equal(analysis.defeat.population_scan.explicit_count_limit, false);
  assert.match(analysis.defeat.population_scan.interpretation, /does not establish which actors a separate battle-animation coroutine uses/);
  assert.equal(analysis.defeat.tag_12, 'restore attack to 1 and write personal history event 102');
  assert.equal(analysis.defeat.signed_attack_update.conversion, 'FCVTZS signed Int32, round toward zero');
  assert.equal(analysis.defeat.signed_attack_update.clamps_negative_to_zero, false);
  assert.match(analysis.defeat.signed_attack_update.int32_conversion_edges, /saturates finite overflow to signed Int32 bounds/);
  assert.equal(analysis.defeat.signed_attack_update.nonpositive_gate, 'reload person._atk; values <= 0 enter tag-12 protection or death');
  assert.equal(analysis.victory.target_flag, 'flags[fighttar{targetIndex}] = true');
  assert.equal(analysis.victory.fightreward_rows.length, 8);
  assert.deepEqual(analysis.victory.fightreward_rows[0].pairs, [[0, 100], [1, 10], [2, 100], [10, 100]]);
  assert.equal(analysis.victory.zero_amount_write.amount_pair_store,
    '0x00BD1FC4 STR W8, [X25, X27, LSL #2]');
  assert.deepEqual(analysis.victory.zero_amount_write.resource_id_dispatch, [
    '0x00BD1FC8 LDR W8, [X25, W26, SXTW]',
    '0x00BD1FCC CMP W8, 0x1',
    '0x00BD1FD4 CBNZ W8, 0xBD20B8',
  ]);
  assert.match(analysis.victory.zero_amount_write.verified_rule, /without an amount-zero skip/);
  assert.ok(nativeCombatSettlementEvidence.prototype_boundary.not_verified.includes(
    'controlled original-app input/output comparison'));
  assert.ok(nativeCombatSettlementEvidence.prototype_boundary.not_verified.some((item) =>
    item.includes('indirect/runtime-only interaction') && item.includes('ints[peoples]')));
  assert.ok(nativeCombatSettlementEvidence.prototype_boundary.not_verified.some((item) =>
    item.includes('separate battle-animation coroutine') && item.includes('independent party-size limit')));
});

test('guard formation defense capacities and upgrade costs match extracted native tables', () => {
  const rows = (name) => nativeDataEvidence.nested_tables[name].rows.map((row) => row.values);
  assert.deepEqual(NATIVE_GAME_TABLES.protcost, rows('protcost'));
  assert.deepEqual(NATIVE_GAME_TABLES.protdef,
    nativeStaticCandidateEvidence.direct_field_candidates.find((field) => field.name === 'protdef').typed_values);
  assert.equal(NATIVE_GAME_TABLES.protcost.length, 16);
  assert.equal(NATIVE_GAME_TABLES.protdef.length, 17);
  assert.equal(NATIVE_GAME_TABLES.protdef[0], 0);
  assert.equal(NATIVE_GAME_TABLES.protdef.at(-1), 7_000_000);
});

test('guard formation upgrades charge native materials and repairs spend one stone per defense point', () => {
  const state = game();
  assert.deepEqual(getGuardFormation(state), { level: 0, defense: 0, maxDefense: 0, missingDefense: 0 });
  const blocked = upgradeGuardFormation(state);
  assert.equal(blocked.ok, false);
  assert.deepEqual(state.guardFormation, { level: 0, defense: 0 });

  state.resources.nativeItems[10] = 99;
  assert.deepEqual(getGuardFormationUpgradePreview(state).missing, [{ resourceId: 10, amount: 1 }]);
  assert.equal(upgradeGuardFormation(state).ok, false);
  assert.equal(state.resources.nativeItems[10], 99, 'insufficient native upgrade resources are not partially consumed');

  state.resources.nativeItems[10] = 100;
  assert.equal(upgradeGuardFormation(state).ok, true);
  assert.equal(state.guardFormation.level, 1);
  assert.equal(state.guardFormation.defense, 0, 'level upgrades raise capacity without restoring current defense');
  assert.equal(getGuardFormation(state).maxDefense, 10);
  assert.equal(state.resources.nativeItems[10], undefined);

  state.guardFormation.defense = 1;
  state.resources.stones = 4.75;
  assert.equal(getGuardFormationRepairPreview(state).repairAmount, 4, 'fractional stones are truncated like the native int conversion');
  const partial = repairGuardFormation(state);
  assert.equal(partial.ok, true);
  assert.equal(partial.repaired, 4);
  assert.equal(state.guardFormation.defense, 5);
  assert.equal(state.resources.stones, 0.75);
  const fractionalOnly = repairGuardFormation(state);
  assert.equal(fractionalOnly.ok, false);
  assert.equal(state.guardFormation.defense, 5);
  assert.equal(state.resources.stones, 0.75);

  state.resources.stones = 20;
  assert.equal(repairGuardFormation(state).repaired, 5);
  assert.deepEqual(getGuardFormation(state), { level: 1, defense: 10, maxDefense: 10, missingDefense: 0 });
  assert.equal(getGuardFormationRepairPreview(state).ok, false);
  const storageValues = new Map();
  const storage = {
    getItem(key) { return storageValues.get(key) ?? null; },
    setItem(key, value) { storageValues.set(key, value); },
  };
  saveGame(state, storage);
  assert.deepEqual(loadSavedGame(storage).guardFormation, { level: 1, defense: 10 });

  const maximum = game();
  maximum.guardFormation = { level: 16, defense: NATIVE_GAME_TABLES.protdef[16] };
  assert.equal(getGuardFormationUpgradePreview(maximum).atMax, true);
  assert.equal(upgradeGuardFormation(maximum).ok, false);
  const invalidCapacity = structuredClone(state);
  invalidCapacity.guardFormation.defense = 11;
  assert.equal(isValidGameSave(invalidCapacity), false);
});

test('guard formation repair reads and updates the retained native money map', () => {
  const state = game();
  state.guardFormation = { level: 1, defense: 1 };
  state.nativeFloats = null;
  state.nativeSaveMaps = {
    ints: { work01lv: 1, def: 1, untouched: 44 },
    floats: { money: 4.75 },
    flags: {},
  };
  state.resources.stones = 0;

  assert.equal(getGuardFormationRepairPreview(state).repairAmount, 4);
  assert.equal(repairGuardFormation(state).repaired, 4);
  assert.equal(state.guardFormation.defense, 5);
  assert.equal(state.nativeSaveMaps.ints.def, 5,
    'repair writes the same new defense value to the native ints["def"] key');
  assert.equal(state.nativeSaveMaps.ints.untouched, 44);
  assert.equal(state.nativeSaveMaps.floats.money, 0.75);
  assert.equal(state.nativeFloats.money, 0.75);
  assert.equal(state.resources.stones, 0.75,
    'the visible stone balance follows the remainder in the retained native money ledger');

  const uuid = 'ab12345678-90ab-cdef-1234-567890abcdef';
  const files = encodeNativeSaveDirectory({ tables: {}, maps: state.nativeSaveMaps }, uuid);
  const roundTrip = decodeNativeSaveDirectory(files, uuid);
  assert.equal(roundTrip.maps.ints.get('def'), 5);
  assert.equal(roundTrip.maps.ints.get('untouched'), 44);
  assert.equal(roundTrip.maps.floats.get('money'), 0.75);
});

test('native max-attack formula follows the ARM64 data flow and breakthrough recalculates attack', (t) => {
  const locale = readPrivateLocale(t);
  if (locale === null) return;
  const formula = nativeCombatTreatmentEvidence.methods['person.getatkmax'].formula;
  assert.deepEqual(formula.localized_direct_traits, [
    { tag: 1, multiplier_points: 10, localization: locale.tag1c },
    { tag: 6, multiplier_points: 100, localization: locale.tag6c },
    { tag: 20, multiplier_points: 100, localization: locale.tag20c },
    { tag: 21, multiplier_points: 100, localization: locale.tag21c },
  ]);
  assert.match(nativeCombatTreatmentEvidence.methods['person.getatkmax'].confirmed_behavior,
    /tag 10.*0\.9/);

  const state = game();
  const person = state.disciples[0];
  Object.assign(person, { realm: 2, layer: 1, linggenId: 2, tags: [1, 6, 20, 21] });
  person.effects = [[0, 0, 2, 7], [0, 0, 4, 11], [0, 0, 6, 13]];
  state.rootEffect[2] = 8;
  state.rootEffect[3] = 17;

  assert.equal(calculateNativeMaxAttack(person, state.rootEffect), 696);
  assert.equal(maxAttackForDisciple(person, state.rootEffect), 696);
  assert.equal(calculateNativeMaxAttack({ ...person, tags: [...person.tags, 10] }, state.rootEffect), 626,
    'tag 10 applies the separate native 0.9 post-formula multiplier');
  person.guest = true;
  assert.equal(calculateNativeMaxAttack(person, state.rootEffect), 664, 'guest excludes both sect attack modifiers');
  person.guest = false;
  person.tags = [20, 21];
  assert.equal(calculateNativeMaxAttack(person, state.rootEffect), 498, 'dragon and phoenix traits share one native branch');
  assert.equal(calculateNativeMaxAttack({ ...person, linggenId: undefined }), null);
  assert.equal(maxAttackForDisciple({ attack: 8, maxAttack: 12 }), 12, 'old records keep the stored estimate');

  const breakthrough = game();
  const advancing = breakthrough.disciples[0];
  advancing.linggenId = 2;
  advancing.exp = 100;
  const oldMaximum = maxAttackForDisciple(advancing, breakthrough.rootEffect);
  assert.equal(oldMaximum, 3);
  const result = attemptBreakthrough(breakthrough, advancing.id, 0);
  assert.equal(result.success, true);
  assert.equal(advancing.layer, 3);
  assert.equal(advancing.maxAttack, 5);
  assert.equal(advancing.attack, 5, 'native success path recalculates and restores _atk to _atkmax');
});

test('native xun experience follows cday linggen, trait, partner, effect, and sect terms', () => {
  const state = game();
  const person = state.disciples[0];
  const partner = state.disciples.find(({ id }) => id === 2);
  Object.assign(partner, {
    alive: true,
    guest: false,
    isPet: false,
    leave: false,
    onevent: false,
    fly: false,
    nativeOverviewEligibilityKnown: true,
    nativeLiveKnown: true,
    nativeOneventKnown: true,
  });
  person.nativeEffectsKnown = true;
  person.nativePartnerKnown = true;
  state.nativeRootEffectKnown = true;
  Object.assign(person, {
    linggenId: 0,
    effects: [[10, 0, 0, 0], [20, 0, 0, 0], [30, 0, 0, 0]],
    tags: [2, 7, 16, 22, 23],
    partnerId: 2,
  });
  state.rootEffect[0] = 40;

  const nativeFloat = Math.fround;
  const expected = nativeFloat(nativeFloat(nativeFloat(180 / 100) * 535) / 100);
  assert.equal(calculateNativeExperienceSpeed(state, person), expected);
  assert.ok(Math.abs(expected - 9.63) < 0.00001);

  const unverified = game();
  const unverifiedPerson = unverified.disciples[0];
  unverifiedPerson.linggenId = 0;
  assert.equal(calculateNativeExperienceSpeed(unverified, unverifiedPerson), null,
    'constructor-shaped placeholder vectors stay unknown without native effect provenance');
  unverifiedPerson.nativeEffectsKnown = true;
  assert.equal(calculateNativeExperienceSpeed(unverified, unverifiedPerson), null,
    'a non-guest also needs a known root effect instead of the prototype zero placeholder');
  unverified.nativeRootEffectKnown = true;
  assert.equal(calculateNativeExperienceSpeed(unverified, unverifiedPerson), null,
    'verified effect vectors do not hide an unknown native partner-field value');
  unverifiedPerson.nativePartnerKnown = true;
  assert.notEqual(calculateNativeExperienceSpeed(unverified, unverifiedPerson), null,
    'proven personal, partner, and sect inputs unlock the exact cday calculation');
  unverified.nativeRootEffectKnown = false;
  unverifiedPerson.guest = true;
  assert.notEqual(calculateNativeExperienceSpeed(unverified, unverifiedPerson), null,
    'guests do not depend on the sect root-effect vector');
  const originalLinggenRate = NATIVE_GAME_TABLES.lg_exp[0];
  try {
    NATIVE_GAME_TABLES.lg_exp[0] = originalLinggenRate + 1;
    const changedTableExpected = nativeFloat(nativeFloat(nativeFloat(181 / 100) * 535) / 100);
    assert.equal(calculateNativeExperienceSpeed(state, person), changedTableExpected,
      'the test fails if cday ignores the native linggen-rate table');
  } finally {
    NATIVE_GAME_TABLES.lg_exp[0] = originalLinggenRate;
  }

  person.guest = true;
  assert.ok(Math.abs(calculateNativeExperienceSpeed(state, person) - 8.91) < 0.00001,
    'guest cultivation excludes the sect effect but retains the living-partner and personal terms');

  person.guest = false;
  const baseExperienceTags = [2, 7, 16, 22, 23];
  person.tags = [...baseExperienceTags, 15];
  assert.equal(calculateNativeExperienceSpeed(state, person), nativeFloat(expected * 2),
    'native trait 15 doubles the rate after the base cday formula');

  person.tags = baseExperienceTags;
  person.nomoney = true;
  person.nativeJob = 0;
  person.job = 'herbs';
  assert.equal(calculateNativeExperienceSpeed(state, person), nativeFloat(expected / 2),
    'nomoney halves the rate when the numeric native job is zero, regardless of the prototype display job');
  person.nativeJob = 1;
  assert.equal(calculateNativeExperienceSpeed(state, person), expected,
    'a positive native job skips the nomoney half-rate branch');
  person.nativeJob = -1;
  assert.equal(calculateNativeExperienceSpeed(state, person), nativeFloat(expected / 2),
    'the native branch includes all nonpositive job values');
  delete person.nativeJob;
  person.job = 'guard';
  assert.equal(calculateNativeExperienceSpeed(state, person), nativeFloat(expected / 2),
    'the recovered guard action-code family is nonpositive even when its numeric slot code is absent');
  person.job = 'herbs';
  assert.equal(calculateNativeExperienceSpeed(state, person), expected,
    'the recovered work action-code family maps to the positive side of the native job gate');
  person.job = 'cultivate';
  assert.equal(calculateNativeExperienceSpeed(state, person), nativeFloat(expected / 2),
    'the unassigned cultivation state maps to the nonpositive side without inventing a native ID');
  person.job = 'herbs';
  person.nativeJob = 0;
  assert.equal(calculateNativeExperienceSpeed(state, person), nativeFloat(expected / 2),
    'an imported native numeric job ID takes precedence over the prototype role classification');
  person.nomoney = false;
  assert.equal(calculateNativeExperienceSpeed(state, person), expected,
    'nomoney must be true for the half-rate branch');

  person.job = 'cultivate';
  person.id = -1;
  person.partnerId = null;
  person.tags = [];
  assert.ok(calculateNativeExperienceSpeed(state, person) < expected,
    'unassigned native IDs and absent partners do not receive their direct bonuses');

  person.realm = 8;
  person.layer = 0;
  person.nativeExpSpeed = 4.25;
  assert.equal(calculateNativeExperienceSpeed(state, person), 4.25,
    'cday preserves its previous speed when a non-flying person is at realm eight or higher');
  person.fly = true;
  assert.notEqual(calculateNativeExperienceSpeed(state, person), 4.25,
    'the native fly flag bypasses the high-realm early exit');
});

function nativeExperiencePartnerFixture() {
  const state = createGame('經驗值道侶測試', { initialTraits: [] });
  const person = state.disciples[0];
  const partner = {
    id: 1,
    alive: true,
    isPet: false,
    leave: false,
    onevent: false,
    guest: false,
    fly: false,
    nativeOverviewEligibilityKnown: true,
    nativeLiveKnown: true,
    nativeOneventKnown: true,
  };
  person.partnerId = partner.id;
  person.nativePartnerKnown = true;
  state.disciples.push(partner);
  return { state, person, partner };
}

test('native cday partner bonus requires every root.checklive gate', () => {
  const { state, person } = nativeExperiencePartnerFixture();
  const rate = NATIVE_GAME_TABLES.lg_exp[person.linggenId];
  const base = Math.fround(Math.fround(Math.fround(rate / 100) * 120) / 100);
  const withEligiblePartner = Math.fround(Math.fround(Math.fround(rate / 100) * 130) / 100);

  assert.equal(calculateNativeExperienceSpeed(state, person), withEligiblePartner,
    'a known, live, resident, non-pet, non-flying, non-event partner contributes ten points');

  const excludedStates = [
    ['missing dictionary ID', { id: -1 }],
    ['dead', { alive: false }],
    ['pet', { isPet: true }],
    ['departing', { leave: true }],
    ['event-bound', { onevent: true }],
    ['guest', { guest: true }],
    ['flying', { fly: true }],
  ];
  for (const [label, change] of excludedStates) {
    const fixture = nativeExperiencePartnerFixture();
    Object.assign(fixture.partner, change);
    if (change.id === -1) fixture.person.partnerId = -1;
    assert.equal(calculateNativeExperienceSpeed(fixture.state, fixture.person), base,
      `${label} partner must not receive the native +10 checklive bonus`);
  }
});

test('native cday experience remains unknown when partner checklive inputs are incomplete', () => {
  const unknownMarkers = [
    ['overview eligibility', { nativeOverviewEligibilityKnown: false }],
    ['live state', { nativeLiveKnown: false }],
    ['event state', { nativeOneventKnown: false }],
  ];
  for (const [label, change] of unknownMarkers) {
    const fixture = nativeExperiencePartnerFixture();
    Object.assign(fixture.partner, change);
    assert.equal(calculateNativeExperienceSpeed(fixture.state, fixture.person), null,
      `${label} cannot be defaulted into a successful checklive result`);
  }
});

test('native cday refresh preserves the fly set_live side effect and excludes its partner bonus', () => {
  const { state, person, partner } = nativeExperiencePartnerFixture();
  partner.fly = true;
  const rate = NATIVE_GAME_TABLES.lg_exp[person.linggenId];
  const expected = Math.fround(Math.fround(Math.fround(rate / 100) * 120) / 100);

  const result = applyNativeCdayRefresh(state, person);

  assert.equal(result.experienceSpeed.value, expected,
    'native cday applies no +10 when root.checklive rejects a flying partner');
  assert.equal(partner.alive, false, 'root.checklive invokes set_live(false) for a flying partner');
  assert.equal(partner.nativeOnChange, true, 'the native setter marks the partner for persistence');
});

test('advanceSeason preserves unknown native experience and retains local-only estimates', () => {
  const native = createGame('未知經驗值原生存檔', { initialTraits: [] });
  const founder = native.disciples[0];
  founder.exp = 0;
  founder.nativeEffectsKnown = false;

  const nativeResult = advanceSeason(native, () => 0.99);

  assert.equal(founder.exp, 0, 'an imported native record receives no prototype estimate for unknown cday inputs');
  assert.deepEqual(nativeResult.nativeExperienceUnknowns.map(({ personId, status }) => ({ personId, status })), [
    { personId: founder.id, status: 'unknown-native-experience-inputs' },
  ]);

  const local = game();
  const localPerson = local.disciples[0];
  localPerson.onevent = true;
  const before = localPerson.exp;
  const localResult = advanceSeason(local, () => 0.99);
  assert.ok(localPerson.exp > before, 'the local-only prototype keeps its estimated gain');
  assert.deepEqual(localResult.nativeExperienceUnknowns, []);

  const localEarlyReturn = game();
  const earlyReturnPerson = localEarlyReturn.disciples[0];
  earlyReturnPerson.nativeEffectsKnown = false;
  earlyReturnPerson.age = 40;
  earlyReturnPerson.nativeAgeKnown = false;
  const earlyReturnExperience = earlyReturnPerson.exp;
  const earlyReturnResult = advanceSeason(localEarlyReturn, () => 0.99);
  assert.ok(earlyReturnPerson.exp > earlyReturnExperience,
    'the local-only fallback is applied before a later unknown-age event-81 return');
  assert.equal(earlyReturnResult.nativeEvent81ProposalUnknowns.find(({ personId }) => (
    personId === earlyReturnPerson.id
  ))?.status, 'unknown-event81-entry-gates');
});

test('native xun cday applies checklive fly side effects before adding partner experience', () => {
  const { state, person, partner } = nativeExperiencePartnerFixture();
  partner.fly = true;
  const rate = NATIVE_GAME_TABLES.lg_exp[person.linggenId];
  const expected = Math.fround(Math.fround(Math.fround(rate / 100) * 120) / 100);

  const result = advanceSeason(state, () => 0.99);

  assert.equal(person.nativeExpSpeed, expected,
    'the actual native-map xun path excludes the flying partner bonus');
  assert.equal(partner.alive, false, 'the xun checklive call applies set_live(false)');
  assert.equal(partner.nativeOnChange, true);
  assert.equal(result.nativeExperienceUnknowns.some(({ personId }) => personId === person.id), false);
});

test('fresh native founder with a selected sex uses constructor-known empty relationship lists at event81', () => {
  const state = createGame('原生新局事件81清理', { initialTraits: [], founderSexCode: 3 });
  const founder = state.disciples[0];
  assert.equal(founder.nativeRelationshipsKnown, true);
  assert.deepEqual(founder.childrenIds, []);
  assert.deepEqual(founder.friends, []);
  assert.deepEqual(founder.refriends, []);
  assert.deepEqual(founder.enemies, []);

  let randomCalls = 0;
  const result = gameApi.advanceNativeEvent81Proposal(
    state, founder, state.disciples, () => { randomCalls += 1; return 0.99; },
  );

  assert.equal(result.status, 'event81-creator-job-gate-miss',
    'the known constructor state passes cleanup and reaches the mapped job gate');
  assert.equal(result.randomDraws, 1);
  assert.equal(randomCalls, 1);
  assert.deepEqual(result.cleanup, { enemiesRemoved: 0, refriendsRemoved: 0, friendsRemoved: 0 });
});

test('fresh native founder without selected sex fails closed at the event81 cleanup preflight', () => {
  const state = createGame('原生新局經驗', { initialTraits: [] });
  const founder = state.disciples[0];
  const expected = Math.fround(Math.fround(Math.fround(NATIVE_GAME_TABLES.lg_exp[6] / 100) * 120) / 100);

  const result = advanceSeason(state, () => 0.99);

  assert.equal(founder.partnerId, -1,
    'the fresh constructor has no partner, so cday does not add the living-partner bonus');
  assert.equal(founder.nativeExpSpeed, expected);
  assert.equal(founder.nativeLvupsrateKnown, false,
    'the partial fresh founder cday cache is not asserted as a confirmed native archive value');
  assert.equal(founder.nativeLvupdrateKnown, false,
    'the cday death-rate cache remains estimated while runtime fueffect is unverified');
  const event81Unknown = result.nativeEvent81ProposalUnknowns.find(({ personId }) => personId === founder.id);
  assert.equal(event81Unknown?.status, 'unknown-event81-cleanup-inputs',
    'the direct createGame fixture omits identity selection, so it cannot claim complete relationship inputs');
  assert.equal(founder.exp, expected,
    'the cday-derived experience update happens before the later unresolved event81 gate');
});

test('root.ctoday charges lv_money before cday and updates nomoney from the money balance', () => {
  const state = game();
  const person = state.disciples[0];
  const fee = NATIVE_STATIC_FIELD_CANDIDATES.unmappedArrays.lv_money.values[0];
  person.nativeJob = 0;
  person.nativeLevelL = 0;
  person.realm = 0;
  person.nomoney = false;
  state.resources.stones = fee + 3;

  const paid = gameApi.applyNativeCdayMoneyMaintenance(state, person);
  assert.equal(paid.status, 'paid');
  assert.equal(paid.fee, fee);
  assert.equal(paid.remaining, 3);
  assert.equal(state.resources.stones, 3);
  assert.equal(person.nomoney, false);

  state.resources.stones = fee;
  const unpaid = gameApi.applyNativeCdayMoneyMaintenance(state, person);
  assert.equal(unpaid.status, 'insufficient-money',
    'native equality takes the insufficient branch');
  assert.equal(unpaid.remaining, fee);
  assert.equal(state.resources.stones, fee,
    'the insufficient branch leaves the money ledger unchanged');
  assert.equal(person.nomoney, true);

  state.resources.stones = 50;
  person.nativeJob = 1;
  const exempt = gameApi.applyNativeCdayMoneyMaintenance(state, person);
  assert.equal(exempt.status, 'job-exempt');
  assert.equal(state.resources.stones, 50);
  assert.equal(person.nomoney, false,
    'positive native jobs clear nomoney without paying the fee');

  person.nativeJob = 0;
  state.nativeFloats = { money: fee + 5 };
  state.nativeSaveMaps = { floats: { money: fee + 5 } };
  const importedLedger = gameApi.applyNativeCdayMoneyMaintenance(state, person);
  assert.equal(importedLedger.remaining, 5);
  assert.equal(state.nativeFloats.money, 5);
  assert.equal(state.nativeSaveMaps.floats.money, 5,
    'the imported root.floats map and retained save map stay in sync');
  assert.equal(state.resources.stones, 5);

  const retainedState = game();
  const retainedPerson = retainedState.disciples[0];
  retainedPerson.nativeJob = 0;
  retainedPerson.nativeLevelL = 0;
  retainedState.nativeFloats = null;
  retainedState.nativeSaveMaps = { floats: { money: fee + 5, grass0: 12, rock0: 7 } };
  retainedState.resources.stones = 0;
  retainedState.resources.herbs = 0;
  retainedState.resources.ore = 0;
  const retainedLedger = gameApi.applyNativeCdayMoneyMaintenance(retainedState, retainedPerson);
  assert.equal(retainedLedger.remaining, 5);
  assert.equal(retainedState.nativeSaveMaps.floats.money, 5,
    'native cday reads and writes the retained map when the live ledger is unknown');
  assert.equal(retainedState.nativeFloats.money, 5);
  assert.equal(retainedState.resources.stones, 5);
  assert.equal(retainedState.resources.herbs, 12,
    'hydrating one retained balance also restores saved material projections before later syncs');
  assert.equal(retainedState.resources.ore, 7);
  assert.equal(retainedState.resources.nativeItems[2], 12);
  assert.equal(retainedState.resources.nativeItems[10], 7);

  const roleDerivedState = game();
  const roleDerivedPerson = roleDerivedState.disciples[0];
  roleDerivedPerson.job = 'guard';
  roleDerivedPerson.nativeLevelL = 0;
  delete roleDerivedPerson.nativeJob;
  roleDerivedState.resources.stones = fee + 2;
  const roleDerived = gameApi.applyNativeCdayMoneyMaintenance(roleDerivedState, roleDerivedPerson);
  assert.equal(roleDerived.status, 'paid');
  assert.equal(roleDerived.jobSource, 'mapped-action-sign');
  assert.equal(roleDerived.fee, fee);
  assert.equal(roleDerived.remaining, 2,
    'recognized action roles provide the exact sign gate without inventing a numeric slot ID');

  const exactNativeLevelState = game();
  const exactNativeLevelPerson = exactNativeLevelState.disciples[0];
  Object.assign(exactNativeLevelPerson, { realm: 0, nativeLevelL: 2, nativeJob: 0 });
  exactNativeLevelState.resources.stones = 11;
  const exactNativeLevelFee = gameApi.applyNativeCdayMoneyMaintenance(exactNativeLevelState, exactNativeLevelPerson);
  assert.equal(exactNativeLevelFee.fee, NATIVE_STATIC_FIELD_CANDIDATES.unmappedArrays.lv_money.values[2]);
  assert.equal(exactNativeLevelFee.remaining, 1,
    'the native _level_l field takes precedence over the prototype realm display index');

  const tick = game();
  const payer = structuredClone(tick.disciples[0]);
  Object.assign(payer, { id: 99, job: 'cultivate', nativeJob: 0, nativeLevelL: 0, realm: 0, nomoney: false });
  tick.disciples.push(payer);
  const event = advanceSeason(tick, () => 0.99);
  const tickCharge = event.nativeCdayMoneyMaintenance.find(({ personId }) => personId === payer.id);
  assert.equal(tickCharge.status, 'paid',
    'advanceSeason applies the fee during the cday/adday per-person pass');
  assert.equal(tickCharge.remaining + tickCharge.fee, tickCharge.balance);
  assert.equal(payer.nomoney, false);
});

test('native guest cultivation pays the cday fee once from the retained money balance', () => {
  const state = game();
  const guest = state.disciples.find(({ guest: isGuest }) => isGuest);
  guest.job = 'cultivate';
  guest.nativeJob = 0;
  guest.nativeLevelL = 0;
  state.nativeFloats = null;
  state.nativeSaveMaps = { ints: {}, floats: { money: 100 }, flags: {} };
  state.resources.stones = 0;

  const result = advanceSeason(state, () => 0.99);

  const maintenance = result.nativeCdayMoneyMaintenance.find(({ personId }) => personId === guest.id);
  const expectedRemaining = 100 - Math.fround(NATIVE_STATIC_FIELD_CANDIDATES.unmappedArrays.lv_money.values[0]);
  assert.equal(maintenance.fee, Math.fround(NATIVE_STATIC_FIELD_CANDIDATES.unmappedArrays.lv_money.values[0]));
  assert.equal(maintenance.remaining, expectedRemaining,
    'cday charges the native level-indexed fee before guest adday processing');
  assert.equal(state.nativeSaveMaps.floats.money, expectedRemaining,
    'guest adday does not duplicate the cday lv_money debit');
  assert.equal(state.nativeFloats.money, expectedRemaining);
  assert.equal(state.resources.stones, expectedRemaining);
});

test('native imports with a missing _job retain unknown cday payment instead of assuming cultivation', () => {
  const state = createGame('原生職務缺漏扣費測試', { initialTraits: [], founderSexCode: 3 });
  const founder = state.disciples[0];
  founder.job = 'cultivate';
  founder.nativeJob = undefined;
  founder.nativeImportedRecord = { _level_l: founder.nativeLevelL };
  state.nativeImportMetadata = { sourceBuild: '1.368' };
  state.nativeFloats = { money: 100 };
  state.nativeSaveMaps.floats.money = 100;

  const direct = nativeGameApi.applyNativeCdayMoneyMaintenance(state, founder);
  assert.equal(direct.status, 'unknown-native-job');
  assert.equal(direct.jobSource, 'missing-imported-native-job');
  assert.equal(state.nativeFloats.money, 100,
    'the UI fallback label does not authorize a native fee when the source _job is absent');

  const result = advanceSeason(state, createNativeUnityRandom([1, 2, 3, 4]));
  assert.equal(result.nativeCdayMoneyMaintenance.some(({ personId }) => personId === founder.id), false,
    'an unknown imported job is left out of the exact native fee report');
  assert.equal(state.nativeFloats.money, 100,
    'native-map seasons do not apply the local prototype one-stone fallback');
  assert.equal(state.nativeSaveMaps.floats.money, 100);
});

test('root.ctoday checklive prepass retires a flying guest before cday maintenance', () => {
  const state = game();
  const guest = state.disciples.find(({ guest: isGuest }) => isGuest);
  state.disciples = [guest];
  state.sectMasterId = guest.id;
  Object.assign(guest, {
    alive: true, guest: true, isPet: false, leave: false, fly: true,
    job: 'cultivate', nativeJob: 0, nativeLevelL: 0,
  });
  state.nativeFloats = null;
  state.nativeSaveMaps = { ints: {}, floats: { money: 100 }, flags: {} };
  state.resources.stones = 0;

  const result = advanceSeason(state, () => 0.99);

  assert.equal(guest.alive, false,
    'root.checklive marks the flying record non-live during the earlier persons0 pass');
  assert.equal(result.nativeCdayMoneyMaintenance.some(({ personId }) => personId === guest.id), false,
    'the later per-person cday pass cannot charge a record already marked non-live');
  assert.equal(state.nativeSaveMaps.floats.money, 100,
    'the native money balance is unchanged when the flying guest is retired before cday');
});

test('advanceSeason hydrates retained balances without prototype guard income before cday costs', () => {
  const state = game();
  const guard = state.disciples[0];
  state.disciples = [guard];
  state.sectMasterId = guard.id;
  guard.job = 'guard';
  guard.nativeJob = 0;
  guard.nativeLevelL = 0;
  guard.realm = 0;
  state.workforceCounts = { herbs: 0, mining: 0, guard: 1, alchemy: 0, forge: 0 };
  state.nativeWorkRosterCounts = {};
  state.nativeFloats = null;
  state.nativeSaveMaps = { ints: {}, floats: { money: 100, grass0: 12 }, flags: {} };
  state.resources.stones = 0;
  state.resources.herbs = 0;

  const result = advanceSeason(state, () => 0.99);
  const maintenance = result.nativeCdayMoneyMaintenance.find(({ personId }) => personId === guard.id);
  const expectedMoney = 100 - NATIVE_STATIC_FIELD_CANDIDATES.unmappedArrays.lv_money.values[0];

  assert.equal(maintenance.balance, 100,
    'the prototype guard estimate is not credited to the retained native balance');
  assert.equal(state.nativeSaveMaps.floats.money, expectedMoney);
  assert.equal(state.nativeFloats.money, expectedMoney);
  assert.equal(state.resources.stones, expectedMoney);
  assert.equal(state.nativeSaveMaps.floats.grass0, 12);
  assert.equal(state.resources.herbs, 12,
    'hydration preserves saved herbs when the xun begins with a stale resource projection');
});

test('retained native float maps use the exact W3 rate before workshop settlement', () => {
  const state = game();
  const [alchemyHead, herbHead, ...inactive] = state.disciples;
  for (const person of inactive) person.alive = false;
  alchemyHead.realm = 2;
  alchemyHead.nativeJob = 1;
  herbHead.nativeJob = 1;
  state.workforceCounts = { herbs: 1, mining: 0, guard: 0, alchemy: 1, forge: 0 };
  state.nativeWorkRosterCounts = {};
  state.nativeFloats = null;
  state.nativeSaveMaps = { ints: { w3: 1, w5: 1 }, floats: { money: 20, grass0: 0, grass1: 0.01 }, flags: {} };
  state.resources.stones = 0;
  state.resources.herbs = 0;
  assert.equal(assignWorkManager(state, 'herbs', herbHead.id), true);
  assert.equal(assignWorkManager(state, 'alchemy', alchemyHead.id, 4), true);
  assert.equal(setProductionTarget(state, 'alchemy', 4).ok, true);

  const result = advanceSeason(state, () => 0.99);
  const herbsGain = Math.fround(Math.fround(NATIVE_WORK_RATES.work3_grass) * Math.fround(1));

  assert.equal(result.production.herbs, herbsGain,
    'retained native maps use cw3speed instead of the local four-herbs-per-worker estimate');
  assert.equal(state.production.alchemy, 0,
    'an absent native work51lv slot does not run prototype recipe progress');
  assert.equal(result.nativeWorkLedger.workshops.cwtime.alchemy.activeSlots, 0);
  assert.equal(state.nativeSaveMaps.floats.grass0, herbsGain);
  assert.equal(state.nativeFloats.grass0, herbsGain);
  assert.equal(state.resources.herbs, herbsGain);
  assert.equal(state.nativeSaveMaps.floats.grass1, 0.01,
    'an absent native W5 target slot does not debit its secondary recipe input');
});

test('advanceSeason does not fabricate unrecovered native day events', () => {
  const storm = game();
  storm.disciples = [];
  storm.sectMasterId = null;
  storm.nativeFloats = null;
  storm.nativeSaveMaps = { ints: {}, floats: { money: 100 }, flags: {} };
  storm.resources.stones = 0;
  let stormDraw = 0;
  const stormResult = advanceSeason(storm, () => [0.1, 0.9][stormDraw++] ?? 0.99);
  assert.equal(stormResult.event, null,
    'unrecovered root.dayevent branches must not be replaced with a synthetic storm');

  const harvest = game();
  harvest.disciples = [];
  harvest.sectMasterId = null;
  harvest.nativeFloats = null;
  harvest.nativeSaveMaps = { ints: {}, floats: { grass0: 40 }, flags: {} };
  harvest.resources.herbs = 0;
  let harvestDraw = 0;
  const harvestResult = advanceSeason(harvest, () => [0.1, 0.5][harvestDraw++] ?? 0.99);
  assert.equal(harvestResult.event, null,
    'unrecovered root.dayevent branches must not be replaced with a synthetic harvest');
});

test('root.ctoday indexes and charges the native lv_money fee for every realm', () => {
  const expectedFees = [0.1, 1, 10, 100, 1000, 10000, 100000, 1000000, 10000000, 10000000]
    .map(Math.fround);
  assert.deepEqual(NATIVE_STATIC_FIELD_CANDIDATES.unmappedArrays.lv_money.values, expectedFees);

  for (const [realm, fee] of expectedFees.entries()) {
    const state = game();
    const person = state.disciples[0];
    person.realm = realm;
    person.nativeLevelL = realm;
    person.nativeJob = 0;
    person.nomoney = true;
    state.resources.stones = fee * 2;

    const result = gameApi.applyNativeCdayMoneyMaintenance(state, person);
    assert.equal(result.status, 'paid', `realm ${realm} pays when balance is above its fee`);
    assert.equal(result.fee, fee, `realm ${realm} indexes its own lv_money entry`);
    assert.equal(result.remaining, fee, `realm ${realm} debits exactly one fee`);
    assert.equal(person.nomoney, false, `realm ${realm} clears nomoney after payment`);

    const equalityState = game();
    const equalityPerson = equalityState.disciples[0];
    Object.assign(equalityPerson, { realm, nativeLevelL: realm, nativeJob: 0, nomoney: false });
    equalityState.resources.stones = fee;
    const equality = gameApi.applyNativeCdayMoneyMaintenance(equalityState, equalityPerson);
    assert.equal(equality.status, 'insufficient-money',
      `realm ${realm} requires a balance strictly greater than its fee`);
    assert.equal(equalityState.resources.stones, fee,
      `realm ${realm} leaves an exactly equal balance untouched`);
    assert.equal(equalityPerson.nomoney, true,
      `realm ${realm} marks nomoney when balance equals the fee`);

    const shortState = game();
    const shortPerson = shortState.disciples[0];
    Object.assign(shortPerson, { realm, nativeLevelL: realm, nativeJob: 0, nomoney: false });
    shortState.resources.stones = fee / 2;
    const short = gameApi.applyNativeCdayMoneyMaintenance(shortState, shortPerson);
    assert.equal(short.status, 'insufficient-money',
      `realm ${realm} refuses a balance below its fee`);
    assert.equal(shortState.resources.stones, fee / 2,
      `realm ${realm} does not debit an insufficient balance`);
    assert.equal(shortPerson.nomoney, true,
      `realm ${realm} marks nomoney below the fee`);

    const exemptState = game();
    const exemptPerson = exemptState.disciples[0];
    Object.assign(exemptPerson, { realm, nativeLevelL: realm, nativeJob: 1, nomoney: true });
    exemptState.resources.stones = fee / 2;
    const exempt = gameApi.applyNativeCdayMoneyMaintenance(exemptState, exemptPerson);
    assert.equal(exempt.status, 'job-exempt',
      `realm ${realm} exempts positive native jobs from maintenance`);
    assert.equal(exemptState.resources.stones, fee / 2,
      `realm ${realm} leaves exempt-job balances untouched`);
    assert.equal(exemptPerson.nomoney, false,
      `realm ${realm} clears nomoney for an exempt job`);
  }

  const unknownLevelState = game();
  const unknownLevelPerson = unknownLevelState.disciples[0];
  Object.assign(unknownLevelPerson, { realm: 2, nativeJob: 0, nomoney: false });
  delete unknownLevelPerson.nativeLevelL;
  unknownLevelState.resources.stones = 100;
  const unknownLevel = gameApi.applyNativeCdayMoneyMaintenance(unknownLevelState, unknownLevelPerson);
  assert.equal(unknownLevel.status, 'unknown-native-level');
  assert.equal(unknownLevel.known, false);
  assert.equal(unknownLevelState.resources.stones, 100,
    'a prototype realm cannot substitute for the native _level_l fee index');
  assert.equal(unknownLevelPerson.nomoney, false,
    'unknown native level does not guess the nomoney branch');
});

test('local xun experience stays estimated and saves validate optional cday state', () => {
  const state = game();
  const person = state.disciples[0];
  const experienceBefore = person.exp;

  advanceSeason(state, () => 0.99);
  assert.ok(person.exp > experienceBefore, 'the local fixture keeps its prototype experience estimate');
  assert.equal(person.nativeExpSpeed, undefined,
    'the prototype-only xun does not claim a native cday speed cache');

  assert.equal(isValidGameSave(state), true);
  const saved = structuredClone(state);
  saved.disciples[0].nomoney = true;
  saved.disciples[0].nativeJob = 0;
  assert.equal(isValidGameSave(saved), true);
  saved.disciples[0].nomoney = 'yes';
  assert.equal(isValidGameSave(saved), false);
  saved.disciples[0].nomoney = true;
  saved.disciples[0].nativeJob = 'idle';
  assert.equal(isValidGameSave(saved), false);
  saved.disciples[0].nativeJob = 0;
  saved.disciples[0].nativeExpSpeed = Number.NaN;
  assert.equal(isValidGameSave(saved), false);
  saved.disciples[0].nativeExpSpeed = 1;
  saved.disciples[0].fly = 'yes';
  assert.equal(isValidGameSave(saved), false);
});

test('native pill catalog and all eleven crafting recipes match localization and recovered tables', (t) => {
  const locale = readPrivateLocale(t);
  if (locale === null) return;
  const rows = (name) => nativeDataEvidence.nested_tables[name].rows.map((row) => row.values);

  assert.deepEqual(PILL_CATALOG.map(({ name }) => name), Array.from({ length: 11 }, (_, id) => locale[`dan${id}`]));
  assert.deepEqual(PILL_CATALOG.map(({ description }) => description), Array.from({ length: 11 }, (_, id) => locale[`dan${id}c`]));
  assert.deepEqual(NATIVE_GAME_TABLES.dancost, rows('dancost'));
  assert.deepEqual(NATIVE_GAME_TABLES.danunlock, rows('danunlock'));
  for (const pill of PILL_CATALOG) {
    const recipe = getPillRecipe(pill.id);
    assert.deepEqual(recipe.directCosts.map(({ resourceId, amount }) => [resourceId, amount]),
      Array.from({ length: rows('dancost')[pill.id].length / 2 }, (_, index) => [rows('dancost')[pill.id][index * 2], rows('dancost')[pill.id][index * 2 + 1]]));
    assert.deepEqual(recipe.unlockConsumes.map(({ resourceId, amount }) => [resourceId, amount]),
      Array.from({ length: rows('danunlock')[pill.id].length / 2 }, (_, index) => [rows('danunlock')[pill.id][index * 2], rows('danunlock')[pill.id][index * 2 + 1]]));
  }
  assert.deepEqual(getPillRecipe(1).costs, [{ resourceId: 0, amount: 51 }]);
  assert.deepEqual(getPillRecipe(2).costs, [{ resourceId: 0, amount: 150 }, { resourceId: 1, amount: 4 }]);
});

test('native pill crafting is atomic and pill use follows the matching realm', () => {
  const state = game();
  state.resources.stones = 50;
  const before = structuredClone(state.resources);
  const unaffordable = canCraftPill(state, 1);
  assert.equal(unaffordable.ok, false);
  assert.deepEqual(craftPill(state, 1).missing, [{ resourceId: 0, amount: 1 }]);
  assert.deepEqual(state.resources, before);

  state.resources.stones = 150;
  state.resources.nativeItems[1] = 4;
  assert.equal(canCraftPill(state, 2).ok, true);
  assert.equal(craftPill(state, 2).ok, true);
  assert.equal(state.resources.stones, 0);
  assert.equal(state.resources.nativeItems[1], undefined);
  assert.equal(pillInventoryCount(state, 2), 1);

  const person = state.disciples[0];
  assert.equal(usePill(state, person.id, 2).ok, false);
  assert.equal(pillInventoryCount(state, 2), 1);
  assert.equal(usePill(state, person.id).ok, true);
  assert.equal(person.dan, 1);
  assert.equal(pillInventoryCount(state, 1), 1);
  assert.equal(state.resources.pills, 2);
});

test('native pill crafting reads and writes the retained float map when its live ledger is unknown', () => {
  const state = game();
  state.nativeFloats = null;
  state.nativeSaveMaps = { floats: { money: 100 } };
  state.resources.stones = 0;

  assert.equal(canCraftPill(state, 1).ok, true,
    'native affordability uses saved money instead of the prototype resource projection');
  assert.equal(craftPill(state, 1).ok, true);
  assert.equal(state.nativeSaveMaps.floats.money, 49);
  assert.equal(state.nativeFloats.money, 49);
  assert.equal(state.resources.stones, 49);
});

test('native healing restores current attack with capped bulk pill consumption', () => {
  const state = game();
  const person = state.disciples[0];
  person.attack = 60000;
  person.maxAttack = 100000;
  person.hp = 50;
  state.resources.pillItems[0] = 2;
  state.resources.pillItems[10] = 1;
  state.resources.pills = 5;

  const preview = getTreatmentPreview(state, person.id);
  assert.deepEqual({ healPerPill: preview.healPerPill, pillsNeeded: preview.pillsNeeded, pillsUsed: preview.pillsUsed, restored: preview.restored },
    { healPerPill: 5, pillsNeeded: 8000, pillsUsed: 2, restored: 10 });
  const partial = usePill(state, person.id, 0);
  assert.equal(partial.ok, true);
  assert.equal(partial.restored, 10);
  assert.equal(partial.pillsUsed, 2);
  assert.equal(person.attack, 60010);
  assert.equal(person.hp, 50, 'healing restores 武力 rather than the prototype HP field');
  assert.equal(pillInventoryCount(state, 0), 0);
  assert.equal(state.resources.pills, 3);

  state.resources.pillItems[0] = 10000;
  state.resources.pills = 10003;
  const full = usePill(state, person.id, 0);
  assert.equal(full.ok, true);
  assert.equal(full.restored, 39990);
  assert.equal(full.pillsUsed, 7998);
  assert.equal(person.attack, 100000);
  assert.equal(pillInventoryCount(state, 0), 2002);
  assert.equal(usePill(state, person.id, 0).ok, false, 'a full-strength disciple does not consume treatment');

  person.attack = 99998;
  state.resources.pillItems[0] = 1;
  state.resources.pills = 4;
  const rounded = usePill(state, person.id, 0);
  assert.equal(rounded.ok, true);
  assert.equal(rounded.restored, 2);
  assert.equal(rounded.pillsUsed, 0, 'native integer pill requirement rounds a sub-pill gap down to zero');
  assert.equal(person.attack, 100000);
  assert.equal(pillInventoryCount(state, 0), 1);

  const before = structuredClone(state.resources);
  assert.equal(usePill(state, person.id, 10).ok, false);
  assert.deepEqual(state.resources, before);
});

test('native rare awakenings follow the source gates, choose events 98–100, and refresh known vectors', () => {
  const prepare = (tags = []) => {
    const state = game();
    const person = state.disciples[0];
    Object.assign(person, {
      age: 18,
      linggenId: 7,
      linggen: LINGGEN_GRADES[7],
      tags: [...tags],
      nativeLinggenFlags: [false, false, false, false, false, false, false, true],
    });
    return { state, person };
  };

  const celestial = prepare();
  const celestialDraws = [0, 0, 1];
  const event99 = gameApi.advanceNativeRareAwakening(celestial.state, celestial.person, () => celestialDraws.shift());
  assert.equal(event99.status, 'applied');
  assert.equal(event99.eventId, 99);
  assert.equal(celestial.person.linggenId, 3);
  assert.equal(celestial.person.linggen, LINGGEN_GRADES[3]);
  assert.deepEqual(celestial.person.nativeLinggenFlags, [true, false, false, false, false, false, false, false]);
  assert.ok(celestial.person.tags.includes(7));
  assert.equal(celestial.person.nativeHistoryEvents.at(-1).eventId, 99);
  assert.deepEqual(celestial.state.nativeHistoryEvents.at(-1).payload, [99, celestial.person.id]);
  assert.equal(event99.effectRefresh.equipment.status, 'applied');
  assert.equal(event99.effectRefresh.legacy.status, 'no-native-legacy');
  assert.equal(isValidGameSave(celestial.state), true, 'new awakening records survive save validation');

  const fire = prepare();
  const fireDraws = [0, 0.9, 0, 0];
  const event100 = gameApi.advanceNativeRareAwakening(fire.state, fire.person, () => fireDraws.shift());
  assert.equal(event100.eventId, 100);
  assert.deepEqual(fire.person.nativeLinggenFlags, [false, false, false, false, true, false, false, false]);
  assert.ok(fire.person.tags.includes(8));
  assert.equal(fire.state.nativeHistoryEvents.at(-1).eventId, 100);

  const variant = prepare([7]);
  const variantDraws = [0, 0.9, 0];
  const event98 = gameApi.advanceNativeRareAwakening(variant.state, variant.person, () => variantDraws.shift());
  assert.equal(event98.eventId, 98, 'an existing clean-body tag skips its 0.4 outcome draw');
  assert.equal(variant.person.linggenId, 0);
  assert.deepEqual(variant.person.nativeLinggenFlags, [false, false, false, false, false, false, false, true]);
  assert.equal(variant.state.nativeHistoryEvents.at(-1).eventId, 98);

  const strict = prepare();
  const strictDraws = [0, Math.fround(0.4), Math.fround(0.4), 0.99];
  const strictEvent = gameApi.advanceNativeRareAwakening(strict.state, strict.person, () => strictDraws.shift());
  assert.equal(strictEvent.eventId, 98, 'the outcome thresholds are strict even at float32(0.4)');
});

test('native rare awakening uses tag-4 rate, strict thresholds, and exact eligibility gates', () => {
  const tag4Assessment = nativeRareAwakeningEvidence.procedure.tag4_effect_assessment;
  assert.equal(tag4Assessment.trait_id, 4);
  assert.equal(tag4Assessment.name, TRAITS[4].name);
  assert.equal(tag4Assessment.description, TRAITS[4].description);
  assert.equal(tag4Assessment.name, '氣運之子');
  assert.equal(tag4Assessment.description, '容易觸發正面的修煉事件');
  assert.equal(tag4Assessment.rare_awakening_gate_multiplier, 10);
  assert.deepEqual(tag4Assessment.outcomes, [98, 99, 100]);
  assert.equal(tag4Assessment.assessment, 'inference_from_localized_help_and_hash_pinned_native_branch');

  const state = game();
  const person = state.disciples[0];
  Object.assign(person, {
    age: 18,
    linggenId: 7,
    linggen: LINGGEN_GRADES[7],
    nativeLinggenFlags: [false, false, false, false, false, false, false, true],
    tags: [],
  });
  const rolls = [0.0001];
  const rare = gameApi.advanceNativeRareAwakening(state, person, () => rolls.shift());
  assert.equal(rare.status, 'no-trigger');
  assert.equal(rare.rate, 1 / 36000);
  assert.equal(person.linggenId, 7);

  person.tags = [4];
  let boundaryDraws = 0;
  const boundary = gameApi.advanceNativeRareAwakening(state, person, () => {
    boundaryDraws += 1;
    return Math.fround(1 / 3600);
  });
  assert.equal(boundary.status, 'no-trigger', 'the float32 sample at the boundary is not below the double threshold');
  assert.equal(boundaryDraws, 1);

  const accelerated = gameApi.advanceNativeRareAwakening(state, person, () => 0.0001);
  assert.equal(accelerated.status, 'applied');
  assert.equal(accelerated.rate, 1 / 3600);

  const otherGrade = game();
  const nonMixed = otherGrade.disciples[0];
  Object.assign(nonMixed, { age: 18, linggenId: 4, tags: [] });
  let nonMixedDraws = 0;
  const gradeGate = gameApi.advanceNativeRareAwakening(otherGrade, nonMixed, () => {
    nonMixedDraws += 1;
    return 0;
  });
  assert.equal(gradeGate.status, 'linggen-gate-miss');
  assert.equal(nonMixedDraws, 1, 'the native method rolls the rare gate before checking linggen == 7');

  const ineligible = game();
  const candidate = ineligible.disciples[0];
  Object.assign(candidate, { age: 14, linggenId: 7, tags: [] });
  let drawCount = 0;
  const skipped = gameApi.advanceNativeRareAwakening(ineligible, candidate, () => { drawCount += 1; return 0; });
  assert.equal(skipped.status, 'not-eligible');
  assert.equal(drawCount, 0);

  candidate.age = 18;
  candidate.nativeAgeKnown = false;
  const unknownAge = gameApi.advanceNativeRareAwakening(ineligible, candidate, () => { drawCount += 1; return 0; });
  assert.equal(unknownAge.status, 'not-eligible', 'an explicitly unknown age cannot trigger the age-15 adday path');
  assert.equal(drawCount, 0, 'unknown age leaves the shared Unity random stream untouched');
});

test('native addday auto-legacy gate preserves draw order and creates known records', () => {
  const state = game();
  const person = state.disciples[0];
  Object.assign(person, {
    age: 18,
    nativeJob: 200,
    tags: [4],
    nativeLegacyId: -1,
    nativeLegacyIdKnown: true,
    nativeLinggenFlags: [true, false, false, false, false, false, false, false],
    nativeEquipmentSlotsKnown: Array(NATIVE_EQUIPMENT_SLOT_COUNT).fill(true),
    nativeEquipmentSlot4Known: true,
  });
  person.effects[2].fill(9);
  const draws = [0, 1, 0.5];
  let drawCount = 0;
  const result = gameApi.advanceNativeAutoLegacyCreation(state, person, () => {
    drawCount += 1;
    return draws.shift();
  });

  assert.equal(result.status, 'created');
  assert.equal(result.normalizedJob, 2, '200 is reduced through dns.rejobt to discriminator 2');
  assert.equal(result.rate, 1 / 360);
  assert.equal(drawCount, 3, 'the trigger, selected effect index, and multiplier are drawn in order');
  assert.equal(result.randomDraws, 3);
  assert.equal(state.nativeLegacyRecords.length, 1);
  assert.equal(state.nativeLegacyRecords[0].id, person.id);
  assert.equal(person.nativeLegacyId, person.id);
  assert.equal(person.nativeLegacyIdKnown, true);
  assert.equal(result.effectResult.status, 'applied');
  assert.deepEqual(person.effects[2], Array(NATIVE_PERSON_EFFECT_LENGTH).fill(0),
    'person.set_legacy immediately rebuilds the legacy effect vector');
  assert.equal(isValidGameSave(state), true);
});

test('native addday auto-legacy rolls before job and sentinel checks and preserves unknown inputs', () => {
  const state = game();
  const person = state.disciples[0];
  Object.assign(person, { age: 18, tags: [4], nativeJob: 0, nativeLegacyId: -1, nativeLegacyIdKnown: true });
  let draws = 0;
  const wrongJob = gameApi.advanceNativeAutoLegacyCreation(state, person, () => { draws += 1; return 0.0001; });
  assert.equal(wrongJob.status, 'job-gate-miss');
  assert.equal(draws, 1, 'the random trigger is consumed before the normalized-job comparison');

  person.nativeJob = 1;
  person.nativeLegacyId = 22;
  const existingLegacy = gameApi.advanceNativeAutoLegacyCreation(state, person, () => { draws += 1; return 0.0001; });
  assert.equal(existingLegacy.status, 'legacy-already-assigned');
  assert.equal(draws, 2, 'the random trigger is also consumed before checking the legacy sentinel');

  person.nativeLegacyId = -1;
  person.nativeLinggenFlags = undefined;
  person.nativeEquipmentSlot4Known = true;
  person.nativeEquipmentSlotsKnown = Array(NATIVE_EQUIPMENT_SLOT_COUNT).fill(true);
  const unknownSource = gameApi.advanceNativeAutoLegacyCreation(state, person, () => { draws += 1; return 0; });
  assert.equal(unknownSource.status, 'unknown-native-legacy-inputs');
  assert.equal(unknownSource.reason, 'native-linggen-flags');
  assert.equal(unknownSource.randomDraws, 1);
  assert.equal(person.nativeLegacyId, -1, 'unknown creator inputs do not fabricate or assign a record');
  assert.equal(state.nativeLegacyRecords.length, 0);

  person.age = 14;
  const ineligible = gameApi.advanceNativeAutoLegacyCreation(state, person, () => { draws += 1; return 0; });
  assert.equal(ineligible.status, 'not-eligible');
  assert.equal(draws, 3, 'the age/lifecycle gate precedes the random trigger');

  person.age = 18;
  person.nativeAgeKnown = false;
  const unknownAge = gameApi.advanceNativeAutoLegacyCreation(state, person, () => { draws += 1; return 0; });
  assert.equal(unknownAge.status, 'not-eligible', 'an explicitly unknown age cannot trigger automatic legacy creation');
  assert.equal(draws, 3, 'unknown age leaves the shared Unity random stream untouched');
});

test('native adday growth RNG rejects malformed raw samples without partial mutation', () => {
  const awakeningCases = [
    { rolls: ['0'], draws: 1, stage: 'initial gate' },
    { rolls: [0, '0'], draws: 2, stage: 'first outcome' },
    { rolls: [0, 0, '0'], draws: 3, stage: 'linggen flag generation' },
  ];
  for (const { rolls, draws: expectedDraws, stage } of awakeningCases) {
    const state = game();
    const person = state.disciples[0];
    Object.assign(person, {
      age: 18,
      linggenId: 7,
      linggen: LINGGEN_GRADES[7],
      tags: [],
      nativeLinggenFlags: [false, false, false, false, false, false, false, true],
    });
    const personBefore = structuredClone(person);
    const sectHistoryBefore = structuredClone(state.nativeHistoryEvents);
    const personalHistoryBefore = structuredClone(person.nativeHistoryEvents);
    let draws = 0;
    const result = gameApi.advanceNativeRareAwakening(state, person, () => {
      draws += 1;
      return rolls.shift();
    });

    assert.equal(result.status, 'invalid-random-value', `awakening ${stage}`);
    assert.equal(result.invalidRandomValue, '0');
    assert.equal(draws, expectedDraws, `awakening stops at ${stage}`);
    assert.deepEqual(person, personBefore, `awakening ${stage} does not mutate the person`);
    assert.deepEqual(state.nativeHistoryEvents, sectHistoryBefore);
    assert.deepEqual(person.nativeHistoryEvents, personalHistoryBefore);
  }

  const breakthroughState = game();
  const breakthroughPerson = breakthroughState.disciples[0];
  Object.assign(breakthroughPerson, { age: 18, tags: [], nativeJob: 11, feel: 40 });
  const breakthroughPersonBefore = structuredClone(breakthroughPerson);
  let breakthroughDraws = 0;
  const breakthrough = gameApi.advanceNativeBreakthroughChanceHistory(
    breakthroughState, breakthroughPerson, () => {
      breakthroughDraws += 1;
      return breakthroughDraws === 1 ? 1 : breakthroughDraws === 2 ? 0 : '0';
    },
  );
  assert.equal(breakthrough.status, 'triggered-invalid-random-value');
  assert.equal(breakthrough.invalidRandomValue, '0');
  assert.equal(breakthroughDraws, 3);
  assert.deepEqual(breakthroughPerson, breakthroughPersonBefore);
  assert.deepEqual(breakthroughState.nativeHistoryEvents, []);

  const legacyState = game();
  const legacyPerson = legacyState.disciples[0];
  Object.assign(legacyPerson, {
    age: 18,
    tags: [4],
    nativeJob: 200,
    nativeLegacyId: -1,
    nativeLegacyIdKnown: true,
  });
  let legacyDraws = 0;
  const legacy = gameApi.advanceNativeAutoLegacyCreation(legacyState, legacyPerson, () => {
    legacyDraws += 1;
    return '0';
  });
  assert.equal(legacy.status, 'invalid-random-value');
  assert.equal(legacy.invalidRandomValue, '0');
  assert.equal(legacyDraws, 1);
  assert.equal(legacyState.nativeLegacyRecords.length, 0);
  assert.equal(legacyPerson.nativeLegacyId, -1);

  const legacyGenerationState = game();
  const legacyGenerationPerson = legacyGenerationState.disciples[0];
  Object.assign(legacyGenerationPerson, {
    age: 18,
    tags: [4],
    nativeJob: 200,
    nativeLegacyId: -1,
    nativeLegacyIdKnown: true,
    nativeLinggenFlags: [false, true, false, false, false, false, false, false],
    nativeEquipmentSlotsKnown: Array(NATIVE_EQUIPMENT_SLOT_COUNT).fill(true),
    nativeEquipmentSlot4Known: true,
  });
  const legacyGenerationPersonBefore = structuredClone(legacyGenerationPerson);
  const nestedLegacyDraws = [0, '0'];
  let nestedLegacyDrawCount = 0;
  const nestedLegacy = gameApi.advanceNativeAutoLegacyCreation(
    legacyGenerationState, legacyGenerationPerson, () => {
      nestedLegacyDrawCount += 1;
      return nestedLegacyDraws.shift();
    },
  );
  assert.equal(nestedLegacy.status, 'invalid-random-value',
    'legacy generation rejects malformed later samples after the native trigger succeeds');
  assert.equal(nestedLegacy.invalidRandomValue, '0');
  assert.equal(nestedLegacy.randomDraws, 2);
  assert.equal(nestedLegacyDrawCount, 2);
  assert.deepEqual(legacyGenerationPerson, legacyGenerationPersonBefore);
  assert.equal(legacyGenerationState.nativeLegacyRecords.length, 0);
});

test('native addday breakthrough chance events 29–31 preserve gate order and person history fields', () => {
  const cases = [
    { nativeJob: 3, job: 'peak-master', rolls: [0], eventId: 29, jobType: 3, increase: 5, draws: 1 },
    { nativeJob: 2, job: 'peak-master', rolls: [0], eventId: 30, jobType: 2, increase: 10, draws: 1 },
    { nativeJob: 11, job: 'cultivate', rolls: [1 / 360, 0, 0.99], eventId: 31, jobType: 1, increase: 20, draws: 3 },
  ];
  for (const { nativeJob, job, rolls, eventId, jobType, increase, draws } of cases) {
    const state = game();
    const person = state.disciples[0];
    Object.assign(person, {
      age: 18,
      feel: 40,
      nativeJob,
      job,
      nativeOnChange: false,
      tags: [4],
      nativeHistoryEvents: [],
    });
    state.nativeYearCache = 12;

    let consumed = 0;
    const result = gameApi.advanceNativeBreakthroughChanceHistory(state, person, () => {
      consumed += 1;
      return rolls.shift();
    });

    assert.equal(result.status, 'applied');
    assert.equal(result.triggered, true);
    assert.equal(result.eventId, eventId);
    assert.equal(result.nativeJobType, jobType);
    assert.equal(result.breakthroughChanceIncrease, increase);
    assert.equal(result.randomDraws, draws);
    assert.equal(consumed, draws);
    assert.equal(person.feel, 40 + increase);
    assert.equal(person.nativeOnChange, true, 'person.set_feel marks the native person dirty');
    assert.deepEqual(person.nativeHistoryEvents.at(-1), {
      eventId,
      payloadOffset: 1,
      payload: [eventId, jobType, increase],
      nativeInputPayload: [12, eventId, jobType, increase],
      nativeTimeValue: null,
      nativeTimeKnown: false,
      season: person.nativeHistoryEvents.at(-1).season,
      nativeYear: 12,
      nativeYearKnown: true,
      nativeJobType: jobType,
      breakthroughChanceIncrease: increase,
    });
    assert.equal(isValidGameSave(state), true);
  }

  const unknownAgeState = game();
  const unknownAgePerson = unknownAgeState.disciples[0];
  Object.assign(unknownAgePerson, { age: 18, nativeAgeKnown: false, nativeJob: 3, feel: 40 });
  let unknownAgeDraws = 0;
  const unknownAge = gameApi.advanceNativeBreakthroughChanceHistory(
    unknownAgeState, unknownAgePerson, () => { unknownAgeDraws += 1; return 0; },
  );
  assert.equal(unknownAge.status, 'not-eligible', 'unknown age cannot trigger breakthrough-history events');
  assert.equal(unknownAgeDraws, 0, 'unknown age leaves the shared Unity random stream untouched');
  assert.equal(unknownAgePerson.feel, 40);
  assert.deepEqual(unknownAgeState.nativeHistoryEvents, []);

  const strictBoundaryState = game();
  const strictBoundaryPerson = strictBoundaryState.disciples[0];
  Object.assign(strictBoundaryPerson, { age: 18, nativeJob: 3, job: 'peak-master', tags: [4], feel: 40 });
  let strictBoundaryDraws = 0;
  const boundary = gameApi.advanceNativeBreakthroughChanceHistory(
    strictBoundaryState,
    strictBoundaryPerson,
    () => { strictBoundaryDraws += 1; return 1 / 360; },
  );
  assert.equal(boundary.status, 'no-trigger', 'the native comparisons are strict sample < rate');
  assert.equal(strictBoundaryDraws, 2, 'a first-sample miss takes the second sample');
  assert.equal(strictBoundaryPerson.feel, 40);
  assert.equal(strictBoundaryPerson.nativeHistoryEvents.some(({ eventId }) => [29, 30, 31].includes(eventId)), false);
});

test('advanceSeason records a native rare awakening for an eligible original-shape person', () => {
  const state = game();
  const person = markCompleteNativeRelationships(state.disciples[0]);
  const candidate = markCompleteNativeRelationships(state.disciples[1]);
  state.disciples = [person, candidate];
  Object.assign(person, {
    age: 15,
    exp: 0,
    linggenId: 7,
    linggen: LINGGEN_GRADES[7],
    tags: [4, 13],
    nativeLevelL: 2,
    friends: [candidate.id],
    refriends: [candidate.id],
    nativeLinggenFlags: [false, false, false, false, false, false, false, true],
  });
  Object.assign(candidate, {
    onevent: true,
    age: 18,
    fami: 1,
    tags: [],
    guest: false,
  });

  const result = advanceSeason(state, () => 0);
  assert.equal(result.nativeRareAwakenings.length, 1);
  assert.equal(result.nativeRareAwakenings[0].personId, person.id);
  assert.equal(result.nativeRareAwakenings[0].eventId, 99);
  assert.equal(result.nativeRelationshipProposalEvents.some(({ sourceId }) => sourceId === person.id), false,
    'a successful rare awakening returns from person.adday before the later event-78 route');
  assert.equal(state.pendingNativeRelationshipProposals.some(({ sourceId }) => sourceId === person.id), false);
  assert.match(state.log.find((entry) => entry.title === '上古血脈覺醒')?.body ?? '', /上古血脈/);
  assert.equal(isValidGameSave(state), true);
});

test('advanceSeason writes event 30 for native job 1 before the later auto-legacy branch', () => {
  const state = game();
  const person = markCompleteNativeRelationships(state.disciples[0]);
  state.disciples = [person];
  Object.assign(person, {
    age: 15,
    exp: 0,
    linggenId: 0,
    tags: [4],
    nativeFlags: [],
    nativeJob: 1,
    nativeLevelL: 2,
    nativeLegacyId: -1,
    nativeLegacyIdKnown: true,
    nativeLinggenFlags: Array(8).fill(false),
    nativeEquipmentSlotsKnown: Array(NATIVE_EQUIPMENT_SLOT_COUNT).fill(true),
    nativeEquipmentSlot4Known: true,
  });

  let draws = 0;
  const result = advanceSeason(state, () => {
    draws += 1;
    return draws === 1 ? 0.99 : 0;
  });
  assert.equal(result.nativeRareAwakenings.length, 0);
  assert.equal(result.nativeAddayBreakthroughChanceEvents[0]?.eventId, 30);
  assert.equal(result.nativeAddayBreakthroughChanceEvents[0]?.nativeJobType, 1);
  assert.equal(result.nativeLegacyCreations.length, 0,
    'the successful native job-1 event returns before auto-legacy');
  assert.equal(person.nativeLegacyId, -1);
  const sectEvent30 = state.nativeHistoryEvents.filter(({ eventId }) => eventId === 30).at(-1);
  assert.deepEqual(sectEvent30?.payload, [30, person.id, 1, 10],
    'person.adday also invokes the confirmed root.addhistorya event row');
  assert.equal(sectEvent30?.nativeYearKnown, true);
  assert.equal(isValidGameSave(state), true);
});

test('advanceSeason applies a triggered breakthrough chance event before and instead of auto-legacy', () => {
  const state = game();
  const person = markCompleteNativeRelationships(state.disciples[0]);
  const candidate = markCompleteNativeRelationships(state.disciples[1]);
  state.disciples = [person, candidate];
  Object.assign(person, {
    age: 15,
    exp: 0,
    linggenId: 0,
    feel: 20,
    tags: [4, 13],
    nativeFlags: [],
    nativeJob: 3,
    job: 'peak-master',
    nativeLegacyId: -1,
    nativeLegacyIdKnown: true,
    nativeLinggenFlags: Array(8).fill(false),
    nativeEquipmentSlotsKnown: Array(NATIVE_EQUIPMENT_SLOT_COUNT).fill(true),
    nativeEquipmentSlot4Known: true,
    friends: [candidate.id],
    refriends: [candidate.id],
    nativeLevelL: 2,
  });
  Object.assign(candidate, { onevent: true, age: 18, fami: 1, tags: [] });

  let draws = 0;
  const result = advanceSeason(state, () => {
    draws += 1;
    return draws === 1 ? 0.99 : 0;
  });
  assert.deepEqual(result.nativeAddayBreakthroughChanceEvents.map(({ eventId, personId }) => [eventId, personId]), [
    [29, person.id],
  ]);
  assert.equal(result.nativeAddayBreakthroughChanceUnknowns.length, 0);
  assert.equal(result.nativeLegacyCreations.length, 0,
    'a successful adday event returns before the downstream automatic legacy branch');
  assert.equal(result.nativeRelationshipProposalEvents.some(({ sourceId }) => sourceId === person.id), false,
    'the event-29 branch returns before the later event-78 route');
  assert.equal(state.pendingNativeRelationshipProposals.some(({ sourceId }) => sourceId === person.id), false);
  assert.equal(result.nativeAddayBreakthroughChanceEvents[0].feel, 25,
    'the result captures the exact set_feel value at the event branch');
  assert.equal(person.feel >= 25, true,
    'later person.adday callbacks may change feel after this writer runs');
  assert.equal(person.nativeHistoryEvents.at(-1).payload[0], 29);
  const sectEvent29 = state.nativeHistoryEvents.filter(({ eventId }) => eventId === 29).at(-1);
  assert.deepEqual(sectEvent29?.payload, [29, person.id, 3, 5]);
  assert.equal(sectEvent29?.nativeYearKnown, true);
  assert.equal(isValidGameSave(state), true);
});

test('native marrow washing lowers the linggen grade, removes the final root, and spends one pill', () => {
  const state = game();
  const person = state.disciples[0];
  Object.assign(person, {
    linggenId: 5,
    linggen: LINGGEN_GRADES[5],
    nativeLinggenFlags: [false, true, true, true, false, false, false, false],
    maxAttack: 99999,
    dan: 2,
  });
  state.resources.pillItems[10] = 2;
  state.resources.pills += 2;

  const nextMaxAttack = calculateNativeMaxAttack({ ...person, linggenId: 4 }, state.rootEffect);
  const result = usePill(state, person.id, 10);
  assert.equal(result.ok, true);
  assert.equal(result.removedRootIndex, 3, 'the recovered scan removes the final active root before the first gap');
  assert.deepEqual(person.nativeLinggenFlags, [false, true, true, false, false, false, false, false]);
  assert.equal(person.linggenId, 4);
  assert.equal(person.linggen, LINGGEN_GRADES[4]);
  assert.equal(person.maxAttack, nextMaxAttack);
  assert.equal(person.attack, nextMaxAttack, 'native max-attack refresh clamps current attack to the lowered cap');
  assert.equal(person.injury, 0, 'a clamped disciple is at full attack after the cap refresh');
  assert.equal(person.dan, 2, 'wash marrow does not grant breakthrough-pill bonus');
  assert.equal(pillInventoryCount(state, 10), 1);
  assert.equal(state.resources.pills, 3);

  person.linggenId = 7;
  person.linggen = LINGGEN_GRADES[7];
  person.nativeLinggenFlags = [true, true, true, true, true, false, false, false];
  const randomized = usePill(state, person.id, 10, () => 0.6);
  assert.equal(randomized.ok, true);
  assert.equal(randomized.removedRootIndex, 1, 'the highest native grade uses Unity float Range interpolation and truncation');
  assert.deepEqual(person.nativeLinggenFlags, [true, false, true, true, true, false, false, false]);
  assert.equal(person.linggenId, 6);
  assert.equal(pillInventoryCount(state, 10), 0);

  const beforeUnavailable = structuredClone(state);
  assert.equal(usePill(state, person.id, 10).ok, false, 'no wash pill remains');
  assert.deepEqual(state.resources, beforeUnavailable.resources);
});

test('native marrow washing uses strict float Range for grade 7 and leaves state unchanged on invalid draws', () => {
  const makeGradeSevenState = () => {
    const state = game();
    const person = state.disciples[0];
    Object.assign(person, {
      linggenId: 7,
      linggen: LINGGEN_GRADES[7],
      nativeLinggenFlags: [true, true, true, true, true, false, false, false],
    });
    state.resources.pillItems[10] = 1;
    state.resources.pills += 1;
    return { state, person };
  };

  const rangeCalls = [];
  const rangeRng = Object.assign(() => {
    throw new Error('grade-7 washing must use Unity float Range when available');
  }, {
    rangeFloat(minInclusive, maxInclusive) {
      rangeCalls.push([minInclusive, maxInclusive]);
      return 3.7;
    },
  });
  const valid = makeGradeSevenState();
  const validResult = usePill(valid.state, valid.person.id, 10, rangeRng);
  assert.equal(validResult.ok, true);
  assert.equal(validResult.removedRootIndex, 3);
  assert.deepEqual(rangeCalls, [[0, 4.99]]);
  assert.equal(valid.person.linggenId, 6);

  for (const invalidSample of ['0.5', null, false, -0.01, 1.01]) {
    const { state, person } = makeGradeSevenState();
    const before = structuredClone(state);
    const result = usePill(state, person.id, 10, () => invalidSample);
    assert.equal(result.ok, false, `invalid raw sample ${String(invalidSample)} must be rejected`);
    assert.deepEqual(state, before, 'invalid raw samples must not alter roots, grade, or inventory');
  }

  for (const invalidRangeResult of ['3.7', null, -0.01, 5, Number.NaN]) {
    const { state, person } = makeGradeSevenState();
    const before = structuredClone(state);
    const invalidRangeRng = Object.assign(() => 0.5, {
      rangeFloat: () => invalidRangeResult,
    });
    const result = usePill(state, person.id, 10, invalidRangeRng);
    assert.equal(result.ok, false, `invalid Range result ${String(invalidRangeResult)} must be rejected`);
    assert.deepEqual(state, before, 'invalid Range results must not alter roots, grade, or inventory');
  }

  const thrownRange = makeGradeSevenState();
  const beforeThrownRange = structuredClone(thrownRange.state);
  const throwingRangeRng = Object.assign(() => 0.5, {
    rangeFloat() {
      throw new Error('range provider failed');
    },
  });
  assert.equal(usePill(thrownRange.state, thrownRange.person.id, 10, throwingRangeRng).ok, false);
  assert.deepEqual(thrownRange.state, beforeThrownRange, 'a thrown Range provider must not mutate the wash target');
});

test('native marrow washing rebuilds known equipment and legacy effect vectors in usedanlist order', () => {
  const state = game();
  const person = state.disciples[0];
  Object.assign(person, {
    linggenId: 5,
    linggen: LINGGEN_GRADES[5],
    nativeLinggenFlags: [false, true, true, true, false, false, false, false],
    nativeLegacyId: 42,
  });
  const equipmentConditionC1 = Array(8).fill(1);
  equipmentConditionC1[1] = 2;
  equipmentConditionC1[2] = 2;
  const equipmentEffect = Array(NATIVE_EQUIPMENT_EFFECT_LENGTH).fill(0);
  equipmentEffect[8] = 30;
  const equipment = {
    id: 900,
    name: '靈根校驗法器',
    kind: EQUIPMENT_CATEGORIES[0].name,
    categoryId: 0,
    attack: 0,
    hp: 0,
    nativeOwner: person.id,
    nativeConditionC1: equipmentConditionC1,
    nativeConditions: {
      c0: Array(2).fill(1),
      c1: [...equipmentConditionC1],
      c2: Array(8).fill(1),
      c3: Array(9).fill(1),
      c4: Array(6).fill(1),
    },
    effects: equipmentEffect,
  };
  state.equipment.push(equipment);
  person.equipmentIds[0] = equipment.id;

  const legacyCondition = {
    c0: Array(2).fill(1),
    c1: Array(8).fill(1),
    c2: Array(8).fill(1),
    c3: Array(9).fill(1),
    c4: Array(6).fill(1),
  };
  legacyCondition.c1[1] = 2;
  const legacyEffect = Array(NATIVE_PERSON_EFFECT_LENGTH).fill(0);
  legacyEffect[8] = 30;
  state.nativeLegacyRecords = [{ id: 42, cond: legacyCondition, effect: legacyEffect }];
  person.effects[1].fill(99);
  person.effects[2].fill(99);
  state.resources.pillItems[10] = 1;
  state.resources.pills += 1;

  assert.equal(usePill(state, person.id, 10).ok, true);
  assert.equal(person.effects[1][8], 30,
    'the gear condition matches both remaining roots after the last active root is washed away');
  assert.deepEqual(person.effects[1].slice(0, 8), Array(8).fill(0));
  assert.deepEqual(person.effects[1].slice(9), [0, 0]);
  assert.equal(person.effects[2][8], 15,
    'legacy c1 scaling is recalculated against the two remaining active roots');
  assert.deepEqual(person.effects[2].slice(0, 8), Array(8).fill(0));
  assert.deepEqual(person.effects[2].slice(9), [0, 0]);
  assert.equal(isValidGameSave(state), true);
});

test('native marrow washing rebuilds book effects after changing lgs', () => {
  const state = game();
  const person = state.disciples[0];
  Object.assign(person, {
    linggenId: 5,
    linggen: LINGGEN_GRADES[5],
    nativeLinggenFlags: [false, true, true, true, false, false, false, false],
  });
  const condition = {
    c0: Array(2).fill(1),
    c1: [1, 1, 1, 2, 1, 1, 1, 1],
    c2: Array(8).fill(1),
    c3: Array(9).fill(1),
    c4: Array(6).fill(1),
  };
  const effect = Array(NATIVE_PERSON_EFFECT_LENGTH).fill(0);
  effect[8] = 24;
  state.techniques = [{ nativeBookRecord: { cond: condition, effect } }];
  state.nativeBookCollectionKnown = true;
  person.effects[0][8] = 99;
  state.resources.pillItems[10] = 1;
  state.resources.pills += 1;

  const result = usePill(state, person.id, 10);

  assert.equal(result.ok, true);
  assert.equal(result.removedRootIndex, 3);
  assert.equal(person.effects[0][8], 0,
    'usedanlist clears the stale book vector when washing removes the book condition\'s required root');
});

test('native marrow washing preserves saved effect vectors when equipment or legacy sources are unknown', () => {
  const state = game();
  const person = state.disciples[0];
  Object.assign(person, {
    linggenId: 5,
    linggen: LINGGEN_GRADES[5],
    nativeLinggenFlags: [false, true, true, true, false, false, false, false],
    nativeLegacyId: 42,
  });
  person.nativeEquipmentSlotsKnown[0] = false;
  person.effects[1].fill(17);
  person.effects[2].fill(23);
  state.resources.pillItems[10] = 2;
  state.resources.pills += 2;

  assert.equal(usePill(state, person.id, 10).ok, true);
  assert.deepEqual(person.effects[1], Array(NATIVE_PERSON_EFFECT_LENGTH).fill(17));
  assert.deepEqual(person.effects[2], Array(NATIVE_PERSON_EFFECT_LENGTH).fill(23));

  Object.assign(person, {
    linggenId: 5,
    linggen: LINGGEN_GRADES[5],
    nativeLinggenFlags: [false, true, true, true, false, false, false, false],
    nativeLegacyId: -1,
    nativeEffectsKnown: true,
  });
  delete person.nativeLegacyIdKnown;
  person.effects[2].fill(31);
  assert.equal(usePill(state, person.id, 10).ok, true);
  assert.deepEqual(person.effects[2], Array(NATIVE_PERSON_EFFECT_LENGTH).fill(31),
    'older native imports without explicit legacy-ID provenance do not turn a missing ID into an empty record');
});

test('native marrow washing refuses single-root and unverified or inconsistent records without spending inventory', () => {
  const state = game();
  const person = state.disciples[0];
  state.resources.pillItems[10] = 2;
  state.resources.pills += 2;
  person.linggenId = 3;
  person.nativeLinggenFlags = [true, false, false, false, false, false, false, false];
  const beforeSingleRoot = structuredClone(state.resources);
  assert.match(usePill(state, person.id, 10).message, /單靈根/);
  assert.deepEqual(state.resources, beforeSingleRoot);

  person.linggenId = 4;
  person.nativeLinggenFlags = [true, false, false, false, false, false, false, false];
  const beforeInconsistent = structuredClone(state.resources);
  assert.equal(usePill(state, person.id, 10).ok, false);
  assert.deepEqual(state.resources, beforeInconsistent);

  person.nativeLinggenFlags = undefined;
  assert.equal(usePill(state, person.id, 10).ok, false, 'legacy records without exact lgs data remain protected');
  assert.deepEqual(state.resources, beforeInconsistent);

  person.linggenId = 7;
  person.nativeLinggenFlags = [true, true, true, true, true, false, false, false];
  assert.equal(usePill(state, person.id, 10, null).ok, false, 'grade-7 washing needs a callable native-random stand-in');
  assert.deepEqual(state.resources, beforeInconsistent);
});

test('combat preview sums current and maximum attack for unique living members, including wounded members', () => {
  const state = game();
  state.disciples[2].guest = false;
  state.disciples[0].attack = 24;
  state.disciples[0].maxAttack = 38;
  state.disciples[0].injury = 1;
  state.disciples[1].attack = 32;
  state.disciples[2].attack = 42;
  state.disciples[2].maxAttack = 56;
  state.disciples[2].injury = 1;
  const stats = getFightTeamStats(state, [1, 1, 2, 3, 999]);
  assert.deepEqual(stats.members.map(({ id }) => id), [1, 3], 'the assigned worker is ineligible while an injured idle disciple remains eligible');
  assert.equal(stats.currentAttack, 66);
  assert.equal(stats.maxAttack, 94);
  state.disciples[2].attack = -1;
  const sectMasterId = state.sectMasterId;
  state.sectMasterId = null;
  assert.equal(getFightTeamStats(state, [3]).currentAttack, -1,
    'the native preview sums the stored int32 attack without an extra zero clamp');
  state.sectMasterId = sectMasterId;
  state.disciples[2].attack = 42;
  assert.deepEqual(getAutoFightTeam(state), [3], 'auto lineup selects an idle, adult disciple with at least 5 attack and over 70% force');
  state.disciples[2].attack = 39;
  assert.deepEqual(getAutoFightTeam(state), [], 'auto lineup leaves a member below 70% maximum attack unselected');
  state.disciples[2].attack = 42;
  state.disciples[2].age = 14;
  assert.deepEqual(getAutoFightTeam(state), [], 'auto lineup excludes members below the native age threshold');
  state.disciples[2].age = 15;
  assert.deepEqual(getAutoFightTeam(state), [3]);
  state.disciples[2].nativeAgeKnown = false;
  assert.deepEqual(getAutoFightTeam(state), [], 'automatic formation does not treat an explicitly unknown age as 18');
  delete state.disciples[2].nativeAgeKnown;
  delete state.disciples[2].age;
  assert.deepEqual(getAutoFightTeam(state), [], 'automatic formation excludes a person with no saved age');
  state.disciples[2].age = 15;
  for (const person of state.disciples) person.job = 'cultivate';
  const started = fight(state, 'target-0', [1, 2, 3, 4], () => 0.5);
  assert.equal(started.ok, true);
  assert.equal(started.pending, true,
    'the model starts the recovered fightbar lifecycle without adding an unsupported roster cap');
});

test('combat preview and defeat settlement process a party larger than one 30-row roster batch', () => {
  const state = game();
  const template = state.disciples.find(({ id }) => id === 3);
  const members = Array.from({ length: 31 }, (_, index) => {
    const person = structuredClone(template);
    Object.assign(person, {
      id: 1000 + index,
      guest: false,
      nativeJob: -1,
      job: 'guard',
      age: 18,
      alive: true,
      fly: false,
      isPet: false,
      leave: false,
      onevent: false,
      fly: false,
      attack: 30,
      maxAttack: 30,
      injury: 0,
    });
    return person;
  });
  state.disciples.push(...members);

  const memberIds = members.map(({ id }) => id);
  const previewTeam = getNativeFightPreviewTeam(state);
  assert.equal(previewTeam.length, 32, 'the preview includes 31 role -1 members and the sect master');
  assert.equal(getFightTeamStats(state, memberIds).members.length, 32,
    'the attack ledger has no inherited 30-row UI batch limit');
  assert.equal(getFightTeamStats(state, memberIds).currentAttack, 968);

  const started = fight(state, 'target-2', memberIds, () => 0.99);
  assert.equal(started.ok, true);
  assert.equal(started.preview.status, 'ordinary');
  assert.equal(started.teamPower, 968);

  // Isolate the population-scan assertion while still exercising native settlement.
  state.nativeCombat.remainingXuns = 1;
  const settled = advanceSeason(state, () => 0).nativeCombat;
  assert.equal(settled.status, 'defeat');
  assert.equal(settled.losses.length, 32,
    'ccrect0-model defeat processing includes every live role -1/1 member, past the 30-row roster batch');
  assert.deepEqual(new Set(settled.losses.map(({ personId }) => personId)), new Set([1, ...memberIds]));
  assert.ok(settled.losses.every(({ attack }) => attack > 0), 'the regression avoids death-side-effect assumptions');
});

test('combat expected-outcome preview follows the native showfightatk float thresholds', () => {
  const enemy = { nativeFightAttack: 100 };
  const preview = (currentAttack, maxAttack) => getNativeFightPreview(enemy, { currentAttack, maxAttack });
  assert.equal(nativeCombatPreviewEvidence.method.address, '0xb71f10');
  assert.equal(nativeCombatPreviewEvidence.expected_outcomes.dangerous.label, '非常危險');
  assert.equal(nativeCombatPreviewEvidence.expected_outcomes.ordinary.label, '普普通通');
  assert.equal(nativeCombatPreviewEvidence.expected_outcomes.easy.label, '輕鬆獲勝');
  assert.equal(nativeCombatPreviewEvidence.thresholds.target_scale, 30.000001907348633);
  assert.equal(nativeCombatPreviewEvidence.attack_ledger.setter.address, '0x00B3C234');
  assert.equal(nativeCombatPreviewEvidence.attack_ledger.value_type, 'mydicfloat.re: Dictionary<String, Double>');
  assert.equal(nativeCombatPreviewEvidence.attack_ledger.writes.atkmax.address, '0x00B722EC');
  assert.equal(nativeCombatPreviewEvidence.attack_ledger.consumer.method, 'root.ccrect0 @ 0x00BD1224');
  assert.equal(nativeCombatPreviewEvidence.flow.attack_ledger_handoff_confirmed, true);
  assert.equal(nativeCombatPreviewEvidence.flow.full_settlement_recovered, false);
  assert.equal(preview(42, 100).status, 'dangerous', 'the first branch is strict below the 0.7 team threshold');
  assert.equal(preview(43, 100).status, 'ordinary', 'crossing the first threshold leaves the ordinary/easy comparison');
  assert.equal(preview(99, 100).status, 'ordinary', 'the team must cross the float32-derived 0.3 threshold to reach easy');
  assert.equal(preview(100, 100).status, 'ordinary', 'float32 rounding keeps the exact target value below the native easy threshold');
  assert.equal(preview(101, 100).status, 'easy', 'only a strict excess of the float32-derived target threshold is easy');
  assert.equal(getNativeFightPreview({ nativeFightAttack: 0 }, { currentAttack: 0 }).status, 'ordinary',
    'equality at the second strict comparison remains ordinary');
  assert.equal(preview(43, 100_000).status, 'ordinary', 'the label compares current team force to target force, not max force');
  assert.equal(getNativeFightPreview({ nativeFightAttack: 2 ** 31 }, { currentAttack: 100 }), null,
    'values outside the native int32 target type are not interpreted');
  assert.equal(getNativeCombatSettlementThreshold(20, 6, 85), 0.7083333134651184,
    'ccrect0 converts the double quotient back to float32 before the final multiplier');
  assert.notEqual(getNativeCombatSettlementThreshold(20, 6, 85),
    Math.fround(Math.fround(85 / 100) * (Math.fround(20 * Math.fround(0.25)) / 6)),
    'omitting FCVT S0,D0 after the double division changes this native threshold');
});

test('combat formation and challenge preserve the native double attack ledger sums', () => {
  const state = game();
  const person = state.disciples[0];
  Object.assign(person, {
    attack: 16_777_217,
    maxAttack: 16_777_219,
    nativeMaxAttackExact: true,
    nativeJob: -1,
    job: 'guard',
    age: 18,
    alive: true,
    leave: false,
    guest: false,
    isPet: false,
    onevent: false,
    fly: false,
  });
  state.nativeFloats = { atk: 0, atkmax: 0 };
  state.nativeSaveMaps = { floats: { atk: 0, atkmax: 0 } };
  const expected = getFightTeamStats(state, [person.id]);
  assert.notEqual(Math.fround(expected.currentAttack), expected.currentAttack,
    'fixture crosses the float32 precision boundary so accidental f32 rounding is observable');

  assert.equal(syncNativeFightAttackLedger(state, [person.id]), true);
  assert.equal(state.nativeFloats.atk, expected.currentAttack);
  assert.equal(state.nativeFloats.atkmax, expected.maxAttack);
  assert.deepEqual(state.nativeSaveMaps.floats, state.nativeFloats,
    'the native save-map projection follows both setter writes');

  const started = fight(state, 'target-0', [person.id]);
  assert.equal(started.ok, true);
  assert.equal(state.nativeCombat.teamAttack, expected.currentAttack,
    'the pending settlement snapshot retains the exact double sum');
  assert.equal(state.nativeFloats.atk, expected.currentAttack);
  assert.equal(state.nativeFloats.atkmax, expected.maxAttack);
});

test('combat eligibility follows the native checklive filters', () => {
  assert.equal(nativeCombatEligibilityEvidence.methods['root.checklive'].address, '0x00B727B0');
  assert.equal(nativeCombatEligibilityEvidence.methods['root.autofightteam'].thresholds.current_attack_ratio_min_exclusive, 0.7);
  const state = game();
  const person = state.disciples[0];
  assert.equal(isFightTeamEligible({ alive: true, job: 'cultivate' }), false,
    'an unresolved person ID cannot pass the native dictionary lookup');
  assert.equal(isFightTeamEligible(person), true);

  person.guest = true;
  assert.equal(isFightTeamEligible(person), false, 'guests fail the native combatant check');
  assert.deepEqual(getFightTeamStats(state, [person.id]).members, []);
  person.guest = false;

  person.onevent = true;
  assert.equal(isFightTeamEligible(person), false, 'persons in a native event fail root.checklive');
  person.onevent = false;

  person.isPet = true;
  assert.equal(isFightTeamEligible(person), false, 'pets fail the native combatant check');
  person.isPet = false;

  person.leave = true;
  assert.equal(isFightTeamEligible(person), false, 'departing disciples fail the native combatant check');
  person.leave = false;

  person.job = 'herbs';
  assert.equal(isFightTeamEligible(person), false, 'active job assignments are ineligible');
  person.job = 'cultivate';
  person.nativeJob = 1;
  assert.equal(isFightTeamEligible(person), true, 'the sect leader remains manually enlistable');
  assert.equal(getAutoFightTeam(state).includes(person.id), false,
    'root.autofightteam skips positive native job codes, including the sect-master code');
  person.nativeJob = -1;
  person.job = 'guard';
  assert.equal(isFightTeamEligible(person), true, 'native job -1 exorcism-team members remain combat eligible');

  person.alive = false;
  assert.equal(isFightTeamEligible(person), false, 'dead disciples are ineligible');
  person.alive = true;

  person.fly = true;
  assert.equal(isFightTeamEligible(person), false, 'ascended disciples are marked non-live by the native check');
  assert.equal(person.alive, false, 'root.checklive mirrors its person.set_live(false) side effect');
  person.fly = false;
  person.alive = true;

  person.id = -1;
  assert.equal(isFightTeamEligible(person), false, 'the native -1 special-person sentinel is not a disciple slot');
});

test('native autofightteam assigns job -1 to each qualifying candidate', () => {
  const state = game();
  const leader = state.disciples[0];
  Object.assign(leader, { age: 18, attack: 100, maxAttack: 100, job: 'cultivate', nativeJob: 1 });
  const first = state.disciples[1];
  Object.assign(first, { age: 18, attack: 80, maxAttack: 100, job: 'cultivate', nativeJob: 0 });
  const second = state.disciples[2];
  Object.assign(second, { guest: false, age: 15, attack: 71, maxAttack: 100, job: 'cultivate', nativeJob: 0 });

  assert.deepEqual(getAutoFightTeam(state), [first.id, second.id],
    'automatic formation skips positive native jobs and uses the strict 70% threshold');
  assert.deepEqual(assignAutoFightTeam(state), [first.id, second.id]);
  for (const person of [first, second]) {
    assert.equal(person.job, 'guard');
    assert.equal(person.nativeJob, -1);
  }
  assert.deepEqual(getFightTeamStats(state, [first.id, second.id]).members.map(({ id }) => id),
    [leader.id, first.id, second.id],
    'preview totals include the fixed live role-1 sect master plus selected native exorcism-team members');
});

test('native manual combat selection persists as job -1 and restores from the roster', () => {
  assert.equal(nativeCombatTeamSelectionEvidence.roster.address, '0x00B7A4D4');
  assert.equal(nativeCombatTeamSelectionEvidence.roster.age_min_inclusive, 15);
  assert.deepEqual(nativeCombatTeamSelectionEvidence.roster.preselection_job_codes, [0, -1]);
  assert.equal(nativeCombatTeamSelectionEvidence.manual_callback.set_job_call, '0x00B3F40C');
  const masterRow = nativeCombatTeamSelectionEvidence.sect_master_row;
  assert.equal(masterRow.master_id.lookup, 'root.ints.get_Item("job1")');
  assert.equal(masterRow.leader_label.lookup, 'root.helps.re["leader"]');
  assert.equal(nativeCombatTeamSelectionEvidence.analysis_method.verified_literal_handles.leader.value, 'leader');
  assert.equal(nativeCombatTeamSelectionEvidence.analysis_method.verified_literal_handles.job1.value, 'job1');
  assert.equal(nativeCombatTeamSelectionEvidence.analysis_method.verified_literal_handles.multpagenum.value, 'multpagenum');
  assert.deepEqual(nativeCombatTeamSelectionEvidence.native_preview_roles.included_native_job_codes, [-1, 1]);
  assert.equal(nativeCombatTeamSelectionEvidence.native_preview_roles.age_gate.showfightatk_reads_age, false);
  assert.equal(nativeCombatTeamSelectionEvidence.native_preview_roles.age_gate.checklive_reads_age, false);
  assert.equal(nativeCombatTeamSelectionEvidence.team_modal_callbacks.confirmation_and_fight_setup.roster_page_reset.key,
    "root.ints['multpagenum']");
  assert.equal(nativeCombatTeamSelectionEvidence.team_modal_callbacks.confirmation_and_fight_setup.roster_page_reset.value, -1);
  assert.match(masterRow.selection_boundary, /ccrect0 defeat settlement scans its enumerated source collection to exhaustion/);
  assert.match(masterRow.selection_boundary, /does not prove the separate battle-animation coroutine's actor set/);
  assert.equal(nativeCombatTeamSelectionEvidence.settlement_cross_reference.evidence,
    'research/evidence/native-combat-settlement-analysis.json');
  assert.equal(nativeCombatTeamSelectionEvidence.settlement_cross_reference.framework_sha256,
    nativeCombatSettlementEvidence.target.unityframework_sha256);
  assert.equal(nativeCombatTeamSelectionEvidence.settlement_cross_reference.root_txt_sha256,
    nativeCombatSettlementEvidence.source_hashes['root.txt']);
  assert.equal(nativeCombatTeamSelectionEvidence.settlement_cross_reference.defeat_scan_explicit_count_limit, false);
  assert.match(nativeCombatTeamSelectionEvidence.settlement_cross_reference.scope_boundary,
    /does not establish the separate battle-animation coroutine actor set/);
  const state = game();
  const leader = state.disciples[0];
  assert.equal(isNativeFightTeamSelectable(leader), false,
    'positive native sect-master role is outside the confirmed 0/-1 preselection gates');
  assert.equal(setNativeFightTeamMember(state, leader.id, true), false);
  assert.equal(leader.nativeJob, 1, 'unsupported special roles are left untouched');
  assert.deepEqual(getNativeFightPreviewTeam(state), [leader.id],
    'the role-1 sect master is fixed in the preview team without changing its native role');
  assert.deepEqual(getFightTeamStats(state, []).members.map(({ id }) => id), [leader.id],
    'the expected-outcome preview counts the live sect master');
  leader.guest = true;
  assert.deepEqual(getNativeFightPreviewTeam(state), [], 'the sect master still has to pass checklive');
  leader.guest = false;

  const candidate = structuredClone(state.disciples[1]);
  Object.assign(candidate, {
    id: 5, job: 'cultivate', nativeJob: 0, age: 14, alive: true, guest: false,
    isPet: false, leave: false, onevent: false, fly: false,
  });
  state.disciples.push(candidate);
  assert.equal(isNativeFightTeamSelectable(candidate), false, 'the preselection gates reject people younger than 15');
  assert.equal(setNativeFightTeamMember(state, candidate.id, true), false);

  candidate.age = 15;
  candidate.nativeAgeKnown = false;
  assert.equal(isNativeFightTeamSelectable(candidate), false,
    'the editable team gate rejects an age explicitly marked unknown');
  assert.equal(setNativeFightTeamMember(state, candidate.id, true), false);
  candidate.nativeAgeKnown = true;
  assert.equal(isNativeFightTeamSelectable(candidate), true,
    'a marked-known age at the native threshold remains selectable');
  delete candidate.age;
  assert.equal(isNativeFightTeamSelectable(candidate), false,
    'the editable team gate rejects a missing age instead of defaulting to 18');
  candidate.age = 15;
  delete candidate.nativeAgeKnown;
  assert.equal(isNativeFightTeamSelectable(candidate), true, 'age 15 meets the inclusive roster gate');
  assert.deepEqual(getNativeAssignedFightTeam(state), []);
  assert.equal(setNativeFightTeamMember(state, candidate.id, true), true);
  assert.equal(candidate.nativeJob, -1);
  assert.equal(candidate.job, 'guard');
  assert.deepEqual(getNativeAssignedFightTeam(state), [candidate.id]);

  candidate.age = 14;
  candidate.nativeAgeKnown = false;
  assert.equal(isNativeFightTeamSelectable(candidate), false,
    'a saved exorcism-team role does not bypass the age gate');
  assert.deepEqual(getNativeAssignedFightTeam(state), [],
    'the active route selection omits a previously selected underage disciple');
  assert.equal(candidate.nativeJob, -1,
    'opening the route does not clear the saved native role when the age gate fails');
  assert.deepEqual(getNativeFightPreviewTeam(state), [leader.id, candidate.id],
    'showfightatk still includes a live saved role -1 member because its preview filter has no age gate');
  assert.deepEqual(getFightTeamStats(state, getNativeFightPreviewTeam(state)).members.map(({ id }) => id),
    [leader.id, candidate.id],
    'the expected-force total includes saved role -1 members omitted from the editable age-gated set');
  candidate.age = 15;
  delete candidate.nativeAgeKnown;
  assert.deepEqual(getNativeAssignedFightTeam(state), [candidate.id],
    'the saved role is selected again when a later route entry meets the age gate');

  candidate.guest = true;
  assert.deepEqual(getNativeAssignedFightTeam(state), [],
    'a saved role is omitted while root.checklive eligibility fails');
  assert.equal(candidate.nativeJob, -1,
    'the checklive gate does not clear the saved native role');
  candidate.guest = false;
  assert.deepEqual(getNativeAssignedFightTeam(state), [candidate.id],
    'the saved role is selected again after checklive eligibility returns');

  assert.equal(setNativeFightTeamMember(state, candidate.id, false), true);
  assert.equal(candidate.nativeJob, 0);
  assert.equal(candidate.job, 'cultivate');
  assert.deepEqual(getNativeAssignedFightTeam(state), []);
});

test('native fight roster row healing callback is tied to the person heal method and disables after treatment', () => {
  const callback = nativeCombatTeamSelectionEvidence.team_modal_callbacks.roster_row_heal;
  assert.equal(callback.method, 'root.<show10fightteam>b__1');
  assert.equal(callback.target, 'root.heal @ 0x00B7DB9C');
  assert.equal(callback.post_treatment, 'Calls Selectable.set_interactable(false) on its captured heal control at 0x00BE8FCC.');
  assert.match(callback.localization, /heal = 治療/);
  assert.match(callback.prototype_mapping, /individual heal button/);
});

test('optional native combat flags accept old saves but reject malformed values', () => {
  const state = game();
  const oldSave = structuredClone(state);
  for (const person of oldSave.disciples) {
    delete person.isPet;
    delete person.leave;
    delete person.onevent;
  }
  assert.equal(isValidGameSave(oldSave), true, 'older saves may omit optional native eligibility flags');

  state.disciples[0].isPet = 'yes';
  assert.equal(isValidGameSave(state), false);
  state.disciples[0].isPet = false;
  state.disciples[0].leave = 1;
  assert.equal(isValidGameSave(state), false);
  state.disciples[0].leave = false;
  state.disciples[0].onevent = 'yes';
  assert.equal(isValidGameSave(state), false);
  state.disciples[0].onevent = false;
});

test('team healing applies the native individual treatment to every selected member', () => {
  const state = game();
  state.disciples[0].attack = 28;
  state.disciples[0].maxAttack = 38;
  state.disciples[1].attack = 25;
  state.disciples[1].maxAttack = 32;
  state.resources.pillItems[0] = 20;
  state.resources.pills = 22;

  const result = healAll(state, [1, 2, 1]);
  assert.equal(result.ok, true);
  assert.equal(result.treated, 2);
  assert.equal(result.restored, 17);
  assert.equal(result.pillsUsed, 17);
  assert.equal(state.disciples[0].attack, 38);
  assert.equal(state.disciples[1].attack, 32);
  assert.equal(pillInventoryCount(state, 0), 3);
  assert.equal(state.nativeFloats.atk, getFightTeamStats(state, [1, 2]).currentAttack,
    'root.healall refreshes the atk ledger after treating the selected roster');
});

test('all eight equipment recipes match native cost and unlock tables and charge atomically', () => {
  const rows = (name) => nativeDataEvidence.nested_tables[name].rows.map((row) => row.values);
  assert.deepEqual(NATIVE_GAME_TABLES.equipcost, rows('equipcost'));
  assert.deepEqual(NATIVE_GAME_TABLES.equipunlock, rows('equipunlock'));
  assert.equal(NATIVE_GAME_TABLES.equipcost.length, 8);
  assert.equal(NATIVE_GAME_TABLES.equipunlock.length, 8);
  for (let level = 0; level < 8; level += 1) {
    const recipe = getEquipmentRecipe(level);
    assert.deepEqual(recipe.directCosts.map(({ resourceId, amount }) => [resourceId, amount]),
      Array.from({ length: rows('equipcost')[level].length / 2 }, (_, index) => [rows('equipcost')[level][index * 2], rows('equipcost')[level][index * 2 + 1]]));
    assert.deepEqual(recipe.unlockConsumes.map(({ resourceId, amount }) => [resourceId, amount]),
      Array.from({ length: rows('equipunlock')[level].length / 2 }, (_, index) => [rows('equipunlock')[level][index * 2], rows('equipunlock')[level][index * 2 + 1]]));
  }

  const state = game();
  state.resources.stones = 800;
  state.resources.nativeItems = { 1: 30 };
  const recipe = getEquipmentRecipe(1);
  assert.deepEqual(recipe.costs.map(({ resourceId, amount }) => [resourceId, amount]), [[0, 720], [1, 19]]);
  assert.equal(canCraftEquipment(state, 1).ok, true);
  const result = createEquipment(state, 'weapon', 1);
  assert.equal(result.ok, true);
  assert.equal(state.resources.stones, 80);
  assert.equal(state.resources.nativeItems[1], 11);
  assert.equal(result.item.forgeLevel, 1);
  assert.equal(result.item.nativeSaveRecordProjectable, true);
  assert.deepEqual(Object.fromEntries(['c0', 'c1', 'c2', 'c3', 'c4'].map((key) => [key, result.item.nativeConditions[key].length])), {
    c0: 2, c1: 8, c2: 8, c3: 9, c4: 6,
  });
  assert.deepEqual(result.item.facekey, []);
  assert.deepEqual(result.item.facevalue, []);

  state.resources.stones = 719;
  const before = structuredClone(state.resources);
  const blocked = createEquipment(state, 'weapon', 1);
  assert.equal(blocked.ok, false);
  assert.deepEqual(state.resources, before, 'an incomplete recipe must not partially spend resources');
  assert.equal(getEquipmentRecipe(8), null);
});

test('native equipment categories and randomized effect values follow recovered tables', (t) => {
  const locale = readPrivateLocale(t);
  if (locale === null) return;
  const effectBase = nativeDataEvidence.named_direct_dns_fields.find((field) => field.name === 'equipeffectbase').typed_values;
  assert.deepEqual(EQUIPMENT_CATEGORIES.map(({ name }) => name), Array.from({ length: 5 }, (_, id) => locale[`equip${id}`]));
  assert.deepEqual(EQUIPMENT_CATEGORIES.map(({ id, subtypes }) => subtypes.map((_, subtypeId) => locale[`equip${id}${subtypeId}`])),
    EQUIPMENT_CATEGORIES.map(({ subtypes }) => subtypes));
  assert.deepEqual(EQUIPMENT_TIERS, Array.from({ length: 8 }, (_, id) => locale[`mlevel${id}`]));
  assert.deepEqual(EQUIPMENT_EFFECTS, Array.from({ length: NATIVE_EQUIPMENT_EFFECT_LENGTH }, (_, id) => locale[`effect${id}`]));
  assert.deepEqual(NATIVE_EQUIPMENT_EFFECT_BASE, effectBase);
  assert.equal(NATIVE_EQUIPMENT_EFFECT_MULTIPLIER, nativeDataEvidence.static_scalars.equipeffectbasem.value);
  assert.equal(NATIVE_EQUIPMENT_EFFECT_LENGTH, nativeDataEvidence.static_scalars.effectlength.value);

  const state = game();
  state.resources.stones = 5000;
  state.resources.nativeItems = { 1: 200, 2: 50 };
  state.disciples[0].exp = 0;
  const values = [0];
  const rangeValues = [1.25, 0, 1, 1, 3, 0.5, 0];
  const rngCalls = [];
  const equipmentRng = () => {
    rngCalls.push(['value']);
    return values.shift() ?? 0;
  };
  equipmentRng.rangeFloat = (minInclusive, maxInclusive) => {
    rngCalls.push(['rangeFloat', minInclusive, maxInclusive]);
    return rangeValues.shift() ?? minInclusive;
  };
  const result = createEquipment(state, 4, 2, equipmentRng);
  assert.equal(result.ok, true);
  assert.equal(result.item.kind, '武器');
  assert.equal(result.item.subtype, '劍');
  assert.equal(result.item.name, '宙階劍·小小');
  assert.equal(result.item.nativeNameCoverage, 'verified-equip-initname-name-format');
  assert.deepEqual(result.item.effectKeys, [0, 3]);
  assert.equal(result.item.effects.length, NATIVE_EQUIPMENT_EFFECT_LENGTH);
  assert.equal(result.item.effects[0], 27);
  assert.equal(result.item.effects[3], 22.5);
  const effectRow = NATIVE_GAME_TABLES.equipeffectrange[4][2];
  assert.deepEqual(rngCalls, [
    ['rangeFloat', 0, Math.fround(4.99)], ['rangeFloat', 0, Math.fround(5.99)],
    ['rangeFloat', 1, Math.fround(effectRow.length + Math.fround(-0.01))], ['rangeFloat', 0.5, 1.5],
    ['rangeFloat', 1, Math.fround(effectRow.length + Math.fround(-0.01))], ['rangeFloat', 0.5, 1.5],
    ['value'], ['rangeFloat', 0, Math.fround(4.99)],
    ['value'], ['value'],
  ], 'root.createquip draws category, cttypes subtype, effects, then condition values in native order');
  assert.deepEqual(result.item.nativeConditions.c0, [1, 1], 'category 4 leaves both native c0 slots at their constructor defaults');
  assert.deepEqual(result.item.nativeConditionC1, [2, 1, 1, 1, 1, 1, 1, 1],
    'crafted gear stores the condition generated after its effect rolls');
  assert.equal(getEquipmentAttackBonus(result.item, 100), 22.5);
  assert.deepEqual(getEquipmentEffectSummary(result.item).map(({ id, value }) => [id, value]), [[0, 27], [3, 22.5]]);
  const cultivationBaseline = structuredClone(state);
  const disciple = state.disciples[0];
  assert.equal(equipItem(state, disciple.id, result.item.id).ok, true);
  result.item.effects[0] = 10;
  result.item.effects[1] = 5;
  result.item.effects[2] = 10;
  assert.equal(getEquipmentAttackBonus(result.item, 100), 32.5);
  const rateBeforeGearEffect = breakthroughRate(state, disciple).rawRate;
  result.item.effects[8] = 1.25;
  assert.equal(breakthroughRate(state, disciple).rawRate, rateBeforeGearEffect + 1.25);
  advanceSeason(cultivationBaseline, () => 0.99);
  advanceSeason(state, () => 0.99);
  assert.equal(state.disciples[0].exp - cultivationBaseline.disciples[0].exp, 6,
    'effect IDs 0 and 1 apply percentage and absolute cultivation bonuses');
  assert.equal(isValidGameSave(state), true, 'new native-length facevalue vectors must round-trip through save validation');
});

test('equip.initname uses two integer suffix ranges and stores the second suffix at level 6+', () => {
  assert.equal(NATIVE_EQUIPMENT_NAME_SUFFIX_POOL.length, 93);
  assert.equal(NATIVE_EQUIPMENT_NAME_SUFFIX_POOL.filter((suffix) => suffix === '小').length, 2,
    'duplicate source indices retain their native selection weight');
  assert.equal(NATIVE_EQUIPMENT_NAME_SUFFIX_POOL.filter((suffix) => suffix === '清').length, 2);

  const createNamedEquipment = (level) => {
    const state = game();
    state.resources.stones = 5_000_000;
    state.resources.nativeItems = Object.fromEntries(Array.from({ length: 32 }, (_, id) => [id, 1_000_000]));
    const rangeCalls = [];
    const suffixIndexes = [0, 92];
    const rng = () => 0.95;
    rng.rangeFloat = (minInclusive) => minInclusive;
    rng.rangeInt = (minInclusive, maxExclusive) => {
      rangeCalls.push([minInclusive, maxExclusive]);
      return suffixIndexes.shift();
    };
    const result = createEquipment(state, 0, level, rng);
    assert.equal(result.ok, true);
    assert.deepEqual(rangeCalls, [[0, 93], [0, 93]], 'name generation calls Random.Range(int,int) twice with maxExclusive Count');
    return result.item;
  };

  const level5 = createNamedEquipment(5);
  assert.equal(level5.name, '玄階冠·小露');
  assert.equal(level5.soulname, '', 'native equip.initname skips the soulname field write below level 6');

  const level6 = createNamedEquipment(6);
  assert.equal(level6.name, '地階冠·小露');
  assert.equal(level6.soulname, '露', 'native equip.initname stores the second selected suffix at level 6 and above');
});

test('root.createquip uses cttypes Float Range bounds and truncates subtype endpoints', () => {
  const makeItem = (category, useUpperEndpoint) => {
    const state = game();
    state.resources.stones = 100000;
    state.resources.nativeItems = Object.fromEntries(Array.from({ length: 20 }, (_, id) => [id, 100000]));
    const rangeCalls = [];
    const equipmentRng = () => 0.6;
    equipmentRng.rangeFloat = (minInclusive, maxInclusive) => {
      rangeCalls.push([minInclusive, maxInclusive]);
      if (rangeCalls.length === 1) return 0;
      if (rangeCalls.length === 2) return useUpperEndpoint ? maxInclusive : minInclusive;
      return minInclusive;
    };
    const result = createEquipment(state, category, 0, equipmentRng);
    assert.equal(result.ok, true);
    assert.deepEqual(rangeCalls.slice(0, 2), [
      [0, Math.fround(4.99)], [0, Math.fround(category === 4 ? 5.99 : 3.99)],
    ], 'category draw precedes Float Range(0,cttypes[category])');
    return result.item;
  };

  for (let category = 0; category < 5; category += 1) {
    const lowest = makeItem(category, false);
    assert.equal(lowest.subtypeId, 0);
    assert.equal(lowest.subtype, EQUIPMENT_CATEGORIES[category].subtypes[0]);

    const highestIndex = category === 4 ? 5 : 3;
    const highest = makeItem(category, true);
    assert.equal(highest.subtypeId, highestIndex,
      `FCVTZS of the category ${category} ctor-default upper endpoint gives ${highestIndex}`);
    assert.equal(highest.subtype, EQUIPMENT_CATEGORIES[category].subtypes[highestIndex],
      'the truncated subtype index resolves through the category render table');
  }
});

test('root.createquip writes c0 subtype markers only for subtype 0/1 outside category 4', () => {
  const makeC0 = (category, subtypeId) => {
    const state = game();
    state.resources.stones = 100000;
    state.resources.nativeItems = Object.fromEntries(Array.from({ length: 20 }, (_, id) => [id, 100000]));
    let rangeCalls = 0;
    const equipmentRng = () => 0.6;
    equipmentRng.rangeFloat = (minInclusive, maxInclusive) => {
      rangeCalls += 1;
      if (rangeCalls === 1) return 0;
      if (rangeCalls === 2) return subtypeId;
      return minInclusive;
    };
    const result = createEquipment(state, category, 0, equipmentRng);
    assert.equal(result.ok, true);
    assert.equal(result.item.subtypeId, subtypeId);
    return result.item.nativeConditions.c0;
  };

  assert.deepEqual(makeC0(0, 0), [2, 1]);
  assert.deepEqual(makeC0(0, 1), [1, 2]);
  assert.deepEqual(makeC0(0, 2), [1, 1]);
  assert.deepEqual(makeC0(0, 3), [1, 1]);
  assert.deepEqual(makeC0(4, 0), [1, 1]);
  assert.deepEqual(makeC0(4, 1), [1, 1]);
});

test('native five equipment categories have independent slots, ownership, replacement, and effects', () => {
  const state = game();
  const person = state.disciples[0];
  person.nativeEquipmentSlotsKnown = Array(NATIVE_EQUIPMENT_SLOT_COUNT).fill(false);
  const items = EQUIPMENT_CATEGORIES.map((category, slot) => ({
    id: 100 + slot,
    name: `${category.name}測試法器`,
    kind: category.name,
    categoryId: category.id,
    attack: 0,
    hp: 0,
    effects: Array(NATIVE_EQUIPMENT_EFFECT_LENGTH).fill(0),
    nativeOwner: -1,
  }));
  items[0].effects[8] = 0.75;
  items[4].effects[8] = 1.25;
  state.equipment.push(...items);

  for (const item of items) assert.equal(equipItem(state, person.id, item.id).slot, item.categoryId);
  assert.deepEqual(person.equipmentIds, items.map(({ id }) => id));
  assert.deepEqual(person.nativeEquipmentSlotsKnown, Array(NATIVE_EQUIPMENT_SLOT_COUNT).fill(true),
    'explicit equip actions make their native category-slot writes projectable');
  assert.deepEqual(getGears(state, person).map(({ id }) => id), items.map(({ id }) => id));
  assert.equal(items.every((item) => getEquipmentOwner(state, item) === person.id), true);
  const equippedSlots = person.equipmentIds;
  person.equipmentIds = Array(NATIVE_EQUIPMENT_SLOT_COUNT).fill(null);
  const withoutGear = breakthroughRate(state, person).rawRate;
  person.equipmentIds = equippedSlots;
  const withGear = breakthroughRate(state, person).rawRate;
  assert.equal(withGear - withoutGear, 2, 'breakthrough gear bonuses add across worn categories');

  const replacement = { ...items[4], id: 200, name: '新武器', effects: [...items[4].effects], nativeOwner: -1 };
  state.equipment.push(replacement);
  assert.equal(equipItem(state, person.id, replacement.id).slot, 4);
  assert.equal(person.equipmentIds[4], replacement.id);
  assert.equal(getEquipmentOwner(state, items[4]), -1, 'replaced gear returns to available stock');
  assert.equal(getEquipmentOwner(state, replacement), person.id);

  assert.equal(unequipItem(state, person.id, 2).ok, true);
  assert.equal(person.equipmentIds[2], null, 'one slot can be cleared without unequipping the other four');
  assert.equal(person.nativeEquipmentSlotsKnown[2], true, 'explicit unequip actions mark the native slot as known');
  assert.equal(getEquipmentOwner(state, items[2]), -1);
  assert.equal(getGears(state, person).length, 4);
  assert.equal(isValidGameSave(state), true);
});

test('native equipment effect tail scales by the matched active linggen conditions', () => {
  const state = game();
  const person = state.disciples[0];
  person.nativeLinggenFlags = [true, true, false, false, false, false, false, false];
  const item = {
    id: 900,
    name: '靈根校驗法器',
    kind: EQUIPMENT_CATEGORIES[0].name,
    categoryId: 0,
    attack: 0,
    hp: 0,
    nativeOwner: -1,
    nativeConditionC1: [2, 1, 1, 1, 1, 1, 1, 1],
    nativeConditions: {
      c0: Array(2).fill(1),
      c1: [2, 1, 1, 1, 1, 1, 1, 1],
      c2: Array(8).fill(1),
      c3: Array(9).fill(1),
      c4: Array(6).fill(1),
    },
    effects: Array(NATIVE_EQUIPMENT_EFFECT_LENGTH).fill(0),
  };
  item.effects[8] = 4;
  item.effects[9] = 10;
  item.effects[10] = 2;
  state.equipment.push(item);

  assert.equal(getNativeEquipmentLinggenFactor(person, item), 0.5,
    'one of two active linggen flags satisfies cond.c1 == 2');
  assert.deepEqual(getNativeEquipmentEffectTotals(person, [item]).effects.slice(8), [2, 5, 1]);
  assert.equal(getNativeEquipmentEffectTotals(person, [item]).complete, true);
  assert.equal(equipItem(state, person.id, item.id).ok, true);
  const equippedRate = breakthroughRate(state, person);
  assert.equal(equippedRate.additions.find(({ label }) => label === '法器突破機率').value, 2);
  assert.equal(equippedRate.estimated, false);
  assert.deepEqual(equippedRate.nativeGearEffectFactors, [{ equipmentId: item.id, factor: 0.5, known: true }]);

  const incomplete = {
    ...item, id: 901, nativeConditionC1: undefined, nativeConditions: undefined, nativeOwner: -1,
  };
  state.equipment.push(incomplete);
  person.equipmentIds[0] = incomplete.id;
  incomplete.nativeOwner = person.id;
  const estimatedRate = breakthroughRate(state, person);
  assert.equal(estimatedRate.additions.find(({ label }) => label === '法器突破機率').value, 4,
    'records without native condition arrays retain the prior prototype estimate');
  assert.equal(estimatedRate.estimated, true);
  assert.equal(estimatedRate.nativeGearEffectFactors[0].known, false);

  item.mar = true;
  person.equipmentIds[0] = item.id;
  item.nativeOwner = person.id;
  const damagedRate = breakthroughRate(state, person);
  assert.equal(damagedRate.additions.find(({ label }) => label === '法器突破機率').value, 0,
    'damaged equipment contributes no native addequipeff effects');

  const zeroElementPerson = { nativeLinggenFlags: Array(8).fill(false) };
  assert.equal(getNativeEquipmentLinggenFactor(zeroElementPerson, item), 1,
    'the native method keeps its initial factor of one when no linggen flag is active');
  const noMatchItem = { nativeConditionC1: Array(8).fill(1) };
  assert.equal(getNativeEquipmentLinggenFactor(person, noMatchItem), 1,
    'the native method also retains factor one when active linggen flags produce no c1 == 2 matches');
  assert.equal(isValidGameSave(state), true, 'the optional native arrays are validated as additive v13 fields');
  const badLinggenSave = structuredClone(state);
  badLinggenSave.disciples[0].nativeLinggenFlags[0] = 1;
  assert.equal(isValidGameSave(badLinggenSave), false, 'native linggen flags must preserve Boolean[8] shape');
  const badConditionSave = structuredClone(state);
  badConditionSave.equipment.find(({ id }) => id === item.id).nativeConditionC1.pop();
  assert.equal(isValidGameSave(badConditionSave), false, 'native c1 conditions must preserve Int32[8] shape');
  const outOfRangeConditionSave = structuredClone(state);
  outOfRangeConditionSave.equipment.find(({ id }) => id === item.id).nativeConditionC1[0] = 0x80000000;
  assert.equal(isValidGameSave(outOfRangeConditionSave), false, 'native c1 values must fit their signed Int32 field');
});

test('person.addequipeff applies imported ccond gates and preserves unknown condition status', () => {
  assert.equal(nativePersonCcondEvidence.person_addequipeff.destination, 'person._effect1');
  assert.equal(nativePersonCcondEvidence.person_addequipeff.raw_slice_sha256,
    '608c7fe5f5f11e846ffce58c35ad14a127d446f97f06a49e396f05750260e6b3');
  const state = game();
  const person = state.disciples[0];
  person.sexCode = 3;
  person.linggenId = 0;
  person.nativeLevelL = 2;
  person.nativeLinggenFlags = [true, false, false, false, false, false, false, false];
  const conditions = {
    c0: Array(2).fill(1),
    c1: Array(8).fill(1),
    c2: Array(8).fill(1),
    c3: Array(9).fill(1),
    c4: Array(6).fill(1),
  };
  conditions.c3[2] = 2;
  const item = {
    id: 912,
    name: '條件刷新校驗法器',
    kind: EQUIPMENT_CATEGORIES[0].name,
    subtype: EQUIPMENT_CATEGORIES[0].subtypes[0],
    categoryId: 0,
    subtypeId: 0,
    nativeType1: 0,
    nativeOwner: person.id,
    nativeConditionC1: [...conditions.c1],
    nativeConditions: structuredClone(conditions),
    effects: Array(NATIVE_EQUIPMENT_EFFECT_LENGTH).fill(0),
    effectKeys: [],
    level: 0,
    forgeLevel: 0,
    tier: EQUIPMENT_TIERS[0],
    soul: 0,
    soulb: false,
    mar: false,
  };
  item.effects[8] = 5;
  state.equipment.push(item);
  person.equipmentIds[0] = item.id;

  const matching = getNativeEquipmentEffectTotals(person, [item]);
  assert.equal(matching.effects[8], 5);
  assert.equal(matching.conditionResults[0].result, true);
  assert.equal(matching.complete, true);

  person.nativeLevelL = 1;
  const mismatch = getNativeEquipmentEffectTotals(person, [item]);
  assert.equal(mismatch.effects[8], 0, 'native ccond mismatch excludes this equipment effect');
  assert.equal(mismatch.conditionResults[0].result, false);
  assert.equal(mismatch.complete, true);
  person.effects[1][8] = 99;
  const refreshedMismatch = gameApi.refreshNativePersonEffectVectors(state, person);
  assert.equal(refreshedMismatch.equipment.status, 'applied');
  assert.equal(person.effects[1][8], 0, 'a complete ccond mismatch clears the stale equipment contribution');

  delete person.nativeLevelL;
  const unknown = getNativeEquipmentEffectTotals(person, [item]);
  assert.equal(unknown.effects[8], 5, 'incomplete inputs retain the existing estimate');
  assert.equal(unknown.conditionResults[0].result, null);
  assert.equal(unknown.complete, false);

  person.nativeLevelL = 2;
  conditions.c4[2] = 2;
  item.nativeConditions = structuredClone(conditions);
  item.nativeConditionC1 = [...conditions.c1];
  const slotGear = {
    id: 913, name: '第五格校驗法器', kind: EQUIPMENT_CATEGORIES[4].name,
    subtype: EQUIPMENT_CATEGORIES[4].subtypes[0], categoryId: 4, subtypeId: 0,
    nativeType1: 2, attack: 0, hp: 0, nativeOwner: person.id, mar: false,
    effects: Array(NATIVE_EQUIPMENT_EFFECT_LENGTH).fill(0),
    nativeConditionC1: Array(8).fill(1),
    nativeConditions: {
      c0: Array(2).fill(1), c1: Array(8).fill(1), c2: Array(8).fill(1),
      c3: Array(9).fill(1), c4: Array(6).fill(1),
    },
    level: 0, forgeLevel: 0, soul: 0, soulb: false,
  };
  state.equipment.push(slotGear);
  person.equipmentIds[4] = slotGear.id;
  const slotFourMatch = getNativeEquipmentEffectTotals(person, [item], { slot4Scalar: 2 });
  assert.equal(slotFourMatch.effects[8], 5, 'c4 reads the fifth equipped record native type1 scalar');
  const slotFourMismatch = getNativeEquipmentEffectTotals(person, [item], { slot4Scalar: 1 });
  assert.equal(slotFourMismatch.effects[8], 0);

  const validationState = game();
  const personForSave = validationState.disciples[0];
  const savedConditions = {
    c0: Array(2).fill(1), c1: Array(8).fill(1), c2: Array(8).fill(1),
    c3: Array(9).fill(1), c4: Array(6).fill(1),
  };
  const savedItem = {
    id: 300, name: '保存校驗法器', kind: EQUIPMENT_CATEGORIES[0].name,
    subtype: EQUIPMENT_CATEGORIES[0].subtypes[0], categoryId: 0, subtypeId: 0, nativeType1: 0,
    nativeOwner: personForSave.id, attack: 0, hp: 0, effects: Array(NATIVE_EQUIPMENT_EFFECT_LENGTH).fill(0),
    nativeConditionC1: [...savedConditions.c1], nativeConditions: savedConditions,
    effectKeys: [], level: 0, forgeLevel: 0, tier: EQUIPMENT_TIERS[0], soul: 0, soulb: false, mar: false,
  };
  validationState.equipment.push(savedItem);
  personForSave.equipmentIds[0] = savedItem.id;
  assert.equal(isValidGameSave(validationState), true);
  const malformedConditions = structuredClone(validationState);
  malformedConditions.equipment.find(({ id }) => id === savedItem.id).nativeConditions.c3.pop();
  assert.equal(isValidGameSave(malformedConditions), false, 'full native equipment conditions retain their fixed array shapes');
  const mismatchedC1 = structuredClone(validationState);
  mismatchedC1.equipment.find(({ id }) => id === savedItem.id).nativeConditions.c1[0] = 0;
  assert.equal(isValidGameSave(mismatchedC1), false, 'the c1 convenience field cannot contradict the imported full condition');
});

test('person.ccond checks native sex, lgs, scalar selectors, and slot-four constraints', () => {
  const condition = {
    c0: Array(2).fill(1),
    c1: Array(8).fill(1),
    c2: Array(8).fill(1),
    c3: Array(9).fill(1),
    c4: Array(6).fill(1),
  };
  condition.c0[0] = 2;
  condition.c0[1] = 0;
  condition.c1[0] = 2;
  condition.c1[1] = 0;
  condition.c2[5] = 2;
  condition.c3[2] = 2;
  condition.c4[4] = 2;
  const person = {
    sexCode: 3,
    nativeLinggenFlags: [true, false, false, false, false, false, false, false],
    linggenId: 5,
    nativeLevelL: 2,
  };

  assert.equal(nativePersonMatchesCondition(person, condition, { slot4Scalar: 4 }), true);
  assert.equal(nativePersonMatchesCondition({ ...person, sexCode: 4 }, condition, { slot4Scalar: 4 }), false,
    'sex codes 3 and 4 select opposite c0 entries');
  assert.equal(nativePersonMatchesCondition({ ...person, sexCode: null }, condition, { slot4Scalar: 4 }), null,
    'unknown sex stays indeterminate when c0 distinguishes the two native codes');
  assert.equal(nativePersonMatchesCondition({ ...person, nativeLinggenFlags: [false, false, false, false, false, false, false, false] }, condition, { slot4Scalar: 4 }), false,
    'c1 value 2 requires the corresponding lgs flag');
  assert.equal(nativePersonMatchesCondition({ ...person, nativeLinggenFlags: [true, true, false, false, false, false, false, false] }, condition, { slot4Scalar: 4 }), false,
    'c1 value 0 forbids the corresponding lgs flag');
  assert.equal(nativePersonMatchesCondition({ ...person, linggenId: 4 }, condition, { slot4Scalar: 4 }), false);
  assert.equal(nativePersonMatchesCondition({ ...person, nativeLevelL: 3 }, condition, { slot4Scalar: 4 }), false);
  assert.equal(nativePersonMatchesCondition(person, condition, { slot4Scalar: 3 }), false);
  assert.equal(nativePersonMatchesCondition(person, condition, { slot4Scalar: -1 }), false,
    'an unequipped slot cannot satisfy a required c4 selector');
  assert.equal(nativePersonMatchesCondition({ ...person, nativeLevelL: undefined }, condition, { slot4Scalar: 4 }), null,
    'a missing native scalar remains unknown when its condition constrains the value');

  const unrestricted = Object.fromEntries(Object.entries(condition).map(([key, values]) => [key, values.map(() => 1)]));
  assert.equal(nativePersonMatchesCondition({}, unrestricted), true,
    'wildcard arrays do not require unavailable person or equipment values');
  assert.equal(nativePersonMatchesCondition(person, { ...condition, c4: Array(5).fill(1) }, { slot4Scalar: 4 }), null,
    'array shapes must match the native c0-c4 constructor lengths');
});

test('native addlegacyeff clears effect2 and applies the c1-weighted legacy tail', () => {
  const state = game();
  const person = state.disciples[0];
  person.nativeLinggenFlags = [true, true, true, false, false, false, false, false];
  person.linggenId = 0;
  person.nativeLevelL = 0;
  const condition = {
    c0: Array(2).fill(1),
    c1: Array(8).fill(1),
    c2: Array(8).fill(1),
    c3: Array(9).fill(1),
    c4: Array(6).fill(1),
  };
  condition.c1[0] = 2;
  const effect = Array(NATIVE_PERSON_EFFECT_LENGTH).fill(0);
  effect[8] = 30;
  effect[9] = -10;
  effect[10] = 100;
  person.effects[2].fill(99);

  const result = applyNativeLegacyEffects(person, { cond: condition, effect });
  assert.equal(result.status, 'applied');
  assert.equal(result.activeLinggenCount, 3);
  assert.equal(result.matchingLinggenCount, 1);
  assert.equal(result.scalingFactor, Math.fround(1 / 3));
  assert.deepEqual(result.effectVector.slice(0, 8), Array(8).fill(0),
    'legacy effects only write indices 8 through 10');
  assert.deepEqual(result.effectVector.slice(8), [
    Math.fround(30 * Math.fround(1 / 3)),
    Math.fround(-10 * Math.fround(1 / 3)),
    Math.fround(100 * Math.fround(1 / 3)),
  ]);
  assert.deepEqual(person.effects[2], result.effectVector,
    'the applied helper rebuilds person._effect2 using the proven native mutation');

  const nonmatching = structuredClone(condition);
  nonmatching.c2[1] = 2;
  const rejected = applyNativeLegacyEffects(person, { cond: nonmatching, effect });
  assert.equal(rejected.status, 'condition-mismatch');
  assert.deepEqual(rejected.effectVector, Array(NATIVE_PERSON_EFFECT_LENGTH).fill(0),
    'the native effect2 vector is cleared before an ineligible legacy returns');
  assert.deepEqual(person.effects[2], rejected.effectVector);

  const noC1Match = calculateNativeLegacyEffects(person, {
    cond: { ...condition, c1: Array(8).fill(1) },
    effect,
  });
  assert.equal(noC1Match.scalingFactor, 1,
    'the native default factor stays one when no active lgs is selected by c1 == 2');
  assert.deepEqual(noC1Match.effectVector.slice(8), [30, -10, 100]);

  const unknownPerson = { ...person, effects: person.effects.map((row) => [...row]), nativeLinggenFlags: undefined };
  const unknownPriorEffect2 = [...unknownPerson.effects[2]];
  assert.equal(applyNativeLegacyEffects(unknownPerson, {
    cond: { ...condition, c1: Array(8).fill(1) }, effect,
  }).status, 'unknown-native-legacy-inputs', 'the weighting denominator remains unknown without lgs');
  assert.deepEqual(unknownPerson.effects[2], unknownPriorEffect2,
    'unknown native input does not mutate the known local effect vector');
  assert.equal(calculateNativeLegacyEffects(person, { cond: condition, effect: [0] }).status,
    'unknown-native-legacy-inputs', 'malformed native effect arrays remain unknown');
});

test('native addbookeff clears and rebuilds effect0 from known books', () => {
  const state = game();
  const person = state.disciples[0];
  person.sexCode = 3;
  person.nativeLinggenFlags = [true, true, false, false, false, false, false, false];
  person.linggenId = 0;
  person.nativeLevelL = 0;
  person.effects[0].fill(99);
  const condition = {
    c0: [1, 1],
    c1: [2, 1, 1, 1, 1, 1, 1, 1],
    c2: Array(8).fill(1),
    c3: Array(9).fill(1),
    c4: Array(6).fill(1),
  };
  const firstEffect = Array(NATIVE_PERSON_EFFECT_LENGTH).fill(0);
  firstEffect[0] = 20.4;
  firstEffect[8] = 30;
  firstEffect[9] = -12;
  firstEffect[10] = 15;
  const secondEffect = Array(NATIVE_PERSON_EFFECT_LENGTH).fill(0);
  secondEffect[0] = 3.5;
  secondEffect[8] = 4;
  const mismatch = structuredClone(condition);
  mismatch.c2[0] = 0;

  const result = applyNativeBookEffectRefresh(person, [
    { cond: condition, effect: firstEffect },
    { cond: { ...condition, c1: Array(8).fill(1) }, effect: secondEffect },
    { cond: mismatch },
  ]);

  assert.equal(result.status, 'applied');
  assert.deepEqual(result.range, { firstIndex: 0, count: 11 });
  assert.equal(result.bookResults[0].scalingFactor, Math.fround(1 / 2));
  assert.equal(result.bookResults[0].activeLinggenCount, 2);
  assert.equal(result.bookResults[0].matchingLinggenCount, 1);
  assert.equal(result.bookResults[1].scalingFactor, 1,
    'the native factor defaults to one when no active linggen matches c1 == 2');
  assert.equal(result.bookResults[2].status, 'condition-mismatch');
  assert.deepEqual(person.effects[0], result.effectVector,
    'the collection refresh clears old values before accumulating all eligible books');
  assert.equal(result.effectVector[0], Math.fround(Math.fround(20.4 * Math.fround(0.5)) + 3.5));
  assert.deepEqual(result.effectVector.slice(8), [19, -6, 7.5]);

  const beforeUnknown = [...person.effects[0]];

  const unknownCondition = structuredClone(condition);
  unknownCondition.c4[0] = 2;
  const unknownInputs = applyNativeBookEffectRefresh(person, [{ cond: unknownCondition, effect: firstEffect }]);
  assert.equal(unknownInputs.status, 'unknown-native-book-inputs');
  assert.deepEqual(person.effects[0], beforeUnknown, 'unknown ccond inputs do not partially clear or rebuild effect0');

  assert.equal(calculateNativeBookEffectRefresh(person, []).status, 'applied');
  assert.deepEqual(calculateNativeBookEffectRefresh(person, []).effectVector,
    Array(NATIVE_PERSON_EFFECT_LENGTH).fill(0), 'an empty known book collection clears effect0');
});

test('native addbookeff clears effect0 only when the complete empty collection is known', () => {
  const state = game();
  const person = state.disciples[0];
  person.effects[0].fill(23);

  const unknown = gameApi.refreshNativeBookEffectsForPerson(state, person);
  assert.equal(unknown.status, 'no-native-books');
  assert.deepEqual(person.effects[0], Array(NATIVE_PERSON_EFFECT_LENGTH).fill(23),
    'an absent or partial local projection must preserve effects whose source collection is unknown');

  state.nativeBookCollectionKnown = true;
  const empty = gameApi.refreshNativeBookEffectsForPerson(state, person);
  assert.equal(empty.status, 'applied');
  assert.deepEqual(person.effects[0], Array(NATIVE_PERSON_EFFECT_LENGTH).fill(0),
    'the imported complete empty dns.books collection follows addbookeff clear-first behavior');
  assert.equal(isValidGameSave(state), true);
  assert.equal(isValidGameSave({ ...state, nativeBookCollectionKnown: 'true' }), false,
    'collection completeness accepts only an explicit boolean');
});

test('native root.creatperson allocates the first free ID starting at dictionary Count', () => {
  assert.equal(allocateNativePersonId([]), 0);
  assert.equal(allocateNativePersonId([1, 2, 5]), 3,
    'the algorithm starts at Count and does not use max(existing ID) + 1');
  assert.equal(allocateNativePersonId([0, 1, 2]), 3);
  assert.equal(allocateNativePersonId([0, 2]), 3,
    'an occupied Count candidate increments until the first free key');
  assert.equal(allocateNativePersonId([1, 4]), 2,
    'a free Count candidate is selected even when a larger key exists');
  assert.equal(allocateNativePersonId([-1, 0]), 2,
    'negative existing keys count toward dictionary Count');
  assert.equal(allocateNativePersonId([0, 0]), null, 'duplicate IDs cannot represent a dictionary key set');
  assert.equal(allocateNativePersonId([1.5]), null);
  assert.equal(allocateNativePersonId([0x80000000]), null);
  assert.equal(allocateNativePersonId(null), null);
});

test('native root.creatlegacy generates known c1, c4, and effect fields in native draw order', () => {
  const values = [0.5, 0.500001, 0.2, 0.9, 0.1, 0.25];
  let calls = 0;
  const result = generateNativeLegacyRecord({
    id: 12,
    nativeLinggenFlags: [true, true, false, true, false, false, false, false],
    weaponSlotKnown: true,
    weaponType1: 2,
  }, () => {
    calls += 1;
    return values.shift();
  });

  assert.equal(result.status, 'generated-known-fields');
  assert.equal(result.record.id, 12, 'the supplied person ID remains the native legacy record key');
  assert.equal(calls, 6);
  assert.equal(result.randomDraws, 6);
  assert.deepEqual(result.record.cond, {
    c0: [1, 1],
    c1: [2, 1, 1, 2, 1, 1, 1, 1],
    c2: Array(8).fill(1),
    c3: Array(9).fill(1),
    c4: [1, 1, 1, 1, 1, 1],
  }, 'constructor defaults c0-c4 match the recovered native FieldRVA arrays');
  assert.deepEqual(result.record.cond.c1, [2, 1, 1, 2, 1, 1, 1, 1],
    'slot zero is deterministic; later active roots use the strict > 0.5 test');
  assert.equal(result.record.cond.c4[2], 1,
    'the weapon condition uses the strict < 0.2 boundary');
  assert.equal(result.selectedEffectIndex, 9,
    'a zero base at index one is rerolled before selecting a nonzero effect');
  assert.deepEqual(result.record.effect, [0, 0, 0, 0, 0, 0, 0, 0, 0, -11, 0]);
  assert.deepEqual(result.limitations, ['legacy-name', 'seeded-person-id-source', 'unity-rng-stream']);

  const laterFirstRoot = generateNativeLegacyRecord({
    id: 13,
    nativeLinggenFlags: [false, true, false, false, false, false, false, false],
    weaponSlotKnown: true,
    weaponType1: null,
  }, (() => {
    const draws = [0.49, 0, 0.5];
    return () => draws.shift();
  })());
  assert.equal(laterFirstRoot.record.cond.c1[1], 1,
    'the no-roll guarantee is specifically for array index zero, not the first active root');

  const selectedWeaponType = generateNativeLegacyRecord({
    id: 14,
    nativeLinggenFlags: Array(8).fill(false),
    weaponSlotKnown: true,
    weaponType1: 4,
  }, (() => {
    const draws = [0.1999, 0, 0.5];
    return () => draws.shift();
  })());
  assert.equal(selectedWeaponType.record.cond.c4[4], 2,
    'an equipped fifth-slot type is selected only below the 0.2 threshold');
});

test('native root.creatlegacy preserves unknown inputs and bounds degenerate zero-base retries', () => {
  let calls = 0;
  const missingWeapon = generateNativeLegacyRecord({
    id: 1,
    nativeLinggenFlags: Array(8).fill(false),
  }, () => { calls += 1; return 0.5; });
  assert.equal(missingWeapon.status, 'unknown-native-legacy-inputs');
  assert.equal(missingWeapon.reason, 'weapon-slot');
  assert.equal(calls, 0, 'unknown inputs do not consume the injected random stream');

  const allButFirstZero = [0, ...Array(10).fill(100)];
  const stuck = generateNativeLegacyRecord({
    id: 1,
    nativeLinggenFlags: Array(8).fill(false),
    weaponSlotKnown: true,
    weaponType1: null,
    effectBase: allButFirstZero,
  }, () => { calls += 1; return 1; });
  assert.equal(stuck.status, 'unknown-native-legacy-inputs');
  assert.equal(stuck.reason, 'effect-base-zero-reroll-limit');
  assert.equal(stuck.randomDraws, 88, 'the prototype bounds a native retry loop for a stuck test RNG');
});

test('native equipment condition generation follows level gates, quality buckets, and wrap rules', () => {
  const makeRng = (...values) => {
    let calls = 0;
    return {
      rng: () => {
        calls += 1;
        return values.shift() ?? 0;
      },
      get calls() { return calls; },
    };
  };

  const lowLevel = makeRng(0.01, 1);
  assert.deepEqual(generateNativeEquipmentConditionC1(3, lowLevel.rng), [2, 1, 1, 1, 1, 1, 1, 1],
    'below forge level four, quality rolls use only the ordinary first-four condition path');
  assert.equal(lowLevel.calls, 2);

  for (const [qualityRoll, index] of [[0.01, 5], [0.05, 6], [0.1, 7]]) {
    const highTierSpecial = makeRng(qualityRoll);
    const conditions = generateNativeEquipmentConditionC1(4, highTierSpecial.rng);
    assert.deepEqual(conditions, Array.from({ length: 8 }, (_, slot) => slot === index ? 2 : 1));
    assert.equal(highTierSpecial.calls, 1, 'special high-tier condition returns without drawing a regular index');
  }

  const oneOrdinary = generateNativeEquipmentConditionC1(4, makeRng(0.15, 1).rng);
  assert.deepEqual(oneOrdinary, [2, 1, 1, 1, 1, 1, 1, 1], '0.15 enters the ordinary one-condition band');
  assert.deepEqual(generateNativeEquipmentConditionC1(4, makeRng(0.3, 0.1).rng),
    [2, 1, 1, 1, 2, 1, 1, 1], 'the two-condition band wraps index four to index zero');
  assert.deepEqual(generateNativeEquipmentConditionC1(4, makeRng(0.5, 0.1).rng),
    [2, 2, 1, 1, 2, 1, 1, 1], 'the three-condition band wraps through indices four, zero, and one');
  assert.deepEqual(generateNativeEquipmentConditionC1(7, makeRng(0.6).rng), Array(8).fill(1),
    'quality rolls at or above 0.6 leave all conditions at their initialized value');

  const float32BoundaryCalls = [];
  const float32BoundaryRng = () => {
    float32BoundaryCalls.push(['value']);
    return Math.fround(0.3);
  };
  float32BoundaryRng.rangeFloat = (minInclusive, maxInclusive) => {
    float32BoundaryCalls.push(['rangeFloat', minInclusive, maxInclusive]);
    return Math.fround(4.99);
  };
  assert.deepEqual(generateNativeEquipmentConditionC1(3, float32BoundaryRng),
    [2, 1, 1, 1, 2, 1, 1, 1], 'float32 0.3 equals the native threshold and enters the two-slot path');
  assert.deepEqual(float32BoundaryCalls, [
    ['value'], ['rangeFloat', 0, Math.fround(4.99)],
  ], 'ordinary condition generation uses one quality draw followed by exactly one native Float Range');

  for (const invalidSample of ['0.01', null, true, -0.01, 1.00000001, Number.NaN]) {
    assert.throws(
      () => generateNativeEquipmentConditionC1(4, () => invalidSample),
      /Native Unity RNG input invalid/,
      `invalid raw quality sample ${String(invalidSample)} must not be coerced into equipment quality`,
    );
  }

  let invalidRangeCalls = 0;
  const invalidConditionRange = () => 0.3;
  invalidConditionRange.rangeFloat = () => {
    invalidRangeCalls += 1;
    return '4.99';
  };
  assert.throws(
    () => generateNativeEquipmentConditionC1(4, invalidConditionRange),
    /Native Unity RNG input invalid/,
    'a malformed native Float Range result must not select a fabricated condition slot',
  );
  assert.equal(invalidRangeCalls, 1, 'condition generation stops at the invalid range result');
});

test('equipment crafting rejects malformed condition RNG without charging or creating partial gear', () => {
  const state = game();
  state.resources.stones = 100_000;
  state.resources.nativeItems = Object.fromEntries(Array.from({ length: 20 }, (_, id) => [id, 100_000]));
  const beforeResources = structuredClone(state.resources);
  const beforeEquipment = structuredClone(state.equipment);
  const beforeEvents = structuredClone(state.events);
  let valueCalls = 0;
  const rng = () => {
    valueCalls += 1;
    return null;
  };
  rng.rangeFloat = (minInclusive) => minInclusive;

  const result = createEquipment(state, 0, 0, rng);

  assert.equal(result.ok, false);
  assert.equal(result.status, 'unknown-rng');
  assert.equal(result.randomStage, 'condition');
  assert.equal(result.randomReason, 'random-value-out-of-range');
  assert.equal(valueCalls, 1, 'crafting stops on the invalid condition quality draw');
  assert.deepEqual(state.resources, beforeResources, 'invalid RNG does not consume recipe materials');
  assert.deepEqual(state.equipment, beforeEquipment, 'invalid RNG does not append partial equipment');
  assert.deepEqual(state.events, beforeEvents, 'failed crafting does not write a success event');
});

test('native person creation generates lgs composition from the selected linggen index', () => {
  assert.deepEqual(generateNativeLinggenFlags(0, () => 0), [false, false, false, false, false, false, false, true]);
  assert.deepEqual(generateNativeLinggenFlags(2, () => 0.999), [false, false, false, false, false, true, false, false]);
  assert.deepEqual(generateNativeLinggenFlags(1, () => 0), [false, false, false, false, true, false, false, false]);
  assert.deepEqual(generateNativeLinggenFlags(3, () => 0.99), [true, false, false, false, false, false, false, false]);
  assert.deepEqual(generateNativeLinggenFlags(4, () => 0.99), [true, true, false, false, false, false, false, false]);
  assert.deepEqual(generateNativeLinggenFlags(5, () => 0.99), [true, true, true, false, false, false, false, false]);
  assert.deepEqual(generateNativeLinggenFlags(6, () => 0.99), [true, true, true, true, false, false, false, false]);
  assert.deepEqual(generateNativeLinggenFlags(7, () => 0.99), [true, true, true, true, true, false, false, false]);
  assert.equal(generateNativeLinggenFlags(-1, () => 0), null);
  assert.equal(generateNativeLinggenFlags(8, () => 0), null);
  for (const invalidSample of ['0.5', null, true, -0.01, 1.00000001]) {
    assert.equal(generateNativeLinggenFlags(0, () => invalidSample), null,
      `raw lgs Range sample ${String(invalidSample)} is rejected before coercion or float32 rounding`);
  }
  const invalidRangeProvider = () => 0;
  invalidRangeProvider.rangeFloat = () => '5';
  assert.equal(generateNativeLinggenFlags(0, invalidRangeProvider), null,
    'the native float Range provider must return a numeric result within its requested bounds');
});

test('native person name generation preserves the original pools, selector, and draw order', () => {
  const ranges = [];
  const type3 = generateNativePersonName(3, (min, max) => {
    ranges.push([min, max]);
    return min;
  });
  assert.deepEqual(type3, { namel: '趙', namef: '澹月' });
  assert.deepEqual(ranges, [[0, 503], [0, 569]], 'surname is drawn before the type-3 given name');

  ranges.length = 0;
  const otherType = generateNativePersonName(2, (min, max) => {
    ranges.push([min, max]);
    return min;
  });
  assert.deepEqual(otherType, { namel: '趙', namef: '春' });
  assert.deepEqual(ranges, [[0, 503], [0, 419]], 'all non-3 types use allnamef1');

  const lastEntries = generateNativePersonName(3, (_min, max) => max - 1);
  assert.deepEqual(lastEntries, { namel: '福', namef: '楚客' }, 'native duplicates and list ordering are retained');
  assert.equal(NATIVE_PERSON_NAME_LISTS.allnamel.length, 503);
  assert.equal(NATIVE_PERSON_NAME_LISTS.allnamef.length, 569);
  assert.equal(NATIVE_PERSON_NAME_LISTS.allnamef1.length, 419);
  assert.throws(() => generateNativePersonName(3, () => 503), RangeError);
  assert.throws(() => generateNativePersonName(3.5, () => 0), TypeError);
});

test('native person appearance reproduces face tables, 22-slot layout, and ordered random draws', () => {
  assert.deepEqual(NATIVE_PERSON_FACE_TABLES, {
    c_bodyn: [9, 3], c_bhairn: [20, 18], c_fhairn: [21, 24], c_brown: [9, 7],
    c_clothn: [3, 9], c_eyen: [20, 12], c_moun: [20, 14],
  });

  const ranges = [];
  let drawIndex = 0;
  const vector = generateNativePersonAppearance(3, 77, (min, max) => {
    ranges.push([min, max]);
    return min + drawIndex++;
  });
  assert.deepEqual(ranges, [
    [0, 10], [0, 21], [0, 22], [0, 4], [0, 10], [0, 21], [0, 21],
    [63, 110], [34, 130], [20, 160], [20, 120], [0, 360], [20, 160],
    [20, 120], [0, 360], [20, 160], [20, 120], [0, 360],
  ], 'seven table-backed draws precede the eleven fixed-range draws');
  assert.deepEqual(vector, [
    77, 3, 0, 0, 4, 5, 6, 1, 2, 3, 0, 42, 70, 17, 36, 35, 11, 30, 29, 14, 33, 32,
  ]);
  assert.equal(vector.length, 22);

  const type4Ranges = [];
  generateNativePersonAppearance(4, 78, (min, max) => {
    type4Ranges.push([min, max]);
    return min;
  });
  assert.deepEqual(type4Ranges.slice(0, 7), [[0, 4], [0, 19], [0, 25], [0, 10], [0, 8], [0, 13], [0, 15]],
    'type 4 uses the second native initializer value in each table');

  assert.throws(() => generateNativePersonAppearance(2, 1, () => 0), RangeError);
  assert.throws(() => generateNativePersonAppearance(3, 1, () => 10), RangeError,
    'injected integer draws must respect Unity Range upper-exclusive bounds');
  assert.throws(() => generateNativePersonAppearance(3.5, 1, () => 0), TypeError);
});

test('native beanface copies the sex-matched base, overlays parent slots, and draws slot 3 before hair', () => {
  const face1 = Array.from({ length: 22 }, (_, index) => 100 + index);
  const face2 = Array.from({ length: 22 }, (_, index) => 200 + index);
  face1[0] = 11;
  face1[1] = 3;
  face2[0] = 12;
  face2[1] = 4;
  const draws = [];
  const result = generateNativeBeanFace(
    3,
    face1,
    face2,
    () => { draws.push('parent-slot'); return 0.25; },
    (min, max) => { draws.push([min, max]); return max - 1; },
  );

  assert.deepEqual(draws[0], 'parent-slot');
  assert.deepEqual(draws.slice(1).map(([min, max]) => [min, Math.fround(max)]), [
    [0, Math.fround(20 + Math.fround(-0.01))],
    [0, Math.fround(21 + Math.fround(-0.01))],
  ]);
  assert.equal(result[1], 3, 'face1 supplies the base because its type matches the child');
  assert.deepEqual(result.slice(0, 10), [11, 3, 102, 103, 104, 105, 106, 18, 19, 109]);
  assert.deepEqual(result.slice(10), face2.slice(10), 'slots 10 through 21 come from face2');
  assert.equal(generateNativeBeanFace(3, face1, face2.slice(0, 21), () => 0, () => 0), null,
    'incomplete parent vectors remain unresolved');
});

test('native beanface rejects invalid raw random samples and float-range results without later draws', () => {
  const face1 = Array.from({ length: 22 }, (_, index) => 100 + index);
  const face2 = Array.from({ length: 22 }, (_, index) => 200 + index);
  face1[1] = 3;
  face2[1] = 4;

  for (const invalidSample of ['0.25', null, true, Number.NaN, Number.POSITIVE_INFINITY, -0.01, 1.0000001]) {
    let selectorDraws = 0;
    const result = generateNativeBeanFace(
      3,
      face1,
      face2,
      () => { selectorDraws += 1; return invalidSample; },
      () => { throw new Error('hair draw must not run after an invalid parent selector'); },
    );
    assert.equal(result, null, `invalid raw parent selector ${String(invalidSample)} remains unresolved`);
    assert.equal(selectorDraws, 1, 'the invalid selector is consumed exactly once');
  }

  for (const invalidSample of ['5', null, true, Number.NaN, Number.POSITIVE_INFINITY, -0.01, 20]) {
    let hairDraws = 0;
    const result = generateNativeBeanFace(
      3,
      face1,
      face2,
      () => 0.25,
      () => { hairDraws += 1; return invalidSample; },
    );
    assert.equal(result, null, `invalid hair range result ${String(invalidSample)} remains unresolved`);
    assert.equal(hairDraws, 1, 'the second hair selector is not drawn after an invalid first result');
  }

  let rangeCalls = 0;
  const maxHairSelector = generateNativeBeanFace(
    3,
    face1,
    face2,
    () => 0.5,
    (_min, max) => { rangeCalls += 1; return max; },
  );
  assert.equal(rangeCalls, 2, 'both inclusive maximum endpoints are valid');
  assert.equal(maxHairSelector[7], Math.trunc(Math.fround(20 + Math.fround(-0.01))));
  assert.equal(maxHairSelector[8], Math.trunc(Math.fround(21 + Math.fround(-0.01))));
  assert.equal(maxHairSelector[3], face2[3], 'the Unity float32 0.5 boundary selects the second parent');

  assert.equal(generateNativeBeanFace(3, face1, face2, () => { throw new Error('rng unavailable'); }, () => 0), null,
    'a throwing parent selector remains unresolved');
  assert.equal(generateNativeBeanFace(3, face1, face2, () => 0.25, () => { throw new Error('range unavailable'); }), null,
    'a throwing hair range provider remains unresolved');
});

test('native adday queues a missing disciple face using beanface when both parent faces exist', () => {
  const state = gameApi.createGame('缺臉初始化測試', {
    initialTraits: [],
    founderSexCode: 3,
    founderAppearance: generateNativePersonAppearance(3, 0, (min) => min),
  });
  const template = state.disciples[0];
  const makeParent = (id, sexCode) => ({
    ...structuredClone(template),
    id,
    name: `人物${id}`,
    sexCode,
    nativeAppearance: generateNativePersonAppearance(sexCode, id, (min) => min),
    fatherId: -1,
    motherId: -1,
  });
  const father = makeParent(1, 3);
  const mother = makeParent(2, 4);
  mother.guest = true;
  const child = {
    ...structuredClone(template),
    id: 3,
    name: '缺臉後代',
    sexCode: 3,
    fatherId: father.id,
    motherId: mother.id,
  };
  delete child.nativeAppearance;
  delete child.nativeFaceSaveQueued;
  state.disciples = [father, mother, child];
  state.sectMasterId = father.id;
  state.nativeSaveMaps = { ints: {} };

  const advance = gameApi.advanceSeason(state, () => 0.99);
  const initialization = advance.nativeAddayPersonFaceInitializations.find(({ personId }) => personId === child.id);

  assert.deepEqual(initialization, {
    personId: child.id,
    status: 'queued',
    route: 'beanface-both-parent-faces-present',
    sourceCallsite: 'person.adday:0x00B0D350',
    parentIds: [father.id, mother.id],
  });
  assert.equal(child.nativeFaceSaveQueued, true);
  assert.equal(child.nativeAppearance[0], child.id);
  assert.equal(child.nativeAppearance[1], child.sexCode);
  assert.deepEqual(child.nativeAppearance.slice(10), mother.nativeAppearance.slice(10));
  assert.equal(child.nativeAppearance[3], mother.nativeAppearance[3], '0.99 selects face2 slot 3');
});

test('native adday does not queue a beanface when its raw hair range sample is invalid', () => {
  const state = gameApi.createGame('無效 beanface range 測試', {
    initialTraits: [],
    founderSexCode: 3,
    founderAppearance: generateNativePersonAppearance(3, 0, (min) => min),
  });
  const template = state.disciples[0];
  const makeParent = (id, sexCode) => ({
    ...structuredClone(template),
    id,
    name: `人物${id}`,
    sexCode,
    nativeAppearance: generateNativePersonAppearance(sexCode, id, (min) => min),
    fatherId: -1,
    motherId: -1,
  });
  const father = makeParent(1, 3);
  const mother = makeParent(2, 4);
  const child = {
    ...structuredClone(template),
    id: 3,
    name: '無效髮型抽樣後代',
    sexCode: 3,
    fatherId: father.id,
    motherId: mother.id,
  };
  delete child.nativeAppearance;
  delete child.nativeFaceSaveQueued;
  state.disciples = [father, mother, child];
  state.sectMasterId = father.id;
  state.nativeSaveMaps = { ints: {} };

  const expectedBackHairMaximum = Math.fround(20 + Math.fround(-0.01));
  const rangeCalls = [];
  const rng = () => 0.99;
  rng.rangeFloat = (min, max) => {
    rangeCalls.push([min, max]);
    if (max === expectedBackHairMaximum) return '5';
    return max - 1;
  };

  const advance = gameApi.advanceSeason(state, rng);
  const initialization = advance.nativeAddayPersonFaceInitializations.find(({ personId }) => personId === child.id);

  assert.equal(initialization?.status, 'unresolved-beanface-inputs');
  assert.equal(child.nativeFaceSaveQueued, undefined, 'invalid float-range output is not projected into the face save queue');
  assert.equal(child.nativeAppearance, undefined, 'invalid float-range output does not replace the child appearance');
  assert.equal(rangeCalls.filter(([, max]) => max === expectedBackHairMaximum).length, 1,
    'the second hair selector is not requested after the first hair range is invalid');
});

test('native adday uses raw randomface and queues it when a parent face is absent', () => {
  const state = gameApi.createGame('缺臉隨機補面測試', { initialTraits: [], founderSexCode: 3 });
  const founder = state.disciples[0];
  founder.fatherId = 404;
  founder.motherId = 405;
  state.nativeSaveMaps = { ints: {} };

  const advance = gameApi.advanceSeason(state, () => 0.99);
  const initialization = advance.nativeAddayPersonFaceInitializations.find(({ personId }) => personId === founder.id);

  assert.equal(initialization?.status, 'queued');
  assert.equal(initialization?.route, 'randomface-parent-face-missing');
  assert.equal(founder.nativeFaceSaveQueued, true);
  assert.equal(founder.nativeAppearance.length, 22);
  assert.equal(founder.nativeAppearance[0], founder.id);
  assert.equal(founder.nativeAppearance[1], founder.sexCode);
  assert.equal(founder.nativeAppearance[2], 9, 'adday stores the raw randomface result without root.beauty');
});

test('native face save queue keeps ordered snapshots for repeated person IDs', () => {
  const state = gameApi.createGame('外觀存檔佇列測試');
  const person = state.disciples[0];
  person.sexCode = 3;
  person.nativeAppearance = generateNativePersonAppearance(3, person.id, (min) => min);

  assert.equal(gameApi.enqueueNativePersonFaceSave(state, person), true);
  const firstSnapshot = [...person.nativeAppearance];
  person.nativeAppearance[11] += 1;
  assert.equal(gameApi.enqueueNativePersonFaceSave(state, person), true);

  assert.deepEqual(state.nativeFaceSaveQueue, [
    { personId: person.id, vector: firstSnapshot },
    { personId: person.id, vector: person.nativeAppearance },
  ]);
  assert.equal(gameApi.isValidGameSave(state), true);

  const mismatchedQueue = structuredClone(state);
  mismatchedQueue.nativeFaceSaveQueue[0].personId += 1;
  assert.equal(gameApi.isValidGameSave(mismatchedQueue), false,
    'queue snapshots must retain their embedded native person ID');
});

test('native equipment soul face uses its six recovered table draws and fixed 22-slot payload', () => {
  const ranges = [];
  let drawIndex = 0;
  const vector = generateNativeEquipmentSoulFace(3, 77, (min, max) => {
    ranges.push([min, max]);
    return min + drawIndex++;
  });
  assert.deepEqual(ranges, [[0, 10], [0, 21], [0, 22], [0, 10], [0, 21], [0, 21]],
    'soul-face draws body, back hair, front hair, brow, eye, and mouth in native order');
  assert.deepEqual(vector, [
    77, 3, 0, 1, 3, 4, 5, 1, 2, -1, 0x52800028, 0x3937a6c8, 140,
    0, 0, 0, 0, 0, 190, 0, 0, 0,
  ]);
  assert.equal(vector.length, 22);

  const type4Ranges = [];
  generateNativeEquipmentSoulFace(4, 78, (min, max) => {
    type4Ranges.push([min, max]);
    return min;
  });
  assert.deepEqual(type4Ranges, [[0, 4], [0, 19], [0, 25], [0, 8], [0, 13], [0, 15]]);
  assert.throws(() => generateNativeEquipmentSoulFace(2, 1, () => 0), RangeError);
  assert.throws(() => generateNativeEquipmentSoulFace(3, 1, () => 10), RangeError);
});

test('native person trait tags use FieldRVA chances, duplicate guards, early stop, and fallback removals', () => {
  assert.deepEqual(NATIVE_PERSON_TAG_IDS, [...Array.from({ length: 14 }, (_, index) => index), 19]);
  assert.equal(NATIVE_PERSON_TAG_CHANCES.length, 15);
  assert.equal(NATIVE_PERSON_TAG_CHANCES[4], Math.fround(0.001));
  assert.equal(NATIVE_PERSON_TAG_CHANCES[5], Math.fround(0.005));

  let draws = 0;
  const oneFallback = generateNativePersonTags([], () => {
    draws += 1;
    return draws === 1 ? 0.05 : 1;
  });
  assert.deepEqual(oneFallback, [0], 'tag 0 removes tag 9 only when that counterpart is already present');
  assert.equal(draws, 15, 'the candidate loop consumes one draw per visited table row');

  draws = 0;
  const earlyStop = generateNativePersonTags([], () => {
    draws += 1;
    if (draws > 3) throw new Error('native tag loop should have stopped');
    return 0.05;
  });
  assert.deepEqual(earlyStop, [0, 1, 2]);
  assert.equal(draws, 3, 'Count > 2 breaks after the current candidate');

  draws = 0;
  const fallbackRemovesCandidate = generateNativePersonTags([], () => {
    const index = draws++;
    return index === 0 || index === 9 ? 0.05 : 1;
  });
  assert.deepEqual(fallbackRemovesCandidate, [0], 'tag 0 removes the tag 9 selected by the random-candidate loop');
  assert.equal(draws, 15);

  draws = 0;
  assert.deepEqual(generateNativePersonTags([0, 9, 9, 10, 19, 19], () => {
    draws += 1;
    return 1;
  }), [0, 9, 10, 19], 'List<T>.Remove deletes one matching 9 and 19 when their paired tags are present');
  assert.equal(draws, 1, 'an already-overfull initial list still consumes one loop draw before stopping');

  draws = 0;
  assert.deepEqual(generateNativePersonTags([0, 1, 2], () => {
    draws += 1;
    return 1;
  }), [0, 1, 2], 'the native loop draws once before checking an already-overfull initial list');
  assert.equal(draws, 1);
  assert.throws(() => generateNativePersonTags([], () => 1.01), RangeError);
  for (const invalidSample of ['0.5', null, true, -0.01, 1.00000001]) {
    assert.throws(() => generateNativePersonTags([], () => invalidSample), RangeError,
      `raw person-tag sample ${String(invalidSample)} is rejected before float32 conversion`);
  }
  assert.throws(() => generateNativePersonTags([1.5], () => 0), TypeError);
});

test('native scalar linggen selection follows weighted cumulative thresholds', () => {
  const levelOrder = [3, 4, 2, 5, 1, 6, 0, 7];
  for (const [boundaryPercent, bucketIndex] of [
    [39, 1], [59, 2], [79, 3], [86, 4], [93, 5], [96, 6], [99, 7],
  ]) {
    assert.equal(generateNativeLinggenId(3, () => (boundaryPercent - 0.01) / 100), levelOrder[bucketIndex - 1],
      `float32 roll just below ${boundaryPercent}% remains in the prior bucket`);
    assert.equal(generateNativeLinggenId(3, () => (boundaryPercent + 0.01) / 100), levelOrder[bucketIndex],
      `float32 roll just above ${boundaryPercent}% selects level-order candidate ${levelOrder[bucketIndex]}`);
  }
  for (const level of Array.from({ length: 8 }, (_, index) => index)) {
    assert.equal(generateNativeLinggenId(level, () => 0), level,
      'the first levelp entry remains the input level');
    const expectedNext = level < 7 ? level + 1 : level - 1;
    assert.equal(generateNativeLinggenId(level, () => 0.4), expectedNext,
      'the second levelp entry prefers the next higher level, then lower at the upper edge');
  }
  assert.equal(generateNativeLinggenId(3, () => 1), 6,
    'an inclusive 100% Random.value misses every strict cumulative comparison and keeps creatperson’s initialized scalar 6');
  for (const invalidSample of ['0.5', null, true, -0.01, 1.00000001]) {
    assert.equal(generateNativeLinggenId(3, () => invalidSample), null,
      `raw scalar-linggen sample ${String(invalidSample)} is rejected before float32 conversion`);
  }
  assert.equal(generateNativeLinggenId(-1, () => 0), null);
  assert.equal(generateNativeLinggenId(8, () => 0), null);
});

test('repair costs are tiered native recipes and repair applies native damage flags atomically', () => {
  const rows = nativeDataEvidence.nested_tables.repaircost.rows.map((row) => row.values);
  assert.deepEqual(NATIVE_GAME_TABLES.repaircost, rows);
  assert.deepEqual(getRepairRecipe(0).costs.map(({ resourceId, amount }) => [resourceId, amount]), [[0, 360]]);
  assert.deepEqual(getRepairRecipe(1).costs.map(({ resourceId, amount }) => [resourceId, amount]), [[1, 36]]);
  assert.equal(getRepairRecipe(8), null);

  const state = game();
  const item = state.equipment[0];
  item.mar = true;
  state.resources.stones = 359;
  const before = structuredClone(state.resources);
  assert.equal(canRepairEquipment(state, item.id).ok, false);
  const blocked = repairEquipment(state, item.id);
  assert.equal(blocked.ok, false);
  assert.deepEqual(state.resources, before, 'insufficient repair materials must not be partially consumed');
  assert.equal(item.mar, true);

  state.resources.stones = 360;
  const repaired = repairEquipment(state, item.id);
  assert.equal(repaired.ok, true);
  assert.equal(state.resources.stones, 0);
  assert.equal(item.mar, false);
  assert.equal(item.soulb, true, 'native repair marks the soulb field true');
});

test('successful breakthrough clears native progress and success-only pill state, then advances the layer', () => {
  const state = game();
  const person = state.disciples[0];
  person.exp = state.config.expThresholds[person.realm] + 4;
  person.feel = 6;
  person.dan = 2;
  const beforeAttack = person.attack;
  const result = attemptBreakthrough(state, person.id, 0);

  assert.equal(result.success, true);
  assert.equal(person.exp, 0);
  assert.equal(person.feel, 0);
  assert.equal(person.layer, 3);
  assert.equal(person.attack, beforeAttack + 5);
  assert.equal(person.dan, 0);
});

test('the top realm keeps its final layer and awards merit instead of indexing past the table', () => {
  const state = game();
  const person = state.disciples[0];
  person.realm = 9;
  person.layer = 3;
  person.exp = state.config.expThresholds[9];
  state.config.breakthroughRates[9][3] = 100;
  const result = attemptBreakthrough(state, person.id, 0);

  assert.equal(result.success, true);
  assert.equal(person.realm, 9);
  assert.equal(person.layer, 3);
  assert.equal(state.resources.merit, 3);
});

test('the final stage of a four-stage realm advances to the next native realm', () => {
  const state = game();
  const person = state.disciples[0];
  person.realm = 2;
  person.layer = 3;
  person.exp = state.config.expThresholds[2] + 2;
  state.config.breakthroughRates[2][3] = 100;
  const result = attemptBreakthrough(state, person.id, 0);

  assert.equal(result.success, true);
  assert.equal(person.realm, 3);
  assert.equal(person.layer, 0);
  assert.equal(person.exp, 0);
});

test('failed breakthrough clears native progress but preserves the pill bonus', () => {
  const state = game();
  const person = state.disciples[0];
  person.dan = 2;
  state.config.breakthroughRates[0][person.layer] = 0;
  person.exp = state.config.expThresholds[0];
  const result = attemptBreakthrough(state, person.id, 22);

  assert.equal(result.success, false);
  assert.equal(person.exp, 0);
  assert.equal(person.feel, 0);
  assert.equal(person.hp, person.maxHp);
  assert.equal(person.dan, 2);
});

test('native job title codes appoint work managers, gate output, and change when reassigned', () => {
  const state = game();
  const herbsBefore = state.resources.herbs;
  const oreBefore = state.resources.ore;

  const stopped = advanceSeason(state, () => 0.99);
  assert.equal(stopped.production.herbs, 0);
  assert.equal(stopped.production.ore, 0);
  assert.equal(state.resources.herbs, herbsBefore);
  assert.equal(state.resources.ore, oreBefore);
  assert.equal(assignWorkManager(state, 'herbs', 2), true);
  assert.equal(assignWorkManager(state, 'mining', 4), true);
  assert.equal(getWorkManager(state, 'herbs')?.name, '沈令儀');
  assert.equal(state.disciples[1].nativeJob, 30);
  assert.equal(getNativeJobRole(state.disciples[1].nativeJob).title, '神藥峰藥田總管');
  assert.equal(state.disciples[3].nativeJob, 40);
  assert.equal(assignWorkManager(state, 'guard', 1), false, 'unverified guard roles must not be invented');

  const resumed = advanceSeason(state, () => 0.99);
  assert.equal(resumed.production.herbs, 4);
  assert.equal(resumed.production.ore, 3);
  assert.equal(state.resources.herbs, herbsBefore + 4);
  assert.equal(state.resources.ore, oreBefore + 3);

  assignJob(state, 1, 'herbs');
  assert.equal(assignWorkManager(state, 'herbs', 1), true);
  assert.equal(assignWorkManager(state, 'herbs', 2), true);
  assert.equal(state.disciples[0].nativeJob, 303, 'each demoted manager appends at the current lv index without reusing prior holes');
  assert.equal(getNativeWorkRosterSlotCount(state, 'herbs', 0), 4);
  assert.equal(state.disciples[1].nativeJob, 30);
  assert.equal(getWorkManager(state, 'herbs')?.id, 2);
  assignJob(state, 2, 'cultivate');
  assert.equal(getWorkManager(state, 'herbs'), null);
  assert.equal(assignWorkManager(state, 'herbs', 2), false);
  assert.equal(state.disciples[1].nativeJob, 0);
  assert.equal(Object.hasOwn(state, 'workManagers'), false, 'native person job code is the assignment source of truth');
});

test('cw2speed applies imported w2 float ledgers before later work and defaults missing count to zero', () => {
  const state = game();
  state.disciples = [];
  state.workforceCounts = { herbs: 0, mining: 0, alchemy: 0, forge: 0 };
  state.nativeSaveMaps = { ints: { w2: 5 } };
  state.nativeFloats = {
    money: 40, moneyspeed: 7,
    people: 100, peoplespeed: 12,
  };
  state.resources.stones = 40;
  state.resources.protectedPeople = 100;

  const delta = getNativeW2LedgerDeltas(state);
  const gain = Math.fround(Math.fround(NATIVE_WORK_RATES.work2_money) * Math.fround(5));
  assert.deepEqual(delta, { count: 5, moneyGain: gain, peopleGain: gain });

  const result = advanceSeason(state, () => 0.99);
  assert.deepEqual(result.nativeWorkLedger.w2, {
    applied: true,
    basis: 'imported-float-map',
    deltas: delta,
    cwtime: { applied: true, workType: 2, slots: [], completedSlots: 0, rewardUnknowns: [] },
  });
  assert.equal(state.nativeFloats.money, 40 + gain);
  assert.equal(state.nativeFloats.moneyspeed, 7 + gain);
  assert.equal(state.nativeFloats.people, 100 + gain);
  assert.equal(state.nativeFloats.peoplespeed, 12 + gain);
  assert.equal(state.resources.stones, state.nativeFloats.money);
  assert.equal(state.resources.protectedPeople, state.nativeFloats.people);

  const zeroCount = game();
  zeroCount.disciples = [];
  zeroCount.workforceCounts = { herbs: 0, mining: 0, alchemy: 0, forge: 0 };
  zeroCount.nativeSaveMaps = { ints: { w2: 0 } };
  zeroCount.nativeFloats = { money: 25, moneyspeed: 4, people: 9, peoplespeed: 2 };
  zeroCount.resources.stones = 25;
  zeroCount.resources.protectedPeople = 9;
  advanceSeason(zeroCount, () => 0.99);
  assert.equal(zeroCount.nativeFloats.money, 25,
    'the native money branch does not credit money when w2 is below one');
  assert.equal(zeroCount.nativeFloats.moneyspeed, 4);
  assert.equal(zeroCount.nativeFloats.people, 9,
    'the people branch performs a zero delta while still writing the native key');
  assert.equal(zeroCount.nativeFloats.peoplespeed, 2);

  const missingCount = game();
  missingCount.disciples = [];
  missingCount.workforceCounts = { herbs: 0, mining: 0, alchemy: 0, forge: 0 };
  missingCount.nativeSaveMaps = { ints: { people: 37 } };
  missingCount.nativeFloats = {};
  missingCount.resources.protectedPeople = 37;
  const missingDelta = getNativeW2LedgerDeltas(missingCount);
  assert.deepEqual(missingDelta, { count: 0, moneyGain: 0, peopleGain: 0 });
  advanceSeason(missingCount, () => 0.99);
  assert.equal(Object.hasOwn(missingCount.nativeFloats, 'moneyspeed'), false,
    'the native money branch does not initialize its speed key when w2 defaults to zero');
  assert.equal(missingCount.nativeFloats.peoplespeed, 0,
    'the native people branch reads and writes its speed key even when w2 defaults to zero');
  assert.equal(missingCount.nativeFloats.people, 0);
  assert.equal(missingCount.resources.protectedPeople, 0,
    'cw2speed replaces an unrelated integer fallback with the native float ledger projection');
  assert.equal(missingCount.resources.nativeItems[1], 0,
    'cw2speed materializes the same balance in the native reward-resource projection');
});

test('w3/w4 add float32 work products once per xun to known native ledgers', () => {
  const state = game();
  state.workforceCounts.herbs = 3;
  state.workforceCounts.mining = 2;
  state.nativeFloats = { grass0: 1.25, grass0speed: 0.125, rock0: 2.5, rock0speed: 0.25 };
  state.resources.herbs = 1.25;
  state.resources.ore = 2.5;

  const expectedHerbs = Math.fround(Math.fround(NATIVE_WORK_RATES.work3_grass) * Math.fround(3));
  const expectedOre = Math.fround(Math.fround(NATIVE_WORK_RATES.work4_rock) * Math.fround(2));
  assert.deepEqual(getNativeWorkLedgerDeltas(state), { herbs: expectedHerbs, ore: expectedOre });

  const result = advanceSeason(state, () => 0.99);
  assert.equal(result.nativeWorkLedger.applied, true);
  assert.equal(result.nativeWorkLedger.basis, 'imported-float-map');
  assert.equal(result.nativeWorkLedger.updateCount, 1);
  assert.deepEqual(result.production, { herbs: expectedHerbs, ore: expectedOre, guard: 0 });
  assert.equal(state.nativeFloats.grass0, 1.25 + expectedHerbs);
  assert.equal(state.nativeFloats.grass0speed, 0.125 + expectedHerbs);
  assert.equal(state.nativeFloats.rock0, 2.5 + expectedOre);
  assert.equal(state.nativeFloats.rock0speed, 0.25 + expectedOre);
  assert.equal(state.resources.herbs, state.nativeFloats.grass0);
  assert.equal(state.resources.ore, state.nativeFloats.rock0);

  const missingLedgerKeys = game();
  missingLedgerKeys.workforceCounts.herbs = 1;
  missingLedgerKeys.nativeFloats = {};
  const missingResult = advanceSeason(missingLedgerKeys, () => 0.99);
  assert.equal(missingResult.production.herbs, Math.fround(0.02));
  assert.equal(missingLedgerKeys.nativeFloats.grass0, Math.fround(0.02),
    'a missing mydicfloat key reads as zero instead of importing the prototype balance');
  assert.equal(missingLedgerKeys.resources.herbs, Math.fround(0.02));
});

test('advanceSeason hydrates retained native float maps before W2-W4 settlement', () => {
  const state = game();
  state.disciples = [];
  state.workforceCounts = { herbs: 2, mining: 1, alchemy: 0, forge: 0 };
  state.nativeFloats = null;
  state.nativeSaveMaps = {
    ints: {
      w2: 3, w3: 2, w4: 1, w5: 0, w6: 0,
      work31lv: 1, work3tar0: 0,
    },
    floats: {
      money: 10, moneyspeed: 1, people: 20, peoplespeed: 2,
      grass0: 5, grass0speed: 3, rock0: 7, rock0speed: 4,
      work3tar0speed: 0.5, work3tar0time0: 0,
    },
    flags: { work3build: true, work3tar0speed: true },
  };
  state.resources.stones = 10;
  state.resources.protectedPeople = 20;
  state.resources.herbs = 5;
  state.resources.ore = 7;
  const w2Gain = Math.fround(Math.fround(NATIVE_WORK_RATES.work2_money) * Math.fround(3));
  const peopleGain = Math.fround(Math.fround(NATIVE_WORK_RATES.work2_people) * Math.fround(3));
  const herbsGain = Math.fround(Math.fround(NATIVE_WORK_RATES.work3_grass) * Math.fround(2));
  const oreGain = Math.fround(Math.fround(NATIVE_WORK_RATES.work4_rock) * Math.fround(1));
  const work3Time = NATIVE_GAME_TABLES.worktime[3][0];
  const work3TargetOutput = Math.fround(Math.fround(work3Time) * Math.fround(0.5));

  const result = advanceSeason(state, () => 0.99);

  assert.equal(result.nativeWorkLedger.w2.applied, true);
  assert.equal(result.nativeWorkLedger.applied, true);
  assert.equal(result.nativeWorkLedger.basis, 'imported-float-map');
  assert.equal(result.nativeWorkLedger.cwtime.herbs.applied, true);
  assert.equal(result.nativeWorkLedger.cwtime.herbs.completedSlots, 1);
  assert.equal(result.nativeWorkLedger.cwtime.herbs.slots[0].targetOutput, work3TargetOutput);
  assert.deepEqual(result.production, { herbs: herbsGain, ore: oreGain, guard: 0 });
  for (const floats of [state.nativeFloats, state.nativeSaveMaps.floats]) {
    assert.equal(floats.money, 10 + w2Gain);
    assert.equal(floats.moneyspeed, 1 + w2Gain);
    assert.equal(floats.people, 20 + peopleGain);
    assert.equal(floats.peoplespeed, 2 + peopleGain);
    assert.equal(floats.grass0, 5 + herbsGain + work3TargetOutput);
    assert.equal(floats.grass0speed, 3 + herbsGain + work3TargetOutput);
    assert.equal(floats.work3tar0time0, 0,
      'completed native fieldwork resets its retained progress key');
    assert.equal(floats.rock0, 7 + oreGain);
    assert.equal(floats.rock0speed, 4 + oreGain);
  }
  assert.equal(state.resources.stones, state.nativeFloats.money);
  assert.equal(state.resources.protectedPeople, state.nativeFloats.people);
  assert.equal(state.resources.herbs, state.nativeFloats.grass0);
  assert.equal(state.resources.ore, state.nativeFloats.rock0);
});

test('w5/w6 settle fixed float ledgers once per xun by native affordable count', () => {
  const state = game();
  for (const person of state.disciples) person.nativeJob = 1;
  state.workforceCounts.alchemy = 5;
  state.workforceCounts.forge = 3;
  state.nativeFloats = {
    grass0: 0.18, grass0speed: 0.5, dan0: 1.5,
    rock0: 0.09, rock0speed: 1, money: 100, moneyspeed: 25,
  };
  state.resources.herbs = state.nativeFloats.grass0;
  state.resources.ore = state.nativeFloats.rock0;
  state.resources.stones = state.nativeFloats.money;
  state.resources.pillItems[0] = state.nativeFloats.dan0;
  state.resources.pills = Object.values(state.resources.pillItems).reduce((sum, amount) => sum + amount, 0);

  const delta = getNativeWorkshopLedgerDeltas(state);
  const work5Rate = Math.fround(NATIVE_WORK_RATES.work5_grass);
  const work6Rate = Math.fround(NATIVE_WORK_RATES.work6_rock);
  const initialW5Affordable = Math.trunc(state.nativeFloats.grass0 / work5Rate);
  const w3Gain = Math.fround(Math.fround(NATIVE_WORK_RATES.work3_grass) * Math.fround(state.workforceCounts.herbs));
  const w4Gain = Math.fround(Math.fround(NATIVE_WORK_RATES.work4_rock) * Math.fround(state.workforceCounts.mining));
  const expectedW5Affordable = Math.trunc((state.nativeFloats.grass0 + w3Gain) / work5Rate);
  const expectedW6Affordable = Math.trunc((state.nativeFloats.rock0 + w4Gain) / work6Rate);
  const w5PreviewInputDebit = Math.fround(work5Rate * Math.fround(initialW5Affordable));
  const w5PreviewOutput = Math.fround(Math.fround(NATIVE_WORK_RATES.work5_drug) * Math.fround(initialW5Affordable));
  const w5InputDebit = Math.fround(work5Rate * Math.fround(expectedW5Affordable));
  const w5SpeedDebit = Math.fround(work5Rate * Math.fround(state.workforceCounts.alchemy));
  const w5Output = Math.fround(Math.fround(NATIVE_WORK_RATES.work5_drug) * Math.fround(expectedW5Affordable));
  const w6InputDebit = Math.fround(work6Rate * Math.fround(expectedW6Affordable));
  const w6SpeedDebit = Math.fround(work6Rate * Math.fround(state.workforceCounts.forge));
  const w6Output = Math.fround(Math.fround(NATIVE_WORK_RATES.work6_money) * Math.fround(expectedW6Affordable));
  assert.equal(delta.alchemy.affordableCount, initialW5Affordable,
    'the UI helper previews current balance before this xun adds w3 harvest');
  assert.equal(delta.forge.affordableCount, expectedW6Affordable);
  assert.equal(delta.alchemy.inputDebit, w5PreviewInputDebit);
  assert.equal(delta.alchemy.inputFlowDebit, w5SpeedDebit);
  assert.equal(delta.alchemy.outputGain, w5PreviewOutput);
  assert.equal(delta.forge.inputDebit, w6InputDebit);
  assert.equal(delta.forge.inputFlowDebit, w6SpeedDebit);
  assert.equal(delta.forge.outputGain, w6Output);

  const result = advanceSeason(state, () => 0.99);
  assert.equal(result.nativeWorkLedger.workshops.applied, true);
  assert.deepEqual(result.nativeWorkLedger.workshops.appliedByJob, { alchemy: true, forge: true });
  assert.equal(result.nativeWorkLedger.workshops.deltas.alchemy.affordableCount, expectedW5Affordable);
  assert.equal(result.nativeWorkLedger.workshops.deltas.forge.affordableCount, expectedW6Affordable);
  assert.equal(state.nativeFloats.grass0, 0.18 + w3Gain - w5InputDebit);
  assert.equal(state.nativeFloats.grass0speed, 0.5 + w3Gain - w5SpeedDebit);
  assert.equal(state.nativeFloats.dan0, 1.5 + w5Output);
  assert.equal(state.nativeFloats.rock0, 0.09 + w4Gain - w6InputDebit);
  assert.equal(state.nativeFloats.rock0speed, 1 + w4Gain - w6SpeedDebit);
  assert.equal(state.nativeFloats.money, 100 + w6Output,
    'this ledger regression isolates the native workshop income from cday person maintenance');
  assert.equal(state.nativeFloats.moneyspeed, 25 + w6Output);
  assert.equal(state.resources.herbs, state.nativeFloats.grass0);
  assert.equal(state.resources.ore, state.nativeFloats.rock0);
  assert.equal(state.resources.pillItems[0], state.nativeFloats.dan0);
  assert.equal(state.resources.pills, Object.values(state.resources.pillItems).reduce((sum, amount) => sum + amount, 0));
  assert.equal(state.resources.stones, state.nativeFloats.money);

  const missingNativeKeys = game();
  missingNativeKeys.workforceCounts.herbs = 0;
  missingNativeKeys.workforceCounts.mining = 0;
  missingNativeKeys.workforceCounts.alchemy = 1;
  missingNativeKeys.workforceCounts.forge = 1;
  missingNativeKeys.resources.stones = 0;
  missingNativeKeys.nativeFloats = {};
  const missingResult = advanceSeason(missingNativeKeys, () => 0.99);
  assert.equal(missingResult.nativeWorkLedger.workshops.applied, true);
  assert.equal(missingResult.nativeWorkLedger.workshops.deltas.alchemy.availableBalance, 0);
  assert.equal(missingResult.nativeWorkLedger.workshops.deltas.forge.availableBalance, 0);
  assert.equal(missingNativeKeys.nativeFloats.grass0, 0);
  assert.equal(missingNativeKeys.nativeFloats.grass0speed, -Math.fround(work5Rate));
  assert.equal(missingNativeKeys.nativeFloats.dan0, 0);
  assert.equal(missingNativeKeys.nativeFloats.rock0, 0);
  assert.equal(missingNativeKeys.nativeFloats.rock0speed, -Math.fround(work6Rate));
  assert.equal(missingNativeKeys.nativeFloats.money, 0);
  assert.equal(missingNativeKeys.resources.herbs, 0);
  assert.equal(missingNativeKeys.resources.ore, 0);
});

test('native work managers are isolated by target and demotion stays in the same target family', () => {
  const state = game();
  const [firstTargetManager, secondTargetManager, spare] = state.disciples;
  firstTargetManager.job = 'herbs';
  firstTargetManager.nativeJob = 300;
  secondTargetManager.job = 'herbs';
  secondTargetManager.nativeJob = 301;
  spare.job = 'herbs';
  spare.nativeJob = 302;
  state.nativeWorkRosterCounts.herbs['0'] = 3;

  assert.equal(assignWorkManager(state, 'herbs', firstTargetManager.id, 0), true);
  assert.equal(assignWorkManager(state, 'herbs', secondTargetManager.id, 1), true);
  assert.equal(firstTargetManager.nativeJob, 30);
  assert.equal(secondTargetManager.nativeJob, 31);
  assert.equal(getWorkManager(state, 'herbs', 0)?.id, firstTargetManager.id);
  assert.equal(getWorkManager(state, 'herbs', 1)?.id, secondTargetManager.id);
  assert.equal(getWorkManager(state, 'herbs')?.id, firstTargetManager.id,
    'the default manager lookup remains target zero');

  assert.equal(assignWorkManager(state, 'herbs', spare.id, 1), true);
  assert.equal(secondTargetManager.nativeJob, 310,
    'replacing a target-one manager appends them at that target roster current lv');
  assert.equal(getNativeWorkRosterSlotCount(state, 'herbs', 1), 1);
  assert.equal(spare.nativeJob, 31);
  assert.equal(getWorkManager(state, 'herbs', 0)?.id, firstTargetManager.id);
  assert.equal(getWorkManager(state, 'herbs', 1)?.id, spare.id);
  assert.equal(assignWorkManager(state, 'herbs', spare.id, 10), false,
    'the currently decoded native role path supports only one target digit');
});

test('same-family work assignments receive distinct native slot codes', () => {
  const state = game();
  assert.equal(assignJob(state, 1, 'herbs'), true);
  assert.equal(state.disciples[0].nativeJob, 301, 'a new member appends at the target roster lv');
  assert.equal(getNativeWorkRosterSlotCount(state, 'herbs', 0), 2);
  assert.equal(state.disciples[1].nativeJob, 300);
  assert.deepEqual(decodeNativeJobPath(state.disciples[0].nativeJob), {
    kind: 'three-level', group: 3, subgroup: 0, slot: 1,
  });
  assert.equal(assignJob(state, 2, 'mining'), true);
  assert.equal(state.disciples[1].nativeJob, 401, 'changing work appends at the mining target roster lv');
  assert.equal(getNativeWorkRosterSlotCount(state, 'herbs', 0), 2,
    'leaving herbs clears the p0 mapping but does not lower lv or reuse the hole');
  assert.equal(getNativeWorkRosterSlotCount(state, 'mining', 0), 2);
  assert.equal(getNativeJobRole(state.disciples[1].nativeJob).id, 'mine-assistant');
});

test('native W3-W6 assignments mirror member IDs and role changes leave indexed holes', () => {
  const state = game();
  state.nativeSaveMaps = { ints: { work3tar0lv: 1, work3tar0p0: 2 } };
  state.nativeWorkRosterCounts.herbs['0'] = 1;
  state.disciples[1].job = 'herbs';
  state.disciples[1].nativeJob = 300;

  assert.equal(assignJob(state, 1, 'herbs'), true);
  assert.equal(state.disciples[0].nativeJob, 301);
  assert.equal(state.nativeSaveMaps.ints.work3tar0lv, 2);
  assert.equal(state.nativeSaveMaps.ints.work3tar0p1, 1);

  assert.equal(assignJob(state, 1, 'cultivate'), true);
  assert.equal(state.nativeSaveMaps.ints.work3tar0p1, -1,
    'leaving a target member clears its raw mapping without lowering lv');
  assert.equal(state.nativeSaveMaps.ints.work3tar0lv, 2);

  assert.equal(assignJob(state, 2, 'cultivate'), true);
  assert.equal(state.nativeSaveMaps.ints.work3tar0p0, -1,
    'releasing a previously assigned target member clears that raw slot');
});

test('native W3-W6 assignments append at saved lv when imported p slots disagree with job codes', () => {
  const state = game();
  const [newMember, savedMember] = state.disciples;
  for (const person of state.disciples) {
    person.job = 'cultivate';
    person.nativeJob = 0;
  }
  newMember.nativeJob = 1;
  state.nativeWorkRosterCounts.herbs['0'] = 0;
  state.nativeSaveMaps = { ints: {
    work3boss: -1,
    work3tar0boss: -1,
    work3tar0lv: 1,
    work3tar0p0: savedMember.id,
  } };

  assert.equal(getNativeWorkRosterSlotCount(state, 'herbs', 0), 1,
    'the imported lv bound is authoritative even though no current role code projects p0');
  assert.equal(assignJob(state, newMember.id, 'herbs', 0), true);
  assert.equal(newMember.nativeJob, 301,
    'the next native job code uses the saved slot index one');
  assert.equal(state.nativeSaveMaps.ints.work3tar0lv, 2);
  assert.equal(state.nativeSaveMaps.ints.work3tar0p0, savedMember.id,
    'assigning a new member preserves the existing saved p0 person ID');
  assert.equal(state.nativeSaveMaps.ints.work3tar0p1, newMember.id);
  assert.equal(state.nativeWorkRosterCounts.herbs['0'], 2);
});

test('native member roster appends after holes and retarspeed preview visits only p0 through p(lv-1)', () => {
  const state = game();
  const newMember = state.disciples[0];

  assert.equal(getNativeWorkRosterSlotCount(state, 'herbs', 0), 1);
  assert.equal(assignJob(state, newMember.id, 'herbs'), true);
  assert.equal(newMember.nativeJob, 301);
  assert.equal(assignJob(state, newMember.id, 'cultivate'), true);
  assert.equal(getNativeWorkRosterSlotCount(state, 'herbs', 0), 2,
    'role removal leaves the indexed p1 slot inside the native lv bound');
  assert.equal(assignJob(state, newMember.id, 'herbs'), true);
  assert.equal(newMember.nativeJob, 302, 'the next assignment appends after the hole instead of reusing p1');
  assert.equal(getNativeWorkRosterSlotCount(state, 'herbs', 0), 3);

  const preview = calculateNativeWorkTeamRate(state, 'herbs', 0);
  assert.deepEqual(preview.memberSlots, [
    { slotIndex: 0, personId: 2 },
    { slotIndex: 1, personId: null },
    { slotIndex: 2, personId: 1 },
  ]);
  assert.deepEqual(preview.contributors.filter(({ nativeSlotIndex }) => nativeSlotIndex !== null)
    .map(({ nativeSlotIndex }) => nativeSlotIndex), [0, 2]);
  assert.equal(isValidGameSave(state), true);

  const invalid = structuredClone(state);
  invalid.nativeWorkRosterCounts.herbs['0'] = 2;
  assert.equal(isValidGameSave(invalid), false, 'a member slot must remain inside its saved lv bound');
  invalid.nativeWorkRosterCounts.herbs['0'] = 11;
  assert.equal(isValidGameSave(invalid), false, 'native target rosters are capped at ten p slots');
});

test('native member roster capacity rejects new assignments and manager demotion atomically at lv ten', () => {
  const state = game();
  const newMember = state.disciples[0];
  state.nativeWorkRosterCounts.herbs['0'] = 10;
  const oldRole = newMember.nativeJob;
  assert.equal(assignJob(state, newMember.id, 'herbs'), false);
  assert.equal(newMember.nativeJob, oldRole, 'a full roster does not partially change the selected disciple');

  const manager = state.disciples[1];
  manager.nativeJob = 30;
  const oldManagerRole = manager.nativeJob;
  assert.equal(assignWorkManager(state, 'herbs', null, 0), false,
    'removing a manager cannot append a member row after the native ten-slot cap');
  assert.equal(manager.nativeJob, oldManagerRole, 'failed demotion leaves the current manager in place');
  assert.equal(getNativeWorkRosterSlotCount(state, 'herbs', 0), 10);
});

test('w3-w6 production counts stay independent from personnel role assignments', () => {
  const state = game();
  assert.deepEqual(NATIVE_WORK_COUNT_KEYS, { herbs: 'w3', mining: 'w4', alchemy: 'w5', forge: 'w6' });
  assert.equal(getWorkforceCount(state, 'herbs'), 1);
  assert.equal(getWorkforceCount(state, 'alchemy'), 0);
  const invalidCountSave = structuredClone(state);
  invalidCountSave.workforceCounts.forge = -1;
  assert.equal(isValidGameSave(invalidCountSave), false, 'save validation rejects negative native worker counts');
  state.workforceCounts.herbs = Number.MAX_SAFE_INTEGER;
  assert.equal(adjustWorkforceCount(state, 'herbs', 1).ok, false, 'count controls reject unsafe integer overflow');
  state.workforceCounts.herbs = 1;
  assert.equal(adjustWorkforceCount(state, 'herbs', 2).ok, false, 'count controls change exactly one step at a time');

  assert.equal(assignJob(state, 1, 'alchemy'), true);
  assert.equal(getWorkforceCount(state, 'alchemy'), 0, 'root.setjob role assignment does not alter the root.ints w5 count');
  assert.deepEqual(adjustWorkforceCount(state, 'alchemy', 1), { ok: true, count: 1, key: 'w5' });
  assert.equal(getWorkforceCount(state, 'alchemy'), 1);
  assert.equal(assignJob(state, 1, 'cultivate'), true);
  assert.equal(getWorkforceCount(state, 'alchemy'), 1, "changing a person's title leaves the independent w5 count intact");
  assert.equal(adjustWorkforceCount(state, 'alchemy', -1).count, 0);
  assert.equal(adjustWorkforceCount(state, 'alchemy', -1).ok, false, 'native counts cannot fall below zero');
  assert.equal(adjustWorkforceCount(state, 'guard', 1).ok, false, 'w3-w6 controls do not invent a guard count');

  assert.equal(assignWorkManager(state, 'herbs', 2), true);
  assert.equal(adjustWorkforceCount(state, 'herbs', -1).count, 0);
  assert.equal(advanceSeason(state, () => 0.99).production.herbs, 0,
    'appointing a manager without a w3 slot does not produce herbs');
  assert.equal(adjustWorkforceCount(state, 'herbs', 1).count, 1);
  assert.equal(advanceSeason(state, () => 0.99).production.herbs, 4,
    "one w3 slot uses the prototype's explicitly estimated per-slot yield");
});

test('imported w3-w6 controls synchronize native ints and enforce original plus gates', () => {
  const state = game();
  state.workforceCounts = { herbs: 2, mining: 1, alchemy: 0, forge: 0 };
  state.nativeSaveMaps = { ints: {
    w2: 1, w3: 2, w4: 1, w5: 0, w6: 0, waimen: 10, work3lv: 1,
  } };
  assert.deepEqual(getNativeWorkCountCapacity(state, 'herbs'), {
    count: 2, countCapacity: 30, remainingOuterSlots: 6, canIncrement: true,
  });
  assert.deepEqual(adjustWorkforceCount(state, 'herbs', 1), { ok: true, count: 3, key: 'w3' });
  assert.equal(state.nativeSaveMaps.ints.w3, 3, 'accepted increment writes the imported native count');
  assert.equal(state.nativeSaveMaps.ints.xianzhiwaimen, 6,
    'the plus callback refreshes xianzhiwaimen before changing w3');
  assert.equal(getNativeWorkLedgerDeltas(state).herbs,
    Math.fround(Math.fround(NATIVE_WORK_RATES.work3_grass) * 3),
    'the next ledger preview reads the same effective count as the imported map');
  assert.equal(adjustWorkforceCount(state, 'herbs', -1).count, 2);
  assert.equal(state.nativeSaveMaps.ints.w3, 2, 'accepted decrement writes the imported native count');

  state.workforceCounts.herbs = 30;
  state.nativeSaveMaps.ints.w3 = 30;
  state.nativeSaveMaps.ints.waimen = 100;
  assert.equal(getNativeWorkCountCapacity(state, 'herbs').canIncrement, false,
    'the workNlv × 30 limit blocks at equality');
  assert.equal(adjustWorkforceCount(state, 'herbs', 1).ok, false);
  assert.equal(state.nativeSaveMaps.ints.xianzhiwaimen, 68,
    'the native callback refreshes the derived balance even when the per-job cap rejects');
  assert.equal(state.workforceCounts.herbs, 30);

  state.workforceCounts.herbs = 2;
  state.nativeSaveMaps.ints.w3 = 2;
  state.nativeSaveMaps.ints.waimen = 4;
  assert.equal(getNativeWorkCountCapacity(state, 'herbs').remainingOuterSlots, 0,
    'the shared pool subtracts w2 and every w3-w6 count');
  assert.equal(adjustWorkforceCount(state, 'herbs', 1).ok, false,
    'zero remaining outer slots blocks an otherwise under-cap increment');
  assert.equal(state.nativeSaveMaps.ints.xianzhiwaimen, 0);
  assert.equal(adjustWorkforceCount(state, 'herbs', -1).count, 1,
    'the original minus callback can still decrement when the shared pool is full');

  state.nativeSaveMaps.ints.waimen = Number.MAX_SAFE_INTEGER + 1;
  assert.equal(adjustWorkforceCount(state, 'herbs', 1).ok, false,
    'unsafe imported capacity fields fail closed');
  assert.equal(adjustWorkforceCount(state, 'herbs', -1).ok, true,
    'minus remains available because its native gate only checks the current counter');
});

test('fresh and imported native w2 counts use the verified default without inventing fresh capacity', () => {
  const state = game();
  assert.equal(getNativeW2WorkCount(state), 0,
    'root.startgame leaves w2 absent and the native mydicint getter returns its verified zero default');
  assert.equal(getNativeW2WorkCapacity(state), null,
    'fresh-start work capacity fields outside the verified default set remain unknown');
  assert.equal(adjustNativeW2WorkCount(state, 1).ok, false, 'w2 editing requires an imported integer map');

  state.nativeSaveMaps = { ints: { people: 60, waimen: 12, work2lv: 1, work21lv: 2, w3: 1, w4: 2 } };
  const rolesBefore = state.disciples.map(({ id, nativeJob }) => [id, nativeJob]);
  assert.equal(getNativeW2WorkCount(state), 0,
    'an initialized native integer map reads an absent w2 entry as zero');
  assert.deepEqual(getNativeW2WorkCapacity(state), {
    count: 0, work2TargetSlots: 2, countCapacity: 30, remainingOuterSlots: 9, canIncrement: true,
  });
  assert.deepEqual(adjustNativeW2WorkCount(state, 1), { ok: true, count: 1, key: 'w2' },
    'the native increment path can create w2 from its absent-key zero default');
  assert.equal(state.nativeSaveMaps.ints.w2, 1);
  assert.equal(state.nativeSaveMaps.ints.xianzhiwaimen, 9);
  state.nativeSaveMaps.ints.w2 = 4;
  assert.equal(getNativeW2WorkCount(state), 4);
  assert.deepEqual(getNativeW2WorkCapacity(state), {
    count: 4, work2TargetSlots: 2, countCapacity: 30, remainingOuterSlots: 5, canIncrement: true,
  });
  assert.deepEqual(adjustNativeW2WorkCount(state, 1), { ok: true, count: 5, key: 'w2' });
  assert.equal(state.nativeSaveMaps.ints.xianzhiwaimen, 5,
    'the plus callback stores waimen minus w2-w6 before checking and incrementing');
  assert.equal(getNativeW2LedgerDeltas(state).count, 5, 'cw2speed reads the edited imported counter');
  assert.deepEqual(state.disciples.map(({ id, nativeJob }) => [id, nativeJob]), rolesBefore,
    'the aggregate count edit does not assign or move named disciples');
  assert.equal(adjustNativeW2WorkCount(state, -1).count, 4);
  assert.equal(adjustNativeW2WorkCount(state, 0).ok, false, 'only one-step edits are accepted');

  state.nativeSaveMaps.ints.w2 = 0;
  assert.equal(adjustNativeW2WorkCount(state, -1).ok, false, 'native decrement stops at zero');
  state.nativeSaveMaps.ints = { w2: 0, waimen: 4, work2lv: 1, w3: 2, w4: 2 };
  assert.equal(getNativeW2WorkCapacity(state).remainingOuterSlots, 0,
    'remaining outer capacity subtracts the configured w2-w6 counts from waimen');
  assert.equal(adjustNativeW2WorkCount(state, 1).ok, false, 'the plus control requires at least one remaining outer slot');
  assert.equal(state.nativeSaveMaps.ints.xianzhiwaimen, 0);
  state.nativeSaveMaps.ints = { w2: 30, waimen: 100, work2lv: 1, work21lv: 9 };
  assert.equal(getNativeW2WorkCapacity(state).canIncrement, false,
    'work2lv, independently of the target-slot count, permits up to 30 w2 counts per level');
  assert.equal(getNativeW2WorkCapacity(state).work2TargetSlots, 9,
    'work21lv is the numbered target-slot count, independently from the w2 capacity multiplier');
  assert.equal(adjustNativeW2WorkCount(state, 1).ok, false, 'the per-category work2lv cap is enforced');
  state.nativeSaveMaps.ints = { w2: 0, waimen: 100 };
  assert.equal(getNativeW2WorkCapacity(state).countCapacity, 0,
    'missing work2lv reads as zero in the native integer dictionary');
  assert.equal(adjustNativeW2WorkCount(state, 1).ok, false);
  state.nativeSaveMaps.ints.w2 = Number.MAX_SAFE_INTEGER;
  assert.equal(getNativeW2WorkCount(state), Number.MAX_SAFE_INTEGER,
    'native root.ints values are Int64, represented only while JavaScript can preserve them exactly');
  state.nativeSaveMaps.ints.w2 = 1.5;
  assert.equal(getNativeW2WorkCount(state), null, 'malformed imported counts are not exposed as editable');
});

test('native w2 target-slot expansion charges the exact officecost and caps at nine slots', () => {
  assert.deepEqual(Array.from({ length: 9 }, (_, slots) => getNativeTargetSlotExpansionCost(slots)),
    [992, 1984, 3968, 7936, 15872, 31744, 63488, 126976, 253952]);
  assert.equal(getNativeTargetSlotExpansionCost(9), null);
  const state = game();
  state.nativeSaveMaps = { ints: { w2: 0, work21lv: 1 } };
  state.nativeFloats = { rock0: 4000 };
  state.resources.ore = 4000;
  assert.deepEqual(getNativeW2TargetSlotExpansion(state), { count: 1, cost: 1984, rock0: 4000, canAdd: true });
  assert.deepEqual(addNativeW2TargetSlot(state), {
    ok: true, count: 2, cost: 1984, rock0: 2016, key: 'work21lv',
  });
  assert.equal(state.nativeSaveMaps.ints.work21lv, 2);
  assert.equal(state.nativeFloats.rock0, 2016);
  assert.equal(state.resources.ore, 2016, 'the UI balance stays aligned with the imported rock0 ledger');

  state.nativeSaveMaps.ints.work21lv = 8;
  assert.equal(addNativeW2TargetSlot(state).count, 9);
  assert.equal(state.nativeFloats.rock0, 2016 - 992 * 256);
  assert.deepEqual(getNativeW2TargetSlotExpansion(state), {
    count: 9, cost: null, rock0: 2016 - 992 * 256, canAdd: false,
  });
  const rockAtCap = state.nativeFloats.rock0;
  assert.equal(addNativeW2TargetSlot(state).ok, false);
  assert.equal(state.nativeFloats.rock0, rockAtCap, 'the disabled native plus control does not charge again at nine slots');
});

test('the shared native target-slot callback expands work categories 2 through 6 independently', () => {
  const categorySites = nativeWorkTargetHandlerAnalysis.target_8_route.steps[0].category_immediates_raw_arm64;
  assert.deepEqual(Object.values(categorySites), [2, 3, 4, 5, 6],
    'the shipped root.showcrect1 calls the shared showwork entry for all five work categories');
  assert.match(nativeWorkTargetHandlerAnalysis.target_8_route.steps[2].evidence, /work\{num\}1lv/);

  for (const workType of [2, 3, 4, 5, 6]) {
    const key = `work${workType}1lv`;
    const state = game();
    state.nativeSaveMaps = { ints: { [key]: 8 } };
    state.nativeFloats = { rock0: 3000 };
    state.resources.ore = 3000;
    const discipleJobs = state.disciples.map(({ id, nativeJob }) => [id, nativeJob]);

    assert.equal(getNativeWorkTargetSlotKey(workType), key);
    assert.deepEqual(getNativeWorkTargetSlotExpansion(state, workType), {
      workType, key, count: 8, cost: 253952, rock0: 3000, canAdd: true,
    });
    assert.deepEqual(addNativeWorkTargetSlot(state, workType), {
      ok: true, count: 9, cost: 253952, rock0: 3000 - 253952, key, workType,
    }, 'the generic callback charges officecost and increments only this category key even below zero');
    assert.equal(state.nativeSaveMaps.ints[key], 9);
    assert.equal(state.nativeFloats.rock0, 3000 - 253952);
    assert.equal(state.resources.ore, 3000 - 253952);
    assert.deepEqual(state.disciples.map(({ id, nativeJob }) => [id, nativeJob]), discipleJobs,
      'slot expansion does not assign or change named disciples');
    assert.deepEqual(getNativeWorkTargetSlotExpansion(state, workType), {
      workType, key, count: 9, cost: null, rock0: 3000 - 253952, canAdd: false,
    });
    assert.equal(addNativeWorkTargetSlot(state, workType).ok, false,
      'the shared plus control stops at the native nine-slot boundary');
  }

  for (const invalidWorkType of [1, 7, 2.5, '3']) {
    assert.equal(getNativeWorkTargetSlotKey(invalidWorkType), null);
    assert.equal(addNativeWorkTargetSlot(game(), invalidWorkType).ok, false);
  }
});

test('w2 localized target option labels match the hash-pinned native resource map', () => {
  const expectedEntries = nativeWorkTargetHandlerAnalysis.localized_w2_target_options.entries;
  assert.equal(expectedEntries.length, 9);
  assert.deepEqual(NATIVE_W2_TARGET_SLOTS.map(({ index, nativeTargetKey, name }) => ({
    option_value: index,
    localization_key: nativeTargetKey,
    name,
  })), expectedEntries);
  assert.equal(nativeWorkTargetHandlerAnalysis.verified_key_literals.target_key_components.showworktar_target_component.value, 'tar');
  assert.equal(nativeWorkTargetHandlerAnalysis.verified_key_literals.target_key_components.showworktar_prefix.value, 'work');
  assert.match(nativeWorkTargetHandlerAnalysis.localized_w2_target_options.scope_limit, /category 2 to 0\.\.7/);
  const selectionFlow = nativeWorkTargetHandlerAnalysis.ghidra_function_evidence.changeworktar.per_slot_selection_value_flow;
  assert.equal(selectionFlow.key_pattern, 'work{num}tar{slotIndex}');
  assert.match(selectionFlow.meaning, /selected target option value/);
  const category2Route = nativeWorkTargetHandlerAnalysis.ghidra_function_evidence.changeworktar.category_2_worklock_route;
  assert.equal(category2Route.worklock_call_site, '0x00BB0D8C');
  assert.match(category2Route.control_flow, /funnels through LAB_00bb0d48/);
  assert.match(category2Route.option_8, /fails the row-length guard/);
  assert.match(category2Route.option_8, /player-visible result remains unobserved/);
  assert.match(nativeWorkTargetHandlerAnalysis.scope.confidence,
    /per-slot key\/call path, and worklock bounds helper chain are hash-pinned/);
  const targetGate = nativeWorkTargetHandlerAnalysis.ghidra_function_evidence.worklock.target_gate_value_flow;
  assert.deepEqual(targetGate.category_2_result_codes, {
    3: 'The per-target assigned-person integer is negative.',
    2: "The resolved person's realm value is below dns.worklock[2][selectedOptionValue].",
    0: "The assigned person exists and meets the selected target's realm threshold.",
  });
  assert.deepEqual(nativeWorkTargetHandlerAnalysis.worklock_target_gate.worklock_row_2_values, [0, 1, 2, 3, 4, 5, 6, 7]);
  assert.equal(nativeWorkTargetHandlerAnalysis.worklock_target_gate.option_8.has_worklock_threshold, false);
});

test('native work target slot selection reads and writes the per-slot saved target value', () => {
  const state = game();
  state.nativeSaveMaps = { ints: { work21lv: 2, work2tar0: 1, work31lv: 2, work3tar0: 5 } };
  assert.equal(getNativeWorkTargetSelection(state, 2, 0), 1);
  assert.equal(getNativeWorkTargetSelection(state, 2, 1), 0,
    'native integer-map lookup defaults a missing target selection to zero');
  assert.equal(getNativeWorkTargetSelection(state, 3, 0), 5);
  assert.equal(getNativeWorkTargetSelection(state, 3, 1), 0);
  assert.equal(getNativeWorkTargetSelection(state, 2, 2), null,
    'a target value is exposed only for a slot below the native work21lv count');
  assert.equal(getNativeWorkTargetSelection(state, 7, 0), null);
  assert.equal(getNativeWorkTargetSelection(state, 2, 1.5), null);

  assert.equal(setNativeW2TargetSelection(state, 1, 8).ok, false,
    'the native W2 target callback clamps its selectable range to 0–7');
  assert.equal(state.nativeSaveMaps.ints.work2tar1, undefined);
  assert.equal(getNativeWorkTargetSelection(state, 2, 1), 0);
  assert.deepEqual(NATIVE_WORK_TARGET_OPTIONS_BY_TYPE[2].map(({ index }) => index),
    Array.from({ length: 8 }, (_, index) => index));
  assert.equal(setNativeW2TargetSelection(state, 1, 7).ok, true);
  assert.equal(state.nativeSaveMaps.ints.work2tar1, 7);
  assert.equal(getNativeWorkTargetSelection(state, 2, 1), 7);
  assert.equal(setNativeW2TargetSelection(state, 2, 0).ok, false, 'cannot edit a slot outside work21lv');
  assert.equal(setNativeW2TargetSelection(state, 0, 9).ok, false, 'rejects target values outside the recovered catalog');
  assert.equal(setNativeW2TargetSelection(state, 0, 1.5).ok, false, 'rejects fractional target values');
});

test('native work target selectors label W3-W6 options from matching localized catalogs', () => {
  for (const workType of [3, 4, 5, 6]) {
    const state = game();
    const slotKey = `work${workType}1lv`;
    state.nativeSaveMaps = { ints: { [slotKey]: 1 } };
    const lastValue = NATIVE_GAME_TABLES.worklock[workType].length - 1;
    const evidencedOptions = nativeWorkTargetCatalogAnalysis.target_catalogs[String(workType)].localized_options;
    assert.deepEqual(
      NATIVE_WORK_TARGET_OPTIONS_BY_TYPE[workType].map(({ index, localizationKey, name }) => ({ index, localization_key: localizationKey, name })),
      evidencedOptions,
      `W${workType} prototype labels follow the pinned native/localization catalog analysis`,
    );
    assert.deepEqual(setNativeWorkTargetSelection(state, workType, 0, lastValue), {
      ok: true,
      key: `work${workType}tar0`,
      slotIndex: 0,
      targetValue: lastValue,
      targetName: NATIVE_WORK_TARGET_OPTIONS_BY_TYPE[workType].find(({ index }) => index === lastValue).name,
    });
    assert.equal(getNativeWorkTargetSelection(state, workType, 0), lastValue,
      'the chosen table index is persisted in the native per-slot selection key');
    assert.equal(setNativeWorkTargetSelection(state, workType, 0, lastValue + 1).ok, false,
      'new values outside the recovered worklock row are rejected');
    assert.equal(setNativeWorkTargetSelection(state, workType, 1, 0).ok, false,
      'closed target slots cannot be edited');
  }
  assert.deepEqual(NATIVE_WORK_TARGET_OPTIONS_BY_TYPE[3].map(({ index, localizationKey }) => [index, localizationKey]),
    Array.from({ length: 8 }, (_, index) => [index, `g${index}`]));
  assert.deepEqual(NATIVE_WORK_TARGET_OPTIONS_BY_TYPE[4].map(({ index, localizationKey }) => [index, localizationKey]),
    Array.from({ length: 8 }, (_, index) => [index, `r${index}`]));
  assert.deepEqual(NATIVE_WORK_TARGET_OPTIONS_BY_TYPE[5].map(({ index, localizationKey }) => [index, localizationKey]),
    PILL_CATALOG.map(({ id }) => [id, `dan${id}`]));
  assert.deepEqual(NATIVE_WORK_TARGET_OPTIONS_BY_TYPE[6].map(({ index, localizationKey }) => [index, localizationKey]),
    EQUIPMENT_TIERS.map((_, index) => [index, `mlevel${index}`]));
  const noNativeMap = game();
  assert.equal(setNativeWorkTargetSelection(noNativeMap, 5, 0, 0).ok, false,
    'target editing requires an imported native integer map');
});

test('dns.workunlock rows resolve to localized material keys and displayed amounts', () => {
  const route = nativeWorkunlockConsumerAnalysis.analysis;
  const rows = route.row_flow.displayed_material_requirements;
  assert.equal(rows.length, 8);
  assert.deepEqual(rows.map(({ localization_key, localized_name, displayed_amount }) => [
    localization_key, localized_name, displayed_amount,
  ]), [
    ['r0', '青玉', 100],
    ['r0', '青玉', 1000],
    ['r0', '青玉', 1000],
    ['r0', '青玉', 1000],
    ['r0', '青玉', 1000],
    ['r0', '青玉', 1000],
    ['r0', '青玉', 1000],
    ['r0', '青玉', 100],
  ]);
  assert.equal(route.row_flow.resource_prefixes.r.literal, 'r');
  assert.equal(route.row_flow.resource_prefixes.g.literal, 'g');
  assert.equal(route.row_flow.displayed_amount_flow.conversion_call, '0x00BA44B0 -> 0x00F5955C');
  const { string_literals: showcrect1Literals, ...builtStatePresentation } = route.row_flow.built_state_presentation;
  assert.deepEqual(builtStatePresentation, {
    boolean_lookup: 'The code concatenates verified StringLiterals work + row index + build, then reads mydicbool.get_Item using that exact work{row}build key.',
    true_state: "The row's c0 child is activated and its bt child is deactivated.",
    false_state: "The row's c0 child is deactivated and its bt child is activated.",
    child_names: 'verified: c0 and bt',
    row_object_path: 'rect/content/block{row}; the row text is found at /bt/Text',
    row_action_path: 'rect/content/block{row}/bt; the matching row-index purchase callback is bound on this object',
    already_built_visibility: 'verified: work{row}build=true hides bt and shows c0',
    purchase_button_interactable_setup: 'The bt Selectable is set false at 0x00BA4814 before its callback is attached; root.mainloop0 later calls the hash-pinned root.showcrect10 updater for the same row action.',
    purchase_button_eligibility: 'After the mainloop update, built rows are skipped and an unbuilt row is interactable only when every native workunlock resource-pair balance is at least its required amount. All eight shipped rows have one rock0 pair.',
  });
  assert.deepEqual(Object.fromEntries(Object.entries(showcrect1Literals)
    .map(([key, value]) => [key, value.literal])), {
    row_path_prefix: 'rect/content/block',
    row_text_suffix: '/bt/Text',
    build_key_prefix: 'work',
    build_key_suffix: 'build',
    built_indicator_child: 'c0',
    row_action_child: 'bt',
    callback_binding_child: 'bt',
  });
  assert.match(route.interpretation, /matching row-index click callback debits/);
  assert.deepEqual(route.purchase_callback.string_literals.rock.literal, 'rock');
  assert.deepEqual(route.purchase_callback.string_literals.grass.literal, 'grass');
  assert.deepEqual(route.purchase_callback.string_literals.work.literal, 'work');
  assert.deepEqual(route.purchase_callback.string_literals.build.literal, 'build');
  assert.deepEqual(route.purchase_callback.string_literals.lv.literal, 'lv');
  assert.deepEqual(route.purchase_callback.string_literals['1lv'].literal, '1lv');
  assert.deepEqual(route.purchase_callback.string_literals.tar0boss.literal, 'tar0boss');
  assert.deepEqual(route.purchase_callback.rows.map(({ charged_internal_key, debit, build_flag_write, integer_writes }) => [
    charged_internal_key, debit, build_flag_write, integer_writes,
  ]), Array.from({ length: 8 }, (_, rowIndex) => [
    'rock0', rowIndex === 0 || rowIndex === 7 ? 100 : 1000,
    { key: `work${rowIndex}build`, value: true },
    rowIndex >= 2 && rowIndex <= 6
      ? [
        { key: `work${rowIndex}lv`, value: 1 },
        { key: `work${rowIndex}1lv`, value: 1 },
        { key: `work${rowIndex}tar0boss`, value: -1 },
      ]
      : [{ key: `work${rowIndex}lv`, value: 1 }],
  ]));
  assert.match(route.purchase_callback.eligibility, /without an observed balance comparison/);
  assert.equal(route.ui_setup_evidence.function_slice_sha256,
    '3812451113c67e042045906ee940607808328f9346d34298ae25ad8e92716af3');
  assert.equal(route.ui_setup_evidence.resolved_float_getter_key, 'people');
  assert.equal(route.ui_setup_evidence.purchase_button_mapping,
    'row-indexed rect/content/block{row}/bt; the exact bt child receives the matching row callback');
  assert.match(route.ui_setup_evidence.interactable_setup, /set non-interactable at 0x00BA4814 before callback binding/);
  assert.ok(nativeWorkunlockConsumerAnalysis.limitations.some((item) => /controlled original-app interaction trace/.test(item)));
});

test('native workunlock building callback charges rock0 and writes row-specific build state', () => {
  const expectedCosts = [100, 1000, 1000, 1000, 1000, 1000, 1000, 100];
  for (let workIndex = 0; workIndex < expectedCosts.length; workIndex += 1) {
    const cost = expectedCosts[workIndex];
    const state = game();
    state.nativeSaveMaps = {
      flags: {},
      ints: {},
      floats: { rock0: cost + 25 },
    };
    state.nativeFloats = { rock0: cost + 25 };
    state.resources.ore = cost + 25;
    const preview = getNativeWorkBuildingUnlock(state, workIndex);
    assert.deepEqual(preview, {
      known: true,
      workIndex,
      flagKey: `work${workIndex}build`,
      materialKey: 'rock0',
      cost,
      built: false,
      balance: cost + 25,
      nativeSetupInteractable: false,
      nativeUpdaterInteractable: true,
      canBuild: true,
      hasSufficientBalance: true,
      intKeys: workIndex >= 2 && workIndex <= 6
        ? [`work${workIndex}lv`, `work${workIndex}1lv`, `work${workIndex}tar0boss`]
        : [`work${workIndex}lv`],
    });
    assert.deepEqual(unlockNativeWorkBuilding(state, workIndex), {
      ok: true,
      workIndex,
      flagKey: `work${workIndex}build`,
      materialKey: 'rock0',
      cost,
      balance: 25,
      intKeys: preview.intKeys,
      refreshed: workIndex >= 2 && workIndex <= 6 ? ['showhouselv', 'showworktar'] : ['showhouselv'],
    });
    assert.equal(state.nativeFloats.rock0, 25);
    assert.equal(state.nativeSaveMaps.floats.rock0, 25,
      'persisted float map stays synchronized after load separates object identities');
    assert.equal(state.resources.ore, 25);
    assert.equal(state.nativeSaveMaps.flags[`work${workIndex}build`], true);
    assert.equal(state.nativeSaveMaps.ints[`work${workIndex}lv`], 1);
    if (workIndex >= 2 && workIndex <= 6) {
      assert.equal(state.nativeSaveMaps.ints[`work${workIndex}1lv`], 1);
      assert.equal(state.nativeSaveMaps.ints[`work${workIndex}tar0boss`], -1);
    }
    assert.equal(unlockNativeWorkBuilding(state, workIndex).ok, false,
      'built rows cannot be charged twice from the prototype UI');
    const roundTrip = JSON.parse(JSON.stringify(state.nativeSaveMaps));
    assert.equal(roundTrip.flags[`work${workIndex}build`], true);
    assert.equal(roundTrip.ints[`work${workIndex}lv`], 1);
    assert.equal(roundTrip.floats.rock0, 25);
  }

  const insufficient = game();
  insufficient.nativeSaveMaps = { flags: {}, ints: {}, floats: { rock0: 999 } };
  insufficient.nativeFloats = { rock0: 999 };
  const underfundedPreview = getNativeWorkBuildingUnlock(insufficient, 2);
  assert.equal(underfundedPreview.nativeSetupInteractable, false,
    'the row action mirrors the directly observed non-interactable setup value');
  assert.equal(underfundedPreview.nativeUpdaterInteractable, false,
    'showcrect10 keeps the row disabled while rock0 is below its required amount');
  assert.equal(underfundedPreview.canBuild, true,
    'the callback transaction remains modeled without a balance comparison, separately from the UI affordability updater');
  assert.equal(underfundedPreview.hasSufficientBalance, false);
  assert.deepEqual(unlockNativeWorkBuilding(insufficient, 2), {
    ok: true,
    workIndex: 2,
    flagKey: 'work2build',
    materialKey: 'rock0',
    cost: 1000,
    balance: -1,
    intKeys: ['work2lv', 'work21lv', 'work2tar0boss'],
    refreshed: ['showhouselv', 'showworktar'],
  });
  assert.equal(insufficient.nativeSaveMaps.flags.work2build, true);
  assert.equal(insufficient.nativeSaveMaps.ints.work2lv, 1);
  assert.equal(insufficient.nativeSaveMaps.ints.work21lv, 1);
  assert.equal(insufficient.nativeSaveMaps.ints.work2tar0boss, -1);
  assert.equal(insufficient.nativeFloats.rock0, -1);
  assert.equal(insufficient.nativeSaveMaps.floats.rock0, -1);
  assert.equal(getNativeWorkBuildingUnlock(game(), 2).known, false,
    'new prototype games without imported native maps keep native work building state unknown');
  assert.equal(getNativeWorkBuildingUnlock(insufficient, -1), null);
  assert.equal(getNativeWorkBuildingUnlock(insufficient, 8), null);
});

test('fresh native work unlocks mirror resource balances across native float projections', () => {
  const buildingState = createGame('新局工作營建帳本', { initialTraits: [] });
  assert.deepEqual(buildingState.nativeFloats, {},
    'fresh native startup materializes the known-empty live float ledger');
  assert.equal(getNativeWorkBuildingUnlock(buildingState, 2).known, true,
    'the exact fresh native map defaults are sufficient to read the building row');
  assert.equal(getNativeWorkMaterialUnlock(buildingState, 3, 0).known, true,
    'the exact fresh native map defaults are sufficient to read a material row');

  buildingState.nativeFloats.rock0 = 1_001;
  buildingState.nativeSaveMaps.floats.rock0 = 1_001;
  const building = unlockNativeWorkBuilding(buildingState, 2);
  assert.equal(building.ok, true);
  assert.equal(building.balance, 1);
  assert.equal(buildingState.nativeFloats.rock0, 1);
  assert.equal(buildingState.nativeSaveMaps.floats.rock0, 1);
  assert.equal(buildingState.resources.ore, 1);
  assert.equal(buildingState.resources.nativeItems[10], 1);

  for (const workType of [3, 4]) {
    for (let targetIndex = 0; targetIndex < 8; targetIndex += 1) {
      const state = createGame(`新局素材解鎖 ${workType}/${targetIndex}`, { initialTraits: [] });
      const key = `${workType === 3 ? 'grass' : 'rock'}${targetIndex}`;
      const resourceId = workType === 3 ? 2 + targetIndex : 10 + targetIndex;
      state.nativeFloats[key] = 2;
      state.nativeSaveMaps.floats[key] = 2;
      const preview = getNativeWorkMaterialUnlock(state, workType, targetIndex);
      assert.equal(preview.known, true, `${key} reads its zero-default native float key`);
      assert.equal(preview.canUnlock, true);

      const result = unlockNativeWorkMaterial(state, workType, targetIndex);
      assert.equal(result.ok, true, `${key} can be debited from a fresh native float ledger`);
      assert.equal(state.nativeFloats[key], 1);
      assert.equal(state.nativeSaveMaps.floats[key], 1);
      assert.equal(state.resources.nativeItems[resourceId], 1,
        `${key} debit refreshes its matching visible native item`);
      if (targetIndex === 0 && workType === 3) assert.equal(state.resources.herbs, 1);
      if (targetIndex === 0 && workType === 4) assert.equal(state.resources.ore, 1);
    }
  }
});

test('native work building upgrades debit money and advance the saved levels for pages 2, 5 and 6', () => {
  for (const type of [2, 5, 6]) {
    const state = game();
    state.nativeSaveMaps = { ints: { [`work${type}lv`]: 1, unrelated: 44 }, floats: { money: 97 }, flags: {} };
    state.nativeFloats = { money: 97 };
    const before = structuredClone(state.nativeSaveMaps);
    assert.equal(gameApi.upgradeNativeWorkBuilding(state, type).ok, false);
    assert.deepEqual(state.nativeSaveMaps, before);
    state.nativeFloats.money = 98;
    state.nativeSaveMaps.floats.money = 98;
    const result = gameApi.upgradeNativeWorkBuilding(state, type);
    assert.equal(result.ok, true);
    assert.equal(result.cost, 98n);
    assert.equal(state.nativeSaveMaps.ints[`work${type}lv`], 2);
    assert.equal(state.nativeSaveMaps.ints.unrelated, 44);
    assert.equal(state.nativeSaveMaps.floats.money, 0);
    assert.equal(state.nativeFloats.money, 0);
    assert.equal(state.resources.stones, 0);
    const uuid = 'ab12345678-90ab-cdef-1234-567890abcdef';
    const files = encodeNativeSaveDirectory({ tables: {}, maps: state.nativeSaveMaps }, uuid);
    const roundTrip = decodeNativeSaveDirectory(files, uuid);
    assert.equal(roundTrip.maps.ints.get(`work${type}lv`), 2);
    assert.equal(roundTrip.maps.ints.get('unrelated'), 44);
    assert.equal(roundTrip.maps.floats.get('money'), 0);
  }
  for (const type of [3, 4]) assert.equal(gameApi.getNativeWorkBuildingUpgrade(game(), type), null);
});

test('native housecost and main-peak upgrade match the funded root callback', () => {
  assert.equal(nativeMainPeakUpgradeAnalysis.capacity_projection.status, 'PASS_HASH_PINNED_NATIVE_WAIMENMAX_CAP_FORMULA_AND_CTODAY_ORDER');
  assert.equal(nativeOverviewLedgersAnalysis.annual_outer_recruitment.rate_refresh_order.status,
    'HASH_PINNED_MAINLOOP_CALL_ORDER');
  assert.deepEqual(nativeOverviewLedgersAnalysis.annual_outer_recruitment.rate_refresh_order.mainloop0_tick_calls, {
    ctoday: { address: '0x00BCD284', target: '0x00BCD9CC' },
    showlrect0: { address: '0x00BCD28C', target: '0x00B64D08' },
  });
  assert.equal(nativeMainPeakUpgradeAnalysis.capacity_projection.per_level, 30);
  assert.equal(nativeMainPeakUpgradeAnalysis.capacity_projection.formula,
    'base 10 + 2 × work0lv × 30 + work2lv × 30 + work5lv × 30 + work6lv × 30');
  assert.equal(nativeMainPeakUpgradeAnalysis.capacity_projection.help_text_formula,
    'base 10 + work0lv × 30 + work2lv × 30 + work5lv × 30 + work6lv × 30');
  for (const [level, expected] of [
    [-1, 50n], [0, 70n], [1, 98n], [2, 137n], [3, 191n], [4, 267n], [10, 2000n],
    [100, 28333748550749208n], [101, 28333748550749208n],
  ]) {
    assert.equal(gameApi.calculateNativeHouseCost(level), expected, `housecost(${level})`);
  }
  assert.equal(gameApi.calculateNativeHouseCost(1.5), null);
  assert.equal(gameApi.calculateNativeHouseCost(2147483648), null);

  const state = game();
  state.nativeSaveMaps = { ints: { work0lv: 0 }, floats: { money: 69 } };
  state.nativeFloats = { money: 69 };
  state.resources.stones = 69;
  const insufficient = gameApi.getNativeMainPeakUpgrade(state);
  assert.deepEqual(insufficient, {
    known: true, key: 'work0lv', balanceKey: 'money', level: 0, cost: 70n,
    balance: 69, capacityPerLevel: 60, capacityContribution: 0,
    nextCapacityContribution: 60, helpCapacityPerLevel: 30, canUpgrade: false,
  });
  assert.equal(gameApi.upgradeNativeMainPeak(state).reason, 'insufficient-money');
  assert.equal(state.nativeSaveMaps.ints.work0lv, 0);
  assert.equal(state.nativeFloats.money, 69);

  state.nativeFloats.money = 100;
  state.nativeSaveMaps.floats.money = 100;
  state.nativeSaveMaps.ints.waimenmax = 10;
  state.resources.stones = 100;
  assert.equal(gameApi.getNativeMainPeakUpgrade(state).canUpgrade, true);
  assert.deepEqual(gameApi.upgradeNativeMainPeak(state), {
    ok: true, key: 'work0lv', previousLevel: 0, level: 1, cost: 70n,
    balance: 30, refreshed: 'showhouselv(0)',
  });
  assert.equal(state.nativeSaveMaps.ints.work0lv, 1);
  assert.equal(state.nativeSaveMaps.floats.money, 30);
  assert.equal(state.nativeFloats.money, 30);
  assert.equal(state.resources.stones, 30);
  assert.equal(state.nativeSaveMaps.ints.waimenmax, 10,
    'the verified upgrade callback does not synthesize a separate waimenmax cap write');
  assert.equal(gameApi.getNativeMainPeakUpgrade(state).cost, 98n,
    'the refreshed level uses housecost(1) for the following upgrade');
  assert.equal(gameApi.getNativeMainPeakUpgrade(state).capacityContribution, 60);
  assert.equal(gameApi.getNativeMainPeakUpgrade(state).nextCapacityContribution, 120);

  const fresh = createGame('原生新局', { initialTraits: [] });
  const freshPreview = gameApi.getNativeMainPeakUpgrade(fresh);
  assert.equal(freshPreview.known, true,
    'the known-empty fresh native float map yields the native zero-money default');
  assert.equal(freshPreview.level, 0);
  assert.equal(freshPreview.balance, 0);
  assert.equal(freshPreview.canUpgrade, false);
  assert.equal(Object.hasOwn(fresh.nativeSaveMaps.ints, 'work0lv'), false,
    'root.startgame leaves the key absent instead of serializing an explicit zero');
  fresh.nativeFloats.money = 70;
  fresh.nativeSaveMaps.floats.money = 70;
  assert.equal(gameApi.upgradeNativeMainPeak(fresh).ok, true);
  assert.equal(fresh.nativeSaveMaps.ints.work0lv, 1,
    'the funded upgrade setter materializes the key after fresh startup');
  assert.equal(gameApi.getNativeMainPeakUpgrade(game()).known, false,
    'prototype-only games do not invent native upgrade balances');
});

test('native W3/W4 material lock flags and one-unit unlock transactions match pinned code flow', () => {
  const route = nativeWorkMaterialUnlockAnalysis.analysis;
  assert.deepEqual(route.unlock_transaction.accepted_categories, [3, 4]);
  assert.equal(route.unlock_transaction.minimum_balance, 1);
  assert.equal(route.unlock_transaction.debit, 1);
  assert.equal(route.lock_route.category_3.resource_key, 'grass{targetIndex}');
  assert.equal(route.lock_route.category_4.resource_key, 'rock{targetIndex}');
  assert.equal(route.direct_call_targets.float_set_item, '0xb3c234');
  assert.equal(route.direct_call_targets.bool_set_item, '0xb3b9c0');
  assert.equal(route.workunlock_table_relation.status, 'not-established',
    'the new transaction does not claim an unproven relationship to dns.workunlock');

  for (const [workType, targetIndex, key] of [[3, 5, 'grass5'], [4, 2, 'rock2']]) {
    const state = game();
    state.nativeSaveMaps = {
      flags: {},
      floats: { [key]: 1.5 },
      ints: {},
    };
    state.nativeFloats = { [key]: 1.5 };
    const before = getNativeWorkMaterialUnlock(state, workType, targetIndex);
    assert.deepEqual(before, {
      known: true, workType, targetIndex, key, unlocked: false, balance: 1.5, cost: 1, canUnlock: true,
    });
    assert.deepEqual(unlockNativeWorkMaterial(state, workType, targetIndex), {
      ok: true, key, workType, targetIndex, cost: 1, balance: 0.5, refreshedPage: 'showwork0',
    });
    assert.equal(state.nativeSaveMaps.flags[key], true);
    assert.equal(state.nativeFloats[key], 0.5);
    assert.equal(state.nativeSaveMaps.floats[key], 0.5,
      'the saved float map stays in sync even after a JSON reload separates object identities');
    assert.equal(getNativeWorkMaterialUnlock(state, workType, targetIndex).unlocked, true);
    assert.equal(unlockNativeWorkMaterial(state, workType, targetIndex).ok, false,
      'the original UI callback disappears after its saved bool flag turns true');
    assert.equal(state.nativeFloats[key], 0.5, 'repeated UI actions do not spend a second unit');
    const roundTripped = JSON.parse(JSON.stringify(state.nativeSaveMaps));
    assert.equal(roundTripped.flags[key], true);
    assert.equal(roundTripped.floats[key], 0.5);
  }

  const insufficient = game();
  insufficient.nativeSaveMaps = { flags: {}, floats: { grass1: 0.999 }, ints: {} };
  insufficient.nativeFloats = { grass1: 0.999 };
  assert.equal(getNativeWorkMaterialUnlock(insufficient, 3, 1).canUnlock, false);
  assert.equal(unlockNativeWorkMaterial(insufficient, 3, 1).ok, false);
  assert.equal(insufficient.nativeSaveMaps.flags.grass1, undefined);
  assert.equal(insufficient.nativeFloats.grass1, 0.999);

  assert.equal(getNativeWorkMaterialUnlock(game(), 3, 0).known, false,
    'without imported native bool and float maps, the prototype leaves the original lock state unknown');
  assert.equal(getNativeWorkMaterialUnlock(insufficient, 5, 0), null);
  assert.equal(getNativeWorkMaterialUnlock(insufficient, 4, 8), null);
});

test('native w2 count-control evidence distinguishes increment, decrement, and the separate b4 callback', () => {
  const handlers = nativeWorkCountControlCodeEvidence.handlers;
  const targetSlots = nativeWorkCountControlCodeEvidence.target_slot_iteration;
  const missingIntegerKey = nativeWorkCountControlCodeEvidence.missing_integer_key;
  assert.equal(missingIntegerKey.default_value, 0);
  assert.equal(missingIntegerKey.managed_getter, 'mydicint.get_Item(System.String)');
  assert.equal(missingIntegerKey.missing_key_branch_instruction, '0x00B2B3EC');
  assert.match(missingIntegerKey.semantics, /missing w2 key can be incremented from zero/);
  assert.equal(nativeWorkCountControlCodeEvidence.key_prefix.literal, 'w');
  assert.equal(handlers.decrement.address, '0xbee6cc');
  assert.equal(handlers.decrement.method, 'root.<showwork>b__1');
  assert.equal(handlers.increment.address, '0xbee988');
  assert.equal(handlers.increment.method, 'root.<showwork>b__2');
  assert.equal(handlers.target_slot_add.address, '0xbeed18');
  assert.equal(handlers.target_slot_add.method, 'root.<showwork>b__4');
  assert.match(handlers.target_slot_add.behavior, /increments work\{num\}1lv/);
  assert.equal(nativeWorkCountControlCodeEvidence.capacity.helper.formula,
    'ints.xianzhiwaimen = ints.waimen - ints.w2 - ints.w3 - ints.w4 - ints.w5 - ints.w6');
  assert.equal(nativeWorkCountControlCodeEvidence.capacity.per_category_gate.limit_multiplier, 30);
  assert.equal(nativeWorkCountControlCodeEvidence.capacity.per_category_gate.key, 'work{num}lv');
  assert.equal(targetSlots.method, 'root.showwork(System.Int32 num)');
  assert.equal(targetSlots.count_key_pattern, 'work{num}1lv');
  assert.equal(targetSlots.loop.condition, 'index < ints.work{num}1lv');
  assert.equal(targetSlots.loop.showworktar_entry, '0xbad054');
  assert.match(targetSlots.loop.interpretation, /work21lv sets how many numbered work2 target-roster slots/);
  assert.match(targetSlots.scope_limit, /does not prove a one-to-one mapping/);
  assert.equal(nativeWorkCountControlCodeEvidence.handlers.target_slot_add.cost_function, 'dns.officecost');
  assert.equal(nativeWorkCountControlCodeEvidence.handlers.target_slot_add.resource_key, 'rock0');
  assert.equal(nativeWorkCountControlCodeEvidence.handlers.target_slot_add.resource_update.callback_compares_balance_to_cost, false);
  assert.equal(nativeWorkCountControlAnalysis.verified_behavior.some((item) => item.includes('work{num}lv × dns.houselvup')), true);
  assert.equal(nativeWorkCountControlAnalysis.verified_behavior.some((item) => item.includes('showworktar(num, index)')), true);
  assert.equal(nativeWorkCountControlAnalysis.verified_behavior.some((item) => item.includes('b4 handler increments work{num}1lv')), true);
  assert.match(nativeWorkCountControlAnalysis.prototype_current.state, /work\{num\}1lv and nativeFloats\.rock0/);
  assert.match(nativeWorkCountControlAnalysis.prototype_current.limitations, /mapping from aggregate counts or numbered slots to named disciples/);
});

test('alchemy and forge progress stop without their native workshop heads', () => {
  const state = game();
  assignJob(state, 1, 'alchemy');
  assignJob(state, 2, 'forge');
  state.workforceCounts.alchemy = 1;
  state.workforceCounts.forge = 1;
  advanceSeason(state, () => 0.99);
  assert.equal(state.production.alchemy, 0);
  assert.equal(state.production.forge, 0);

  assert.equal(assignWorkManager(state, 'alchemy', 1), true);
  assert.equal(assignWorkManager(state, 'forge', 2), true);
  advanceSeason(state, () => 0.99);
  assert.equal(state.production.alchemy, 28);
  assert.equal(state.production.forge, 25);
});

test('imported W5 cwtime settles the saved slot speed, pill-input ledgers, progress reset, and output', () => {
  const state = game();
  const floats = {
    money: 100, moneyspeed: 0,
    grass0: 0, grass0speed: 0,
    rock0: 0, rock0speed: 0,
    dan0: 100, dan0speed: 100,
    dan1: 2, dan1speed: 0,
    work5tar0speed: 2.5,
    work5tar0time1: 8,
  };
  state.nativeSaveMaps = {
    flags: { work5build: true }, floats0: {}, floats, helps: {},
    ints: { work51lv: 1, work5tar0: 1, work5tar0lv: 0, w5: 0 },
    sf: {},
  };
  state.nativeFloats = floats;
  state.workforceCounts.alchemy = 0;

  const result = advanceSeason(state, () => 0.99);

  assert.equal(result.nativeWorkLedger.workshops.cwtime.alchemy.completedSlots, 1);
  assert.equal(floats.work5tar0time1, 0, 'cwtime resets completed progress instead of carrying excess');
  assert.equal(floats.dan0, 95, 'target 1 consumes dancost resource dan0 at dancost/worktime per xun');
  assert.equal(floats.dan0speed, 95, 'cwtime debits the matching item speed ledger too');
  assert.equal(floats.dan1, 3, 'one completed type-5 slot increments its selected dan output');
  assert.equal(state.resources.pillItems[0], 95);
  assert.equal(state.resources.pillItems[1], 3);
  assert.equal(state.resources.pills, Object.values(state.resources.pillItems).reduce((sum, count) => sum + count, 0));
  assert.equal(state.production.alchemy, 0, 'imported cwtime bypasses the unrelated prototype progress estimate');
});

test('imported W6 cwtime records the native p0 maker, gear ID, and event 11 payload', () => {
  const forgeEvidence = nativeWorkEquipmentCreationEvidence.cwtime_forge_completion;
  assert.equal(forgeEvidence.creator_call.address, '0x00B76BF0');
  assert.equal(forgeEvidence.maker_lookup.key_pattern.replace('{slot}', '0'), 'work6tar0p0');
  assert.deepEqual(forgeEvidence.post_creation.history_event.payload,
    [11, 'target roster slot index', 'created gear type', 'created gear level']);
  const state = game();
  const worktime = NATIVE_GAME_TABLES.worktime[6][2];
  const floats = {
    money: 100, moneyspeed: 0,
    grass0: 0, grass0speed: 0,
    rock0: 10000, rock0speed: 0,
    work6tar0speed: 2.5,
    work6tar0time2: worktime - 2.5,
  };
  state.nativeSaveMaps = {
    flags: { work6build: true }, floats0: {}, floats, helps: {},
    ints: { work61lv: 1, work6tar0: 2, work6tar0lv: 1, work6tar0p0: 42, w6: 0 },
    sf: {},
  };
  state.nativeFloats = floats;
  state.equipment.push({
    id: 3, nativeId: 20000, name: '既有武器', kind: EQUIPMENT_CATEGORIES[4].name, categoryId: 4, attack: 0, hp: 0,
  });
  state.nextEquipmentId = 4;
  const craftSeason = currentSeasonLabel(state);

  const result = advanceSeason(state, () => 0);
  const created = state.equipment.at(-1);

  assert.equal(result.nativeWorkLedger.workshops.cwtime.forge.completedSlots, 1);
  assert.equal(floats.work6tar0time2, 0, 'completed native progress resets without carrying excess');
  assert.equal(created.maker, 42, 'cwtime passes work6tar0p0 as createquip maker');
  assert.equal(created.nativeId, 20001, 'createquip starts IDs at level × 10000 and advances past category collisions');
  assert.equal(created.forgeLevel, 2);
  assert.equal(created.nativeOwner, -1, 'freshly forged gear is placed in stock');
  assert.deepEqual(state.nativeHistoryEvents.find(({ eventId }) => eventId === 11), {
    eventId: 11,
    workSlotIndex: 0,
    equipmentCategoryId: 4,
    equipmentLevel: 2,
    payload: [11, 0, 4, 2],
    season: craftSeason,
  });
  assert.equal(isValidGameSave(state), true);
});

test('imported W6 cwtime reports completed progress separately from unknown equipment RNG output', () => {
  const state = game();
  state.disciples = [];
  const worktime = NATIVE_GAME_TABLES.worktime[6][2];
  const floats = {
    money: 100, moneyspeed: 0,
    rock0: 10000, rock0speed: 0,
    work6tar0speed: 2.5,
    work6tar0time2: worktime - 2.5,
  };
  state.nativeSaveMaps = {
    // root.cwtime returns before the slot loop unless work6build is set.
    flags: { work6build: true }, floats0: {}, floats, helps: {},
    ints: { work61lv: 1, work6tar0: 2, work6tar0lv: 1, work6tar0p0: 42, w6: 0 },
    sf: {},
  };
  state.nativeFloats = floats;
  const equipmentCount = state.equipment.length;

  const result = advanceSeason(state, () => Number.NaN);
  const settlement = result.nativeWorkLedger.workshops.cwtime.forge;
  const [slot] = settlement.slots;

  assert.equal(settlement.completedSlots, 1, 'the known progress threshold still completes');
  assert.equal(floats.work6tar0time2, 0, 'native completion resets progress without carrying excess');
  assert.equal(state.equipment.length, equipmentCount, 'unknown RNG does not fabricate equipment');
  assert.equal(slot.completed, true);
  assert.equal(slot.outputEstimated, false, 'an unknown item is not presented as a generated estimate');
  assert.equal(slot.outputStatus, 'unknown-rng', 'the creator failure is preserved in the settlement result');
  assert.equal(typeof slot.outputReason, 'string');
});

test('imported W5/W6 cwtime treats a missing saved speed key as native zero', () => {
  const scenarios = [
    {
      jobId: 'alchemy',
      workType: 5,
      targetId: 1,
      slotCountKey: 'work51lv',
      targetKey: 'work5tar0',
      speedKey: 'work5tar0speed',
      progressKey: 'work5tar0time1',
      makerKey: null,
    },
    {
      jobId: 'forge',
      workType: 6,
      targetId: 2,
      slotCountKey: 'work61lv',
      targetKey: 'work6tar0',
      speedKey: 'work6tar0speed',
      progressKey: 'work6tar0time2',
      makerKey: 'work6tar0p0',
    },
  ];

  for (const scenario of scenarios) {
    const state = game();
    const progress = NATIVE_GAME_TABLES.worktime[scenario.workType][scenario.targetId] - 0.25;
    const floats = {
      money: 100, moneyspeed: 0,
      grass0: 1000, grass0speed: 0,
      rock0: 10000, rock0speed: 0,
      dan0: 100, dan0speed: 0,
      dan1: 2, dan1speed: 0,
      [scenario.progressKey]: progress,
    };
    const ints = {
      [scenario.slotCountKey]: 1,
      [scenario.targetKey]: scenario.targetId,
      [`work${scenario.workType}tar0lv`]: 0,
      [scenario.workType === 5 ? 'w5' : 'w6']: 0,
      ...(scenario.makerKey ? { [scenario.makerKey]: 42 } : {}),
    };
    state.nativeSaveMaps = {
      flags: { [`work${scenario.workType}build`]: true }, floats0: {}, floats, helps: {}, ints, sf: {},
    };
    state.nativeFloats = floats;
    state.workforceCounts[scenario.jobId] = 0;
    const equipmentCount = state.equipment.length;

    const result = advanceSeason(state, () => 0);
    const settlement = result.nativeWorkLedger.workshops.cwtime[scenario.jobId];

    assert.equal(Object.hasOwn(floats, scenario.speedKey), false,
      `${scenario.speedKey} remains absent; cwtime must not recalculate it`);
    assert.equal(floats[scenario.progressKey], progress,
      `${scenario.progressKey} does not advance from an absent speed key`);
    assert.equal(settlement.completedSlots, 0);
    if (scenario.workType === 5) assert.equal(floats.dan1, 2, 'missing speed cannot create a pill');
    else assert.equal(state.equipment.length, equipmentCount, 'missing speed cannot create gear');
  }
});

test('imported W3/W4 cwtime settles target resources and per-slot progress', () => {
  const scenarios = [
    {
      workType: 3, jobId: 'herbs', targetId: 3, prefix: 'grass', resourceId: 5,
      balance: 1.25, speedBalance: 0.5,
    },
    {
      workType: 4, jobId: 'mining', targetId: 4, prefix: 'rock', resourceId: 14,
      balance: 2.5, speedBalance: 0.75,
    },
  ];

  for (const scenario of scenarios) {
    const state = game();
    state.disciples = [];
    state.workforceCounts = { herbs: 0, mining: 0, alchemy: 0, forge: 0 };
    const worktime = Math.fround(NATIVE_GAME_TABLES.worktime[scenario.workType][scenario.targetId]);
    const rate = Math.fround(worktime / 2);
    const output = Math.fround(worktime * rate);
    const targetKey = `work${scenario.workType}tar0`;
    const rateKey = `${targetKey}speed`;
    const progressKey = `${targetKey}time${scenario.targetId}`;
    const balanceKey = `${scenario.prefix}${scenario.targetId}`;
    const speedBalanceKey = `${balanceKey}speed`;
    const floats = {
      money: 0, moneyspeed: 0, people: 0, peoplespeed: 0,
      grass0: 0, grass0speed: 0, rock0: 0, rock0speed: 0,
      [balanceKey]: scenario.balance,
      [speedBalanceKey]: scenario.speedBalance,
      [rateKey]: rate,
      [progressKey]: 0,
    };
    const savedFloats = { ...floats };
    state.nativeFloats = floats;
    state.nativeSaveMaps = {
      ints: {
        w3: 0, w4: 0,
        [`work${scenario.workType}1lv`]: 1,
        [targetKey]: scenario.targetId,
      },
      flags: {
        [`work${scenario.workType}build`]: true,
        [`${targetKey}speed`]: true,
      },
      floats: savedFloats,
      sf: {},
    };

    const result = advanceSeason(state, () => 0.99);
    const settlement = result.nativeWorkLedger.cwtime[scenario.jobId];

    assert.equal(settlement.applied, true);
    assert.equal(settlement.activeSlots, 1);
    assert.equal(settlement.completedSlots, 0);
    assert.equal(floats[balanceKey], scenario.balance + output);
    assert.equal(floats[speedBalanceKey], scenario.speedBalance + output);
    assert.equal(floats[progressKey], rate);
    assert.equal(savedFloats[balanceKey], floats[balanceKey]);
    assert.equal(savedFloats[speedBalanceKey], floats[speedBalanceKey]);
    assert.equal(savedFloats[progressKey], rate);
    assert.equal(state.resources.nativeItems[scenario.resourceId], floats[balanceKey]);
    assert.equal(settlement.slots[0].targetOutput, output);
  }
});

test('imported W3/W4 cwtime respects boolean gates and reads a missing speed as zero', () => {
  const scenarios = [
    { workType: 3, jobId: 'herbs', flags: { work3build: false, work3tar0speed: true }, reason: 'native-work3build-disabled' },
    { workType: 3, jobId: 'herbs', flags: { work3tar0speed: true }, reason: 'native-work3build-disabled' },
    { workType: 4, jobId: 'mining', flags: { work4build: true, work4tar0speed: false }, reason: 'native-slot-speed-disabled' },
    { workType: 4, jobId: 'mining', flags: { work4build: true }, reason: 'native-slot-speed-disabled' },
    { workType: 3, jobId: 'herbs', flags: { work3build: true, work3tar0speed: true }, reason: 'missing-speed' },
  ];

  for (const scenario of scenarios) {
    const state = game();
    state.disciples = [];
    state.workforceCounts = { herbs: 0, mining: 0, alchemy: 0, forge: 0 };
    const targetKey = `work${scenario.workType}tar0`;
    const progressKey = `${targetKey}time0`;
    const resourcePrefix = scenario.workType === 3 ? 'grass' : 'rock';
    const rateKey = `${targetKey}speed`;
    const floats = {
      money: 0, moneyspeed: 0, people: 0, peoplespeed: 0,
      grass0: 0, grass0speed: 0, rock0: 0, rock0speed: 0,
      [`${resourcePrefix}0`]: 4,
      [`${resourcePrefix}0speed`]: 2,
      [progressKey]: 0.025,
    };
    if (scenario.reason !== 'missing-speed') floats[rateKey] = 0.05;
    state.nativeFloats = floats;
    state.nativeSaveMaps = {
      ints: { w3: 0, w4: 0, [`work${scenario.workType}1lv`]: 1, [targetKey]: 0 },
      flags: scenario.flags,
      floats: { ...floats },
      sf: {},
    };

    const result = advanceSeason(state, () => 0.99);
    const settlement = result.nativeWorkLedger.cwtime[scenario.jobId];

    assert.equal(settlement.applied, true);
    if (scenario.reason === 'native-work3build-disabled'
      || scenario.reason === 'native-work4build-disabled') {
      assert.equal(settlement.reason, scenario.reason);
    } else {
      assert.equal(settlement.completedSlots, 0);
      assert.equal(settlement.slots[0].status,
        scenario.reason === 'missing-speed' ? 'progressing' : scenario.reason);
    }
    assert.equal(floats[`${resourcePrefix}0`], 4);
    assert.equal(floats[`${resourcePrefix}0speed`], 2);
    assert.equal(floats[progressKey], 0.025);
    if (scenario.reason === 'missing-speed') {
      assert.equal(settlement.slots[0].rate, 0);
      assert.equal(Object.hasOwn(floats, rateKey), false,
        'cwtime reads the missing rate as zero without manufacturing the saved speed key');
    }
  }
});

test('W3 cwtime target output is available to same-xun W5 affordability', () => {
  const state = game();
  state.disciples = [];
  state.workforceCounts = { herbs: 0, mining: 0, alchemy: 1, forge: 0 };
  const floats = {
    money: 0, moneyspeed: 0, people: 0, peoplespeed: 0,
    grass0: 0, grass0speed: 0, rock0: 0, rock0speed: 0,
    dan0: 0, dan0speed: 0,
    work3tar0speed: 1,
    work3tar0time0: 0,
  };
  state.nativeFloats = floats;
  state.nativeSaveMaps = {
    ints: { w3: 0, w4: 0, work31lv: 1, work3tar0: 0 },
    flags: { work3build: true, work3tar0speed: true },
    floats: { ...floats },
    sf: {},
  };

  const result = advanceSeason(state, () => 0.99);

  assert.equal(result.nativeWorkLedger.cwtime.herbs.completedSlots, 1);
  assert.equal(result.nativeWorkLedger.workshops.deltas.alchemy.affordableCount, 1);
  assert.equal(floats.grass0, Math.fround(NATIVE_GAME_TABLES.worktime[3][0])
    - result.nativeWorkLedger.workshops.deltas.alchemy.inputDebit);
});

test('workshop target changes preserve separate unfinished progress', () => {
  const state = game();
  state.disciples[0].realm = 1;
  assignJob(state, 2, 'forge');
  state.disciples[1].realm = 3;
  state.disciples[1].layer = 0;
  assignWorkManager(state, 'forge', 2, 3);
  setProductionTarget(state, 'alchemy', 1);
  state.production.alchemy = 63;
  state.productionByTarget.alchemy['1'] = 63;
  state.production.forge = 47;
  state.productionByTarget.forge['0'] = 47;

  const pillTarget = setProductionTarget(state, 'alchemy', 2);
  const forgeTarget = setProductionTarget(state, 'forge', 3);
  assert.equal(pillTarget.ok, true);
  assert.equal(pillTarget.progress, 0);
  assert.equal(forgeTarget.ok, true);
  assert.equal(forgeTarget.progress, 0);
  assert.equal(setProductionTarget(state, 'alchemy', 999).ok, false);

  state.production.alchemy = 28;
  state.production.forge = 25;
  assert.equal(setProductionTarget(state, 'alchemy', 1).progress, 63);
  assert.equal(setProductionTarget(state, 'forge', 0).progress, 47);
  assert.deepEqual(state.productionByTarget.alchemy, { 0: 0, 1: 63, 2: 28 });
  assert.deepEqual(state.productionByTarget.forge, { 0: 47, 3: 25 });
  assert.equal(isValidGameSave(state), true);
});

test('native workshop xun input uses dancost/equipcost divided by the selected worktime', () => {
  assert.deepEqual(getProductionXunCosts('alchemy', 0), {
    jobId: 'alchemy', targetId: 0, workType: 5, worktime: 3,
    costs: [{ resourceId: 0, amount: 1 }],
  });
  assert.deepEqual(getProductionXunCosts('alchemy', 2), {
    jobId: 'alchemy', targetId: 2, workType: 5, worktime: 30,
    costs: [{ resourceId: 0, amount: 5 }, { resourceId: 1, amount: Math.fround(3 / 30) }],
  });
  assert.deepEqual(getProductionXunCosts('forge', 2), {
    jobId: 'forge', targetId: 2, workType: 6, worktime: 1200,
    costs: [
      { resourceId: 0, amount: Math.fround(2100 / 1200) },
      { resourceId: 1, amount: Math.fround(180 / 1200) },
      { resourceId: 2, amount: Math.fround(18 / 1200) },
    ],
  });
  assert.equal(getProductionXunCosts('alchemy', 99), null);
  assert.equal(getProductionXunCosts('forge', 99), null);
});

test('automatic workshops consume native per-xun inputs and pause or reduce staffing when materials run short', () => {
  const state = game();
  for (const person of state.disciples) person.job = 'alchemy';
  state.workforceCounts.alchemy = 4;
  assignWorkManager(state, 'alchemy', state.disciples[0].id);
  state.resources.stones = 2;

  advanceSeason(state, () => 0.99);

  assert.equal(state.resources.stones, 0, 'only two of four work slots can afford one stone each');
  assert.equal(state.production.alchemy, 56, 'only the two affordable slots add estimated work progress');
  assert.equal(pillInventoryCount(state, 0), 0);

  state.resources.stones = 0;
  const pausedProgress = state.production.alchemy;
  advanceSeason(state, () => 0.99);
  assert.equal(state.resources.stones, 0);
  assert.equal(state.production.alchemy, pausedProgress);
});

test('automatic workshop affordability does not round a just-short xun balance up', () => {
  const state = game();
  for (const person of state.disciples) person.job = null;
  state.disciples[0].job = 'alchemy';
  state.workforceCounts = { herbs: 0, mining: 0, guard: 0, alchemy: 1, forge: 0 };
  assignWorkManager(state, 'alchemy', state.disciples[0].id);
  state.resources.stones = 0.999999;

  advanceSeason(state, () => 0.99);

  assert.equal(state.resources.stones, 0.999999,
    'less than the exact one-stone per-xun price must not be debited');
  assert.equal(state.production.alchemy, 0,
    'an underfunded workshop slot must not gain estimated production progress');
  assert.equal(pillInventoryCount(state, 0), 0);
});

test('retained native balances do not receive prototype workshop costs without native W5 slots', () => {
  const state = game();
  for (const person of state.disciples) person.job = null;
  state.disciples[0].job = 'alchemy';
  state.workforceCounts = { herbs: 0, mining: 0, guard: 0, alchemy: 1, forge: 0 };
  state.nativeWorkRosterCounts = {};
  state.nativeFloats = null;
  state.nativeSaveMaps = { ints: { w5: 1 }, floats: { money: 100 }, flags: {} };
  state.disciples[2].nativeLevelL = 1;
  state.resources.stones = 0;
  assignWorkManager(state, 'alchemy', state.disciples[0].id);

  const result = advanceSeason(state, () => 0.99);

  const guestMaintenance = result.nativeCdayMoneyMaintenance.find(({ personId }) => personId === 3);
  assert.equal(state.nativeSaveMaps.ints.work51lv, undefined,
    'the generic manager role does not create a native W5 target slot');
  assert.equal(result.nativeWorkLedger.workshops.cwtime.alchemy.activeSlots, 0);
  assert.equal(guestMaintenance.balance, 100,
    'without a saved work51lv target slot, native cwtime does not charge a prototype recipe');
  assert.equal(state.nativeSaveMaps.floats.money, 99,
    'only the later native guest-maintenance fee is charged');
  assert.equal(state.nativeFloats.money, 99);
  assert.equal(state.resources.stones, 99);
  assert.equal(state.production.alchemy, 0,
    'a local manager assignment does not invent saved native W5 target progress');
});

test('automatic workshop completion follows the selected pill and equipment target', () => {
  const state = game();
  state.disciples[0].realm = 1;
  assignJob(state, 1, 'alchemy');
  state.workforceCounts.alchemy = 1;
  assignWorkManager(state, 'alchemy', 1, 2);
  state.disciples[1].realm = 1;
  assignJob(state, 2, 'forge');
  state.workforceCounts.forge = 1;
  assignWorkManager(state, 'forge', 2, 1);
  setProductionTarget(state, 'alchemy', 2);
  setProductionTarget(state, 'forge', 1);
  // Both targets debit this shared resource. Their float32 per-xun costs
  // sum to slightly more than the decimal display value 0.16.
  state.resources.nativeItems[1] = 0.17;
  state.production.alchemy = 99;
  state.productionByTarget.alchemy['2'] = 99;
  state.production.forge = 99;
  state.productionByTarget.forge['1'] = 99;
  const initialFoundationPills = pillInventoryCount(state, 1);

  advanceSeason(state, () => 0.25);

  assert.equal(pillInventoryCount(state, 2), 1);
  assert.equal(pillInventoryCount(state, 1), initialFoundationPills);
  assert.equal(state.equipment.at(-1).forgeLevel, 1);
  assert.equal(state.productionByTarget.alchemy['2'], state.production.alchemy);
  assert.equal(state.productionByTarget.forge['1'], state.production.forge);
});

test('native workshop target realm gates use the sect master and forge head', () => {
  const state = game();
  assert.equal(getProductionTargetRequirement('alchemy', 10), 7);
  assert.equal(getProductionTargetRequirement('forge', 7), 7);
  assert.equal(getProductionTargetUnlock(state, 'alchemy', 1).unlocked, false);
  assert.equal(getProductionTargetUnlock(state, 'alchemy', 1).controller, '掌門');
  assert.equal(setProductionTarget(state, 'alchemy', 1).ok, false);
  assert.equal(setProductionTarget(state, 'alchemy', 0).ok, true);

  state.disciples[0].realm = 1;
  assert.equal(setProductionTarget(state, 'alchemy', 2).ok, true);
  assignJob(state, 2, 'forge');
  assert.equal(getProductionTargetUnlock(state, 'forge', 1).unlocked, false);
  assert.equal(getProductionTargetUnlock(state, 'forge', 1).controller, '樓主');
  assert.equal(setProductionTarget(state, 'forge', 1).ok, false);
  assert.equal(assignWorkManager(state, 'forge', 2, 1), true);
  assert.equal(setProductionTarget(state, 'forge', 1).ok, false, 'realm-0 forge head cannot unlock tier 1');
  state.disciples[1].realm = 1;
  assert.equal(setProductionTarget(state, 'forge', 1).ok, true);
  const forgeHead = state.disciples[1];
  const sectMaster = state.disciples[0];
  for (const [jobId, controller, thresholds] of [
    ['alchemy', sectMaster, NATIVE_GAME_TABLES.worklock[5]],
    ['forge', forgeHead, NATIVE_GAME_TABLES.worklock[6]],
  ]) {
    for (let targetId = 0; targetId < thresholds.length; targetId += 1) {
      if (jobId === 'forge') assert.equal(assignWorkManager(state, 'forge', controller.id, targetId), true);
      for (let realm = 0; realm < REALMS.length; realm += 1) {
        controller.realm = realm;
        controller.layer = 0;
        assert.equal(
          getProductionTargetUnlock(state, jobId, targetId).unlocked,
          realm >= thresholds[targetId],
          `${jobId} target ${targetId} should require realm ${thresholds[targetId]}`,
        );
      }
    }
  }
  assert.equal(isValidGameSave(state), true);
});

test('locked workshop targets pause progress and resume at the native realm threshold', () => {
  const state = game();
  assignJob(state, 1, 'alchemy');
  state.workforceCounts.alchemy = 1;
  assignWorkManager(state, 'alchemy', 1, 1);
  state.productionTargets.alchemy = 1;
  state.productionByTarget.alchemy = { 1: 0 };
  advanceSeason(state, () => 0.99);
  assert.equal(state.production.alchemy, 0);
  state.disciples[0].realm = 1;
  advanceSeason(state, () => 0.99);
  assert.equal(state.production.alchemy, 28);
});

test('season assignment produces resources and slowly restores force only below 60 percent', () => {
  const state = game();
  assignJob(state, 1, 'herbs');
  assignJob(state, 2, 'mining');
  assignJob(state, 3, 'guard');
  assignJob(state, 4, 'alchemy');
  state.disciples[2].nativeLevelL = 1;
  state.disciples[2].nativeLevelL = 1;
  state.workforceCounts.alchemy = 1;
  assignWorkManager(state, 'herbs', 1);
  assignWorkManager(state, 'mining', 2);
  assignWorkManager(state, 'alchemy', 4);
  const forger = structuredClone(state.disciples[3]);
  forger.id = state.nextDiscipleId++;
  state.disciples.push(forger);
  assignJob(state, forger.id, 'forge');
  state.workforceCounts.forge = 1;
  assignWorkManager(state, 'forge', forger.id);
  state.disciples[1].injury = 1;
  state.disciples[1].attack = 19;
  state.disciples[1].maxAttack = 32;
  state.disciples[1].hp = 91;
  const previousExp = state.disciples[0].exp;

  const result = advanceSeason(state, () => 0.99);

  assert.deepEqual(result.production, { herbs: 4, ore: 3, guard: 5 });
  assert.equal(state.resources.herbs, 32);
  assert.equal(state.resources.ore, 21);
  assert.equal(state.resources.stones, 157,
    'guard has native _job -1 and pays the realm-1 lv_money fee after workshop inputs and guard income');
  assert.equal(state.resources.protectedPeople, 65);
  assert.equal(state.production.alchemy, 28);
  assert.equal(state.production.forge, 25);
  assert.ok(state.disciples[0].exp > previousExp);
  assert.equal(state.disciples[1].injury, 1);
  assert.equal(state.disciples[1].attack, 20, 'the native minimum daily recovery stops once force reaches 60%');
  assert.equal(state.disciples[1].hp, 91, 'legacy HP is no longer used for native injury recovery');
  assert.equal(state.season, 0);
  assert.equal(state.year, 1);
  assert.equal(state.month, 1);
  assert.equal(state.xun, 2);
});

test('live or retained native float ledgers do not receive estimated guard income', () => {
  for (const ledgerState of ['live', 'retained']) {
    const state = createGame('原生帳本測試', { initialTraits: [] });
    assert.deepEqual(state.nativeSaveMaps.floats, {});
    if (ledgerState === 'retained') state.nativeFloats = null;
    else assert.deepEqual(state.nativeFloats, {});
    assert.equal(assignJob(state, 0, 'guard'), true);
    assert.equal(state.disciples[0].nativeJob, -1);

    const result = advanceSeason(state, () => 0.99);

    assert.equal(result.production.guard, 0,
      'prototype guard income is not reported as native production');
    assert.equal(state.resources.stones, 0);
    assert.equal(state.resources.protectedPeople, 0);
    assert.equal(state.nativeFloats.money, undefined,
      'no synthetic guard income is written to the native money map');
    const expectedPeopleKey = 0;
    assert.equal(state.nativeFloats.people, expectedPeopleKey,
      'estimated guard income does not create or increase the native people key');
    assert.equal(state.nativeSaveMaps.floats.money, undefined);
    assert.equal(state.nativeSaveMaps.floats.people, expectedPeopleKey);
  }
});

test('native date mapping advances three xun per month and 36 xun per year; prototype groups four seasons', () => {
  const state = game();
  const nativeDate = nativeCalendarEvidence.native_date_mapping;
  assert.equal(nativeDate.counter.key, 'time');
  assert.equal(nativeDate.counter.advance, 'root.addday increments the integer value by exactly one per call');
  assert.equal(nativeDate.year.formula, 'floor(time / 36) + 1');
  assert.equal(nativeDate.month.formula, 'floor((time mod 36) / 3) + 1');
  assert.equal(nativeDate.xun.formula, '(time mod 36) mod 3');
  assert.equal(nativeDate.initial_time.value, 0);
  assert.equal(nativeDate.event12_year_cache_order.status, 'confirmed-static-call-order-and-startup-refresh');
  assert.equal(nativeDate.event12_year_cache_order.first_fresh_game_event_cache_value, 1);
  assert.equal(nativeDate.event12_year_cache_order.first_loaded_game_event_cache_formula, 'floor(loaded_time / 36) + 1');
  assert.equal(nativeInitialTimeEvidence.first_processed_event12_year_cache.fresh_game_native_year_cache, 1);
  assert.equal(nativeInitialTimeEvidence.time_key.initial_value, NATIVE_INITIAL_TIME_ASSUMPTION);
  assert.equal(nativeInitialTimeEvidence.time_key.confidence, 'derived-for-startgame9-and-newgame-paths-through-startgame');
  assert.equal(nativeInitialTimeEvidence.startup_paths.startgame9.calls_varinit_before_startgame, true);
  assert.equal(nativeInitialTimeEvidence.startup_paths.newgame.startgame_calls_varinit, true);
  assert.equal(state.seasonCount, NATIVE_INITIAL_TIME_ASSUMPTION);
  assert.deepEqual(nativeDate.localized_date_labels, {
    date0: '第', date1: '年', date2: '月', date3: '上旬', date4: '中旬', date5: '下旬',
  });
  assert.equal(NATIVE_XUNS_PER_YEAR, 36);
  assert.equal(NATIVE_AGE_TICKS_PER_YEAR, 36, 'the person age counter has separate evidence for the same numeric cadence');
  assert.equal(currentSeasonLabel(state), '第 1 年 1 月上旬');

  advanceSeason(state, () => 0.99);
  assert.equal(currentSeasonLabel(state), '第 1 年 1 月中旬');
  advanceSeason(state, () => 0.99);
  advanceSeason(state, () => 0.99);
  assert.equal(currentSeasonLabel(state), '第 1 年 2 月上旬');

  for (let tick = 3; tick < 9; tick += 1) advanceSeason(state, () => 0.99);
  assert.equal(currentSeasonLabel(state), '第 1 年 4 月上旬');
  assert.equal(state.season, 1, 'the prototype groups months 1–3 as spring; root.redate does not establish a native season field');

  for (let tick = 9; tick < 36; tick += 1) advanceSeason(state, () => 0.99);
  assert.equal(currentSeasonLabel(state), '第 2 年 1 月上旬');
  assert.equal(state.season, 0);
});

test('advanceSeason applies the saved native annual outer-disciple rate on the 36th xun and caps capacity', () => {
  const state = game();
  state.seasonCount = NATIVE_XUNS_PER_YEAR - 1;
  state.year = 1;
  state.month = 12;
  state.xun = 3;
  state.nativeSaveMaps = {
    ints: { time: 35, waimen: 98, waimenmax: 10, waimenspeed: 3, work0lv: 1, work2lv: 1 },
    floats: { people: 2_500 },
  };
  state.nativeFloats = state.nativeSaveMaps.floats;

  const result = advanceSeason(state, () => 0.99);

  assert.deepEqual(result.nativeWaimenRecruitment, {
    status: 'applied', incrementedTime: 36, rate: 3, current: 98, capacity: 100, next: 100,
  });
  assert.equal(state.nativeSaveMaps.ints.waimenmax, 100,
    'advanceSeason refreshes the saved cap from work levels before the annual adday clamp');
  assert.equal(state.nativeSaveMaps.ints.waimen, 100,
    'root.adday adds the computed rate and clamps the integer outer pool at waimenmax');
  assert.equal(state.nativeSaveMaps.ints.waimenspeed, 0,
    'showlrect0 recalculates the next annual rate after adday fills the outer capacity');
  assert.equal(state.nativeSaveMaps.ints.time, 36);
});

test('native automatic recovery uses one addday pass per xun, its float32 rate, and the age gate', () => {
  const state = game();
  const person = state.disciples[0];
  person.onevent = true;
  person.tags = [];
  person.attack = 0;
  person.maxAttack = 6000;

  assert.equal(NATIVE_AGE_TICKS_PER_YEAR, 36);
  assert.equal(nativeDailyRecoveryAmount(60000), 10);
  assert.equal(nativeMaximumAgeForDisciple(person), 100);
  advanceSeason(state, () => 0.99);
  assert.equal(person.attack, 1, 'maxAttack 6000 recovers one point per native addday pass');

  person.attack = 3599;
  advanceSeason(state, () => 0.99);
  assert.equal(person.attack, 3600, 'the native minimum recovery reaches the 60% threshold');

  person.age = 100;
  person.attack = 0;
  advanceSeason(state, () => 0.99);
  assert.equal(person.attack, 0, 'recovery is skipped at the native maximum age');

  person.agedrug = 1;
  advanceSeason(state, () => 0.99);
  assert.equal(person.attack, 1, 'agedrug extends the native age limit by 100 years');

  person.age = 299;
  person.agedrug = 0;
  person.tags.push(17);
  assert.equal(nativeMaximumAgeForDisciple(person), 300, 'native trait 17 extends maximum age by 200 years');
  advanceSeason(state, () => 0.99);
  assert.equal(person.attack, 2);
});

test('native age cap and attack recovery stay unknown when the tag list is incomplete', () => {
  const state = game();
  const person = state.disciples[0];
  person.onevent = true;
  person.tags = [];
  person.nativeTagsKnown = false;
  person.age = 100;
  person.attack = 0;
  person.maxAttack = 6000;

  assert.equal(nativeMaximumAgeForDisciple(person), null);
  assert.equal(gameApi.calculateNativeMaxAttack(person, state.rootEffect), null,
    'tag-dependent maximum attack remains unresolved instead of treating unknown tags as absent');
  assert.equal(gameApi.recoverNativeAttackForXun(person, person.maxAttack), null);
  assert.equal(person.attack, 0, 'unknown tag 17 must not be treated as absent when applying recovery');

  const result = advanceSeason(state, () => 0.99);
  assert.deepEqual(result.nativeAgeRecoveryUnknowns, [{
    personId: person.id,
    personName: person.name,
    reason: 'native-tag-list-incomplete',
  }]);
});

test('native age progression and recovery do not replace unknown age with 18', () => {
  const state = game();
  const person = state.disciples[0];
  person.onevent = true;
  Object.assign(person, { age: 40, nativeAgeKnown: false, agecount: 1, tags: [], attack: 0, maxAttack: 6000 });

  assert.equal(nativeGameApi.advanceNativeAgeForXun(person), false);
  assert.equal(person.age, 40, 'a saved numeric placeholder marked unknown is not incremented');
  assert.equal(person.agecount, NATIVE_AGE_TICKS_PER_YEAR,
    'the known counter still advances to the next annual boundary');
  assert.equal(gameApi.recoverNativeAttackForXun(person, person.maxAttack), null,
    'recovery stays unresolved when the age gate cannot be evaluated');

  person.agecount = 1;
  const result = advanceSeason(state, () => 0.99);
  assert.equal(person.age, 40);
  assert.equal(person.agecount, NATIVE_AGE_TICKS_PER_YEAR,
    'the native age counter advances before an unresolved later event gate returns');
  assert.equal(person.attack, 0);
  assert.deepEqual(result.nativeAgeRecoveryUnknowns, [{
    personId: person.id,
    personName: person.name,
    reason: 'native-age-unknown',
  }]);

  const missingAgePerson = game().disciples[0];
  Object.assign(missingAgePerson, { agecount: 1, alive: true });
  delete missingAgePerson.age;
  assert.equal(nativeGameApi.advanceNativeAgeForXun(missingAgePerson), false);
  assert.equal(Object.hasOwn(missingAgePerson, 'age'), false,
    'a missing age remains missing at the annual boundary');
});

test('an imported save with unavailable account drug stock does not report or consume it as zero', () => {
  const state = game();
  const person = state.disciples[0];
  state.resources.nativeDrugInventoryKnown = false;
  state.resources.drugs[gameApi.NATIVE_LONGEVITY_PILL_INDEX] = 2;
  const prior = { age: person.age, ageDrug: person.agedrug, feel: person.feel, histories: person.nativeHistoryEvents.length };

  assert.equal(gameApi.getNativeDrugCount(state, gameApi.NATIVE_LONGEVITY_PILL_INDEX), 2,
    'the retained numeric placeholder is not discarded');
  assert.equal(gameApi.isNativeDrugInventoryKnown(state), false);
  assert.equal(gameApi.useLongevityPill(state, person.id).status, 'unknown-inventory');
  assert.equal(state.resources.drugs[gameApi.NATIVE_LONGEVITY_PILL_INDEX], 2);
  assert.deepEqual({ age: person.age, ageDrug: person.agedrug, feel: person.feel, histories: person.nativeHistoryEvents.length }, prior);

  person.alive = false;
  assert.equal(gameApi.reviveSectMasterWithLongevityPill(state, person.id).status, 'unknown-inventory');
  assert.equal(state.resources.drugs[gameApi.NATIVE_LONGEVITY_PILL_INDEX], 2);
  assert.equal(person.alive, false);

  const legacyImported = game();
  legacyImported.nativeImportMetadata = { sourceBuild: '1.368' };
  delete legacyImported.resources.nativeDrugInventoryKnown;
  assert.equal(gameApi.isNativeDrugInventoryKnown(legacyImported), false,
    'older native-import saves without the marker remain unknown');
});

test('native longevity pill consumes stock, adds 100 years, and records personal and sect event 93', () => {
  const state = game();
  const person = state.disciples[0];
  person.tags = [];
  person.age = 100;
  person.nativeOnChange = false;
  person.attack = 12;
  person.maxAttack = 90;
  person.injury = 1;
  state.resources.drugs[gameApi.NATIVE_LONGEVITY_PILL_INDEX] = 1;
  const ageLimitBefore = nativeMaximumAgeForDisciple(person);

  const result = gameApi.useLongevityPill(state, person.id);

  assert.equal(result.ok, true);
  assert.equal(person.age, 100, 'the item extends the age limit without changing current age');
  assert.equal(person.agedrug, 1);
  assert.equal(person.feel, 100, 'the native useitem2 continuation adds 100 feel');
  assert.equal(person.nativeOnChange, true, 'native setters mark the disciple as changed');
  assert.equal(person.attack, 90, 'the native useitem2 continuation restores atk to atkmax');
  assert.equal(person.injury, 0, 'full native force restoration clears the prototype injury marker');
  assert.equal(nativeMaximumAgeForDisciple(person), ageLimitBefore + 100);
  assert.equal(state.resources.drugs[gameApi.NATIVE_LONGEVITY_PILL_INDEX], 0);
  assert.equal(Object.hasOwn(state.resources, 'longevityPills'), false);
  assert.deepEqual(person.nativeHistoryEvents.at(-1), {
    eventId: 93,
    payload: [93],
    payloadOffset: 1,
    nativeInputPayload: [state.nativeYearCache, 93],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: currentSeasonLabel(state),
    nativeYear: state.nativeYearCache,
    nativeYearKnown: true,
  }, 'person.addhistory captures root.ints["year"] into the history payload');
  assert.deepEqual(state.nativeHistoryEvents.at(-1), {
    eventId: 93,
    relatedPersonId: person.id,
    payload: [93, person.id],
    season: currentSeasonLabel(state),
    nativeYear: state.nativeYearCache,
    nativeYearKnown: true,
  });
  assert.equal(isValidGameSave(state), true);

  const invalidYear = structuredClone(state);
  invalidYear.nativeHistoryEvents.at(-1).nativeYear = 1.5;
  assert.equal(isValidGameSave(invalidYear), false, 'captured native years must remain signed Int32 values');

  const invalidPersonalInput = structuredClone(state);
  invalidPersonalInput.disciples[0].nativeHistoryEvents.at(-1).nativeInputPayload[0] += 1;
  assert.equal(isValidGameSave(invalidPersonalInput), false,
    'personal event-93 formatter input must retain the captured year and event code');

  const empty = game();
  const before = JSON.stringify(empty);
  assert.equal(gameApi.useLongevityPill(empty, empty.disciples[0].id).ok, false);
  assert.equal(JSON.stringify(empty), before, 'zero native stock is rejected atomically');
  assert.equal(isValidGameSave(empty), true, 'current saves with zero native drug stock remain valid');
  assert.equal(isValidGameSave({
    ...state,
    resources: { ...state.resources, drugs: [0, -1] },
  }), false, 'negative native drug stock is rejected');

  const missingFeel = game();
  delete missingFeel.disciples[0].feel;
  missingFeel.resources.drugs[gameApi.NATIVE_LONGEVITY_PILL_INDEX] = 1;
  const missingFeelBefore = JSON.stringify(missingFeel);
  assert.equal(gameApi.useLongevityPill(missingFeel, missingFeel.disciples[0].id).ok, false);
  assert.equal(JSON.stringify(missingFeel), missingFeelBefore, 'incomplete feel data rejects the whole native item outcome');

  const missingMaxAttack = game();
  delete missingMaxAttack.disciples[0].maxAttack;
  missingMaxAttack.resources.drugs[gameApi.NATIVE_LONGEVITY_PILL_INDEX] = 1;
  const missingMaxAttackBefore = JSON.stringify(missingMaxAttack);
  assert.equal(gameApi.useLongevityPill(missingMaxAttack, missingMaxAttack.disciples[0].id).ok, false);
  assert.equal(JSON.stringify(missingMaxAttack), missingMaxAttackBefore, 'unknown atkmax rejects the full native item outcome');

  const missingCurrentAttack = game();
  delete missingCurrentAttack.disciples[0].attack;
  missingCurrentAttack.resources.drugs[gameApi.NATIVE_LONGEVITY_PILL_INDEX] = 1;
  assert.equal(gameApi.useLongevityPill(missingCurrentAttack, missingCurrentAttack.disciples[0].id).ok, true,
    'the native setter overwrites atk from atkmax without reading the prior atk value');
  assert.equal(missingCurrentAttack.disciples[0].attack, missingCurrentAttack.disciples[0].maxAttack);
});

test('native -1 partner sentinel is accepted as a complete no-partner state for longevity pill', () => {
  const state = game();
  const person = state.disciples[0];
  for (const disciple of state.disciples) markKnownNoPartner(disciple);
  person.partnerId = -1;
  state.resources.drugs[gameApi.NATIVE_LONGEVITY_PILL_INDEX] = 1;

  const result = gameApi.useLongevityPill(state, person.id);

  assert.equal(result.ok, true);
  assert.deepEqual(result.nativeRelationshipEffects, {
    status: 'applied',
    partnerReconciled: false,
    refriendsReconciled: 0,
    unresolvedEffects: [],
  });
  assert.equal(person.partnerId, -1, 'the constructor no-partner sentinel is retained');
  assert.deepEqual(state.nativeHistoryEvents.at(-1).payload, [93, person.id]);
  assert.equal(isValidGameSave(state), true);
});

test('native longevity pill keeps event 93 for use and emits event 147 only for a nonreciprocal partner', () => {
  const state = game();
  const person = state.disciples[0];
  const partner = state.disciples[1];
  const oldFriend = state.disciples[2];
  const refriend = state.disciples[3];
  for (const [index, disciple] of state.disciples.entries()) {
    Object.assign(disciple, {
      nativeRelationshipsKnown: true,
      nativePar0Known: true,
      nativeEnemy0Known: true,
      sexCode: index % 2 === 0 ? 3 : 4,
      partnerId: null,
      partner0: -1,
      fatherId: -1,
      motherId: -1,
      enemy0: -1,
      fami: 2,
      friends: [],
      refriends: [],
      enemies: [],
      childrenIds: [],
      apprenticeIds: [],
    });
  }
  person.partnerId = partner.id;
  person.refriends = [refriend.id];
  partner.friends = [oldFriend.id];
  oldFriend.refriends = [partner.id];
  state.resources.drugs[gameApi.NATIVE_LONGEVITY_PILL_INDEX] = 1;

  const result = gameApi.useLongevityPill(state, person.id);

  assert.equal(result.ok, true);
  assert.equal(result.nativeRelationshipEffects.status, 'applied');
  assert.equal(person.partnerId, null, 'the native path clears a nonreciprocal partner ID');
  assert.deepEqual(partner.friends, [person.id], 'setfriends0 replaces the partner’s first friend with the pill user');
  assert.deepEqual(oldFriend.refriends, [], 'the replaced friend loses the reciprocal refriend ID');
  assert.ok(refriend.friends.includes(person.id), 'each existing target refriend receives the native setfriends callback');
  assert.ok(person.nativeOnChange);
  assert.ok(partner.nativeOnChange);
  assert.ok(oldFriend.nativeOnChange);
  assert.ok(refriend.nativeOnChange);
  assert.deepEqual(state.nativeHistoryEvents.slice(-2).map(({ payload }) => payload), [
    [93, person.id],
    [147, person.id, partner.id],
  ]);
  assert.ok(state.nativeHistoryEvents.slice(-2).every(({ nativeYear, nativeYearKnown }) =>
    nativeYear === state.nativeYearCache && nativeYearKnown === true));
  assert.deepEqual(person.nativeHistoryEvents.at(-1).payload, [147, person.id, partner.id]);
  assert.equal(person.nativeHistoryEvents.at(-1).nativeYear, state.nativeYearCache);
  assert.deepEqual(person.nativeHistoryEvents.at(-1).nativeInputPayload,
    [state.nativeYearCache, 147, person.id, partner.id]);
  assert.deepEqual(partner.nativeHistoryEvents.at(-1).payload, [147, person.id, partner.id]);
  assert.equal(partner.nativeHistoryEvents.at(-1).nativeYear, state.nativeYearCache);
  assert.equal(isValidGameSave(state), true);

  const storageValues = new Map();
  const storage = {
    getItem(key) { return storageValues.get(key) ?? null; },
    setItem(key, value) { storageValues.set(key, value); },
  };
  saveGame(state, storage);
  const reloaded = loadSavedGame(storage);
  assert.deepEqual(reloaded.disciples[0].nativeHistoryEvents.slice(-2).map(({ eventId, payload, nativeYear }) => ({ eventId, payload, nativeYear })), [
    { eventId: 93, payload: [93], nativeYear: state.nativeYearCache },
    { eventId: 147, payload: [147, person.id, partner.id], nativeYear: state.nativeYearCache },
  ]);
  assert.deepEqual(reloaded.disciples[0].nativeHistoryEvents.at(-1).nativeInputPayload,
    [state.nativeYearCache, 147, person.id, partner.id]);
});

test('native longevity pill skips related event 147 history for a reciprocal partner but still reconciles friends', () => {
  const state = game();
  const person = state.disciples[0];
  const partner = state.disciples[1];
  for (const [index, disciple] of state.disciples.entries()) {
    markKnownNoPartner(disciple);
    disciple.sexCode = index % 2 === 0 ? 3 : 4;
  }
  person.partnerId = partner.id;
  partner.partnerId = person.id;
  partner.friends = [state.disciples[2].id];
  state.disciples[2].refriends = [partner.id];
  state.resources.drugs[gameApi.NATIVE_LONGEVITY_PILL_INDEX] = 1;

  const result = gameApi.useLongevityPill(state, person.id);

  assert.equal(result.ok, true);
  assert.equal(result.nativeRelationshipEffects.status, 'applied');
  assert.equal(person.partnerId, partner.id, 'a reciprocal native partner link remains intact');
  assert.deepEqual(partner.friends, [person.id], 'setfriends0 still replaces the partner’s first friend');
  assert.deepEqual(state.nativeHistoryEvents.map(({ eventId }) => eventId), [93],
    'the base use event remains while the reciprocal branch skips the event-147 relationship records');
  assert.equal(person.nativeHistoryEvents.some(({ eventId }) => eventId === 147), false);
  assert.equal(partner.nativeHistoryEvents.some(({ eventId }) => eventId === 147), false);
  assert.equal(isValidGameSave(state), true);
});

test('native longevity pill captures the imported root.ints year before the prototype cache fallback', () => {
  const state = game();
  state.nativeYearCache = 8;
  state.nativeSaveMaps = { ints: { year: 9 } };
  state.resources.drugs[gameApi.NATIVE_LONGEVITY_PILL_INDEX] = 1;

  const result = gameApi.useLongevityPill(state, state.disciples[0].id);

  assert.equal(result.ok, true);
  assert.equal(state.disciples[0].nativeHistoryEvents.at(-1).nativeYear, 9);
  assert.equal(state.disciples[0].nativeHistoryEvents.at(-1).nativeYearKnown, true);
  assert.equal(state.nativeHistoryEvents.at(-1).nativeYear, 9);
  assert.equal(state.nativeHistoryEvents.at(-1).nativeYearKnown, true);
  assert.equal(isValidGameSave(state), true);
});

test('native sect-master lifespan revival consumes slot 1 and restores the mapped live state', () => {
  const state = game();
  const master = state.disciples[0];
  master.alive = false;
  master.feel = 7;
  master.nativeOnChange = false;
  master.attack = 2;
  master.maxAttack = 80;
  master.injury = 1;
  master.age = 250;
  state.resources.drugs[gameApi.NATIVE_LONGEVITY_PILL_INDEX] = 1;
  const maximumAgeBefore = nativeMaximumAgeForDisciple(master);

  const result = gameApi.reviveSectMasterWithLongevityPill(state, master.id);

  assert.equal(result.ok, true);
  assert.equal(result.status, 'revived-partial');
  assert.equal(master.alive, true);
  assert.equal(master.nativeOnChange, true);
  assert.equal(master.feel, 107);
  assert.equal(master.attack, 80);
  assert.equal(master.injury, 0);
  assert.equal(master.agedrug, 1);
  assert.equal(nativeMaximumAgeForDisciple(master), maximumAgeBefore + 100);
  assert.equal(state.resources.drugs[gameApi.NATIVE_LONGEVITY_PILL_INDEX], 0);
  assert.equal(master.nativeHistoryEvents.at(-1).eventId, 93);
  assert.equal(master.nativeHistoryEvents.at(-1).nativeYear, state.nativeYearCache);
  assert.equal(master.nativeHistoryEvents.at(-1).nativeYearKnown, true);
  assert.deepEqual(state.nativeHistoryEvents.at(-1).payload, [93, master.id]);
  assert.equal(state.nativeHistoryEvents.at(-1).nativeYear, state.nativeYearCache);
  assert.match(result.unresolvedEffects.join(' '), /關係歷史/);
  assert.equal(isValidGameSave(state), true);

  const before = structuredClone(state);
  assert.equal(gameApi.reviveSectMasterWithLongevityPill(state, master.id).status, 'invalid-sect-master');
  assert.deepEqual(state, before, 'an already-live leader cannot consume another recovery item');
});

test('native sect-master revival applies event 147 for a known nonreciprocal partner', () => {
  const state = game();
  const master = state.disciples[0];
  const partner = state.disciples[1];
  for (const disciple of state.disciples) markKnownNoPartner(disciple);
  master.partnerId = partner.id;
  master.alive = false;
  master.age = 250;
  state.resources.drugs[gameApi.NATIVE_LONGEVITY_PILL_INDEX] = 1;

  const result = gameApi.reviveSectMasterWithLongevityPill(state, master.id);

  assert.equal(result.ok, true);
  assert.equal(result.nativeRelationshipEffects.status, 'applied');
  assert.deepEqual(state.nativeHistoryEvents.slice(-2).map(({ payload }) => payload), [
    [93, master.id],
    [147, master.id, partner.id],
  ]);
  assert.equal(master.partnerId, null);
  assert.deepEqual(master.nativeHistoryEvents.at(-1).payload, [147, master.id, partner.id]);
  assert.deepEqual(partner.nativeHistoryEvents.at(-1).payload, [147, master.id, partner.id]);
  assert.equal(isValidGameSave(state), true);
});

test('native sect-master replacement picker runs live and age gates, includes onevent, and caps rows at 30', () => {
  const state = game();
  const [master, template] = state.disciples;
  const replacement = {
    ...template,
    id: 9002,
    name: '可接任者',
    alive: true,
    age: 15,
    nativeJob: 1,
    fly: false,
    isPet: false,
    leave: false,
    onevent: false,
    guest: false,
    nativeOnChange: false,
  };
  const underageFlyer = {
    ...template,
    id: 9003,
    name: '未成年飛升者',
    alive: true,
    age: 14,
    nativeJob: 0,
    fly: true,
    isPet: false,
    leave: false,
    onevent: false,
    guest: false,
    nativeOnChange: false,
  };
  const eventParticipant = {
    ...template,
    id: 9004,
    name: '正參與事件的弟子',
    alive: true,
    age: 22,
    nativeJob: 0,
    fly: false,
    isPet: false,
    leave: false,
    onevent: true,
    guest: false,
    nativeOnChange: false,
  };
  const unknownAgeCandidate = {
    ...template,
    id: 9005,
    name: '年齡未解析的候選人',
    alive: true,
    age: 20,
    nativeAgeKnown: false,
    nativeJob: 0,
    fly: false,
    isPet: false,
    leave: false,
    onevent: false,
    guest: false,
    nativeOnChange: false,
  };
  const additionalAdults = Array.from({ length: 28 }, (_, index) => ({
    ...template,
    id: 9100 + index,
    name: `接任弟子${index + 1}`,
    alive: true,
    age: 20,
    nativeJob: 0,
    fly: false,
    isPet: false,
    leave: false,
    onevent: false,
    guest: false,
    nativeOnChange: false,
  }));
  const beyondRowLimit = {
    ...template, id: 9200, name: '第三十一位候選人', alive: true, age: 30, nativeJob: 0,
    fly: false, isPet: false, leave: false, onevent: false, guest: false, nativeOnChange: false,
  };
  const unvisitedFlyer = {
    ...template, id: 9201, name: '名單上限後的飛升者', alive: true, age: 30, nativeJob: 0,
    fly: true, isPet: false, leave: false, onevent: false, guest: false, nativeOnChange: false,
  };
  Object.assign(master, { alive: false, fly: false, leave: false, guest: false });
  state.sectMasterId = master.id;
  state.disciples = [master, replacement, underageFlyer, eventParticipant, unknownAgeCandidate,
    ...additionalAdults, beyondRowLimit, unvisitedFlyer];

  const candidates = gameApi.prepareNativeSectMasterReplacementCandidates(state);

  assert.deepEqual(candidates.slice(0, 2).map(({ id }) => id), [replacement.id, eventParticipant.id],
    'the first candidates include job-1 and onevent adults after the check-live and age gates');
  assert.equal(candidates.some(({ id }) => id === unknownAgeCandidate.id), false,
    'a numeric age marked unknown does not enter the replacement picker');
  assert.equal(candidates.length, 30,
    'show10job stops adding rows after 30 candidates pass the eligibility gates');
  assert.equal(candidates.some(({ id }) => id === beyondRowLimit.id), false);
  assert.equal(underageFlyer.alive, false,
    'checklivewithonevent marks flying records dead before the picker age check');
  assert.equal(underageFlyer.nativeOnChange, true);
  assert.equal(unvisitedFlyer.alive, true,
    'records after the native 30-row limit are not passed to checklivewithonevent');
  assert.deepEqual(state.nativeDeadPersonIds, [underageFlyer.id]);
});

test('v22 saves migrate lifespan stock to native root.drugs index 1', () => {
  const oldSave = game();
  oldSave.version = 22;
  delete oldSave.resources.drugs;
  oldSave.resources.longevityPills = 3;
  const values = new Map([[VERSION_22_SAVE_KEY, JSON.stringify(oldSave)]]);
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };

  const migrated = loadSavedGame(storage);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.deepEqual(migrated.resources.drugs, [0, 3]);
  assert.equal(migrated.resources.nativeDrugInventoryKnown, true,
    'legacy local saves retain their previously recorded drug inventory');
  assert.equal(Object.hasOwn(migrated.resources, 'longevityPills'), false);
  assert.equal(JSON.parse(values.get(SAVE_KEY)).resources.drugs[1], 3);
  assert.equal(isValidGameSave(migrated), true);

  const oldNativeImport = game();
  oldNativeImport.version = 22;
  oldNativeImport.nativeImportMetadata = { sourceBuild: '1.368' };
  delete oldNativeImport.resources.nativeDrugInventoryKnown;
  values.delete(SAVE_KEY);
  values.set(VERSION_22_SAVE_KEY, JSON.stringify(oldNativeImport));
  const migratedNativeImport = loadSavedGame(storage);
  assert.equal(migratedNativeImport.resources.nativeDrugInventoryKnown, false,
    'legacy imported saves keep backend-only root.drugs unknown after migration');
});

test('native age advances once every 36 xun ticks and resets its age counter', () => {
  const state = game();
  const person = state.disciples[0];
  person.onevent = true;
  person.age = 40;
  person.tags = [];
  person.exp = 0;
  assert.equal(person.agecount, 36, 'new disciples receive the native age-counter default');
  delete person.agecount;

  advanceSeason(state, () => 0.99);
  assert.equal(person.age, 40);
  assert.equal(person.agecount, 35, 'legacy saves without agecount fall back to the native default');

  for (let tick = 0; tick < 34; tick += 1) advanceSeason(state, () => 0.99);
  assert.equal(person.age, 40);
  assert.equal(person.agecount, 1);

  advanceSeason(state, () => 0.99);

  assert.equal(person.age, 41);
  assert.equal(person.agecount, 36);

  advanceSeason(state, () => 0.99);
  assert.equal(person.age, 41);
  assert.equal(person.agecount, 35);
});

test('native pet ctoday branch only advances age and still processes dead pets', () => {
  const state = createGame('靈寵年齡測試', { initialTraits: [] });
  const livingPet = state.disciples[0];
  const deadPet = { ...livingPet, id: 1, name: '已故靈寵' };
  state.disciples.push(deadPet);
  Object.assign(livingPet, {
    isPet: true, alive: true, age: 40, agecount: 1, exp: 0,
    job: 'cultivate', tags: [], eventNum: 0, eventTime: 2, nativeOnChange: false,
  });
  Object.assign(deadPet, {
    isPet: true, alive: false, age: 50, agecount: 1, exp: 17,
    job: 'cultivate', tags: [], nativeOnChange: false,
  });
  state.resources.stones = 100;

  advanceSeason(state, () => 0.99);

  assert.equal(livingPet.age, 41);
  assert.equal(livingPet.agecount, 36);
  assert.equal(livingPet.nativeOnChange, true, 'person.addage marks changed records for native persistence');
  assert.equal(livingPet.exp, 0, 'pets skip ordinary addday cultivation');
  assert.equal(livingPet.eventTime, 2, 'pets skip ordinary addday event timers');
  assert.equal(deadPet.age, 51, 'native person.addage has no live-state guard');
  assert.equal(deadPet.agecount, 36);
  assert.equal(deadPet.nativeOnChange, true);
  assert.equal(deadPet.exp, 17);
  assert.equal(state.resources.stones, 100, 'pets skip ordinary addday resource costs');
});

test('native season ticks attempt breakthrough at the experience gate and only successful lvup skips age recovery', () => {
  const successState = game();
  const successful = successState.disciples[0];
  successful.onevent = true;
  successful.realm = 0;
  successful.layer = 0;
  successful.exp = 99;
  successful.age = 40;
  successful.agecount = 1;
  successful.dan = 1;
  successful.attack = 0;
  successful.maxAttack = 6000;
  const successRolls = [0, 0.99];

  advanceSeason(successState, () => successRolls.shift() ?? 0.99);

  assert.equal(successful.layer, 1);
  assert.equal(successful.exp, 0);
  assert.equal(successful.dan, 0);
  assert.equal(successful.age, 40, 'native success returns before the age/recovery branch');
  assert.equal(successful.agecount, 1);
  assert.equal(successful.attack, 5, 'successful lvup also skips this tick\'s force recovery');
  assert.equal(successful.injury, 1, 'legacy records retain their estimated wound state');

  const failureState = game();
  const failed = failureState.disciples[0];
  failed.onevent = true;
  failed.realm = 0;
  failed.layer = 2;
  failed.tags = [];
  failed.exp = 99;
  failed.feel = 0;
  failed.dan = 1;
  failed.age = 40;
  failed.agecount = 1;

  advanceSeason(failureState, () => 0.99);

  assert.equal(failed.layer, 2);
  assert.equal(failed.exp, 0);
  assert.equal(failed.dan, 1, 'native failed lvup preserves the pill bonus');
  assert.equal(failed.age, 41, 'failed lvup continues into the native age/recovery path');
  assert.equal(failed.agecount, 36);
});

test('pill, crafting, equipment, technique and legacy actions update linked records', () => {
  const state = game();
  assert.equal(craftPill(state).ok, true);
  assert.equal(state.resources.pills, 3);
  assert.equal(usePill(state, 1).ok, true);
  assert.equal(state.disciples[0].dan, 1);

  state.resources.stones = 500;
  assert.equal(createEquipment(state).ok, true);
  assert.equal(state.resources.stones, 319, 'tier 0 uses its native 180 + 1 spirit-stone recipe');
  const newGear = state.equipment.at(-1);
  const equipped = equipItem(state, 1, newGear.id);
  assert.equal(equipped.ok, true);
  assert.equal(state.disciples[0].equipmentIds[equipped.slot], newGear.id);

  assert.equal(createTechnique(state).ok, true);
  const technique = state.techniques.at(-1);
  assert.equal(assignTechnique(state, 1, technique.id).ok, true);
  assert.equal(state.disciples[0].techniqueId, technique.id);

  assert.equal(passLegacy(state, 3, 2).ok, true);
  assert.equal(state.disciples[2].legacyPassed, true);
  assert.equal(state.disciples[1].feel, 5);
  assert.equal(state.disciples[1].effects[2][8], 2);
});

test('technique creation reads and spends retained native money and herb balances', () => {
  const state = game();
  state.nativeFloats = null;
  state.nativeSaveMaps = { floats: { money: 50, grass0: 12 } };
  state.resources.stones = 0;
  state.resources.herbs = 0;

  assert.equal(createTechnique(state).ok, true);
  assert.equal(state.nativeSaveMaps.floats.money, 32);
  assert.equal(state.nativeSaveMaps.floats.grass0, 4);
  assert.equal(state.nativeFloats.money, 32);
  assert.equal(state.nativeFloats.grass0, 4);
  assert.equal(state.resources.stones, 32);
  assert.equal(state.resources.herbs, 4);
});

test('native library writer advances one xun at a time and retains each writer progress', () => {
  const state = game();
  const writerA = state.disciples[0];
  const writerB = state.disciples[1];
  const baseline = game();
  writerA.nativeBookWriteProgress = 7;
  writerA.nativeOnChange = false;

  assert.equal(setBookWriter(state, writerA.id).ok, true);
  advanceSeason(state, () => 0.99);
  assert.equal(writerA.nativeBookWriteProgress, 8);
  assert.equal(writerA.nativeOnChange, true, 'person.set_writenum marks each progress update for persistence');

  assert.equal(setBookWriter(state, writerB.id).ok, true);
  writerB.nativeOnChange = false;
  advanceSeason(state, () => 0.99);
  assert.equal(writerA.nativeBookWriteProgress, 8, 'switching writers preserves the prior writer progress');
  assert.equal(writerB.nativeBookWriteProgress, 1, 'the selected writer gains one xun of progress');
  assert.equal(writerB.nativeOnChange, true, 'the newly selected author is marked changed on its progress tick');

  assert.equal(setBookWriter(state, null).ok, true);
  advanceSeason(state, () => 0.99);
  assert.equal(writerB.nativeBookWriteProgress, 1, 'stopping dispatch pauses writing without clearing progress');
  for (let index = 0; index < 3; index += 1) advanceSeason(baseline, () => 0.99);
  assert.equal(state.resources.stones, baseline.resources.stones, 'native writing does not use the prototype resource recipe');
  assert.equal(state.resources.herbs, baseline.resources.herbs, 'native writing does not consume prototype herbs');
  assert.equal(isValidGameSave(state), true);
});

test('native library writer selection follows root.checklive and allows work-assigned disciples', () => {
  const state = game();
  const workAssigned = state.disciples[1];
  assert.equal(workAssigned.job, 'herbs');
  assert.equal(isNativeCheckliveEligible(workAssigned), true);
  assert.equal(setBookWriter(state, workAssigned.id).ok, true,
    'showchoosewriter gates candidates through checklive without a job filter');

  const blocked = state.disciples[3];
  blocked.onevent = true;
  assert.equal(isNativeCheckliveEligible(blocked), false, 'event-bound candidates fail checklive');
  assert.equal(setBookWriter(state, blocked.id).ok, false);
  blocked.onevent = false;
  blocked.fly = true;
  assert.equal(setBookWriter(state, blocked.id).ok, false, 'ascended candidates are rejected');
  assert.equal(blocked.alive, false, 'checklive marks an ascended candidate non-live');
  assert.equal(state.bookWriterId, workAssigned.id, 'a rejected selection leaves the current writer unchanged');
  assert.equal(isValidGameSave(state), true);
});

test('native set_live false projections preserve repeated deadperson List.Add entries', () => {
  const state = game();
  const person = state.disciples[3];
  person.fly = true;

  assert.equal(isNativeCheckliveEligible(person, state), false);
  assert.equal(isNativeCheckliveEligible(person, state), false);
  assert.deepEqual(state.nativeDeadPersonIds, [person.id, person.id],
    'each native false-live write appends the ID without a membership check');
  assert.equal(isValidGameSave(state), true,
    'the local save validator accepts repeated IDs from the native list projection');
});

test('native writer selection applies the exact per-level book count limit and retains unknown inputs', () => {
  const sourceTable = nativeDataEvidence.all_initializer_calls.find((row) => row.call_va === '0xb30d64');
  assert.deepEqual(NATIVE_BOOK_WRITING_LIMITS, sourceTable.static_array_data.values_int32);
  for (let level = 0; level < NATIVE_BOOK_WRITING_LIMITS.length; level += 1) {
    const limit = NATIVE_BOOK_WRITING_LIMITS[level];
    for (const count of new Set([0, Math.max(0, limit - 1), limit, limit + 1])) {
      const state = game();
      const writer = state.disciples[0];
      writer.nativeLevelL = level;
      writer.nativeBookIds = Array.from({ length: count }, (_, id) => id);
      assert.deepEqual(getNativeBookWritingCapacity(writer), { status: 'known', count, limit, canWrite: count < limit });
      assert.equal(isNativeBookWriterEligible(writer), count < limit, `level ${level}, count ${count}`);
      assert.equal(setBookWriter(state, writer.id).ok, count < limit);
      assert.equal(state.bookWriterId, count < limit ? writer.id : null);
    }
  }
  const state = game();
  const writer = state.disciples[0];
  writer.nativeLevelL = 1;
  assert.deepEqual(getNativeBookWritingCapacity(writer), { status: 'unknown', reason: 'nativeBookIds' });
  assert.equal(setBookWriter(state, writer.id).ok, true, 'missing historical counts retain the existing partial flow');
  writer.nativeBookIds = [];
  writer.nativeLevelL = 99;
  assert.deepEqual(getNativeBookWritingCapacity(writer), { status: 'unknown', reason: 'nativeLevelL' });
  writer.nativeBookIds = [-1];
  assert.equal(isValidGameSave(state), false, 'native authored-book IDs must be valid nonnegative Int32 values');
});

test('fresh native founder starts with an empty book list and stops after the level-1 limit', () => {
  const state = createGame('新局藏書測試', { initialTraits: [] });
  const writer = state.disciples[0];
  assert.equal(writer.id, 0);
  assert.deepEqual(writer.nativeBookIds, []);
  assert.deepEqual(getNativeBookWritingCapacity(writer), {
    status: 'known', count: 0, limit: 1, canWrite: true,
  });

  writer.nativeBookWriteProgress = NATIVE_BOOK_WRITE_XUNS - 1;
  assert.equal(setBookWriter(state, writer.id).ok, true);
  const completion = advanceSeason(state, () => 0.05).nativeBookWriting;

  assert.equal(completion.status, 'completed');
  assert.equal(completion.generationStatus, 'generated-partial');
  assert.equal(writer.nativeBookIds.length, 1);
  assert.equal(writer.nativeBookIds[0], completion.technique.id);
  assert.equal(completion.writerLimitReached, true);
  assert.equal(state.bookWriterId, null);
  assert.deepEqual(getNativeBookWritingCapacity(writer), {
    status: 'known', count: 1, limit: 1, canWrite: false,
  });

  const values = new Map();
  const storage = { getItem: (key) => values.get(key) ?? null, setItem: (key, value) => values.set(key, value) };
  assert.equal(saveGame(state, storage), true);
  const reloaded = loadSavedGame(storage);
  assert.deepEqual(reloaded.disciples[0].nativeBookIds, [completion.technique.id]);
  assert.deepEqual(getNativeBookWritingCapacity(reloaded.disciples[0]), {
    status: 'known', count: 1, limit: 1, canWrite: false,
  });
  assert.equal(setBookWriter(reloaded, writer.id).ok, false);
});

test('a known native author gains the next book allowance after a successful realm breakthrough', () => {
  const state = game();
  const writer = state.disciples[0];
  writer.realm = 1;
  writer.nativeLevelL = 1;
  writer.layer = REALM_STAGES[1].length - 1;
  writer.nativeBookIds = [state.techniques[0].id];
  writer.exp = gameApi.expThreshold(state, writer);
  assert.equal(setBookWriter(state, writer.id).ok, false, 'the current one-book capacity is full');
  assert.equal(attemptBreakthrough(state, writer.id, 100, () => 0.99).success, false);
  assert.equal(writer.nativeLevelL, 1, 'failed progression must not raise the author limit');
  writer.exp = gameApi.expThreshold(state, writer);
  assert.equal(attemptBreakthrough(state, writer.id, 0, () => 0.99).success, true);
  assert.equal(writer.realm, 2);
  assert.equal(writer.nativeLevelL, 2, 'the known native level must track the projected realm');
  assert.deepEqual(getNativeBookWritingCapacity(writer), { status: 'known', count: 1, limit: 2, canWrite: true });
  assert.equal(setBookWriter(state, writer.id).ok, true);
  const unknown = state.disciples[1];
  unknown.layer = REALM_STAGES[unknown.realm].length - 1;
  unknown.exp = gameApi.expThreshold(state, unknown);
  assert.equal(attemptBreakthrough(state, unknown.id, 0, () => 0.99).success, true);
  assert.equal(Object.hasOwn(unknown, 'nativeLevelL'), false, 'a prototype realm must not fabricate a native field');
  assert.equal(isValidGameSave(state), true);
});

test('native book completion appends its ID and stops the author only when the updated count reaches the limit', () => {
  for (const priorCount of [1, 2]) {
    const state = game();
    state.nativeSaveMaps = { ints: {}, floats: {} };
    const writer = state.disciples[0];
    writer.nativeLevelL = 3;
    writer.linggenId = 1;
    writer.nativeLinggenFlags = [true, true, false, false, false, false, false, false];
    writer.nativeBookIds = state.techniques.slice(0, priorCount).map((book) => book.id);
    writer.nativeBookWriteProgress = NATIVE_BOOK_WRITE_XUNS - 1;
    assert.equal(setBookWriter(state, writer.id).ok, true);
    const completed = advanceSeason(state, () => 0.99).nativeBookWriting;
    assert.equal(completed.status, 'completed');
    assert.equal(writer.nativeBookWriteProgress, 0);
    assert.equal(writer.nativeBookIds.at(-1), completed.technique.id);
    assert.equal(writer.nativeBookIds.length, priorCount + 1);
    assert.equal(completed.writerLimitReached, priorCount === 2);
    assert.equal(state.bookWriterId, priorCount === 2 ? null : writer.id);
    assert.equal(state.nativeSaveMaps.ints.writer, priorCount === 2 ? -1 : writer.id,
      'ccrect1 retains the selected native writer below capacity and writes -1 at capacity');
    assert.equal(isValidGameSave(state), true);
    const values = new Map();
    const storage = { getItem: (key) => values.get(key) ?? null, setItem: (key, value) => values.set(key, value) };
    assert.equal(saveGame(state, storage), true);
    assert.deepEqual(loadSavedGame(storage).disciples[0].nativeBookIds, writer.nativeBookIds);
    if (completed.writerLimitReached) {
      assert.equal(setBookWriter(state, writer.id).ok, false);
      const count = state.techniques.length;
      assert.equal(advanceSeason(state, () => 0.99).nativeBookWriting, null);
      assert.equal(state.techniques.length, count, 'a stopped author must not produce another volume');
    }
  }
});

test('native book writer progress and dispatch survive save reload and expulsion', () => {
  const state = game();
  state.nativeSaveMaps = { ints: {}, floats: {} };
  const writer = state.disciples[1];
  writer.nativeBookWriteProgress = 23;
  assert.equal(setBookWriter(state, writer.id).ok, true);

  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  assert.equal(saveGame(state, storage), true);
  const reloaded = loadSavedGame(storage);
  assert.equal(reloaded.bookWriterId, writer.id);
  assert.equal(reloaded.nativeSaveMaps.ints.writer, writer.id,
    'the selected writer is stored in the native integer map');
  const reloadedWriter = reloaded.disciples.find((person) => person.id === writer.id);
  assert.equal(reloadedWriter.nativeBookWriteProgress, 23);

  assert.equal(expelDisciple(reloaded, writer.id, () => 0.99).ok, true);
  assert.equal(reloaded.bookWriterId, writer.id, 'expulsion does not clear the native writer reference');
  assert.equal(reloaded.nativeSaveMaps.ints.writer, writer.id,
    'expulsion leaves the native writer map entry selected');
  assert.equal(reloadedWriter.nativeBookWriteProgress, 23, 'expulsion preserves the author’s accumulated progress');
  advanceSeason(reloaded, () => 0.99);
  assert.equal(reloadedWriter.nativeBookWriteProgress, 24, 'ccrect1 advances a resolvable selected author without checklive');
  assert.equal(reloaded.nativeSaveMaps.ints.writer, writer.id);
  assert.equal(setBookWriter(reloaded, null).ok, true);
  assert.equal(reloaded.nativeSaveMaps.ints.writer, -1, 'pausing writes the native -1 sentinel');
  assert.equal(isValidGameSave(reloaded), true);
});

test('native library writing completes at 360 xun and leaves incomplete author generation explicitly unknown', () => {
  assert.equal(nativeBookWritingEvidence.sources[1].value, NATIVE_BOOK_WRITE_XUNS);
  const nativeThreshold = nativeBookWritingEvidence.sources[0].threshold_comparison;
  assert.equal(nativeThreshold.branch_if_below, 'B.LT 0xBD26B4');
  assert.equal(nativeThreshold.completes_when, 'updated_progress >= dns.writetime', 'native equality with writetime completes');

  const state = game();
  const writer = state.disciples[0];
  writer.nativeBookWriteProgress = NATIVE_BOOK_WRITE_XUNS - 1;
  const priorCount = state.techniques.length;
  const result = setBookWriter(state, writer.id);
  assert.equal(result.ok, true);

  const season = advanceSeason(state, () => 0.99);

  assert.equal(season.nativeBookWriting.status, 'completed');
  assert.equal(writer.nativeBookWriteProgress, 0);
  assert.equal(state.bookWriterId, writer.id, 'the selected writer remains dispatched for a following volume');
  assert.equal(state.techniques.length, priorCount + 1);
  assert.equal(season.nativeBookWriting.technique.nativeAuthorId, writer.id);
  assert.equal(season.nativeBookWriting.technique.nativeCompletedAt, state.seasonCount - 1,
    'native ccrect1 completes before root.addday increments the displayed xun');
  assert.equal(season.nativeBookWriting.generationStatus, 'unknown-native-author');
  assert.match(season.nativeBookWriting.technique.description, /作者資料尚未完整/);
  assert.equal(season.nativeBookWriting.technique.nativeGenerationReason, 'nativeLinggenFlags');
  assert.equal(Object.hasOwn(season.nativeBookWriting.technique, 'nativeBookRecord'), false);
  assert.equal(isValidGameSave(state), true);
  assert.equal(isValidGameSave({ ...state, bookWriterId: 999 }), false, 'the selected writer must exist in the saved roster');
  assert.equal(isValidGameSave({ ...state, disciples: [{ ...writer, nativeBookWriteProgress: NATIVE_BOOK_WRITE_XUNS }, ...state.disciples.slice(1)] }), false,
    'individual progress must remain below the completion threshold');
});

test('native event-12 book history is dated before addday crosses the year boundary', () => {
  const state = game();
  state.seasonCount = 359;
  state.year = 10;
  state.month = 12;
  state.xun = 3;
  state.season = 3;
  state.nativeYearCache = 10;
  const writer = state.disciples[0];
  writer.nativeBookWriteProgress = NATIVE_BOOK_WRITE_XUNS - 1;
  assert.equal(setBookWriter(state, writer.id).ok, true);

  const result = advanceSeason(state, () => 0.99);
  const history = writer.nativeHistoryEvents.find((event) => event.eventId === 12);
  const sectHistory = state.nativeHistoryEvents.find((event) => event.eventId === 12);

  assert.equal(result.nativeBookWriting.status, 'completed');
  assert.equal(history.season, '第 10 年 12 月下旬', 'ctoday writes history before the calendar display refresh and addday');
  assert.equal(history.nativeTimeKnown, false, 'the exact native time counter is not stored in person.history');
  assert.equal(history.nativeTimeValue, null);
  assert.equal(history.nativeYear, 10, 'person.addhistory captures root.ints["year"] into personal history');
  assert.equal(history.nativeYearKnown, true);
  assert.equal(sectHistory.nativeYear, 10);
  assert.equal(sectHistory.nativeYearKnown, true);
  assert.equal(sectHistory.season, '第 10 年 12 月下旬');
  assert.equal(isValidGameSave({
    ...state,
    nativeHistoryEvents: [{ ...sectHistory, nativeYear: null, nativeYearKnown: false }],
  }), true, 'an unresolvable native year remains a valid, explicitly unknown history field');
  assert.equal(state.seasonCount, 360);
  assert.equal(state.year, 11);
  assert.equal(state.month, 1);
  assert.equal(state.xun, 1);
});

test('native event-12 reads imported year before redate and addday advance the native counters', () => {
  const state = game();
  state.seasonCount = 359;
  state.year = 10;
  state.month = 12;
  state.xun = 3;
  state.season = 3;
  state.nativeYearCache = 10;
  state.nativeSaveMaps = { ints: { time: 359, year: 10 } };
  const writer = state.disciples[0];
  writer.nativeBookWriteProgress = NATIVE_BOOK_WRITE_XUNS - 1;
  assert.equal(setBookWriter(state, writer.id).ok, true);

  const result = advanceSeason(state, () => 0.99);
  const history = state.nativeHistoryEvents.find((event) => event.eventId === 12);

  assert.equal(result.nativeBookWriting.status, 'completed');
  assert.equal(history.nativeYear, 10, 'ccrect1 reads the prior cached year before redate refreshes it');
  assert.equal(state.nativeSaveMaps.ints.year, 10, 'redate sees time 359 and stores year 10');
  assert.equal(state.nativeSaveMaps.ints.time, 360, 'addday increments time after the year refresh');
  assert.equal(state.year, 11, 'the prototype display derives the next date from the incremented time');

  advanceSeason(state, () => 0.99);
  assert.equal(state.nativeSaveMaps.ints.year, 11, 'the next redate refreshes year from time 360');
  assert.equal(state.nativeSaveMaps.ints.time, 361);
});

test('native book generation models pinned c1-c3 rules, rerolls zero slots, and traces level scale while retaining RNG limits', () => {
  const author = {
    id: 44,
    linggenId: 2,
    nativeLevelL: 3,
    nativeLinggenFlags: [true, false, true, false, false, false, false, false],
  };
  const draws = [0.5, 0.19, 0.999, 0.75];
  let drawIndex = 0;
  const result = generateNativeBookRecord(author, () => draws[drawIndex++]);

  assert.equal(result.status, 'generated-partial');
  assert.equal(result.randomDraws, 4);
  assert.equal(drawIndex, 4, 'title assembly must not consume the caller random stream');
  assert.equal(result.titleDrawCount, 0);
  assert.deepEqual(result.record.cond.c1, [1, 1, 2, 1, 1, 1, 1, 1],
    'the first active root has a strict > 0.5 gate; later active roots are required');
  assert.equal(result.record.cond.c2[2], 2, 'the scalar-root constraint uses a strict < 0.2 gate');
  assert.equal(result.record.cond.c3[2], 2, 'the level constraint uses max(level, 1) - 1');
  assert.equal(result.record.selectedEffectIndex, 0);
  assert.equal(NATIVE_BOOK_EFFECT_MULTIPLIER, nativeDataEvidence.static_scalars.bookeffectbasem.value,
    'root.creatbook reads the recovered dns.bookeffectbasem field at +0x368');
  assert.equal(result.record.effect[0], Math.fround(22.5));
  assert.equal(result.record.effectScaleConfidence, 'hash-pinned-arm64-field-load');
  assert.equal(result.record.titleKnown, true);
  assert.equal(result.record.baseName, '木訣');
  assert.equal(result.record.unityRandomParity, false);

  const rerollDraws = [0.99, 0.99, 0.85, 0.2, 0.1, 0.001, 0.99];
  let rerollIndex = 0;
  const rerolled = generateNativeBookRecord({
    ...author,
    nativeLinggenFlags: [true, false, false, false, false, false, false, false],
  }, () => rerollDraws[rerollIndex++]);
  assert.equal(rerolled.status, 'generated-partial');
  assert.equal(rerolled.record.selectedEffectIndex, 10,
    'zero-valued base entries are rerolled until a nonzero slot is selected');
  assert.equal(rerolled.randomDraws, 7);
  assert.equal(rerolled.titleDrawCount, 0);
  assert.equal(rerolled.record.baseName, '金神行篇');

  let longRerollDraws = 0;
  const longReroll = generateNativeBookRecord({
    ...author,
    nativeLinggenFlags: [true, false, false, false, false, false, false, false],
  }, () => {
    longRerollDraws += 1;
    if (longRerollDraws === 1) return 0.5; // first active-root c1 gate
    if (longRerollDraws === 2) return 0.2; // c2 gate
    if (longRerollDraws <= 67) return 0.85; // 65 effect-index draws to zero-base slot 1
    if (longRerollDraws === 68) return 0.001; // nonzero effect-base slot 10
    return 0.75; // effect value
  });
  assert.equal(longReroll.status, 'generated-partial');
  assert.equal(longReroll.record.selectedEffectIndex, 10);
  assert.equal(longReroll.randomDraws, 69,
    'native effect-index selection keeps rerolling past the prototype’s former 64-attempt safety cap');
});

test('native book generation rejects invalid raw Unity Random samples and Float Range results', () => {
  const author = {
    id: 44,
    linggenId: 2,
    nativeLevelL: 3,
    nativeLinggenFlags: [true, false, false, false, false, false, false, false],
  };
  const invalidSamples = [
    '0.5', null, true, Number.NaN, Number.POSITIVE_INFINITY, -0.01, 1.0000001,
  ];
  for (const invalidSample of invalidSamples) {
    let drawCount = 0;
    const result = generateNativeBookRecord(author, () => {
      drawCount += 1;
      return invalidSample;
    });
    assert.equal(result.status, 'unknown-rng-result');
    assert.equal(result.reason, 'native-book-c1-gate');
    assert.equal(result.randomDraws, 1);
    assert.equal(drawCount, 1, 'a malformed raw Random.value is consumed once and rejected');
  }

  for (const invalidRangeValue of ['0.75', null, Number.NaN, -0.01, Math.fround(11)]) {
    const draws = [0.5, 0.5];
    let valueDrawCount = 0;
    const rng = () => {
      valueDrawCount += 1;
      return draws.shift();
    };
    rng.rangeFloat = () => invalidRangeValue;
    const result = generateNativeBookRecord(author, rng);
    assert.equal(result.status, 'unknown-rng-result');
    assert.equal(result.reason, 'native-book-effect-index');
    assert.equal(result.randomDraws, 3, 'Float Range owns exactly one attempted draw');
    assert.equal(valueDrawCount, 2, 'the invalid Float Range result is not replaced with Random.value');
  }

  const invalidFallbackDraws = [0.5, 0.5, 1.0000001];
  let fallbackDrawCount = 0;
  const invalidFallback = generateNativeBookRecord(author, () => {
    fallbackDrawCount += 1;
    return invalidFallbackDraws.shift();
  });
  assert.equal(invalidFallback.status, 'unknown-rng-result');
  assert.equal(invalidFallback.reason, 'native-book-effect-index');
  assert.equal(invalidFallback.randomDraws, 3);
  assert.equal(fallbackDrawCount, 3, 'the fallback Float Range path rejects an out-of-range raw sample');

  const invalidEffectDraws = [0.5, 0.5, 0.75, '0.5'];
  let effectDrawCount = 0;
  const invalidEffect = generateNativeBookRecord(author, () => {
    effectDrawCount += 1;
    return invalidEffectDraws.shift();
  });
  assert.equal(invalidEffect.status, 'unknown-rng-result');
  assert.equal(invalidEffect.reason, 'native-book-effect-value');
  assert.equal(invalidEffect.randomDraws, 4);
  assert.equal(effectDrawCount, 4);
});

test('native book effect selection calls Float Range and follows four-word state through zero-slot reroll', () => {
  const author = {
    id: 44,
    linggenId: 2,
    nativeLevelL: 3,
    nativeLinggenFlags: [true, false, false, false, false, false, false, false],
  };
  const values = [0.5, 0.2, 0.75];
  let valueIndex = 0;
  const rangeCalls = [];
  const callableProvider = () => values[valueIndex++];
  callableProvider.rangeFloat = (min, max) => {
    rangeCalls.push([min, max]);
    return Math.fround(0.75);
  };
  const spied = generateNativeBookRecord(author, callableProvider);
  assert.equal(spied.status, 'generated-partial');
  assert.equal(spied.record.selectedEffectIndex, 0);
  assert.deepEqual(rangeCalls, [[0, Math.fround(10.99)]],
    'effect selection must use one native Float Range call per attempted slot');
  assert.equal(spied.randomDraws, 4, 'c1, c2, Range, and effect value retain native draw order');
  assert.equal(valueIndex, 3, 'Range provider owns the effect-index draw');

  const fourWordState = createNativeUnityRandom([11111103, 68888889, 29999997, 88888887]);
  const rerolled = generateNativeBookRecord(author, fourWordState);
  assert.equal(rerolled.status, 'generated-partial');
  assert.equal(rerolled.record.selectedEffectIndex, 0,
    'the explicit state first maps to zero-valued slot 1, then rerolls to usable slot 0');
  assert.equal(rerolled.randomDraws, 5,
    'two gates, two Float Range attempts, and one effect value consume the stream');
});

test('completed native book applies its partial condition/effect to known eligible recipients and round-trips', () => {
  const state = game();
  state.techniques[0].name = '金水神行篇卷壹';
  const writer = state.disciples[0];
  const eligibleRecipient = state.disciples[1];
  writer.nativeBookWriteProgress = NATIVE_BOOK_WRITE_XUNS - 1;
  writer.nativeLinggenFlags = [true, true, false, false, false, false, false, false];
  writer.linggenId = 1;
  writer.nativeLevelL = 3;
  eligibleRecipient.nativeLinggenFlags = [...writer.nativeLinggenFlags];
  eligibleRecipient.linggenId = 1;
  eligibleRecipient.nativeLevelL = 2;
  const ascendedRecipient = {
    ...eligibleRecipient,
    id: 5,
    name: '已飛昇弟子',
    nativeJob: 0,
    alive: true,
    fly: true,
  };
  state.disciples.push(ascendedRecipient);
  state.nextDiscipleId = ascendedRecipient.id + 1;
  setBookWriter(state, writer.id);

  let seasonDraw = 0;
  const result = advanceSeason(state, () => (++seasonDraw === 3 ? 0.001 : 0.99));
  const completed = result.nativeBookWriting;
  assert.equal(completed.generationStatus, 'generated-partial');
  assert.equal(completed.nativeRandomDraws, 4);
  assert.equal(completed.technique.name, '金水神行篇卷貳', 'completion deduplicates against all existing library names');
  assert.equal(completed.technique.nativeBookRecord.baseName, '金水神行篇');
  assert.deepEqual(completed.technique.nativeBookRecord.cond.c3.map((value, index) => value === 2 ? index : -1).filter((index) => index >= 0), [2]);
  assert.equal(completed.technique.nativeBookRecord.selectedEffectIndex, 10);
  assert.equal(completed.technique.nativeEffectRecipients.applied, 1);
  assert.equal(completed.technique.nativeEffectRecipients.conditionMismatch, 1,
    'the writer does not match the required level slot');
  assert.equal(completed.technique.nativeEffectRecipients.unknown, 1,
    'the guest and ascended disciple are excluded, while another eligible disciple lacks native fields');
  assert.equal(ascendedRecipient.alive, false, 'root.checklive marks an ascended person non-live while excluding book distribution');
  assert.equal(eligibleRecipient.effects[0][10], Math.fround(26.82));
  assert.equal(isValidGameSave(state), true);

  const malformed = structuredClone(state);
  malformed.techniques.at(-1).nativeBookRecord.cond.c1.pop();
  assert.equal(isValidGameSave(malformed), false, 'nested generated conditions must preserve native lengths');
  const invalidInference = structuredClone(state);
  invalidInference.techniques.at(-1).nativeBookRecord.effectScaleConfidence = 'confirmed';
  assert.equal(isValidGameSave(invalidInference), false, 'unknown scale provenance markers must be rejected');
  const legacyScaleMarker = structuredClone(state);
  legacyScaleMarker.techniques.at(-1).nativeBookRecord.effectScaleConfidence = 'inferred-from-register-flow';
  assert.equal(isValidGameSave(legacyScaleMarker), true, 'books saved with the prior inference marker remain readable');
  const invalidTitle = structuredClone(state);
  invalidTitle.techniques.at(-1).nativeBookRecord.baseName = '錯誤名稱';
  assert.equal(isValidGameSave(invalidTitle), false, 'a recovered title must agree with its condition and effect');
  const legacyTitle = structuredClone(state);
  legacyTitle.techniques.at(-1).nativeBookRecord.titleKnown = false;
  delete legacyTitle.techniques.at(-1).nativeBookRecord.baseName;
  assert.equal(isValidGameSave(legacyTitle), true, 'earlier partial books remain readable without inventing a title');

  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  assert.equal(saveGame(state, storage), true);
  const reloaded = loadSavedGame(storage);
  assert.deepEqual(reloaded.techniques.at(-1).nativeBookRecord, completed.technique.nativeBookRecord);
  assert.deepEqual(reloaded.techniques.at(-1).nativeEffectRecipients, completed.technique.nativeEffectRecipients);
});

test('merit upgrade is resource-gated and flows back into the recovered chance term', () => {
  const state = game();
  const person = state.disciples[0];
  person.tags = [];
  state.config.breakthroughRates[0][person.layer] = 70;
  const before = breakthroughRate(state, person).rate;
  assert.equal(upgradeBreakthroughMerit(state).ok, false);
  state.resources.merit = 5;
  state.nativeRootEffectKnown = true;

  assert.equal(upgradeBreakthroughMerit(state).ok, true);
  assert.equal(state.resources.merit, 0);
  assert.equal(state.meritLevels.breakthrough, 1);
  assert.equal(state.nativeRootEffectKnown, false,
    'a prototype merit upgrade invalidates import-time root-effect certainty until its native sf write is mapped');
  assert.equal(breakthroughRate(state, person).rate, before + 1);
});

test('combat starts a saved six-xun fightbar and settles native rewards on the zero tick', () => {
  const state = game();
  const control = game();
  for (const candidate of [state, control]) {
    const floats = {
      money: candidate.resources.stones,
      people: candidate.resources.protectedPeople,
      grass0: candidate.resources.herbs,
      rock0: candidate.resources.ore,
    };
    candidate.nativeFloats = floats;
    candidate.nativeSaveMaps = {
      floats,
      ints: { peoples: 321, waimen: 3, championtime: 1 },
      flags: {},
    };
  }
  const stonesBefore = state.resources.stones;
  const started = fight(state, 'target-0', [], () => 0.5);
  assert.equal(started.pending, true);
  assert.equal(started.remainingXuns, NATIVE_GAME_TABLES.fighttime);
  assert.equal(started.preview.status, 'easy');
  assert.equal(state.nativeCombat.remainingXuns, 6);
  assert.equal(state.resources.stones, stonesBefore, 'starting a fight has no invented entry cost');
  assert.equal(isValidGameSave(state), true, 'an active native-shaped battle is saveable');

  const storage = new Map();
  const browserStorage = {
    getItem(key) { return storage.get(key) ?? null; },
    setItem(key, value) { storage.set(key, value); },
  };
  assert.equal(saveGame(state, browserStorage), true);
  const reloaded = loadSavedGame(browserStorage);
  assert.deepEqual(reloaded.nativeCombat, state.nativeCombat, 'the pending fightbar survives a local save reload');

  for (let xun = 1; xun <= NATIVE_GAME_TABLES.fighttime; xun += 1) {
    const result = advanceSeason(state, () => 0.5).nativeCombat;
    advanceSeason(control, () => 0.5);
    if (xun < NATIVE_GAME_TABLES.fighttime) {
      assert.equal(result.status, 'progress');
      assert.equal(result.remainingXuns, NATIVE_GAME_TABLES.fighttime - xun);
      assert.deepEqual(state.resources, control.resources,
        'the active battle adds no reward before fightbar reaches zero');
    } else {
      assert.equal(result.status, 'victory');
      assert.equal(result.previewOverride, true, 'the easy-preview branch forces the sampled settlement roll to 1');
      assert.equal(result.sampledRoll, 0.5, 'ccrect0 still consumes Random.value before the easy-preview override');
      assert.deepEqual(result.rewards.map(({ resourceId, amount }) => [resourceId, amount]), [
        [0, 100], [1, 10], [2, 100], [10, 100],
      ]);
      const victoryHistory = state.nativeHistoryEvents.find(({ eventId }) => eventId === 1);
      assert.deepEqual(victoryHistory?.payload, [1, 0, 0, 100, 1, 10, 2, 100, 10, 100],
        'root.addhistorya receives the victory event, target index, and complete rolled reward pairs');
      assert.equal(victoryHistory?.relatedTargetIndex, 0);
      assert.equal(isValidGameSave(state), true, 'the captured victory-history payload passes save validation');
    }
  }
  assert.equal(state.nativeCombat, null);
  assert.equal(state.nativeFightTargets[0], true);
  assert.equal(state.resources.stones, control.resources.stones + 100);
  assert.equal(state.resources.protectedPeople, control.resources.protectedPeople + 10,
    'fightreward type 1 adds to the people balance');
  assert.ok(Math.abs(state.nativeFloats.grass0 - control.nativeFloats.grass0 - 100) < 0.01,
    'fightreward type 2 writes grass0 with native float32 rounding');
  assert.ok(Math.abs(state.nativeFloats.rock0 - control.nativeFloats.rock0 - 100) < 0.01,
    'fightreward type 10 writes rock0 with native float32 rounding');
  assert.equal(state.nativeFloats.money, state.resources.stones);
  assert.equal(state.nativeFloats.people, state.resources.protectedPeople);
  assert.equal(state.nativeSaveMaps.ints.peoples, control.nativeSaveMaps.ints.peoples,
    'the fightreward people balance does not add an extra amount to the separate population aggregate');
  assert.equal(state.nativeSaveMaps.ints.waimen, control.nativeSaveMaps.ints.waimen,
    'the fightreward people balance does not modify the separate outer-capacity value');
  assert.equal(state.nativeFloats.grass0, state.resources.herbs);
  assert.equal(state.nativeFloats.rock0, state.resources.ore);
  assert.equal(state.nativeSaveMaps.flags.fighttar0, true);
  assert.equal(state.nativeSaveMaps.ints.fightbar, 0);
  assert.equal(state.nativeSaveMaps.ints.fighttar, 0);
  assert.deepEqual(NATIVE_FIGHT_REWARD_LEDGER_KEYS, NATIVE_SECRET_REALM_REWARD_LEDGER_KEYS,
    'fightreward and secret-realm ledger maps have matching keys but separate evidence');
});

test('combat settlement rejects invalid outcome and reward samples before applying combat state', () => {
  const prepareFight = (previewStatus) => {
    const state = game();
    const floats = {
      money: state.resources.stones,
      people: state.resources.protectedPeople,
      grass0: state.resources.herbs,
      rock0: state.resources.ore,
    };
    state.nativeFloats = floats;
    state.nativeSaveMaps = { floats, ints: { waimen: 3, championtime: 1, fightbar: 1 }, flags: {} };
    const started = fight(state, 'target-0', [], () => 0.5);
    assert.equal(started.pending, true);
    state.nativeCombat.previewStatus = previewStatus;
    state.nativeCombat.remainingXuns = 1;
    state.nativeSaveMaps.ints.fightbar = 1;
    return state;
  };
  const makeRng = ({ invalidOutcome = false, invalidReward = false } = {}) => {
    const isCombatSettlement = () => new Error().stack?.includes('advanceNativeCombatForXun') === true;
    const rng = () => (invalidOutcome && isCombatSettlement() ? null : 0.5);
    rng.rangeInt = (minInclusive) => minInclusive;
    rng.rangeFloat = (minInclusive, maxInclusive) => (
      invalidReward && isCombatSettlement() ? null : (minInclusive + maxInclusive) / 2
    );
    return rng;
  };

  const invalidOutcomeState = prepareFight('ordinary');
  const invalidOutcome = advanceSeason(invalidOutcomeState, makeRng({ invalidOutcome: true })).nativeCombat;
  assert.equal(invalidOutcome.status, 'unknown-rng');
  assert.match(invalidOutcome.reason, /combat-settlement-roll/);
  assert.equal(invalidOutcomeState.nativeCombat.remainingXuns, 1,
    'an invalid settlement outcome leaves the pending fightbar available for explicit resolution');
  assert.equal(invalidOutcomeState.nativeSaveMaps.ints.fightbar, 1);
  assert.equal(invalidOutcomeState.nativeSaveMaps.flags.fighttar0, undefined);
  assert.equal(invalidOutcomeState.nativeHistoryEvents.some(({ eventId }) => eventId === 1), false);

  const invalidRewardState = prepareFight('easy');
  const invalidReward = advanceSeason(invalidRewardState, makeRng({ invalidReward: true })).nativeCombat;
  assert.equal(invalidReward.status, 'unknown-rng');
  assert.match(invalidReward.reason, /combat-settlement-reward/);
  assert.equal(invalidRewardState.nativeCombat.remainingXuns, 1,
    'invalid victory reward samples must not consume the fightbar settlement');
  assert.equal(invalidRewardState.nativeSaveMaps.ints.fightbar, 1);
  assert.equal(invalidRewardState.nativeSaveMaps.flags.fighttar0, undefined);
  assert.equal(invalidRewardState.nativeHistoryEvents.some(({ eventId }) => eventId === 1), false);
  assert.equal(isValidGameSave(invalidOutcomeState), true);
  assert.equal(isValidGameSave(invalidRewardState), true);
});

test('combat settlement reads the native atk ledger refreshed by healing during the fight', () => {
  const state = game();
  const member = state.disciples.find(({ id }) => id === 2);
  member.nativeJob = 0;
  member.job = 'cultivate';
  member.attack = 1;
  member.maxAttack = 32;
  state.resources.pillItems[0] = 50;
  state.resources.pills = 52;

  const started = fight(state, 'target-1', [member.id], () => 0.5);
  assert.equal(started.pending, true);
  assert.equal(state.nativeCombat.teamAttack, 39, 'dispatch records the opening team attack');
  assert.equal(state.nativeFloats.atk, 39, 'showfightatk creates the live ledger for a new prototype game');

  for (let xun = 0; xun < NATIVE_GAME_TABLES.fighttime - 1; xun += 1) {
    advanceSeason(state, () => 0.5);
  }
  assert.equal(state.nativeFloats.atk, 39,
    'ordinary xun recovery does not rewrite root.floats["atk"] without showfightatk');

  const treatment = healAll(state, [member.id]);
  assert.equal(treatment.ok, true);
  const currentAttack = getFightTeamStats(state, [member.id]).currentAttack;
  assert.equal(state.nativeFloats.atk, currentAttack,
    'the native healall tail refreshes the attack ledger after treatment');
  assert.ok(currentAttack > 64);
  assert.ok(gameApi.getNativeCombatSettlementThreshold(160, started.teamPower, 80) > 0.5,
    'the dispatch snapshot would still predict defeat for this sampled roll');
  assert.ok(gameApi.getNativeCombatSettlementThreshold(160, currentAttack, 80) < 0.5,
    'the refreshed ledger predicts victory at the same sampled roll');

  const draws = [0, 0.5];
  const result = advanceSeason(state, () => draws.shift() ?? 0.5).nativeCombat;
  assert.equal(result.status, 'victory');
  assert.equal(result.teamAttack, currentAttack);
  assert.equal(result.teamAttackAtDispatch, started.teamPower);
  assert.equal(result.teamAttackSource, 'native-float-ledger');
});

test('zero-valued native fight rewards still materialize each touched float ledger key', () => {
  const state = game();
  const floats = {};
  state.nativeFloats = floats;
  state.nativeSaveMaps = { floats, ints: { waimen: 3, championtime: 1 }, flags: {} };

  const started = fight(state, 'target-7', [], () => 0.5);
  assert.equal(started.pending, true);
  // Exercise the settlement's already-pinned easy-preview override with a
  // strong native atk snapshot so all eight target-7 rewards reach victory.
  state.nativeCombat.previewStatus = 'easy';
  state.nativeCombat.teamAttack = 1_000_000;
  floats.atk = 1_000_000;
  for (let xun = 0; xun < NATIVE_GAME_TABLES.fighttime - 1; xun += 1) {
    advanceSeason(state, () => 0.5);
  }
  const existingKeys = new Set(Object.keys(floats));
  const existingValues = new Map(Object.entries(floats));
  const resourceKeys = ['grass5', 'grass6', 'grass7', 'rock5', 'rock6', 'rock7'];
  for (const key of resourceKeys) assert.equal(existingKeys.has(key), false);
  const drawCount = 2 + NATIVE_GAME_TABLES.fightreward[7].length / 2;
  const draws = [0, 0, ...Array(drawCount - 2).fill(1)];
  const result = advanceSeason(state, () => draws.length ? draws.shift() : 1).nativeCombat;

  assert.equal(result.status, 'victory');
  assert.deepEqual(result.rewards, [], 'zero amounts are not shown as acquired resources');
  assert.deepEqual(state.nativeHistoryEvents.find(({ eventId }) => eventId === 1)?.payload,
    [1, 7, ...NATIVE_GAME_TABLES.fightreward[7].flatMap((resourceId, index, row) => (
      index % 2 === 0 ? [resourceId, 0] : []
    ))],
    'the native history array keeps every reward pair even when the rolled amount is zero');
  for (const key of resourceKeys) {
    assert.equal(Object.hasOwn(floats, key), true, `${key} is written even when its reward roll truncates to zero`);
    assert.equal(floats[key], existingKeys.has(key) ? existingValues.get(key) : 0);
  }
});

test('combat rewards update the retained native float map when the projected ledger is unknown', () => {
  const state = game();
  state.disciples = [];
  state.workforceCounts = { herbs: 0, mining: 0, guard: 0, alchemy: 0, forge: 0 };
  state.nativeWorkRosterCounts = {};
  state.nativeFloats = null;
  state.nativeSaveMaps = { floats: { atk: 10_000 }, ints: { waimen: 3, championtime: 1, fightbar: 1 }, flags: {} };
  state.nativeCombat = {
    targetIndex: 0,
    remainingXuns: 1,
    teamAttack: 10_000,
    previewStatus: 'easy',
    startedAt: state.seasonCount,
  };

  assert.deepEqual({
    stones: state.resources.stones,
    herbs: state.resources.herbs,
    ore: state.resources.ore,
  }, { stones: 160, herbs: 28, ore: 18 },
  'prototype resource estimates are not balances in the retained native float map');

  const draws = [0, 0, ...Array(NATIVE_GAME_TABLES.fightreward[0].length / 2).fill(1)];
  const result = advanceSeason(state, () => draws.shift() ?? 1).nativeCombat;

  assert.equal(result.status, 'victory');
  assert.deepEqual(state.nativeSaveMaps.floats, {
    atk: 10_000,
    peoplespeed: 0,
    money: 0,
    people: 0,
    grass0: 0,
    rock0: 0,
  }, 'the known native dictionary receives every zero reward even when nativeFloats is null');
  assert.deepEqual(state.nativeFloats, state.nativeSaveMaps.floats,
    'the live ledger is initialized from and kept aligned with the retained map');
  assert.deepEqual({
    stones: state.resources.stones,
    protectedPeople: state.resources.protectedPeople,
    herbs: state.resources.herbs,
    ore: state.resources.ore,
  }, { stones: 0, protectedPeople: 0, herbs: 0, ore: 0 },
  'the visible resource projection follows the native zero balances');
});

test('combat reward fallback reads an existing retained native float balance', () => {
  const state = game();
  state.disciples = [];
  state.workforceCounts = { herbs: 0, mining: 0, guard: 0, alchemy: 0, forge: 0 };
  state.nativeWorkRosterCounts = {};
  state.nativeFloats = null;
  state.nativeSaveMaps = {
    floats: { atk: 10_000, money: 5 },
    ints: { waimen: 3, championtime: 1, fightbar: 1 },
    flags: {},
  };
  state.nativeCombat = {
    targetIndex: 0,
    remainingXuns: 1,
    teamAttack: 10_000,
    previewStatus: 'easy',
    startedAt: state.seasonCount,
  };

  const result = advanceSeason(state, () => 0.5).nativeCombat;

  assert.equal(result.status, 'victory');
  assert.equal(state.nativeSaveMaps.floats.money, 105,
    'a known saved balance is the add base instead of the estimated display balance');
  assert.equal(state.nativeFloats.money, 105);
  assert.equal(state.resources.stones, 105);
});

test('combat settlement uses the native zero default when a known float map lacks atk', () => {
  const state = game();
  state.disciples = [];
  state.workforceCounts = { herbs: 0, mining: 0, guard: 0, alchemy: 0, forge: 0 };
  state.nativeWorkRosterCounts = {};
  state.nativeFloats = null;
  state.nativeSaveMaps = { floats: {}, ints: { waimen: 3, championtime: 1, fightbar: 1 }, flags: {} };
  state.nativeCombat = {
    targetIndex: 0,
    remainingXuns: 1,
    teamAttack: 10_000,
    previewStatus: 'easy',
    startedAt: state.seasonCount,
  };

  const draws = [0, 0];
  const result = advanceSeason(state, () => draws.shift() ?? 0).nativeCombat;

  assert.equal(result.status, 'defeat');
  assert.equal(result.teamAttack, 0);
  assert.equal(result.teamAttackSource, 'native-float-missing-key-zero');
  assert.equal(result.lossRatio, Infinity);
  assert.deepEqual(result.rewards, []);
});

test('combat defeat damages every live native role -1/1 fighter and skips other roles', () => {
  const state = game();
  const squadMember = state.disciples.find(({ id }) => id === 2);
  squadMember.job = 'guard';
  squadMember.nativeJob = -1;
  squadMember.guest = false;
  const otherRole = state.disciples.find(({ id }) => id === 4);
  otherRole.nativeJob = 4;
  otherRole.attack = 30;
  const started = fight(state, 'target-1', [squadMember.id], () => 0.99);
  assert.equal(started.preview.status, 'ordinary');

  for (let xun = 0; xun < 5; xun += 1) advanceSeason(state, () => 0.99);
  const rolls = [0, 0];
  const result = advanceSeason(state, () => rolls.length ? rolls.shift() : 0.99).nativeCombat;
  assert.equal(result.status, 'defeat');
  assert.equal(result.rangeInt, 80);
  assert.equal(result.sampledRoll, 0);
  assert.deepEqual(result.losses.map(({ personId }) => personId), [1, 2],
    'loss processing scans all live role -1/1 people, including the sect master');
  assert.ok(result.losses.every(({ attack, previousAttack }) => attack < previousAttack));
  assert.equal(result.losses.some(({ personId }) => personId === otherRole.id), false,
    'a live person outside native roles -1 and 1 is untouched');
  assert.equal(result.deaths.length, 0);
  assert.equal(state.nativeCombat, null);
});

test('combat cannot start when a loss-eligible person has an incomplete tag list', () => {
  const state = game();
  const squadMember = state.disciples.find(({ id }) => id === 2);
  squadMember.job = 'guard';
  squadMember.nativeJob = -1;
  squadMember.tags = [12];
  squadMember.nativeTagsKnown = false;

  const result = fight(state, 'target-1', [squadMember.id], () => 0.99);

  assert.equal(result.ok, false);
  assert.equal(result.status, 'unknown-native-tags');
  assert.equal(result.personId, squadMember.id);
  assert.equal(state.nativeCombat, null);

  const pendingState = game();
  const pendingFighter = pendingState.disciples[1];
  pendingFighter.nativeJob = -1;
  pendingFighter.tags = [];
  pendingFighter.nativeTagsKnown = false;
  pendingFighter.attack = pendingFighter.maxAttack;
  pendingState.nativeCombat = {
    targetIndex: 0,
    remainingXuns: 1,
    teamAttack: 0,
    previewStatus: 'ordinary',
    startedAt: pendingState.seasonCount,
  };
  const attackBeforeSettlement = pendingFighter.attack;
  const pendingResult = advanceSeason(pendingState, () => 0.99).nativeCombat;
  assert.equal(pendingResult.status, 'unknown-native-tags',
    'a loaded fightbar also pauses before applying an unresolved tag-12 death branch');
  assert.equal(pendingState.nativeCombat.remainingXuns, 1);
  assert.equal(pendingFighter.attack, attackBeforeSettlement);
  assert.equal(pendingFighter.alive, true);
  assert.equal(isValidGameSave(pendingState), true,
    'the explicit unresolved-protection marker remains saveable with the pending native fight');
});

test('combat defeat applies tag-12 event 102 protection and native death handling', () => {
  const state = game();
  const master = state.disciples[0];
  master.tags = [12];
  const squadMember = state.disciples.find(({ id }) => id === 2);
  squadMember.job = 'guard';
  squadMember.nativeJob = -1;
  squadMember.guest = false;
  squadMember.nativeRelationshipsKnown = true;
  squadMember.apprenticeIds = [];
  squadMember.nativeLegacyId = -1;
  squadMember.nativeLegacyIdKnown = true;
  markCompleteNativeRelationships(squadMember);
  const started = fight(state, 'target-1', [squadMember.id], () => 0.99);
  assert.equal(started.preview.status, 'ordinary');

  for (let xun = 0; xun < 5; xun += 1) advanceSeason(state, () => 0.99);
  // Force a controlled ordinary-preview ratio above 1. Native ccrect0 stores
  // the resulting negative _atk before tag-12 protection or person.dead.
  state.nativeCombat.teamAttack = 20;
  state.nativeFloats.atk = 20;
  state.nativeCombat.previewStatus = 'ordinary';
  master.attack = 20;
  squadMember.attack = 30;
  const draws = [0, 0];
  const result = advanceSeason(state, () => draws.length ? draws.shift() : 0.99).nativeCombat;
  assert.equal(result.status, 'defeat');
  assert.deepEqual(result.losses.map(({ attack }) => attack), [-12, -18],
    'the native signed FCVTZS result is written before survivor/death handling');
  assert.deepEqual(result.protectedSurvivors, [master.id]);
  assert.deepEqual(result.deaths, [squadMember.id]);
  assert.equal(master.attack, 2,
    'tag-12 restores attack to 1, then the same xun adday recovery restores 1 more point');
  assert.equal(master.nativeHistoryEvents.at(-1).eventId, gameApi.NATIVE_COMBAT_TAG12_SURVIVAL_EVENT);
  assert.equal(master.nativeHistoryEvents.at(-1).season, '第 1 年 2 月下旬');
  assert.deepEqual(master.nativeHistoryEvents.at(-1).payload, [102]);
  assert.equal(master.nativeHistoryEvents.at(-1).payloadOffset, 1);
  assert.deepEqual(master.nativeHistoryEvents.at(-1).nativeInputPayload, [1, 102]);
  assert.equal(squadMember.alive, false);
  assert.equal(squadMember.attack, -18, 'person.dead marks the disciple dead without clamping the combat-written attack');
  assert.deepEqual(squadMember.nativeHistoryEvents.map(({ eventId }) => eventId), [2, 20],
    'native caller event 2 precedes person.deadfly no-heir event 20');
  assert.equal(squadMember.nativeJob, 0, 'the native defeat branch clears job -1 before person.dead');
  assert.deepEqual(state.nativeHistoryEvents.filter(({ relatedPersonId }) => relatedPersonId === squadMember.id)
    .map(({ eventId }) => eventId), [2, 20],
  'with a known empty apprentice roster, combat death runs person.deadfly and adds native no-heir event 20 after caller event 2');
  const nativeDeadEffects = result.deathSideEffects.find(({ personId }) => personId === squadMember.id);
  assert.equal(nativeDeadEffects.status, 'applied-known-death-side-effects');
  assert.equal(nativeDeadEffects.equipmentEffect.eventId, 20);
  assert.equal(nativeDeadEffects.legacyEffect.status, 'no-native-legacy');
  assert.equal(nativeDeadEffects.relationEffects.length, 0);
  assert.deepEqual(nativePersonDeathEvidence.person_dead.ordered_effects, [
    'set live false',
    'return early for guests',
    'call person.deadfly',
    'process partner, refriends, master, parents, apprentices, and children',
  ]);
  assert.deepEqual(nativeDeadEffects.unresolvedApprenticePersonIds, []);
  assert.deepEqual(nativeDeadEffects.unresolvedLegacyPersonIds, []);
  assert.deepEqual(nativeDeadEffects.unresolvedRelationshipIds, []);
  assert.equal(isValidGameSave(state), true, 'combat death and tag-12 histories remain valid in saves');
});

test('combat defeat saturates out-of-range FCVTZS losses to signed Int32 bounds', () => {
  const state = game();
  const master = state.disciples[0];
  master.tags = [12];
  const squadMember = state.disciples.find(({ id }) => id === 2);
  squadMember.job = 'guard';
  squadMember.nativeJob = -1;
  squadMember.guest = false;
  squadMember.nativeRelationshipsKnown = true;
  squadMember.apprenticeIds = [];
  squadMember.nativeLegacyId = -1;
  squadMember.nativeLegacyIdKnown = true;

  fight(state, 'target-1', [squadMember.id], () => 0.99);
  for (let xun = 0; xun < 5; xun += 1) advanceSeason(state, () => 0.99);
  state.nativeCombat.teamAttack = 1e-8;
  state.nativeFloats.atk = 1e-8;
  state.nativeCombat.previewStatus = 'ordinary';
  master.attack = 20;
  squadMember.attack = 30;
  const draws = [0, 0.99];
  const result = advanceSeason(state, () => draws.length ? draws.shift() : 0.99).nativeCombat;

  assert.equal(result.status, 'defeat');
  assert.deepEqual(result.losses.map(({ attack }) => attack), [-0x80000000, -0x80000000]);
  assert.equal(master.attack, 2, 'tag-12 sets 1 before same-xun adday recovery restores one point');
  assert.equal(squadMember.attack, -0x80000000,
    'the deceased record retains the signed Int32 minimum written by FCVTZS');
  assert.equal(squadMember.alive, false);
});

test('v23 saves migrate misclassified fight reward type 1 into the people balance', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const oldSave = game();
  oldSave.version = 23;
  oldSave.resources.protectedPeople = 65;
  oldSave.resources.nativeItems = { 1: 10, 2: 100 };
  oldSave.nativeFloats = { people: 65, money: 20 };
  values.set(VERSION_23_SAVE_KEY, JSON.stringify(oldSave));

  const migrated = loadSavedGame(storage);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.equal(migrated.resources.protectedPeople, 75);
  assert.deepEqual(migrated.resources.nativeItems, { 2: 100 });
  assert.equal(migrated.nativeFloats.people, 75, 'an imported float ledger stays aligned with its visible balance');
  assert.equal(JSON.parse(values.get(SAVE_KEY)).resources.protectedPeople, 75);
});

test('v24 saves preserve active W3-W6 counts and synchronize imported native ints', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const oldSave = game();
  oldSave.version = 24;
  oldSave.workforceCounts = { herbs: 4, mining: 0, alchemy: 2, forge: 0 };
  oldSave.nativeSaveMaps = { flags: {}, floats: {}, ints: { w3: 1, w5: 0 } };
  const rolesBefore = oldSave.disciples.map(({ id, nativeJob }) => [id, nativeJob]);
  values.set(VERSION_24_SAVE_KEY, JSON.stringify(oldSave));

  const migrated = loadSavedGame(storage);

  assert.equal(SAVE_VERSION, 26);
  assert.equal(migrated.version, 26);
  assert.deepEqual(migrated.workforceCounts, { herbs: 4, mining: 0, alchemy: 2, forge: 0 });
  assert.deepEqual(migrated.nativeSaveMaps.ints, { w3: 4, w5: 2 },
    'the prior active projection overwrites stale values and leaves matching missing zero keys absent');
  assert.deepEqual(migrated.disciples.map(({ id, nativeJob }) => [id, nativeJob]), rolesBefore,
    'v24 reconciliation does not assign named disciples');
  assert.equal(isValidGameSave(migrated), true);
  assert.equal(JSON.parse(values.get(SAVE_KEY)).version, 26,
    'the migrated save is persisted under the v26 key');

  const freshPrototype = game();
  freshPrototype.version = 24;
  const localOnly = migrateGameSave(freshPrototype);
  assert.equal(localOnly.nativeSaveMaps, undefined,
    'a local prototype save without native maps does not get an invented ledger');
  assert.deepEqual(localOnly.workforceCounts, freshPrototype.workforceCounts);
});

test('v25 saves migrate while preserving the optional native dojob1 field', () => {
  const oldSave = game();
  oldSave.version = 25;
  oldSave.disciples[0].nativeDojob1 = true;
  delete oldSave.disciples[1].nativeDojob1;

  const migrated = migrateGameSave(oldSave);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.equal(migrated.disciples[0].nativeDojob1, true);
  assert.equal(Object.hasOwn(migrated.disciples[1], 'nativeDojob1'), false,
    'migration keeps unavailable source flags unknown instead of inventing false');
  assert.equal(isValidGameSave(migrated), true);

  const values = new Map([[VERSION_25_SAVE_KEY, JSON.stringify(oldSave)]]);
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const loaded = loadSavedGame(storage);
  assert.equal(loaded.version, SAVE_VERSION);
  assert.equal(JSON.parse(values.get(SAVE_KEY)).version, SAVE_VERSION,
    'loading from the v25 key persists the migrated save under the v26 key');
});

test('sect-master handover writes native role mappings and event 139 for a valid candidate', () => {
  const state = game();
  const oldMaster = state.disciples[0];
  const nextMaster = state.disciples[1];
  nextMaster.nativeJob = 20;
  state.nativeSaveMaps = {
    ints: { job1: oldMaster.id, work2tar0boss: nextMaster.id },
    floats: {},
  };

  assert.equal(gameApi.assignSectMaster(state, nextMaster.id), true);
  assert.equal(state.sectMasterId, nextMaster.id);
  assert.equal(state.nativeSaveMaps.ints.job1, nextMaster.id);
  assert.equal(state.nativeSaveMaps.ints.work2tar0boss, -1,
    'the incoming leader’s previous native role key is released');
  assert.equal(oldMaster.nativeJob, 0);
  assert.equal(nextMaster.nativeJob, 1);
  assert.equal(nextMaster.nativeDojob1, true);
  assert.equal(state.nativeHistoryEvents.at(-1).eventId, 139);
  assert.deepEqual(state.nativeHistoryEvents.at(-1).payload, [139, nextMaster.id]);
  assert.equal(nextMaster.nativeHistoryEvents.at(-1).eventId, 139);
  assert.deepEqual(nextMaster.nativeHistoryEvents.at(-1).payload, [139]);
  assert.equal(isValidGameSave(state), true);

  assert.equal(gameApi.assignSectMaster(state, nextMaster.id), true,
    'the native callback has no identity short-circuit, so selecting the current leader still follows its event route');
  assert.deepEqual(state.nativeHistoryEvents.map(({ eventId }) => eventId), [139, 139]);
  assert.equal(state.nativeSaveMaps.ints.work2tar0boss, -1);
});

test('sect-master handover rejects underage or unavailable candidates without mutating the save', () => {
  const state = game();
  assert.equal(Object.hasOwn(state.disciples[0], 'nativeDojob1'), false,
    'a fresh local person keeps the unobserved native field unknown');
  const candidate = state.disciples[1];
  candidate.age = 14;
  const before = structuredClone(state);

  assert.equal(gameApi.assignSectMaster(state, candidate.id), false);
  assert.deepEqual(state, before);

  candidate.age = 15.5;
  const fractionalAge = structuredClone(state);
  assert.equal(gameApi.assignSectMaster(state, candidate.id), false,
    'the native picker compares an integer _age field against 15');
  assert.deepEqual(state, fractionalAge);

  delete candidate.age;
  const unknownAge = structuredClone(state);
  assert.equal(gameApi.assignSectMaster(state, candidate.id), false,
    'an absent native age stays unknown instead of defaulting to 18');
  assert.deepEqual(state, unknownAge);

  candidate.age = 15;
  candidate.nativeAgeKnown = false;
  const markedUnknownAge = structuredClone(state);
  assert.equal(gameApi.assignSectMaster(state, candidate.id), false,
    'an age explicitly marked unknown cannot pass the handover age gate');
  assert.deepEqual(state, markedUnknownAge);
  delete candidate.nativeAgeKnown;

  candidate.age = 15;
  candidate.onevent = true;
  const unavailable = structuredClone(state);
  assert.equal(gameApi.assignSectMaster(state, candidate.id), false);
  assert.deepEqual(state, unavailable);
});

test('local save round-trip rejects absent, malformed, and unsupported saves', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const state = game();

  assert.equal(isValidGameSave(state), true);
  const legacyShape = structuredClone(state);
  delete legacyShape.disciples[0].maxAttack;
  delete legacyShape.disciples[0].agecount;
  delete legacyShape.disciples[0].nativeEffectsKnown;
  assert.equal(isValidGameSave(legacyShape), true, 'current saves without optional native fields remain valid');
  const invalidEffectKnowledge = structuredClone(state);
  invalidEffectKnowledge.disciples[0].nativeEffectsKnown = 'true';
  assert.equal(isValidGameSave(invalidEffectKnowledge), false, 'native-effect knowledge metadata must remain boolean');
  const invalidPartnerKnowledge = structuredClone(state);
  invalidPartnerKnowledge.disciples[0].nativePartnerKnown = 'true';
  assert.equal(isValidGameSave(invalidPartnerKnowledge), false, 'native-partner knowledge metadata must remain boolean');
  const invalidAge = structuredClone(state);
  invalidAge.disciples[0].age = '18';
  assert.equal(isValidGameSave(invalidAge), false, 'optional auto-lineup age data must use the native integer shape');
  const invalidAgecount = structuredClone(state);
  invalidAgecount.disciples[0].agecount = 0x80000000;
  assert.equal(isValidGameSave(invalidAgecount), false, 'native age counters must fit the signed 32-bit field');
  assert.equal(loadSavedGame(storage), null);
  assert.equal(saveGame(state, storage), true);
  assert.equal(values.has(SAVE_KEY), true);
  assert.equal(loadSavedGame(storage).sectName, state.sectName);

  values.set(SAVE_KEY, '{');
  assert.equal(loadSavedGame(storage), null);
  values.set(SAVE_KEY, JSON.stringify({ version: 100, disciples: [], resources: {} }));
  assert.equal(loadSavedGame(storage), null);

  const truncated = structuredClone(state);
  truncated.disciples[0].effects[1] = [0];
  assert.equal(isValidGameSave(truncated), false);
  values.set(SAVE_KEY, JSON.stringify(truncated));
  assert.equal(loadSavedGame(storage), null);

  const duplicateId = structuredClone(state);
  duplicateId.disciples[1].id = duplicateId.disciples[0].id;
  assert.equal(isValidGameSave(duplicateId), false);
});

test('sect history cards are session-only while personal history remains in local saves', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const state = game();
  const sectEvent = {
    eventId: 93, relatedPersonId: 1, payload: [93, 1], season: '第 1 年・春',
    nativeYear: 1, nativeYearKnown: true,
  };
  const personalEvent = {
    eventId: 93, payloadOffset: 1, payload: [93], nativeInputPayload: [1, 93],
    nativeTimeValue: null, nativeTimeKnown: false, season: '第 1 年・春',
    nativeYear: 1, nativeYearKnown: true,
  };
  state.nativeHistoryEvents.push(sectEvent);
  state.disciples[0].nativeHistoryEvents.push(personalEvent);

  assert.equal(saveGame(state, storage), true);
  assert.deepEqual(state.nativeHistoryEvents, [sectEvent], 'saving does not clear the in-session event feed');
  assert.deepEqual(JSON.parse(values.get(SAVE_KEY)).nativeHistoryEvents, [],
    'the persisted game snapshot omits the sect UI event feed');
  const loaded = loadSavedGame(storage);
  assert.deepEqual(loaded.nativeHistoryEvents, [], 'loading begins with an empty sect event feed');
  assert.deepEqual(loaded.disciples[0].nativeHistoryEvents, [personalEvent],
    'person-bound history survives the same round trip');

  values.set(SAVE_KEY, JSON.stringify({ ...state, nativeHistoryEvents: [sectEvent] }));
  assert.deepEqual(loadSavedGame(storage).nativeHistoryEvents, [sectEvent],
    'previous-version prototype saves keep their existing feed available for one migration session');

  const legacyState = game();
  const legacyPersonalEvent = {
    eventId: 93, nativeTimeValue: null, nativeTimeKnown: false, season: '第 1 年・春',
    nativeYear: 1, nativeYearKnown: true,
  };
  legacyState.disciples[0].nativeHistoryEvents.push(legacyPersonalEvent);
  assert.equal(isValidGameSave(legacyState), true, 'pre-mapping event 93 records remain valid');
  assert.equal(saveGame(legacyState, storage), true);
  assert.deepEqual(loadSavedGame(storage).disciples[0].nativeHistoryEvents.at(-1), legacyPersonalEvent,
    'older event 93 records without an explicit payload survive local save migration');
});

test('legacy v1 saves migrate to exact native tables and the native stage shape', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const oldSave = game();
  oldSave.version = 1;
  oldSave.config.expThresholds = [80, 145, 230, 340, 475, 640, 835, 1060, 1320];
  oldSave.config.breakthroughRates = Array.from({ length: 9 }, () => Array(10).fill(50));
  delete oldSave.resources.nativeItems;
  delete oldSave.resources.pillItems;
  oldSave.disciples[2].realm = 2;
  oldSave.disciples[2].layer = 9;
  values.set(LEGACY_SAVE_KEY, JSON.stringify(oldSave));

  const migrated = loadSavedGame(storage);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.deepEqual(migrated.config.expThresholds, PROTOTYPE_CONFIG.expThresholds);
  assert.deepEqual(migrated.config.breakthroughRates, PROTOTYPE_CONFIG.breakthroughRates);
  assert.equal(migrated.config.danBuff, PROTOTYPE_CONFIG.danBuff);
  assert.equal(migrated.config.partnerBuff, PROTOTYPE_CONFIG.partnerBuff);
  assert.equal(migrated.disciples[2].layer, 3);
  assert.deepEqual(migrated.resources.nativeItems, {});
  assert.equal(isValidGameSave(migrated), true);
  assert.equal(JSON.parse(values.get(SAVE_KEY)).version, SAVE_VERSION);
});

test('existing v2 saves receive corrected native coefficients without remapping their stages', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const oldSave = game();
  oldSave.version = 2;
  oldSave.config.danBuff = 6;
  oldSave.config.partnerBuff = 4;
  delete oldSave.resources.nativeItems;
  delete oldSave.resources.pillItems;
  oldSave.disciples[2].realm = 2;
  oldSave.disciples[2].layer = 3;
  values.set(VERSION_2_SAVE_KEY, JSON.stringify(oldSave));
  values.set(SAVE_KEY, '{');

  const migrated = loadSavedGame(storage);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.deepEqual(migrated.config.breakthroughRates, PROTOTYPE_CONFIG.breakthroughRates);
  assert.equal(migrated.config.danBuff, 5);
  assert.equal(migrated.config.partnerBuff, 5);
  assert.equal(migrated.disciples[2].layer, 3);
  assert.deepEqual(migrated.resources.nativeItems, {});
  assert.equal(JSON.parse(values.get(SAVE_KEY)).version, SAVE_VERSION);
});

test('existing v3 saves migrate the native reward ledger without losing campaign state', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const oldSave = game();
  oldSave.version = 3;
  oldSave.resources.stones = 54321;
  delete oldSave.resources.nativeItems;
  delete oldSave.resources.pillItems;
  values.set(VERSION_3_SAVE_KEY, JSON.stringify(oldSave));

  const migrated = loadSavedGame(storage);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.equal(migrated.resources.stones, 54321);
  assert.deepEqual(migrated.resources.nativeItems, {});
  assert.deepEqual(migrated.resources.pillItems, { 1: 2 });
  assert.equal(JSON.parse(values.get(SAVE_KEY)).version, SAVE_VERSION);
});

test('v4 save migration preserves the legacy pill count in its new tiered inventory', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const oldSave = game();
  oldSave.version = 4;
  oldSave.resources.pills = 7;
  delete oldSave.resources.pillItems;
  values.set(VERSION_4_SAVE_KEY, JSON.stringify(oldSave));

  const migrated = loadSavedGame(storage);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.equal(migrated.resources.pills, 7);
  assert.deepEqual(migrated.resources.pillItems, { 1: 7 });
  assert.equal(isValidGameSave(migrated), true);
});

test('v5 save migration rebuilds the native month and xun from elapsed ticks', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const oldSave = game();
  oldSave.version = 5;
  oldSave.seasonCount = 14;
  delete oldSave.month;
  delete oldSave.xun;
  values.set(VERSION_5_SAVE_KEY, JSON.stringify(oldSave));

  const migrated = loadSavedGame(storage);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.equal(migrated.seasonCount, 14);
  assert.equal(migrated.year, 1);
  assert.equal(migrated.month, 5);
  assert.equal(migrated.xun, 3);
  assert.equal(migrated.season, 1);
  assert.equal(isValidGameSave(migrated), true);
  assert.equal(JSON.parse(values.get(SAVE_KEY)).version, SAVE_VERSION);
});

test('v6 save migration upgrades job codes and removes the separate manager index', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const oldSave = game();
  oldSave.version = 6;
  delete oldSave.workManagers;
  oldSave.resources.stones = 54321;
  values.set(OLDER_SAVE_KEY, JSON.stringify(oldSave));

  const migrated = loadSavedGame(storage);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.equal(migrated.resources.stones, 54321);
  assert.equal(getNativeJobRole(migrated.disciples[1].nativeJob).id, 'herb-assistant');
  assert.equal(Object.hasOwn(migrated, 'workManagers'), false);
  assert.equal(isValidGameSave(migrated), true);
  assert.equal(JSON.parse(values.get(SAVE_KEY)).version, SAVE_VERSION);
});

test('v7 save migration seeds the existing workshop progress under its default targets', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const oldSave = game();
  oldSave.version = 7;
  oldSave.production.alchemy = 42;
  oldSave.production.forge = 73;
  oldSave.workManagers = { herbs: 2, mining: null, alchemy: null, forge: null };
  delete oldSave.productionTargets;
  delete oldSave.productionByTarget;
  delete oldSave.sectMasterId;
  values.set(OLDER_SAVE_KEY, JSON.stringify(oldSave));

  const migrated = loadSavedGame(storage);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.deepEqual(migrated.productionTargets, { alchemy: 1, forge: 0 });
  assert.deepEqual(migrated.productionByTarget, { alchemy: { 1: 42 }, forge: { 0: 73 } });
  assert.equal(migrated.disciples[1].nativeJob, 30);
  assert.equal(getWorkManager(migrated, 'herbs')?.id, 2);
  assert.equal(migrated.sectMasterId, migrated.disciples[0].id);
  assert.equal(isValidGameSave(migrated), true);
});

test('v8 save migration preserves selected targets and their separate progress', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const oldSave = game();
  oldSave.version = 8;
  oldSave.productionTargets = { alchemy: 2, forge: 3 };
  oldSave.productionByTarget = { alchemy: { 2: 41 }, forge: { 3: 73 } };
  oldSave.production = { alchemy: 41, forge: 73 };
  oldSave.workManagers = { herbs: null, mining: null, alchemy: null, forge: 2 };
  oldSave.disciples[1].job = 'forge';
  delete oldSave.sectMasterId;
  values.set(PREVIOUS_SAVE_KEY, JSON.stringify(oldSave));

  const migrated = loadSavedGame(storage);
  assert.equal(migrated.version, SAVE_VERSION);
  assert.deepEqual(migrated.productionTargets, { alchemy: 2, forge: 3 });
  assert.deepEqual(migrated.productionByTarget, { alchemy: { 2: 41 }, forge: { 3: 73 } });
  assert.equal(migrated.sectMasterId, migrated.disciples[0].id);
  assert.equal(migrated.disciples[1].nativeJob, 63,
    'the legacy forge head is migrated to the saved target-three slot');
  assert.equal(getWorkManager(migrated, 'forge', 3)?.id, 2);
  assert.equal(isValidGameSave(migrated), true);
  assert.equal(JSON.parse(values.get(SAVE_KEY)).version, SAVE_VERSION);
});

test('v9 save migration adds the native guard formation state without losing progress', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const oldSave = game();
  oldSave.version = 9;
  oldSave.resources.stones = 54321;
  delete oldSave.guardFormation;
  values.set(VERSION_9_SAVE_KEY, JSON.stringify(oldSave));

  const migrated = loadSavedGame(storage);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.deepEqual(migrated.guardFormation, { level: 0, defense: 0 });
  assert.equal(migrated.resources.stones, 54321);
  assert.equal(isValidGameSave(migrated), true);
  assert.equal(JSON.parse(values.get(SAVE_KEY)).version, SAVE_VERSION);
});

test('v10 saves migrate with relationship fields marked unknown instead of guessed', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const oldSave = game();
  oldSave.version = 10;
  oldSave.seasonCount = 36;
  for (const person of oldSave.disciples) {
    for (const key of ['nativeRelationshipsKnown', 'sexCode', 'par0', 'partner0', 'fatherId', 'motherId', 'childrenIds', 'enemy0', 'fami', 'friends', 'refriends', 'enemies']) {
      delete person[key];
    }
  }
  values.set(VERSION_10_SAVE_KEY, JSON.stringify(oldSave));

  const migrated = loadSavedGame(storage);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.equal(migrated.seasonCount, 36);
  assert.equal(migrated.disciples[0].nativeRelationshipsKnown, false);
  assert.equal(migrated.disciples[0].sexCode, null);
  assert.equal(migrated.disciples[0].par0, -1);
  assert.deepEqual(migrated.disciples[0].friends, []);
  assert.equal(isValidGameSave(migrated), true);
});

test('v11 save migration converts work manager IDs into native person job codes', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const oldSave = game();
  oldSave.version = 11;
  oldSave.workManagers = { herbs: 2, mining: 4, alchemy: null, forge: null };
  for (const person of oldSave.disciples) delete person.nativeJob;
  values.set(VERSION_11_SAVE_KEY, JSON.stringify(oldSave));

  const migrated = loadSavedGame(storage);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.equal(migrated.disciples[0].nativeJob, 1, 'the legacy sect master is inferred as the native leader');
  assert.equal(migrated.disciples[1].nativeJob, 30);
  assert.equal(migrated.disciples[3].nativeJob, 40);
  assert.equal(getWorkManager(migrated, 'herbs')?.id, 2);
  assert.equal(getWorkManager(migrated, 'mining')?.id, 4);
  assert.equal(Object.hasOwn(migrated, 'workManagers'), false);
  assert.equal(isValidGameSave(migrated), true);
  assert.equal(JSON.parse(values.get(SAVE_KEY)).version, SAVE_VERSION);
});

test('v12 single-equipment saves migrate into the native five-category slots', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const oldSave = game();
  oldSave.version = 12;
  for (const person of oldSave.disciples) {
    delete person.equipmentIds;
    person.equipmentId = null;
  }
  oldSave.disciples[1].equipmentId = 1;
  values.set(VERSION_12_SAVE_KEY, JSON.stringify(oldSave));

  const migrated = loadSavedGame(storage);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.deepEqual(migrated.disciples[1].equipmentIds, [null, null, null, 1, null],
    'a legacy accessory is assigned to the matching localized category slot');
  assert.equal(Object.hasOwn(migrated.disciples[1], 'equipmentId'), false);
  assert.equal(getEquipmentOwner(migrated, migrated.equipment.find((item) => item.id === 1)), 2);
  assert.equal(isValidGameSave(migrated), true);
  assert.equal(JSON.parse(values.get(SAVE_KEY)).version, SAVE_VERSION);
});

test('native person effect vectors keep eleven slots and v13 saves gain the two native tail slots', () => {
  const state = game();
  assert.ok(state.disciples.every((person) => person.effects.length === 3
    && person.effects.every((row) => row.length === NATIVE_PERSON_EFFECT_LENGTH)));
  assert.equal(state.rootEffect.length, NATIVE_ROOT_EFFECT_LENGTH);

  const oldSave = structuredClone(state);
  oldSave.version = 13;
  oldSave.rootEffect = oldSave.rootEffect.slice(0, 9);
  oldSave.rootEffect[8] = 3.5;
  oldSave.disciples[0].effects[0][0] = 12.5;
  oldSave.disciples[0].effects[1][8] = 4.25;
  oldSave.disciples[0].effects = oldSave.disciples[0].effects.map((row) => row.slice(0, 9));
  for (const person of oldSave.disciples.slice(1)) {
    person.effects = person.effects.map((row) => row.slice(0, 9));
  }

  const values = new Map([[VERSION_13_SAVE_KEY, JSON.stringify(oldSave)]]);
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const migrated = loadSavedGame(storage);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.equal(migrated.disciples[0].effects[0][0], 12.5);
  assert.equal(migrated.disciples[0].effects[1][8], 4.25);
  assert.deepEqual(migrated.disciples[0].effects.map((row) => row.slice(9)), [[0, 0], [0, 0], [0, 0]]);
  assert.ok(migrated.disciples.every((person) => person.effects.every((row) => row.length === 11)));
  assert.equal(migrated.rootEffect[8], 3.5);
  assert.deepEqual(migrated.rootEffect.slice(9), [0, 0]);
  assert.equal(isValidGameSave(migrated), true);
  assert.equal(JSON.parse(values.get(SAVE_KEY)).version, SAVE_VERSION);
});

test('v14 saves expand the native sect effect vector from nine entries to eleven', () => {
  const oldSave = structuredClone(game());
  oldSave.version = 14;
  oldSave.rootEffect = oldSave.rootEffect.slice(0, 9);
  oldSave.rootEffect[8] = 6.25;
  const values = new Map([[VERSION_14_SAVE_KEY, JSON.stringify(oldSave)]]);
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };

  const migrated = loadSavedGame(storage);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.equal(migrated.rootEffect.length, NATIVE_ROOT_EFFECT_LENGTH);
  assert.equal(migrated.rootEffect[8], 6.25);
  assert.deepEqual(migrated.rootEffect.slice(9), [0, 0]);
  assert.equal(isValidGameSave(migrated), true);
  assert.equal(JSON.parse(values.get(SAVE_KEY)).version, SAVE_VERSION);
});

test('native par0 processing applies reciprocal fallin gates and records a two-way friendship', () => {
  const state = game();
  const [source, candidate] = state.disciples;
  source.nativeRelationshipsKnown = true;
  source.sexCode = 3;
  source.par0 = candidate.id;
  candidate.nativeRelationshipsKnown = true;
  candidate.sexCode = 4;
  const rolls = [0.05, 0.05];

  const additions = processNativePar0RelationshipsForDisciple(state, source.id, () => rolls.shift());

  assert.equal(additions, 2);
  assert.deepEqual(source.friends, [candidate.id]);
  assert.deepEqual(candidate.friends, [source.id]);
  assert.deepEqual(source.refriends, [candidate.id]);
  assert.deepEqual(candidate.refriends, [source.id]);
});

test('native setfriends still adds the refriend direction when source friendship already exists', () => {
  const state = game();
  const [person, existingFriend] = state.disciples;
  person.nativeRelationshipsKnown = true;
  person.sexCode = 3;
  person.par0 = existingFriend.id;
  person.friends = [];
  person.refriends = [];
  existingFriend.nativeRelationshipsKnown = true;
  existingFriend.sexCode = 4;
  existingFriend.friends = [person.id];
  existingFriend.refriends = [];
  const rolls = [0, 0.99];

  const additions = processNativePar0RelationshipsForDisciple(state, person.id, () => rolls.shift());

  assert.equal(additions, 1);
  assert.deepEqual(existingFriend.friends, [person.id], 'native setfriends skips the duplicate first-direction List.Add');
  assert.deepEqual(person.refriends, [existingFriend.id], 'native setfriends still performs its independent reciprocal refriends check');
  assert.deepEqual(person.friends, []);
  assert.deepEqual(existingFriend.refriends, []);
});

test('native fallin preserves the tag-9 one-percent chance and tag-13 friend-count gate', () => {
  const state = game();
  const [source, candidate] = state.disciples;
  source.nativeRelationshipsKnown = true;
  source.sexCode = 3;
  source.tags = [9];
  source.par0 = candidate.id;
  candidate.nativeRelationshipsKnown = true;
  candidate.sexCode = 4;

  const additions = processNativePar0RelationshipsForDisciple(state, source.id, () => 0.02);

  assert.equal(additions, 1, 'the untagged return path may add its direction at 10% while tag 9 blocks this source at 1%');
  assert.deepEqual(source.friends, []);
  assert.deepEqual(candidate.friends, [source.id]);

  source.friends = [101, 102];
  candidate.friends = [201, 202];
  source.tags = [];
  candidate.tags = [];
  assert.equal(processNativePar0RelationshipsForDisciple(state, source.id, () => 0), 0);
  source.tags = [13];
  candidate.tags = [13];
  assert.equal(processNativePar0RelationshipsForDisciple(state, source.id, () => 0), 2);
});

test('native fallin rejects same-sex and known shared-ancestor pairs before drawing RNG', () => {
  const state = game();
  const [source, candidate, parent] = state.disciples;
  source.nativeRelationshipsKnown = true;
  source.sexCode = 3;
  source.par0 = candidate.id;
  candidate.nativeRelationshipsKnown = true;
  candidate.sexCode = 3;
  let draws = 0;

  assert.equal(processNativePar0RelationshipsForDisciple(state, source.id, () => { draws += 1; return 0; }), 0);
  assert.equal(draws, 0);

  candidate.sexCode = 4;
  source.fatherId = 90;
  candidate.motherId = 90;
  assert.equal(processNativePar0RelationshipsForDisciple(state, source.id, () => { draws += 1; return 0; }), 0);
  assert.equal(draws, 0);

  source.fatherId = parent.id;
  source.motherId = -1;
  source.age = 20;
  parent.fatherId = -1;
  parent.motherId = -1;
  parent.age = 40;
  parent.nativeAgeKnown = false;
  candidate.fatherId = -1;
  candidate.motherId = -1;
  candidate.age = 20;
  const unknownAge = processNativePar0RelationshipsForDisciple(state, source.id, () => { draws += 1; return 0; });
  assert.deepEqual(unknownAge, {
    status: 'unknown-inputs',
    friendshipAdditions: 0,
    relationshipStage: 'candidate-to-source',
    reason: 'parent-record-or-age-data',
  }, 'an explicitly unknown ancestor age does not produce a confident lineage result');
  assert.equal(draws, 0);
});

test('native fallin reports incomplete relationship inputs instead of claiming a no-op', () => {
  const state = game();
  const [source, candidate] = state.disciples;
  source.sexCode = 3;
  source.par0 = candidate.id;
  candidate.sexCode = 4;
  let draws = 0;

  const result = processNativePar0RelationshipsForDisciple(state, source.id, () => {
    draws += 1;
    return 0;
  });

  assert.deepEqual(result, {
    status: 'unknown-inputs',
    friendshipAdditions: 0,
    relationshipStage: 'candidate-to-source',
    reason: 'source-relationship-inputs-unknown',
  });
  assert.equal(draws, 0);
  assert.deepEqual(source.friends, []);
  assert.deepEqual(candidate.friends, []);
});

test('native clearfriends removes directly invalid friend entries without touching reciprocal state', () => {
  const state = game();
  const [source, departed, protectedPartner] = state.disciples;
  for (const person of [source, departed, protectedPartner]) {
    person.nativeRelationshipsKnown = true;
    person.sexCode = 3;
  }
  source.enemy0 = 99;
  source.friends = [departed.id, protectedPartner.id];
  departed.refriends = [source.id];
  departed.alive = false;
  departed.fami = 7;
  protectedPartner.partner0 = 77;

  assert.equal(clearNativeFriends(state, source.id), 1);
  assert.deepEqual(source.friends, [protectedPartner.id]);
  assert.deepEqual(departed.refriends, [source.id], 'the native dead-record branch removes at the source friends-list index');
});

test('native clearfriends leaves the list unchanged when a friend partner0 is only a fallback value', () => {
  const state = game();
  const [source, candidate] = state.disciples;
  source.nativeRelationshipsKnown = true;
  source.sexCode = 3;
  source.friends = [candidate.id];
  candidate.nativeRelationshipsKnown = false;
  candidate.nativePartner0Known = false;
  candidate.partner0 = -1;

  assert.equal(clearNativeFriends(state, source.id), null);
  assert.deepEqual(source.friends, [candidate.id]);
});

test('native clearfriends follows the stored _live byte without applying root.checklive roster exclusions', () => {
  const state = game();
  const [source, candidate] = state.disciples;
  source.nativeRelationshipsKnown = true;
  source.sexCode = 3;
  source.friends = [candidate.id];
  candidate.sexCode = 4;
  candidate.guest = true;
  candidate.leave = true;
  candidate.onevent = true;
  candidate.isPet = true;
  candidate.fly = true;
  candidate.alive = true;
  candidate.partner0 = -1;
  candidate.nativePartner0Known = true;
  candidate.refriends = [source.id];

  assert.equal(clearNativeFriends(state, source.id), 0);
  assert.deepEqual(source.friends, [candidate.id]);
  assert.deepEqual(candidate.refriends, [source.id]);
  assert.equal(candidate.alive, true, 'clearfriends reads _live directly and does not run root.checklive side effects');
});

test('native clearrefriends removes dead and self entries from the source list only', () => {
  const state = game();
  const [source, departed, live] = state.disciples;
  for (const person of [source, departed, live]) {
    person.nativeRelationshipsKnown = true;
    person.sexCode = 3;
  }
  source.refriends = [departed.id, source.id, live.id];
  departed.alive = false;
  departed.friends = [source.id];
  live.alive = true;
  live.friends = [source.id];

  assert.equal(clearNativeRefriends(state, source.id), 2);
  assert.deepEqual(source.refriends, [live.id]);
  assert.deepEqual(departed.friends, [source.id], 'the native direct removal does not call defriends');
  assert.deepEqual(live.friends, [source.id]);
});

test('native clearfriends calls defriends for the enemy-family exclusion and removes both directions', () => {
  const state = game();
  const [source, candidate] = state.disciples;
  source.nativeRelationshipsKnown = true;
  source.sexCode = 3;
  source.enemy0 = 99;
  source.friends = [candidate.id];
  candidate.sexCode = 4;
  candidate.fami = 7;
  candidate.alive = true;
  candidate.partner0 = -1;
  candidate.nativePartner0Known = true;
  candidate.refriends = [source.id];

  assert.equal(clearNativeFriends(state, source.id), 1);
  assert.deepEqual(source.friends, []);
  assert.deepEqual(candidate.refriends, []);
});

test('expulsion is not applied when the event-selection tag list is incomplete', () => {
  const state = game();
  const person = state.disciples[1];
  person.tags = [];
  person.nativeTagsKnown = false;
  const before = structuredClone({ person, equipment: state.equipment, log: state.log });
  let draws = 0;

  const result = expelDisciple(state, person.id, () => {
    draws += 1;
    return 0.99;
  });

  assert.equal(result.ok, false);
  assert.equal(result.status, 'unknown-native-tags');
  assert.equal(draws, 0);
  assert.deepEqual({ person, equipment: state.equipment, log: state.log }, before);
});

test('expulsion applies the recovered leave, guest, equipment, and work-state effects', () => {
  const state = game();
  const person = state.disciples[1];
  const friend = state.disciples[0];
  state.nativeSaveMaps = { ints: { work3tar0boss: person.id } };
  person.job = 'herbs';
  person.nativeJob = 30;
  person.nativeOnChange = false;
  markCompleteNativeRelationships(person);
  person.equipmentIds[3] = 1;
  state.equipment.push({
    id: 3, name: '青玉髮冠', kind: '髮冠', categoryId: 0, attack: 0, hp: 0,
    effects: Array(NATIVE_EQUIPMENT_EFFECT_LENGTH).fill(0), nativeOwner: person.id,
  });
  person.equipmentIds[0] = 3;
  person.attack = 1;
  person.sexCode = 4;
  person.friends = [friend.id];
  markCompleteNativeRelationships(friend);
  friend.sexCode = 3;
  friend.refriends = [person.id];
  const initialExperience = person.exp;
  const initialHerbs = state.resources.herbs;
  const initialLogLength = state.log.length;
  const equipmentIdsBeforeExpulsion = [...person.equipmentIds];
  const effectsBeforeExpulsion = structuredClone(person.effects);

  const result = expelDisciple(state, person.id, () => 0.99);

  assert.equal(result.ok, true);
  assert.equal(person.leave, true);
  assert.equal(person.guest, true);
  assert.equal(person.nativeOnChange, true, 'native exile setters mark the changed person dirty');
  assert.deepEqual(person.equipmentIds, equipmentIdsBeforeExpulsion,
    'person.exile/leavec0 retains equipment-slot references');
  assert.deepEqual(person.effects, effectsBeforeExpulsion,
    'the exile route does not invoke itemtohome effect-vector rebuilding');
  assert.equal(state.equipment.find((item) => item.id === 3).nativeOwner, -2,
    'every worn slot receives the native non-owned sentinel');
  assert.ok(state.equipment.some((item) => item.id === 1), 'the equipment record remains available for the history');
  assert.equal(getEquipmentOwner(state, state.equipment.find((item) => item.id === 1)), -2,
    'the native setter sentinel -2 is preserved rather than misrepresented as a returned inventory item');
  assert.equal(canRepairEquipment(state, 1).reason, 'no-owner');
  assert.equal(person.job, 'cultivate', 'expelled workers lose their active prototype assignment');
  assert.equal(person.nativeJob, 0, 'native encoded post/manager codes are cleared');
  assert.equal(state.nativeSaveMaps.ints.work3tar0boss, -1,
    'person.leavec0 clears the native roster mapping for the released role');
  assert.equal(getWorkManager(state, 'herbs'), null);
  assert.deepEqual(person.friends, [friend.id], 'unmodeled native relationship cleanup is not guessed');
  assert.deepEqual(friend.refriends, [person.id], 'unmodeled reciprocal cleanup is not guessed');
  assert.equal(state.log.length, initialLogLength + 1);
  assert.equal(canBreakthrough(state, person), false);
  assert.equal(getTreatmentPreview(state, person.id).available, false);
  assert.equal(assignJob(state, person.id, 'herbs'), false);
  assert.equal(equipItem(state, person.id, 1).ok, false);
  assert.equal(assignTechnique(state, person.id, 1).ok, false);
  assert.equal(passLegacy(state, person.id, friend.id).ok, false);

  advanceSeason(state, () => 0.99);
  assert.equal(person.exp, initialExperience, 'leavers do not cultivate on later xuns');
  assert.equal(state.resources.herbs, initialHerbs, 'a leaver cannot keep the work-field manager slot active');
  const logLengthAfterSeason = state.log.length;
  assert.equal(expelDisciple(state, person.id).ok, false, 'the action cannot be applied twice');
  assert.equal(logLengthAfterSeason, initialLogLength + 1,
    'unrecovered native day-event routes do not receive a fabricated seasonal log entry');
  assert.equal(state.log.length, logLengthAfterSeason, 'a rejected repeat expulsion does not add another entry');
  assert.equal(isValidGameSave(state), true, 'the leave state remains valid in the current save format');
});

test('expulsion preserves equipped references and effect vectors after leavec0 changes ownership', () => {
  const state = game();
  const person = state.disciples[1];
  Object.assign(person, {
    sexCode: 3,
    linggenId: 0,
    nativeLevelL: 0,
    nativeLinggenFlags: [true, false, false, false, false, false, false, false],
    equipmentIds: [null, null, null, null, 99],
    nativeEquipmentSlotsKnown: Array(NATIVE_EQUIPMENT_SLOT_COUNT).fill(true),
    nativeEquipmentSlot4Known: true,
  });
  const gearEffects = Array(NATIVE_EQUIPMENT_EFFECT_LENGTH).fill(0);
  gearEffects[8] = 5;
  const expulsionGear = {
    id: 99,
    name: '離宗測試靈器',
    kind: '靈器',
    categoryId: 4,
    nativeType1: 2,
    attack: 0,
    hp: 0,
    effects: gearEffects,
    nativeConditionC1: Array(8).fill(1),
    nativeOwner: person.id,
    mar: false,
  };
  state.equipment.push(expulsionGear);
  const conditions = {
    c0: Array(2).fill(1),
    c1: Array(8).fill(1),
    c2: Array(8).fill(1),
    c3: Array(9).fill(1),
    c4: Array(6).fill(1),
  };
  conditions.c4[2] = 2;
  expulsionGear.nativeConditions = structuredClone(conditions);
  const bookEffect = Array(NATIVE_PERSON_EFFECT_LENGTH).fill(0);
  bookEffect[0] = 7.5;
  state.techniques.push({
    id: state.nextTechniqueId,
    name: '離宗重算測試功法',
    description: '以第五裝備槽條件驗證 itemtohome 後的效果重算。',
    cultivation: 0,
    effects: [0, 0, 0],
    nativeImportedRecord: {
      nativeId: 9999,
      authorId: person.id,
      conditions,
      effect: bookEffect,
    },
  });
  state.nextTechniqueId += 1;
  const before = gameApi.refreshNativePersonEffectVectors(state, person);
  assert.equal(before.book.status, 'applied');
  assert.equal(before.equipment.status, 'applied');
  assert.equal(person.effects[0][0], 7.5, 'the fifth-slot book condition is active before expulsion');
  assert.equal(person.effects[1][8], 5, 'the equipped item effect is active before expulsion');
  const effectsBefore = structuredClone(person.effects);

  assert.equal(expelDisciple(state, person.id, () => 0.99).ok, true);

  assert.deepEqual(person.effects, effectsBefore,
    'leavec0 only changes ownership; it does not clear or recompute effect vectors');
  assert.deepEqual(person.equipmentIds, [null, null, null, null, 99],
    'the former fifth-slot c4 condition remains attached to its saved slot');
  assert.equal(state.equipment.find((item) => item.id === 99).nativeOwner, -2);
  assert.equal(person.nativeEquipmentSlot4Known, true);
  assert.equal(isValidGameSave(state), true);
});

test('native expulsion applies five-point feel changes only to known eligible relation targets', () => {
  const state = game();
  state.nativeYearCache = 42;
  const [partner, person, father, mother] = state.disciples;
  const addRelative = (id, name, overrides = {}) => {
    const relative = JSON.parse(JSON.stringify(partner));
    Object.assign(relative, { id, name, feel: 20, ...overrides });
    state.disciples.push(relative);
    return relative;
  };
  const child = addRelative(5, '門人之子');
  const apprentice = addRelative(6, '門人弟子');
  const reciprocalFriend = addRelative(7, '互交好友');
  const deadChild = addRelative(8, '已故子女', { alive: false });
  const guestApprentice = addRelative(9, '客卿弟子', { guest: true });
  const petFriend = addRelative(10, '靈寵好友', { isPet: true });

  markCompleteNativeRelationships(person);
  person.sexCode = 4;
  person.feel = 9;
  const master = addRelative(11, '門人師長');
  master.nativeRelationshipsKnown = false;
  master.nativeApprenticesKnown = true;
  master.nativeConstructorListsKnown = false;
  master.sexCode = 3;
  master.apprenticeIds = [person.id];
  person.masterId = master.id;
  person.partnerId = partner.id;
  person.fatherId = father.id;
  person.motherId = mother.id;
  person.childrenIds = [child.id, deadChild.id];
  child.fatherId = person.id;
  person.apprenticeIds = [apprentice.id, guestApprentice.id];
  person.refriends = [reciprocalFriend.id, petFriend.id];
  mother.leave = true;
  father.guest = false;
  partner.feel = 20;
  father.feel = 12;
  mother.feel = 20;

  const result = expelDisciple(state, person.id, () => 0.99);

  assert.deepEqual(result.affectedRelationshipIds, [partner.id, master.id, father.id, child.id, apprentice.id, reciprocalFriend.id]);
  assert.deepEqual(result.relationEffects, [
    { personId: partner.id, relationCode: 3 },
    { personId: master.id, relationCode: 4 },
    { personId: father.id, relationCode: 5 },
    { personId: child.id, relationCode: 1 },
    { personId: apprentice.id, relationCode: 0 },
    { personId: reciprocalFriend.id, relationCode: -1 },
  ]);
  assert.deepEqual(result.unresolvedRelationshipIds, []);
  assert.equal(partner.feel, 15);
  assert.equal(master.feel, 15, 'the native master-list position selects the mentor relation effect');
  assert.equal(father.feel, 7);
  assert.equal(mother.feel, 20, 'already-departed relations are skipped');
  assert.equal(child.feel, 15);
  assert.equal(apprentice.feel, 15);
  assert.equal(reciprocalFriend.feel, 15);
  assert.equal(deadChild.feel, 20, 'dead relations are skipped');
  assert.equal(guestApprentice.feel, 20, 'guest relations are skipped');
  assert.equal(petFriend.feel, 20, 'pet relations are skipped');
  assert.equal(person.feel, 9, 'the source was marked guest before relation processing and is not penalized');
  assert.equal(partner.nativeHistoryEvents[0].eventId, 125);
  assert.equal(partner.nativeHistoryEvents[0].relationCode, 3);
  assert.equal(partner.nativeHistoryEvents[0].sourcePersonId, person.id);
  assert.equal(partner.nativeHistoryEvents[0].nativeYearKnown, true,
    'event 125 captures the existing root year cache before the same-frame mainloop refresh');
  assert.equal(partner.nativeHistoryEvents[0].nativeYear, 42);
  assert.equal(partner.nativeHistoryEvents[0].payloadOffset, 1);
  assert.deepEqual(partner.nativeHistoryEvents[0].nativeInputPayload, [42, 125, 3, person.id]);
  assert.equal(partner.nativeHistoryEvents[0].nativeTimeKnown, false,
    'the native event counter result remains explicitly unknown');
  assert.equal(partner.nativeHistoryEvents[0].nativeTimeValue, null);
  assert.deepEqual(state.nativeHistoryEvents.filter((entry) => entry.eventId === 125).map((entry) => entry.payload), [
    [125, person.id, 3, partner.id],
    [125, person.id, 4, master.id],
    [125, person.id, 5, father.id],
    [125, person.id, 1, child.id],
    [125, person.id, 0, apprentice.id],
    [125, person.id, -1, reciprocalFriend.id],
  ]);
  assert.deepEqual(state.nativeHistoryEvents.filter((entry) => entry.eventId === 125)
    .map((entry) => entry.nativeHistorySequence), [0, 1, 2, 3, 4, 5],
  'relationship events retain their action order across different recipient people');
  assert.equal(state.nativeHistorySequenceNext, 6);
  assert.match(result.message, /心境依原作條件各下降 5，並寫入事件 125（6 次）/);
  assert.equal(isValidGameSave(state), true, 'the optional apprentice relation list remains save-valid');
  const storageRows = new Map();
  const storage = { getItem: (key) => storageRows.get(key) ?? null, setItem: (key, value) => storageRows.set(key, value) };
  assert.equal(saveGame(state, storage), true);
  const reloaded = loadSavedGame(storage);
  assert.equal(reloaded.nativeHistorySequenceNext, 6);
  assert.deepEqual(reloaded.disciples.flatMap((relative) => relative.nativeHistoryEvents)
    .filter((entry) => entry.eventId === 125)
    .map((entry) => entry.nativeHistorySequence).sort((left, right) => left - right), [0, 1, 2, 3, 4, 5],
  'recipient event order survives browser save/reload after the session-only root history is cleared');
});

test('native expulsion deduplicates relations in native order before drawing the master chance', () => {
  const state = game();
  const person = state.disciples[1];
  const relative = state.disciples[0];
  markCompleteNativeRelationships(person);
  person.sexCode = 4;
  person.partnerId = relative.id;
  person.masterId = relative.id;
  person.fatherId = relative.id;
  person.motherId = relative.id;
  person.childrenIds = [relative.id];
  person.apprenticeIds = [relative.id];
  person.refriends = [relative.id];
  markCompleteNativeRelationships(relative);
  relative.sexCode = 3;
  relative.apprenticeIds = [person.id];
  relative.feel = 20;
  const rolls = [0.99, 0.99, 0.99, 0.99];
  let draws = 0;

  const result = expelDisciple(state, person.id, () => {
    draws += 1;
    return rolls.shift();
  });

  assert.deepEqual(result.relationEffects, [{ personId: relative.id, relationCode: 3 }],
    'the first partner visit owns the single event-125 effect for this relation ID');
  assert.equal(relative.feel, 15);
  assert.equal(relative.nativeHistoryEvents.filter(({ eventId }) => eventId === 125).length, 1);
  assert.deepEqual(state.nativeHistoryEvents.filter(({ eventId }) => eventId === 125)
    .map(({ payload }) => payload), [[125, person.id, 3, relative.id]]);
  assert.equal(person.partnerId, relative.id);
  assert.equal(person.masterId, relative.id);
  assert.equal(person.fatherId, relative.id);
  assert.equal(person.motherId, relative.id);
  assert.deepEqual(person.childrenIds, [relative.id]);
  assert.deepEqual(person.apprenticeIds, [relative.id]);
  assert.deepEqual(person.refriends, [relative.id]);
  assert.deepEqual(relative.apprenticeIds, [person.id],
    'expulsion clears only its temporary visit cache and does not delete serialized relation links');
  assert.equal(draws, 4,
    'the duplicate master is skipped before its probability draw; only the outcome, family, guest selector, and delay draw');
  assert.equal(isValidGameSave(state), true);
});

test('native expulsion uses checklive for child, apprentice, and reciprocal-friend paths', () => {
  const state = game();
  const person = state.disciples[1];
  const partner = state.disciples[0];
  const oneventChild = JSON.parse(JSON.stringify(partner));
  Object.assign(oneventChild, { id: 90, name: '事件中子女', onevent: true, feel: 20 });
  state.disciples.push(oneventChild);
  markCompleteNativeRelationships(person);
  person.sexCode = 4;
  person.childrenIds = [oneventChild.id];
  person.apprenticeIds = [oneventChild.id];
  person.refriends = [oneventChild.id];
  oneventChild.fatherId = person.id;

  const result = expelDisciple(state, person.id, () => 0.99);

  assert.deepEqual(result.relationEffects, [], 'native checklive excludes records in an event');
  assert.equal(oneventChild.feel, 20);
  assert.deepEqual(oneventChild.nativeHistoryEvents ?? [], []);
  assert.equal(isValidGameSave(state), true);
});

test('native expulsion uses the master apprentice index for its strict probability boundary', () => {
  const state = game();
  const [person, master] = state.disciples;
  markCompleteNativeRelationships(person);
  person.masterId = master.id;
  markCompleteNativeRelationships(master);
  master.sexCode = 3;
  master.nativeApprenticesKnown = true;
  master.apprenticeIds = [99, person.id];
  const rolls = [0.5, 0.99, 0.99, 0.99, 0.99];
  let draws = 0;

  const result = expelDisciple(state, person.id, () => {
    draws += 1;
    return rolls.shift();
  });

  assert.deepEqual(result.relationEffects, [], 'index 1 gives a strict 0.5 cutoff; an equal roll does not apply it');
  assert.equal(master.feel, 2);
  assert.equal(draws, 5, 'master probability, event selection, family selection, guest selector, and delay consume draws in native call order');
  assert.equal(result.familyResult.fami, 7);
  assert.equal(isValidGameSave(state), true);
});

test('native expulsion preserves the zero-denominator master-list edge case', () => {
  const state = game();
  const [person, master] = state.disciples;
  markCompleteNativeRelationships(person);
  person.masterId = master.id;
  markCompleteNativeRelationships(master);
  master.sexCode = 3;
  master.nativeApprenticesKnown = true;
  master.apprenticeIds = [99];
  const rolls = [0.5, 0.99, 0.99, 0.99, 0.99];
  let draws = 0;

  const result = expelDisciple(state, person.id, () => {
    draws += 1;
    return rolls.shift();
  });

  assert.deepEqual(result.relationEffects, [{ personId: master.id, relationCode: 4 }],
    'IndexOf=-1 gives a zero denominator, so native 1/0 makes every finite Unity roll pass');
  assert.equal(master.feel, -3);
  assert.equal(draws, 5, 'the master roll is followed by event, family, selector, and delay draws');
  assert.equal(result.familyResult.fami, 7);
  assert.equal(isValidGameSave(state), true);
});

test("native expulsion consumes the master roll but leaves its effect unresolved when the master's list is unknown", () => {
  const state = game();
  const [person, master] = state.disciples;
  markCompleteNativeRelationships(person);
  person.masterId = master.id;
  person.fatherId = master.id;
  master.nativeRelationshipsKnown = false;
  master.nativeApprenticesKnown = false;
  master.nativeConstructorListsKnown = false;
  const rolls = [0.99, 0.99, 0.99, 0.99, 0.99];
  let draws = 0;

  const result = expelDisciple(state, person.id, () => {
    draws += 1;
    return rolls.shift();
  });

  assert.deepEqual(result.unresolvedRelationshipIds, [master.id]);
  assert.deepEqual(result.relationEffects, []);
  assert.equal(master.feel, 2);
  assert.equal(draws, 5,
    'native still calls Random.value for the unknown master index before event, family, guest selector, and delay');
  assert.match(result.message, /師徒名單未完整，未推定 1 名師長/);
  assert.equal(isValidGameSave(state), true);
});

test('native expulsion stops after an invalid master roll when the master list is unknown', () => {
  const state = game();
  const [person, master] = state.disciples;
  markCompleteNativeRelationships(person);
  person.masterId = master.id;
  master.nativeRelationshipsKnown = false;
  master.nativeApprenticesKnown = false;
  master.nativeConstructorListsKnown = false;
  let draws = 0;

  const result = expelDisciple(state, person.id, () => {
    draws += 1;
    return draws === 1 ? null : 0.99;
  });

  assert.equal(draws, 1, 'the invalid value is consumed at the native master-probability call site');
  assert.equal(result.status, 'partial-unknown-rng');
  assert.equal(result.randomStage, 'master-relationship');
  assert.deepEqual(result.unresolvedRelationshipIds, [master.id]);
  assert.equal(person.leave, true, 'the deterministic expulsion state has already been applied');
  assert.equal(result.outcomeResult, null, 'later random branches are not inferred after the invalid draw');
  assert.equal(state.nativeHistoryEvents.some((entry) => entry.eventId === 105 || entry.eventId === 106), false);
  assert.equal(isValidGameSave(state), true);
});

test('expulsion does not infer relationship penalties from incomplete native relation data', () => {
  const state = game();
  const person = state.disciples[1];
  const partner = state.disciples[0];
  person.nativeRelationshipsKnown = false;
  person.partnerId = partner.id;
  partner.feel = 12;

  const result = expelDisciple(state, person.id, () => 0.99);

  assert.deepEqual(result.affectedRelationshipIds, []);
  assert.equal(partner.feel, 12);
});

test('expulsion records native event 106 at the exact half boundary before family selection', () => {
  const state = game();
  state.nativeYearCache = 10;
  const person = state.disciples[1];
  const master = state.disciples.find(({ id }) => id === state.sectMasterId);
  master.nativeOnChange = false;
  const rolls = [0.5, 0.99, 0.99, 0.99];
  let draws = 0;

  const result = expelDisciple(state, person.id, () => {
    draws += 1;
    return rolls.shift();
  });

  assert.deepEqual(result.outcomeResult, {
    eventId: 106,
    enemyEffectResolved: true,
    enemyId: master.id,
    enemyRelation: { sourceAdded: true, reciprocalAdded: true },
    estimatedRandomness: true,
  });
  assert.deepEqual(person.enemies, [master.id]);
  assert.deepEqual(master.enemies, [person.id]);
  assert.equal(master.nativeOnChange, true, 'person.setenemy marks the resolved target dirty');
  assert.equal(person.nativeRelationshipsKnown, false, 'adding this event relation does not certify unrelated list contents');
  assert.deepEqual(state.nativeHistoryEvents.at(-1).payload, [106, person.id]);
  assert.deepEqual(person.nativeHistoryEvents.at(-1), {
    eventId: 106, nativeTimeValue: null, nativeTimeKnown: false, season: currentSeasonLabel(state),
    nativeYear: 10, nativeYearKnown: true,
  });
  assert.equal(state.nativeHistoryEvents.at(-1).nativeYear, 10);
  assert.equal(draws, 4, 'event selection and family selection precede the guest selector and timer range');
  assert.match(result.message, /仇敵目標已解析為掌門/);
  assert.equal(isValidGameSave(state), true);
  const invalidCapture = structuredClone(state);
  invalidCapture.nativeHistoryEvents.at(-1).nativeYear = 1.5;
  assert.equal(isValidGameSave(invalidCapture), false, 'captured event years must be valid signed Int32 values');
});

test('event 106 enemy updates respect friend conflicts independently in both directions', () => {
  const state = game();
  const person = state.disciples[1];
  const master = state.disciples.find(({ id }) => id === state.sectMasterId);
  person.friends.push(master.id);
  master.enemies.push(person.id);
  master.nativeOnChange = false;
  const rolls = [0.5, 0.99, 0.99, 0.99];

  const result = expelDisciple(state, person.id, () => rolls.shift());

  assert.deepEqual(result.outcomeResult.enemyRelation, { sourceAdded: false, reciprocalAdded: false });
  assert.deepEqual(person.friends, [master.id]);
  assert.deepEqual(person.enemies, []);
  assert.deepEqual(master.enemies, [person.id]);
  assert.equal(master.nativeOnChange, true, 'the setter marks both objects dirty even when conflicts block additions');
  assert.equal(isValidGameSave(state), true);
});

test('event 106 adds only the missing side when the known relationship lists are asymmetric', () => {
  const state = game();
  const person = state.disciples[1];
  const master = state.disciples.find(({ id }) => id === state.sectMasterId);
  master.friends.push(person.id);
  const rolls = [0.5, 0.99, 0.99, 0.99];

  const result = expelDisciple(state, person.id, () => rolls.shift());

  assert.deepEqual(result.outcomeResult.enemyRelation, { sourceAdded: true, reciprocalAdded: false });
  assert.deepEqual(person.enemies, [master.id]);
  assert.deepEqual(master.friends, [person.id]);
  assert.deepEqual(master.enemies, []);
  assert.equal(isValidGameSave(state), true);
});

test('expulsion selects event 105 below half unless tag 10 routes to event 106', () => {
  const plainState = game();
  plainState.nativeYearCache = 10;
  const plain = plainState.disciples[1];
  const plainRolls = [0.499, 0.99, 0.99, 0.99];
  const plainResult = expelDisciple(plainState, plain.id, () => plainRolls.shift());
  assert.equal(plainResult.outcomeResult.eventId, 105);
  assert.deepEqual(plainState.nativeHistoryEvents.at(-1).payload, [105, plain.id]);
  assert.equal(plainState.nativeHistoryEvents.at(-1).nativeYear, 10);
  assert.equal(plain.nativeHistoryEvents.at(-1).nativeYear, 10);
  assert.equal(isValidGameSave(plainState), true);
  const saveRows = new Map();
  const storage = { getItem: (key) => saveRows.get(key) ?? null, setItem: (key, value) => saveRows.set(key, value) };
  assert.equal(saveGame(plainState, storage), true);
  const reloaded = loadSavedGame(storage);
  assert.equal(reloaded.disciples.find(({ id }) => id === plain.id).nativeHistoryEvents.at(-1).nativeYear, 10,
    'the personal writer year survives browser save/reload');
  assert.deepEqual(reloaded.nativeHistoryEvents, [], 'sect chronicle rows remain session-only in the prototype save');

  const taggedState = game();
  taggedState.nativeYearCache = 11;
  const tagged = taggedState.disciples[1];
  tagged.tags.push(10);
  const taggedRolls = [0.1, 0.99, 0.99, 0.99];
  const taggedResult = expelDisciple(taggedState, tagged.id, () => taggedRolls.shift());
  assert.equal(taggedResult.outcomeResult.eventId, 106, 'tag 10 selects the 106 path when the random roll is below 0.5');
  assert.deepEqual(taggedState.nativeHistoryEvents.at(-1).payload, [106, tagged.id]);
  assert.equal(taggedState.nativeHistoryEvents.at(-1).nativeYear, 11);
  assert.equal(isValidGameSave(taggedState), true);
});

test('expulsion models the native family-selection cutoff and truncated float range', () => {
  const state = game();
  const person = state.disciples[1];
  const rolls = [0.9, 0.199, 0.5];
  const result = expelDisciple(state, person.id, () => rolls.shift());

  assert.equal(person.fami, 5, 'Random.Range(4, 6.99) is truncated to an integer');
  assert.equal(person.tags.includes(15), false, 'the random-family path does not append tag 15');
  assert.deepEqual(result.familyResult, { fami: 5, tagAdded: false, estimatedRandomness: true });
  assert.match(result.message, /亂數序列仍為估算/);
});

test('expulsion sets fami 7 at the exact 0.2 boundary and appends tag 15', () => {
  const state = game();
  const person = state.disciples[1];
  person.tags.push(15);
  const rolls = [0.9, 0.2, 0.99, 0.5];
  let randomCalls = 0;

  const result = expelDisciple(state, person.id, () => {
    randomCalls += 1;
    return rolls.shift();
  });

  assert.equal(person.fami, 7, 'the native branch condition is strictly less than 0.2');
  assert.equal(person.tags.filter((tag) => tag === 15).length, 2,
    'person.addtag appends directly and does not deduplicate this tag');
  assert.equal(randomCalls, 4, 'event selection and family selection are followed by the native selector and delay');
  assert.equal(person.eventNum, 0);
  assert.equal(person.eventTime, 3780);
  assert.deepEqual(result.familyResult, { fami: 7, tagAdded: true, estimatedRandomness: true });
  assert.equal(isValidGameSave(state), true);
});

test('expulsion uses the recovered fami-7 selector and standard guest-event delay', () => {
  const state = game();
  const person = state.disciples[1];
  const rolls = [0.9, 0.2, 0.099, 0.5];
  let draws = 0;
  const result = expelDisciple(state, person.id, () => {
    draws += 1;
    return rolls.shift();
  });

  assert.equal(person.fami, 7);
  assert.equal(person.eventNum, 61);
  assert.equal(person.eventTime, 3780, 'the integer Random.Range(360, 7200) upper bound is exclusive');
  assert.equal(result.guestEventResult.scheduled, true);
  assert.equal(result.guestEventResult.status, 'scheduled-event-61');
  assert.equal(draws, 4, 'event selection, family selection, selector, then timer range');
  assert.equal(isValidGameSave(state), true);

  const thresholdState = game();
  const thresholdPerson = thresholdState.disciples[1];
  const thresholdRolls = [0.9, 0.2, 0.1, 0.5];
  const thresholdResult = expelDisciple(thresholdState, thresholdPerson.id, () => thresholdRolls.shift());
  assert.equal(thresholdPerson.eventNum, 62, 'the float32 sample at 0.1 advances to the next strict threshold');
  assert.equal(thresholdPerson.eventTime, 3780);
  assert.equal(thresholdResult.guestEventResult.scheduled, true);

  const invalidTimer = structuredClone(state);
  invalidTimer.disciples.find((entry) => entry.id === person.id).eventTime = -1;
  assert.equal(isValidGameSave(invalidTimer), false, 'negative native event timers are rejected');
});

test('root.guestevent rejects invalid selector and delay draws without replacing the prior schedule', () => {
  for (const selectorRoll of [-0.01, 1.01, Number.NaN, Number.POSITIVE_INFINITY, '0.1', null, true]) {
    const state = game();
    const person = state.disciples[1];
    person.eventNum = 42;
    person.eventTime = 123;
    const rolls = [0.9, 0.2, selectorRoll, 0.5];
    let draws = 0;

    const result = expelDisciple(state, person.id, () => {
      draws += 1;
      return rolls.shift();
    });

    assert.equal(result.guestEventResult.status, 'unknown-rng');
    assert.equal(result.guestEventResult.scheduled, false);
    assert.equal(result.guestEventResult.remainingGuestEventUnknown, true);
    assert.equal(person.eventNum, 42, 'an invalid selector must preserve the previous event ID');
    assert.equal(person.eventTime, 123, 'an invalid selector must preserve the previous timer');
    assert.equal(draws, 3, 'an invalid selector must not consume the delay draw');
  }

  const state = game();
  const person = state.disciples[1];
  person.eventNum = 42;
  person.eventTime = 123;
  const rolls = [0.9, 0.2, 0.099, -0.01, 0.5];
  let draws = 0;
  const result = nativeExpelDisciple(state, person.id, () => {
    draws += 1;
    return rolls.shift();
  });

  assert.equal(result.guestEventResult.status, 'unknown-rng');
  assert.equal(result.guestEventResult.candidateEventNum, 61);
  assert.equal(person.eventNum, 42, 'an invalid delay draw must preserve the previous event ID');
  assert.equal(person.eventTime, 123, 'an invalid delay draw must preserve the previous timer');
  assert.equal(result.guestEventResult.reason,
    'root-guestevent-delay-raw-uint32-source-unavailable');
  assert.equal(draws, 3, 'an unsupported integer delay must not consume a fourth Random.value');

  const invalidRangeState = game();
  const invalidRangePerson = invalidRangeState.disciples[1];
  invalidRangePerson.eventNum = 42;
  invalidRangePerson.eventTime = 123;
  const invalidRangeRolls = [0.9, 0.2, 0.099];
  let rangeCalls = 0;
  const invalidRangeRng = () => invalidRangeRolls.shift();
  invalidRangeRng.rangeInt = () => {
    rangeCalls += 1;
    return 7200;
  };
  const invalidRangeResult = expelDisciple(invalidRangeState, invalidRangePerson.id, invalidRangeRng);
  assert.equal(invalidRangeResult.guestEventResult.status, 'unknown-rng');
  assert.equal(invalidRangePerson.eventNum, 42);
  assert.equal(invalidRangePerson.eventTime, 123);
  assert.equal(rangeCalls, 1, 'an invalid injected Range result is consumed once and fails closed');
});

test('adday guestevent rejects invalid family gate and fallback selector draws', () => {
  const resolveInvalidRoll = (invalidIndex, invalidRoll) => {
    const state = game();
    for (const candidate of state.disciples) candidate.fly = false;
    const person = state.disciples[1];
    person.nativeFlags = [30];
    person.par0 = state.disciples[0].id;
    person.nativePar0Known = true;
    person.eventNum = 42;
    person.eventTime = 123;
    const rolls = [0.9, 0.1, 0, 0.5, 0.5];
    rolls[invalidIndex] = invalidRoll;
    let draws = 0;

    const result = expelDisciple(state, person.id, () => {
      draws += 1;
      return rolls.shift();
    });
    return { person, result, draws };
  };

  const invalidGate = resolveInvalidRoll(3, -0.01);
  // The pinned Unity Range core is min * r + max * (1 - r); with r=0,
  // Random.Range(4, 6.99) yields 6.99 and truncates to family 6.
  assert.equal(invalidGate.person.fami, 6);
  assert.equal(invalidGate.result.guestEventResult.status, 'unknown-rng');
  assert.equal(invalidGate.result.guestEventResult.scheduled, false);
  assert.equal(invalidGate.person.eventNum, 42);
  assert.equal(invalidGate.person.eventTime, 123);
  assert.equal(invalidGate.draws, 4, 'an invalid gate must not consume the fallback selector or delay');

  const invalidFallback = resolveInvalidRoll(4, 1.01);
  assert.equal(invalidFallback.person.fami, 6);
  assert.equal(invalidFallback.result.guestEventResult.status, 'unknown-rng');
  assert.equal(invalidFallback.result.guestEventResult.scheduled, false);
  assert.equal(invalidFallback.person.eventNum, 42);
  assert.equal(invalidFallback.person.eventTime, 123);
  assert.equal(invalidFallback.draws, 5, 'an invalid fallback selector must not consume the delay');

  const invalidDelayState = game();
  for (const candidate of invalidDelayState.disciples) candidate.fly = false;
  const invalidDelayPerson = invalidDelayState.disciples[1];
  invalidDelayPerson.nativeFlags = [30];
  invalidDelayPerson.par0 = invalidDelayState.disciples[0].id;
  invalidDelayPerson.nativePar0Known = true;
  invalidDelayPerson.eventNum = 42;
  invalidDelayPerson.eventTime = 123;
  const invalidDelayRolls = [0.9, 0.1, 0, 0.1, -0.01];
  let invalidDelayDraws = 0;
  const invalidDelayResult = expelDisciple(invalidDelayState, invalidDelayPerson.id, () => {
    invalidDelayDraws += 1;
    return invalidDelayRolls.shift();
  });
  assert.equal(invalidDelayPerson.fami, 6);
  assert.equal(invalidDelayResult.guestEventResult.status, 'unknown-rng');
  assert.equal(invalidDelayResult.guestEventResult.candidateEventNum, 179);
  assert.equal(invalidDelayPerson.eventNum, 42);
  assert.equal(invalidDelayPerson.eventTime, 123);
  assert.equal(invalidDelayDraws, 5, 'an invalid event-179 delay must not overwrite the prior schedule');
});

function makeNativeGuestPartnerEventState({ defense = 0, firstNativeJob = 0, eventTime = 1 } = {}) {
  const state = game();
  const [firstCandidate, source, spareCandidate] = [state.disciples[0], state.disciples[1], state.disciples[3]];
  source.guest = true;
  source.leave = true;
  source.fami = 7;
  source.eventNum = 63;
  source.eventTime = eventTime;
  source.attack = 1;
  source.nativeRelationshipsKnown = true;
  source.nativePar0Known = true;
  source.nativeEnemy0Known = true;
  source.nativePartner0Known = true;
  source.sexCode = 4;
  source.friends = [firstCandidate.id];
  firstCandidate.nativeRelationshipsKnown = true;
  firstCandidate.nativePar0Known = true;
  firstCandidate.nativeEnemy0Known = true;
  firstCandidate.nativePartner0Known = true;
  firstCandidate.sexCode = 3;
  firstCandidate.nativeJob = firstNativeJob;
  firstCandidate.realm = 0;
  firstCandidate.layer = 2;
  spareCandidate.nativeRelationshipsKnown = true;
  spareCandidate.nativePar0Known = true;
  spareCandidate.nativeEnemy0Known = true;
  spareCandidate.nativePartner0Known = true;
  spareCandidate.sexCode = 3;
  spareCandidate.nativeJob = 0;
  spareCandidate.realm = 0;
  spareCandidate.layer = 0;
  source.friends.push(spareCandidate.id);
  state.guardFormation.level = 4;
  state.guardFormation.defense = defense;
  state.disciples[2].alive = false;
  return { state, source, firstCandidate, spareCandidate };
}

test('departed guests count down event 63 and a successful formation hit reduces defense', () => {
  const { state, source, firstCandidate } = makeNativeGuestPartnerEventState({ defense: 100, eventTime: 2 });
  state.nativeSaveMaps = { ints: { work01lv: 4, def: 100 }, floats: {}, flags: {} };
  advanceSeason(state, () => 0.99);
  assert.equal(source.eventTime, 1, 'an expelled guest still receives the native addday countdown');
  assert.equal(state.nativeHistoryEvents.some((entry) => entry.eventId === 63), false);

  advanceSeason(state, () => 0.99);
  assert.equal(source.eventTime, 0);
  assert.equal(source.eventNum, 63, 'native dispatch leaves eventnum in place after the timer expires');
  assert.equal(state.guardFormation.defense, 98, 'scaled attack is truncated before it is deducted from defense');
  assert.equal(state.nativeSaveMaps.ints.def, 98,
    'a protected guest incident keeps the imported native defense ledger synchronized');
  assert.equal(firstCandidate.alive, true);
  assert.deepEqual(state.nativeHistoryEvents.find((entry) => entry.eventId === 63).payload,
    [63, source.id, firstCandidate.id]);
  const personalEvent = firstCandidate.nativeHistoryEvents.at(-1);
  assert.equal(personalEvent.eventId, 63);
  assert.equal(personalEvent.sourcePersonId, source.id);
  assert.equal(personalEvent.targetPersonId, firstCandidate.id);
  assert.equal(personalEvent.nativeTimeValue, null);
  assert.equal(personalEvent.nativeTimeKnown, false);
  assert.equal(typeof personalEvent.season, 'string');
  assert.match(state.log.find((entry) => entry.title === '魔修索人').body, /悻悻而退/);
  assert.equal(isValidGameSave(state), true);
});

test('event 63 keeps clearfriends removals before a later missing friend key', () => {
  const { state, source, firstCandidate } = makeNativeGuestPartnerEventState({ defense: 100 });
  firstCandidate.alive = false;
  source.friends = [firstCandidate.id, 0x7ffffffe];
  state.nativeSaveMaps = { ints: { work01lv: 4, def: 100 }, floats: {}, flags: {} };

  const result = advanceSeason(state, () => 0.99);

  assert.deepEqual(source.friends, [0x7ffffffe],
    'event 63 calls clearfriends before resolving its friends[0] incident candidate');
  assert.deepEqual(result.nativeGuestUnresolvedEventExpirations.find(({ personId }) => personId === source.id), {
    personId: source.id,
    eventNum: 63,
    eventTime: 0,
    status: 'expiry-effect-unresolved',
    reason: 'clearfriends-referenced-person-missing',
    relationshipCleanup: {
      status: 'partial-known-prefix',
      reason: 'referenced-person-missing',
      friendsRemoved: 1,
      missingPersonId: 0x7ffffffe,
    },
  });
  assert.equal(state.guardFormation.defense, 100, 'candidate gates and formation RNG stop after cleanup becomes unresolved');
  assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 63 || eventId === 64), false);
  assert.equal(isValidGameSave(state), true);
});

test('a breach of the formation captures only friends[0] and records the partner0 departure', () => {
  const { state, source, firstCandidate, spareCandidate } = makeNativeGuestPartnerEventState({ defense: 2 });
  state.nativeSaveMaps = { ints: { work01lv: 4, def: 2 }, floats: {}, flags: {} };
  const capturedGear = {
    id: 9001, name: '被擄弟子法器', kind: '靈器', categoryId: 4, nativeType1: 2,
    attack: 0, hp: 0, effects: Array(NATIVE_EQUIPMENT_EFFECT_LENGTH).fill(0),
    nativeOwner: firstCandidate.id, mar: false,
  };
  capturedGear.effects[8] = 6;
  state.equipment.push(capturedGear);
  firstCandidate.equipmentIds = [null, null, null, null, capturedGear.id];
  firstCandidate.nativeEquipmentSlotsKnown = Array(NATIVE_EQUIPMENT_SLOT_COUNT).fill(true);
  firstCandidate.nativeEquipmentSlot4Known = true;
  firstCandidate.effects[0][0] = 17;
  firstCandidate.effects[1][8] = 6;
  const effectsBeforeCapture = structuredClone(firstCandidate.effects);
  firstCandidate.partnerId = spareCandidate.id;
  firstCandidate.masterId = spareCandidate.id;
  spareCandidate.apprenticeIds = [firstCandidate.id];
  advanceSeason(state, () => 0.99);

  assert.equal(state.guardFormation.defense, 0, 'native checkprot clears the defense dictionary value on a breach');
  assert.equal(state.nativeSaveMaps.ints.def, 0,
    'a breached guest incident clears the matching native defense ledger');
  assert.equal(firstCandidate.alive, false);
  assert.equal(firstCandidate.leave, true);
  assert.equal(firstCandidate.partner0, source.id);
  assert.equal(capturedGear.nativeOwner, -2, 'leavec0 releases the owner\'s gear records');
  assert.deepEqual(firstCandidate.equipmentIds, [null, null, null, null, capturedGear.id],
    'event 64 leavec(-1) retains the captured person equipment-slot references');
  assert.deepEqual(firstCandidate.effects, effectsBeforeCapture,
    'leavec0 does not run itemtohome effect-vector rebuilding');
  assert.equal(spareCandidate.alive, true, 'the handler does not fall through to a later friend after friends[0] is selected');
  assert.deepEqual(state.nativeHistoryEvents.find((entry) => entry.eventId === 64).payload,
    [64, source.id, firstCandidate.id]);
  const personalEvent = firstCandidate.nativeHistoryEvents.at(-1);
  assert.equal(personalEvent.eventId, 64);
  assert.equal(personalEvent.sourcePersonId, source.id);
  assert.equal(personalEvent.targetPersonId, firstCandidate.id);
  assert.equal(personalEvent.nativeTimeValue, null);
  assert.equal(personalEvent.nativeTimeKnown, false);
  assert.equal(typeof personalEvent.season, 'string');
  assert.equal(spareCandidate.feel, -10, 'leavec applies the duplicate partner/master relation only once');
  assert.deepEqual(spareCandidate.nativeHistoryEvents.filter((entry) => entry.eventId === 68).map((entry) => entry.relationCode), [3]);
  assert.deepEqual(state.nativeHistoryEvents.filter((entry) => entry.eventId === 68).map((entry) => entry.payload), [
    [68, firstCandidate.id, 3, spareCandidate.id],
  ]);
  assert.match(state.log.find((entry) => entry.title === '魔修擄人').body, /為其擄走/);
  assert.equal(isValidGameSave(state), true);
});

test('type-0 checkprot breach applies raw grass/rock losses with three non-rerolling attempts', () => {
  const state = game();
  state.nativeFloats = { atk: 80, grass0: 9, grass1: 5, rock0: 11, rock7: 1 };
  state.nativeSaveMaps = { ints: {}, floats: { ...state.nativeFloats } };
  state.resources.herbs = 9;
  state.resources.ore = 11;
  const samples = [0, 0, 0.99999];
  let draws = 0;

  const result = applyNativeType0CheckprotBreachLoss(state, 100, 40, () => samples[draws++]);

  assert.equal(result.status, 'applied');
  assert.equal(result.attackScale, 80);
  assert.equal(result.attackLoss, 60);
  assert.equal(result.damageFraction, 0.75);
  assert.deepEqual(result.attempts.map(({ resourceId, skippedDuplicate }) => [resourceId, skippedDuplicate]), [
    [2, false], [2, true], [17, false],
  ]);
  assert.deepEqual(result.losses, [
    { resourceId: 2, key: 'grass0', before: 9, loss: 6, after: 3 },
    { resourceId: 17, key: 'rock7', before: 1, loss: 1, after: 0 },
  ]);
  assert.equal(draws, 3, 'a duplicate selection consumes its attempt without rerolling');
  assert.equal(state.nativeFloats.atk, 20);
  assert.equal(state.nativeFloats.grass0, 3);
  assert.equal(state.resources.herbs, 3, 'known grass0 balance maps directly to the imported herbs balance');
  assert.equal(state.resources.nativeItems[2], 3, 'grass0 also updates the recipe-resource ID 2 balance');
  assert.equal(state.nativeFloats.grass1, 5);
  assert.equal(state.nativeFloats.rock0, 11);
  assert.equal(state.nativeFloats.rock7, 0);
  assert.equal(state.nativeSaveMaps.floats.grass0, 3);
  assert.equal(state.nativeSaveMaps.floats.rock7, 0);
  assert.equal(state.resources.nativeItems[17], 0, 'rock7 also updates the recipe-resource ID 17 balance');
  assert.equal(result.aggregateInventoryApplied, false);
  assert.deepEqual(result.directlyMappedBalances, ['herbs']);
  assert.equal(result.directlyMappedBalancesApplied, true);
  assert.equal(state.resources.ore, 11, 'unselected rock0 balance remains unchanged');
  assert.equal(isValidGameSave(state), true);
});

test('type-0 checkprot loss rejects invalid raw Unity values before changing resource ledgers', () => {
  const invalidSamples = [null, true, '0.5', Number.NaN, Number.POSITIVE_INFINITY, -0.01, 1.01];
  for (let invalidIndex = 0; invalidIndex < 3; invalidIndex += 1) {
    for (const invalidSample of invalidSamples) {
      const state = game();
      state.nativeFloats = { atk: 80, grass0: 9, rock0: 11 };
      state.nativeSaveMaps = { ints: {}, floats: { ...state.nativeFloats } };
      state.resources.herbs = 9;
      state.resources.ore = 11;
      state.resources.nativeItems = { 2: 9, 10: 11 };
      const before = structuredClone({
        nativeFloats: state.nativeFloats,
        nativeSaveMaps: state.nativeSaveMaps,
        resources: state.resources,
      });
      const samples = [0.25, 0.25, 0.25];
      samples[invalidIndex] = invalidSample;
      let draws = 0;

      const result = applyNativeType0CheckprotBreachLoss(state, 100, 40, () => samples[draws++]);

      assert.equal(result.status, 'unknown-rng', `draw ${invalidIndex + 1} rejects ${String(invalidSample)}`);
      assert.equal(result.randomDraws, invalidIndex + 1);
      assert.deepEqual({
        nativeFloats: state.nativeFloats,
        nativeSaveMaps: state.nativeSaveMaps,
        resources: state.resources,
      }, before, 'no attack or resource ledger changes before all three native samples are valid');
      assert.equal(draws, invalidIndex + 1);
    }
  }
});

test('type-0 checkprot event rejects invalid gate, selector, and breach-loss samples without state changes', () => {
  const invalidByStage = [
    { stage: 'trigger', samples: [null, 0.5, 0.25] },
    { stage: 'target', samples: [0, '0.5', 0.25] },
    { stage: 'resource-loss', samples: [0, 0, Number.NaN] },
  ];

  for (const { stage, samples } of invalidByStage) {
    const state = game();
    setXunCount(state, NATIVE_XUNS_PER_YEAR);
    setNativeFightTarget(state, 0, true);
    state.guardFormation.defense = 0;
    state.nativeSaveMaps = { ints: { work01lv: 0, def: 0 }, floats: { atk: 100, grass0: 10 }, flags: { fighttar0: true } };
    state.nativeFloats = { atk: 100, grass0: 10 };
    const before = structuredClone({
      guardFormation: state.guardFormation,
      nativeSaveMaps: state.nativeSaveMaps,
      nativeFloats: state.nativeFloats,
      nativeHistoryEvents: state.nativeHistoryEvents,
      disciples: state.disciples,
      log: state.log,
    });
    let valueIndex = 0;
    const rng = () => samples[valueIndex++];
    rng.nextUint32 = () => 0;

    const result = advanceNativeType0CheckprotEvent(state, rng);

    assert.equal(result.status, 'unknown-rng', `${stage} invalid sample remains unknown`);
    assert.deepEqual({
      guardFormation: state.guardFormation,
      nativeSaveMaps: state.nativeSaveMaps,
      nativeFloats: state.nativeFloats,
      nativeHistoryEvents: state.nativeHistoryEvents,
      disciples: state.disciples,
      log: state.log,
    }, before, `${stage} invalid sample does not partially apply a breach`);
  }
});

test('type-0 checkprot losses synchronize all recovered grass/rock float keys to native inventory IDs', () => {
  for (const resourceId of Array.from({ length: 16 }, (_, index) => index + 2)) {
    const state = game();
    const key = resourceId < 10 ? `grass${resourceId - 2}` : `rock${resourceId - 10}`;
    state.nativeFloats = { atk: 100, [key]: 80 };
    state.nativeSaveMaps = { ints: {}, floats: { ...state.nativeFloats } };
    state.resources.nativeItems = { [resourceId]: 80 };
    state.resources.herbs = 80;
    state.resources.ore = 80;

    const result = applyNativeType0CheckprotBreachLoss(state, 101, 0, () => 0);

    assert.equal(result.status, 'applied', `resource ${resourceId} loss is applied`);
    assert.equal(result.losses[0]?.resourceId, resourceId, `float key ${key} maps to resource ID ${resourceId}`);
    assert.equal(state.nativeFloats[key], 0, `${key} is debited`);
    assert.equal(state.nativeSaveMaps.floats[key], 0, `${key} debit is retained in the imported float map`);
    assert.equal(state.resources.nativeItems[resourceId], 0, `resource ID ${resourceId} inventory projection is debited`);
    assert.deepEqual(result.nativeItemsSynchronized, [resourceId]);
    assert.equal(state.resources.herbs, resourceId === 2 ? 0 : 80,
      'only grass0 mirrors to the aggregate herbs balance');
    assert.equal(state.resources.ore, resourceId === 10 ? 0 : 80,
      'only rock0 mirrors to the aggregate ore balance');
  }
});

test('type-0 checkprot loss preserves unknown snapshots and skips draws outside eligible breaches', () => {
  const unknownState = game();
  let draws = 0;
  assert.equal(applyNativeType0CheckprotBreachLoss(unknownState, 101, 100, () => { draws += 1; return 0; }).status,
    'unknown-native-floats');
  assert.equal(draws, 0);

  const protectedState = game();
  protectedState.nativeFloats = { atk: 80, grass0: 9 };
  const protectedSnapshot = structuredClone(protectedState.nativeFloats);
  assert.equal(applyNativeType0CheckprotBreachLoss(protectedState, 100, 100, () => { draws += 1; return 0; }).status,
    'not-breached');
  assert.deepEqual(protectedState.nativeFloats, protectedSnapshot);
  assert.equal(draws, 0);

  const emptyCandidatesState = game();
  emptyCandidatesState.nativeFloats = { grass0: 0, rock0: -2 };
  const result = applyNativeType0CheckprotBreachLoss(emptyCandidatesState, 101, 100, () => { draws += 1; return 0; });
  assert.equal(result.status, 'applied');
  assert.equal(result.damageFraction, 1, 'a known missing atk key follows the native zero default on breach');
  assert.equal(emptyCandidatesState.nativeFloats.atk, -1);
  assert.deepEqual(result.attempts, []);
  assert.equal(draws, 0, 'an empty positive-resource list consumes no random draws');
});

test('root.addday type-0 gate, target switches, fightatk scaling, and protected defense match native evidence', () => {
  const state = createGame('測試宗門', { initialTraits: [] });
  assert.equal(state.nativeFightTargets.length, NATIVE_FIGHT_TARGET_COUNT);
  assert.ok(state.nativeFightTargets.every((enabled) => enabled === false),
    'fresh root.varinit creates an empty flags dictionary and missing fighttar keys read false');
  assert.deepEqual(state.nativeSaveMaps.flags, {},
    'fresh root.varinit serializes its empty mydicbool flags dictionary');
  assert.equal(setNativeFightTarget(state, 0, true), true);
  assert.equal(state.nativeSaveMaps.flags.fighttar0, true,
    'target switches update the native saved flag map');
  assert.equal(setNativeFightTarget(state, 0, false), true);
  assert.equal(state.nativeSaveMaps.flags.fighttar0, false);
  assert.equal(setNativeFightTarget(state, 0, true), true);
  let serializedSave = null;
  const storage = {
    getItem: () => serializedSave,
    setItem: (_key, value) => { serializedSave = value; },
  };
  assert.equal(saveGame(state, storage), true);
  const reloaded = loadSavedGame(storage);
  assert.deepEqual(reloaded.nativeSaveMaps.flags, { fighttar0: true },
    'native flags survive a browser save round-trip');
  assert.equal(reloaded.nativeFightTargets[0], true,
    'the derived target switch survives the same save round-trip');
  assert.equal(setNativeFightTarget(state, 8, true), false);

  setXunCount(state, 1);
  let unscheduledDraws = 0;
  const unscheduled = advanceNativeType0CheckprotEvent(state, () => {
    unscheduledDraws += 1;
    return 0;
  });
  assert.equal(unscheduled.status, 'not-scheduled',
    'root.addday only reaches the incident roll at each 36-xun year boundary');
  assert.equal(unscheduledDraws, 0, 'the yearly schedule gate runs before Unity Random.value');

  setXunCount(state, NATIVE_XUNS_PER_YEAR);
  let draws = 0;
  const exactBoundary = advanceNativeType0CheckprotEvent(state, () => {
    draws += 1;
    return NATIVE_TYPE0_CHECKPROT_TRIGGER_RATE;
  });
  assert.equal(exactBoundary.status, 'not-triggered', 'the gate is strict Random.value < 1/3600');
  assert.equal(draws, 1);

  const protectedState = game();
  setXunCount(protectedState, NATIVE_XUNS_PER_YEAR);
  setNativeFightTarget(protectedState, 0, true);
  protectedState.guardFormation.defense = 10;
  protectedState.nativeSaveMaps = { ints: { work01lv: 0, def: 10 }, floats: {}, flags: {} };
  const samples = [0, 0.5, 0];
  let sampleIndex = 0;
  const protectedResult = advanceNativeType0CheckprotEvent(protectedState, () => samples[sampleIndex++]);
  assert.equal(protectedResult.status, 'protected');
  assert.equal(protectedResult.incomingAttack, 5, 'fightatk[0] is multiplied by 0.25');
  assert.equal(protectedResult.defenseMultiplier, 80);
  assert.equal(protectedResult.scaledAttack, 4);
  assert.equal(protectedState.nativeSaveMaps.ints.def, 6,
    'an absorbed type-0 incident updates both the displayed defense and native ints["def"]');
  assert.equal(protectedResult.defenseAfter, 6);
  assert.equal(sampleIndex, 3);

  const noTargetState = game();
  setXunCount(noTargetState, NATIVE_XUNS_PER_YEAR);
  let noTargetDraws = 0;
  assert.equal(advanceNativeType0CheckprotEvent(noTargetState, () => { noTargetDraws += 1; return 0; }).status,
    'no-enabled-targets');
  assert.equal(noTargetDraws, 1, 'root.addday checks the rare gate before it scans target flags');

  const unknownState = game();
  delete unknownState.nativeFightTargets;
  let unknownDraws = 0;
  assert.equal(advanceNativeType0CheckprotEvent(unknownState, () => { unknownDraws += 1; return 0; }).status,
    'unknown-native-fight-targets');
  assert.equal(unknownDraws, 0, 'untracked legacy saves stay unknown rather than guessing target flags');
  assert.equal(setNativeFightTarget(unknownState, 2, true), true,
    'the first explicit target edit starts a complete local switch map');
  assert.equal(unknownState.nativeFightTargets.filter(Boolean).length, 1);

  const integrated = game();
  setXunCount(integrated, NATIVE_XUNS_PER_YEAR - 1);
  const seasonResult = advanceSeason(integrated, () => 0.5);
  assert.equal(seasonResult.nativeDefenseIncident.status, 'not-triggered',
    'the 36th prototype xun reaches the annual gate, then the injected sample fails it');
});

test('type-0 breach writes event 27 and applies the shared patrol injury fraction before saving', () => {
  const state = game();
  setXunCount(state, NATIVE_XUNS_PER_YEAR);
  setNativeFightTarget(state, 2, true);
  state.guardFormation.defense = 100;
  state.nativeSaveMaps = { ints: { work01lv: 4, def: 100 }, floats: {}, flags: {} };
  state.nativeFloats = { atk: 100, grass0: 10, grass1: 20, rock0: 30 };
  state.disciples[0].attack = 50;
  state.disciples[0].nativeJob = 1;
  const samples = [0, 0, 0, 0, 0.34, 0.68];
  let draws = 0;

  const result = advanceNativeType0CheckprotEvent(state, () => samples[draws++]);

  assert.equal(result.status, 'breached');
  assert.equal(result.targetIndex, 2);
  assert.equal(result.incomingAttack, 400);
  assert.equal(result.scaledAttack, 320);
  assert.equal(result.defenseAfter, 0);
  assert.equal(state.nativeSaveMaps.ints.def, 0,
    'a breached type-0 incident clears the matching native defense key');
  assert.equal(result.resourceLoss.attackScale, 100);
  assert.equal(result.resourceLoss.damageFraction, 1);
  assert.deepEqual(result.resourceLoss.losses.map(({ key, loss }) => [key, loss]), [
    ['grass0', 10], ['grass1', 20], ['rock0', 30],
  ]);
  assert.equal(result.patrolInjuries.attackScale, 100,
    'patrol damage uses the pre-resource-loss atk scale retained by root.checkprot');
  assert.equal(result.patrolInjuries.damageFraction, 1);
  assert.equal(state.disciples[0].alive, false);
  assert.deepEqual(state.nativeHistoryEvents.filter(({ eventId }) => eventId === 27).map(({ payload }) => payload), [
    [27, 2, 0],
  ]);
  const eventIds = state.nativeHistoryEvents.map(({ eventId }) => eventId);
  assert.ok(eventIds.indexOf(27) >= 0 && eventIds.indexOf(27) < eventIds.indexOf(2),
    'root.checkprot writes event 27 before shared roster injury event 2');
  assert.match(state.log[0].title, /魔修來襲/);
  assert.equal(state.resources.herbs, 0, 'the selected grass0 balance mirrors the imported tier-0 herb balance');
  assert.equal(draws, 6, 'gate, target, defense scale, and three resource attempts consume six draws');
  assert.equal(isValidGameSave(state), true);

  const unknownFloats = game();
  setXunCount(unknownFloats, NATIVE_XUNS_PER_YEAR);
  setNativeFightTarget(unknownFloats, 0, true);
  unknownFloats.guardFormation.defense = 0;
  const unknownResult = advanceNativeType0CheckprotEvent(unknownFloats, () => 0);
  assert.equal(unknownResult.status, 'breached');
  assert.equal(unknownResult.patrolInjuries.status, 'unknown-native-floats');
  assert.deepEqual(unknownFloats.nativeHistoryEvents.at(-1).payload, [27, 0, 0]);
  assert.equal(isValidGameSave(unknownFloats), true);
});

test('type-1 checkprot breach injures live native job -1/1 members and records zero-attack deaths', () => {
  const injuredState = makeNativeGuestPartnerEventState({ defense: 2 });
  injuredState.state.nativeFloats = { atk: 100 };
  injuredState.firstCandidate.nativeJob = -1;
  injuredState.spareCandidate.nativeJob = 1;
  const firstBefore = injuredState.firstCandidate.attack;
  const spareBefore = injuredState.spareCandidate.attack;
  advanceSeason(injuredState.state, () => 0.99);
  assert.equal(injuredState.firstCandidate.attack, firstBefore - 1,
    'the selected native fight-role member is damaged through the dictionary key/value path');
  assert.equal(injuredState.spareCandidate.attack, spareBefore - 1,
    'native role 1 is also in the type-1 injury branch');
  assert.equal(injuredState.firstCandidate.alive, false, 'the existing capture path runs after checkprot injuries');

  const deathState = makeNativeGuestPartnerEventState({ defense: 2 });
  deathState.state.nativeFloats = {};
  deathState.firstCandidate.nativeJob = -1;
  advanceSeason(deathState.state, () => 0.99);
  assert.equal(deathState.firstCandidate.attack, 0,
    'an absent atk key in a known mydicfloat map reads as native zero');
  assert.equal(deathState.firstCandidate.alive, false);
  assert.deepEqual(deathState.state.nativeHistoryEvents.filter((entry) => entry.eventId === 2).map((entry) => entry.payload), [
    [2, deathState.firstCandidate.id],
  ]);
  assert.ok(deathState.firstCandidate.nativeHistoryEvents.some((entry) => entry.eventId === 2));
  assert.equal(isValidGameSave(deathState.state), true, 'event-2 personal and sect history records validate');

  const unknownState = makeNativeGuestPartnerEventState({ defense: 2 });
  unknownState.firstCandidate.nativeJob = -1;
  const unknownAttack = unknownState.firstCandidate.attack;
  advanceSeason(unknownState.state, () => 0.99);
  assert.equal(unknownState.firstCandidate.attack, unknownAttack,
    'a missing native-float snapshot is kept unknown instead of treated as an empty dictionary');
  assert.equal(isValidGameSave(unknownState.state), true);
});

test('person.deadfly clears five slots, transfers gear to the first checklive apprentice, and records 19/20', () => {
  const heirCase = makeNativeGuestPartnerEventState({ defense: 0 });
  heirCase.state.seasonCount = 360;
  heirCase.state.nativeYearCache = 9;
  heirCase.state.nativeSaveMaps = { ints: { time: 360, year: 10 }, floats: {} };
  heirCase.state.nativeFloats = heirCase.state.nativeSaveMaps.floats;
  heirCase.state.nativeFloats = {};
  heirCase.firstCandidate.nativeJob = -1;
  const nonLiveApprentice = heirCase.state.disciples[2];
  assert.equal(nonLiveApprentice.alive, false);
  heirCase.firstCandidate.apprenticeIds = [999, nonLiveApprentice.id, heirCase.spareCandidate.id];
  assert.equal(equipItem(heirCase.state, heirCase.firstCandidate.id, 1).ok, true);
  assert.equal(equipItem(heirCase.state, heirCase.firstCandidate.id, 2).ok, true);
  const inheritedIds = [1, 2];
  advanceSeason(heirCase.state, () => 0.99);

  assert.deepEqual(heirCase.firstCandidate.equipmentIds, Array(NATIVE_EQUIPMENT_SLOT_COUNT).fill(null));
  for (const itemId of inheritedIds) {
    assert.equal(getEquipmentOwner(heirCase.state, heirCase.state.equipment.find(({ id }) => id === itemId)),
      heirCase.spareCandidate.id);
  }
  assert.deepEqual(heirCase.state.nativeHistoryEvents.find((entry) => entry.eventId === 19)?.payload,
    [19, heirCase.firstCandidate.id, heirCase.spareCandidate.id]);
  assert.equal(heirCase.state.nativeHistoryEvents.find((entry) => entry.eventId === 19)?.nativeYear, 10);
  assert.equal(heirCase.firstCandidate.nativeHistoryEvents.find((entry) => entry.eventId === 19)?.nativeYear, 10);
  assert.equal(heirCase.state.nativeYearCache, 11, 'the event keeps the pre-redate year when the cache later advances');
  assert.equal(isValidGameSave(heirCase.state), true);

  const noHeirCase = makeNativeGuestPartnerEventState({ defense: 0 });
  noHeirCase.state.seasonCount = 360;
  noHeirCase.state.nativeYearCache = 9;
  noHeirCase.state.nativeSaveMaps = { ints: { time: 360, year: 10 }, floats: {} };
  noHeirCase.state.nativeFloats = noHeirCase.state.nativeSaveMaps.floats;
  noHeirCase.state.nativeFloats = {};
  noHeirCase.firstCandidate.nativeJob = -1;
  noHeirCase.firstCandidate.apprenticeIds = [999, noHeirCase.state.disciples[2].id];
  assert.equal(equipItem(noHeirCase.state, noHeirCase.firstCandidate.id, 1).ok, true);
  advanceSeason(noHeirCase.state, () => 0.99);

  assert.deepEqual(noHeirCase.firstCandidate.equipmentIds, Array(NATIVE_EQUIPMENT_SLOT_COUNT).fill(null));
  assert.equal(getEquipmentOwner(noHeirCase.state, noHeirCase.state.equipment.find(({ id }) => id === 1)), -1);
  assert.deepEqual(noHeirCase.state.nativeHistoryEvents.find((entry) => entry.eventId === 20)?.payload,
    [20, noHeirCase.firstCandidate.id]);
  assert.equal(noHeirCase.state.nativeHistoryEvents.find((entry) => entry.eventId === 20)?.nativeYear, 10);
  assert.equal(noHeirCase.firstCandidate.nativeHistoryEvents.find((entry) => entry.eventId === 20)?.nativeYear, 10);
  assert.deepEqual(noHeirCase.state.nativeHistoryEvents.filter((entry) => [2, 19, 20].includes(entry.eventId)
    && entry.relatedPersonId === noHeirCase.firstCandidate.id).map(({ eventId }) => eventId), [2, 20],
  'checkprot records event 2 before person.dead adds the no-heir event 20');
  assert.equal(isValidGameSave(noHeirCase.state), true);

  const unknownRosterCase = makeNativeGuestPartnerEventState({ defense: 0 });
  unknownRosterCase.state.nativeFloats = {};
  unknownRosterCase.firstCandidate.nativeJob = -1;
  unknownRosterCase.firstCandidate.nativeRelationshipsKnown = false;
  unknownRosterCase.firstCandidate.nativeApprenticesKnown = false;
  assert.equal(equipItem(unknownRosterCase.state, unknownRosterCase.firstCandidate.id, 1).ok, true);
  advanceSeason(unknownRosterCase.state, () => 0.99);
  const unresolvedGear = unknownRosterCase.state.equipment.find(({ id }) => id === 1);
  assert.deepEqual(unknownRosterCase.firstCandidate.equipmentIds, Array(NATIVE_EQUIPMENT_SLOT_COUNT).fill(null));
  assert.equal(unresolvedGear.nativeOwner, null);
  assert.equal(unresolvedGear.nativeOwnerKnown, false);
  assert.equal(getEquipmentOwner(unknownRosterCase.state, unresolvedGear), null,
    'unknown apprentice data does not silently return the gear to stock or assign a guessed heir');
  assert.equal(unknownRosterCase.state.nativeHistoryEvents.some((entry) => [19, 20].includes(entry.eventId)
    && entry.relatedPersonId === unknownRosterCase.firstCandidate.id), false);
  assert.equal(isValidGameSave(unknownRosterCase.state), true);
});

test('person.dead mirrors reladead RNG, captures the root year cache, and records event 47–49 history', () => {
  const runDeath = ({ randomValue, tags = [], layer = 2, nativeYear = null }) => {
    const { state, firstCandidate, spareCandidate } = makeNativeGuestPartnerEventState({ defense: 0 });
    state.nativeFloats = {};
    firstCandidate.nativeJob = -1;
    firstCandidate.partnerId = spareCandidate.id;
    spareCandidate.tags = tags;
    spareCandidate.layer = layer;
    spareCandidate.feel = 0;
    if (Number.isInteger(nativeYear)) {
      state.seasonCount = 360;
      state.nativeYearCache = nativeYear - 1;
      state.nativeSaveMaps = { ints: { time: 360, year: nativeYear }, floats: {} };
      state.nativeFloats = state.nativeSaveMaps.floats;
    }
    advanceSeason(state, () => randomValue);
    return { state, firstCandidate, spareCandidate };
  };

  const lowRoll = runDeath({ randomValue: 0.2 });
  assert.equal(lowRoll.state.nativeHistoryEvents.some((entry) => entry.eventId === 48
    && entry.relatedPersonId === lowRoll.spareCandidate.id
    && entry.payload.join(',') === `48,${lowRoll.spareCandidate.id},3,${lowRoll.firstCandidate.id}`), true);

  const tag4Override = runDeath({ randomValue: 0.2, tags: [4] });
  assert.deepEqual(tag4Override.state.nativeHistoryEvents.filter((entry) => entry.eventId === 49).map((entry) => entry.payload), [
    [49, tag4Override.spareCandidate.id, 3, tag4Override.firstCandidate.id],
  ], 'tag 4 substitutes the fixed 0.9 value after the native Random.value call');

  const middleRoll = runDeath({ randomValue: 0.5, layer: 2 });
  assert.equal(middleRoll.spareCandidate.layer, 1);
  assert.deepEqual(middleRoll.state.nativeHistoryEvents.filter((entry) => entry.eventId === 47).map((entry) => entry.payload), [
    [47, middleRoll.spareCandidate.id, 3, middleRoll.firstCandidate.id],
  ]);

  const capturedYear = runDeath({ randomValue: 0.2, nativeYear: 10 });
  const personalRelation = capturedYear.spareCandidate.nativeHistoryEvents.find((entry) => entry.eventId === 48);
  const sectRelation = capturedYear.state.nativeHistoryEvents.find((entry) => entry.eventId === 48);
  assert.equal(personalRelation.nativeYear, 10,
    'person.addhistory captures the root year cache before this tick refreshes it');
  assert.equal(personalRelation.relatedPersonId, capturedYear.spareCandidate.id);
  assert.equal(personalRelation.nativeYearKnown, true);
  assert.equal(personalRelation.payloadOffset, 1);
  assert.deepEqual(personalRelation.nativeInputPayload, [
    10, 48, capturedYear.spareCandidate.id, 3, capturedYear.firstCandidate.id,
  ]);
  assert.equal(sectRelation.nativeYear, 10,
    'root.addhistorya formats the sect row synchronously against the same root year cache');
  assert.equal(sectRelation.nativeYearKnown, true);
  assert.equal(capturedYear.state.nativeSaveMaps.ints.year, 11,
    'the later redate refresh does not retroactively change the history row');

  for (const result of [lowRoll, tag4Override, middleRoll]) {
    assert.equal(result.spareCandidate.nativeOnChange, true,
      'person.reladead sets the recipient onchange flag after each field setter');
    assert.equal(isValidGameSave(result.state), true, 'death relationship history records pass save validation');
  }
  assert.equal(isValidGameSave(capturedYear.state), true,
    'year-prefixed personal relationship history passes save validation');
  const malformedCapture = structuredClone(capturedYear.state);
  malformedCapture.disciples.find(({ id }) => id === capturedYear.spareCandidate.id)
    .nativeHistoryEvents.find((entry) => entry.eventId === 48).nativeInputPayload[0] = 11;
  assert.equal(isValidGameSave(malformedCapture), false,
    'the captured native input year must match the personal record year');
  const malformedSectYear = structuredClone(capturedYear.state);
  malformedSectYear.nativeHistoryEvents.find((entry) => entry.eventId === 48).nativeYear = 10.5;
  assert.equal(isValidGameSave(malformedSectYear), false,
    'sect related-death history years must be signed Int32 captures');
});

test('person.dead fails closed on invalid relationship RNG and marks missing references partial', () => {
  const runDeath = ({ relation = 'partner', rolls = [] } = {}) => {
    const state = game();
    const [source, deceased, relative] = state.disciples;
    for (const person of state.disciples) {
      markKnownNoPartner(person);
      person.nativeLevelL = 2;
      person.alive = true;
      person.leave = false;
      person.guest = false;
    }
    Object.assign(source, {
      age: 20,
      nativeJob: 0,
      partnerId: deceased.id,
      nativePartnerKnown: true,
      sexCode: 3,
      tags: [],
    });
    Object.assign(deceased, {
      nativeJob: 0,
      nativePartnerKnown: true,
      sexCode: 4,
      tags: [],
    });
    relative.feel = 0;
    relative.layer = 2;

    if (relation === 'partner') deceased.partnerId = relative.id;
    if (relation === 'master') {
      deceased.masterId = relative.id;
      relative.apprenticeIds = [deceased.id];
      relative.nativeRelationshipsKnown = false;
      relative.nativeApprenticesKnown = true;
      relative.nativeConstructorListsKnown = false;
    }
    if (relation === 'missing') deceased.partnerId = 999999;

    let draws = 0;
    const result = nativeGameApi.advanceNativeAddayPartnerBreakthrough(state, source, () => rolls[draws++]);
    return { state, source, deceased, relative, result, draws };
  };

  const invalidReladead = runDeath({ relation: 'partner', rolls: [0.9, null] });
  assert.equal(invalidReladead.draws, 2, 'the invalid reladead sample is consumed once');
  assert.equal(invalidReladead.relative.feel, 0,
    'null must not coerce to the valid low roll that applies event 48');
  assert.equal(invalidReladead.relative.layer, 2);
  assert.equal(invalidReladead.state.nativeHistoryEvents.some((entry) => [47, 48, 49].includes(entry.eventId)
    && entry.relatedPersonId === invalidReladead.relative.id), false);
  assert.equal(invalidReladead.result.partnerDeathSideEffects.status, 'partial-unknown');
  assert.equal(invalidReladead.result.partnerDeathSideEffects.relationshipStatus, 'unknown-rng');
  assert.deepEqual(invalidReladead.result.partnerDeathSideEffects.unresolvedRelationshipIds,
    [invalidReladead.relative.id]);

  const invalidMasterGate = runDeath({ relation: 'master', rolls: [0.9, null, 0.2] });
  assert.equal(invalidMasterGate.draws, 2,
    'an invalid master-probability sample stops the relationship walk before another draw');
  assert.equal(invalidMasterGate.relative.feel, 0);
  assert.equal(invalidMasterGate.relative.layer, 2);
  assert.equal(invalidMasterGate.state.nativeHistoryEvents.some((entry) => [47, 48, 49].includes(entry.eventId)
    && entry.relatedPersonId === invalidMasterGate.relative.id), false);
  assert.equal(invalidMasterGate.result.partnerDeathSideEffects.status, 'partial-unknown');
  assert.equal(invalidMasterGate.result.partnerDeathSideEffects.relationshipStatus, 'unknown-rng');

  const missingRelationship = runDeath({ relation: 'missing', rolls: [0.9] });
  assert.equal(missingRelationship.result.partnerDeathSideEffects.status, 'partial-unknown',
    'a missing native relationship target must not be reported as a fully applied death');
  assert.equal(missingRelationship.result.partnerDeathSideEffects.relationshipStatus, 'partial-unknown-relationships');
  assert.deepEqual(missingRelationship.result.partnerDeathSideEffects.unresolvedRelationshipIds, [999999]);
  assert.equal(isValidGameSave(invalidReladead.state), true);
  assert.equal(isValidGameSave(invalidMasterGate.state), true);
  assert.equal(isValidGameSave(missingRelationship.state), true);
});

test('event 64 applies the master event-68 penalty only below the native index probability', () => {
  const runCapture = (randomValue) => {
    const { state, firstCandidate, spareCandidate } = makeNativeGuestPartnerEventState({ defense: 0 });
    firstCandidate.masterId = spareCandidate.id;
    spareCandidate.apprenticeIds = [99, firstCandidate.id];
    spareCandidate.nativeRelationshipsKnown = false;
    spareCandidate.nativeApprenticesKnown = true;
    spareCandidate.nativeConstructorListsKnown = false;
    advanceSeason(state, () => randomValue);
    return { state, firstCandidate, spareCandidate };
  };

  const boundary = runCapture(0.5);
  assert.equal(boundary.firstCandidate.alive, false);
  assert.equal(boundary.spareCandidate.feel, 0, 'index 1 gives a strict 0.5 probability; an equal sample does not pass');
  assert.equal(boundary.state.nativeHistoryEvents.some((entry) => entry.eventId === 68), false);

  const below = runCapture(0.49);
  assert.equal(below.spareCandidate.feel, -10);
  assert.deepEqual(below.state.nativeHistoryEvents.filter((entry) => entry.eventId === 68).map((entry) => entry.payload), [
    [68, below.firstCandidate.id, 4, below.spareCandidate.id],
  ]);
});

test('event 64 consumes the master roll when its apprentice list is unknown without inferring event 68', () => {
  const runCapture = (masterListKnown) => {
    const { state, firstCandidate, spareCandidate } = makeNativeGuestPartnerEventState({ defense: 2 });
    firstCandidate.masterId = spareCandidate.id;
    firstCandidate.fatherId = spareCandidate.id;
    firstCandidate.partnerId = state.disciples[2].id;
    spareCandidate.apprenticeIds = [firstCandidate.id];
    if (!masterListKnown) {
      spareCandidate.nativeRelationshipsKnown = false;
      spareCandidate.nativeApprenticesKnown = false;
      spareCandidate.nativeConstructorListsKnown = false;
    }
    let draws = 0;
    const rng = () => {
      draws += 1;
      return 0.99;
    };
    rng.rangeInt = (minInclusive, maxExclusive) => (
      minInclusive < maxExclusive ? maxExclusive - 1 : minInclusive
    );

    advanceSeason(state, rng);
    return { state, firstCandidate, spareCandidate, draws };
  };

  const known = runCapture(true);
  const unknown = runCapture(false);

  assert.equal(known.firstCandidate.alive, false);
  assert.equal(unknown.firstCandidate.alive, false);
  assert.equal(known.spareCandidate.feel, -10, 'the known index zero gives probability one and applies event 68');
  assert.equal(unknown.spareCandidate.feel, 0, 'unknown list membership keeps the event-68 effect unresolved');
  assert.equal(known.draws, unknown.draws,
    'person.leavec consumes its master Random.value call in both known- and unknown-list cases');
  assert.equal(unknown.draws, 6,
    'both paths consume two event rolls, one leave-event roll, the master roll, and two later event rolls');
  assert.equal(unknown.state.nativeHistoryEvents.some((entry) => entry.eventId === 68), false);
  assert.equal(isValidGameSave(known.state), true);
  assert.equal(isValidGameSave(unknown.state), true);
});

test('event 64 does not coerce an invalid master relationship RNG sample into an event-68 penalty', () => {
  const { state, firstCandidate, spareCandidate } = makeNativeGuestPartnerEventState({ defense: 2 });
  firstCandidate.masterId = spareCandidate.id;
  firstCandidate.fatherId = spareCandidate.id;
  firstCandidate.partnerId = state.disciples[2].id;
  spareCandidate.apprenticeIds = [firstCandidate.id];
  let draws = 0;
  const rng = () => {
    draws += 1;
    return draws === 4 ? null : 0.99;
  };
  rng.rangeInt = (minInclusive, maxExclusive) => (
    minInclusive < maxExclusive ? maxExclusive - 1 : minInclusive
  );

  advanceSeason(state, rng);

  assert.equal(draws, 6, 'the invalid master draw stops relationship fallout but preserves later known event draws');
  assert.equal(firstCandidate.alive, false, 'event 64 capture effects before the relation roll remain applied');
  assert.equal(spareCandidate.feel, 0, 'null must not coerce to a low roll that penalizes the master');
  assert.equal(state.nativeHistoryEvents.some((entry) => entry.eventId === 68), false);
  assert.ok(state.nativeHistoryEvents.some((entry) => entry.eventId === 64));
  assert.equal(isValidGameSave(state), true);
});

test('event 64 does not infer event-68 penalties from unknown native relations', () => {
  const { state, firstCandidate, spareCandidate } = makeNativeGuestPartnerEventState({ defense: 2 });
  firstCandidate.partnerId = spareCandidate.id;
  firstCandidate.nativeRelationshipsKnown = false;

  advanceSeason(state, () => 0.99);

  assert.equal(firstCandidate.alive, false);
  assert.equal(spareCandidate.feel, 0);
  assert.equal(state.nativeHistoryEvents.some((entry) => entry.eventId === 68), false);
  assert.equal(firstCandidate.nativeHistoryEvents.some((entry) => entry.eventId === 64), true);
  assert.equal(isValidGameSave(state), true);
});

test('event 63 does not search past a blocked friends[0] candidate', () => {
  const { state, firstCandidate, spareCandidate } = makeNativeGuestPartnerEventState({ defense: 100, firstNativeJob: 1 });
  advanceSeason(state, () => 0.99);

  assert.equal(firstCandidate.alive, true);
  assert.equal(spareCandidate.alive, true);
  assert.equal(state.nativeHistoryEvents.some((entry) => entry.eventId === 63 || entry.eventId === 64), false);
  assert.equal(state.guardFormation.defense, 100);
});

test('secret-realm party gates use an inner captain, target realm, and combined current force', () => {
  const state = game();
  assert.equal(getExplorationStatus(state).running, false, 'exploration stalls until a captain is chosen');
  assert.equal(setExplorationLeader(state, 3).ok, false, 'a guest cannot be dispatched as an inner disciple');
  assert.equal(setExplorationLeader(state, 1).ok, true);

  state.disciples[0].attack = 10;
  assert.equal(getExplorationStatus(state).forceMet, false, 'the captain force alone is below the first realm threshold');
  assert.equal(setExplorationDeputy(state, 2, true).ok, true, 'an inner disciple can be a deputy while assigned to a sect job');
  assert.equal(getExplorationStatus(state).totalAttack, 42);
  assert.equal(getExplorationStatus(state).running, true, 'captain and deputies combine their current force');

  state.exploration.progressByTarget['realm-0'] = 12;
  assert.equal(setExplorationTarget(state, 'realm-1').ok, true);
  assert.equal(getExplorationStatus(state).leader, null, 'each native target has its own team roles');
  assert.equal(setExplorationLeader(state, 1).ok, true);
  state.disciples[0].realm = 0;
  state.disciples[0].attack = 300;
  state.disciples[1].attack = 300;
  assert.equal(getExplorationStatus(state).leaderRealmMet, false, 'the target gate applies to the captain');
  state.disciples[0].realm = 1;
  assert.equal(getExplorationStatus(state).running, true);

  setExplorationTarget(state, 'realm-0');
  assert.equal(getExplorationStatus(state).progress, 12, 'changing targets preserves the prior target progress');
  assert.deepEqual(getExplorationEligibleDisciples(state).map((person) => person.id), [1, 2, 4]);
  assert.equal(setExplorationDeputy(state, 2, false).ok, true);
  assert.deepEqual(state.exploration.teamsByTarget['realm-0'].deputyIds, [-1], 'removing a deputy preserves its native slot as a hole');
  assert.equal(isValidGameSave(state), true, 'the current save schema accepts the native -1 slot sentinel');
  assert.equal(setExplorationDeputy(state, 2, true).ok, true);
  assert.deepEqual(state.exploration.teamsByTarget['realm-0'].deputyIds, [-1, 2], 'a new deputy appends after the existing slot range');
  state.exploration.teamsByTarget['realm-0'].deputyIds = [-1, -1];
  assert.equal(isValidGameSave(state), true);
});

test('secret-realm teams are stored independently for each target', () => {
  const state = game();
  setExplorationLeader(state, 1);
  setExplorationDeputy(state, 2, true);
  setExplorationTarget(state, 'realm-1');

  assert.equal(getExplorationStatus(state).leader, null);
  assert.equal(getExplorationStatus(state).deputies.length, 0);
  setExplorationLeader(state, 4);
  assert.equal(getExplorationStatus(state).leader.id, 4);

  setExplorationTarget(state, 'realm-0');
  assert.equal(getExplorationStatus(state).leader.id, 1);
  assert.deepEqual(getExplorationStatus(state).deputies.map((person) => person.id), [2]);
  assert.equal(isValidGameSave(state), true);
});

test('secret-realm team can bind to an explicit W2 roster slot without conflating duplicate target options', () => {
  const state = game();
  const [captain, deputy, secondDeputy, replacement] = state.disciples;
  state.nativeSaveMaps = { ints: {
    work21lv: 3,
    work2tar0: 1,
    work2tar0boss: captain.id,
    work2tar0lv: 1,
    work2tar0p0: deputy.id,
    work2tar1: 1,
    work2tar1boss: -1,
    work2tar1lv: 0,
    work2tar2: 2,
    work2tar2boss: -1,
    work2tar2lv: 0,
    work3tar0boss: replacement.id,
    work4tar0boss: secondDeputy.id,
  } };
  Object.assign(captain, { nativeJob: 20, job: 'guard' });
  Object.assign(deputy, { nativeJob: 200, job: 'guard' });
  Object.assign(secondDeputy, { nativeJob: 40, job: 'mining', guest: false });
  Object.assign(replacement, { nativeJob: 30, job: 'herbs' });
  const targetId = EXPLORATION_TARGETS[1].id;
  assert.equal(setExplorationTarget(state, targetId).ok, true);
  assert.deepEqual(getNativeW2RosterSlotsForTarget(state, 1).map(({ slotIndex }) => slotIndex), [0, 1],
    'both W2 slots that store option 1 remain independently selectable');
  assert.equal(setExplorationNativeW2RosterSlot(state, 2).ok, false,
    'the target option value cannot be mistaken for a roster-slot index');
  assert.equal(setExplorationNativeW2RosterSlot(state, 0).ok, true);
  assert.equal(getExplorationStatus(state).leader.id, captain.id);
  assert.deepEqual(getExplorationStatus(state).deputies.map(({ id }) => id), [deputy.id]);

  assert.equal(setExplorationLeader(state, replacement.id).ok, true);
  assert.equal(state.nativeSaveMaps.ints.work2tar0boss, replacement.id);
  assert.equal(state.nativeSaveMaps.ints.work3tar0boss, -1);
  assert.equal(captain.nativeJob, 0, 'the previous mapped captain is vacated');
  assert.equal(getExplorationStatus(state).leader.id, replacement.id);

  assert.equal(setExplorationDeputy(state, secondDeputy.id, true).ok, true);
  assert.equal(state.nativeSaveMaps.ints.work2tar0lv, 2,
    'a full existing p range appends a native slot before assigning the new deputy');
  assert.equal(state.nativeSaveMaps.ints.work2tar0p1, secondDeputy.id);
  assert.equal(secondDeputy.nativeJob, 201);
  assert.equal(setExplorationDeputy(state, deputy.id, false).ok, true);
  assert.equal(state.nativeSaveMaps.ints.work2tar0p0, -1);
  assert.equal(state.nativeSaveMaps.ints.work2tar0lv, 2, 'removal preserves the native lv and hole');
  assert.deepEqual(getExplorationStatus(state).deputies.map(({ id }) => id), [secondDeputy.id]);

  state.nativeSaveMaps.ints.work2tar0 = 2;
  assert.equal(getExplorationStatus(state).nativeW2RosterSlotStale, true,
    'editing the slot target does not silently remap the selected roster slot');
  assert.equal(getExplorationStatus(state).leader, null);
  const captainBeforeStaleAssignment = state.nativeSaveMaps.ints.work2tar0boss;
  assert.equal(setExplorationLeader(state, deputy.id).ok, false,
    'a stale native slot cannot be mutated through the old exploration target link');
  assert.equal(state.nativeSaveMaps.ints.work2tar0boss, captainBeforeStaleAssignment,
    'rejecting the stale assignment leaves the native captain untouched');
  state.nativeSaveMaps.ints.work2tar0 = 1;
  assert.equal(setExplorationNativeW2RosterSlot(state, 1).ok, true,
    'the duplicate option can bind to its other explicit roster slot');
  assert.equal(getExplorationStatus(state).leader, null,
    'the second slot reads its own unassigned captain instead of inheriting slot zero');
  assert.equal(setExplorationNativeW2RosterSlot(state, '').ok, true);
  assert.equal(state.exploration.teamsByTarget[targetId].nativeW2RosterSlotIndex, undefined,
    'clearing the native slot link returns to the separately saved local prototype team');
  assert.equal(isValidGameSave(state), true);

  const invalidSlotLink = JSON.parse(JSON.stringify(state));
  invalidSlotLink.exploration.teamsByTarget[targetId].nativeW2RosterSlotIndex = 9;
  assert.equal(isValidGameSave(invalidSlotLink), false);
});

test('imported W2 cwtime advances slot-target ledgers independently and syncs reloaded float maps', () => {
  const state = game();
  const [captain] = state.disciples;
  const target = EXPLORATION_TARGETS[0];
  const threshold = target.nativeWorktimeValue;
  state.nativeSaveMaps = { ints: {
    w2: 0,
    work21lv: 2,
    work2tar0: target.index,
    work2tar0boss: captain.id,
    work2tar0lv: 0,
    work2tar1: target.index,
    work2tar1boss: -1,
    work2tar1lv: 0,
    work2boss: -1,
  } };
  Object.assign(captain, { nativeJob: 20, job: 'guard', nativeWork: Array(7).fill(125) });
  state.exploration.progressByTarget[target.id] = 23;
  assert.equal(setExplorationTarget(state, target.id).ok, true);
  assert.equal(setExplorationNativeW2RosterSlot(state, 0).ok, true);
  state.nativeFloats = {
    money: 160, moneyspeed: 0, people: 60, peoplespeed: 0,
    grass0: 0, grass0speed: 0, rock0: 0, rock0speed: 0,
    [`work2tar0speed`]: 1.25,
    [`work2tar0time${target.index}`]: threshold - 1.25,
    [`work2tar1speed`]: 0.5,
    [`work2tar1time${target.index}`]: 5,
  };
  state.nativeSaveMaps.floats = { ...state.nativeFloats };
  state.resources.stones = 160;
  state.resources.herbs = 0;
  state.resources.ore = 0;

  const selectedBefore = getExplorationStatus(state);
  assert.equal(selectedBefore.nativeW2ProgressKey, `work2tar0time${target.index}`);
  assert.equal(selectedBefore.progress, threshold - 1.25,
    'the linked view reads its exact native roster-slot/target progress key');
  assert.equal(selectedBefore.efficiency, 1.25,
    'the linked view reads the saved cwtime speed key');

  const firstUpdate = advanceSeason(state, () => 0.99);
  assert.equal(firstUpdate.nativeWorkLedger.w2.cwtime.applied, true);
  assert.equal(firstUpdate.nativeWorkLedger.w2.cwtime.completedSlots, 1);
  assert.equal(firstUpdate.exploration.nativeCwtimeApplied, true);
  assert.equal(firstUpdate.exploration.completed, 1);
  assert.equal(firstUpdate.exploration.progress, 0);
  assert.equal(state.nativeFloats[`work2tar0time${target.index}`], 0,
    'cwtime resets only the completed slot-target progress key');
  assert.equal(state.nativeFloats[`work2tar1time${target.index}`], 5.5,
    'a duplicate option in another roster slot progresses on its separate key');
  assert.equal(state.exploration.progressByTarget[target.id], 23,
    'the native slot ledger is not mixed with the local per-target prototype estimate');
  assert.equal(state.nativeSaveMaps.floats[`work2tar0time${target.index}`], 0,
    'the retained source float map is synchronized as well as the UI projection');
  assert.equal(state.nativeSaveMaps.floats[`work2tar1time${target.index}`], 5.5);

  const reloaded = JSON.parse(JSON.stringify(state));
  const secondUpdate = advanceSeason(reloaded, () => 0.99);
  assert.equal(secondUpdate.exploration.progress, 1.25);
  assert.equal(reloaded.nativeFloats[`work2tar0time${target.index}`], 1.25);
  assert.equal(reloaded.nativeSaveMaps.floats[`work2tar0time${target.index}`], 1.25,
    'after JSON reload the independently materialized maps remain synchronized');
  assert.equal(reloaded.nativeFloats[`work2tar1time${target.index}`], 6);
  assert.equal(reloaded.nativeSaveMaps.floats[`work2tar1time${target.index}`], 6);
  assert.equal(isValidGameSave(reloaded), true);

  assert.equal(setExplorationNativeW2RosterSlot(reloaded, 1).ok, true);
  const noCaptain = getExplorationStatus(reloaded);
  assert.equal(noCaptain.running, false, 'helpw22 team eligibility remains separately visible');
  assert.equal(noCaptain.nativeW2EligibilityMet, false);
  assert.equal(noCaptain.nativeW2LedgerWillUpdate, true,
    'the imported cwtime path still applies a nonzero saved speed without an assigned captain');
  const thirdUpdate = advanceSeason(reloaded, () => 0.99);
  assert.equal(thirdUpdate.exploration.progress, 6.5,
    'the visible native slot follows its saved cwtime ledger even while help-based eligibility is unmet');
  assert.equal(reloaded.nativeFloats[`work2tar1time${target.index}`], 6.5);
});

test('imported W2 cwtime preserves a missing saved speed as zero instead of synthesizing one', () => {
  const state = game();
  const target = EXPLORATION_TARGETS[0];
  state.nativeSaveMaps = { ints: {
    w2: 0,
    work21lv: 1,
    work2tar0: target.index,
    work2tar0boss: state.disciples[0].id,
    work2tar0lv: 0,
    work2boss: -1,
  } };
  state.nativeFloats = { money: 0, people: 0 };
  state.nativeSaveMaps.floats = { money: 0, people: 0 };
  assert.equal(setExplorationNativeW2RosterSlot(state, 0).ok, true);
  assert.equal(Object.hasOwn(state.nativeFloats, 'work2tar0speed'), false,
    'choosing the replica view link does not mutate the native saved speed');
  assert.equal(getExplorationStatus(state).efficiency, 0,
    'cwtime reads the missing float-map key as zero');

  advanceSeason(state, () => 0.99);
  assert.equal(Object.hasOwn(state.nativeFloats, 'work2tar0speed'), false,
    'cwtime itself consumes the saved speed and does not recompute it');
  assert.equal(state.nativeFloats[`work2tar0time${target.index}`], 0);
  assert.equal(Object.hasOwn(state.nativeSaveMaps.floats, 'work2tar0speed'), false);
});

test('lock tower saves a selection-only roster preview without progress or rewards', () => {
  const state = game();
  state.exploration.progressByTarget['realm-0'] = 12;

  assert.equal(setExplorationTarget(state, 'lock-tower').ok, true);
  const initial = getExplorationStatus(state);
  assert.equal(initial.mode, 'selection-only');
  assert.equal(initial.selectionOnly, true);
  assert.equal(initial.progress, null);
  assert.equal(initial.requiredProgress, null);
  assert.equal(initial.minimumAttack, null);
  assert.equal(initial.running, false);
  assert.deepEqual(getExplorationRosterOptions(state).map((person) => person.id), [1, 2, 3, 4],
    'preview exposes roster records without claiming native tower eligibility');

  assert.equal(setExplorationLeader(state, 3).ok, true,
    'a guest can be selected in the preview because tower admission is unknown');
  assert.equal(setExplorationDeputy(state, 2, true).ok, true);
  assert.equal(getExplorationStatus(state).leader.id, 3);
  assert.deepEqual(getExplorationStatus(state).deputies.map((person) => person.id), [2]);
  assert.equal(state.exploration.progressByTarget['realm-0'], 12);
  assert.equal(Object.hasOwn(state.exploration.progressByTarget, 'lock-tower'), false);
  assert.equal(Object.hasOwn(state.exploration.completionsByTarget, 'lock-tower'), false);
  assert.equal(isValidGameSave(state), true);

  const invalidTowerProgress = JSON.parse(JSON.stringify(state));
  invalidTowerProgress.exploration.progressByTarget['lock-tower'] = 1;
  assert.equal(isValidGameSave(invalidTowerProgress), false,
    'the save schema rejects unverified tower progress');

  const result = advanceSeason(state, () => 0.99);
  assert.equal(result.exploration.selectionOnly, true);
  assert.equal(result.exploration.completed, 0);
  assert.deepEqual(result.exploration.rewards, []);
  assert.equal(Object.hasOwn(state.exploration.progressByTarget, 'lock-tower'), false);
  assert.equal(Object.hasOwn(state.exploration.completionsByTarget, 'lock-tower'), false);
  assert.equal(state.exploration.progressByTarget['realm-0'], 12,
    'ordinary target progress remains isolated from the tower preview');
  assert.equal(isValidGameSave(state), true);

  setExplorationTarget(state, 'realm-0');
  assert.equal(getExplorationStatus(state).leader, null);
  setExplorationTarget(state, 'lock-tower');
  assert.equal(getExplorationStatus(state).leader.id, 3,
    'tower preview roles are stored independently from ordinary secret-realm teams');
});

test('secret-realm role score follows retarspeed base and per-member integer truncation', () => {
  const state = game();
  const [captain, deputy, , peakMaster] = state.disciples;
  state.rootEffect[10] = 0;
  for (const person of [captain, deputy, peakMaster]) {
    person.nativeEffectsKnown = true;
    person.effects = Array.from({ length: 3 }, () => Array(11).fill(0));
  }
  captain.effects[0][10] = 25.9;
  deputy.effects[0][10] = -19.1;
  peakMaster.effects[0][10] = 10.9;
  peakMaster.job = 'peak-master';
  peakMaster.nativeJob = 2;
  setExplorationLeader(state, captain.id);
  setExplorationDeputy(state, deputy.id, true);

  const status = getExplorationStatus(state);
  assert.equal(status.peakMaster.id, peakMaster.id);
  assert.equal(status.roleScore, 115,
    'the peak base truncates to 110, then captain/deputy deltas are +25 and -20');
  assert.equal(status.efficiency, Math.fround(1.15),
    'flashworknum scales the retarspeed role score by 1/100 before cwtime progress');
  assert.deepEqual(status.nativeRoleAggregate.contributors.map(({ truncatedRate, delta }) => ({ truncatedRate, delta })), [
    { truncatedRate: 125, delta: 25 },
    { truncatedRate: 80, delta: -20 },
  ]);
  assert.equal(status.estimated, true,
    'this secret-realm preview still estimates eligibility, tick cadence, and Unity RNG parity');

  peakMaster.job = 'cultivate';
  const withoutPeak = getExplorationStatus(state);
  assert.equal(withoutPeak.roleScore, 105, 'an absent work2boss entry uses the native base value 100');
  assert.equal(withoutPeak.efficiency, Math.fround(1.05));
});

test('secret-realm retarspeed uses saved native _work values before converting to cwtime speed', () => {
  const state = game();
  const [captain, deputy, , peakMaster] = state.disciples;
  for (const person of [captain, deputy, peakMaster]) {
    person.nativeWork = Array(7).fill(100);
  }
  captain.nativeWork[2] = 125.9;
  deputy.nativeWork[2] = 80.9;
  peakMaster.nativeWork[2] = 110.9;
  peakMaster.job = 'peak-master';
  peakMaster.nativeJob = 2;
  setExplorationLeader(state, captain.id);
  setExplorationDeputy(state, deputy.id, true);

  const status = getExplorationStatus(state);
  assert.equal(status.nativeRoleAggregate.rate, 115);
  assert.equal(status.efficiency, Math.fround(1.15));
  assert.equal(status.peakEfficiency.source, 'saved-native-work-vector');
  assert.equal(status.memberEfficiencies[0].source, 'saved-native-work-vector');
});

test('secret-realm deputy slots retain holes and enforce the native ten-slot limit', () => {
  const state = game();
  const original = state.disciples[0];
  for (let offset = 0; offset < 11; offset += 1) {
    state.disciples.push({ ...original, id: 100 + offset, name: `候補${offset}`, equipmentIds: [] });
  }
  setExplorationLeader(state, original.id);
  for (let offset = 0; offset < 10; offset += 1) {
    assert.equal(setExplorationDeputy(state, 100 + offset, true).ok, true);
  }
  assert.equal(setExplorationDeputy(state, 110, true).ok, false);
  assert.equal(setExplorationDeputy(state, 103, false).ok, true);
  assert.deepEqual(state.exploration.teamsByTarget['realm-0'].deputyIds, [100, 101, 102, -1, 104, 105, 106, 107, 108, 109]);
  assert.equal(getExplorationStatus(state).deputySlotCount, 10);
  assert.equal(getExplorationStatus(state).deputies.length, 9, 'hole slots do not contribute a person');
  assert.equal(setExplorationDeputy(state, 110, true).ok, false,
    'native add callbacks append at lv and cannot reuse a departed slot');
});

test('secret-realm xun simulation rolls each native reward row independently and labels Unity RNG as estimated', () => {
  const state = game();
  setExplorationLeader(state, 1);
  state.resources.stones = 0;
  state.resources.herbs = 0;
  state.resources.ore = 0;
  const stonesBefore = state.resources.stones;
  const statusBefore = getExplorationStatus(state);
  state.exploration.progressByTarget[statusBefore.target.id] = statusBefore.requiredProgress - statusBefore.efficiency;
  const rewardRolls = [1.98, 1.8, 1.8];
  const rewardRangeCalls = [];
  const rng = Object.assign(() => 0.99, {
    rangeFloat(minInclusive, maxInclusive) {
      rewardRangeCalls.push([minInclusive, maxInclusive]);
      return rewardRolls.shift();
    },
  });
  const result = advanceSeason(state, rng);

  assert.equal(result.exploration.completed, 1);
  assert.equal(result.exploration.estimated, true);
  assert.equal(result.exploration.completionCount, 1);
  assert.equal(result.exploration.progress, 0);
  assert.deepEqual(result.exploration.rewards, [
    { resourceId: 0, amount: 198 },
    { resourceId: 2, amount: 9 },
    { resourceId: 10, amount: 9 },
  ]);
  assert.deepEqual(rewardRangeCalls, [[0, 2], [0, 2], [0, 2]],
    'each native work2reward row gets its own Float Range sample');
  assert.equal(state.resources.herbs, 9, 'work2reward type 2 enters the grass0 balance');
  assert.equal(state.resources.ore, 9, 'work2reward type 10 enters the rock0 balance');
  assert.deepEqual(state.resources.nativeItems, { 2: 9, 10: 9 },
    'work2reward rows stay synchronized with the shared native item inventory');
  assert.equal(state.resources.stones, stonesBefore + 198);
  assert.match(state.log[0].body, /靈石 ×198、月下草 ×9、青玉 ×9/,
    'exploration completion uses the recovered root.rereward display labels for its reward IDs');
  assert.equal(isValidGameSave(state), true);
});

test('secret-realm invalid reward RNG stays unknown without crediting a coerced amount', () => {
  const targetState = () => {
    const state = game();
    setExplorationLeader(state, 1);
    state.resources.stones = 0;
    state.resources.herbs = 0;
    state.resources.ore = 0;
    const status = getExplorationStatus(state);
    state.exploration.progressByTarget[status.target.id] = status.requiredProgress - status.efficiency;
    return state;
  };
  const makeRng = (firstRewardSample) => {
    let rewardIndex = 0;
    return Object.assign(() => 0.5, {
      rangeFloat(minInclusive, maxInclusive) {
        if (!new Error().stack?.includes('grantEstimatedExplorationRewards')) {
          return (minInclusive + maxInclusive) / 2;
        }
        const index = rewardIndex++;
        return index === 0 ? firstRewardSample : (minInclusive + maxInclusive) / 2;
      },
    });
  };

  for (const invalidSample of [null, '0.5', true, Number.NaN, -0.1, 2.1]) {
    const state = targetState();
    const control = targetState();
    const result = advanceSeason(state, makeRng(invalidSample));
    const controlResult = advanceSeason(control, makeRng(0));

    assert.equal(result.exploration.completed, 1);
    assert.equal(result.exploration.rewardStatus, 'partial-unknown-rng');
    assert.deepEqual(result.exploration.rewardUnknowns, [{
      index: 0,
      resourceId: 0,
      status: 'unknown-rng',
      reason: 'random-range-value-out-of-range',
      sample: invalidSample,
    }]);
    assert.deepEqual(result.exploration.rewards, controlResult.exploration.rewards,
      'the malformed first draw is skipped while later independent reward rows remain ordered');
    assert.equal(state.resources.stones, control.resources.stones,
      'a coercible or out-of-range first draw does not change the money balance');
    assert.equal(state.resources.herbs, control.resources.herbs);
    assert.equal(state.resources.ore, control.resources.ore);
    assert.match(state.log[0].body, /亂數結果未知/,
      'the completion history does not report an invalid draw as an empty reward result');
    assert.equal(isValidGameSave(state), true);
  }
});

test('imported W2 completion carries invalid reward RNG through its slot settlement', () => {
  const state = game();
  const [captain] = state.disciples;
  const target = EXPLORATION_TARGETS[0];
  Object.assign(captain, { nativeJob: 20, job: 'guard', nativeWork: Array(7).fill(125) });
  state.nativeSaveMaps = { ints: {
    w2: 0,
    work21lv: 1,
    work2tar0: target.index,
    work2tar0boss: captain.id,
    work2tar0lv: 0,
  } };
  state.nativeFloats = {
    money: 0, moneyspeed: 0, people: 0, peoplespeed: 0,
    grass0: 0, grass0speed: 0, rock0: 0, rock0speed: 0,
    work2tar0speed: 1,
    [`work2tar0time${target.index}`]: target.nativeWorktimeValue - 1,
  };
  state.nativeSaveMaps.floats = { ...state.nativeFloats };
  setExplorationTarget(state, target.id);
  setExplorationLeader(state, captain.id);
  assert.equal(setExplorationNativeW2RosterSlot(state, 0).ok, true);

  let rewardIndex = 0;
  const rng = Object.assign(() => 0.5, {
    rangeFloat(minInclusive, maxInclusive) {
      if (!new Error().stack?.includes('grantEstimatedExplorationRewards')) {
        return (minInclusive + maxInclusive) / 2;
      }
      const index = rewardIndex++;
      return index === 0 ? null : (minInclusive + maxInclusive) / 2;
    },
  });
  const result = advanceSeason(state, rng);

  assert.equal(result.nativeWorkLedger.w2.cwtime.completedSlots, 1);
  assert.deepEqual(result.nativeWorkLedger.w2.cwtime.rewardUnknowns, [{
    slotIndex: 0,
    targetValue: target.index,
    draws: [{
      index: 0,
      resourceId: 0,
      status: 'unknown-rng',
      reason: 'random-range-value-out-of-range',
      sample: null,
    }],
  }]);
  assert.equal(result.exploration.nativeCwtimeApplied, true);
  assert.equal(result.exploration.rewardStatus, 'partial-unknown-rng');
  assert.equal(result.exploration.rewardUnknowns[0].resourceId, 0);
  assert.equal(result.exploration.rewards.some(({ resourceId }) => resourceId === 0), false);
});

test('fresh native start carries estimated secret-realm rewards into saved and visible float balances', () => {
  const state = createGame('新局秘境帳本', { initialTraits: [] });
  const leader = state.disciples[0];
  assert.equal(setExplorationLeader(state, leader.id).ok, true);
  const before = getExplorationStatus(state);
  state.exploration.progressByTarget[before.target.id] = before.requiredProgress - before.efficiency;

  let rewardDraw = 0;
  const rng = Object.assign(() => 0.99, {
    rangeFloat(minInclusive, maxInclusive) {
      if (!new Error().stack?.includes('grantEstimatedExplorationRewards')) {
        return (minInclusive + maxInclusive) / 2;
      }
      return rewardDraw++ === 0 ? 0.87 : (minInclusive + maxInclusive) / 2;
    },
  });
  const result = advanceSeason(state, rng);

  assert.equal(result.exploration.completed, 1);
  assert.equal(result.exploration.rewardStatus, 'estimated');
  assert.deepEqual(result.exploration.rewards, [
    { resourceId: 0, amount: 87 },
    { resourceId: 2, amount: 5 },
    { resourceId: 10, amount: 5 },
  ]);
  for (const [key, amount] of [['money', 87], ['grass0', 5], ['rock0', 5]]) {
    assert.equal(state.nativeFloats[key], amount, `live native float ${key} receives the reward`);
    assert.equal(state.nativeSaveMaps.floats[key], amount, `saved native float ${key} receives the reward`);
  }
  assert.equal(state.resources.stones, 87, 'visible spirit stones follow the saved money balance');
  assert.equal(state.resources.herbs, 5, 'visible herbs follow grass0');
  assert.equal(state.resources.ore, 5, 'visible ore follows rock0');
});

test('secret-realm completion writes the recovered balance keys in imported native float ledgers', () => {
  const initialLedger = {
    money: 100,
    people: 70,
    ...Object.fromEntries(Array.from({ length: 8 }, (_, index) => [`grass${index}`, 100 + index])),
    ...Object.fromEntries(Array.from({ length: 8 }, (_, index) => [`rock${index}`, 200 + index])),
  };
  const makeState = (targetId) => {
    const state = game();
    state.nativeFloats = structuredClone(initialLedger);
    state.resources.stones = initialLedger.money;
    state.resources.protectedPeople = initialLedger.people;
    state.resources.herbs = initialLedger.grass0;
    state.resources.ore = initialLedger.rock0;
    setExplorationTarget(state, targetId);
    setExplorationLeader(state, 1);
    return state;
  };
  for (const [idText, key] of Object.entries(NATIVE_SECRET_REALM_REWARD_LEDGER_KEYS)) {
    const resourceId = Number(idText);
    const state = makeState('realm-0');
    const before = state.nativeFloats[key];
    const flowKey = key === 'money' ? 'moneyspeed' : key === 'people' ? 'peoplespeed' : `${key}speed`;
    state.nativeFloats[flowKey] = 13.5;

    gameApi.grantEstimatedExplorationResource(state, resourceId, 7);

    assert.equal(state.nativeFloats[key], before + 7,
      `work2reward type ${resourceId} adds only its amount to native float key ${key}`);
    assert.equal(state.nativeFloats[flowKey], 13.5,
      `reward ID ${resourceId} credits ${key}, not the separate ${flowKey} rate key`);
    if (resourceId === 0) assert.equal(state.resources.stones, state.nativeFloats.money);
    else if (resourceId === 1) assert.equal(state.resources.protectedPeople, state.nativeFloats.people);
    else if (resourceId === 2) assert.equal(state.resources.herbs, state.nativeFloats.grass0);
    else if (resourceId === 10) assert.equal(state.resources.ore, state.nativeFloats.rock0);
    else assert.equal(state.resources.nativeItems[resourceId], state.nativeFloats[key]);
  }
  assert.deepEqual(Object.keys(NATIVE_SECRET_REALM_REWARD_LEDGER_KEYS).map(Number).sort((a, b) => a - b),
    Array.from({ length: 18 }, (_, i) => i));
});

test('an explicit secret-realm people reward replaces an integers-backed fallback after creating its float ledger', () => {
  const state = game();
  state.nativeFloats = { money: 0, grass0: 0, rock0: 0 };
  state.nativeSaveMaps = { floats: structuredClone(state.nativeFloats) };
  state.resources.protectedPeople = 70;
  state.resources.nativeItems = {};

  gameApi.grantEstimatedExplorationResource(state, 1, 7);

  assert.equal(state.nativeFloats.people, 7);
  assert.equal(state.nativeSaveMaps.floats.people, 7);
  assert.equal(state.resources.protectedPeople, 7);
  assert.equal(state.resources.nativeItems[1], 7);
});

test('secret-realm rewards use the retained native float map when the projected ledger is unknown', () => {
  const state = game();
  state.nativeFloats = null;
  state.nativeSaveMaps = { floats: { money: 5 } };
  state.resources.stones = 0;

  gameApi.grantEstimatedExplorationResource(state, 0, 7);

  assert.equal(state.nativeSaveMaps.floats.money, 12,
    'the pinned work2reward money add starts from the saved native balance');
  assert.equal(state.nativeFloats.money, 12);
  assert.equal(state.resources.stones, 12,
    'the visible resource projection follows the written native balance');
});

test('secret-realm reward truncation follows native float32 operations at integer boundaries', () => {
  const state = game();
  setExplorationLeader(state, 1);
  const statusBefore = getExplorationStatus(state);
  state.exploration.progressByTarget[statusBefore.target.id] = statusBefore.requiredProgress - statusBefore.efficiency;
  const result = advanceSeason(state, () => 0.87);

  assert.equal(result.exploration.completed, 1);
  assert.deepEqual(result.exploration.rewards, [
    { resourceId: 0, amount: 26 },
    { resourceId: 2, amount: 1 },
    { resourceId: 10, amount: 1 },
  ], 'the 0.87 mask-derived sample rounds native Single multiplication to 26 before integer truncation');
});

test('secret-realm completion resets excess progress and settles at most once per simulated update', () => {
  const state = game();
  setExplorationLeader(state, 1);
  const before = getExplorationStatus(state);
  state.exploration.progressByTarget[before.target.id] = before.requiredProgress + (before.efficiency * 5);

  const result = advanceSeason(state, () => 0.99);

  assert.equal(result.exploration.completed, 1);
  assert.equal(result.exploration.progress, 0);
  assert.equal(state.exploration.completionsByTarget[before.target.id], 1);
});

test('v15 saves migrate to the current schema with an empty, valid expedition state', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const oldSave = game();
  oldSave.version = 15;
  delete oldSave.exploration;
  values.set(VERSION_15_SAVE_KEY, JSON.stringify(oldSave));

  const migrated = loadSavedGame(storage);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.deepEqual(migrated.exploration, {
    targetId: 'realm-0', teamsByTarget: {}, progressByTarget: {}, completionsByTarget: {},
  });
  assert.equal(isValidGameSave(migrated), true);
  assert.equal(JSON.parse(values.get(SAVE_KEY)).version, SAVE_VERSION);
});

test('v17 saves migrate to the current schema and seed independent work counts from their prior roster', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const oldSave = game();
  oldSave.version = 17;
  delete oldSave.workforceCounts;
  oldSave.resources.stones = 12345;
  values.set(VERSION_17_SAVE_KEY, JSON.stringify(oldSave));

  const migrated = loadSavedGame(storage);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.equal(migrated.resources.stones, 12345);
  assert.equal(migrated.disciples[1].job, 'herbs');
  assert.equal(migrated.disciples[1].nativeJob, 300);
  assert.deepEqual(migrated.workforceCounts, { herbs: 1, mining: 1, alchemy: 0, forge: 0 });
  assert.equal(isValidGameSave(migrated), true);
  assert.equal(JSON.parse(values.get(SAVE_KEY)).version, SAVE_VERSION);
});

test('v18 save migration creates independent work counts and native member roster bounds', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const oldSave = game();
  oldSave.version = 18;
  oldSave.disciples[0].job = 'alchemy';
  delete oldSave.workforceCounts;
  values.set(VERSION_18_SAVE_KEY, JSON.stringify(oldSave));

  const migrated = loadSavedGame(storage);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.deepEqual(migrated.workforceCounts, { herbs: 1, mining: 1, alchemy: 1, forge: 0 });
  assert.equal(getNativeWorkRosterSlotCount(migrated, 'herbs', 0), 1);
  assert.equal(getWorkforceCount(migrated, 'alchemy'), 1);
  assert.equal(isValidGameSave(migrated), true);
  assert.equal(JSON.parse(values.get(SAVE_KEY)).version, SAVE_VERSION);
});

test('v19 saves migrate to the current schema and seed each target lv from the highest retained p slot', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const oldSave = game();
  oldSave.version = 19;
  oldSave.disciples[0].job = 'herbs';
  oldSave.disciples[0].nativeJob = 302;
  delete oldSave.nativeWorkRosterCounts;
  values.set(VERSION_19_SAVE_KEY, JSON.stringify(oldSave));

  const migrated = loadSavedGame(storage);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.equal(getNativeWorkRosterSlotCount(migrated, 'herbs', 0), 3,
    'legacy v19 cannot recover trailing empty slots, so it seeds through the highest assigned slot');
  assert.equal(isValidGameSave(migrated), true);
  assert.equal(JSON.parse(values.get(SAVE_KEY)).version, SAVE_VERSION);
});

test('v21 saves add empty native book-writing state while preserving each disciple and library record', () => {
  const oldSave = game();
  oldSave.version = 21;
  oldSave.disciples[0].techniqueId = 2;
  delete oldSave.bookWriterId;
  for (const person of oldSave.disciples) delete person.nativeBookWriteProgress;
  const values = new Map([[VERSION_21_SAVE_KEY, JSON.stringify(oldSave)]]);
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };

  const migrated = loadSavedGame(storage);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.equal(migrated.bookWriterId, null);
  assert.ok(migrated.disciples.every((person) => person.nativeBookWriteProgress === 0));
  assert.equal(migrated.disciples[0].techniqueId, 2, 'existing individual prototype state is preserved in the save');
  assert.equal(JSON.parse(values.get(SAVE_KEY)).version, SAVE_VERSION, 'the migrated state is persisted under the v23 key');
  assert.equal(isValidGameSave(migrated), true);
});

test('v20 saves move their legacy exploration team to the currently selected target', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const oldSave = game();
  oldSave.version = 20;
  oldSave.exploration = {
    targetId: 'realm-1',
    leaderId: 2,
    deputyIds: [1, -1],
    progressByTarget: { 'realm-1': 17 },
    completionsByTarget: { 'realm-1': 2 },
  };
  values.set(VERSION_20_SAVE_KEY, JSON.stringify(oldSave));

  const migrated = loadSavedGame(storage);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.deepEqual(migrated.exploration.teamsByTarget, {
    'realm-1': { leaderId: 2, deputyIds: [1, -1] },
  });
  assert.equal(migrated.exploration.progressByTarget['realm-1'], 17);
  assert.equal(migrated.exploration.completionsByTarget['realm-1'], 2);
  assert.equal(isValidGameSave(migrated), true);
  assert.equal(JSON.parse(values.get(SAVE_KEY)).version, SAVE_VERSION);
});

test('v20 saves preserve a selected lock-tower roster as preview-only state', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const oldSave = game();
  oldSave.version = 20;
  oldSave.exploration = {
    targetId: 'lock-tower',
    leaderId: 3,
    deputyIds: [2],
    progressByTarget: { 'realm-0': 17 },
    completionsByTarget: { 'realm-0': 1 },
  };
  values.set(VERSION_20_SAVE_KEY, JSON.stringify(oldSave));

  const migrated = loadSavedGame(storage);

  assert.equal(migrated.exploration.targetId, 'lock-tower');
  assert.deepEqual(migrated.exploration.teamsByTarget['lock-tower'], {
    leaderId: 3, deputyIds: [2],
  });
  assert.equal(migrated.exploration.progressByTarget['realm-0'], 17);
  assert.equal(Object.hasOwn(migrated.exploration.progressByTarget, 'lock-tower'), false);
  assert.equal(getExplorationStatus(migrated).selectionOnly, true);
  assert.equal(isValidGameSave(migrated), true);
});

test('v16 saves migrate duplicate assistant role codes into distinct available slots', () => {
  const values = new Map();
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  const oldSave = game();
  oldSave.version = 16;
  delete oldSave.workforceCounts;
  oldSave.disciples[0].job = 'herbs';
  oldSave.disciples[0].nativeJob = 300;
  oldSave.disciples[1].nativeJob = 300;
  values.set(VERSION_16_SAVE_KEY, JSON.stringify(oldSave));

  const migrated = loadSavedGame(storage);

  assert.equal(migrated.version, SAVE_VERSION);
  assert.deepEqual(migrated.disciples.slice(0, 2).map(({ nativeJob }) => nativeJob), [300, 301]);
  assert.deepEqual(migrated.workforceCounts, { herbs: 2, mining: 1, alchemy: 0, forge: 0 });
  assert.equal(isValidGameSave(migrated), true);
  assert.equal(JSON.parse(values.get(SAVE_KEY)).version, SAVE_VERSION);
});

test('native person.adday event-567 guest and B14344 creator paths stay independently mapped', () => {
  const nativePath = nativeLegacyCreationEvidence.person_id_allocation.direct_callers.person_addday_guest_creation_path;
  assert.equal(nativePath.call_site, '0x00B20144');
  assert.equal(nativePath.trigger.minimum_age_inclusive, NATIVE_ADDAY_GUEST_MIN_AGE);
  assert.equal(nativePath.trigger.threshold_float32, NATIVE_ADDAY_GUEST_SPAWN_CHANCE);
  assert.equal(nativePath.common_delayed_guest_path.eventnum, NATIVE_ADDAY_GUEST_EVENT);
  assert.equal(nativePath.event_567_resolution.timer.update, 'person._eventtime at +0x15C is decremented by 1 and stored');
  assert.equal(nativePath.event_567_resolution.source_gate.lookup, 'dns.persons.ContainsKey(person.par0)');
  assert.equal(nativePath.event_567_resolution.anchors.set_leave_false_after_source_found.address, '0x00B10ED8');
  assert.equal(nativePath.event_567_resolution.anchors.eventnum_567_compare.address, '0x00B0E590');
  assert.equal(nativePath.event_567_resolution.guest_event_followup.root_guestevent_event_179.strict_random_gate,
    'UnityEngine.Random.value < 0.5');
  const guestEventSelector = nativePath.event_567_resolution.guest_event_followup.root_guestevent_event_179.selector;
  assert.deepEqual(guestEventSelector.fami_seven.filter(({ exclusive_upper }) => exclusive_upper !== undefined)
    .map(({ exclusive_upper, eventnum }) => [exclusive_upper, eventnum]), [
    [0.1, 61], [0.2, 62], [0.4, 56], [0.6, 57], [0.7, 55], [0.75, 63], [0.8, 65], [0.85, 67],
  ]);
  assert.deepEqual(guestEventSelector.other_families.filter(({ exclusive_upper }) => exclusive_upper !== undefined)
    .map(({ exclusive_upper, eventnum }) => [exclusive_upper, eventnum]), [
    [0.1, 54], [0.2, 55], [0.4, 56], [0.6, 57], [0.65, 58], [0.7, 34], [0.72, 59], [0.8, 60], [0.85, 66], [0.9, 65],
  ]);
  assert.equal(guestEventSelector.delay.max_exclusive, 7200);
  assert.equal(guestEventSelector.anchors.family_event_56_list.address, '0x00B85DBC');
  assert.equal(guestEventSelector.anchors.empty_event_after_selector.address, '0x00B8609C');
  assert.deepEqual(guestEventSelector.enemy_list_initialization.field,
    { name: 'person.enemy', type: 'List<Int32>', offset: '0x150' });
  assert.equal(guestEventSelector.enemy_list_initialization.root_creatperson_call.address, '0x00B55B30');
  assert.equal(guestEventSelector.enemy_list_initialization.constructor.anchors.store_enemy_list_field.address, '0x00B4CDFC');
  assert.equal(nativePath.event_567_resolution.guest_event_followup.event_179_dispatch.dispatch_table.handler, '0x00B0F100');
  assert.equal(nativePath.event_567_resolution.guest_event_followup.event_179_dispatch.dispatch_table.raw_halfword, '0x0761');
  const scheduledGuestDispatch = nativePath.event_567_resolution.guest_event_followup.scheduled_guest_event_dispatch;
  assert.equal(scheduledGuestDispatch.target_sha256, '4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a');
  assert.deepEqual(scheduledGuestDispatch.switch_bounds_inclusive, [34, 179]);
  assert.deepEqual(scheduledGuestDispatch.scheduled_event_ids, [0, 34, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 65, 66, 67, 179]);
  assert.deepEqual(Object.fromEntries(Object.entries(scheduledGuestDispatch.events)
    .filter(([eventId]) => eventId !== '0')
    .map(([eventId, entry]) => [eventId, [entry.raw_halfword, entry.handler]])), {
    34: ['0x017D', '0x00B0D970'],
    54: ['0x06DC', '0x00B0EEEC'],
    55: ['0x095B', '0x00B0F8E8'],
    56: ['0x0A15', '0x00B0FBD0'],
    57: ['0x0AD1', '0x00B0FEC0'],
    58: ['0x0BF4', '0x00B1034C'],
    59: ['0x0839', '0x00B0F460'],
    60: ['0x0B8D', '0x00B101B0'],
    61: ['0x06A7', '0x00B0EE18'],
    62: ['0x05B1', '0x00B0EA40'],
    63: ['0x0C83', '0x00B10588'],
    65: ['0x0D05', '0x00B10790'],
    66: ['0x062D', '0x00B0EC30'],
    67: ['0x0790', '0x00B0F1BC'],
    179: ['0x0761', '0x00B0F100'],
  });
  assert.match(scheduledGuestDispatch.events['0'].route, /rejects eventnum 0 at the earlier eventnum < 1 gate/);
  assert.equal(scheduledGuestDispatch.events['0'].handler_semantics,
    'not dispatched for the root.guestevent zero sentinel');
  assert.equal(scheduledGuestDispatch.events['34'].handler_semantics,
    'mapped candidate selection and queued relationship proposal for complete inputs; RNG/order parity and exact text rendering remain unresolved');
  assert.equal(scheduledGuestDispatch.events['34'].known_early_return_gates.anchors.clearfriends_after_gates.address,
    '0x00B0D9B4');
  assert.deepEqual(scheduledGuestDispatch.events['34'].known_early_return_gates.post_gate_helpers,
    ['person_clearfriends', 'person_clearrefriends']);
  const clearfriends = scheduledGuestDispatch.person_clearfriends;
  assert.equal(clearfriends.method, 'person.clearfriends()');
  assert.match(clearfriends.native_behavior, /candidate\._live != true/);
  assert.match(clearfriends.native_behavior, /RemoveAt path only/);
  assert.equal(clearfriends.anchors.partner0_load.address, '0x00B46CA8');
  assert.equal(clearfriends.anchors.nonlive_remove_branch.address, '0x00B46CBC');
  assert.equal(clearfriends.anchors.kin_or_enemy_defriends_call.address, '0x00B46D70');
  assert.equal(clearfriends.direct_removal.method, 'System.Void RemoveAt(System.Int32 index)');
  assert.equal(clearfriends.direct_removal.address, '0x00D04938');
  assert.equal(clearfriends.defriends_removal.method, 'System.Boolean Remove(T item)');
  assert.equal(clearfriends.defriends_removal.anchors.remove_reciprocal_refriend.address, '0x00B40644');
  const clearrefriends = scheduledGuestDispatch.person_clearrefriends;
  assert.equal(clearrefriends.method, 'person.clearrefriends()');
  assert.match(clearrefriends.native_behavior, /candidate\._live is true and candidate\.id differs/);
  assert.match(clearrefriends.native_behavior, /does not call defriends/);
  assert.equal(clearrefriends.anchors.candidate_live_load.address, '0x00B46EC4');
  assert.equal(clearrefriends.anchors.candidate_self_compare.address, '0x00B46ED8');
  assert.equal(clearrefriends.anchors.remove_at_call.address, '0x00B46EF0');
  const setfriends = scheduledGuestDispatch.person_setfriends;
  assert.equal(setfriends.method, 'person.setfriends(System.Int32 id0)');
  assert.match(setfriends.native_behavior, /rejects parent\/child relations/);
  assert.match(setfriends.native_behavior, /source\.friends/);
  assert.match(setfriends.native_behavior, /candidate\.refriends/);
  assert.equal(setfriends.anchors.source_father_reject.address, '0x00B40354');
  assert.equal(setfriends.anchors.candidate_mother_reject.address, '0x00B403C8');
  assert.equal(setfriends.anchors.source_friend_add.address, '0x00B40440');
  assert.equal(setfriends.anchors.candidate_refriend_add.address, '0x00B404A0');
  assert.match(setfriends.native_behavior, /adds source\.id to candidate\.refriends only when absent/);
  const setfriends0 = scheduledGuestDispatch.person_setfriends0;
  assert.equal(setfriends0.method, 'person.setfriends0(System.Int32 id0)');
  assert.match(setfriends0.native_behavior, /reads index 0 and calls person\.defriends/);
  assert.equal(setfriends0.anchors.get_first_friend.address, '0x00B40538');
  assert.equal(setfriends0.anchors.defriends_source_first_friend.address, '0x00B40544');
  assert.equal(setfriends0.anchors.setfriends_call.address, '0x00B40550');
  const eventNumZeroGate = scheduledGuestDispatch.eventnum_zero_gate;
  assert.equal(eventNumZeroGate.eventtime_field_offset, '0x15C');
  assert.equal(eventNumZeroGate.eventnum_field_offset, '0x160');
  assert.match(eventNumZeroGate.native_behavior, /eventnum 0 branches to the common adday return/);
  assert.equal(eventNumZeroGate.anchors.eventnum_zero_exit.address, '0x00B0D928');
  assert.equal(eventNumZeroGate.anchors.set_decremented_eventtime.address, '0x00B0D938');
  assert.equal(eventNumZeroGate.anchors.set_eventtime_field_store.address, '0x00B402C4');
  assert.equal(eventNumZeroGate.anchors.set_eventtime_field_store.instruction, 'STR W1, [X0 + 0x15C]');
  assert.equal(eventNumZeroGate.raw_arm64_words['0x00B0D928'], '0x54FFD2AB');
  assert.equal(eventNumZeroGate.raw_arm64_words['0x00B402C4'], '0xB9015C01');
  assert.ok(Object.values(scheduledGuestDispatch.events).filter((entry) => entry.handler)
    .every((entry) => typeof entry.handler_instruction === 'string' && entry.handler_instruction.length > 0));
  assert.equal(scheduledGuestDispatch.limitations,
    'This inventories native expiry dispatch destinations, event-34 early-return gates, relationship cleanup, candidate selection, and the queued prompt/callback path. Eventnum 0 is rejected by the earlier timer gate and does not dispatch; events 34 and 60 are modeled for complete inputs, while Unity RNG/dictionary-order parity and exact prompt/history rendering remain unresolved. IDs 63 and 179 are analyzed separately, and other unmapped scheduled guest-event outcomes remain unknown.');
  const rewardTail = nativePath.event_567_resolution.guest_event_followup.event_179_dispatch.reward_tail;
  assert.equal(rewardTail.level_adjustment.random_draws, 1);
  assert.match(rewardTail.level_adjustment.increment_gate, /same Random.value sample is reused/);
  assert.equal(rewardTail.createquip.anchors.equipment_id_level_times_10000.address, '0x00B76D48');
  assert.match(rewardTail.ownership_and_slot, /person\.equip\[category\] is -1/);
  assert.equal(rewardTail.anchors.repeat_guestevent_after_reward.address, '0x00B11D28');
  assert.match(nativePath.event_567_resolution.resolution_branches.source_dead, /feel and writes event 571/);
  assert.match(nativePath.event_567_resolution.resolution_branches.source_alive_and_left, /feel and writes event 572/);
  assert.match(nativePath.event_567_resolution.resolution_branches.source_alive_and_present, /both creator and guest personal histories/);
  assert.equal(nativePath.event_567_resolution.resolution_branches.history_helpers.person.signature,
    'person.addhistory(System.Int32[])');
  assert.equal(nativePath.event_567_resolution.anchors.source_present_sect_history.address, '0x00B12C90');
  const addayCreationSites = nativeLegacyCreationEvidence.person_id_allocation.direct_callers
    .person_addday_argument_flows.site_contexts.sites;
  const resolvedRecruitThreshold = addayCreationSites['0x00B14344'].resolved_literal_operands.random_value_threshold;
  assert.equal(resolvedRecruitThreshold.type, 'Float64');
  assert.equal(resolvedRecruitThreshold.value, 0.8);
  assert.equal(resolvedRecruitThreshold.strict_predicate, 'UnityEngine.Random.value < 0.8; equality skips creation');
  assert.equal(resolvedRecruitThreshold.load.decoded_page_va, '0x01A9A000');
  assert.equal(resolvedRecruitThreshold.literal_va, '0x01A9A540');
  assert.equal(resolvedRecruitThreshold.literal_bytes_hex, '9a9999999999e93f');
  assert.match(resolvedRecruitThreshold.cpp2il_operand_disagreement.resolution, /raw ADRP word decodes to page 0x01A9A000/);
  const recruitRoute = addayCreationSites['0x00B14344'].partially_reconstructed_trigger;
  assert.equal(recruitRoute.status, 'HASH_PINNED_PARTIAL_ROUTE');
  assert.equal(recruitRoute.call_site, '0x00B14344');
  assert.deepEqual(recruitRoute.entry_branch, {
    address: '0x00B13A3C',
    instruction: 'TBZ X0, 0x0, 0xB142A0',
    predicate: 'person.tags.Contains(19) returns false',
    target: '0x00B142A0',
  });
  assert.equal(recruitRoute.preceding_gate.tag_gate.contains_argument, 10);
  assert.equal(recruitRoute.preceding_gate.random_value_call_va, '0x00B13A00');
  const recruitmentThresholdSelection = recruitRoute.preceding_gate.threshold_selection;
  assert.match(recruitmentThresholdSelection.contains_tag_10, /Float64 1\/1800/);
  assert.match(recruitmentThresholdSelection.does_not_contain_tag_10, /Float64 1\/3600/);
  assert.deepEqual(recruitmentThresholdSelection.d10_definition_sites_before_use, ['0x00B0DDE0']);
  assert.equal(recruitmentThresholdSelection.literal_evidence.tag_10_threshold_d8.value, 1 / 1800);
  assert.equal(recruitmentThresholdSelection.literal_evidence.default_threshold_d10.value, 1 / 3600);
  const upstreamRecruitmentRoute = addayCreationSites['0x00B14344'].upstream_entry_and_fallback_route;
  assert.equal(upstreamRecruitmentRoute.status, 'HASH_PINNED_PARTIAL_UPSTREAM_ROUTE');
  assert.equal(upstreamRecruitmentRoute.b1103c_entry_gates.level_l_source,
    'caller._level_l at +0xD8');
  assert.equal(upstreamRecruitmentRoute.b1103c_entry_gates.random_gate.threshold_float32,
    Math.fround(1 / 3600));
  assert.equal(upstreamRecruitmentRoute.branch_targets['0x00B10DCC'].decoded_target_va, '0x00B1103C');
  assert.deepEqual(upstreamRecruitmentRoute.b13710_known_predecessors.map(({ address }) => address), [
    '0x00B11060', '0x00B11080', '0x00B110A0', '0x00B110AC', '0x00B110C4', '0x00B13528',
  ]);
  assert.match(upstreamRecruitmentRoute.b13710_known_predecessors[0].predicate, /caller\._level_l/);
  assert.equal(upstreamRecruitmentRoute.raw_arm64_words['0x00B1104C'], '0x1E42FD01');
  assert.equal(upstreamRecruitmentRoute.raw_arm64_words['0x00B11058'], '0x1E611841');
  assert.equal(upstreamRecruitmentRoute.b13710_to_b139dc_fallback.first_gate.threshold_float32,
    Math.fround(1 / 7200));
  assert.equal(upstreamRecruitmentRoute.b13710_to_b139dc_fallback.second_gate.threshold,
    'float32(10.0f / Dictionary.get_Count())');
  assert.equal(upstreamRecruitmentRoute.b13710_to_b139dc_fallback.live_apprentice_capacity.count_semantics,
    'iterates person.apprentices and increments only when root.checklive(apprenticeId) returns true');
  assert.equal(upstreamRecruitmentRoute.branch_targets['0x00B13728'].decoded_target_va, '0x00B139DC');
  assert.equal(upstreamRecruitmentRoute.branch_targets['0x00B13778'].decoded_target_va, '0x00B139DC');
  assert.equal(upstreamRecruitmentRoute.branch_targets['0x00B137C8'].decoded_target_va, '0x00B139DC');
  assert.match(recruitRoute.preceding_gate.strict_predicate, /Random.value < selected_threshold/);
  assert.deepEqual(recruitRoute.normalized_job_gate.accepted_values, [0, 2]);
  assert.equal(recruitRoute.normalized_job_gate.or_va, '0x00B142C0');
  assert.equal(recruitRoute.second_spawn_gate.predicate,
    'UnityEngine.Random.value < 0.8; equality skips');
  assert.equal(recruitRoute.creator_arguments_and_known_initialization.family,
    'truncate(Random.Range(4.0f, 6.99f)); values 4 through 6');
  assert.equal(recruitRoute.creator_arguments_and_known_initialization.type,
    'Random.value < 0.5 ? 4 : 3');
  assert.equal(recruitRoute.creator_arguments_and_known_initialization.level_argument,
    'caller._linggen at +0x80');
  assert.equal(recruitRoute.hash_pinned_control_flow_instructions['0x00B13A3C'],
    'TBZ X0, 0x0, 0xB142A0');
  const neighboringRefriendRoute = addayCreationSites['0x00B14344'].neighboring_refriend_branch_not_creator;
  assert.equal(neighboringRefriendRoute.status, 'SEPARATE_HASH_PINNED_BRANCH');
  assert.equal(neighboringRefriendRoute.first_gate.threshold_float32, Math.fround(1 / 360000));
  assert.deepEqual(neighboringRefriendRoute.candidate_selection.source_field,
    { name: 'person.refriends', type: 'List<Int32>', offset: '0x148' });
  assert.deepEqual(neighboringRefriendRoute.candidate_selection.reciprocal_friend_list,
    { name: 'candidate.friends', type: 'List<Int32>', offset: '0x140' });
  assert.equal(neighboringRefriendRoute.candidate_selection.reciprocal_contains_va, '0x00B14210');
  assert.equal(neighboringRefriendRoute.candidate_state_gates.terminal_branch.target, '0x00B16244');
  assert.match(neighboringRefriendRoute.candidate_state_gates.creator_entry, /does not branch to 0x00B142A0/);
  assert.equal(recruitRoute.creator_arguments_and_known_initialization.age,
    'truncate(person.agemax() * 0.6 * Random.Range(0.8f, 1.2f))');
  assert.equal(recruitRoute.prototype_integration.status, 'PARTIAL_GAMEPLAY_INTEGRATION');
  assert.match(recruitRoute.prototype_integration.advanceSeason_entry, /createNativeAddayFallbackGuest/);
  assert.match(recruitRoute.prototype_integration.modeled[4], /event-54 personal\/sect payloads/);
  assert.match(recruitRoute.prototype_integration.remaining[0], /complete earlier adday state machine/);
  const recruitmentTail = addayCreationSites['0x00B14344'].post_creation_continuation;
  assert.equal(recruitmentTail.status, 'HASH_PINNED_PARTIAL_OUTCOME');
  assert.equal(recruitmentTail.optional_equipment.attempts.length, 5);
  assert.deepEqual(recruitmentTail.optional_equipment.attempts.map(({ category }) => category), [0, 1, 2, 3, 4]);
  for (const attempt of recruitmentTail.optional_equipment.attempts) {
    assert.equal(attempt.predicate, 'UnityEngine.Random.value < 0.5; equality skips this category');
    assert.equal(attempt.creator_arguments.level, 'new person._level_l at +0xD8');
    assert.equal(attempt.creator_arguments.maker, -1);
    assert.equal(attempt.creator_arguments.type0, attempt.category);
    assert.equal(attempt.set_owner_argument, -2);
    assert.equal(attempt.person_setequip_arguments.type, attempt.category);
    assert.equal(attempt.person_setequip_arguments.id0, 'created equip.id at +0x10');
    assert.match(recruitmentTail.raw_arm64_words[attempt.createquip_call_va], /^0x94/);
    assert.match(recruitmentTail.raw_arm64_words[attempt.set_owner_call_va], /^0x94/);
    assert.match(recruitmentTail.raw_arm64_words[attempt.person_setequip_call_va], /^0x94/);
  }
  assert.equal(recruitmentTail.enemy_relation.method, 'person.setenemy(System.Int32 id0)');
  assert.equal(recruitmentTail.enemy_relation.call_va, '0x00B146A8');
  assert.equal(recruitmentTail.personal_history.method, 'person.addhistory(System.Int32[] list)');
  assert.deepEqual(recruitmentTail.personal_history.writes.map(({ event_id, new_person_fami, new_person_id }) => ({
    event_id: event_id ?? null,
    new_person_fami: new_person_fami ?? false,
    new_person_id: new_person_id ?? false,
  })), [
    { event_id: 54, new_person_fami: false, new_person_id: false },
    { event_id: null, new_person_fami: true, new_person_id: false },
    { event_id: null, new_person_fami: false, new_person_id: true },
  ]);
  assert.deepEqual(recruitmentTail.sect_history.writes.map(({ event_id, source_person_id, new_person_fami, new_person_id }) => ({
    event_id: event_id ?? null,
    source_person_id: source_person_id ?? false,
    new_person_fami: new_person_fami ?? false,
    new_person_id: new_person_id ?? false,
  })), [
    { event_id: 54, source_person_id: false, new_person_fami: false, new_person_id: false },
    { event_id: null, source_person_id: true, new_person_fami: false, new_person_id: false },
    { event_id: null, source_person_id: false, new_person_fami: true, new_person_id: false },
    { event_id: null, source_person_id: false, new_person_fami: false, new_person_id: true },
  ]);
  assert.equal(recruitmentTail.guest_event_followup.method, 'root.guestevent(person p0)');
  assert.equal(recruitmentTail.shared_person_addday_continuation_va, '0x00B0D37C');

  const state = game();
  const source = state.disciples[0];
  source.age = NATIVE_ADDAY_GUEST_MIN_AGE - 1;
  assert.equal(createNativeAddayGuest(state, source, () => {
    throw new Error('the native age gate must precede Random.value');
  }), null);

  source.age = NATIVE_ADDAY_GUEST_MIN_AGE;
  source.nativeAgeKnown = false;
  let unknownAgeDraws = 0;
  assert.equal(createNativeAddayGuest(state, source, () => {
    unknownAgeDraws += 1;
    return 0;
  }), null, 'an explicitly unknown age does not enter the guest creation gate');
  assert.equal(unknownAgeDraws, 0);
  delete source.nativeAgeKnown;

  let gateDraws = 0;
  assert.equal(createNativeAddayGuest(state, source, () => {
    gateDraws += 1;
    return NATIVE_ADDAY_GUEST_SPAWN_CHANCE;
  }), null, 'the spawn comparison is strict');
  assert.equal(gateDraws, 1);

  const generated = createNativeAddayGuest(state, source, () => 0);
  assert.ok(generated);
  const person = generated.person;
  assert.equal(generated.callSite, '0x00B20144');
  assert.equal(person.id, 5, 'native ID allocation starts at Dictionary.Count and skips occupied keys');
  assert.equal(person.sexCode, 4, 'Random.value < 0.5 selects creator type 4');
  assert.equal(person.nativeNameParts.namel, NATIVE_PERSON_NAME_LISTS.allnamel[0]);
  assert.equal(person.nativeNameParts.namef, NATIVE_PERSON_NAME_LISTS.allnamef1[0]);
  assert.equal(person.nativeAppearance.length, 22);
  assert.deepEqual(person.tags, [0, 1, 2]);
  assert.equal(person.linggenId, 0);
  assert.deepEqual(person.nativeLinggenFlags, [false, false, false, false, false, false, false, true]);
  assert.equal(person.nativeType1, 8);
  assert.equal(person.nativeOnChange, true);
  assert.equal(person.nativeOnStar, false);
  assert.equal(person.nativePetId, -1);
  assert.equal(person.nativeBorn, true);
  assert.equal(person.nativeLvupTime, 0);
  assert.equal(person.nativeFacePayloadValue, 8);
  assert.deepEqual(person.nativeFlags, [30]);
  assert.equal(person.nativeEnemyListKnown, true);
  assert.equal(person.guest, true);
  assert.equal(person.leave, true);
  assert.equal(person.fami, 17);
  assert.equal(person.par0, source.id);
  assert.equal(person.nativeLevelL, 0, 'the pinned adday creator sets level_l to zero');
  assert.equal(person.nativeLevelS, 0, 'the adday creator constructor starts level_s at zero');
  assert.equal(person.nativeCombatStatsInitialized, false,
    'the creator skips the attack-cap setter until its first cday');
  assert.equal(person.attack, 0);
  assert.equal(person.maxAttack, 0);
  assert.equal(person.age, 12, 'eventtime 360 adds ten years over the creator base age');
  assert.equal(person.eventNum, NATIVE_ADDAY_GUEST_EVENT);
  assert.equal(person.eventTime, 360);
  assert.equal(person.nativeCreationCoverage, 'partial-adday-guest-route');
  assert.equal(isValidGameSave({ ...state, disciples: [...state.disciples, person] }), true);
  assert.equal(isValidGameSave({ ...state, disciples: [...state.disciples, { ...person, nativeEnemyListKnown: 1 }] }), false,
    'enemy-list provenance accepts only an explicit boolean');

  const invalidAppearance = JSON.parse(JSON.stringify({ ...state, disciples: [...state.disciples, person] }));
  invalidAppearance.disciples.at(-1).nativeAppearance.pop();
  assert.equal(isValidGameSave(invalidAppearance), false, 'the optional native appearance vector keeps its 22-slot shape');

  const integrated = game();
  integrated.disciples.forEach((disciple) => { disciple.age = 17; });
  integrated.disciples[0].age = 18;
  // Keep earlier per-person callbacks on their known leave path so the
  // deterministic zero sample reaches the B20144 creator integration below.
  integrated.disciples[0].leave = true;
  const seasonResult = advanceSeason(integrated, () => 0);
  assert.equal(seasonResult.nativeGuestCreations.length, 1);
  assert.deepEqual(seasonResult.nativeGuestCreations[0], {
    personId: 5,
    sourcePersonId: 1,
    eventNum: NATIVE_ADDAY_GUEST_EVENT,
    eventTime: 360,
    callSite: '0x00B20144',
  });
  assert.equal(integrated.disciples.at(-1).eventNum, NATIVE_ADDAY_GUEST_EVENT);
  assert.equal(isValidGameSave(integrated), true);
});

test('native adday guest creator fails closed on invalid RNG and stops its later xun callbacks', () => {
  const state = game();
  const source = state.disciples[0];
  source.age = NATIVE_ADDAY_GUEST_MIN_AGE;
  const initialPersonCount = state.disciples.length;

  const invalidSpawn = createNativeAddayGuest(state, source, () => null);
  assert.equal(invalidSpawn.status, 'unknown-rng');
  assert.equal(invalidSpawn.reason, 'adday-guest-spawn-random-value-out-of-range');
  assert.equal(invalidSpawn.randomDraws, 1);

  const sexSamples = [0, null];
  const invalidSex = createNativeAddayGuest(state, source, () => sexSamples.shift());
  assert.equal(invalidSex.status, 'unknown-rng');
  assert.equal(invalidSex.reason, 'adday-guest-sex-random-value-out-of-range');
  assert.equal(invalidSex.randomDraws, 2);

  const invalidAppearanceRangeRng = () => 0;
  invalidAppearanceRangeRng.rangeInt = (_minInclusive, maxExclusive) => maxExclusive;
  const invalidAppearanceRange = createNativeAddayGuest(state, source, invalidAppearanceRangeRng);
  assert.equal(invalidAppearanceRange.status, 'unknown-rng');
  assert.equal(invalidAppearanceRange.reason, 'adday-guest-appearance-range-int-result-invalid');
  assert.equal(invalidAppearanceRange.randomDraws, 3);

  const invalidType1RangeRng = () => 0;
  invalidType1RangeRng.rangeInt = (minInclusive) => minInclusive;
  invalidType1RangeRng.rangeFloat = () => null;
  const invalidType1Range = createNativeAddayGuest(state, source, invalidType1RangeRng);
  assert.equal(invalidType1Range.status, 'unknown-rng');
  assert.equal(invalidType1Range.reason, 'adday-guest-type1-random-range-value-out-of-range');

  const invalidEventTimeRangeRng = () => 0;
  invalidEventTimeRangeRng.rangeInt = (minInclusive, maxExclusive) => (
    minInclusive === 360 && maxExclusive === 3600 ? maxExclusive : minInclusive
  );
  invalidEventTimeRangeRng.rangeFloat = (_minInclusive, maxInclusive) => maxInclusive;
  const invalidEventTimeRange = createNativeAddayGuest(state, source, invalidEventTimeRangeRng);
  assert.equal(invalidEventTimeRange.status, 'unknown-rng');
  assert.equal(invalidEventTimeRange.reason, 'adday-guest-event-time-range-int-result-invalid');
  assert.equal(state.disciples.length, initialPersonCount, 'unknown creator draws never append a person');

  const integrated = game();
  integrated.disciples.forEach((disciple) => { disciple.age = 17; });
  integrated.disciples[0].age = NATIVE_ADDAY_GUEST_MIN_AGE;
  // The leave callback has a known early return and keeps the scripted
  // invalid sample inside the B20144 creator instead of event 30/31.
  integrated.disciples[0].leave = true;
  let rawDraws = 0;
  const seasonRng = () => {
    rawDraws += 1;
    return rawDraws === 8 ? null : 0;
  };
  seasonRng.rangeInt = (minInclusive) => minInclusive;
  const seasonResult = advanceSeason(integrated, seasonRng);

  const unknownGuest = seasonResult.nativeAddayGuestUnknowns.find(({ sourcePersonId }) => sourcePersonId === 1);
  assert.equal(unknownGuest?.status, 'unknown-rng');
  assert.equal(unknownGuest?.reason, 'adday-guest-type1-random-value-out-of-range');
  assert.equal(integrated.disciples.length, 4, 'the failed adday creator does not enter the roster');
  assert.equal(seasonResult.nativeAddaySpouseRelationshipEvents.some(({ sourceId }) => sourceId === 1), false,
    'later relationship draws are not invented after the invalid creator sample');
  assert.equal(seasonResult.nativeAddaySpouseRelationshipUnknowns.some(({ personId }) => personId === 1), false);
});

test('new adday people refresh the confirmed global native book collection', () => {
  const state = game();
  const source = state.disciples[0];
  source.age = NATIVE_ADDAY_GUEST_MIN_AGE;
  const cond = {
    c0: [1, 1],
    c1: Array(8).fill(1),
    c2: Array(8).fill(1),
    c3: Array(9).fill(1),
    c4: Array(6).fill(1),
  };
  const effect = Array(NATIVE_PERSON_EFFECT_LENGTH).fill(0);
  effect[0] = 3.5;
  effect[8] = -2.25;
  state.techniques = [{
    id: state.nextTechniqueId,
    name: '測試原生功法',
    cultivation: 0,
    effects: [0, 0, 0],
    nativeBookRecord: { authorId: 0, cond, effect },
  }];

  const generated = createNativeAddayGuest(state, source, () => 0);
  assert.ok(generated);
  assert.deepEqual(generated.person.effects[0], effect,
    'root.creatperson calls addbookeff after creating the new person');
});

test('event 567 counts down, resolves creator state, applies feel and writes native histories', () => {
  const state = game();
  const source = state.disciples[0];
  source.fly = false;
  const guest = createNativeAddayGuest(state, source, () => 0).person;
  assert.equal(guest.nativeFaceSaveQueued, true);
  state.disciples.forEach((disciple) => { disciple.age = 17; });
  guest.eventTime = 2;
  state.disciples.push(guest);

  let result = advanceSeason(state, () => 0.99);
  assert.equal(guest.eventTime, 1);
  assert.deepEqual(result.nativeGuestEvent567Resolutions, []);
  const agecountBeforeResolution = guest.agecount;
  const experienceBeforeResolution = guest.exp;

  result = advanceSeason(state, () => 0.99);
  assert.equal(guest.eventTime, 7131, 'root.guestevent replaces the expired event timer with the selector delay');
  assert.equal(guest.agecount, agecountBeforeResolution, 'native event resolution returns before age advances on that xun');
  assert.equal(guest.exp, experienceBeforeResolution, 'native event resolution returns before cultivation advances on that xun');
  assert.equal(guest.leave, false);
  assert.equal(guest.eventNum, 0, 'the fallback selector writes its selected event number, including zero');
  assert.deepEqual(result.nativeGuestEvent567Resolutions, [{
    personId: guest.id,
    sourcePersonId: source.id,
    eventNum: NATIVE_ADDAY_GUEST_EVENT,
    eventTime: 0,
    outcome: 'source-present',
    resolutionEventId: NATIVE_ADDAY_GUEST_RESOLUTION_EVENTS.sourcePresent,
    feelDelta: 0,
    historyRecorded: true,
    guestEventFollowup: {
      status: 'scheduled-no-event',
      scheduled: false,
      gateRoll: Math.fround(0.99),
      fallbackRoll: Math.fround(0.99),
      selectorRoll: Math.fround(0.99),
      eventTime: 7131,
      eventNum: 0,
      remainingGuestEventUnknown: false,
    },
    remainingEffectsUnknown: true,
  }]);
  assert.deepEqual(guest.nativeHistoryEvents.at(-1), {
    eventId: NATIVE_ADDAY_GUEST_RESOLUTION_EVENTS.sourcePresent,
    type1: guest.nativeType1,
    targetPersonId: guest.id,
    sourcePersonId: source.id,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 1 年 1 月中旬',
  });
  assert.deepEqual(source.nativeHistoryEvents.at(-1), guest.nativeHistoryEvents.at(-1),
    'the native success branch writes the same event to both creator and guest personal histories');
  assert.deepEqual(state.nativeHistoryEvents.at(-1), {
    eventId: NATIVE_ADDAY_GUEST_RESOLUTION_EVENTS.sourcePresent,
    relatedPersonId: guest.id,
    type1: guest.nativeType1,
    targetPersonId: guest.id,
    sourcePersonId: source.id,
    payload: [NATIVE_ADDAY_GUEST_RESOLUTION_EVENTS.sourcePresent, guest.nativeType1, guest.id, source.id],
    season: '第 1 年 1 月中旬',
  });
  assert.equal(isValidGameSave(state), true);

  const missingSourceState = game();
  const missingSource = missingSourceState.disciples[0];
  const missingGuest = createNativeAddayGuest(missingSourceState, missingSource, () => 0).person;
  missingSourceState.disciples.forEach((disciple) => { disciple.age = 17; });
  missingGuest.par0 = 999;
  missingGuest.eventTime = 1;
  missingSourceState.disciples.push(missingGuest);
  result = advanceSeason(missingSourceState, () => 0.99);
  assert.equal(missingGuest.eventTime, 7131, 'the missing-source continuation still runs root.guestevent and assigns its standard delay');
  assert.equal(missingGuest.eventNum, 0);
  assert.equal(missingGuest.leave, true, 'the native false-leave setter is guarded by dictionary ContainsKey(par0)');
  assert.equal(result.nativeGuestEvent567Resolutions[0].outcome, 'source-not-found');
  assert.equal(result.nativeGuestEvent567Resolutions[0].resolutionEventId, null);
  assert.deepEqual(missingSourceState.nativeHistoryEvents.filter(({ eventId }) => Object.values(NATIVE_ADDAY_GUEST_RESOLUTION_EVENTS).includes(eventId)), []);
  assert.equal(isValidGameSave(missingSourceState), true);
});

test('event 567 schedules event 179 only through the recovered guestevent gates', () => {
  const state = game();
  const source = state.disciples[0];
  source.fly = false;
  const guest = createNativeAddayGuest(state, source, () => 0).person;
  state.disciples.forEach((disciple) => { disciple.age = 17; });
  guest.age = 17;
  guest.eventTime = 1;
  state.disciples.push(guest);
  // Three preceding live non-guest records consume six draws before this guest.
  const rolls = [...Array(6).fill(0.99), 0.25, 0.5];

  const result = advanceSeason(state, () => rolls.shift() ?? 0.99);

  assert.equal(guest.eventNum, NATIVE_ADDAY_GUEST_FOLLOWUP_EVENT);
  assert.equal(guest.eventTime, 1980, 'event 179 uses the native integer delay [360, 3600)');
  assert.deepEqual(result.nativeGuestEvent567Resolutions[0].guestEventFollowup, {
    status: 'scheduled-event-179',
    scheduled: true,
    gateRoll: Math.fround(0.25),
    eventTime: 1980,
    eventNum: NATIVE_ADDAY_GUEST_FOLLOWUP_EVENT,
    remainingGuestEventUnknown: false,
  });
  assert.equal(result.nativeGuestEvent567Resolutions[0].eventTime, 0,
    'the expiry record retains the timer value before root.guestevent replaces it');
});

test('root.guestevent applies the verified non-family selector, enemy-list checks, and delay draws', () => {
  const resolve = (selectorRoll, { enemies = [], enemiesKnown = true, fami = 17 } = {}) => {
    const state = game();
    const source = state.disciples[0];
    source.fly = false;
    source.leave = true;
    const guest = createNativeAddayGuest(state, source, () => 0).person;
    state.disciples.forEach((disciple) => { disciple.age = 17; });
    Object.assign(guest, {
      age: 17,
      eventTime: 1,
      fami,
      nativeEnemyListKnown: enemiesKnown,
      enemies,
    });
    state.disciples.push(guest);
    // The two live non-guest callbacks consume four draws before root.guestevent.
    const draws = [...Array(4).fill(0.99), selectorRoll, 0.5];
    const observed = [];
    const result = advanceSeason(state, () => {
      if (draws.length > 0) {
        const value = draws.shift();
        observed.push(value);
        return value;
      }
      return 0.99;
    });
    return { state, guest, followup: result.nativeGuestEvent567Resolutions[0].guestEventFollowup, observed };
  };

  for (const [roll, expectedEvent] of [
    [0.05, 54], [0.1, 55], [0.2, 56], [0.4, 57], [0.6, 58],
    [0.65, 58], [0.7, 34], [0.72, 60], [0.8, 66], [0.85, 65], [0.9, 65], [0.91, 0],
  ]) {
    const { guest, followup, observed } = resolve(roll, { enemies: [1] });
    assert.equal(guest.eventNum, expectedEvent, `selector ${roll} resolves to native event ${expectedEvent}`);
    assert.equal(guest.eventTime, 3780, 'all non-null-list selector outcomes use Random.Range(360, 7200)');
    assert.equal(followup.eventNum, expectedEvent);
    assert.equal(followup.remainingGuestEventUnknown, expectedEvent !== 0);
    assert.deepEqual(observed.slice(-2), [roll, 0.5], 'the selector draw precedes the standard delay draw');
  }

  const noEnemies = resolve(0.3, { enemies: [] });
  assert.equal(noEnemies.guest.eventNum, 0, 'event 56 falls through to event 0 when the native list is empty');
  assert.equal(noEnemies.guest.eventTime, 3780, 'an empty list still reaches the shared timer assignment');

  const unknownEnemies = resolve(0.3, { enemiesKnown: false, enemies: [] });
  assert.equal(unknownEnemies.followup.status, 'unknown-enemy-list');
  assert.equal(unknownEnemies.followup.candidateEventNum, 56);
  assert.equal(unknownEnemies.followup.nextRandomDrawUnknown, true);
  assert.equal(unknownEnemies.guest.eventNum, NATIVE_ADDAY_GUEST_EVENT,
    'the prototype keeps the previous event fields when the native list count cannot be established');
  assert.equal(unknownEnemies.followup.selectorRoll, Math.fround(0.3));
});

test('root.guestevent keeps the separate fami-7 thresholds, including event 63', () => {
  const resolve = (selectorRoll) => {
    const state = game();
    const source = state.disciples[0];
    source.leave = true;
    const guest = createNativeAddayGuest(state, source, () => 0).person;
    state.disciples.forEach((disciple) => { disciple.age = 17; });
    Object.assign(guest, { age: 17, eventTime: 1, fami: 7, enemies: [source.id] });
    state.disciples.push(guest);
    const draws = [...Array(4).fill(0.99), selectorRoll, 0.5];
    const result = advanceSeason(state, () => draws.shift() ?? 0.99);
    return { guest, followup: result.nativeGuestEvent567Resolutions[0].guestEventFollowup };
  };

  for (const [roll, expectedEvent] of [
    [0.05, 61], [0.1, 62], [0.2, 56], [0.4, 57], [0.6, 55],
    [0.69, 55], [0.7, 55], [0.74, 63], [0.75, 65], [0.8, 67], [0.85, 0],
  ]) {
    const { guest, followup } = resolve(roll);
    assert.equal(guest.eventNum, expectedEvent, `fami-7 selector ${roll} resolves to native event ${expectedEvent}`);
    assert.equal(guest.eventTime, 3780);
    assert.equal(followup.eventNum, expectedEvent);
    assert.equal(followup.remainingGuestEventUnknown, ![0, 63].includes(expectedEvent));
  }
});

test('guest event 60 captures the prior root year cache at rollover before redate refresh', () => {
  const state = game();
  state.seasonCount = NATIVE_XUNS_PER_YEAR;
  state.year = 2;
  state.month = 1;
  state.xun = 1;
  state.season = 0;
  state.nativeYearCache = 1;
  const source = state.disciples[0];
  const guest = createNativeAddayGuest(state, source, () => 0).person;
  state.disciples.forEach((person) => { person.age = 17; });
  Object.assign(guest, {
    age: 17,
    enemy0: -1,
    eventNum: 60,
    eventTime: 1,
    fami: 17,
    nativeJob: 0,
    job: 'cultivate',
    tags: [1],
  });
  state.disciples.push(guest);
  const draws = [...Array(15).fill(0.99), 0.74, 0.5];

  advanceSeason(state, () => draws.shift() ?? 0.99);

  const history = state.nativeHistoryEvents.find(({ eventId }) => eventId === 60);
  assert.equal(history?.nativeYear, 1,
    'root.addhistorya formats synchronously before this xun refreshes root.ints[year] to year 2');
  assert.equal(history?.nativeYearKnown, true);
  assert.equal(state.nativeYearCache, 2, 'the post-ctoday refresh advances the cache to year 2');
  assert.equal(isValidGameSave(state), true);
});

test('guest event 60 expires through its enemy gate, native history, job vacancy, and family-7 reschedule', () => {
  const state = game();
  const source = state.disciples[0];
  const guest = createNativeAddayGuest(state, source, () => 0).person;
  state.disciples.forEach((person) => { person.age = 17; });
  Object.assign(guest, {
    age: 17,
    enemy0: -1,
    eventNum: 60,
    eventTime: 1,
    fami: 17,
    nativeJob: 2,
    job: 'work',
    tags: [1],
  });
  state.disciples.push(guest);
  state.nativeSaveMaps = { ints: { work2boss: guest.id, year: 1, time: 0 }, floats: {} };
  // The three live non-guest callbacks consume six draws before event 60's
  // family-seven selector and standard [360, 7200) delay.
  const draws = [...Array(6).fill(0.99), 0.74, 0.5];

  const result = advanceSeason(state, () => draws.shift() ?? 0.99);

  assert.deepEqual(result.nativeGuestEvent60Resolutions, [{
    personId: guest.id,
    eventNum: 60,
    eventTime: 0,
    status: 'applied',
    enemyGate: 'passed',
    tagAdded: 15,
    previousFami: 17,
    fami: 7,
    jobCleanup: { status: 'cleared-native-job', nativeJob: 2, eventId: 74 },
    sectHistoryRecorded: true,
    guestEventFollowup: {
      status: 'scheduled-event-63',
      scheduled: true,
      selectorRoll: Math.fround(0.74),
      eventTime: 3780,
      eventNum: 63,
      remainingGuestEventUnknown: false,
    },
  }]);
  assert.deepEqual(guest.tags, [1, 15]);
  assert.equal(guest.fami, 7);
  assert.equal(guest.nativeJob, 0);
  assert.equal(state.nativeSaveMaps.ints.work2boss, -1,
    'event 60 clears the corresponding native work-roster mapping');
  assert.equal(guest.job, 'cultivate');
  assert.equal(guest.eventNum, 63);
  assert.equal(guest.eventTime, 3780, 'the newly scheduled timer starts next xun and is not decremented immediately');
  assert.deepEqual(state.nativeHistoryEvents.find(({ eventId }) => eventId === 60), {
    eventId: 60,
    relatedPersonId: guest.id,
    fami: 17,
    payload: [60, 17, guest.id],
    season: '第 1 年 1 月上旬',
    nativeYear: 1,
    nativeYearKnown: true,
  });
  assert.deepEqual(state.nativeHistoryEvents.find(({ eventId }) => eventId === 74)?.payload, [74, 2]);
  assert.deepEqual(result.nativeGuestUnresolvedEventExpirations, []);
  assert.equal(isValidGameSave(state), true);
});

test('guest event 60 keeps jobs below code 2 and leaves its native reschedule visible when enemy data is unknown', () => {
  const state = game();
  const source = state.disciples[0];
  const guest = createNativeAddayGuest(state, source, () => 0).person;
  state.disciples.forEach((person) => { person.age = 17; });
  Object.assign(guest, {
    age: 17,
    enemy0: -1,
    eventNum: 60,
    eventTime: 1,
    fami: 4,
    nativeJob: 1,
    nativeEnemyListKnown: false,
    enemies: [],
    tags: [1],
  });
  state.disciples.push(guest);
  const draws = [...Array(6).fill(0.99), 0.3];

  const result = advanceSeason(state, () => draws.shift() ?? 0.99);

  const [resolution] = result.nativeGuestEvent60Resolutions;
  assert.equal(resolution.status, 'effects-applied-schedule-unknown');
  assert.equal(resolution.jobCleanup, null, 'native _job codes below 2 are not cleared');
  assert.equal(resolution.guestEventFollowup.status, 'unknown-enemy-list');
  assert.equal(resolution.guestEventFollowup.candidateEventNum, 56);
  assert.deepEqual(guest.tags, [1, 15]);
  assert.equal(guest.fami, 7);
  assert.equal(guest.nativeJob, 1);
  assert.equal(guest.eventNum, 60);
  assert.equal(guest.eventTime, 0);
  assert.deepEqual(result.nativeGuestUnresolvedEventExpirations, [],
    'the direct event-60 effects are resolved even though the next event cannot be selected');
  assert.equal(isValidGameSave(state), true);
});

test('guest event 60 preserves the native early return when enemy0 is not -1', () => {
  const state = game();
  const source = state.disciples[0];
  const guest = createNativeAddayGuest(state, source, () => 0).person;
  state.disciples.forEach((person) => { person.age = 17; });
  Object.assign(guest, { age: 17, enemy0: 8, eventNum: 60, eventTime: 1, fami: 17, nativeJob: 2, tags: [1] });
  state.disciples.push(guest);

  const result = advanceSeason(state, () => 0.99);

  assert.deepEqual(result.nativeGuestKnownNoopEventExpirations, [{
    personId: guest.id,
    eventNum: 60,
    eventTime: 0,
    status: 'native-noop-known-gate',
    reason: 'event60-enemy0-not-minus-one',
  }]);
  assert.deepEqual(guest.tags, [1]);
  assert.equal(guest.fami, 17);
  assert.equal(guest.nativeJob, 2);
  assert.equal(guest.eventNum, 60);
  assert.equal(guest.eventTime, 0);
  assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 60 || eventId === 74), false);
  assert.deepEqual(result.nativeGuestEvent60Resolutions, []);
});

test('guest event 60 leaves its expiry unresolved when required native person state is missing', () => {
  const state = game();
  const source = state.disciples[0];
  const guest = createNativeAddayGuest(state, source, () => 0).person;
  state.disciples.forEach((person) => { person.age = 17; });
  Object.assign(guest, { age: 17, enemy0: -1, eventNum: 60, eventTime: 1, fami: null, nativeJob: 2, tags: [1] });
  state.disciples.push(guest);

  const result = advanceSeason(state, () => 0.99);

  assert.deepEqual(result.nativeGuestUnresolvedEventExpirations, [{
    personId: guest.id,
    eventNum: 60,
    eventTime: 0,
    status: 'expiry-effect-unresolved',
    reason: 'event60-history-fields-unknown',
    tagAdded: 15,
    previousFami: null,
    personIdKnown: true,
  }]);
  assert.deepEqual(guest.tags, [1, 15], 'person.addtag precedes the family-dependent history writer');
  assert.equal(guest.fami, null);
  assert.equal(guest.nativeJob, 2);
  assert.equal(guest.eventNum, 60);
  assert.equal(guest.eventTime, 0);
  assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 60 || eventId === 74), false);
});

test('guest event 60 preserves tag, history and family writes before unknown native job stops cleanup', () => {
  const state = game();
  const source = state.disciples[0];
  const guest = createNativeAddayGuest(state, source, () => 0).person;
  state.disciples.forEach((person) => { person.age = 17; });
  Object.assign(guest, {
    age: 17,
    enemy0: -1,
    eventNum: 60,
    eventTime: 1,
    fami: 4,
    nativeJob: null,
    tags: [1],
  });
  state.disciples.push(guest);

  const result = advanceSeason(state, () => 0.99);

  const expiry = result.nativeGuestUnresolvedEventExpirations.find(({ personId }) => personId === guest.id);
  assert.deepEqual(expiry, {
    personId: guest.id,
    eventNum: 60,
    eventTime: 0,
    status: 'expiry-effect-unresolved',
    reason: 'event60-job-unknown',
    tagAdded: 15,
    previousFami: 4,
    fami: 7,
    sectHistoryRecorded: true,
  });
  assert.deepEqual(guest.tags, [1, 15]);
  assert.equal(guest.fami, 7);
  assert.equal(guest.nativeJob, null);
  assert.deepEqual(state.nativeHistoryEvents.find(({ eventId }) => eventId === 60)?.payload, [60, 4, guest.id]);
  assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 74), false);
});

test('guest event 61 rejects a coercible non-number before applying candidate or reward effects', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  actor.eventNum = 61;
  actor.eventTime = 1;
  actor.enemies = [target.id];

  const result = advanceSeason(state, () => null);

  assert.ok(result.nativeGuestUnresolvedEventExpirations.some((expiry) => (
    expiry.eventNum === 61
      && expiry.status === 'expiry-effect-unresolved'
      && expiry.reason === 'event61-invalid-primary-random-value'
      && expiry.invalidRandomValue === null
  )));
  assert.deepEqual(result.nativeGuestEvent61Resolutions, []);
  assert.equal(actor.alive, true, 'the invalid first sample does not reach event 61 death or reward writes');
  assert.equal(target.alive, true);
  assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 61), false);
  assert.equal(isValidGameSave(state), true);
});

test('guest event 61 preserves its enemy-pass draw before unknown persons0 input', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  actor.eventNum = 61;
  actor.eventTime = 0;
  actor.enemies = [target.id];
  let draws = 0;

  const result = gameApi.advanceNativeGuestEvent61Expiry(
    state, actor, null, () => { draws += 1; return 0.95; },
  );

  assert.equal(result.status, 'expiry-effect-unresolved');
  assert.equal(result.reason, 'event61-persons0-unknown');
  assert.equal(result.randomDraws.length, 1);
  assert.deepEqual(result.randomDraws[0], {
    phase: 'enemy-list-gate', enemyId: target.id, roll: Math.fround(0.95),
  });
  assert.equal(draws, 1, 'the first native enemy pass samples before the persons0 candidate read');
  assert.equal(actor.alive, true);
  assert.equal(target.alive, true);
  assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 61), false);
});

test('guest event 62 preserves checklive flying-death before a later unknown candidate', () => {
  const { state, actor, target, rescuer } = guestEvent56Fixture(3);
  actor.eventNum = 62;
  actor.eventTime = 0;
  target.nativeJob = null;
  target.fly = true;
  target.guest = undefined;
  rescuer.nativeJob = null;

  const result = gameApi.advanceNativeGuestEvent62Expiry(
    state, actor, [target, rescuer], undefined,
  );

  assert.equal(result.status, 'expiry-effect-unresolved');
  assert.equal(result.reason, 'event62-candidate-job-unknown');
  assert.equal(result.candidateId, rescuer.id,
    'the first candidate’s unknown job is skipped after checklive proves it non-live; the later candidate reaches the job gate');
  assert.deepEqual(result.candidateLiveEffects, [{
    candidateId: target.id,
    status: 'applied-known-deadperson-append',
    alive: false,
  }]);
  assert.equal(target.alive, false, 'root.checklive first calls set_live(false) for a flying candidate');
  assert.equal(target.nativeOnChange, true);
  assert.deepEqual(state.nativeDeadPersonIds, [target.id]);
  assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 62), false);
});

test('guest event 66 preserves the strict candidate miss and runs the non-seven event-179 followup', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  actor.eventNum = 66;
  actor.eventTime = 0;
  actor.nativeLevelL = 1;
  actor.enemies = [];
  actor.nativeFlags = [30];
  actor.par0 = target.id;
  target.nativeJob = 0;
  target.nativeLevelL = 1;
  const draws = [0.1, 0.25, 0.5];
  let drawCount = 0;

  const result = gameApi.advanceNativeGuestEvent66Expiry(
    state, actor, [target], () => { drawCount += 1; return draws.shift(); }, true,
  );

  assert.equal(result.status, 'native-no-candidate');
  assert.deepEqual(result.randomDraws, [{
    candidateId: target.id,
    roll: Math.fround(0.1),
    threshold: Math.fround(0.1),
  }], 'the strict native threshold rejects equality');
  assert.equal(drawCount, 3, 'candidate miss, event-179 gate, and native integer delay consume in order');
  assert.deepEqual(result.guestEventFollowup, {
    status: 'scheduled-event-179',
    scheduled: true,
    gateRoll: Math.fround(0.25),
    eventTime: 1980,
    eventNum: NATIVE_ADDAY_GUEST_FOLLOWUP_EVENT,
    remainingGuestEventUnknown: false,
  });
  assert.equal(actor.eventNum, NATIVE_ADDAY_GUEST_FOLLOWUP_EVENT);
  assert.equal(actor.eventTime, 1980);
  assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 66), false);
});

test('advanceSeason dispatches guest event 66 and keeps unknown persons0 order unresolved', () => {
  const { state, actor } = guestEvent56Fixture(3);
  actor.eventNum = 66;
  actor.eventTime = 1;
  actor.enemies = [];

  const result = advanceSeason(state, () => 0.99);
  const expiry = result.nativeGuestUnresolvedEventExpirations.find(({ eventNum }) => eventNum === 66);

  assert.equal(expiry?.reason, 'event66-persons0-order-unknown');
  assert.equal(expiry?.eventTime, 0);
  assert.deepEqual(expiry?.randomDraws, []);
  assert.equal(actor.eventTime, 0);
  assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 66), false);
});

test('guest event 62 rejects a coercible non-number before applying enemy or history effects', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  actor.eventNum = 62;
  actor.eventTime = 1;
  actor.enemies = [];
  actor.friends = [];
  actor.nativeJob = 0;
  target.tags = [10];
  target.nativeJob = 0;

  const result = advanceSeason(state, () => null);

  assert.ok(result.nativeGuestUnresolvedEventExpirations.some((expiry) => (
    expiry.eventNum === 62
      && expiry.status === 'expiry-effect-unresolved'
      && expiry.reason === 'event62-invalid-random-value'
      && expiry.invalidRandomValue === null
  )));
  assert.deepEqual(result.nativeGuestEvent62Resolutions, []);
  assert.equal(actor.alive, true);
  assert.equal(target.alive, true);
  assert.deepEqual(actor.enemies, []);
  assert.deepEqual(target.enemies, []);
  assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 62), false);
  assert.equal(isValidGameSave(state), true);
});

test('event 57 expiry re-enters the family-7 root.guestevent selector', () => {
  const state = game();
  const source = state.disciples[0];
  source.leave = true;
  const guest = createNativeAddayGuest(state, source, () => 0).person;
  state.disciples.forEach((person) => { person.age = 17; });
  Object.assign(guest, {
    age: 17,
    eventNum: 57,
    eventTime: 1,
    fami: 7,
    enemies: [source.id],
    nativeEnemyListKnown: true,
  });
  state.disciples.push(guest);
  // The two earlier live non-guest callbacks consume four draws before the
  // family-seven selector and standard delay.
  const draws = [...Array(4).fill(0.99), 0.05, 0.5];

  const result = advanceSeason(state, () => draws.shift() ?? 0.99);

  assert.deepEqual(result.nativeGuestEvent57Resolutions, [{
    personId: guest.id,
    eventNum: 57,
    eventTime: 0,
    status: 'applied',
    guestEventFollowup: {
      status: 'scheduled-event-61',
      scheduled: true,
      selectorRoll: Math.fround(0.05),
      eventTime: 3780,
      eventNum: 61,
      remainingGuestEventUnknown: true,
    },
  }]);
  assert.equal(guest.eventNum, 61);
  assert.equal(guest.eventTime, 3780, 'the re-entered root.guestevent timer starts on the next xun');
  assert.equal(draws.length, 0);
  assert.deepEqual(result.nativeGuestUnresolvedEventExpirations, []);
  assert.equal(isValidGameSave(state), true);
});

test('event 57 expiry uses the non-seven root.guestevent selector when the event-179 gate is unavailable', () => {
  const state = game();
  const source = state.disciples[0];
  source.fly = false;
  source.leave = true;
  const guest = createNativeAddayGuest(state, source, () => 0).person;
  state.disciples.forEach((person) => { person.age = 17; });
  Object.assign(guest, { age: 17, eventNum: 57, eventTime: 1, fami: 4 });
  state.disciples.push(guest);

  const result = advanceSeason(state, () => 0.99);

  assert.deepEqual(result.nativeGuestEvent57Resolutions, [{
    personId: guest.id,
    eventNum: 57,
    eventTime: 0,
    status: 'applied',
    guestEventFollowup: {
      status: 'scheduled-no-event',
      scheduled: false,
      fallbackRoll: Math.fround(0.99),
      selectorRoll: Math.fround(0.99),
      eventTime: 7131,
      eventNum: 0,
      remainingGuestEventUnknown: false,
    },
  }]);
  assert.equal(guest.eventNum, 0);
  assert.equal(guest.eventTime, 7131, 'the non-seven selector fallback assigns the standard root.guestevent delay');
  assert.deepEqual(result.nativeGuestUnresolvedEventExpirations, []);
  assert.equal(isValidGameSave(state), true);
});

test('event 58 removes stale refriends, lowers the selected person feel and writes histories', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  actor.eventNum = 58;
  actor.eventTime = 0;
  actor.refriends = [target.id];
  target.age = 17;
  target.feel = 20;
  target.friends = [actor.id];
  let calls = 0;

  const result = gameApi.advanceNativeGuestEvent58Expiry(state, actor, () => { calls += 1; return 0.4; });

  assert.equal(result.status, 'applied');
  assert.equal(result.branch, 'unrequited-refriend');
  assert.equal(result.selectedIndex, 0);
  assert.equal(result.selectedPersonId, target.id);
  assert.equal(target.feel, 15);
  assert.deepEqual(result.history.payload, [58, target.id, actor.fami, actor.id]);
  assert.deepEqual(target.nativeHistoryEvents.at(-1).payload, [58, target.id, actor.fami, actor.id]);
  assert.deepEqual(state.nativeHistoryEvents.at(-1).payload, [58, target.id, actor.fami, actor.id]);
  assert.deepEqual(actor.refriends, [target.id]);
  assert.equal(calls, 3, 'the event-58 selection is followed by the non-seven selector and delay draws');
  assert.equal(isValidGameSave(state), true,
    'the generated personal and sect event-58 history records must survive save validation');
});

test('event 58 leaves effects unresolved when the selected person age is explicitly unknown', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  actor.eventNum = 58;
  actor.eventTime = 0;
  actor.refriends = [target.id];
  target.age = 17;
  target.nativeAgeKnown = false;
  target.feel = 20;
  target.friends = [actor.id];
  let calls = 0;

  const result = gameApi.advanceNativeGuestEvent58Expiry(state, actor, () => { calls += 1; return 0; });

  assert.equal(result.status, 'expiry-effect-unresolved');
  assert.equal(result.reason, 'event58-selected-person-age-unknown');
  assert.equal(target.feel, 20);
  assert.deepEqual(actor.refriends, [target.id]);
  assert.deepEqual(state.nativeHistoryEvents, []);
  assert.equal(calls, 1, 'the age gate is evaluated after the native refriend-selection draw');
});

test('event 58 rejects non-number and out-of-range refriend selection samples', () => {
  for (const invalidSample of [-0.01, 1.01, '0.4', null, true]) {
    const { state, actor, target } = guestEvent56Fixture(3);
    actor.eventNum = 58;
    actor.eventTime = 0;
    actor.refriends = [target.id];
    target.age = 17;
    target.feel = 20;
    target.friends = [actor.id];

    const result = gameApi.advanceNativeGuestEvent58Expiry(state, actor, () => invalidSample);

    assert.equal(result.status, 'expiry-effect-unresolved');
    assert.equal(result.reason, 'event58-refriend-selection-rng');
    assert.ok(Object.is(result.invalidRandomValue, invalidSample));
    assert.equal(target.feel, 20);
    assert.deepEqual(actor.refriends, [target.id]);
    assert.deepEqual(state.nativeHistoryEvents, []);
  }
});

test('event 58 removes a selected refriend when that person no longer lists the actor as a friend', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  actor.eventNum = 58;
  actor.eventTime = 0;
  actor.refriends = [target.id];
  target.age = 17;
  target.feel = 20;
  target.friends = [];
  let calls = 0;

  const result = gameApi.advanceNativeGuestEvent58Expiry(state, actor, () => { calls += 1; return 0; });

  assert.equal(result.status, 'applied');
  assert.equal(result.branch, 'selected-person-no-longer-reciprocates');
  assert.deepEqual(actor.refriends, []);
  assert.equal(target.feel, 20);
  assert.deepEqual(target.nativeHistoryEvents, []);
  assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 55), false,
    'event 55 writes no sect history on this no-candidate route');
  assert.equal(calls, 3, 'the selected-refriend path is followed by the non-seven selector and delay draws');
});

test('event 58 preserves the native actor-friends lookup using the selected list index', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  actor.eventNum = 58;
  actor.eventTime = 0;
  actor.refriends = [target.id];
  actor.friends = [0];
  target.age = 17;
  target.feel = 20;
  target.friends = [actor.id];
  let calls = 0;

  const result = gameApi.advanceNativeGuestEvent58Expiry(state, actor, () => { calls += 1; return 0; });

  assert.equal(result.status, 'applied');
  assert.equal(result.branch, 'actor-friends-contains-selected-index');
  assert.equal(target.feel, 20);
  assert.deepEqual(state.nativeHistoryEvents, []);
  assert.equal(calls, 3, 'the shared non-seven selector and delay run after the selected-index gate');
});

test('event 58 clearrefriends revisits shifted dead/self entries without a selection draw', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  actor.eventNum = 58;
  actor.eventTime = 0;
  actor.refriends = [target.id, actor.id];
  target.alive = false;
  let calls = 0;

  const result = gameApi.advanceNativeGuestEvent58Expiry(state, actor, () => { calls += 1; return 0; });

  assert.equal(result.status, 'applied');
  assert.equal(result.branch, 'no-live-refriends');
  assert.deepEqual(result.removedRefriendIds, [target.id, actor.id]);
  assert.deepEqual(actor.refriends, []);
  assert.equal(calls, 2, 'the empty-refriends route skips refriend selection but still runs root.guestevent');
});

test('event 58 applies clearrefriends removals before an unknown actor family or later missing key', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  actor.fami = undefined;
  actor.eventNum = 58;
  actor.eventTime = 0;
  actor.refriends = [target.id, 999];
  target.alive = false;
  let calls = 0;

  const result = gameApi.advanceNativeGuestEvent58Expiry(state, actor, () => { calls += 1; return 0; });

  assert.equal(result.status, 'expiry-effect-unresolved');
  assert.equal(result.reason, 'event58-refriend-record-unknown');
  assert.deepEqual(result.removedRefriendIds, [target.id]);
  assert.deepEqual(actor.refriends, [999]);
  assert.equal(calls, 0, 'native clearrefriends reaches the later dictionary lookup before fami is read');
});

test('event 58 applies feel before an unknown actor family blocks history and shared-tail effects', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  actor.fami = undefined;
  actor.eventNum = 58;
  actor.eventTime = 0;
  actor.refriends = [target.id];
  target.age = 17;
  target.feel = 20;
  target.friends = [actor.id];
  let calls = 0;

  const result = gameApi.advanceNativeGuestEvent58Expiry(state, actor, () => { calls += 1; return 0.4; });

  assert.equal(result.status, 'expiry-effect-unresolved');
  assert.equal(result.reason, 'event58-actor-family-unknown');
  assert.equal(result.branch, 'unrequited-refriend');
  assert.equal(result.previousFeel, 20);
  assert.equal(result.feel, 15);
  assert.equal(target.feel, 15, 'person.set_feel precedes the native actor-fami history read');
  assert.deepEqual(state.nativeHistoryEvents, []);
  assert.deepEqual(target.nativeHistoryEvents, []);
  assert.equal(calls, 1, 'the refriend-selection draw precedes feel and history resolution');
});

test('event 58 keeps a missing refriend unresolved after applying its known cleanup prefix', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  actor.eventNum = 58;
  actor.eventTime = 0;
  actor.refriends = [target.id, 999];
  target.alive = false;
  let calls = 0;

  const result = gameApi.advanceNativeGuestEvent58Expiry(state, actor, () => { calls += 1; return 0; });

  assert.equal(result.status, 'expiry-effect-unresolved');
  assert.equal(result.reason, 'event58-refriend-record-unknown');
  assert.deepEqual(result.removedRefriendIds, [target.id]);
  assert.deepEqual(actor.refriends, [999]);
  assert.equal(calls, 0, 'the unresolved dictionary lookup stops before selection and the guest-event tail');
  assert.deepEqual(state.nativeHistoryEvents, []);
});

test('event 58 takes the empty-refriends tail without requiring the actor friends list', () => {
  const { state, actor } = guestEvent56Fixture(3);
  actor.eventNum = 58;
  actor.eventTime = 0;
  actor.refriends = [];
  actor.nativeRelationshipsKnown = false;
  actor.nativeImportedRecord = { refriends: [] };
  let calls = 0;

  const result = gameApi.advanceNativeGuestEvent58Expiry(state, actor, () => { calls += 1; return 0; });

  assert.equal(result.status, 'applied');
  assert.equal(result.branch, 'no-live-refriends');
  assert.equal(result.guestEventFollowup.status, 'scheduled-event-54');
  assert.equal(calls, 2, 'the empty-refriends tail skips selection but re-enters root.guestevent');
});

test('event 58 removes a nonreciprocal refriend before requiring the actor friends list', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  actor.eventNum = 58;
  actor.eventTime = 0;
  actor.refriends = [target.id];
  actor.nativeRelationshipsKnown = false;
  actor.nativeImportedRecord = { refriends: [target.id] };
  target.age = 17;
  target.nativeAgeKnown = true;
  target.feel = 20;
  target.friends = [];
  let calls = 0;

  const result = gameApi.advanceNativeGuestEvent58Expiry(state, actor, () => { calls += 1; return 0; });

  assert.equal(result.status, 'applied');
  assert.equal(result.branch, 'selected-person-no-longer-reciprocates');
  assert.deepEqual(actor.refriends, []);
  assert.equal(target.feel, 20);
  assert.equal(calls, 3, 'selection precedes the reciprocal-friend gate and shared selector/delay');
});

test('advanceSeason dispatches guest event 58 expiry through the modeled handler', () => {
  const state = game();
  const [actor, target] = state.disciples;
  for (const person of state.disciples) {
    Object.assign(person, {
      alive: true,
      fly: false,
      isPet: false,
      leave: false,
      onevent: false,
      guest: false,
      age: 17,
      nativeRelationshipsKnown: true,
      nativeEnemyListKnown: true,
      friends: [],
      refriends: [],
      enemies: [],
      tags: [],
      nativeHistoryEvents: [],
      nativeFlags: [],
      fatherId: -1,
      motherId: -1,
      partner0: -1,
      enemy0: -1,
      childrenIds: [],
    });
  }
  Object.assign(actor, { guest: true, fami: 3, eventNum: 58, eventTime: 1, refriends: [target.id] });
  Object.assign(target, { feel: 12, friends: [actor.id] });
  state.nativeHistoryEvents = [];

  const result = advanceSeason(state, () => 0.99);

  assert.equal(result.nativeGuestEvent58Resolutions.length, 1);
  assert.equal(result.nativeGuestEvent58Resolutions[0].branch, 'unrequited-refriend');
  assert.equal(target.feel, 7);
  assert.deepEqual(result.nativeGuestUnresolvedEventExpirations, []);
});

test('event 56 clears invalid enemy entries, chooses a target and applies the default injury history', () => {
  const { state, actor, target, rescuer } = guestEvent56Fixture(3);
  const dead = { ...target, id: 100, alive: false, tags: [], fami: 1 };
  const tagged = { ...target, id: 101, alive: true, tags: [19], fami: 1 };
  state.disciples.push(dead, tagged);
  actor.enemies = [dead.id, target.id, tagged.id];
  target.refriends = [];
  let calls = 0;

  const result = gameApi.advanceNativeGuestEvent56Expiry(state, actor, () => { calls += 1; return 0; });

  assert.equal(result.status, 'applied');
  assert.equal(result.branch, 'injured-event-56');
  assert.deepEqual(result.removedEnemyIds, [dead.id, tagged.id]);
  assert.deepEqual(actor.enemies, [target.id], 'clearenemy increments its index after RemoveAt, skipping the shifted item');
  assert.equal(target.attack, 1);
  assert.equal(target.injury, 1);
  assert.deepEqual(target.enemies, [actor.id]);
  assert.equal(target.nativeOnChange, true);
  assert.deepEqual(state.nativeHistoryEvents.at(-1).payload, [56, target.id, 3, actor.id]);
  assert.equal(target.nativeHistoryEvents.at(-1).eventId, 56);
  assert.equal(calls, 3, 'fami below 4 skips compensation; the non-seven guestevent selector still draws');
  assert.equal(rescuer.fami, 5);
});

test('event 56 keeps a missing selected enemy unresolved when dictionary completeness is unknown', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  const dead = { ...target, id: 100, alive: false, tags: [], fami: 1 };
  const missingEnemyId = 999;
  state.disciples.push(dead);
  actor.enemies = [dead.id, missingEnemyId];
  let draws = 0;

  const result = gameApi.advanceNativeGuestEvent56Expiry(state, actor, () => {
    draws += 1;
    return 0.99;
  });

  assert.equal(result.status, 'expiry-effect-unresolved');
  assert.equal(result.reason, 'event56-selected-enemy-record-missing');
  assert.deepEqual(result.removedEnemyIds, [dead.id]);
  assert.equal(result.selectedEnemyId, missingEnemyId);
  assert.equal(result.selectedIndex, 0);
  assert.deepEqual(actor.enemies, [missingEnemyId],
    'clearenemy removes the dead row and skips the shifted missing ID for that pass');
  assert.equal(draws, 1, 'the event consumes the mapped enemy-selection draw before the dictionary lookup');
  assert.equal(actor.nativeGuestEvent56Resolved, false);
  assert.equal(target.attack, 40);
  assert.deepEqual(state.nativeHistoryEvents, []);
});

test('event 56 preserves clearenemy removals before a later missing enemy key', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  const dead = { ...target, id: 100, alive: false, tags: [], fami: 1 };
  state.disciples.push(dead);
  actor.enemies = [dead.id, target.id, 999];
  actor.fami = undefined;
  actor.nativeLevelL = undefined;
  let draws = 0;

  const result = gameApi.advanceNativeGuestEvent56Expiry(state, actor, () => {
    draws += 1;
    return 0.99;
  });

  assert.equal(result.status, 'expiry-effect-unresolved');
  assert.equal(result.reason, 'event56-clear-enemy-target-unknown');
  assert.equal(result.enemyId, 999);
  assert.deepEqual(result.removedEnemyIds, [dead.id]);
  assert.deepEqual(actor.enemies, [target.id, 999],
    'clearenemy mutates each completed RemoveAt before the later key lookup');
  assert.equal(draws, 0, 'cleanup stops at the missing key before the selection draw');
  assert.equal(actor.nativeGuestEvent56Resolved, false);
  assert.equal(target.attack, 40);
  assert.deepEqual(state.nativeHistoryEvents, []);
});

test('event 56 throws a native missing-key error after preserving clearenemy removals', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  state.disciples.forEach((person, index) => { person.id = index; });
  for (const person of state.disciples) {
    Object.assign(person, {
      alive: true, fly: false, isPet: false, leave: false, onevent: false, guest: false,
    });
  }
  const dead = { ...target, id: state.disciples.length, alive: false, tags: [], fami: 1 };
  state.disciples.push(dead);
  actor.enemies = [dead.id, target.id, 999];
  actor.fami = undefined;
  actor.nativeLevelL = undefined;
  const importedPersonIdsInOrder = state.disciples.map(({ id }) => id);
  state.nativeImportMetadata = {
    sourceBuild: '1.368',
    peopleImported: importedPersonIdsInOrder.length,
    peopleAfterNativeLoadRepair: importedPersonIdsInOrder.length,
    peopleLoadRepairApplied: 0,
    peopleRejected: 0,
    nativeLoadRepairPlan: { status: 'not-required' },
    nativePostLoadCreatedPersonIds: [],
    persons0OrderProvenance: {
      status: 'proven',
      build: '1.368/4',
      reason: 'dense-zero-based-live-person-ids-skip-load-repair',
      importedPersonIdsInOrder,
    },
  };
  let draws = 0;

  assert.throws(() => gameApi.advanceNativeGuestEvent56Expiry(state, actor, () => {
    draws += 1;
    return 0.99;
  }), (error) => {
    assert.equal(error.name, 'KeyNotFoundException');
    assert.equal(error.nativeType, 'System.Collections.Generic.KeyNotFoundException');
    assert.equal(error.key, 999);
    return true;
  });

  assert.deepEqual(actor.enemies, [target.id, 999],
    'the earlier dead entry is removed before Dictionary.get_Item throws on key 999');
  assert.equal(draws, 0, 'native cleanup throws before the enemy-selection draw');
  assert.equal(actor.nativeGuestEvent56Resolved, false);
  assert.equal(target.attack, 40);
  assert.deepEqual(state.nativeHistoryEvents, []);
});

test('event 56 completes clearenemy before an unknown-family followup when the list empties', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  const dead = { ...target, id: 100, alive: false, tags: [], fami: 1 };
  state.disciples.push(dead);
  actor.enemies = [dead.id];
  actor.fami = undefined;
  actor.nativeLevelL = undefined;

  const result = gameApi.advanceNativeGuestEvent56Expiry(state, actor, undefined);

  assert.equal(result.status, 'effects-applied-schedule-unknown');
  assert.deepEqual(result.removedEnemyIds, [dead.id]);
  assert.deepEqual(actor.enemies, []);
  assert.equal(result.guestEventFollowup.status, 'unknown-family');
  assert.equal(actor.nativeGuestEvent56Resolved, true);
});

test('event 56 consumes enemy selection before stopping at an unknown actor level', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  actor.enemies = [target.id];
  actor.nativeLevelL = undefined;
  let draws = 0;

  const result = gameApi.advanceNativeGuestEvent56Expiry(state, actor, () => { draws += 1; return 0; });

  assert.equal(result.reason, 'event56-actor-level-unknown');
  assert.equal(result.selectedEnemyId, target.id);
  assert.deepEqual(result.removedEnemyIds, []);
  assert.equal(draws, 1, 'native reads the actor level only after clearenemy and enemy selection');
  assert.equal(target.attack, 40);
  assert.deepEqual(state.nativeHistoryEvents, []);
});

test('event 56 completes rescuer draws before stopping at an unknown actor family', () => {
  const { state, actor, target, rescuer } = guestEvent56Fixture(3);
  actor.enemies = [target.id];
  actor.fami = undefined;
  target.refriends = [rescuer.id];
  const draws = [0, 0.1];
  let drawCount = 0;

  const result = gameApi.advanceNativeGuestEvent56Expiry(state, actor, () => {
    drawCount += 1;
    return draws.shift();
  });

  assert.equal(result.reason, 'event56-actor-family-unknown');
  assert.equal(result.rescuerId, rescuer.id);
  assert.equal(drawCount, 2, 'the selected target and family-5 rescue roll precede source family use');
  assert.deepEqual(state.nativeHistoryEvents, []);
  assert.equal(target.attack, 40);
});

test('event 56 throws the native missing-key type when complete dictionary provenance proves absence', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  state.disciples.forEach((person, index) => { person.id = index; });
  for (const person of state.disciples) {
    Object.assign(person, {
      alive: true, fly: false, isPet: false, leave: false, onevent: false, guest: false,
    });
  }
  const dead = { ...target, id: state.disciples.length, alive: false, tags: [], fami: 1 };
  state.disciples.push(dead);
  actor.enemies = [dead.id, 999];
  const importedPersonIdsInOrder = state.disciples.map(({ id }) => id);
  state.nativeImportMetadata = {
    sourceBuild: '1.368',
    peopleImported: importedPersonIdsInOrder.length,
    peopleAfterNativeLoadRepair: importedPersonIdsInOrder.length,
    peopleLoadRepairApplied: 0,
    peopleRejected: 0,
    nativeLoadRepairPlan: { status: 'not-required' },
    nativePostLoadCreatedPersonIds: [],
    persons0OrderProvenance: {
      status: 'proven',
      build: '1.368/4',
      reason: 'dense-zero-based-live-person-ids-skip-load-repair',
      importedPersonIdsInOrder,
    },
  };
  let draws = 0;

  assert.throws(() => gameApi.advanceNativeGuestEvent56Expiry(state, actor, () => {
    draws += 1;
    return 0.99;
  }), (error) => {
    assert.equal(error.name, 'KeyNotFoundException');
    assert.equal(error.nativeType, 'System.Collections.Generic.KeyNotFoundException');
    assert.equal(error.key, 999);
    return true;
  });

  assert.deepEqual(actor.enemies, [999],
    'the native clearenemy forward-index skip leaves the dangling ID for selection');
  assert.equal(draws, 1, 'the event consumes the enemy-selection draw before Dictionary.get_Item');
  assert.equal(actor.nativeGuestEvent56Resolved, false);
  assert.equal(target.attack, 40);
  assert.deepEqual(state.nativeHistoryEvents, []);
});

test('event 56 keeps a missing selected enemy unresolved when import rejected person rows', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  state.disciples.forEach((person, index) => { person.id = index; });
  for (const person of state.disciples) {
    Object.assign(person, {
      alive: true, fly: false, isPet: false, leave: false, onevent: false, guest: false,
    });
  }
  const dead = { ...target, id: state.disciples.length, alive: false, tags: [], fami: 1 };
  state.disciples.push(dead);
  actor.enemies = [dead.id, 999];
  const importedPersonIdsInOrder = state.disciples.map(({ id }) => id);
  state.nativeImportMetadata = {
    sourceBuild: '1.368',
    peopleImported: importedPersonIdsInOrder.length,
    peopleAfterNativeLoadRepair: importedPersonIdsInOrder.length,
    peopleLoadRepairApplied: 0,
    peopleRejected: 1,
    nativeLoadRepairPlan: { status: 'not-required' },
    nativePostLoadCreatedPersonIds: [],
    persons0OrderProvenance: {
      status: 'proven',
      build: '1.368/4',
      reason: 'dense-zero-based-live-person-ids-skip-load-repair',
      importedPersonIdsInOrder,
    },
  };
  let draws = 0;

  const result = gameApi.advanceNativeGuestEvent56Expiry(state, actor, () => {
    draws += 1;
    return 0.99;
  });

  assert.equal(result.status, 'expiry-effect-unresolved');
  assert.equal(result.reason, 'event56-selected-enemy-record-missing');
  assert.equal(result.selectedEnemyId, 999);
  assert.equal(draws, 1);
  assert.deepEqual(actor.enemies, [999]);
  assert.equal(actor.nativeGuestEvent56Resolved, false);
  assert.deepEqual(state.nativeHistoryEvents, []);
});

test('advanceSeason dispatches event 56 expiry through the ordinary xun path', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  actor.eventTime = 1;
  target.refriends = [];

  const result = advanceSeason(state, () => 0.99);

  assert.equal(result.nativeGuestEvent56Resolutions.length, 1,
    'the xun dispatcher records the event-56 expiry result');
  assert.equal(result.nativeGuestEvent56Resolutions[0].branch, 'injured-event-56');
  assert.equal(result.nativeGuestUnresolvedEventExpirations.length, 0);
  assert.equal(target.attack, 2,
    'the event sets attack to 1, then the target’s later adday recovery runs in roster order');
  assert.equal(target.nativeHistoryEvents.at(-1).eventId, 56);
  assert.deepEqual(state.nativeHistoryEvents.at(-1).payload, [56, target.id, 3, actor.id]);
});

test('event 56 rejects malformed enemy-selection and rescuer Random.value samples', () => {
  for (const invalidSample of [-0.01, 1.01, '0.1', null, true]) {
    const { state, actor, target } = guestEvent56Fixture(3);
    const result = gameApi.advanceNativeGuestEvent56Expiry(state, actor, () => invalidSample);
    assert.equal(result.status, 'expiry-effect-unresolved');
    assert.equal(result.reason, 'event56-enemy-selection-rng');
    assert.ok(Object.is(result.invalidRandomValue, invalidSample));
    assert.equal(target.attack, 40);
    assert.deepEqual(state.nativeHistoryEvents, []);
  }

  const { state, actor, target, rescuer } = guestEvent56Fixture(3);
  target.refriends = [rescuer.id];
  const draws = [0, '0.1'];
  const rescuerResult = gameApi.advanceNativeGuestEvent56Expiry(state, actor, () => draws.shift());
  assert.equal(rescuerResult.status, 'expiry-effect-unresolved');
  assert.equal(rescuerResult.reason, 'event56-rescuer-rng');
  assert.equal(rescuerResult.invalidRandomValue, '0.1');
  assert.deepEqual(state.nativeHistoryEvents, []);
  assert.equal(target.attack, 40);

  const compensationGateState = guestEvent56Fixture(4);
  const compensationGateDraws = [0, '0.1'];
  const compensationGate = gameApi.advanceNativeGuestEvent56Expiry(
    compensationGateState.state,
    compensationGateState.actor,
    () => compensationGateDraws.shift(),
  );
  assert.equal(compensationGate.status, 'expiry-effect-unresolved');
  assert.equal(compensationGate.reason, 'event56-compensation-gate-rng');
  assert.equal(compensationGate.invalidRandomValue, '0.1');
  assert.deepEqual(compensationGateState.state.nativeHistoryEvents, []);

  const compensationAmountState = guestEvent56Fixture(4);
  const amountDraws = [0, 0, '0.1'];
  const compensationAmount = gameApi.advanceNativeGuestEvent56Expiry(
    compensationAmountState.state,
    compensationAmountState.actor,
    () => amountDraws.shift(),
  );
  assert.equal(compensationAmount.status, 'expiry-effect-unresolved');
  assert.equal(compensationAmount.reason, 'event56-compensation-amount-unknown');
  assert.equal(compensationAmountState.state.nativeFloats.money, 100);
  assert.deepEqual(compensationAmountState.state.nativeHistoryEvents, []);
  assert.equal(compensationAmountState.target.attack, 40);
});

test('event 55 tag-13 expiry selects a random surviving friend, gifts equipment and records both histories', () => {
  const state = game();
  const [actor, target, creator] = state.disciples;
  for (const person of [actor, target, creator]) {
    Object.assign(person, {
      alive: true,
      fly: false,
      isPet: false,
      leave: false,
      onevent: false,
      guest: false,
      fami: 2,
      nativeLevelL: 1,
      tags: [],
      friends: [],
      refriends: [],
      enemies: [],
      nativeRelationshipsKnown: true,
      nativePar0Known: true,
      nativeEnemy0Known: true,
      nativeEnemyListKnown: true,
      nativeFlags: [],
      fatherId: -1,
      motherId: -1,
      partner0: -1,
      enemy0: -1,
      childrenIds: [],
      nativeHistoryEvents: [],
    });
  }
  actor.sexCode = 3;
  target.sexCode = 4;
  creator.sexCode = 4;
  Object.assign(actor, {
    guest: true,
    fami: 3,
    par0: creator.id,
    tags: [13],
    friends: [creator.id, target.id],
    eventNum: 55,
    eventTime: 0,
  });
  Object.assign(target, {
    fami: 2,
    equipmentIds: Array(5).fill(null),
    nativeEquipmentSlotsKnown: Array(5).fill(true),
  });
  state.nativeHistoryEvents = [];
  const draws = [0.4, 0.05, 0.3];

  const result = gameApi.advanceNativeGuestEvent55Expiry(state, actor, () => draws.shift() ?? 0.9);

  assert.equal(result.status, 'applied');
  assert.equal(result.branch, 'tag13-random-existing-friend-gift');
  assert.equal(result.targetIndex, 1);
  assert.equal(result.targetPersonId, target.id);
  assert.equal(result.itemLevel, 2);
  assert.equal(result.autoEquipped, true);
  assert.equal(target.friends.includes(actor.id), true);
  assert.equal(actor.refriends.includes(target.id), true);
  assert.equal(state.equipment.find((item) => item.id === result.equipment.id).nativeOwner, creator.id);
  assert.deepEqual(target.nativeHistoryEvents.at(-2).payload,
    [NATIVE_ADDAY_GUEST_FOLLOWUP_EVENT, actor.id, creator.id, result.equipment.categoryId, result.equipment.id]);
  assert.deepEqual(target.nativeHistoryEvents.at(-1).payload,
    [55, actor.fami, actor.id, target.id, result.equipment.categoryId, result.equipment.id]);
  assert.equal(isValidGameSave(state), true);
});

test('event 55 without tag 13 uses the first surviving friend and records the equipment gift', () => {
  const state = game();
  const [actor, target, creator] = state.disciples;
  for (const person of [actor, target]) {
    Object.assign(person, {
      alive: true,
      fly: false,
      isPet: false,
      leave: false,
      onevent: false,
      guest: false,
      fami: 2,
      nativeLevelL: 1,
      tags: [],
      friends: [],
      refriends: [],
      enemies: [],
      nativeRelationshipsKnown: true,
      nativePar0Known: true,
      nativeEnemy0Known: true,
      nativeEnemyListKnown: true,
      fatherId: -1,
      motherId: -1,
      partner0: -1,
      enemy0: -1,
      childrenIds: [],
      nativeHistoryEvents: [],
    });
  }
  actor.sexCode = 3;
  target.sexCode = 4;
  Object.assign(actor, { guest: true, par0: creator.id, friends: [target.id], eventNum: 55, eventTime: 0 });
  Object.assign(target, {
    equipmentIds: Array(5).fill(null),
    nativeEquipmentSlotsKnown: Array(5).fill(true),
    nativeFlags: [],
  });
  state.nativeHistoryEvents = [];
  const draws = [0.3, 0.9, 0.9];

  const result = gameApi.advanceNativeGuestEvent55Expiry(state, actor, () => draws.shift() ?? 0.9);

  assert.equal(result.status, 'applied');
  assert.equal(result.branch, 'non-tag13-first-friend-gift');
  assert.equal(result.targetIndex, 0);
  assert.equal(result.targetPersonId, target.id);
  assert.equal(result.draws[0].name, 'reciprocal-friend-roll', 'the direct first-friend branch skips the candidate-index draw');
  assert.equal(result.relationshipCleanup.status, 'applied-known-inputs');
  assert.equal(state.nativeHistoryEvents.at(-1).eventId, 55);
  assert.equal(state.equipment.find((item) => item.id === result.equipment.id).nativeOwner, creator.id);
  assert.equal(isValidGameSave(state), true);
});

test('event 55 clearfriends keeps its ordered cleanup prefix before a missing person key', () => {
  const makeState = (proveCompleteDictionary) => {
    const state = game();
    state.disciples.forEach((person, index) => {
      person.id = index;
      Object.assign(person, {
        alive: true, fly: false, isPet: false, leave: false, onevent: false, guest: false,
        fami: 2, nativeRelationshipsKnown: true, nativePartner0Known: true,
        sexCode: index === 0 ? 3 : 4, partner0: -1, enemy0: -1,
        fatherId: -1, motherId: -1, childrenIds: [], friends: [], refriends: [], tags: [],
      });
    });
    const [actor, deadFriend] = state.disciples;
    Object.assign(actor, {
      guest: true, fami: 3, par0: -1, nativeLevelL: 1,
      eventNum: 55, eventTime: 0, friends: [deadFriend.id, 999],
    });
    deadFriend.alive = false;
    if (proveCompleteDictionary) {
      const importedPersonIdsInOrder = state.disciples.map(({ id }) => id);
      state.nativeImportMetadata = {
        sourceBuild: '1.368',
        peopleImported: importedPersonIdsInOrder.length,
        peopleAfterNativeLoadRepair: importedPersonIdsInOrder.length,
        peopleLoadRepairApplied: 0,
        peopleRejected: 0,
        nativeLoadRepairPlan: { status: 'not-required' },
        nativePostLoadCreatedPersonIds: [],
        persons0OrderProvenance: {
          status: 'proven',
          build: '1.368/4',
          reason: 'dense-zero-based-live-person-ids-skip-load-repair',
          importedPersonIdsInOrder,
        },
      };
    }
    return { state, actor, deadFriend };
  };

  const partial = makeState(false);
  partial.actor.fami = undefined;
  let partialDraws = 0;
  const partialResult = gameApi.advanceNativeGuestEvent55Expiry(
    partial.state, partial.actor, () => { partialDraws += 1; return 0.9; },
  );
  assert.equal(partialResult.status, 'expiry-effect-unresolved');
  assert.equal(partialResult.reason, 'event55-clearfriends-inputs-unknown');
  assert.deepEqual(partial.actor.friends, [999]);
  assert.equal(partialResult.relationshipCleanup.status, 'partial-known-prefix');
  assert.equal(partialResult.relationshipCleanup.friendsRemoved, 1);
  assert.equal(partialDraws, 0, 'selection stops at the missing key after clearfriends cleanup');

  const complete = makeState(true);
  complete.actor.fami = undefined;
  let completeDraws = 0;
  assert.throws(() => gameApi.advanceNativeGuestEvent55Expiry(
    complete.state,
    complete.actor,
    () => { completeDraws += 1; return 0.9; },
  ), (error) => {
    assert.equal(error.name, 'KeyNotFoundException');
    assert.equal(error.nativeType, 'System.Collections.Generic.KeyNotFoundException');
    assert.equal(error.key, 999);
    return true;
  });
  assert.deepEqual(complete.actor.friends, [999]);
  assert.equal(completeDraws, 0, 'the native exception occurs before event-55 selection RNG');
});

test('event 55 cleans an emptying friend list before discovering the RNG source is unavailable', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  actor.guest = true;
  actor.eventNum = 55;
  actor.eventTime = 0;
  actor.fami = 2;
  actor.par0 = -1;
  actor.nativeLevelL = 1;
  actor.tags = [];
  actor.friends = [target.id];
  target.alive = false;

  const result = gameApi.advanceNativeGuestEvent55Expiry(state, actor, undefined, []);

  assert.equal(result.reason, 'event55-candidate-index-rng-unknown');
  assert.equal(result.relationshipCleanup.friendsRemoved, 1);
  assert.deepEqual(actor.friends, []);
  assert.deepEqual(result.draws, [{ name: 'friend-candidate-index-roll', reason: 'random-source-missing' }]);
});

test('event 55 empty-friend fallback does not pre-read actor tags before its persons0 scan', () => {
  const { state, actor, target } = guestEvent56Fixture(3);
  actor.guest = true;
  actor.eventNum = 55;
  actor.eventTime = 0;
  actor.fami = 2;
  actor.par0 = -1;
  actor.nativeLevelL = 1;
  actor.tags = [];
  actor.friends = [target.id];
  actor.refriends = [];
  actor.nativeRelationshipsKnown = false;
  actor.nativeConstructorListsKnown = false;
  actor.nativeImportedRecord = { friends: [target.id], refriends: [] };
  target.alive = false;

  const result = gameApi.advanceNativeGuestEvent55Expiry(state, actor, () => 0.99, []);

  assert.equal(result.candidateSearch.status, 'no-candidate');
  assert.equal(result.relationshipCleanup.friendsRemoved, 1);
  assert.deepEqual(actor.friends, []);
  // The fallback reaches the actor guestevent tail; with known flags and a
  // 0.99 selector roll it reschedules as no-event, so the status is the
  // known-schedule native-no-candidate outcome, not schedule-unknown.
  assert.equal(result.status, 'native-no-candidate');
  assert.equal(result.guestEventFollowup.status, 'scheduled-no-event');
  assert.equal(result.guestEventFollowup.eventNum, 0);
});

test('event 55 with no friends searches persons0 in order, applies the tag-0 threshold and records the gift', () => {
  const state = game();
  const [actor, target, creator] = state.disciples;
  for (const person of [actor, target]) {
    Object.assign(person, {
      alive: true,
      fly: false,
      isPet: false,
      leave: false,
      onevent: false,
      guest: false,
      fami: 2,
      nativeLevelL: 1,
      tags: [],
      friends: [],
      refriends: [],
      enemies: [],
      nativeRelationshipsKnown: true,
      nativePar0Known: true,
      nativeEnemy0Known: true,
      nativeEnemyListKnown: true,
      nativeFlags: [],
      fatherId: -1,
      motherId: -1,
      partner0: -1,
      enemy0: -1,
      childrenIds: [],
      nativeHistoryEvents: [],
    });
  }
  actor.sexCode = 3;
  target.sexCode = 4;
  creator.sexCode = 4;
  Object.assign(actor, {
    guest: true,
    par0: creator.id,
    fami: 3,
    nativeLevelL: 1,
    tags: [],
    friends: [],
    refriends: [],
    enemies: [],
    nativeRelationshipsKnown: true,
    nativeEnemyListKnown: true,
    sexCode: 3,
    fatherId: -1,
    motherId: -1,
    partner0: -1,
    enemy0: -1,
    childrenIds: [],
    nativeHistoryEvents: [],
    eventNum: 55,
    eventTime: 0,
  });
  Object.assign(target, {
    fami: 1,
    tags: [0, 9],
    equipmentIds: Array(5).fill(null),
    nativeEquipmentSlotsKnown: Array(5).fill(true),
  });
  state.nativeHistoryEvents = [];
  const draws = [0.4, 0.4, 0.9, 0.9];

  const result = gameApi.advanceNativeGuestEvent55Expiry(state, actor, () => draws.shift() ?? 0.9, [target]);

  assert.equal(result.status, 'applied', JSON.stringify(result));
  assert.equal(result.branch, 'empty-friend-persons0-search-gift');
  assert.equal(result.targetPersonId, target.id);
  assert.equal(result.candidateIndex, 0);
  assert.ok(result.candidateIndexUpperBound < 1, JSON.stringify(result));
  assert.deepEqual(result.draws.slice(0, 2), [
    { name: 'friend-candidate-index-roll', value: Math.fround(0.4) },
    { name: 'candidate-acceptance-roll', candidateId: target.id, acceptanceThreshold: Math.fround(0.5), value: Math.fround(0.4) },
  ]);
  assert.deepEqual(result.candidateSearch.candidateDraws, [
    { candidateId: target.id, acceptanceThreshold: Math.fround(0.5), chanceRoll: Math.fround(0.4) },
  ]);
  assert.equal(result.candidateSearch.candidateOrder, 'single-candidate-order-independent');
  assert.equal(result.candidateSearch.nativeDictionaryOrderParityKnown, false);
  assert.equal(result.relationshipCleanup.status, 'applied-known-inputs');
  assert.equal(state.nativeHistoryEvents.at(-1).eventId, 55);
  assert.equal(state.equipment.find((item) => item.id === result.equipment.id).nativeOwner, creator.id);
  assert.equal(isValidGameSave(state), true);
});

test('event 55 rejects malformed raw candidate-index samples before float32 conversion', () => {
  for (const invalidSample of [-0.01, 1.01, '0.4', null, true]) {
    const state = game();
    const [actor, target, creator] = state.disciples;
    for (const person of state.disciples) {
      Object.assign(person, {
        alive: true, fly: false, isPet: false, leave: false, onevent: false, guest: false,
        fami: 2, nativeLevelL: 1, tags: [], friends: [], refriends: [], enemies: [],
        nativeRelationshipsKnown: true, nativeEnemyListKnown: true, nativeConstructorListsKnown: true,
        nativeFlags: [], fatherId: -1, motherId: -1, partner0: -1, enemy0: -1,
        childrenIds: [], nativeHistoryEvents: [],
      });
    }
    Object.assign(actor, {
      guest: true, fami: 3, par0: creator.id, eventNum: 55, eventTime: 0,
    });
    state.nativeHistoryEvents = [];

    const result = gameApi.advanceNativeGuestEvent55Expiry(state, actor, () => invalidSample, []);

    assert.equal(result.status, 'expiry-effect-unresolved');
    assert.equal(result.reason, 'event55-candidate-index-rng-unknown');
    assert.equal(result.draws.length, 1);
    assert.ok(Object.is(result.draws[0].sample, invalidSample));
    assert.equal(result.candidateSearch, undefined);
    assert.deepEqual(state.nativeHistoryEvents, []);
    assert.deepEqual(actor.friends, []);
  }
});

test('event 55 tag-13 extra index searches persons0 and accepts an untagged candidate below 0.1', () => {
  const state = game();
  const [actor, target, creator] = state.disciples;
  for (const person of [actor, target, creator]) {
    Object.assign(person, {
      alive: true,
      fly: false,
      isPet: false,
      leave: false,
      onevent: false,
      guest: false,
      fami: 2,
      nativeLevelL: 1,
      tags: [],
      friends: [],
      refriends: [],
      enemies: [],
      nativeRelationshipsKnown: true,
      nativeEnemyListKnown: true,
      nativeFlags: [],
      fatherId: -1,
      motherId: -1,
      partner0: -1,
      enemy0: -1,
      childrenIds: [],
      nativeHistoryEvents: [],
    });
  }
  actor.sexCode = 3;
  target.sexCode = 4;
  creator.sexCode = 4;
  Object.assign(actor, {
    guest: true,
    par0: creator.id,
    fami: 3,
    tags: [13],
    friends: [creator.id],
    eventNum: 55,
    eventTime: 0,
  });
  target.fami = 2;
  target.equipmentIds = Array(5).fill(null);
  target.nativeEquipmentSlotsKnown = Array(5).fill(true);
  const sameSexCandidate = {
    ...structuredClone(target),
    id: Math.max(...state.disciples.map((candidate) => candidate.id)) + 1,
    name: '同類候選',
    sexCode: actor.sexCode,
    tags: [0],
    nativeHistoryEvents: [],
  };
  state.disciples.push(sameSexCandidate);
  state.nativeHistoryEvents = [];
  const unprovenState = structuredClone(state);
  const unprovenActor = unprovenState.disciples.find(({ id }) => id === actor.id);
  const unprovenCandidates = [sameSexCandidate, target]
    .map(({ id }) => unprovenState.disciples.find((person) => person.id === id));
  let unprovenDraws = 0;
  const unproven = gameApi.advanceNativeGuestEvent55Expiry(
    unprovenState, unprovenActor, () => { unprovenDraws += 1; return 0.99; }, unprovenCandidates,
  );

  assert.equal(unproven.status, 'expiry-effect-unresolved');
  assert.equal(unproven.reason, 'event55-persons0-dictionary-slot-order-unknown');
  assert.equal(unproven.candidateSearch.status, 'unknown-inputs');
  assert.deepEqual(unproven.candidateSearch.candidateDraws, []);
  assert.equal(unprovenDraws, 1, 'only the known friend-index draw occurs before order ambiguity stops the fallback');
  assert.equal(unprovenState.nativeHistoryEvents.some(({ eventId }) => eventId === 55), false);
  assert.equal(unprovenState.equipment.length, state.equipment.length);

  const draws = [0.99, 0.05, 0.05, 0.3];

  const result = gameApi.advanceNativeGuestEvent55Expiry(
    state, actor, () => draws.shift() ?? 0.9, [sameSexCandidate, target], true,
  );

  assert.equal(result.status, 'applied', JSON.stringify(result));
  assert.equal(result.branch, 'tag13-extra-index-persons0-search-gift');
  assert.equal(result.targetPersonId, target.id);
  assert.equal(result.candidateIndex, 1);
  assert.deepEqual(result.draws.slice(0, 2), [
    { name: 'friend-candidate-index-roll', value: Math.fround(0.99) },
    { name: 'candidate-acceptance-roll', candidateId: target.id, acceptanceThreshold: Math.fround(0.1), value: Math.fround(0.05) },
  ]);
  assert.equal(result.candidateSearch.status, 'selected');
  assert.deepEqual(result.candidateSearch.candidateDraws, [
    { candidateId: target.id, acceptanceThreshold: Math.fround(0.1), chanceRoll: Math.fround(0.05) },
  ], 'same-sex candidates are skipped before the acceptance RNG call');
  assert.equal(result.relationshipAdded, true);
  assert.equal(state.nativeHistoryEvents.at(-1).eventId, 55);
});

test('event 55 cannot resolve the candidate search when the persons0 roster is absent', () => {
  const state = game();
  const actor = state.disciples[0];
  Object.assign(actor, {
    guest: true,
    par0: -1,
    fami: 2,
    nativeLevelL: 1,
    tags: [],
    friends: [],
    refriends: [],
    enemies: [],
    nativeRelationshipsKnown: true,
    nativeEnemyListKnown: true,
    sexCode: 3,
    fatherId: -1,
    motherId: -1,
    partner0: -1,
    enemy0: -1,
    childrenIds: [],
    nativeHistoryEvents: [],
    eventNum: 55,
    eventTime: 0,
  });
  state.nativeHistoryEvents = [];

  const result = gameApi.advanceNativeGuestEvent55Expiry(state, actor, () => 0.4);

  assert.equal(result.status, 'expiry-effect-unresolved');
  assert.equal(result.reason, 'event55-persons0-roster-unknown');
  assert.equal(result.candidateIndex, 0);
  assert.equal(result.candidateSearch.status, 'unknown-inputs');
  assert.deepEqual(result.draws, [{ name: 'friend-candidate-index-roll', value: Math.fround(0.4) }]);
  assert.equal(result.nextRandomDrawUnknown, true);
  assert.equal(result.relationshipCleanup.status, 'applied-known-inputs');
  assert.deepEqual(state.nativeHistoryEvents, []);
});

test('event 55 tag-9 candidate uses the strict 0.01 threshold and schedules the guest when rejected', () => {
  const state = game();
  const [actor, target, creator] = state.disciples;
  for (const person of [actor, target]) {
    Object.assign(person, {
      alive: true,
      fly: false,
      isPet: false,
      leave: false,
      onevent: false,
      guest: false,
      fami: 2,
      nativeLevelL: 1,
      tags: [],
      friends: [],
      refriends: [],
      enemies: [],
      nativeRelationshipsKnown: true,
      nativeEnemyListKnown: true,
      nativeFlags: [],
      fatherId: -1,
      motherId: -1,
      partner0: -1,
      enemy0: -1,
      childrenIds: [],
      nativeHistoryEvents: [],
    });
  }
  actor.sexCode = 3;
  target.sexCode = 4;
  Object.assign(actor, {
    guest: true,
    par0: creator.id,
    fami: 3,
    friends: [],
    eventNum: 55,
    eventTime: 0,
  });
  Object.assign(target, { fami: 1, tags: [9] });
  const draws = [0.4, 0.01];

  const result = gameApi.advanceNativeGuestEvent55Expiry(state, actor, () => draws.shift() ?? 0.9, [target]);

  assert.equal(result.status, 'native-no-candidate');
  assert.equal(result.branch, 'empty-friend-persons0-search');
  assert.equal(result.candidateSearch.status, 'no-candidate');
  assert.deepEqual(result.candidateSearch.candidateDraws, [
    { candidateId: target.id, acceptanceThreshold: Math.fround(0.01), chanceRoll: Math.fround(0.01) },
  ]);
  assert.equal(result.draws[1].acceptanceThreshold, Math.fround(0.01));
  assert.equal(result.guestEventFollowup.scheduled, true);
  assert.equal(actor.eventNum, result.guestEventFollowup.eventNum);
  assert.equal(actor.eventTime, result.guestEventFollowup.eventTime);
  assert.deepEqual(state.nativeHistoryEvents, []);
});

test('advanceSeason dispatches event 55 with its xun-start persons0 candidate roster', () => {
  const state = game();
  state.disciples.forEach((person, index) => {
    // This scenario represents a dense imported live-person prefix. The stock
    // demo uses IDs 1..4, which must remain order-unknown for native dictionaries.
    person.id = index;
    if (Array.isArray(person.nativeAppearance)) person.nativeAppearance[0] = index;
    Object.assign(person, {
      alive: true,
      fly: false,
      isPet: false,
      leave: false,
      onevent: false,
      guest: false,
      fami: 0,
      tags: [],
      sexCode: index === 0 ? 3 : 4,
    });
  });
  const importedPersonIdsInOrder = state.disciples.map(({ id }) => id);
  state.nextDiscipleId = state.disciples.length;
  const source = state.disciples[0];
  const guest = createNativeAddayGuest(state, source, () => 0).person;
  state.disciples.forEach((person) => { person.age = 17; });
  Object.assign(guest, {
    age: 17,
    alive: true,
    fly: false,
    isPet: false,
    leave: false,
    onevent: false,
    guest: true,
    fami: 2,
    par0: source.id,
    sexCode: 4,
    nativeLevelL: 1,
    tags: [],
    friends: [],
    refriends: [],
    enemies: [],
    nativeRelationshipsKnown: true,
    nativeEnemyListKnown: true,
    nativeFlags: [],
    fatherId: -1,
    motherId: -1,
    partner0: -1,
    enemy0: -1,
    childrenIds: [],
    nativeHistoryEvents: [],
    eventNum: 55,
    eventTime: 1,
  });
  state.disciples.push(guest);
  state.nativeImportMetadata = {
    sourceBuild: '1.368',
    nativePostLoadCreatedPersonIds: [guest.id],
    persons0OrderProvenance: {
      status: 'proven',
      build: '1.368/4',
      reason: 'dense-zero-based-live-person-ids-skip-load-repair',
      importedPersonIdsInOrder,
    },
  };

  const result = advanceSeason(state, () => 0.4);

  const expiry = [...result.nativeGuestKnownNoopEventExpirations, ...result.nativeGuestUnresolvedEventExpirations]
    .find((entry) => entry.personId === guest.id);
  assert.ok(expiry, JSON.stringify({ known: result.nativeGuestKnownNoopEventExpirations, unresolved: result.nativeGuestUnresolvedEventExpirations, guest }));
  assert.equal(expiry.status, 'native-no-candidate', JSON.stringify(expiry));
  assert.equal(expiry.eventTime, 0);
  assert.match(expiry.guestEventFollowup.status, /^scheduled-/);
  assert.equal(guest.eventNum, expiry.guestEventFollowup.eventNum);
  assert.equal(guest.eventTime, expiry.guestEventFollowup.eventTime);
  assert.equal(expiry.candidateSearch.nativeDictionaryOrderParityKnown, true);
  assert.equal(expiry.candidateSearch.candidateOrder, 'native-dictionary-entry-slot-order');
  assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 55), false,
    'event 55 writes no sect history on this no-candidate route');
  assert.equal(isValidGameSave(state), true);
});

test('advanceSeason carries sparse-load persons0 order proof into event 55 scanning', () => {
  const state = game();
  const [actor, firstCandidate, secondCandidate] = state.disciples;
  Object.assign(actor, {
    id: 0,
    age: 17,
    alive: true,
    fly: false,
    isPet: false,
    leave: false,
    onevent: false,
    guest: true,
    fami: 2,
    par0: 2,
    sexCode: 3,
    nativeLevelL: 1,
    tags: [],
    friends: [],
    refriends: [],
    enemies: [],
    nativeRelationshipsKnown: true,
    nativePartnerKnown: true,
    nativePartner0Known: true,
    nativePar0Known: true,
    nativeEnemy0Known: true,
    nativeEnemyListKnown: true,
    nativeConstructorListsKnown: true,
    nativeFlags: [],
    fatherId: -1,
    motherId: -1,
    partner0: -1,
    enemy0: -1,
    childrenIds: [],
    eventNum: 55,
    eventTime: 1,
    nativeHistoryEvents: [],
  });
  Object.assign(firstCandidate, {
    id: 2,
    age: 17,
    alive: true,
    fly: false,
    isPet: false,
    leave: false,
    onevent: false,
    guest: false,
    fami: 2,
    sexCode: 4,
    nativeLevelL: 1,
    tags: [9],
    friends: [],
    refriends: [],
    enemies: [],
    nativeRelationshipsKnown: true,
    nativePartnerKnown: true,
    nativePartner0Known: true,
    nativePar0Known: true,
    nativeEnemy0Known: true,
    nativeEnemyListKnown: true,
    nativeConstructorListsKnown: true,
    nativeFlags: [],
    fatherId: -1,
    motherId: -1,
    partner0: -1,
    enemy0: -1,
    childrenIds: [],
    nativeHistoryEvents: [],
  });
  Object.assign(secondCandidate, {
    id: 4,
    age: 17,
    alive: true,
    fly: false,
    isPet: false,
    leave: false,
    onevent: false,
    guest: false,
    fami: 2,
    sexCode: 4,
    nativeLevelL: 1,
    tags: [0],
    friends: [],
    refriends: [],
    enemies: [],
    nativeRelationshipsKnown: true,
    nativePartnerKnown: true,
    nativePartner0Known: true,
    nativePar0Known: true,
    nativeEnemy0Known: true,
    nativeEnemyListKnown: true,
    nativeConstructorListsKnown: true,
    nativeFlags: [],
    fatherId: -1,
    motherId: -1,
    partner0: -1,
    enemy0: -1,
    childrenIds: [],
    nativeHistoryEvents: [],
    equipmentIds: Array(NATIVE_EQUIPMENT_SLOT_COUNT).fill(null),
    nativeEquipmentSlotsKnown: Array(NATIVE_EQUIPMENT_SLOT_COUNT).fill(true),
  });
  for (const person of [actor, firstCandidate, secondCandidate]) {
    if (Array.isArray(person.nativeAppearance)) person.nativeAppearance[0] = person.id;
  }
  state.disciples = [actor, firstCandidate, secondCandidate];
  state.nextDiscipleId = 5;
  state.nativeImportMetadata = {
    sourceBuild: '1.368',
    persons0OrderProvenance: {
      status: 'unknown', build: '1.368/4', reason: 'person-ids-not-dense-zero-based',
    },
    nativeLoadRepairPlan: {
      status: 'pending',
      build: '1.368/4',
      allSourceRowsLive: true,
      sourcePersonIdsInOrder: [0, 2, 4],
      maxExistingPersonId: 4,
      missingTargetIds: [1, 3],
      creatorIdsInOrder: [3, 5],
      expectedDictionaryIdsInOrder: [0, 2, 4, 1, 3],
    },
  };

  const repaired = applyNativeLoadRepairs(
    state,
    createNativeUnityRandom([11111103, 68888889, 29999997, 88888887]),
  );
  assert.equal(repaired.status, 'applied-partial');
  assert.deepEqual(repaired.game.disciples.map(({ id }) => id), [0, 2, 4, 1, 3]);

  const result = advanceSeason(repaired.game, () => 0.4);
  const expiry = result.nativeGuestEvent55Resolutions.find(({ personId }) => personId === 0);

  assert.equal(expiry?.status, 'applied', JSON.stringify(expiry));
  assert.equal(expiry?.targetPersonId, secondCandidate.id);
  assert.equal(expiry?.candidateSearch?.candidateOrder, 'native-dictionary-entry-slot-order');
  assert.equal(expiry?.candidateSearch?.nativeDictionaryOrderParityKnown, true);
  assert.deepEqual(expiry?.candidateSearch?.candidateDraws, [
    { candidateId: firstCandidate.id, acceptanceThreshold: Math.fround(0.01), chanceRoll: Math.fround(0.4) },
    { candidateId: secondCandidate.id, acceptanceThreshold: Math.fround(0.5), chanceRoll: Math.fround(0.4) },
  ]);
  assert.equal(repaired.game.nativeHistoryEvents.at(-1)?.eventId, 55);
  assert.equal(isValidGameSave(repaired.game), true);
});

test('event 56 can write rescue event 137 and re-enter the family-7 guest selector', () => {
  const { state, actor, target, rescuer } = guestEvent56Fixture(7);
  target.refriends = [rescuer.id];
  const draws = [0, 0.1, 0.95, 0.5];

  const result = gameApi.advanceNativeGuestEvent56Expiry(state, actor, () => draws.shift());

  assert.equal(result.status, 'applied');
  assert.equal(result.branch, 'rescued-event-137');
  assert.equal(result.rescuerId, rescuer.id);
  assert.deepEqual(state.nativeHistoryEvents.at(-1).payload, [137, target.id, 7, actor.id, rescuer.id]);
  assert.deepEqual(target.nativeHistoryEvents.at(-1).payload, [137, target.id, 7, actor.id, rescuer.id]);
  assert.equal(actor.enemies.includes(target.id), true, 'the rescue route returns before injury and setenemy effects');
  assert.equal(target.attack, 40);
  assert.equal(actor.eventNum, 0);
  assert.equal(actor.eventTime, 3780);
  assert.deepEqual(draws, []);
});

test('event 56 family-four compensation writes event 172 and credits the native money ledger', () => {
  const { state, actor, target } = guestEvent56Fixture(4);
  target.refriends = [];
  const draws = [0, 0.05, 0.5, 0.99, 0.5];

  const result = gameApi.advanceNativeGuestEvent56Expiry(state, actor, () => draws.shift());

  assert.equal(result.status, 'applied');
  assert.equal(result.branch, 'compensated-event-172');
  assert.equal(result.compensationAmount, 100);
  assert.equal(state.nativeFloats.money, 200);
  assert.equal(state.resources.stones, 200);
  assert.deepEqual(state.nativeHistoryEvents.at(-1).payload, [172, target.id, 4, actor.id, 100, 0]);
  assert.equal(state.nativeHistoryEvents.at(-1).compensationAmount, 100);
  assert.equal(target.attack, 1);
  assert.deepEqual(draws, []);
});

test('event 56 family six remains inside the compensation gate', () => {
  const { state, actor, target } = guestEvent56Fixture(6);
  target.refriends = [];
  const draws = [0, 0.05, 0.5, 0.99, 0.5];

  const result = gameApi.advanceNativeGuestEvent56Expiry(state, actor, () => draws.shift());

  assert.equal(result.status, 'applied');
  assert.equal(result.branch, 'compensated-event-172');
  assert.equal(result.compensationAmount, 100);
  assert.deepEqual(state.nativeHistoryEvents.at(-1).payload, [172, target.id, 6, actor.id, 100, 0]);
  assert.equal(state.nativeFloats.money, 200);
  assert.equal(target.attack, 1);
  assert.deepEqual(draws, []);
});

test('event 56 family seven skips the compensation draw and keeps the event-56 injury branch', () => {
  const { state, actor, target } = guestEvent56Fixture(7);
  target.refriends = [];
  const draws = [0, 0.05, 0.5, 0.99, 0];

  const result = gameApi.advanceNativeGuestEvent56Expiry(state, actor, () => draws.shift());

  assert.equal(result.status, 'applied');
  assert.equal(result.branch, 'injured-event-56');
  assert.equal(result.compensationRoll, null);
  assert.equal(result.compensationAmount, 0);
  assert.equal(state.nativeHistoryEvents.at(-1).eventId, 56);
  assert.deepEqual(state.nativeHistoryEvents.at(-1).payload, [56, target.id, 7, actor.id]);
  assert.equal(target.attack, 1);
  assert.deepEqual(target.enemies, [actor.id]);
  assert.equal(result.guestEventFollowup.selectorRoll, Math.fround(0.05));
  assert.deepEqual(draws, [0.99, 0], 'fami 7 skips both the compensation gate and amount draws');
});

test('event 56 leaves required relationship state unresolved without history or injury', () => {
  const { state, actor, target } = guestEvent56Fixture(4);
  target.refriends = undefined;
  const result = gameApi.advanceNativeGuestEvent56Expiry(state, actor, () => 0.5);

  assert.equal(result.status, 'expiry-effect-unresolved');
  assert.equal(result.reason, 'event56-selected-enemy-refriends-unknown');
  assert.equal(target.attack, 40);
  assert.deepEqual(state.nativeHistoryEvents, []);
  assert.equal(actor.enemies.includes(target.id), true);
});

test('unresolved root.guestevent timers count down only on guests and stop at a visible unknown expiry', () => {
  const state = game();
  const source = state.disciples[0];
  const guest = createNativeAddayGuest(state, source, () => 0).person;
  for (const person of state.disciples) person.age = 17;
  guest.age = 17;
  Object.assign(guest, { eventNum: 54, eventTime: 2 });
  Object.assign(source, { eventNum: 54, eventTime: 2 });
  state.disciples.push(guest);

  let result = advanceSeason(state, () => 0.99);
  assert.equal(guest.eventTime, 1);
  assert.equal(source.eventTime, 2, 'generic guest followups must not affect ordinary disciples');
  assert.deepEqual(result.nativeGuestUnresolvedEventExpirations, []);

  result = advanceSeason(state, () => 0.99);
  assert.equal(guest.eventTime, 0);
  assert.equal(guest.eventNum, 54, 'the native event number remains available for the detail panel and save');
  assert.deepEqual(result.nativeGuestUnresolvedEventExpirations, [{
    personId: guest.id,
    eventNum: 54,
    eventTime: 0,
    status: 'expiry-effect-unresolved',
  }]);
  assert.equal(source.eventTime, 2);
  assert.equal(isValidGameSave(state), true);
});

test('event 34 reports native early-return gates and leaves other event-34 expiries unresolved', () => {
  const state = game();
  const source = state.disciples[0];
  source.age = 20;
  const guests = [
    { nativeLevelL: 1, tags: [1] },
    { nativeLevelL: 2, tags: [14] },
    { nativeLevelL: 2, tags: [1] },
  ].map((fields) => {
    const guest = createNativeAddayGuest(state, source, () => 0).person;
    Object.assign(guest, { age: 17, eventNum: 34, eventTime: 1, ...fields });
    state.disciples.push(guest);
    return guest;
  });
  // The constructor knows these new lists are empty; this scenario specifically
  // exercises an imported guest whose relationship collections are unresolved.
  guests[2].nativeConstructorListsKnown = false;
  for (const person of state.disciples) person.age = 17;

  const result = advanceSeason(state, () => 0.99);

  assert.deepEqual(result.nativeGuestKnownNoopEventExpirations, guests.slice(0, 2).map((guest) => ({
    personId: guest.id,
    eventNum: 34,
    eventTime: 0,
    status: 'native-noop-known-gate',
  })));
  assert.deepEqual(result.nativeGuestUnresolvedEventExpirations, [{
    personId: guests[2].id,
    eventNum: 34,
    eventTime: 0,
    status: 'expiry-effect-unresolved',
    relationshipCleanup: {
      status: 'unknown-inputs',
      reason: 'source-relationship-inputs-unknown',
    },
  }]);
  assert.ok(guests.every((guest) => guest.eventTime === 0 && guest.eventNum === 34));
  assert.equal(isValidGameSave(state), true);
});

test('event 34 resolves a known reciprocal refriend into a saved proposal and applies event 35', () => {
  const { state, source, candidate } = prepareEvent34KnownScenario();
  candidate.fami = source.fami;
  source.alive = false;
  source.leave = true;
  // Let the expiring guest resolve before this roster reaches the candidate's
  // own adday clearfriends pass, which removes dead friend IDs in native order.
  state.disciples = [source, ...state.disciples.filter((person) => person !== source)];
  source.nativeOnChange = false;
  candidate.nativeOnChange = false;
  const sourceFeel = source.feel;
  const candidateFeel = candidate.feel;
  const gear = addNativeSoulTestGear(state, source, { effects: Array(NATIVE_EQUIPMENT_EFFECT_LENGTH).fill(0) });
  gear.nativeOwner = -1;
  gear.nativeOwnerKnown = true;

  const result = advanceSeason(state, () => 0.99);

  assert.equal(result.nativeGuestRelationshipProposalEvents.length, 1);
  assert.deepEqual(result.nativeGuestRelationshipProposalEvents[0].candidateResolution, {
    status: 'proposal-pending',
    route: 'refriends',
    sourceId: source.id,
    candidateId: candidate.id,
    sourceRelationshipUpdated: true,
    candidateRelationshipUpdated: true,
    // Unity Range(min, max) computes min*r + max*(1-r); with max=0.99
    // and the injected r=0.99 this lands near 0.0099, not 0.9801.
    selectionRoll: Math.fround(Math.fround(0.99) * Math.fround(Math.fround(1) - Math.fround(0.99))),
    selectedIndex: 0,
  });
  assert.deepEqual(state.pendingNativeGuestRelationshipProposals, [{
    eventId: 34, sourceId: source.id, candidateId: candidate.id, nativePromptOrder: 1,
  }]);
  assert.equal(source.onevent, true);
  assert.equal(candidate.onevent, true);
  assert.deepEqual(source.friends, [candidate.id]);
  assert.deepEqual(candidate.friends, [source.id]);
  assert.equal(isValidGameSave(state), true, 'a pending event-34 proposal survives save validation');

  source.nativeOnChange = false;
  candidate.nativeOnChange = false;
  const resolution = resolveNativeGuestRelationshipProposal(
    state, 'accept', withExplicitTestIntegerRange(() => 0.99),
  );

  assert.equal(resolution.status, 'accepted');
  assert.deepEqual(Object.keys(resolution.weddingEffects), ['resident'], 'event 35 runs wedding once on temp[1]');
  assert.equal(source.partner0, -1, 'event 35 changes person.partner, not the separate _partner0 field');
  assert.equal(candidate.partner0, -1);
  assert.equal(source.partnerId, candidate.id);
  assert.equal(candidate.partnerId, source.id);
  assert.equal(source.feel, sourceFeel + 10);
  assert.equal(candidate.feel, candidateFeel + 10);
  assert.equal(source.onevent, false);
  assert.equal(candidate.onevent, false);
  assert.equal(source.alive, true);
  assert.equal(source.guest, false);
  assert.equal(source.leave, false);
  assert.equal(source.nativeOnChange, true, 'event-35 setters mark the joining person changed');
  assert.equal(candidate.nativeOnChange, true, 'setpartner and set_feel mark the resident changed');
  assert.equal(gear.nativeOwner, source.id);
  assert.equal(gear.nativeOwnerKnown, true);
  assert.equal(resolution.itemToHome.status, 'applied');
  assert.equal(resolution.itemToHome.effectRefresh.equipment.status, 'applied');
  assert.equal(resolution.event37PersonalHistory, 'applied');
  assert.deepEqual(state.pendingNativeGuestRelationshipProposals, []);
  assert.deepEqual(state.nativeHistoryEvents.at(-1), {
    eventId: 35,
    relatedPersonId: candidate.id,
    payload: [35, candidate.id, source.id],
    season: currentSeasonLabel(state),
  });
  assert.deepEqual(candidate.nativeHistoryEvents.at(-1), {
    eventId: 35,
    payloadOffset: 1,
    payload: [35, source.id],
    nativeInputPayload: [0, 35, source.id],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: currentSeasonLabel(state),
  });
  assert.deepEqual(source.nativeHistoryEvents.at(-1), {
    eventId: 37,
    payloadOffset: 1,
    payload: [37, source.age, candidate.id],
    nativeInputPayload: [0, 37, source.age, candidate.id],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: currentSeasonLabel(state),
  });
  assert.equal(isValidGameSave(state), true);
});

test('event 34 rejects malformed refriend Float Range results without creating a proposal', () => {
  const { state, source, candidate } = prepareIsolatedEvent34ExpiryScenario('refriends');
  candidate.guest = true;
  candidate.eventNum = 0;
  candidate.eventTime = 0;
  let selectionRangeCalls = 0;
  const rng = Object.assign(() => 0.99, {
    rangeFloat(minInclusive, maxInclusive) {
      if (minInclusive === 0 && Math.abs(maxInclusive - Math.fround(0.99)) < 1e-6) {
        selectionRangeCalls += 1;
        return '0';
      }
      const sample = Math.fround(0.99);
      return Math.fround(
        Math.fround(Math.fround(minInclusive) * sample)
        + Math.fround(Math.fround(maxInclusive) * Math.fround(1 - sample)),
      );
    },
  });

  const result = advanceSeason(state, rng);
  const expiry = [
    ...result.nativeGuestUnresolvedEventExpirations,
    ...result.nativeGuestKnownNoopEventExpirations,
    ...result.nativeGuestRelationshipProposalEvents,
  ].find(({ personId }) => personId === source.id);

  assert.equal(selectionRangeCalls, 1, 'the nonempty-refriends route selects exactly once through Float Range');
  assert.equal(expiry?.candidateResolution?.status, 'unknown-inputs');
  assert.equal(expiry?.candidateResolution?.reason, 'refriend-selection-rng');
  assert.equal(expiry?.candidateResolution?.invalidRandomValue, '0');
  assert.equal(expiry?.candidateResolution?.randomSampleReason, 'random-range-value-out-of-range');
  assert.equal(result.nativeGuestRelationshipProposalEvents.some(({ personId }) => personId === source.id), false);
  assert.equal(state.pendingNativeGuestRelationshipProposals.some(({ sourceId }) => sourceId === source.id), false);
  assert.equal(source.onevent, false);
  assert.deepEqual(source.friends, []);
  assert.deepEqual(candidate.friends, [source.id]);
});

test('event 34 rejects malformed persons0 Random.value results before candidate selection', () => {
  const { state, source, candidate } = prepareIsolatedEvent34ExpiryScenario('fallback');
  let rawDraws = 0;
  const rng = () => {
    rawDraws += 1;
    return rawDraws === 19 ? '0' : 0.99;
  };

  const result = advanceSeason(state, rng);
  const expiry = [
    ...result.nativeGuestUnresolvedEventExpirations,
    ...result.nativeGuestKnownNoopEventExpirations,
    ...result.nativeGuestRelationshipProposalEvents,
  ].find(({ personId }) => personId === source.id);

  assert.ok(rawDraws >= 19, 'the reached persons0 chance gate consumes its malformed sample');
  assert.equal(expiry?.candidateResolution?.status, 'unknown-inputs');
  assert.equal(expiry?.candidateResolution?.reason, 'candidate-rng-unknown');
  assert.equal(expiry?.candidateResolution?.invalidRandomValue, '0');
  assert.equal(expiry?.candidateResolution?.randomSampleReason, 'random-value-out-of-range');
  assert.deepEqual(expiry?.candidateResolution?.randomDraws, []);
  assert.equal(result.nativeGuestRelationshipProposalEvents.some(({ personId }) => personId === source.id), false);
  assert.equal(state.pendingNativeGuestRelationshipProposals.some(({ sourceId }) => sourceId === source.id), false);
  assert.equal(source.onevent, false);
  assert.deepEqual(source.friends, []);
});

test('event 34 refriend selection reads partnerId and falls back when only that field says partnered', () => {
  const { state, source, candidate } = prepareEvent34KnownScenario();
  candidate.partnerId = source.id;
  candidate.partner0 = -1;

  const result = advanceSeason(state, () => 0.99);
  const expiry = [...result.nativeGuestKnownNoopEventExpirations, ...result.nativeGuestUnresolvedEventExpirations]
    .find((entry) => entry.personId === source.id);

  assert.ok(expiry);
  assert.equal(expiry.candidateResolution.status, 'no-candidate');
  assert.equal(expiry.candidateResolution.route, 'persons0-fallback');
  assert.equal(result.nativeGuestRelationshipProposalEvents.length, 0);
  assert.deepEqual(state.pendingNativeGuestRelationshipProposals, []);
});

test('event 34 persons0 fallback filters by partnerId before drawing chance', () => {
  const { state, source, candidate } = prepareEvent34KnownScenario();
  candidate.partnerId = source.id;
  candidate.partner0 = -1;
  candidate.friends = [];
  for (const person of state.disciples) {
    if (person.id !== source.id && person.id !== candidate.id) {
      person.nativeLevelL = 7;
    }
  }

  const result = advanceSeason(state, () => 0);
  const expiry = [...result.nativeGuestKnownNoopEventExpirations, ...result.nativeGuestUnresolvedEventExpirations]
    .find((entry) => entry.personId === source.id);

  assert.ok(expiry);
  assert.equal(expiry.candidateResolution.status, 'no-candidate');
  assert.deepEqual(expiry.candidateResolution.randomDraws, [], 'partnered candidates are filtered before the chance draw');
  assert.equal(result.nativeGuestRelationshipProposalEvents.length, 0);
});

test('event 34 post-draw partner gate reads source.partnerId', () => {
  const { state, source, candidate } = prepareEvent34KnownScenario();
  source.partnerId = source.id;
  source.partner0 = -1;
  candidate.partnerId = null;

  const result = advanceSeason(state, () => 0.99);
  const expiry = [...result.nativeGuestKnownNoopEventExpirations, ...result.nativeGuestUnresolvedEventExpirations]
    .find((entry) => entry.personId === source.id);

  assert.ok(expiry);
  assert.equal(expiry.candidateResolution.status, 'terminal-rejection');
  assert.equal(expiry.candidateResolution.reason, 'already-partnered');
  assert.equal(result.nativeGuestRelationshipProposalEvents.length, 0);
});

test('event 34 does not treat partner0 as the source or candidate spouse gate', () => {
  const { state, source, candidate } = prepareEvent34KnownScenario();
  source.partner0 = 98;
  candidate.partner0 = 99;
  source.partnerId = null;
  candidate.partnerId = null;

  const result = advanceSeason(state, () => 0.99);

  assert.equal(result.nativeGuestRelationshipProposalEvents.length, 1);
  assert.equal(result.nativeGuestRelationshipProposalEvents[0].candidateResolution.status, 'proposal-pending');
  assert.equal(result.nativeGuestRelationshipProposalEvents[0].candidateResolution.candidateId, candidate.id);
  assert.deepEqual(state.pendingNativeGuestRelationshipProposals.map(({ eventId, sourceId, candidateId }) => ({ eventId, sourceId, candidateId })), [
    { eventId: 34, sourceId: source.id, candidateId: candidate.id },
  ]);
});

test('event 34 setfriends0 path does not require partner0 when partnerId and relation inputs are known', () => {
  const { state, source, candidate } = prepareEvent34KnownScenario();
  source.partner0 = undefined;
  candidate.partner0 = undefined;

  const result = advanceSeason(state, () => 0.99);

  assert.equal(result.nativeGuestRelationshipProposalEvents.length, 1);
  assert.equal(result.nativeGuestRelationshipProposalEvents[0].candidateResolution.status, 'proposal-pending');
  assert.equal(result.nativeGuestRelationshipProposalEvents[0].candidateResolution.candidateId, candidate.id);
});

test('event 34 sends a same-sex refriend to its persons0 fallback even when family codes differ', () => {
  const { state, source, candidate } = prepareEvent34KnownScenario();
  const other = state.disciples.find((person) => person.id !== source.id && person.id !== candidate.id);
  source.sexCode = 4;
  source.fami = 1;
  source.nativeLevelL = 2;
  candidate.sexCode = 4;
  candidate.fami = 2;
  candidate.nativeLevelL = 1;
  candidate.friends = [source.id];
  other.nativeLevelL = 7;
  source.refriends = [candidate.id];
  source.eventNum = 34;
  source.eventTime = 1;

  const result = advanceSeason(state, () => 0.99);
  const expiry = [...result.nativeGuestKnownNoopEventExpirations, ...result.nativeGuestUnresolvedEventExpirations]
    .find((entry) => entry.personId === source.id);

  assert.ok(expiry);
  assert.equal(expiry.status, 'native-no-candidate');
  assert.equal(expiry.candidateResolution.status, 'no-candidate');
  assert.equal(result.nativeGuestRelationshipProposalEvents.length, 0);
  assert.deepEqual(state.pendingNativeGuestRelationshipProposals, []);
});

test('event 36 refusal applies the mapped feel loss and guestevent selector', () => {
  const { state, source, candidate } = prepareEvent34KnownScenario();
  source.fami = 7;
  source.onevent = true;
  source.alive = false;
  source.nativeOnChange = false;
  candidate.onevent = true;
  candidate.nativeOnChange = false;
  const candidateFeel = candidate.feel;
  state.pendingNativeGuestRelationshipProposals.push({
    eventId: 34, sourceId: source.id, candidateId: candidate.id,
  });

  const resolution = resolveNativeGuestRelationshipProposal(
    state, 'decline', withExplicitTestIntegerRange(() => 0.99),
  );

  assert.equal(resolution.status, 'declined');
  assert.deepEqual(resolution.payload, [36, candidate.id, source.id]);
  assert.equal(candidate.feel, candidateFeel - 5);
  assert.equal(source.alive, true, 'the event-36 callback sets temp[2] live=true');
  assert.equal(source.nativeOnChange, true, 'set_live(true) marks temp[2] changed');
  assert.equal(candidate.nativeOnChange, true, 'set_feel marks temp[1] changed');
  assert.equal(source.onevent, false);
  assert.equal(candidate.onevent, false);
  assert.equal(source.eventNum, 0, 'the mapped event-36 callback runs root.guestevent for temp[2]');
  assert.equal(source.eventTime, 7131);
  assert.match(resolution.callbackEffects, /event36 personal-history formatter and archive renderer mapped/);
  assert.deepEqual(state.pendingNativeGuestRelationshipProposals, []);
  assert.deepEqual(state.nativeHistoryEvents.at(-1), {
    eventId: 36,
    relatedPersonId: candidate.id,
    payload: [36, candidate.id, source.id],
    season: currentSeasonLabel(state),
  });
  assert.deepEqual(candidate.nativeHistoryEvents.at(-1), {
    eventId: 36,
    payloadOffset: 1,
    payload: [36, source.id],
    nativeInputPayload: [0, 36, source.id],
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: currentSeasonLabel(state),
  });
  assert.equal(isValidGameSave(state), true);
});

test('event 78 acceptance applies the mapped partnership, intake, and personal/sect histories', () => {
  const state = game();
  const [source, candidate] = state.disciples;
  const gear = addNativeSoulTestGear(state, candidate, {
    effects: Array(NATIVE_EQUIPMENT_EFFECT_LENGTH).fill(0),
  });
  gear.nativeOwner = -1;
  gear.nativeOwnerKnown = true;
  const sourceFeel = source.feel;
  const candidateFeel = candidate.feel;
  source.onevent = true;
  candidate.onevent = true;
  source.nativeOnChange = false;
  candidate.nativeOnChange = false;
  candidate.guest = true;
  candidate.leave = true;
  candidate.alive = false;
  state.pendingNativeRelationshipProposals.push({
    eventId: 78, sourceId: source.id, familyCode: 1, candidateId: candidate.id,
  });
  assert.equal(isValidGameSave(state), true, 'event 78 decisions survive save validation');

  const result = resolveNativeRelationshipProposal(state, 'accept');

  assert.equal(result.ok, true);
  assert.equal(result.status, 'accepted');
  assert.equal(result.eventId, 78);
  assert.equal(gear.nativeOwner, candidate.id);
  assert.equal(gear.nativeOwnerKnown, true);
  assert.equal(result.itemToHome.status, 'applied');
  assert.equal(result.itemToHome.complete, true);
  assert.equal(result.itemToHome.effectRefresh.equipment.status, 'applied');
  assert.deepEqual(result.payload, [78, source.id, 1, candidate.id]);
  assert.deepEqual(Object.keys(result.weddingEffects), ['source'], 'event 78 runs wedding once on temp[1]');
  assert.equal(source.partner0, -1, 'event 78 changes person.partner, not the separate _partner0 field');
  assert.equal(candidate.partner0, -1);
  assert.equal(source.partnerId, candidate.id);
  assert.equal(candidate.partnerId, source.id);
  assert.equal(candidate.alive, true);
  assert.equal(candidate.guest, false);
  assert.equal(candidate.leave, false);
  assert.equal(source.nativeOnChange, true, 'setpartner and set_feel mark the source changed');
  assert.equal(candidate.nativeOnChange, true, 'event-78 state setters mark the moved person changed');
  assert.equal(source.feel, sourceFeel + 10);
  assert.equal(candidate.feel, candidateFeel + 10);
  assert.equal(source.onevent, false);
  assert.equal(candidate.onevent, false);
  assert.deepEqual(state.pendingNativeRelationshipProposals, []);
  assert.deepEqual(state.nativeHistoryEvents.at(-1), {
    eventId: 78, relatedPersonId: source.id,
    payload: [78, source.id, 1, candidate.id], season: currentSeasonLabel(state),
  });
  assert.deepEqual(source.nativeHistoryEvents.at(-1).payload, [78, 1, candidate.id]);
  assert.deepEqual(candidate.nativeHistoryEvents.at(-1).payload, [80, candidate.age, source.id]);
  assert.equal(isValidGameSave(state), true);
});

test('event 79 refusal lowers both feelings, clears both flags, and does not create partners', () => {
  const state = game();
  const [source, candidate] = state.disciples;
  const sourceFeel = source.feel;
  const candidateFeel = candidate.feel;
  source.onevent = true;
  candidate.onevent = true;
  source.nativeOnChange = false;
  candidate.nativeOnChange = false;
  state.pendingNativeRelationshipProposals.push({
    eventId: 78, sourceId: source.id, familyCode: -1, candidateId: candidate.id,
  });
  assert.equal(isValidGameSave(state), true, 'native guest family sentinel -1 is valid');

  const result = resolveNativeRelationshipProposal(state, 'decline');

  assert.equal(result.ok, true);
  assert.equal(result.status, 'declined');
  assert.equal(result.eventId, 79);
  assert.deepEqual(result.payload, [79, source.id, -1, candidate.id]);
  assert.equal(source.feel, sourceFeel - 5);
  assert.equal(candidate.feel, candidateFeel - 5);
  assert.equal(source.nativeOnChange, true, 'set_feel marks the source changed');
  assert.equal(candidate.nativeOnChange, true, 'set_feel marks the candidate changed');
  assert.equal(source.partner0, -1);
  assert.equal(candidate.partner0, -1);
  assert.equal(source.onevent, false);
  assert.equal(candidate.onevent, false);
  assert.deepEqual(state.nativeHistoryEvents.at(-1).payload, [79, source.id, -1, candidate.id]);
  assert.deepEqual(source.nativeHistoryEvents.at(-1).payload, [79, -1, candidate.id]);
  assert.equal(candidate.nativeHistoryEvents.length, 0);
  assert.equal(isValidGameSave(state), true);
});

test('event 145 acceptance forms the pair, writes both histories, and runs wedding in participant order', () => {
  const state = game();
  const [source, candidate] = state.disciples;
  const sourceFeel = source.feel;
  const candidateFeel = candidate.feel;
  source.onevent = true;
  candidate.onevent = true;
  source.nativeOnChange = false;
  candidate.nativeOnChange = false;
  state.pendingNativeRelationshipProposals.push({
    eventId: 145, sourceId: source.id, candidateId: candidate.id,
  });
  assert.equal(isValidGameSave(state), true, 'event 145 decisions survive save validation');

  const result = resolveNativeRelationshipProposal(
    state, 'accept', withExplicitTestIntegerRange(() => 0.9),
  );

  assert.equal(result.ok, true);
  assert.equal(result.eventId, 145);
  assert.deepEqual(result.payload, [145, source.id, candidate.id]);
  assert.equal(source.partner0, -1, 'event 145 changes person.partner, not the separate _partner0 field');
  assert.equal(candidate.partner0, -1);
  assert.equal(source.partnerId, candidate.id);
  assert.equal(candidate.partnerId, source.id);
  assert.equal(source.nativePartnerKnown, true);
  assert.equal(candidate.nativePartnerKnown, true);
  assert.equal(source.feel, sourceFeel + 10);
  assert.equal(candidate.feel, candidateFeel + 10);
  assert.equal(source.nativeOnChange, true, 'setpartner and set_feel mark the source changed');
  assert.equal(candidate.nativeOnChange, true, 'setpartner and set_feel mark the candidate changed');
  assert.equal(source.onevent, false);
  assert.equal(candidate.onevent, false);
  assert.deepEqual(source.nativeHistoryEvents.at(-1).payload, [145, source.id, candidate.id]);
  assert.deepEqual(candidate.nativeHistoryEvents.at(-1).payload, [145, source.id, candidate.id]);
  assert.deepEqual(state.nativeHistoryEvents.at(-1).payload, [145, source.id, candidate.id]);
  assert.deepEqual(state.pendingNativeRelationshipProposals, []);
  assert.equal(isValidGameSave(state), true);
});

test('event 81 and event 113 entry gates keep explicitly unknown source ages unresolved', () => {
  for (const eventId of [81, 113]) {
    const state = game();
    const source = state.disciples[0];
    source.age = 30;
    source.nativeAgeKnown = false;
    source.onevent = false;
    source.leave = false;
    let calls = 0;

    const result = eventId === 81
      ? gameApi.advanceNativeEvent81Proposal(state, source, state.disciples, () => { calls += 1; return 0; })
      : gameApi.advanceNativeEvent113Proposal(state, source, () => { calls += 1; return 0; });

    assert.equal(result.status, eventId === 81 ? 'unknown-event81-entry-gates' : 'unknown-event113-entry-gates');
    assert.equal(result.randomDraws, 0);
    assert.equal(calls, 0, `event ${eventId} does not consume RNG before resolving source age`);
    assert.equal(source.onevent, false);
    assert.deepEqual(state.pendingNativeRelationshipProposals, []);
  }
});

test('event 118 leaves a pair unresolved when the selected apprentice age is explicitly unknown', () => {
  const state = game();
  const [source, first, second, partner] = state.disciples;
  Object.assign(source, {
    age: 30, nativeLevelL: 1, onevent: false, leave: false, tags: [], nativeTagsKnown: true,
    nativeRelationshipsKnown: true, nativePartnerKnown: true, partnerId: partner.id,
    nativePetIdKnown: true, nativePetId: partner.id, nativeFlags: [1],
    nativeOverviewEligibilityKnown: true, apprenticeIds: [first.id, second.id],
    nativeApprenticeIdsKnown: true,
  });
  for (const [person, sexCode] of [[first, 3], [second, 4], [partner, 3]]) {
    Object.assign(person, {
      nativeOverviewEligibilityKnown: true, alive: true, isPet: false, leave: false,
      onevent: false, guest: false, fly: false, age: 18, sexCode,
      fatherId: -1, motherId: -1, nativeRelationshipsKnown: true,
      nativePartnerKnown: true, partnerId: null, nativePartner0Known: true, partner0: -1,
      tags: [], nativeTagsKnown: true, friends: [], enemies: [], nativeEnemiesKnown: true,
    });
  }
  second.tags = [13];
  second.nativeAgeKnown = false;
  const rolls = [0.99, 0.99, 0.99, 0.99, 0, 0];

  const result = gameApi.advanceNativeEvent113AfterPetGate(
    state, source, { status: 'pet-gate-miss' }, () => rolls.shift(),
  );

  assert.equal(result.status, 'unknown-event113-continuation-after-event118-gate');
  assert.equal(result.reason, 'event118-age-unknown');
  assert.equal(result.randomDraws, 6);
  assert.equal(source.onevent, false);
  assert.deepEqual(state.pendingNativeRelationshipProposals, []);
  assert.deepEqual(state.nativeHistoryEvents, []);
});

test('event 119 keeps its age gate unresolved if source age becomes unknown before the read', () => {
  const state = game();
  const source = state.disciples[0];
  Object.assign(source, {
    age: 30, nativeLevelL: 0, onevent: false, leave: false, tags: [], nativeTagsKnown: true,
    nativeRelationshipsKnown: true, nativePartnerKnown: true, partnerId: state.disciples[1].id,
    nativePetIdKnown: true, nativePetId: state.disciples[1].id, nativeFlags: [1],
    apprenticeIds: [], nativeApprenticeIdsKnown: true,
  });
  let draws = 0;

  const result = gameApi.advanceNativeEvent113AfterPetGate(
    state, source, { status: 'pet-gate-miss' }, () => {
      draws += 1;
      if (draws === 20) source.nativeAgeKnown = false;
      return 0.99;
    },
  );

  assert.equal(result.status, 'unknown-event113-continuation-after-event119-gate');
  assert.equal(result.reason, 'event119-source-age-unknown');
  assert.equal(result.randomDraws, 21);
  assert.equal(draws, 21, 'the unknown age stops before the rare-creation draw');
  assert.equal(source.onevent, false);
  assert.deepEqual(state.nativeHistoryEvents, []);
});

test('events 81 and 113 acceptance update partnerId without touching partner0', () => {
  for (const eventId of [81, 113]) {
    const state = game();
    const [source, candidate] = state.disciples;
    source.onevent = true;
    candidate.onevent = true;
    source.nativeOnChange = false;
    candidate.nativeOnChange = false;
    state.pendingNativeRelationshipProposals.push({
      eventId, sourceId: source.id, candidateId: candidate.id,
    });

    const result = resolveNativeRelationshipProposal(state, 'accept');

    assert.equal(result.status, 'accepted');
    assert.equal(source.partnerId, candidate.id);
    assert.equal(candidate.partnerId, source.id);
    assert.equal(source.nativeOnChange, true, `event ${eventId} marks the source changed`);
    assert.equal(candidate.nativeOnChange, true, `event ${eventId} marks the candidate changed`);
    assert.equal(source.partner0, -1, `event ${eventId} must leave source._partner0 unchanged`);
    assert.equal(candidate.partner0, -1, `event ${eventId} must leave candidate._partner0 unchanged`);
    if (eventId === 81) {
      assert.deepEqual(Object.keys(result.weddingEffects), ['source', 'candidate'],
        'event 81 runs both wedding calls in temp[1], temp[2] order');
    } else {
      assert.equal(Object.hasOwn(result, 'weddingEffects'), false, 'event 113 has no wedding call');
      assert.equal(isValidGameSave(state), true, 'event 113 acceptance and its paired histories remain saveable');
    }
  }
});

test('event 113 refusal writes event 114 only to the source with a captured native year', () => {
  const state = game();
  state.nativeYearCache = 8;
  const [source, candidate] = state.disciples;
  const sourceFeel = source.feel;
  const candidateFeel = candidate.feel;
  const sourcePartnerId = source.partnerId;
  const candidatePartnerId = candidate.partnerId;
  const sourcePartner0 = source.partner0;
  const candidatePartner0 = candidate.partner0;
  const candidateOnevent = candidate.onevent;
  const candidateHistoryCount = candidate.nativeHistoryEvents.length;
  source.onevent = true;
  candidate.onevent = false;
  state.pendingNativeRelationshipProposals.push({
    eventId: 113, sourceId: source.id, candidateId: candidate.id,
  });

  const result = resolveNativeRelationshipProposal(state, 'decline');

  assert.equal(result.ok, true);
  assert.equal(result.status, 'declined');
  assert.equal(result.eventId, 114);
  assert.deepEqual(result.payload, [114, source.id, candidate.id]);
  assert.equal(source.feel, sourceFeel, 'refusing event 113 does not alter either person\'s feel');
  assert.equal(candidate.feel, candidateFeel);
  assert.equal(source.partnerId, sourcePartnerId);
  assert.equal(candidate.partnerId, candidatePartnerId);
  assert.equal(source.partner0, sourcePartner0);
  assert.equal(candidate.partner0, candidatePartner0);
  assert.equal(source.onevent, false);
  assert.equal(candidate.onevent, candidateOnevent, 'event 113 does not change the candidate event flag');
  assert.deepEqual(state.nativeHistoryEvents.at(-1).payload, [114, source.id, candidate.id]);
  const sourceHistory = source.nativeHistoryEvents.at(-1);
  assert.deepEqual(sourceHistory.payload, [114, source.id, candidate.id]);
  assert.equal(sourceHistory.nativeYearKnown, true);
  assert.equal(sourceHistory.nativeInputPayload[0], sourceHistory.nativeYear);
  assert.equal(candidate.nativeHistoryEvents.length, candidateHistoryCount,
    'the refusal callback writes only the source person\'s personal history');
  assert.deepEqual(state.pendingNativeRelationshipProposals, []);
  assert.equal(isValidGameSave(state), true);
});

test('event 145 wedding transfers the first eligible master item and keeps family histories saveable', () => {
  const state = game();
  const [source, candidate, master] = state.disciples;
  for (const person of [source, candidate, master]) {
    const family = person.fami;
    markCompleteNativeRelationships(person);
    person.fami = family;
  }
  source.onevent = true;
  candidate.onevent = true;
  source.nativeRelationshipsKnown = true;
  source.masterId = master.id;
  source.refriends = [candidate.id];
  master.nativeRelationshipsKnown = true;
  master.friends = [source.id];
  candidate.nativeRelationshipsKnown = true;
  candidate.masterId = -1;
  candidate.guest = true;
  candidate.fami = 4;
  candidate.refriends = [];
  state.resources.stones = 500;
  const created = gameApi.createEquipment(state, 0, 0, () => 0.5);
  assert.equal(created.ok, true);
  const item = created.item;
  item.nativeOwner = master.id;
  item.nativeOwnerKnown = true;
  master.equipmentIds[0] = item.id;
  state.pendingNativeRelationshipProposals.push({
    eventId: 145, sourceId: source.id, candidateId: candidate.id,
  });

  const result = resolveNativeRelationshipProposal(
    state, 'accept', withExplicitTestIntegerRange(() => 0.1),
  );

  assert.equal(result.ok, true);
  assert.equal(item.nativeOwner, source.id);
  assert.equal(item.onchange, true);
  assert.deepEqual(master.friends, []);
  const itemType = item.type ?? item.categoryId;
  assert.ok(master.nativeHistoryEvents.some(({ eventId, payload }) => eventId === 151
    && payload[1] === master.id && payload[2] === source.id && payload[3] === itemType && payload[4] === item.level));
  assert.ok(source.nativeHistoryEvents.some(({ eventId, payload }) => eventId === 151
    && payload[1] === master.id && payload[2] === source.id && payload[3] === itemType && payload[4] === item.level));
  assert.ok(state.nativeHistoryEvents.some(({ eventId, payload }) => eventId === 151
    && payload[1] === master.id && payload[2] === source.id && payload[3] === itemType && payload[4] === item.level));
  assert.equal(result.weddingEffects.source.refriendHistories.randomDraws, 1);
  assert.deepEqual(source.nativeHistoryEvents.at(-1).payload, [157, candidate.fami, candidate.id, source.id]);
  assert.ok(state.nativeHistoryEvents.some(({ eventId, payload }) => eventId === 157
    && payload[1] === candidate.fami && payload[2] === candidate.id && payload[3] === source.id));
  assert.equal(isValidGameSave(state), true);
});

test('event 145 wedding rejects malformed refriend RNG before writing events 157 or 159', () => {
  const makePendingMarriage = (guest) => {
    const state = game();
    const [source, candidate] = state.disciples;
    for (const person of [source, candidate]) {
      const family = person.fami;
      markCompleteNativeRelationships(person);
      person.fami = family;
    }
    source.onevent = true;
    candidate.onevent = true;
    source.nativeRelationshipsKnown = true;
    source.refriends = [candidate.id];
    candidate.nativeRelationshipsKnown = true;
    candidate.masterId = -1;
    candidate.guest = guest;
    candidate.fami = 4;
    state.pendingNativeRelationshipProposals.push({
      eventId: 145, sourceId: source.id, candidateId: candidate.id,
    });
    return { state, source, candidate };
  };

  const malformedSamples = ['0.1', null, true, -0.01, 1.0000001];
  for (const [guest, rngStage] of [
    [true, 'guest-refriend-event157'],
    [false, 'non-guest-refriend-event159'],
  ]) {
    for (const invalidSample of malformedSamples) {
      const { state, source, candidate } = makePendingMarriage(guest);
      let draws = 0;
      const result = resolveNativeRelationshipProposal(state, 'accept', () => {
        draws += 1;
        return invalidSample;
      });

      assert.equal(result.status, 'accepted', 'the primary event145 callback completes before its wedding tail');
      const refriendTail = result.weddingEffects.source.refriendHistories;
      assert.equal(refriendTail.status, 'partial-invalid-rng-value');
      assert.equal(refriendTail.rngStage, rngStage);
      assert.equal(refriendTail.invalidRandomSample, invalidSample);
      assert.equal(refriendTail.randomDraws, 1);
      assert.equal(draws, 1);
      assert.equal(source.nativeHistoryEvents.some(({ eventId }) => [157, 158, 159].includes(eventId)), false);
      assert.equal(candidate.nativeHistoryEvents.some(({ eventId }) => [157, 158, 159].includes(eventId)), false);
      assert.equal(state.nativeHistoryEvents.some(({ eventId }) => [157, 158, 159].includes(eventId)), false);
      assert.ok(source.nativeHistoryEvents.some(({ eventId }) => eventId === 145));
      assert.ok(state.nativeHistoryEvents.some(({ eventId }) => eventId === 145));
      assert.equal(isValidGameSave(state), true);
    }
  }
});

test('event 146 refusal lowers both feelings and records the refusal without wedding effects', () => {
  const state = game();
  const [source, candidate] = state.disciples;
  const sourceFeel = source.feel;
  const candidateFeel = candidate.feel;
  source.onevent = true;
  candidate.onevent = true;
  state.pendingNativeRelationshipProposals.push({
    eventId: 145, sourceId: source.id, candidateId: candidate.id,
  });
  assert.equal(isValidGameSave(state), true);

  const result = resolveNativeRelationshipProposal(state, 'decline');

  assert.equal(result.ok, true);
  assert.equal(result.eventId, 146);
  assert.deepEqual(result.payload, [146, source.id, candidate.id]);
  assert.equal(source.partner0, -1);
  assert.equal(candidate.partner0, -1);
  assert.equal(source.feel, sourceFeel - 5);
  assert.equal(candidate.feel, candidateFeel - 5);
  assert.equal(source.onevent, false);
  assert.equal(candidate.onevent, false);
  assert.deepEqual(source.nativeHistoryEvents.at(-1).payload, [146, source.id, candidate.id]);
  assert.deepEqual(candidate.nativeHistoryEvents.at(-1).payload, [146, source.id, candidate.id]);
  assert.deepEqual(state.nativeHistoryEvents.at(-1).payload, [146, source.id, candidate.id]);
  assert.deepEqual(state.pendingNativeRelationshipProposals, []);
  assert.equal(isValidGameSave(state), true);
});

test('event 78 adday trigger uses the recovered tag gate and schedules a reciprocal refriend', () => {
  const state = game();
  const [source, candidate] = state.disciples;
  for (const person of [source, candidate]) {
    const family = person.fami;
    markCompleteNativeRelationships(person);
    person.fami = family;
  }
  for (const person of [source, candidate]) {
    person.nativeRelationshipsKnown = true;
    person.nativePartnerKnown = true;
    person.partnerId = null;
    person.sexCode = person === source ? 3 : 4;
    person.childrenIds = [];
    person.enemies = [];
    person.onevent = false;
  }
  source.nativeLevelL = 2;
  source.enemy0 = -1;
  source.partner0 = -1;
  source.masterId = -1;
  source.tags = [13];
  source.friends = [candidate.id];
  source.refriends = [candidate.id];
  candidate.partner0 = -1;
  candidate.age = 15;
  candidate.masterId = -1;
  candidate.fami = 1;
  candidate.tags = [];
  candidate.guest = false;

  const rolls = [0.5, 0.05];
  const result = advanceNativeRelationshipProposalEvent78(state, source, () => rolls.shift());

  assert.equal(result.status, 'scheduled');
  assert.equal(result.proposalThreshold, 0.1);
  assert.equal(result.randomDraws, 2);
  assert.deepEqual(result.payload, [78, source.id, 1, candidate.id]);
  assert.equal(source.onevent, true);
  assert.equal(candidate.onevent, true);
  assert.deepEqual(state.pendingNativeRelationshipProposals, [{
    eventId: 78, sourceId: source.id, familyCode: 1, candidateId: candidate.id, nativePromptOrder: 1,
  }]);
  assert.equal(isValidGameSave(state), true);
});

test('event 78 rejects invalid raw Random.value samples without clamping or coercion', () => {
  const setup = (candidateFamily = 1) => {
    const state = game();
    const [source, candidate] = state.disciples;
    for (const person of [source, candidate]) {
      person.nativeRelationshipsKnown = true;
      person.nativePartnerKnown = true;
      person.partnerId = null;
      person.sexCode = person === source ? 3 : 4;
      person.childrenIds = [];
      person.enemies = [];
      person.onevent = false;
    }
    Object.assign(source, {
      nativeLevelL: 2, enemy0: -1, masterId: -1, tags: [13],
      friends: [candidate.id], refriends: [candidate.id],
    });
    Object.assign(candidate, {
      age: 18, masterId: -1, fami: candidateFamily, tags: [], guest: false,
    });
    return { state, source, candidate };
  };

  for (const invalidSample of [-0.01, 1.01, '0.1', null, true]) {
    const firstGate = setup();
    let firstDraws = 0;
    const firstResult = advanceNativeRelationshipProposalEvent78(
      firstGate.state, firstGate.source, () => { firstDraws += 1; return invalidSample; },
    );
    assert.equal(firstResult.status, 'unknown-rng-result');
    assert.equal(firstResult.reason, 'neighboring-event-gate');
    assert.equal(firstDraws, 1);
    assert.equal(firstGate.source.onevent, false);
    assert.equal(firstGate.candidate.onevent, false);
    assert.deepEqual(firstGate.state.pendingNativeRelationshipProposals, []);

    const proposalGate = setup();
    const proposalRolls = [0.5, invalidSample];
    const proposalResult = advanceNativeRelationshipProposalEvent78(
      proposalGate.state, proposalGate.source, () => proposalRolls.shift(),
    );
    assert.equal(proposalResult.status, 'unknown-rng-result');
    assert.equal(proposalResult.reason, 'relationship-proposal-gate');
    assert.equal(proposalResult.randomDraws, 2);
    assert.equal(proposalGate.source.onevent, false);
    assert.equal(proposalGate.candidate.onevent, false);
    assert.deepEqual(proposalGate.state.pendingNativeRelationshipProposals, []);

    const sideGate = setup(7);
    const sideRolls = [0, invalidSample];
    const sideResult = advanceNativeRelationshipProposalEvent78(
      sideGate.state, sideGate.source, () => sideRolls.shift(),
    );
    assert.equal(sideResult.status, 'unknown-rng-result');
    assert.equal(sideResult.reason, 'tag-7-side-event-gate');
    assert.equal(sideResult.randomDraws, 2);
    assert.equal(sideGate.source.onevent, false);
    assert.equal(sideGate.candidate.onevent, false);
    assert.deepEqual(sideGate.state.nativeHistoryEvents, []);
  }
});

test('event 78 eligibility reads partnerId and leaves partner0 independent', () => {
  const state = game();
  const [source, candidate] = state.disciples;
  for (const person of [source, candidate]) {
    person.nativeRelationshipsKnown = true;
    person.nativePartnerKnown = true;
    person.partnerId = null;
    person.sexCode = person === source ? 3 : 4;
    person.childrenIds = [];
    person.enemies = [];
    person.onevent = false;
  }
  Object.assign(source, {
    nativeLevelL: 2,
    enemy0: 0,
    partner0: -1,
    masterId: -1,
    tags: [13],
    friends: [candidate.id],
    refriends: [candidate.id],
  });
  Object.assign(candidate, {
    partner0: -1,
    age: 18,
    masterId: -1,
    fami: 1,
    tags: [],
    guest: false,
  });

  source.partnerId = candidate.id;
  let draws = 0;
  const partneredSource = advanceNativeRelationshipProposalEvent78(state, source, () => {
    draws += 1;
    return 0.05;
  });
  assert.equal(partneredSource.status, 'source-already-partnered');
  assert.equal(draws, 0);

  source.partnerId = null;
  source.partner0 = candidate.id;
  candidate.partner0 = source.id;
  const rolls = [0.5, 0.05];
  const scheduled = advanceNativeRelationshipProposalEvent78(state, source, () => rolls.shift());
  assert.equal(scheduled.status, 'scheduled', 'partner0 values do not override an unpartnered native partnerId');

  state.pendingNativeRelationshipProposals = [];
  source.onevent = false;
  candidate.onevent = false;
  candidate.partnerId = source.id;
  candidate.partner0 = -1;
  const candidateRolls = [0.5, 0.05];
  const rejectedCandidate = advanceNativeRelationshipProposalEvent78(state, source, () => candidateRolls.shift());
  assert.equal(rejectedCandidate.status, 'no-eligible-friend-candidate',
    'candidate partnerId excludes the candidate even when partner0 is -1');

  candidate.partnerId = null;
  candidate.nativeAgeKnown = false;
  const unknownAgeRolls = [0.5, 0.05];
  const unknownAgeCandidate = advanceNativeRelationshipProposalEvent78(state, source, () => unknownAgeRolls.shift());
  assert.equal(unknownAgeCandidate.status, 'unknown-candidate-state',
    'a friend with explicitly unknown age stays unresolved before the age-15 gate');
  assert.equal(unknownAgeCandidate.randomDraws, 2,
    'the known outer gates run, then the incomplete candidate stops the route before further effects');
  assert.equal(source.onevent, false);
  assert.equal(candidate.onevent, false);
  assert.deepEqual(state.pendingNativeRelationshipProposals, []);
});

test('event 78 adday trigger applies the family-7 side event and preserves the 1-in-3600 default gate', () => {
  const state = game();
  const [source, candidate] = state.disciples;
  for (const person of [source, candidate]) {
    person.nativeRelationshipsKnown = true;
    person.nativePartnerKnown = true;
    person.partnerId = null;
    person.sexCode = person === source ? 3 : 4;
    person.childrenIds = [];
    person.enemies = [];
    person.onevent = false;
  }
  source.nativeLevelL = 2;
  source.enemy0 = -1;
  source.partner0 = -1;
  source.masterId = -1;
  source.tags = [];
  source.friends = [candidate.id];
  source.refriends = [candidate.id];
  candidate.partner0 = -1;
  candidate.age = 18;
  candidate.masterId = -1;
  candidate.fami = 1;
  candidate.tags = [];
  candidate.guest = false;

  const missedRolls = [0.5, 0.0003];
  const missed = advanceNativeRelationshipProposalEvent78(state, source, () => missedRolls.shift());
  assert.equal(missed.status, 'trigger-gate-missed');
  assert.equal(missed.proposalThreshold, 1 / 3600);
  assert.equal(missed.randomDraws, 2);

  source.friends = [candidate.id];
  candidate.fami = 7;
  const rareRouteRolls = [0, 0.2];
  const rareRoute = advanceNativeRelationshipProposalEvent78(state, source, () => rareRouteRolls.shift());
  assert.equal(rareRoute.status, 'applied-event-122');
  assert.equal(rareRoute.eventId, 122);
  assert.equal(rareRoute.route, 'event78-family-seven-neighbor');
  assert.equal(rareRoute.addayEarlyReturn, true);
  assert.equal(rareRoute.callSite, '0x00B18C54');
  assert.equal(rareRoute.sideEventRoll, Math.fround(0.2));
  assert.equal(rareRoute.randomDraws, 2);
  assert.deepEqual(state.nativeHistoryEvents.at(-1).payload, [122, source.id, candidate.id]);
  assert.deepEqual(state.pendingNativeRelationshipProposals, []);

  source.feel = 0x80000000;
  const historyCount = state.nativeHistoryEvents.length;
  const invalidFeelRolls = [0, 0.2];
  const invalidFeel = advanceNativeRelationshipProposalEvent78(state, source, () => invalidFeelRolls.shift());
  assert.equal(invalidFeel.status, 'tag-7-side-event-unknown-inputs');
  assert.equal(invalidFeel.reason, 'source-feel-unavailable');
  assert.equal(invalidFeel.addayEarlyReturn, true);
  assert.equal(invalidFeel.randomDraws, 2);
  assert.equal(source.feel, 0x80000000);
  assert.equal(state.nativeHistoryEvents.length, historyCount);
});

test('event 78 neighboring gate compares the float32 roll against the native double threshold', () => {
  const state = game();
  const [source, candidate] = state.disciples;
  for (const person of [source, candidate]) {
    person.nativeRelationshipsKnown = true;
    person.nativePartnerKnown = true;
    person.partnerId = null;
    person.sexCode = person === source ? 3 : 4;
    person.childrenIds = [];
    person.enemies = [];
    person.onevent = false;
  }
  Object.assign(source, {
    feel: 100,
    nativeLevelL: 2,
    enemy0: -1,
    partner0: -1,
    masterId: -1,
    tags: [],
    friends: [candidate.id],
    refriends: [candidate.id],
  });
  Object.assign(candidate, {
    partner0: -1,
    age: 18,
    masterId: -1,
    fami: 7,
    tags: [],
    guest: false,
  });

  const rolls = [Math.fround(1 / 3600), 0.5];
  const result = advanceNativeRelationshipProposalEvent78(state, source, () => rolls.shift());

  assert.equal(result.status, 'trigger-gate-missed');
  assert.equal(result.randomDraws, 2);
  assert.equal(source.feel, 100);
  assert.deepEqual(state.nativeHistoryEvents, []);
});

test('event 78 adday trigger applies the recovered 90% gate to a direct master pair', () => {
  const state = game();
  const [source, candidate] = state.disciples;
  for (const person of [source, candidate]) {
    person.nativeRelationshipsKnown = true;
    person.nativePartnerKnown = true;
    person.partnerId = null;
    person.sexCode = person === source ? 3 : 4;
    person.childrenIds = [];
    person.enemies = [];
    person.onevent = false;
  }
  source.nativeLevelL = 2;
  source.enemy0 = 0;
  source.partner0 = -1;
  source.masterId = candidate.id;
  source.tags = [13];
  source.friends = [candidate.id];
  source.refriends = [candidate.id];
  candidate.partner0 = -1;
  candidate.age = 18;
  candidate.masterId = -1;
  candidate.fami = 2;
  candidate.tags = [];
  candidate.guest = false;

  const miss = [0.5, 0.05, 0.9];
  const missed = advanceNativeRelationshipProposalEvent78(state, source, () => miss.shift());
  assert.equal(missed.status, 'no-eligible-friend-candidate');
  assert.equal(missed.randomDraws, 3);

  source.onevent = false;
  candidate.onevent = false;
  const pass = [0.5, 0.05, 0.899];
  const scheduled = advanceNativeRelationshipProposalEvent78(state, source, () => pass.shift());
  assert.equal(scheduled.status, 'scheduled');
  assert.equal(scheduled.randomDraws, 3);
  assert.equal(scheduled.familyCode, 2);
});

function prepareNativeAddayReplacementSpousePair(state, sourceSexCode, oldPartnerMasterId = 100) {
  const [source, candidate, oldPartner] = state.disciples;
  for (const person of [source, candidate, oldPartner]) {
    markCompleteNativeRelationships(person);
    Object.assign(person, {
      nativeRelationshipsKnown: true,
      nativePartnerKnown: true,
      nativeOverviewEligibilityKnown: true,
      onevent: false,
      isPet: false,
      guest: false,
      leave: false,
      fly: false,
      fatherId: -1,
      motherId: -1,
      enemy0: -1,
      friends: [],
      refriends: [],
      enemies: [],
      tags: [],
      nativeAppearance: Array(22).fill(0),
    });
  }
  source.partner0 = -1;
  source.partnerId = oldPartner.id;
  source.friends = [candidate.id];
  source.refriends = [candidate.id];
  source.sexCode = sourceSexCode;
  candidate.partner0 = -1;
  candidate.partnerId = null;
  candidate.friends = [source.id];
  candidate.sexCode = sourceSexCode === 3 ? 4 : 3;
  candidate.nativeAppearance[5] = 3;
  oldPartner.alive = false;
  oldPartner.partner0 = source.id;
  oldPartner.masterId = oldPartnerMasterId;
  oldPartner.nativeAppearance[5] = 3;
  state.nativeYearCache = 9;
  return { source, candidate, oldPartner };
}

test('adday event 142 transfers the first uniquely eligible free item and writes both personal histories', () => {
  const state = game();
  const [source, recipient, oldPartner] = state.disciples;
  for (const person of [source, recipient, oldPartner]) {
    markCompleteNativeRelationships(person);
    Object.assign(person, {
      nativeRelationshipsKnown: true,
      nativePartnerKnown: true,
      nativeOverviewEligibilityKnown: true,
      nativeEquipmentSlotsKnown: [true, true, true, true, true],
      equipmentIds: [null, null, null, null, null],
      nativeLinggenFlags: Array(8).fill(false),
      linggenId: 0,
      nativeLevelL: 1,
      sexCode: 3,
      onevent: false,
      isPet: false,
      guest: false,
      leave: false,
      fly: false,
      fatherId: -1,
      motherId: -1,
      enemy0: -1,
      fami: 1,
      friends: [],
      refriends: [],
      enemies: [],
      tags: [],
      nativeAppearance: Array(22).fill(0),
    });
  }
  source.partner0 = -1;
  source.partnerId = oldPartner.id;
  source.friends = [recipient.id];
  state.nativeYearCache = 9;
  recipient.partner0 = 99;
  recipient.partnerId = null;
  recipient.nativeAppearance[5] = 4;
  oldPartner.alive = false;
  oldPartner.partner0 = 77;
  oldPartner.masterId = 100;
  oldPartner.nativeAppearance[5] = 4;

  state.resources.stones = 500;
  const created = gameApi.createEquipment(state, 0, 0, () => 0.5);
  assert.equal(created.ok, true);
  const item = created.item;
  item.nativeOwner = source.id;
  item.nativeOwnerKnown = true;
  item.nativeId = 77;
  item.nativeConditionC1 = Array(8).fill(1);
  item.nativeConditions = {
    c0: [1, 1], c1: Array(8).fill(1), c2: Array(8).fill(1),
    c3: Array(9).fill(1), c4: Array(6).fill(1),
  };

  const draws = [0, 0.05];
  const result = gameApi.advanceNativeAddaySpouseRelationshipEvents(state, source, () => draws.shift());

  assert.equal(result.status, 'gifted');
  assert.equal(result.randomDraws, 2, 'the guaranteed setfriends branch does not consume the later one-percent roll');
  assert.equal(result.recipientId, recipient.id);
  assert.equal(item.nativeOwner, recipient.id);
  assert.equal(item.onchange, true);
  assert.deepEqual(source.nativeHistoryEvents.at(-1).nativeInputPayload, [9, 142, source.id, recipient.id, 0, 77]);
  assert.deepEqual(recipient.nativeHistoryEvents.at(-1).nativeInputPayload, [9, 142, source.id, recipient.id, 0, 77]);
  assert.deepEqual(source.friends, [recipient.id]);
  assert.ok(recipient.friends.includes(source.id));
  assert.equal(isValidGameSave(state), true);
});

test('adday event 142 and 145 reject invalid raw Random.value samples', () => {
  for (const invalidSample of [-0.01, 1.01, '0.1', null, true]) {
    const event142State = game();
    const event142Source = event142State.disciples[0];
    const event142 = gameApi.advanceNativeAddaySpouseRelationshipEvents(
      event142State, event142Source, () => invalidSample,
    );
    assert.equal(event142.status, 'unknown-native-adday-spouse-event');
    assert.equal(event142.reason, 'event-142-gate-roll');
    assert.equal(event142.eventId, 142);
    assert.equal(event142.randomDraws, 1);
    assert.equal(event142Source.onevent, false);
    assert.deepEqual(event142State.nativeHistoryEvents, []);

    const event145State = game();
    const event145Source = event145State.disciples[0];
    const event145Rolls = [0.5, invalidSample];
    const event145 = gameApi.advanceNativeAddaySpouseRelationshipEvents(
      event145State, event145Source, () => event145Rolls.shift(),
    );
    assert.equal(event145.status, 'unknown-native-adday-spouse-event');
    assert.equal(event145.reason, 'event-145-gate-roll');
    assert.equal(event145.eventId, 145);
    assert.equal(event145.randomDraws, 2);
    assert.equal(event145Source.onevent, false);
    assert.deepEqual(event145State.nativeHistoryEvents, []);
  }
});

test('adday event 145 consumes the preceding 1-in-360 gate and queues the native participant order', () => {
  const state = game();
  const [source, candidate, oldPartner] = state.disciples;
  for (const person of [source, candidate, oldPartner]) {
    markCompleteNativeRelationships(person);
    Object.assign(person, {
      nativeRelationshipsKnown: true,
      nativePartnerKnown: true,
      nativeOverviewEligibilityKnown: true,
      nativeEquipmentSlotsKnown: [true, true, true, true, true],
      equipmentIds: [null, null, null, null, null],
      onevent: false,
      isPet: false,
      guest: false,
      leave: false,
      fly: false,
      fatherId: -1,
      motherId: -1,
      enemy0: -1,
      friends: [],
      refriends: [],
      enemies: [],
      tags: [],
      nativeAppearance: Array(22).fill(0),
    });
  }
  source.partner0 = -1;
  source.partnerId = oldPartner.id;
  source.friends = [candidate.id];
  source.sexCode = 3;
  candidate.partner0 = oldPartner.id;
  candidate.partnerId = null;
  candidate.friends = [source.id];
  candidate.sexCode = 4;
  candidate.nativeAppearance[5] = 3;
  oldPartner.alive = false;
  oldPartner.partner0 = source.id;
  oldPartner.masterId = 100;
  oldPartner.nativeAppearance[5] = 3;

  const draws = [0.9, 0.0001, 0.5];
  const result = gameApi.advanceNativeAddaySpouseRelationshipEvents(state, source, () => draws.shift());

  assert.equal(result.status, 'scheduled');
  assert.equal(result.randomDraws, 3);
  assert.deepEqual(state.pendingNativeRelationshipProposals, [{
    eventId: 145,
    sourceId: candidate.id,
    candidateId: source.id,
    nativePromptOrder: 1,
  }]);
  assert.equal(source.onevent, true);
  assert.equal(candidate.onevent, true);
  assert.equal(isValidGameSave(state), true);
});

test('adday event 145 rejects a candidate by person.partner even when _partner0 is unpartnered', () => {
  const state = game();
  const { source, candidate } = prepareNativeAddayReplacementSpousePair(state, 3, 100);
  candidate.partnerId = source.id;
  candidate.partner0 = -1;

  const draws = [0.9, 0.0001, 0.5];
  const result = gameApi.advanceNativeAddaySpouseRelationshipEvents(state, source, () => draws.shift());

  assert.equal(result.status, 'not-eligible');
  assert.equal(result.eventId, 145);
  assert.equal(result.reason, 'candidate-already-partnered');
  assert.equal(result.randomDraws, 3);
});

test('adday event 145 does not infer the source partner from _partner0 when person.partner is unknown', () => {
  const state = game();
  const { source, oldPartner } = prepareNativeAddayReplacementSpousePair(state, 3, 100);
  source.nativePartnerKnown = false;
  source.partnerId = null;
  source.partner0 = oldPartner.id;

  const draws = [0.9, 0.0001];
  const result = gameApi.advanceNativeAddaySpouseRelationshipEvents(state, source, () => draws.shift());

  assert.equal(result.status, 'unknown-native-adday-spouse-event');
  assert.equal(result.reason, 'source-partner');
  assert.equal(result.eventId, 145);
  assert.equal(result.randomDraws, 2);
});

test('adday event 144 applies its recovered replacement-spouse result on both native alternate routes', () => {
  for (const scenario of [
    { oldPartnerMasterId: 100, outcomeRoll: 0.099, route: 'outcome-below-0.1' },
    { oldPartnerMasterId: -1, outcomeRoll: 0.5, route: 'old-partner-master-minus-one' },
  ]) {
    const state = game();
    const { source, candidate } = prepareNativeAddayReplacementSpousePair(state, 4, scenario.oldPartnerMasterId);
    const draws = [0.9, 0.0001, scenario.outcomeRoll];
    const result = gameApi.advanceNativeAddaySpouseRelationshipEvents(state, source, () => draws.shift());

    assert.equal(result.status, 'alternate-applied');
    assert.equal(result.eventId, 144);
    assert.equal(result.route, scenario.route);
    assert.equal(result.presentationStatus, 'event144-personal-and-sect-chronicle-renderers-mapped');
    assert.equal(result.randomDraws, 3);
    assert.deepEqual(candidate.friends, [], 'X20.defriends(X19.id) removes the candidate-side friend entry');
    assert.deepEqual(source.refriends, [], 'defriends removes X20 from the source refriends list');
    assert.deepEqual(candidate.enemies, [source.id], 'the native branch adds the source to X20.enemy');
    assert.deepEqual(candidate.nativeHistoryEvents.at(-1).nativeInputPayload, [9, 144, candidate.id, source.id]);
    assert.deepEqual(source.nativeHistoryEvents.at(-1).nativeInputPayload, [9, 144, candidate.id, source.id]);
    assert.deepEqual(state.nativeHistoryEvents.at(-1).payload, [144, candidate.id, source.id]);
    assert.equal(isValidGameSave(state), true);
  }
});

test('adday event 143 applies recovered guest and leave effects with an explicit opaque event-83 reference', () => {
  for (const scenario of [
    { oldPartnerMasterId: 100, outcomeRoll: 0.05, route: 'outcome-below-0.1' },
    { oldPartnerMasterId: -1, outcomeRoll: 0.5, route: 'old-partner-master-minus-one' },
  ]) {
    const state = game();
    const { source, candidate } = prepareNativeAddayReplacementSpousePair(
      state, 3, scenario.oldPartnerMasterId,
    );
    const relative = state.disciples[3];
    markCompleteNativeRelationships(relative);
    Object.assign(source, {
      tags: [15], fami: 2,
      nativeEquipmentSlotsKnown: [true, true, true, true, true],
    });
    const gear = addNativeSoulTestGear(state, source, { nativeId: 3501 });
    gear.nativeOwnerKnown = true;
    Object.assign(candidate, {
      masterId: -1,
      fatherId: relative.id,
      motherId: -1,
      childrenIds: [],
      apprenticeIds: [],
      refriends: [],
    });
    Object.assign(relative, {
      alive: true,
      leave: false,
      guest: false,
      isPet: false,
      feel: 100,
      nativeRelationshipsKnown: true,
    });
    const draws = [0.9, 0.0001, scenario.outcomeRoll, 0.05, 0.5, 0.95];

    const result = gameApi.advanceNativeAddaySpouseRelationshipEvents(state, source, () => draws.shift());

    assert.equal(result.status, 'unknown-native-adday-spouse-event-partial');
    assert.equal(result.eventId, 143);
    assert.equal(result.route, scenario.route);
    assert.equal(result.presentationStatus,
      'event83-and-143-personal-and-sect-renderers-mapped;W22-runtime-low-word-unknown');
    assert.equal(result.randomDraws, 6);
    assert.ok(result.unresolvedEffects.includes('event-83-W22-runtime-low-word-ASLR-value'));
    assert.deepEqual(candidate.friends, []);
    assert.deepEqual(source.refriends, []);
    assert.deepEqual(candidate.enemies, [source.id]);
    assert.deepEqual(source.tags, [15, 15], 'native addtag appends without checking for an existing tag');
    assert.equal(source.fami, 7);
    assert.equal(source.guest, true);
    assert.equal(source.leave, true);
    assert.equal(source.nativeOnChange, true, 'native setter calls mark the source record changed');
    assert.equal(source.eventNum, 61);
    assert.equal(gear.nativeOwner, -2, 'leavec0 releases each equipped source item');
    assert.equal(candidate.alive, false);
    assert.equal(candidate.leave, true);
    assert.equal(candidate.partner0, source.id);
    assert.equal(candidate.nativeOnChange, true, 'set_live/set_leave/set_partner0 mark the candidate changed');
    assert.deepEqual(state.nativeDeadPersonIds, [candidate.id],
      'set_live(false) queues this person while dns.onload is false');
    assert.deepEqual(result.event83History.payload, [83, source.id, -0x80000000]);
    assert.deepEqual(result.event83History.personalHistoryOwners, [candidate.id, source.id]);
    assert.equal(result.event83History.nativeNameReferenceValueKnown, false);
    assert.deepEqual(candidate.nativeHistoryEvents.at(-1).nativeInputPayload, [9, 83, source.id, -0x80000000]);
    assert.deepEqual(source.nativeHistoryEvents.at(-1).nativeInputPayload, [9, 83, source.id, -0x80000000]);
    assert.equal(candidate.nativeHistoryEvents.at(-1).nativeOpaqueNameReference.preferredSlotVa, '0x1e34008');
    assert.equal(candidate.nativeHistoryEvents.at(-1).nativeOpaqueNameReference.valueKnown, false);
    assert.equal(relative.feel, 90);
    assert.equal(relative.nativeOnChange, true);
    assert.equal(relative.nativeHistoryEvents.at(-1).eventId, 68);
    assert.equal(relative.nativeHistoryEvents.at(-1).relationCode, 5);
    assert.equal(relative.nativeHistoryEvents.at(-1).sourcePersonId, candidate.id);
    assert.deepEqual(source.nativeHistoryEvents.at(-2).nativeInputPayload, [9, 143, candidate.id, source.id]);
    assert.deepEqual(candidate.nativeHistoryEvents.at(-2).nativeInputPayload, [9, 143, candidate.id, source.id]);
    assert.deepEqual(state.nativeHistoryEvents.map(({ eventId }) => eventId), [143, 83, 68]);
    assert.deepEqual(state.nativeHistoryEvents[1].payload, [83, source.id, -0x80000000]);
    assert.equal(isValidGameSave(state), true);
  }
});

test('adday event 143 fails closed at the leavec master RNG draw after preserving the known prefix', () => {
  const state = game();
  const { source, candidate } = prepareNativeAddayReplacementSpousePair(state, 3, 100);
  const master = state.disciples[3];
  markCompleteNativeRelationships(master);
  Object.assign(source, {
    tags: [15], fami: 2,
    nativeEquipmentSlotsKnown: [true, true, true, true, true],
  });
  const gear = addNativeSoulTestGear(state, source, { nativeId: 3502 });
  gear.nativeOwnerKnown = true;
  Object.assign(candidate, {
    masterId: master.id,
    fatherId: master.id,
    motherId: -1,
    childrenIds: [],
    apprenticeIds: [],
    refriends: [],
  });
  Object.assign(master, {
    alive: true, leave: false, guest: false, isPet: false,
    feel: 100, nativeRelationshipsKnown: false, nativeApprenticesKnown: true,
    nativeConstructorListsKnown: false, apprenticeIds: [candidate.id],
  });
  const draws = [0.9, 0.0001, 0.05, 0.05, 0.5, 0.95, null];
  let drawCount = 0;

  const result = gameApi.advanceNativeAddaySpouseRelationshipEvents(state, source, () => {
    drawCount += 1;
    return draws.shift();
  });

  assert.equal(result.status, 'unknown-native-adday-spouse-event-partial');
  assert.equal(result.eventId, 143);
  assert.equal(drawCount, 7, 'the seventh sample is the leavec master-probability draw');
  assert.equal(result.relationshipEffects.status, 'unknown-rng');
  assert.equal(result.relationshipEffects.randomStage, 'master-relationship');
  assert.deepEqual(result.relationshipEffects.unresolvedRelationshipIds, [master.id]);
  assert.ok(result.unresolvedEffects.includes('leavec-master-relationship-rng-unknown'));
  assert.equal(master.feel, 100, 'null does not fabricate an event-68 master penalty');
  assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 68), false,
    'the invalid master sample stops before applying the master or later father relation');
  assert.equal(gear.nativeOwner, -2, 'the preceding leavec0 gear transfer remains applied');
  assert.equal(isValidGameSave(state), true);
});

test('advanceSeason schedules a saved event-78 proposal for a fully known native friend pair', () => {
  const state = game();
  const [source, candidate] = state.disciples;
  for (const [index, person] of [source, candidate].entries()) {
    markCompleteNativeRelationships(person);
    person.sexCode = index === 0 ? 3 : 4;
    person.onevent = false;
    person.masterId = -1;
    person.nativeLevelL = 2;
  }
  source.enemy0 = -1;
  source.partner0 = -1;
  source.tags = [13];
  source.friends = [candidate.id];
  source.refriends = [candidate.id];
  candidate.partner0 = -1;
  candidate.age = 18;
  candidate.fami = 1;
  candidate.tags = [];
  candidate.guest = false;

  const result = advanceSeason(state, () => 0.05);

  assert.equal(result.nativeRelationshipProposalEvents.length, 1);
  assert.deepEqual(state.pendingNativeRelationshipProposals, [{
    eventId: 78, sourceId: source.id, familyCode: 1, candidateId: candidate.id, nativePromptOrder: 1,
  }]);
  assert.equal(source.onevent, true);
  assert.equal(candidate.onevent, true);
  assert.equal(isValidGameSave(state), true);
});

test('advanceSeason applies shared family-7 event 122/123 effects and returns before later adday routes', () => {
  for (const { sideEventRoll, eventId, feelDelta } of [
    { sideEventRoll: 0.2, eventId: 122, feelDelta: -5 },
    { sideEventRoll: 0.9, eventId: 123, feelDelta: 30 },
  ]) {
    const state = game();
    const [source, familySevenFriend] = state.disciples;
    state.disciples = [source, familySevenFriend];
    markKnownNoPartner(source);
    Object.assign(source, {
      fly: true,
      feel: 100,
      nativeLevelL: 2,
      nativeAppearance: Array(22).fill(0),
      friends: [familySevenFriend.id],
      refriends: [familySevenFriend.id],
    });
    Object.assign(familySevenFriend, {
      nativeRelationshipsKnown: true,
      nativePartnerKnown: true,
      guest: true,
      fami: 7,
      age: 18,
      friends: [source.id],
      refriends: [source.id],
      nativeAppearance: Array(22).fill(0),
      eventNum: 0,
      eventTime: 0,
    });
    let draws = 0;
    const rolls = [0, sideEventRoll, 0.2, 0.2, 0.2];

    const result = advanceSeason(state, () => {
      draws += 1;
      return rolls.shift() ?? 0.2;
    });

    assert.equal(draws, 2, 'the family-7 event consumes two draws then returns before later adday paths');
    assert.equal(result.nativeAddayNoPartnerEvents.length, 1);
    const familyEvent = result.nativeAddayNoPartnerEvents[0];
    assert.equal(familyEvent.status, `applied-event-${eventId}`);
    assert.equal(familyEvent.eventId, eventId);
    assert.equal(familyEvent.route, 'event78-family-seven-neighbor');
    assert.equal(familyEvent.addayEarlyReturn, true);
    assert.equal(familyEvent.randomDraws, 2);
    assert.equal(familyEvent.feelAfter, familyEvent.feelBefore + feelDelta);
    assert.deepEqual(result.nativeRelationshipProposalUnknowns, []);
    assert.deepEqual(result.nativeEvent81ProposalEvents, []);
    assert.deepEqual(result.nativeEvent81ProposalUnknowns, []);
    assert.deepEqual(result.nativeAddayPetUnknowns, []);
    assert.deepEqual(state.pendingNativeRelationshipProposals, []);
    if (eventId === 122) {
      assert.deepEqual(source.friends, [familySevenFriend.id]);
      assert.deepEqual(familySevenFriend.refriends, [source.id]);
    } else {
      assert.deepEqual(source.friends, []);
      assert.deepEqual(familySevenFriend.refriends, []);
    }
  }

});

test('event 34 applies its proven friends and refriends cleanup before the unresolved body', () => {
  const state = game();
  const [guest, departed, live] = state.disciples;
  for (const person of [guest, departed, live]) {
    markCompleteNativeRelationships(person);
    person.sexCode = person.id === guest.id ? 3 : 4;
  }
  Object.assign(guest, {
    guest: true, age: 17, nativeLevelL: 2, tags: [1], eventNum: 34, eventTime: 1,
    friends: [departed.id], refriends: [departed.id, guest.id, live.id],
  });
  departed.alive = false;
  departed.fami = null;
  departed.refriends = [guest.id];
  live.alive = true;
  live.fami = null;

  const result = advanceSeason(state, () => 0.99);

  assert.deepEqual(result.nativeGuestUnresolvedEventExpirations[0], {
    personId: guest.id,
    eventNum: 34,
    eventTime: 0,
    status: 'expiry-effect-unresolved',
    relationshipCleanup: {
      status: 'applied-known-inputs',
      friendsRemoved: 1,
      refriendsRemoved: 2,
    },
    candidateResolution: {
      status: 'unknown-inputs',
      reason: 'candidate-native-level-unknown',
      candidateId: 4,
      randomDraws: [],
      route: 'persons0-fallback',
    },
  });
  assert.deepEqual(guest.friends, []);
  assert.deepEqual(guest.refriends, [], 'the selected refriend is removed when its friends list lacks the source ID');
  assert.deepEqual(departed.refriends, [guest.id], 'native direct RemoveAt paths leave reciprocal lists untouched');
  assert.equal(isValidGameSave(state), true);
});

test('event 34 preserves clearfriends removals before a later missing friend key', () => {
  const state = game();
  const [guest, departed, live] = state.disciples;
  for (const person of [guest, departed, live]) {
    markCompleteNativeRelationships(person);
    person.sexCode = person.id === guest.id ? 3 : 4;
  }
  Object.assign(guest, {
    guest: true, alive: true, leave: true, age: 17, nativeLevelL: 2, tags: [1],
    eventNum: 34, eventTime: 1, friends: [departed.id, 0x7ffffffe], refriends: [live.id],
  });
  departed.alive = false;
  live.alive = true;

  const result = advanceSeason(state, () => 0.99);
  const expiry = result.nativeGuestUnresolvedEventExpirations.find(({ personId }) => personId === guest.id);

  assert.equal(expiry?.eventNum, 34);
  assert.equal(expiry?.relationshipCleanup.status, 'partial-known-prefix');
  assert.equal(expiry?.relationshipCleanup.reason, 'referenced-person-missing');
  assert.equal(expiry?.relationshipCleanup.friendsRemoved, 1);
  assert.equal(expiry?.relationshipCleanup.missingPersonId, 0x7ffffffe);
  assert.deepEqual(guest.friends, [0x7ffffffe],
    'the departed friend is removed before the later lookup blocks the expiry body');
  assert.deepEqual(guest.refriends, [live.id], 'clearrefriends follows clearfriends and is not reached');
  assert.equal(isValidGameSave(state), true);
});

test('event 34 preserves source-side defriends before reciprocal refriends data becomes unknown', () => {
  const state = game();
  const [benefactor, candidate] = state.disciples;
  const guest = createNativeAddayGuest(state, benefactor, () => 0).person;
  state.disciples.push(guest);
  for (const person of [guest, benefactor]) {
    markCompleteNativeRelationships(person);
    person.sexCode = person.id === guest.id ? 3 : 3;
    person.enemy0 = 99;
  }
  Object.assign(guest, {
    guest: true, age: 17, nativeLevelL: 2, tags: [1], eventNum: 34, eventTime: 1,
    sexCode: 3, friends: [candidate.id],
  });
  candidate.sexCode = 4;
  candidate.fami = 7;
  candidate.alive = true;
  candidate.partner0 = -1;
  candidate.nativePartner0Known = true;
  candidate.nativeRelationshipsKnown = false;
  candidate.nativeConstructorListsKnown = false;
  candidate.refriends = [benefactor.id];

  const result = advanceSeason(state, () => 0.99);

  assert.deepEqual(result.nativeGuestUnresolvedEventExpirations[0], {
    personId: guest.id,
    eventNum: 34,
    eventTime: 0,
    status: 'expiry-effect-unresolved',
    relationshipCleanup: {
      status: 'partial-known-prefix',
      reason: 'friend-refriends-state-unknown',
      friendsRemoved: 1,
    },
  });
  assert.deepEqual(guest.friends, [], 'person.defriends removes the source friendship before its reciprocal lookup');
  assert.deepEqual(candidate.refriends, [benefactor.id]);
  assert.equal(isValidGameSave(state), true);
});

test('event 34 does not clear a friend when its partner0 source field is missing', () => {
  const state = game();
  const [guest, candidate] = state.disciples;
  for (const person of [guest, candidate]) {
    person.nativeRelationshipsKnown = true;
    person.sexCode = person.id === guest.id ? 3 : 4;
    person.partner0 = -1;
    person.fatherId = -1;
    person.motherId = -1;
    person.enemy0 = -1;
    person.childrenIds = [];
    person.friends = [];
    person.refriends = [];
    person.enemies = [];
  }
  Object.assign(guest, {
    guest: true, age: 17, nativeLevelL: 2, tags: [1], eventNum: 34, eventTime: 1,
    friends: [candidate.id], enemy0: 5,
  });
  candidate.nativeRelationshipsKnown = false;
  candidate.nativePartner0Known = false;
  candidate.fami = 7;

  const result = advanceSeason(state, () => 0.99);
  const expiry = result.nativeGuestUnresolvedEventExpirations.find(({ personId }) => personId === guest.id);

  assert.ok(expiry);
  assert.equal(expiry.relationshipCleanup.status, 'unknown-inputs');
  assert.equal(expiry.relationshipCleanup.reason, 'friend-partner-state-unknown');
  assert.deepEqual(guest.friends, [candidate.id]);
});

test('root.guestevent eventNum 0 is an inert guest sentinel and returns before guest adday progress', () => {
  const state = game();
  const source = state.disciples[0];
  const guest = createNativeAddayGuest(state, source, () => 0).person;
  for (const person of state.disciples) person.age = 17;
  Object.assign(guest, {
    age: 17,
    agecount: 7,
    exp: 123.5,
    eventNum: 0,
    eventTime: 2,
  });
  state.disciples.push(guest);

  let result = advanceSeason(state, () => 0.99);
  assert.equal(guest.eventTime, 2, 'eventNum 0 bypasses the event-time setter and leaves its stored delay unchanged');
  assert.equal(guest.eventNum, 0);
  assert.equal(guest.age, 17);
  assert.equal(guest.agecount, 7, 'the guest adday branch returns before annual age progress');
  assert.equal(guest.exp, 123.5, 'the guest adday branch returns before cultivation progress');
  assert.deepEqual(result.nativeGuestUnresolvedEventExpirations, []);

  result = advanceSeason(state, () => 0.99);
  assert.equal(guest.eventTime, 2, 'the no-event sentinel remains inert across later xuns');
  assert.equal(guest.agecount, 7);
  assert.equal(guest.exp, 123.5);
  assert.deepEqual(result.nativeGuestUnresolvedEventExpirations, []);
  assert.equal(isValidGameSave(state), true);
});

test('event 179 counts down, applies known fallin calls, gifts equipment, and re-enters guestevent at expiry', () => {
  const state = game();
  state.disciples.forEach(markCompleteNativeRelationships);
  const source = state.disciples[0];
  source.fly = false;
  Object.assign(source, { nativeRelationshipsKnown: true, sexCode: 3 });
  const guest = createNativeAddayGuest(state, source, () => 0).person;
  state.disciples.forEach((disciple) => { disciple.age = 17; });
  guest.age = 17;
  Object.assign(guest, {
    eventNum: NATIVE_ADDAY_GUEST_FOLLOWUP_EVENT,
    eventTime: 2,
    leave: false,
    nativeRelationshipsKnown: true,
    sexCode: 4,
  });
  markCompleteNativeRelationships(guest);
  state.disciples.push(guest);

  let result = advanceSeason(state, () => 0);
  assert.equal(guest.eventTime, 1);
  assert.deepEqual(source.friends, [], 'the recovered par0 pair does not run on every ordinary xun');
  assert.deepEqual(result.nativeGuestEvent179Resolutions, []);

  result = advanceSeason(state, () => 0);
  assert.equal(guest.eventTime, 360, 'the completed gift path re-enters guestevent and starts the next countdown');
  const [resolution] = result.nativeGuestEvent179Resolutions;
  assert.equal(resolution.personId, guest.id);
  assert.equal(resolution.sourcePersonId, source.id);
  assert.equal(resolution.eventNum, NATIVE_ADDAY_GUEST_FOLLOWUP_EVENT);
  assert.equal(resolution.eventTime, 0, 'expiry result keeps the timer before guestevent can replace it');
  assert.equal(resolution.sourceLive, true);
  assert.equal(resolution.relationshipStatus, 'applied-known-inputs');
  assert.equal(resolution.friendshipAdditions, 2);
  assert.equal(resolution.gift.status, 'gifted-and-equipped');
  assert.equal(resolution.gift.equipment.categoryId, 4);
  assert.equal(resolution.gift.equipment.forgeLevel, 0);
  assert.equal(resolution.gift.autoEquipped, true);
  assert.equal(state.equipment.find(({ id }) => id === resolution.gift.equipment.id).nativeOwner, source.id);
  assert.equal(source.equipmentIds[4], resolution.gift.equipment.id);
  assert.equal(resolution.gift.historyRecorded, true);
  assert.equal(resolution.guestEventFollowup.status, 'scheduled-event-179');
  assert.equal(resolution.guestEventFollowup.eventTime, 360);
  assert.equal(guest.eventTime, 360, 'the post-reward root.guestevent call can schedule another event 179');
  assert.deepEqual(source.friends, [guest.id]);
  assert.deepEqual(guest.friends, [source.id]);
  assert.deepEqual(source.refriends, [guest.id]);
  assert.deepEqual(guest.refriends, [source.id]);
  assert.deepEqual(source.nativeHistoryEvents.at(-1).payload, [179, guest.id, source.id, 4, resolution.gift.equipment.id]);
  assert.deepEqual(state.nativeHistoryEvents.filter(({ eventId }) => eventId === 179)
    .map(({ historyCategory, payloadOffset }) => [historyCategory, payloadOffset]), [[5, 0], [6, 1]]);
  assert.equal(isValidGameSave(state), true);
});

test('event 179 uses one level roll, preserves occupied gear slots, and validates both history templates', () => {
  const resolveGift = (levelRoll, occupyCategoryZero = false) => {
    const state = game();
    const source = state.disciples[0];
    source.fly = false;
    state.disciples.forEach(markCompleteNativeRelationships);
    const guest = createNativeAddayGuest(state, source, () => 0).person;
    markCompleteNativeRelationships(guest);
    source.sexCode = guest.sexCode;
    let occupiedGearId = null;
    for (const person of state.disciples) {
      person.age = 17;
      person.exp = 0;
    }
    Object.assign(guest, { age: 17, eventNum: NATIVE_ADDAY_GUEST_FOLLOWUP_EVENT, eventTime: 1, leave: false });
    if (occupyCategoryZero) {
      const existingGear = {
        id: state.nextEquipmentId++,
        name: '既有髮冠',
        kind: EQUIPMENT_CATEGORIES[0].name,
        categoryId: 0,
        attack: 0,
        hp: 0,
        nativeOwner: source.id,
        nativeOwnerKnown: true,
        level: 0,
        forgeLevel: 0,
        effects: Array(NATIVE_EQUIPMENT_EFFECT_LENGTH).fill(0),
      };
      state.equipment.push(existingGear);
      source.equipmentIds[0] = existingGear.id;
      occupiedGearId = existingGear.id;
    }
    state.disciples.push(guest);
    const rolls = [...Array(6).fill(0.99), levelRoll, ...Array(240).fill(0.99)];
    const result = advanceSeason(state, () => rolls.shift() ?? 0.99);
    return { state, source, guest, occupiedGearId, resolution: result.nativeGuestEvent179Resolutions[0] };
  };

  assert.equal(resolveGift(0.2499).resolution.gift.equipment.forgeLevel, 0,
    'the below-quarter branch lowers level 0 but clamps it at zero');
  assert.equal(resolveGift(0.25).resolution.gift.equipment.forgeLevel, 1,
    'the exact quarter boundary enters the shared below-half increment branch');
  assert.equal(resolveGift(0.5).resolution.gift.equipment.forgeLevel, 0,
    'the half boundary does not increment');

  const occupied = resolveGift(0.99, true);
  assert.equal(occupied.resolution.gift.status, 'gifted');
  assert.equal(occupied.resolution.gift.autoEquipped, false);
  assert.equal(occupied.source.equipmentIds[0], occupied.occupiedGearId,
    'the gift does not replace existing category-zero equipment');
  assert.equal(getEquipmentOwner(occupied.state, occupied.state.equipment.at(-1)), occupied.source.id,
    'a gift that cannot auto-equip is still owned by its benefactor');
  assert.equal(isValidGameSave(occupied.state), true);

  const invalidOffset = structuredClone(occupied.state);
  invalidOffset.nativeHistoryEvents.at(-1).payloadOffset = 0;
  assert.equal(isValidGameSave(invalidOffset), false, 'category 6 history requires payload offset 1');
});

test('native fallin preserves prior links and reports malformed RNG instead of counting it as success', () => {
  const state = game();
  const [source, candidate] = state.disciples;
  source.nativeRelationshipsKnown = true;
  source.sexCode = 3;
  source.par0 = candidate.id;
  candidate.nativeRelationshipsKnown = true;
  candidate.sexCode = 4;

  const unresolved = processNativePar0RelationshipsForDisciple(state, source.id, () => '0.5');

  assert.deepEqual(unresolved, {
    status: 'unknown-rng',
    friendshipAdditions: 0,
    relationshipStage: 'candidate-to-source',
    reason: 'random-value-out-of-range',
    invalidRandomValue: '0.5',
  });
  assert.deepEqual(source.friends, []);
  assert.deepEqual(candidate.friends, []);
});

test('event 179 stops gift history and follow-up after unknown fallin, level, or equipment RNG', () => {
  const prepare = () => {
    const state = game();
    const source = state.disciples[0];
    Object.assign(source, { nativeRelationshipsKnown: true, sexCode: 3 });
    const guest = createNativeAddayGuest(state, source, () => 0).person;
    for (const person of state.disciples) {
      person.age = 17;
      person.exp = 0;
    }
    Object.assign(guest, {
      age: 17,
      eventNum: NATIVE_ADDAY_GUEST_FOLLOWUP_EVENT,
      eventTime: 1,
      leave: false,
      nativeRelationshipsKnown: true,
      sexCode: 4,
    });
    state.disciples.push(guest);
    return { state, source, guest };
  };

  for (const scenario of [
    { stage: 'fallin-source-to-guest', failAt: 3, additions: 0, status: 'unknown-rng' },
    { stage: 'fallin-guest-to-source', failAt: 4, additions: 1, status: 'partial-unknown-rng' },
    { stage: 'equipment-level-roll', failAt: 5, additions: 2, status: 'partial-unknown-rng' },
    { stage: 'equipment-generation', failAt: 6, additions: 2, status: 'partial-unknown-rng' },
  ]) {
    const { state, source, guest } = prepare();
    const originalEquipmentCount = state.equipment.length;
    const draws = [];
    const rng = () => {
      const sample = draws.length === scenario.failAt ? '0.5' : 0;
      draws.push(sample);
      return sample;
    };

    const result = advanceSeason(state, rng);
    const [resolution] = result.nativeGuestEvent179Resolutions;
    assert.equal(draws[scenario.failAt], '0.5', `${scenario.stage} must receive one malformed sample`);
    assert.equal(draws.length, scenario.failAt + 1, 'no later RNG sample is consumed after the unknown branch');
    assert.equal(resolution.status, scenario.status, scenario.stage);
    assert.equal(resolution.randomStage, scenario.stage);
    assert.equal(resolution.randomReason, 'random-value-out-of-range');
    assert.equal(resolution.invalidRandomValue, '0.5');
    assert.equal(resolution.friendshipAdditions, scenario.additions);
    assert.equal(resolution.gift.equipment, null);
    assert.equal(resolution.guestEventFollowup.scheduled, false);
    assert.equal(guest.eventNum, NATIVE_ADDAY_GUEST_FOLLOWUP_EVENT);
    assert.equal(guest.eventTime, 0, 'the known expiry decrement remains applied');
    assert.equal(state.equipment.length, originalEquipmentCount, 'invalid generation must not append an item');
    assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 179), false,
      'an unknown reward must not write gift history');
    if (scenario.additions > 0) {
      assert.deepEqual(source.friends, [guest.id], 'a known earlier relationship effect is retained');
    } else {
      assert.deepEqual(source.friends, []);
    }
  }

  const { state, source, guest } = prepare();
  guest.nativeRelationshipsKnown = false;
  const initialEquipmentCount = state.equipment.length;
  const draws = [];
  const result = advanceSeason(state, () => {
    draws.push(0);
    return 0;
  });
  const [resolution] = result.nativeGuestEvent179Resolutions;
  assert.equal(resolution.status, 'unknown-inputs');
  assert.equal(resolution.randomStage, 'fallin-source-to-guest');
  assert.equal(resolution.relationshipStatus, 'unknown-inputs');
  assert.equal(draws.length, 3, 'incomplete fallin input stops before the reward roll');
  assert.equal(guest.eventTime, 0, 'the known expiry countdown remains applied');
  assert.equal(resolution.gift.status, 'not-created-inputs-unknown');
  assert.equal(resolution.guestEventFollowup.scheduled, false);
  assert.equal(state.equipment.length, initialEquipmentCount);
  assert.equal(state.nativeHistoryEvents.some(({ eventId }) => eventId === 179), false);
  assert.deepEqual(source.friends, []);
});

test('event 567 applies the native -10 feel branch and distinct 571/572 history IDs', () => {
  for (const [creatorState, expectedEventId, expectedOutcome] of [
    [{ alive: false, leave: false }, NATIVE_ADDAY_GUEST_RESOLUTION_EVENTS.sourceDead, 'source-dead'],
    [{ alive: true, leave: true }, NATIVE_ADDAY_GUEST_RESOLUTION_EVENTS.sourceDeparted, 'source-departed'],
  ]) {
    const state = game();
    const source = state.disciples[0];
    source.fly = false;
    Object.assign(source, creatorState);
    const guest = createNativeAddayGuest(state, source, () => 0).person;
    guest.feel = 25;
    guest.eventTime = 1;
    state.disciples.forEach((disciple) => { disciple.age = 17; });
    state.disciples.push(guest);
    const resolutionSeason = currentSeasonLabel(state);

    const result = advanceSeason(state, () => 0.99);
    assert.equal(guest.eventTime, 7131);
    assert.equal(guest.leave, false, 'the existence gate clears leave before live/leave dispatch');
    assert.equal(guest.feel, 15);
    assert.deepEqual(result.nativeGuestEvent567Resolutions[0], {
      personId: guest.id,
      sourcePersonId: source.id,
      eventNum: NATIVE_ADDAY_GUEST_EVENT,
      eventTime: 0,
      outcome: expectedOutcome,
      resolutionEventId: expectedEventId,
      feelDelta: -10,
      historyRecorded: true,
      guestEventFollowup: {
        status: 'scheduled-no-event',
        scheduled: false,
        fallbackRoll: Math.fround(0.99),
        selectorRoll: Math.fround(0.99),
        eventTime: 7131,
        eventNum: 0,
        remainingGuestEventUnknown: false,
      },
      remainingEffectsUnknown: true,
    });
    assert.deepEqual(guest.nativeHistoryEvents.at(-1), {
      eventId: expectedEventId,
      type1: guest.nativeType1,
      targetPersonId: guest.id,
      sourcePersonId: source.id,
      nativeTimeValue: null,
      nativeTimeKnown: false,
      season: resolutionSeason,
    });
    assert.equal(source.nativeHistoryEvents.some(({ eventId }) => eventId === expectedEventId), false,
      'dead/departed branches write the guest and sect records but not the creator personal record');
    assert.deepEqual(state.nativeHistoryEvents.at(-1).payload,
      [expectedEventId, guest.nativeType1, guest.id, source.id]);
    assert.equal(isValidGameSave(state), true);
  }
});

test('native workunlock rows 2–6 link to same-index target pages only', () => {
  const linkage = nativeWorkunlockConsumerAnalysis.analysis.purchase_callback.target_page_linkage;
  assert.equal(linkage.status, 'direct-index-link-proven-for-rows-2-through-6');
  assert.deepEqual(linkage.mapped_rows.map(({ row_index, native_work_type, native_target_page }) => [
    row_index, native_work_type, native_target_page,
  ]), [
    [2, 2, 'work2'],
    [3, 3, 'work3'],
    [4, 4, 'work4'],
    [5, 5, 'work5'],
    [6, 6, 'work6'],
  ]);
  assert.deepEqual(linkage.unmapped_rows, [0, 1, 7]);
  assert.equal(linkage.physical_facility_names, 'not recovered');
});

test('personal breakthrough chance events 29–31 require matching native int32 save payloads', () => {
  for (const eventId of [29, 30, 31]) {
    const state = game();
    const record = {
      eventId,
      nativeTimeValue: null,
      nativeTimeKnown: false,
      season: '第 1 年 1 月上旬',
      nativeYearKnown: true,
      nativeYear: 8,
      nativeJobType: 4,
      breakthroughChanceIncrease: 5,
      payload: [eventId, 4, 5],
      payloadOffset: 1,
      nativeInputPayload: [8, eventId, 4, 5],
    };
    state.disciples[0].nativeHistoryEvents = [record];
    assert.equal(isValidGameSave(state), true, `event ${eventId} accepts the complete native row`);

    for (const mutate of [
      (row) => { row.payload[1] = -1; },
      (row) => { row.payload[2] = -1; },
      (row) => { row.nativeJobType = 3; },
      (row) => { row.nativeInputPayload[0] = 9; },
      (row) => { row.nativeInputPayload[3] = 6; },
    ]) {
      const invalid = structuredClone(state);
      mutate(invalid.disciples[0].nativeHistoryEvents[0]);
      assert.equal(isValidGameSave(invalid), false, `event ${eventId} rejects a mismatched native row`);
    }
  }

  const unknownMappedLabel = game();
  unknownMappedLabel.disciples[0].nativeHistoryEvents = [{
    eventId: 29,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: '第 1 年 1 月上旬',
    nativeYearKnown: true,
    nativeYear: 8,
    nativeJobType: 7,
    breakthroughChanceIncrease: 5,
    payload: [29, 7, 5],
    payloadOffset: 1,
    nativeInputPayload: [8, 29, 7, 5],
  }];
  assert.equal(isValidGameSave(unknownMappedLabel), true,
    'the native writer can save a job integer even when its local text label is unknown');
});
