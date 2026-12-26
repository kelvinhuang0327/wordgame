import test from 'node:test';
import assert from 'node:assert/strict';
import * as engine from '../src/game.mjs';
import { EQUIPMENT_TIERS, EXPLORATION_TARGETS, PILL_CATALOG } from '../src/data.mjs';
import { getNextStepAdvice, getStarterChecklist } from '../src/next-step-advice.mjs';
import { freshGame } from './helpers/next-step-scenarios.mjs';

const {
  advanceSeason, assignJob, assignPeakMaster, assignSectMaster, assignWorkManager, breakthroughRate, createGame,
  getDisciple, getExplorationStatus, getFightTeamStats, getNativeFightPreviewTeam, getPeakMaster,
  getProductionTargetUnlock, getWorkManager, healAll, isValidGameSave, migrateGameSave, passLegacy, setBookWriter,
  setExplorationDeputy, setExplorationLeader, setExplorationTarget, setNativeChampionshipMasterSelection,
  setNativeFightTeamMember, setNativeW2SlotRole, setProductionTarget,
} = engine;

const DEPARTED_ID = 2;

/** A new sect (founder is person 0) plus one present and one departed disciple. */
function sect() {
  const game = freshGame();
  const [founder] = game.disciples;
  Object.assign(founder, { attack: 40, maxAttack: 40, nativeCombatStatsInitialized: true });
  for (const id of [1, DEPARTED_ID]) {
    game.disciples.push({ ...structuredClone(founder), id, name: `弟子${id}`, nativeJob: 0, job: 'cultivate', nativeDojob1: false });
  }
  game.disciples[DEPARTED_ID].leave = true;
  return game;
}

/** The same roster without native ledgers, as local saves made before they existed. */
function ledgerlessSect() {
  const game = sect();
  delete game.nativeSaveMaps;
  game.nativeFloats = null;
  return game;
}

// `none`: the value means "nobody"; `present`: someone who can hold a role.
const IDS = [
  { label: '編號 0', id: 0, present: 0 },
  { label: '編號 1', id: 1, present: 1 },
  { label: '畫面送來的字串 0', id: '0', present: 0 },
  { label: '畫面送來的字串 1', id: '1', present: 1 },
  { label: 'null', id: null, none: true },
  { label: 'undefined', id: undefined, none: true },
  { label: '空字串', id: '', none: true },
  { label: '-1', id: -1, none: true },
  { label: '字串 -1', id: '-1', none: true },
  { label: '不存在的編號', id: 99 },
  { label: '不是編號', id: 'x' },
  { label: '已離開的人', id: DEPARTED_ID, departed: true },
].map((row) => ({ present: null, none: false, departed: false, ...row }));

