import { createGame, setExplorationLeader, setExplorationTarget } from '../../src/game.mjs';

/** The start screen's founder-only sect. */
export function freshGame(name = '建議測試宗') {
  return createGame(name, {
    initialTraits: [],
    founderNameParts: { namel: '測', namef: '試' },
    founderSexCode: 3,
    founderAppearance: [0, 3, ...Array(20).fill(0)],
  });
}

/** A native-ledger sect with settled combat stats, no merit left and stones in hand. */
function settled({ stones = 60, ints = {}, floats = {}, flags = {}, exploring = false, leader = 0 } = {}) {
  const game = freshGame();
  const [founder] = game.disciples;
  founder.attack = founder.maxAttack = 40;
  founder.nativeCombatStatsInitialized = true;
  Object.assign(game, { seasonCount: 5, month: 2, xun: 3 });
  game.nativeSaveMaps.sf.gongde = 0;
  Object.assign(game.nativeSaveMaps.ints, ints);
  Object.assign(game.nativeSaveMaps.flags, flags);
  game.nativeFloats = { money: stones, ...floats };
  game.nativeSaveMaps.floats = { ...game.nativeFloats };
  game.resources.stones = stones;
  // The founder cannot lead the last realm, so that team is staffed but not on its way.
  if (!exploring) setExplorationTarget(game, 'realm-7');
  setExplorationLeader(game, leader);
  return game;
}

function addDisciple(game, overrides = {}) {
  const person = structuredClone(game.disciples[0]);
  Object.assign(person, { id: game.disciples.length, name: `弟子${game.disciples.length}`, job: 'cultivate', nativeJob: 0 }, overrides);
  game.disciples.push(person);
  return person;
}

/** The older starter roster without native ledgers, with both field managers and a leader in place. */
function classic({ managed = true, leader = 2 } = {}) {
  const game = createGame('舊制測試宗');
  setExplorationLeader(game, leader);
  if (managed) {
    game.disciples[1].nativeJob = 30;
    game.disciples[3].nativeJob = 40;
  }
  return game;
}

/**
 * Every row lists the exact advice IDs in display order, plus the first row's
 * destination. `title`/`reason` are matched against the first row.
 */