for (const { label, id, present, none, departed } of IDS) {
  test(`person lookup: ${label}`, () => {
    assert.equal(getDisciple(sect(), id)?.id ?? null, departed ? DEPARTED_ID : present);
    assert.equal(engine.toPersonId(id), none || id === 'x' ? null : Number(id));
    assert.equal(engine.isNoPerson(id), none);
  });

  test(`exploration leader: ${label}`, () => {
    for (const targetId of [EXPLORATION_TARGETS[0].id, 'lock-tower']) {
      // The tower page is only a roster preview and lists departed people too.
      const expected = departed && targetId === 'lock-tower' ? DEPARTED_ID : present;
      const saved = sect();
      setExplorationTarget(saved, targetId);
      saved.exploration.teamsByTarget[targetId] = { leaderId: id, deputyIds: [] };
      assert.equal(getExplorationStatus(saved).leader?.id ?? null, expected, `${targetId} reads the saved leader`);

      const chosen = sect();
      setExplorationTarget(chosen, targetId);
      assert.equal(setExplorationLeader(chosen, id).ok, none || expected !== null);
      assert.equal(chosen.exploration.teamsByTarget[targetId].leaderId, expected);
      assert.equal(getExplorationStatus(chosen).leader?.id ?? null, expected);
    }
  });

  test(`exploration deputy: ${label}`, () => {
    const targetId = EXPLORATION_TARGETS[0].id;
    const saved = sect();
    saved.exploration.teamsByTarget[targetId] = { leaderId: null, deputyIds: [id] };
    assert.deepEqual(getExplorationStatus(saved).deputies.map((person) => person.id), present === null ? [] : [present]);
    const chosen = sect();
    assert.equal(setExplorationDeputy(chosen, id, true).ok, present !== null);
    assert.deepEqual(chosen.exploration.teamsByTarget[targetId].deputyIds, present === null ? [] : [present]);
    // An empty leader seat must not block person 0 from becoming a deputy.
    if (none) {
      chosen.exploration.teamsByTarget[targetId].leaderId = id;
      assert.equal(setExplorationDeputy(chosen, 0, true).ok, true);
    }
  });

  test(`fight team and healing: ${label}`, () => {
    const game = sect();
    game.sectMasterId = id;
    assert.deepEqual(getNativeFightPreviewTeam(game), present === 0 ? [0] : [], 'only a recorded sect master joins by role');
    assert.deepEqual(getFightTeamStats(game, []).members.map((person) => person.id), present === 0 ? [0] : []);

    const team = sect();
    team.sectMasterId = 1;
    const listed = getFightTeamStats(team, [id]).members.map((person) => person.id);
    assert.equal(listed.includes(0), present === 0);
    const hurt = sect();
    hurt.disciples[0].attack = 1;
    hurt.resources.pillItems = { 0: 50 };
    hurt.nativeFloats.dan0 = 50;
    assert.equal(healAll(hurt, [id]).ok, present === 0);
    assert.equal(hurt.disciples[0].attack > 1, present === 0);
    // The founder is the sect master, so only disciple 1 can be toggled here.
    assert.equal(setNativeFightTeamMember(sect(), id, true), present === 1);
  });

  test(`appointments: ${label}`, () => {
    const handover = sect();
    assert.equal(assignSectMaster(handover, id), present !== null);
    assert.equal(handover.sectMasterId, present ?? 0);
    const other = sect();
    assignSectMaster(other, 1);
    assert.equal(assignSectMaster(other, id), present !== null);
    assert.equal(other.sectMasterId, present ?? 1, 'an empty choice never hands the sect to person 0');

    for (const build of [sect, ledgerlessSect]) {
      const peaks = build();
      peaks.disciples[1].nativeJob = 500; // the native chooser only lists people who hold a role
      assert.equal(assignPeakMaster(peaks, 5, id), none || present !== null);
      assert.equal(getPeakMaster(peaks, 5)?.id ?? null, present);

      const workshop = build();
      assert.equal(assignJob(workshop, id, 'alchemy', 0), present !== null);
      assignJob(workshop, 0, 'alchemy', 0);
      assignJob(workshop, 1, 'alchemy', 0);
      assert.equal(assignWorkManager(workshop, 'alchemy', 1, 0), true);
      assert.equal(assignWorkManager(workshop, 'alchemy', id, 0), none || present !== null);
      assert.equal(getWorkManager(workshop, 'alchemy', 0)?.id ?? null, none ? null : present ?? 1);
    }

    const captain = sect();
    Object.assign(captain.nativeSaveMaps.ints, { work21lv: 1, work2tar0: 0, work2tar0boss: 0 });
    captain.disciples[0].nativeJob = 20;
    captain.disciples[1].nativeJob = 500;
    captain.disciples[DEPARTED_ID].nativeJob = 0;
    assert.equal(setNativeW2SlotRole(captain, 0, 'captain', null, id).ok, none || present !== null);
    assert.equal(captain.nativeSaveMaps.ints.work2tar0boss, none ? -1 : present ?? 0);
  });

  test(`writer, legacy and partner: ${label}`, () => {
    const writer = sect();
    assert.equal(setBookWriter(writer, id).ok, none || present !== null);
    assert.equal(writer.bookWriterId, present);
    const stored = sect();
    stored.bookWriterId = id;
    advanceSeason(stored, () => 0.99);
    assert.equal(stored.disciples[0].nativeBookWriteProgress > 0, present === 0);

    assert.equal(passLegacy(sect(), id, 1).ok, present === 0);
    assert.equal(passLegacy(sect(), 1, id).ok, present === 0);

    const rates = sect();
    rates.disciples[1].partnerId = id;
    const partnered = breakthroughRate(rates, rates.disciples[1]).additions.some(({ label: source }) => source === '道侶扶持');
    assert.equal(partnered, present !== null || departed);
  });

  test(`championship master: ${label}`, () => {
    const game = sect();
    const candidate = { ...structuredClone(game.disciples[1]), id: 3, name: '大比候選', masterId: -1, nativeMasterKnown: true, nativeJob: 0 };
    game.disciples.push(candidate);
    game.pendingNativeChampionships = [{ candidateId: 3, masterId: -1, stage: 'candidate-selected' }];
    const result = setNativeChampionshipMasterSelection(game, 3, id);
    if (none) assert.equal(result.status, 'invalid-master-id');
    if (present === null) {
      assert.equal(result.ok, false);
      assert.equal(candidate.masterId, -1);
    }
    assert.equal(setNativeChampionshipMasterSelection(
      { ...game, pendingNativeChampionships: [{ candidateId: 0, masterId: -1, stage: 'candidate-selected' }] }, id, 1,
    ).status === 'missing-pending-candidate', present !== 0);
  });
}

test('a new sect starts with an empty exploration leader seat', () => {
  const game = freshGame();
  const status = getExplorationStatus(game);
  assert.equal(status.leader, null);
  assert.deepEqual(status.members, []);
  assert.equal(status.running, false);
  assert.match(status.blockedReason, /尚未指定隊長/);
  for (let xun = 0; xun < 3; xun += 1) advanceSeason(game, () => 0.99);
  assert.equal(getExplorationStatus(game).progress, 0, 'nobody explores until a leader is chosen');

  assert.equal(setExplorationLeader(game, '0').ok, true);
  assert.equal(getExplorationStatus(game).leader.id, 0);
  advanceSeason(game, () => 0.99);
  assert.ok(getExplorationStatus(game).progress > 0);
});

test('a save that names person 0 as leader keeps exploring after a reload', () => {
  const game = freshGame();
  setExplorationLeader(game, 0);
  advanceSeason(game, () => 0.99);
  assert.ok(isValidGameSave(game));
  const reloaded = migrateGameSave(JSON.parse(JSON.stringify(game)));
  assert.equal(getExplorationStatus(reloaded).leader.id, 0);
  assert.equal(getExplorationStatus(reloaded).progress, getExplorationStatus(game).progress);
  advanceSeason(reloaded, () => 0.99);
  assert.ok(getExplorationStatus(reloaded).progress > getExplorationStatus(game).progress);
});

test('guidance asks for an exploration leader until one is chosen', () => {
  const game = freshGame();
  const row = () => getNextStepAdvice(game).find(({ id }) => id === 'missing-leader');
  const step = () => getStarterChecklist(game).find(({ id }) => id === 'first-exploration');
  assert.match(row().title, /隊長/);
  assert.equal(row().section, 'exploration-team');
  assert.match(step().hint, /先指定隊長/);
  assert.equal(step().cta, '指定隊長');
  setExplorationLeader(game, 0);
  assert.equal(row(), undefined);
  assert.doesNotMatch(step().hint, /先指定隊長/);
});

/** One classic workshop with enough of everything for a xun, run by disciple 1. */
function workshop(jobId, build = () => createGame('工坊宗')) {
  const game = build();
  const [master, head] = game.disciples;
  for (const person of [master, head]) Object.assign(person, { realm: 9, layer: 0 });
  assignJob(game, head.id, jobId);
  game.workforceCounts[jobId] = 1;
  Object.assign(game.resources, { stones: 9999, herbs: 9999, ore: 9999 });
  for (let id = 0; id < 64; id += 1) game.resources.nativeItems[id] = 9999;
  return { game, head };
}

for (const [jobId, size] of [['alchemy', PILL_CATALOG.length], ['forge', EQUIPMENT_TIERS.length]]) {
  for (const targetId of [0, 1, size - 1]) {
    test(`${jobId} target ${targetId} only progresses under an appointed manager`, () => {
      const { game, head } = workshop(jobId);
      if (jobId === 'alchemy') assert.equal(setProductionTarget(game, jobId, targetId).ok, true);
      else game.productionTargets[jobId] = targetId;
      advanceSeason(game, () => 0.99);
      assert.equal(game.production[jobId], 0, 'no manager, no work');

      // Slot 0 is the one roster slot the workshop page appoints for.
      assert.equal(assignWorkManager(game, jobId, head.id, 0), true);
      assert.equal(getProductionTargetUnlock(game, jobId, targetId).unlocked, true);
      assert.equal(setProductionTarget(game, jobId, targetId).ok, true);
      advanceSeason(game, () => 0.99);
      const progress = game.production[jobId];
      assert.ok(progress > 0, 'an appointed manager starts the work');
      assert.equal(game.productionByTarget[jobId][targetId], progress);

      assert.equal(assignWorkManager(game, jobId, '', 0), true);
      advanceSeason(game, () => 0.99);
      assert.equal(game.production[jobId], progress, 'work stops when the seat is empty again');
      assert.ok(!getNextStepAdvice(game).some(({ id }) => id === 'short-materials'));
    });
  }

  test(`${jobId} keeps working for a manager an older save filed under the target`, () => {
    const { game, head } = workshop(jobId);
    assert.equal(assignWorkManager(game, jobId, head.id, 1), true);
    assert.equal(setProductionTarget(game, jobId, 1).ok, true);
    advanceSeason(game, () => 0.99);
    assert.ok(game.production[jobId] > 0);
    assert.equal(engine.getProductionManager(game, jobId).id, head.id);
    assert.equal(engine.getProductionManagerSlot(game, jobId), 1);
  });
}

test('a locked forge tier names the missing realm even when person 0 is in charge', () => {
  const game = ledgerlessSect();
  assignJob(game, 0, 'forge');
  assignWorkManager(game, 'forge', 0, 0);
  const access = getProductionTargetUnlock(game, 'forge', EQUIPMENT_TIERS.length - 1);
  assert.equal(access.unlocked, false);
  assert.equal(access.controllerId, 0);
  assert.doesNotMatch(setProductionTarget(game, 'forge', EQUIPMENT_TIERS.length - 1).message, /先委任/);
});