export const SCENARIOS = [
  {
    name: '剛開局：還沒有人帶隊去秘境',
    build: freshGame,
    expect: ['missing-leader', 'upgrade-available'], first: { tab: 'exploration', section: 'exploration-team', title: /還沒有隊長/ },
  },
  {
    name: '剛指定隊長：武力尚未結算，不誤報靈石',
    build: () => {
      const game = freshGame();
      setExplorationLeader(game, 0);
      return game;
    },
    expect: ['upgrade-available'], first: { tab: 'production', section: 'gongde', title: /功德設施/ },
  },
  {
    name: '旬費快付不出來又沒有隊長，只提醒一次',
    build: () => {
      const game = settled({ stones: 50, exploring: true, leader: null });
      addDisciple(game, { nativeLevelL: 2 });
      return game;
    },
    expect: ['low-stones', 'idle-disciples'], first: { tab: 'exploration', section: 'exploration-team', reason: /還沒有隊長/ },
  },
  {
    name: '隊長離宗後需要重新指定',
    build: () => {
      const game = settled({ stones: 60, exploring: true, leader: null });
      addDisciple(game, { job: 'guard', nativeJob: -1 });
      setExplorationLeader(game, 1);
      game.disciples[1].leave = true;
      return game;
    },
    expect: ['missing-leader'], first: { tab: 'exploration', section: 'exploration-team', title: /還沒有隊長/ },
  },
  {
    name: '原生名冊槽已有領隊，不再要求指定隊長',
    build: () => {
      const game = settled({ exploring: true, leader: null, ints: { work21lv: 1, work2tar0: 0, work2tar0boss: 0 } });
      game.disciples[0].nativeJob = 20;
      return game;
    },
    expect: ['all-clear'], first: { tab: 'overview', section: 'next-season' },
  },
  {
    name: '沒有急事',
    build: () => settled({ exploring: true }),
    expect: ['all-clear'], first: { tab: 'overview', section: 'next-season', title: /沒有急事/ },
  },
  {
    name: '靈石見底又沒有隊伍在外',
    build: () => settled({ stones: 3 }),
    expect: ['low-stones'], first: { tab: 'exploration', section: 'exploration-team', reason: /剩 3 枚.*沒有固定進帳/ },
  },
  {
    name: '旬費快付不出來，庫房有材料可賣',
    build: () => {
      const game = settled({ stones: 50, exploring: true, floats: { grass0: 9 } });
      addDisciple(game, { nativeLevelL: 2 });
      return game;
    },
    expect: ['low-stones', 'idle-disciples'], first: { tab: 'market', section: 'market-goods', reason: /約撐 5 旬/ },
  },
  {
    name: '旬費快付不出來，也沒東西可賣',
    build: () => {
      const game = settled({ stones: 50, exploring: true });
      addDisciple(game, { nativeLevelL: 2 });
      return game;
    },
    expect: ['low-stones', 'idle-disciples'], first: { tab: 'exploration', section: 'exploration-team', reason: /完成後才有靈石/ },
  },
  {
    name: '伏魔峰收入蓋過旬費，靈石不算快用完',
    build: () => {
      const game = settled({ stones: 5, ints: { w2: 100 } });
      addDisciple(game, { nativeLevelL: 1 });
      return game;
    },
    expect: ['idle-disciples'], first: { tab: 'production', section: 'assignments', title: /弟子1還沒有職務/ },
  },
  {
    name: '兩位空閒弟子；巡守、客卿、離宗、飛升與靈寵不算',
    build: () => {
      const game = settled({ stones: 60, exploring: true });
      addDisciple(game);
      addDisciple(game);
      addDisciple(game, { job: 'guard', nativeJob: -1 });
      addDisciple(game, { guest: true });
      addDisciple(game, { leave: true });
      addDisciple(game, { fly: true, alive: false });
      addDisciple(game, { isPet: true });
      return game;
    },
    expect: ['idle-disciples'], first: { tab: 'production', section: 'assignments', title: /2 位弟子還沒有職務/ },
  },
  {
    name: '舊制開局：藥田與礦道都沒有主管',
    build: () => classic({ managed: false }),
    expect: ['missing-manager'], first: { tab: 'production', section: 'work-manager-herbs', title: /藥田、礦道沒有主管/ },
  },
  {
    name: '舊制：主管都在任就不再提醒',
    build: () => classic(),
    expect: ['all-clear'], first: { tab: 'overview', section: 'next-season' },
  },
  {
    name: '原生工坊：器閣有名冊槽但沒有樓主',
    build: () => settled({ exploring: true, ints: { work61lv: 1 }, floats: { rock0: 50 } }),
    expect: ['missing-manager'], first: { tab: 'production', section: 'work-manager-forge', title: /器閣沒有主管/ },
  },
  {
    name: '舊制丹閣缺藥材',
    build: () => {
      const game = classic();
      Object.assign(game.disciples[0], { realm: 2, layer: 0 });
      game.productionTargets.alchemy = 3;
      game.productionByTarget.alchemy = { 0: 0, 3: 0 };
      Object.assign(game.disciples[1], { job: 'alchemy', nativeJob: 53 });
      game.workforceCounts.alchemy = 1;
      game.workforceCounts.herbs = 0;
      game.resources.herbs = 0;
      return game;
    },
    expect: ['short-materials'], first: { tab: 'market', section: 'market-goods', title: /工坊缺月下草/ },
  },
  {
    name: '舊制丹閣每旬吃掉靈石',
    build: () => {
      const game = classic();
      Object.assign(game.disciples[1], { job: 'alchemy', nativeJob: 50 });
      Object.assign(game.workforceCounts, { alchemy: 4, herbs: 0 });
      Object.assign(game.resources, { stones: 20, herbs: 0, ore: 0 });
      return game;
    },
    expect: ['low-stones'], first: { tab: 'exploration', section: 'exploration-team', reason: /剩 20 枚.*約撐 5 旬/ },
  },
  {
    name: '原生工坊計數付不出青玉',
    build: () => settled({ exploring: true, ints: { w6: 5 }, floats: { rock0: 0 }, stones: 60 }),
    prepare: (game) => { game.workforceCounts.forge = 5; },
    expect: ['short-materials'], first: { tab: 'market', section: 'market-goods', title: /工坊缺青玉/ },
  },
  {
    name: '靈石足夠升主峰',
    build: () => settled({ exploring: true, stones: 70 }),
    expect: ['upgrade-available'], first: { tab: 'production', section: 'main-peak', title: /升級：主峰/ },
  },
  {
    name: '升主峰會吃掉旬費，不建議',
    build: () => {
      const game = settled({ exploring: true, stones: 130 });
      addDisciple(game, { nativeLevelL: 2 });
      return game;
    },
    expect: ['idle-disciples'], first: { tab: 'production', section: 'assignments' },
  },
  {
    name: '青玉足夠升護山大陣',
    build: () => settled({ exploring: true, floats: { rock0: 100 } }),
    expect: ['upgrade-available'], first: { tab: 'production', section: 'work-unlock', title: /營建新工作峰、護山大陣/ },
  },
  {
    name: '已營建的百器峰可以升級',
    build: () => settled({ exploring: true, stones: 80, ints: { work0lv: 9 }, flags: { work6build: true } }),
    expect: ['upgrade-available'], first: { tab: 'production', section: 'work-building-forge', title: /升級：百器峰/ },
  },
  {
    name: '待處理的拜師請求排第一',
    build: () => {
      const game = classic({ managed: false });
      game.nativeAutoSelectMode = 0;
      game.disciples.push({
        ...structuredClone(game.disciples[3]),
        id: 5, name: '復仇少年', job: 'cultivate', nativeJob: 0, age: 17, alive: false, onevent: true, enemy0: 2, nativeLevelL: 0, nativeLevelS: 3,
      });
      game.pendingNativeAutoRecruitments = [{ eventId: 164, callerId: 1, newPersonId: 5, targetPersonId: 2 }];
      return game;
    },
    expect: ['pending-choice', 'missing-manager'], first: { tab: 'overview', section: 'pending-choice', title: /1 件事等你決定/ },
  },
  {
    name: '掌門離宗，需要接任人選',
    build: () => {
      const game = classic();
      game.disciples[0].leave = true;
      return game;
    },
    expect: ['pending-choice'], first: { tab: 'disciples', section: 'sect-master', title: /掌門之位空著/ },
  },
  {
    name: '同時超過三件事只留最急的三件',
    build: () => {
      const game = settled({ stones: 5, ints: { work61lv: 1, w6: 5 }, floats: { rock0: 0 } });
      addDisciple(game, { nativeLevelL: 2 });
      game.workforceCounts.forge = 5;
      game.nativeSaveMaps.sf.gongde = 3;
      return game;
    },
    expect: ['low-stones', 'missing-manager', 'short-materials'], first: { tab: 'exploration', section: 'exploration-team', reason: /撐不過下一旬/ },
  },
].map(({ build, prepare, ...row }) => ({
  ...row,
  build: () => {
    const game = build();
    prepare?.(game);
    return game;
  },
}));
