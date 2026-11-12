export const REALMS = [
  '練氣', '築基', '金丹', '元嬰', '出竅', '分神', '合體', '渡劫', '大乘', '飛升',
];

export const TEN_LEVEL_STAGE_NAMES = [
  '初階', '二階', '三階', '四階', '五階', '六階', '七階', '八階', '九階', '大圓滿',
];

export const FOUR_LEVEL_STAGE_NAMES = ['前期', '中期', '後期', '大圓滿'];

// Exact dns.exp values used by person.canlvup as exp[_level_l].
export const NATIVE_LEVEL_UP_THRESHOLDS = Object.freeze([100, 218, 810, 1260, 2520, 6480, 10040, 43200, 144000, 144000]);

// Exact dns.apprentice values from the installed native binary; index is _level_l.
export const NATIVE_AUTO_RECRUITMENT_APPRENTICE_LIMITS = Object.freeze([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9]);

// Exact native _linggen indices from the Traditional Chinese localization.
export const LINGGEN_GRADES = [
  '變異天靈根', '天靈根', '變異靈根', '單靈根', '雙靈根', '三靈根', '四靈根', '雜靈根',
];

// Exact arrays mapped from dns.exp and dns.lvup in the installed 1.368 binary.
// dns.lvup is jagged: its native rows contain 10, 10, then eight rows of 4 values.
export const PROTOTYPE_CONFIG = {
  expThresholds: [...NATIVE_LEVEL_UP_THRESHOLDS],
  breakthroughRates: [
    [100, 95, 90, 85, 80, 75, 70, 65, 60, 65],
    [60, 58, 56, 54, 52, 50, 48, 46, 44, 50],
    [40, 35, 30, 35],
    [30, 25, 20, 25],
    [20, 16, 12, 17],
    [15, 13, 11, 16],
    [10, 9, 8, 13],
    [9, 8, 7, 12],
    [8, 7, 6, 11],
    [8, 7, 6, 11],
  ],
  // Exact scalar constants read from dns..cctor in the installed native binary.
  danBuff: 5,
  partnerBuff: 5,
  // The production rate is still an unverified prototype estimate.
  baseExpPerSeason: 14,
};

// The native table shape and the Traditional Chinese language data agree on
// the two sets of sublevel labels used by the original progression system.
export const REALM_STAGES = PROTOTYPE_CONFIG.breakthroughRates.map((row) => (
  row.length === TEN_LEVEL_STAGE_NAMES.length ? TEN_LEVEL_STAGE_NAMES : FOUR_LEVEL_STAGE_NAMES
));

export const SEASONS = ['春', '夏', '秋', '冬'];

// Names and subtypes are taken from the installed game's Traditional Chinese
// localization table (equip0–equip4, equip00–equip45, and mlevel0–mlevel7).
export const EQUIPMENT_CATEGORIES = [
  { id: 0, name: '髮冠', subtypes: ['冠', '釵', '笄', '簪'] },
  { id: 1, name: '衣甲', subtypes: ['甲', '裙', '袍', '衣'] },
  { id: 2, name: '鞋履', subtypes: ['靴', '履', '鞋', '屐'] },
  { id: 3, name: '佩飾', subtypes: ['玉佩', '瓔珞', '戒指', '手環'] },
  { id: 4, name: '武器', subtypes: ['劍', '刀', '槍', '錘', '絲帶', '拂塵'] },
];

export const EQUIPMENT_TIERS = ['荒階', '洪階', '宙階', '宇階', '黃階', '玄階', '地階', '天階'];

// Exact Traditional Chinese `soulname` TextAsset list used by equip.initname.
// Duplicate entries are preserved because native Random.Range selects by index.
export const NATIVE_EQUIPMENT_NAME_SUFFIX_POOL = Object.freeze(
  '小,風,花,雪,月,雷,冰,金,木,水,火,土,晶,靈,荔,貝,祝,米,鳳,凰,龍,石,草,葉,野,司,蘇,素,宿,舒,畢,赤,橙,綠,青,蘭,藍,紫,白,黑,烏,艾,巴,文,雲,雨,霞,霧,非,霏,零,凌,孤,海,河,江,流,湖,墨,廣,師,義,元,危,薇,迦,光,道,玄,魚,城,羽,郁,雅,古,言,清,卿,信,業,廉,蓮,源,炎,泉,小,霜,懷,清,霽,塵,暗,露'.split(','),
);

export const EQUIPMENT_EFFECTS = [
  '修煉效率加成', '修煉絕對值加成', '武力加成', '武力絕對值加成',
  '種植效率加成', '採礦效率加成', '煉丹效率加成', '煉器效率加成',
  '突破機率增加', '死亡機率減少', '探索速度增加',
];

// Exact primitive values recovered from dns.equipeffectbase, dns.equipeffectbasem,
// and dns.effectlength. These values are consumed by equip.createquip.
export const NATIVE_EQUIPMENT_EFFECT_BASE = [
  3, 0, 3, 5, 3, 3, 3, 3, 0.5, -0.05000000074505806, 3, 2, 2,
];
export const NATIVE_EQUIPMENT_EFFECT_MULTIPLIER = 3;
export const NATIVE_EQUIPMENT_EFFECT_LENGTH = 11;
// Exact dns.legacyeffectbase values used by root.creatlegacy in build 1.368.
export const NATIVE_LEGACY_EFFECT_BASE = [100, 0, 100, 0, 100, 100, 100, 100, 30, -10, 100];
// person._effect0/_effect1/_effect2 are each allocated with eleven Single slots.
export const NATIVE_PERSON_EFFECT_LENGTH = 11;
// root.rooteffect is also allocated with dns.effectlength (11) in root..ctor.
export const NATIVE_ROOT_EFFECT_LENGTH = 11;

// Static dns..cctor work-rate floats recovered from the shipped ARM64 binary.
// These are per native update multipliers. root.mainloop0 calls root.ctoday once
// before root.addday, so cw2speed–cw6speed each run once per game xun. Imported
// maps apply their recovered fixed flows; new-game defaults and visible inventory
// conversion remain estimates.
export const NATIVE_WORK_RATES = Object.freeze({
  work2_money: 0.02,
  work2_people: 0.02,
  work3_grass: 0.02,
  work4_rock: 0.02,
  work5_drug: 0.01,
  work5_grass: 0.04,
  work6_money: 0.16,
  work6_rock: 0.04,
});

// Exact polling intervals recovered from dns.waittime in the native binary.
// Labels come from the shipped Chinese localization resource's speed0–speed3.
export const NATIVE_GAME_SPEEDS = Object.freeze([
  Object.freeze({ index: 0, key: 'speed0', label: '快', waitSeconds: 0.5 }),
  Object.freeze({ index: 1, key: 'speed1', label: '普通', waitSeconds: 1 }),
  Object.freeze({ index: 2, key: 'speed2', label: '慢', waitSeconds: 2 }),
  Object.freeze({ index: 3, key: 'speed3', label: '很慢', waitSeconds: 4 }),
]);

// Native dns.savetime values are countdowns in root.dayevent invocations. The
// Traditional Chinese labels come from the shipped time0..time3 resources;
// the UI stores only the selected array index under root.ints["savetime"].
export const NATIVE_AUTO_SAVE_INTERVALS = Object.freeze([
  Object.freeze({ index: 0, key: 'savetime', displayLabel: '每1年', dayEventCalls: 36 }),
  Object.freeze({ index: 1, key: 'savetime', displayLabel: '每5年', dayEventCalls: 180 }),
  Object.freeze({ index: 2, key: 'savetime', displayLabel: '每30年', dayEventCalls: 1080 }),
  Object.freeze({ index: 3, key: 'savetime', displayLabel: '每100年', dayEventCalls: 3600 }),
]);

// root.autoselect uses dns.autoselecttime and a one-second WaitForSeconds loop.
// In the installed 1.368 build, the paired dns..cctor static fields at +0x170
// are autoselecttime=60 and fueffect=-1. root.startgame initializes
// sf["autoselect"] to 1: that mode immediately sends the supplied no callback;
// mode 0 shows the countdown and sends that callback when it expires.
export const NATIVE_RELATIONSHIP_CHOICE_COUNTDOWN_SECONDS = 60;
export const NATIVE_AUTOSELECT_MODE = Object.freeze({ countdown: 0, immediate: 1 });
export const NATIVE_DEFAULT_AUTOSELECT_MODE = NATIVE_AUTOSELECT_MODE.immediate;

// root.startgame initializes these settings in root.sf. The callback paths
// also write root.sf; ints.* is only a compatibility fallback for old saves.
// gongde is only the base term; root.cgongde adds the leader's dns.lg_gd term.
export const NATIVE_FRESH_START_SF_DEFAULTS = Object.freeze({
  gongde: 3,
  autoselect: NATIVE_DEFAULT_AUTOSELECT_MODE,
  gamespeed: 1,
  savetime: 1,
});

// root.rereward's hash-pinned selector maps type 0/1 directly and types 2–17
// through g0–g7 and r0–r7 in the installed Traditional Chinese localization.
export const NATIVE_RESOURCE_LABELS = Object.freeze({
  0: '靈石',
  1: '庇護民眾',
  2: '月下草',
  3: '赤紅靈果',
  4: '凝露花',
  5: '混元根',
  6: '無根玄葉',
  7: '狐哭竹',
  8: '煙雲錦芝',
  9: '七寶靈枝',
  10: '青玉',
  11: '銅晶',
  12: '玄鐵',
  13: '黑金',
  14: '曜紅金木',
  15: '凝靈軟石',
  16: '亂紋蒼玉',
  17: '九棱玄晶',
});

// Traditional Chinese family resource values used by native event34 prompt
// composition (fami0–fami17; some IDs have no localized key in this build).
export const NATIVE_FAMILY_NAMES = Object.freeze({
  0: '異界',
  1: '鄉野農民',
  2: '修真世家',
  3: '皇室',
  4: '妙音門',
  5: '萬劍山',
  6: '星機閣',
  7: '魔域',
  10: '合歡宗',
  12: '藥王谷',
  16: '大自在殿',
  17: '十萬大山',
});

// Hash-pinned root.ccrect0 independently shows fightreward IDs written to
// these same float keys. Keep both tables separate because their evidence
// comes from different native settlement paths.
export const NATIVE_FIGHT_REWARD_LEDGER_KEYS = Object.freeze({
  0: 'money',
  1: 'people',
  2: 'grass0',
  3: 'grass1',
  4: 'grass2',
  5: 'grass3',
  6: 'grass4',
  7: 'grass5',
  8: 'grass6',
  9: 'grass7',
  10: 'rock0',
  11: 'rock1',
  12: 'rock2',
  13: 'rock3',
  14: 'rock4',
  15: 'rock5',
  16: 'rock6',
  17: 'rock7',
});

// root.cwtime(type: 2) work2reward ledger keys, independently recovered.
export const NATIVE_SECRET_REALM_REWARD_LEDGER_KEYS = Object.freeze({
  0: 'money',
  1: 'people',
  2: 'grass0',
  3: 'grass1',
  4: 'grass2',
  5: 'grass3',
  6: 'grass4',
  7: 'grass5',
  8: 'grass6',
  9: 'grass7',
  10: 'rock0',
  11: 'rock1',
  12: 'rock2',
  13: 'rock3',
  14: 'rock4',
  15: 'rock5',
  16: 'rock6',
  17: 'rock7',
});
// Compatibility alias retained for earlier consumers of the combat mapping.
export const NATIVE_REWARD_RESOURCE_LABELS = NATIVE_RESOURCE_LABELS;

// Exact primitive tables recovered from the installed 1.368 native binary.
// Tuple tables store [resourceType, amount] pairs. root.rereward display names
// are known for IDs 0–17; a display label does not establish ledger semantics.
export const NATIVE_GAME_TABLES = {
  // dns.houselvup: each level of the main-peak/building contribution adds 30
  // outer-disciple slots; root.cwaimen also uses this value in waimenmax help.
  houselvup: 30,
  // person.canlvup checks person._exp >= dns.exp[person._level_l].
  exp: NATIVE_LEVEL_UP_THRESHOLDS,
  // dns.fighttime is 6; its field offset matches the denominator read by
  // root.gofight for progress sizing. This cross-reference is derived.
  fighttime: 6,
  fightatk: [20, 160, 1600, 8000, 50000, 300000, 1000000, 5000000],
  fightreward: [
    [0, 100, 1, 10, 2, 100, 10, 100],
    [0, 500, 1, 30, 2, 400, 10, 400, 3, 30, 11, 30],
    [0, 1000, 1, 90, 2, 1000, 10, 1000, 3, 100, 11, 100, 4, 30, 12, 30],
    [0, 2500, 1, 200, 3, 350, 11, 350, 4, 100, 12, 100, 5, 30, 13, 30],
    [0, 4000, 1, 300, 4, 350, 12, 350, 5, 100, 13, 100, 6, 30, 14, 30],
    [0, 16000, 1, 400, 5, 350, 13, 350, 6, 100, 14, 100, 7, 30, 15, 30],
    [0, 64000, 1, 500, 6, 350, 14, 350, 7, 100, 15, 100, 8, 30, 16, 30],
    [0, 300000, 1, 1000, 7, 350, 15, 350, 8, 100, 16, 100, 9, 30, 17, 30],
  ],
  // Native work2atk gives the displayed minimum-attack threshold for each
  // ordinary secret realm. Lock Tower uses a separate boss-selection path.
  work2atk: [20, 160, 1600, 8000, 50000, 300000, 1000000, 5000000],
  work2reward: [
    [0, 100, 2, 5, 10, 5],
    [0, 500, 2, 15, 10, 15, 3, 3, 11, 3],
    [0, 1000, 2, 35, 10, 35, 3, 10, 11, 10, 4, 3, 12, 3],
    [0, 2500, 3, 35, 11, 35, 4, 10, 12, 10, 5, 3, 13, 3],
    [0, 4000, 4, 35, 12, 35, 5, 10, 13, 10, 6, 3, 14, 3],
    [0, 16000, 5, 35, 13, 35, 6, 10, 14, 10, 7, 3, 15, 3],
    [0, 64000, 6, 35, 14, 35, 7, 5, 15, 5, 8, 1, 16, 1],
    [0, 300000, 7, 35, 15, 35, 8, 5, 16, 5, 9, 1, 17, 1],
  ],
  baseatk: [
    [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
    [20, 22, 24, 26, 28, 30, 32, 34, 36, 38],
    [160, 180, 200, 220],
    [1600, 1800, 2000, 2200],
    [8000, 10000, 12000, 14000],
    [50000, 60000, 70000, 80000],
    [300000, 340000, 380000, 420000],
    [1000000, 1100000, 1200000, 1300000],
    [5000000, 6000000, 7000000, 8000000],
    [5000000, 6000000, 7000000, 8000000],
  ],
  // Exact dns.danger values from the target build's Int32 FieldRVA array.
  danger: [0, 1, 2, 3, 4, 5, 10, 20, 30, 0],
  // Exact dns.lg_atkmax values, indexed by person._linggen (0..7).
  lg_atkmax: [180, 150, 130, 100, 100, 100, 100, 100],
  // Exact dns.lg_exp values, used by person.cday to derive the per-xun rate.
  lg_exp: [180, 150, 130, 100, 90, 80, 70, 60],
  age: [
    [100, 100, 100, 100, 100, 100, 100, 100, 100, 100],
    [150, 155, 160, 165, 170, 175, 180, 185, 190, 190],
    [250, 280, 300, 300], [400, 450, 500, 500], [700, 800, 900, 900],
    [1500, 1700, 1900, 1900], [2500, 3000, 3500, 3500],
    [5000, 6000, 7000, 7000], [10000, 12000, 14000, 14000],
    [10000, 12000, 14000, 14000],
  ],
  // dns.peoples is indexed by a person's native _level_l in root.showinfo0;
  // the localized label identifies these values as protected-population caps.
  peoples: [100, 1000, 2000, 4000, 8000, 16000, 32000, 64000, 128000, 300000, 300000],
  worktime: [
    [], [],
    [30, 180, 600, 1800, 3600, 7200, 14400, 36000],
    [0.10000000149011612, 0.05000000074505806, 0.019999999552965164, 0.0010000000474974513, 0.0006000000284984708, 0.0003000000142492354, 0.00009999999747378752, 0.000039999998989515007],
    [0.10000000149011612, 0.05000000074505806, 0.019999999552965164, 0.0010000000474974513, 0.0006000000284984708, 0.0003000000142492354, 0.00009999999747378752, 0.000039999998989515007],
    [3, 10, 30, 60, 300, 600, 900, 1200, 2400, 3600, 7200],
    [60, 300, 1200, 2400, 4500, 9000, 18000, 36000],
  ],
  // dns.equiptime has its own verified FieldRVA (+0x328), separate from
  // worktime[6] despite the identical values. Hash-pinned managed-code scans
  // found no direct consumer; keep the table without inferring gameplay use.
  equiptime: [60, 300, 1200, 2400, 4500, 9000, 18000, 36000],
  worklock: [
    [], [],
    [0, 1, 2, 3, 4, 5, 6, 7],
    [0, 1, 2, 3, 4, 5, 6, 7],
    [0, 1, 2, 3, 4, 5, 6, 7],
    [0, 1, 1, 2, 2, 3, 4, 5, 6, 7, 7],
    [0, 1, 2, 3, 4, 5, 6, 7],
  ],
  // dns.getbdc/getec selector tuples used to choose native body/eye Color32
  // palette rows; they are distinct from the palette colors themselves.
  bodycolor: [
    [0, 31, 117], [0, 80, 115], [0, 100, 110], [0, 100, 100],
    [0, 100, 90], [0, 100, 80], [0, 100, 60], [0, 100, 40],
  ],
  eyecolor: [
    [18, 160, 100], [78, 160, 100], [138, 160, 100],
    [188, 160, 100], [258, 160, 100], [328, 160, 160],
    [350, 140, 100], [0, 100, 30], [0, 0, 200],
  ],
  protcost: [
    [10, 100], [10, 1000], [11, 100], [11, 1000],
    [12, 100], [12, 1000], [13, 100], [13, 1000],
    [14, 100], [14, 1000], [15, 100], [15, 1000],
    [16, 50], [16, 500], [17, 20], [17, 200],
  ],
  // Exact native defense capacity by guard-formation level (0..16).
  protdef: [0, 10, 30, 80, 200, 800, 2000, 4000, 10000, 25000, 70000, 150000, 400000, 500000, 1200000, 2500000, 7000000],
  dancost: [
    [0, 3], [0, 50], [0, 150, 1, 3], [0, 300, 1, 90, 2, 3],
    [0, 900, 2, 90, 3, 3], [0, 3600, 3, 90, 4, 9],
    [0, 9000, 4, 90, 5, 3], [0, 27000, 5, 90, 6, 3],
    [0, 90000, 5, 300, 6, 30], [0, 270000, 6, 270, 7, 9],
    [0, 270000, 6, 270, 7, 9],
  ],
  danunlock: [
    [0, 1], [0, 1], [1, 1], [2, 1], [3, 1], [4, 1],
    [5, 1], [6, 1], [6, 100], [7, 1], [7, 1],
  ],
  equipcost: [
    [0, 180], [0, 720, 1, 18], [0, 2100, 1, 180, 2, 18],
    [0, 12600, 2, 180, 3, 18], [0, 63000, 3, 180, 4, 18],
    [0, 360000, 4, 180, 5, 18], [0, 1800000, 5, 180, 6, 18],
    [0, 7200000, 6, 180, 7, 9],
  ],
  // dns.equipsale is Int64[8]; root.saleequip indexes it by equip.level.
  equipsale: [100, 1000, 10000, 100000, 1000000, 10000000, 100000000, 1000000000],
  repaircost: [[0, 360], [1, 36], [2, 36], [3, 36], [4, 36], [5, 36], [6, 36], [7, 18]],
  equipunlock: [[0, 1], [1, 1], [2, 1], [3, 1], [4, 1], [5, 1], [6, 1], [7, 1]],
  workunlock: [
    [8, 100], [8, 1000], [8, 1000], [8, 1000],
    [8, 1000], [8, 1000], [8, 1000], [8, 100],
  ],
  equipeffectrange: [
    [
      [1, 0, 4, 5, 6, 7], [1, 0, 4, 5, 6, 7],
      [2, 0, 4, 5, 6, 7], [2, 0, 4, 5, 6, 7],
      [3, 0, 4, 5, 6, 7], [3, 0, 4, 5, 6, 7],
      [4, 0, 4, 5, 6, 7, 8], [4, 0, 4, 5, 6, 7, 8, 9],
    ],
    [
      [1, 0, 4, 5, 6, 7], [1, 0, 4, 5, 6, 7],
      [2, 0, 4, 5, 6, 7], [2, 0, 4, 5, 6, 7],
      [3, 0, 4, 5, 6, 7], [3, 0, 4, 5, 6, 7],
      [4, 0, 4, 5, 6, 7, 8], [4, 0, 4, 5, 6, 7, 8, 9],
    ],
    [
      [0, 0, 0], [0, 0, 0],
      [2, 0, 4, 5, 10], [2, 0, 4, 5, 10], [2, 0, 4, 5, 10],
      [3, 0, 4, 5, 10], [4, 0, 4, 5, 10], [4, 0, 4, 5, 10],
    ],
    [
      [1, 0, 6, 7], [1, 0, 6, 7], [2, 0, 6, 7], [2, 0, 6, 7],
      [3, 0, 6, 7, 8], [3, 0, 6, 7, 8],
      [4, 0, 6, 7, 8, 9], [4, 0, 6, 7, 8, 9],
    ],
    [
      [1, 0, 2, 3], [1, 0, 2, 3], [2, 0, 2, 3], [2, 0, 2, 3],
      [3, 0, 2, 3], [3, 0, 2, 3],
      [4, 0, 2, 3, 8], [4, 0, 2, 3, 8, 9],
    ],
  ],
};

// Exact native fields stay separate from gameplay tables until their source
// values and consumer roles are recovered. runtimeUse is recorded only when a
// hash-pinned consumer identifies the field's role.
export const NATIVE_STATIC_FIELD_CANDIDATES = Object.freeze({
  // Candidate FieldRVA arrays remain separate from NATIVE_GAME_TABLES. Some
  // now have a verified partial consumer; the unmapped-table report counts
  // only entries whose runtimeUse is still explicitly unresolved.
  unmappedArrays: Object.freeze({
    lg_gd: Object.freeze({
      declaredType: 'Int32[]', nativeFieldOffset: '0x260',
      fieldRvaSha256: 'ac68df2d1d25a03541b19b20be334cc0a5cc274ae9ac5b7bc9c1e6a74e6424c5',
      runtimeUse: 'root.cgongde adds dns.lg_gd[person._linggen] to root.sf["gongde"] and selected dns.tag_gd deltas before rendering the initial gongde total',
      staticConsumer: 'root.cgongde exact total: root.sf["gongde"] + dns.lg_gd[person._linggen] + selected-trait dns.tag_gd; fresh-start base and leader linggen inputs remain unknown',
      values: Object.freeze([-20, -15, -10, -7, -3, -1, 0, 0]),
    }),
    tag_gd: Object.freeze({
      declaredType: 'Int32[]', nativeFieldOffset: '0x290',
      fieldRvaSha256: '7a0a92f94b9cff20ec6cfa012d832dda0ce09245e8f72ac1a622cfbf424c6bf5',
      runtimeUse: 'root.cgongde adds the indexed value when the matching dns.tag_start ID is present in the new person\'s tags',
      staticConsumer: 'root.cgongde selected-trait term in the displayed gongde formula',
      values: Object.freeze([-3, -2, -1, -1, -30, -20, -10, -10, -10, -3]),
    }),
    lv_money: Object.freeze({
      declaredType: 'Single[]', nativeFieldOffset: '0x298',
      fieldRvaSha256: 'e5985aa8e08bf8c9988ce25dc9e6521804c3089066157dbb35735c32478ff06d',
      runtimeUse: 'root.ctoday charges money maintenance for persons with _job < 1 and sets nomoney from affordability; person.addday event 59 also indexes by person._level_l to compute compensation',
      staticConsumer: 'root.ctoday charges float32(dns.lv_money[person._level_l]) when money balance is greater than the fee, otherwise sets nomoney without debit; event 59 truncates float32(Random.Range(0.8f, 1.2f) * float32(truncate(dns.lv_money[person._level_l]) * 100)). Event eligibility and presentation effects remain partial',
      values: Object.freeze([0.10000000149011612, 1, 10, 100, 1000, 10000, 100000, 1000000, 10000000, 10000000]),
    }),
    saleg: Object.freeze({
      declaredType: 'Int32[]', nativeFieldOffset: '0x2c8',
      fieldRvaSha256: '4c9b11b172da79ca3ba2cdbc4e27a577ce3854632a924c90785fb03e9e9f40f9',
      runtimeUse: 'dns.cctor initializes dns.saleg and root.ctor initializes root.nsaleg from the same FieldRVA source; root.buy/root.sale index root.nsaleg by grass index',
      staticConsumer: 'The dns.cctor +0x2c8 RuntimeHelpers.InitializeArray and root.ctor +0x2a8 initialization resolve to the same ARM64 metadata usage slot at 0x1e57128 and use the same FieldRVA blob; root.buy/root.sale read root.nsaleg by grass index.',
      values: Object.freeze([4, 40, 400, 4000, 40000, 400000, 4000000, 40000000]),
    }),
    saler: Object.freeze({
      declaredType: 'Int32[]', nativeFieldOffset: '0x2d0',
      fieldRvaSha256: '4c9b11b172da79ca3ba2cdbc4e27a577ce3854632a924c90785fb03e9e9f40f9',
      runtimeUse: 'dns.cctor initializes dns.saler and root.ctor initializes root.nsaler from the same FieldRVA source; root.buy/root.sale index root.nsaler by rock index',
      staticConsumer: 'The dns.cctor +0x2d0 RuntimeHelpers.InitializeArray and root.ctor +0x2b0 initialization resolve to the same ARM64 metadata usage slot at 0x1e57128 and use the same FieldRVA blob; root.buy/root.sale read root.nsaler by rock index.',
      values: Object.freeze([4, 40, 400, 4000, 40000, 400000, 4000000, 40000000]),
    }),
    shop: Object.freeze({
      declaredType: 'Int32[]', nativeFieldOffset: '0x2e0',
      fieldRvaSha256: '38b9340100d451b1236e0f1c41ce77e794e0716495dfed5e2dc1371eb346c5dd',
      runtimeUse: 'root.buydrug indexes dns.shop by its parsed category value and branches when the root.fishes selection is greater than or equal to that entry; no negative-value rejection is established by this comparison',
      staticConsumer: 'Hash-pinned root.buydrug loads dns.shop[parsedCategory], compares the root.fishes selection, and branches when selection >= table value; root.showshop0 also reads the vector while building the store view',
      values: Object.freeze([3, 3, 10, 10, 10]),
    }),
    shopma: Object.freeze({
      declaredType: 'Int64[]', nativeFieldOffset: '0x2e8',
      fieldRvaSha256: '3d6b81a0b16b047a4f0958b5d1e1fff40c334171d32a40e450fb2b3e00f890bc',
      runtimeUse: 'root.showshop0 b__0/b__1 display shopma[index] as the per-item grass/rock reward quantity; root.buydrug0 adds shopma[index] to the matching grass{index}/rock{index} mydicfloat ledger key in the corresponding response branch',
      staticConsumer: 'Hash-pinned b__0/b__1 list construction pairs each Int64 shopma[index] with localized g{index}/r{index} item names; buydrug0 forms grass{index}/rock{index} keys, adds each shopma value to the existing float balance, and writes it back. Localization labels the count as 個 and states the purchased materials expire at reincarnation.',
      values: Object.freeze([10000000, 1000, 1000, 1000, 1000, 500, 100, 30]),
    }),
    equiptime: Object.freeze({
      declaredType: 'Int32[]', nativeFieldOffset: '0x328',
      fieldRvaSha256: '3d8307f1295bba93d41ce0f9b2f02423e5af1a8fdc414d01684d0bb299f4825e',
      valueRelationship: Object.freeze({
        numericValuesMatch: 'dns.worktime[6]',
        nativeFieldIsDistinct: true,
        semanticLinkVerified: false,
      }),
      consumerScan: 'No direct dns.equiptime field load in the 161-file Assembly-CSharp ISIL corpus and no named reference in the hash-pinned 6500-file managed ISIL corpus; reflection or runtime-generated access remains possible',
      runtimeUse: 'unresolved', values: Object.freeze([60, 300, 1200, 2400, 4500, 9000, 18000, 36000]),
    }),
    gongdeeffect: Object.freeze({
      declaredType: 'Single[]', nativeFieldOffset: '0x350',
      fieldRvaSha256: 'cabd6f2fc9ca004c0e334dac6e7821c81508ee59be0ef282d3024d76e0391d6d',
      runtimeUse: 'root.ctoday rebuilds root.rooteffect[0..10] from root.sf["gd" + index] and dns.gongdeeffect[0..10]; root.showcrect1 index 11 writes sf["gd11"], which is outside that cache loop; root.sale reads gd11 and multiplies it by dns.gongdeeffect[11] = 6; the coefficient array length must exceed 11',
      staticConsumer: 'Hash-pinned root.sale reads the gd11 string key from root.sf (root field +0xB0), then reads dns static_fields +0x350 and element 11. The shared TypeInfo slot is anchored through root.creatbook; localized gd11t says +6% per level.',
      values: Object.freeze([5, 0, 3, 0, 4, 4, 4, 4, 1, -0.25, 4, 6]),
    }),
    etypes: Object.freeze({
      declaredType: 'Int32[]', nativeFieldOffset: '0x388',
      fieldRvaSha256: '52a7570800fa89aba687c5bb39d88a31dc9ef2a796d692cb9fe635bf8ba85390',
      runtimeUse: 'dns.goldequip writes etypes[level] into equip.type while creating a level-indexed gear record; person.lvup passes its loop index',
      staticConsumer: 'dns.goldequip -> equip.type at +0x2C; exact type selector per level index is preserved, full reward/ownership path remains partial',
      values: Object.freeze([0, 3, 4, 0, 1, 2, 3, 3, 1, 4]),
    }),
    eids: Object.freeze({
      declaredType: 'Int32[]', nativeFieldOffset: '0x390',
      fieldRvaSha256: '9ef18eb38d24ae34bf0aad642c7ce04f9a19330d78d3f4796b9dbf4a360a5ead',
      runtimeUse: 'dns.goldequip writes eids[level] into equip.id while creating a level-indexed gear record; person.lvup passes its loop index',
      staticConsumer: 'dns.goldequip -> equip.id at base myobj field +0x10; exact identity per level index is preserved, full reward/ownership path remains partial',
      values: Object.freeze([99999, 99999, 99999, 99999, 99999, 99999, 99998, 99997, 99998, 99998]),
    }),
  }),
  int64Arrays: Object.freeze({
    equipsale: Object.freeze({
      declaredType: 'Int64[]',
      nativeFieldOffset: '0x2d8',
      fieldRvaSha256: '0cad2ce69449f534c699febfe2c5e194d68c61c5f7a2b86863d8dc03749c2c59',
      runtimeUse: 'root.saleequip.gross_price_by_equipment_level',
      values: Object.freeze([100, 1000, 10000, 100000, 1000000, 10000000, 100000000, 1000000000]),
    }),
  }),
  arrays: Object.freeze({
    book: Object.freeze({
      declaredType: 'Int32[]', nativeFieldOffset: '0x268',
      fieldRvaSha256: '75be9a630f6d4877a7882aaa5de079889f43d9ae4174910ff6120c81f31d2e47',
      runtimeUse: 'showchoosewriter.author_book_limit; ccrect1.stop_writer_at_limit',
      staticConsumer: 'showchoosewriter retains checklive-eligible authors only when person.books.Count < dns.book[person._level_l]; ccrect1 appends the generated book ID then clears writer when the updated count is >= the same limit',
      values: Object.freeze([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9]),
    }),
    bookeffectbase: Object.freeze({
      declaredType: 'Single[]', nativeFieldOffset: '0x360',
      fieldRvaSha256: '9430836cd9693b90dab237020fbbc0b0a1e89c0ef52cac2197b9b533ad485c28',
      runtimeUse: 'root.creatbook.effect_generation.base_by_effect_index',
      staticConsumer: 'root.creatbook selects an index from Random.Range(0, 10.99), rerolls zero-valued slots, and uses the selected dns.bookeffectbase value; hash-pinned ARM64 plus person.cs/get_level_l() identify author._level_l at +0xD8 as the effect multiplier, while Unity RNG parity remains unknown',
      values: Object.freeze([3, 0, 3, 5, 3, 3, 3, 3, 0, 0, 3]),
    }),
    peoples: Object.freeze({
      declaredType: 'Int32[]', nativeFieldOffset: '0x280',
      fieldRvaSha256: '4df9e539b66d9758b4fe74de64ce520365945bbb7c4355fb24dca4e9d8909d8e',
      runtimeUse: 'root.showinfo0.person._level_l.protected_population_cap',
      staticConsumer: 'root.showlrect0 reads ints.peoples and formats it through root.shownum; root.ctoday counts eligible people by _level_l in root.ctl, then adds dns.peoples[index] × root.ctl[index] to ints.peoples; absent key reads as zero, and complete-input xun updates are modeled',
      values: Object.freeze([100, 1000, 2000, 4000, 8000, 16000, 32000, 64000, 128000, 300000, 300000]),
    }),
    tag_start: Object.freeze({
      declaredType: 'Int32[]', nativeFieldOffset: '0x288',
      fieldRvaSha256: '153b40acdc66d50cf314ce0d1fde06bde957368344ed7c1bddd6d44208780cab',
      runtimeUse: 'root.startgame.initial_trait_button_ids_and_localized_labels',
      values: Object.freeze([0, 1, 2, 3, 4, 5, 6, 7, 8, 19]),
    }),
    soul: Object.freeze({
      declaredType: 'Int32[]',
      nativeFieldOffset: '0x250',
      fieldRvaSha256: 'e42d32bf8ced8093214a7edfa365685b98450c34a36806b46bfc0bd546af591b',
      runtimeUse: 'person.addday.slot4.soul_threshold_by_equipment_level',
      values: Object.freeze([0, 0, 0, 0, 0, 0, 120000, 36000, 36000]),
    }),
    lv_soul: Object.freeze({
      declaredType: 'Int32[]',
      nativeFieldOffset: '0x258',
      fieldRvaSha256: '6c85d1dbe341e28ebd059f48b5edaa8c1178c9e69cf702fbbd52a22f5be45317',
      runtimeUse: 'person.addday.slot4.soul_gain_by_person_level',
      values: Object.freeze([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]),
    }),
  }),
  scalars: Object.freeze({
    infopn: Object.freeze({ declaredType: 'Int32', nativeFieldOffset: '0xbc', runtimeUse: 'unresolved', value: 5 }),
    championtime: Object.freeze({ declaredType: 'Int32', nativeFieldOffset: '0x1b0', runtimeUse: 'root.startgame.initial_native_save_int.championtime; root.showchampion1.reset; root.showcrect00.entry_visibility_and_button_interactability_gates; root.ccrect0.per_xun_decrement_and_floor', value: 360 }),
    lg_work6: Object.freeze({
      declaredType: 'Single', nativeFieldOffset: '0x248',
      runtimeUse: 'person.cday._lg_work[6].linggen_share', value: 30,
    }),
    shopmoney: Object.freeze({
      declaredType: 'Int64', nativeFieldOffset: '0x2f0',
      runtimeUse: 'root.buydrug0.backend_response.adjustment', value: 1_000_000_000,
    }),
    bookeffectbasem: Object.freeze({
      declaredType: 'Single', nativeFieldOffset: '0x368',
      runtimeUse: 'root.creatbook.effect_generation.multiplier', value: 2,
    }),
  }),
});

// Known values in root.startgame's fresh mydicint. work0lv is not explicitly
// written; its zero is the verified missing-key result of mydicint.get_Item.
// peoples remains absent: mydicint.get_Item returns zero until the first
// root.ctoday update writes the aggregate key.
export const NATIVE_FRESH_START_INT_DEFAULTS = Object.freeze({
  work0lv: 0,
  writer: -1,
  work2boss: -1,
  work3boss: -1,
  work4boss: -1,
  work5boss: -1,
  work6boss: -1,
  championtime: NATIVE_STATIC_FIELD_CANDIDATES.scalars.championtime.value,
  fighttar: 0,
});

// Static material identity is independently mapped by root.rereward's IDs and
// its grass0–7 / rock0–7 float-ledger keys. The buy/sale methods index the
// matching eight-value root.nsale list by this material index.
export const NATIVE_MARKET_BUY_PRICE_MULTIPLIER = 10;
export const NATIVE_MARKET_SALE_MERIT_EFFECT_INDEX = 11;
// root.sale reads the sale-price bonus level from root.sf["gd11"].
export const NATIVE_MARKET_SALE_BONUS_KEY = 'gd11';
// Localized功德設施 labels/descriptions from resources.assets-40-af.json,
// paired by index with the hash-pinned dns.gongdeeffect Single[12] table.
// Blank gd1/gd3 labels still occupy native callback indices; they have zero effect coefficients.
export const NATIVE_GONGDE_FACILITIES = Object.freeze([
  { index: 0, key: 'gd0', name: '靈泉', description: '每級增加5%宗門全部弟子的修煉效率', effectPercent: 5 },
  { index: 1, key: 'gd1', name: '', description: '', effectPercent: 0 },
  { index: 2, key: 'gd2', name: '神獸苑', description: '每級增加3%宗門全部弟子的武力值', effectPercent: 3 },
  { index: 3, key: 'gd3', name: '', description: '', effectPercent: 0 },
  { index: 4, key: 'gd4', name: '靈雨台', description: '每級增加4%宗門全部弟子的種植效率', effectPercent: 4 },
  { index: 5, key: 'gd5', name: '聚寶盆', description: '每級增加4%宗門全部弟子的挖礦效率', effectPercent: 4 },
  { index: 6, key: 'gd6', name: '異火窟', description: '每級增加4%宗門全部弟子的煉丹效率', effectPercent: 4 },
  { index: 7, key: 'gd7', name: '萬物鼎', description: '每級增加4%宗門全部弟子的煉器效率', effectPercent: 4 },
  { index: 8, key: 'gd8', name: '冥思閣', description: '每級增加1%宗門全部弟子的突破成功率', effectPercent: 1 },
  { index: 9, key: 'gd9', name: '洗孽池', description: '每級減少0.25%宗門全部弟子的死亡率', effectPercent: -0.25 },
  { index: 10, key: 'gd10', name: '地圖室', description: '每級增加4%宗門全部弟子的探索效率', effectPercent: 4 },
  { index: 11, key: 'gd11', name: '鑒寶堂', description: '每級增加6%素材賣出的價格', effectPercent: 6 },
].map((facility) => Object.freeze(facility)));
export const NATIVE_MARKET_CATALOG = Object.freeze([
  ...NATIVE_STATIC_FIELD_CANDIDATES.unmappedArrays.saleg.values.map((unitPrice, index) => Object.freeze({
    group: 'grass',
    index,
    resourceId: index + 2,
    ledgerKey: `grass${index}`,
    label: NATIVE_RESOURCE_LABELS[index + 2],
    unit: '份',
    baseUnitPrice: unitPrice,
  })),
  ...NATIVE_STATIC_FIELD_CANDIDATES.unmappedArrays.saler.values.map((unitPrice, index) => Object.freeze({
    group: 'rock',
    index,
    resourceId: index + 10,
    ledgerKey: `rock${index}`,
    label: NATIVE_RESOURCE_LABELS[index + 10],
    unit: '份',
    baseUnitPrice: unitPrice,
  })),
]);

// dns.shop is the native item-index bound for each in-app store category.
// Category display names and payment products are not recoverable from this
// integer vector, so the prototype exposes only the verified indices/counts.
export const NATIVE_SHOP_CATEGORY_BOUNDS = Object.freeze(
  NATIVE_STATIC_FIELD_CANDIDATES.unmappedArrays.shop.values.map((selectionUpperBound, categoryIndex) => Object.freeze({
    categoryIndex,
    selectionUpperBound,
    nonnegativeSelections: Object.freeze(Array.from({ length: selectionUpperBound }, (_, selection) => selection)),
  })),
);

// root.showshop0 resolves these three localization keys into store title text.
// Their labels do not establish a mapping to dns.shop categories or prices.
export const NATIVE_SHOP_TITLE_RESOURCES = Object.freeze([
  Object.freeze({ key: 'buy0', label: '靈草全種類包' }),
  Object.freeze({ key: 'buy1', label: '靈材全種類包' }),
  Object.freeze({ key: 'buy2', label: '10億靈石' }),
]);

// shopma is the native in-app store's eight-material reward vector. The same
// quantities are rendered for grass and rock bundles and credited to the
// matching float ledger keys by root.buydrug0 after its response branches.
export const NATIVE_SHOPMA_REWARD_BUNDLES = Object.freeze([
  Object.freeze({
    group: 'grass',
    label: '靈草',
    localizationPrefix: 'g',
    items: Object.freeze(NATIVE_STATIC_FIELD_CANDIDATES.unmappedArrays.shopma.values.map((quantity, index) => Object.freeze({
      index,
      ledgerKey: `grass${index}`,
      label: NATIVE_RESOURCE_LABELS[index + 2],
      quantity,
    }))),
  }),
  Object.freeze({
    group: 'rock',
    label: '靈材',
    localizationPrefix: 'r',
    items: Object.freeze(NATIVE_STATIC_FIELD_CANDIDATES.unmappedArrays.shopma.values.map((quantity, index) => Object.freeze({
      index,
      ledgerKey: `rock${index}`,
      label: NATIVE_RESOURCE_LABELS[index + 10],
      quantity,
    }))),
  }),
]);

// Static Unity scene geometry and serialized Image appearance for the combat
// progress bar. Dimensions are Unity reference units, not native screen pixels.
export const NATIVE_COMBAT_UI_LAYOUT = Object.freeze({
  canvasScaler: Object.freeze({
    hierarchy: 'Canvas',
    renderMode: 'ScreenSpaceOverlay',
    scaleMode: 'ScaleWithScreenSize',
    referenceResolution: Object.freeze([1280, 720]),
    screenMatchMode: 'MatchWidthOrHeight',
    matchWidthOrHeight: 0,
    scaleAxis: 'width',
  }),
  fightbar: Object.freeze({
    width: 433.7799987792969,
    height: 10,
    hierarchy: 'Canvas/root/crect0/content/block4/fightbar',
    color: '#ffffff',
    spriteAssigned: false,
  }),
  fightteam: Object.freeze({
    width: 600,
    scrollDeltaHeight: -145.60000610351562,
    rosterContentHeight: 857.4000244140625,
    footerHeight: 102.88999938964844,
    helperWidth: 572.330078125,
    helperHeight: 55.399993896484375,
    buttonWidth: 200,
    buttonHeight: 50,
    buttonCenterOffsetX: 144,
    buttonCenterOffsetY: 38,
    hierarchy: 'Canvas1/allc/fightteam',
  }),
});

// Names and descriptions come from the installed game's Traditional Chinese
// localization resources (dan0–dan10). Breakthrough pill ids 1–9 line up with
// the realm immediately before the named realm in the original descriptions.
export const PILL_CATALOG = [
  { id: 0, name: '還春丹', description: '恢復二萬分之一的武力值，最低恢復1', effect: 'heal' },
  { id: 1, name: '築基丹', description: '增加築基期之前突破成功率', effect: 'breakthrough', realm: 0 },
  { id: 2, name: '結金散', description: '增加金丹期之前突破成功率', effect: 'breakthrough', realm: 1 },
  { id: 3, name: '成嬰丹', description: '增加元嬰期之前突破成功率', effect: 'breakthrough', realm: 2 },
  { id: 4, name: '逍遙丹', description: '增加出竅期之前突破成功率', effect: 'breakthrough', realm: 3 },
  { id: 5, name: '再造丹', description: '增加分神期之前突破成功率', effect: 'breakthrough', realm: 4 },
  { id: 6, name: '破魔丹', description: '增加合體期之前突破成功率', effect: 'breakthrough', realm: 5 },
  { id: 7, name: '辟劫丹', description: '增加渡劫期之前突破成功率', effect: 'breakthrough', realm: 6 },
  { id: 8, name: '合道丹', description: '增加大乘期之前突破成功率', effect: 'breakthrough', realm: 7 },
  { id: 9, name: '通天丹', description: '增加大乘期突破成功率', effect: 'breakthrough', realm: 8 },
  { id: 10, name: '洗髓丹', description: '洗掉最末的一個靈根，單靈根者無法使用。', effect: 'wash-root' },
];

export const JOBS = [
  { id: 'cultivate', name: '閉關修煉', icon: '☯', description: '消耗靈石，積累修為' },
  { id: 'herbs', name: '神藥峰採藥', icon: '🌿', description: '每旬收集靈草', nativeRule: '需藥田總管在任；峰主、總管與副手的效率共同影響每旬收成。' },
  { id: 'mining', name: '靈礦峰採礦', icon: '⛰', description: '每旬收集礦材', nativeRule: '需礦道總管在任；峰主、總管與副手的效率共同影響每旬收成。' },
  { id: 'alchemy', name: '丹鼎峰煉丹', icon: '◉', description: '消耗靈草與靈石煉製丹藥', nativeRule: '需丹閣閣主在任；每旬扣固定材料，效率會改變煉成速度與單枚耗材。' },
  { id: 'forge', name: '百器峰煉器', icon: '⚒', description: '消耗礦材與靈石打造裝備', nativeRule: '需器閣閣主在任；每旬扣固定材料，效率會改變煉成速度與單件耗材。' },
  { id: 'guard', name: '伏魔峰巡守', icon: '✦', description: '保護百姓並帶回靈石', nativeRule: '庇護與巡守收益尚未還原；本卡顯示原型估值。' },
];

// The help text requires these heads. Their native title families are recovered
// from root.rejob; the per-family suffix used for a specific appointment remains unknown.
export const WORK_MANAGER_REQUIREMENTS = {
  herbs: { title: '藥田總管', nativeRoleFamily: 'herb-manager', workerRoleFamily: 'herb-assistant' },
  mining: { title: '礦道總管', nativeRoleFamily: 'mine-manager', workerRoleFamily: 'mine-assistant' },
  alchemy: { title: '丹閣閣主', nativeRoleFamily: 'alchemy-head', workerRoleFamily: 'alchemy-assistant' },
  forge: { title: '器閣閣主', nativeRoleFamily: 'forge-head', workerRoleFamily: 'forge-assistant', nativeTitle: '器樓樓主' },
};

const FIGHT_TARGET_COPY = [
  ['宗門周邊', '清理宗門周邊地區的雜魚邪祟'],
  ['落月城', '應城主之邀前往清理可能混雜在遊人中的魔修'],
  ['鬼影森林', '因為是散修常去的採集藥草的地方，常常會出現伏擊散修的魔修'],
  ['蝕日荒漠', '據聞有魔修在這片荒無人煙的地方豢養魔物'],
  ['狂獸山谷', '自從三族之戰妖族失去了這個地方的控制後，這裡便成為了無法之地'],
  ['污穢之地', '三族之戰後這裡被魔氣污染寸草不生，傳說有真魔居住於此'],
  ['神魔戰場', '三族大戰時人修和魔族決戰之地，至今屍骨累累威壓逼人，只有強者可以通行於此處'],
  ['真魔之城', '真魔之王居住之地'],
];

function tuplePairs(values) {
  return Array.from({ length: values.length / 2 }, (_, index) => ({
    resourceId: values[index * 2],
    amount: values[index * 2 + 1],
  }));
}

export const ENEMIES = FIGHT_TARGET_COPY.map(([name, description], index) => ({
  id: `target-${index}`,
  index,
  name,
  description,
  nativeFightAttack: NATIVE_GAME_TABLES.fightatk[index],
  nativeRewards: tuplePairs(NATIVE_GAME_TABLES.fightreward[index]),
}));

const EXPLORATION_TARGET_NAMES = [
  '百森秘境', '幻狐秘境', '飛沙秘境', '海蜃秘境', '空隱秘境', '火獄秘境', '惑心秘境', '墮仙秘境',
];

// These eight ordinary targets are directly paired with the native work2
// tables. Their progress cadence and reward-roll behavior are not reproduced.
export const EXPLORATION_TARGETS = EXPLORATION_TARGET_NAMES.map((name, index) => ({
  id: `realm-${index}`,
  index,
  nativeTargetKey: `work2tar${index}`,
  name,
  nativeMinimumAttack: NATIVE_GAME_TABLES.work2atk[index],
  nativeLeaderRealm: NATIVE_GAME_TABLES.worklock[2][index],
  nativeWorktimeValue: NATIVE_GAME_TABLES.worktime[2][index],
  nativeRewards: tuplePairs(NATIVE_GAME_TABLES.work2reward[index]),
}));

// This is a localized target option. The work{num}1lv counter controls roster
// slots separately; a slot's work{num}tar{slot} save value is its selection.
// Ordinary work2atk, worktime[2], worklock[2], and work2reward data cover only
// options 0-7. Option 8 has a localized name but no ordinary gate or settlement
// row; its native branch remains unresolved.
export const SPECIAL_EXPLORATION_TARGETS = [
  {
    id: 'lock-tower',
    index: 8,
    nativeTargetKey: 'work2tar8',
    name: '鎖妖塔',
    mechanicStatus: 'native-route-confirmed-mechanics-unresolved',
  },
];

// Localized W2 target names recovered from the installed app. The extra
// localized index 8 is not reachable through the native work2 target picker:
// root.<showworktar>b__2 clamps category 2 to index 7. Keep the localization
// entry for decoding legacy values, but expose only the eight table-backed
// choices in NATIVE_WORK_TARGET_OPTIONS_BY_TYPE below.
export const NATIVE_W2_TARGET_OPTIONS = [...EXPLORATION_TARGETS, ...SPECIAL_EXPLORATION_TARGETS]
  .sort((left, right) => left.index - right.index);
// Kept as a compatibility alias for existing consumers.
export const NATIVE_W2_TARGET_SLOTS = NATIVE_W2_TARGET_OPTIONS;

// Same-index Unity scene blocks are linked to the eight workunlock rows by
// root.showcrect1. These three rows expose scene content, not a single proven
// facility name or post-unlock effect.
export const NATIVE_WORKUNLOCK_SCENE_CONTENT = Object.freeze({
  0: Object.freeze({ label: 'block0 場景內容', items: ['採藥人', '掘礦人', '屋舍', '護山大陣', '藏書閣閣主'] }),
  1: Object.freeze({ label: 'block1 場景內容', items: ['資源卡片', '買入', '賣出'] }),
  7: Object.freeze({
    label: 'block7 場景內容',
    items: ['靈泉', '神獸苑', '冥思閣', '洗孽池', '鑑寶堂', '地圖室', '花肥坑', '聚寶盆', '異火窟', '萬神鼎'],
  }),
});

// Native work-slot option labels from the installed game's localization. W2's
// reachable selector range is constrained by its native callback; W3-W6 use
// g/r/dan/mlevel plus the saved target index to look up their labels.
export const NATIVE_WORK_TARGET_OPTIONS_BY_TYPE = Object.freeze({
  2: EXPLORATION_TARGETS,
  3: ['月下草', '赤紅靈果', '凝露花', '混元根', '無根玄葉', '狐哭竹', '煙雲錦芝', '七寶靈枝']
    .map((name, index) => ({ index, name, localizationKey: `g${index}` })),
  4: ['青玉', '銅晶', '玄鐵', '黑金', '曜紅金木', '凝靈軟石', '亂紋蒼玉', '九棱玄晶']
    .map((name, index) => ({ index, name, localizationKey: `r${index}` })),
  5: PILL_CATALOG.map(({ id, name }) => ({
    index: id,
    name,
    localizationKey: `dan${id}`,
  })),
  6: EQUIPMENT_TIERS.map((name, index) => ({
    index,
    name,
    localizationKey: `mlevel${index}`,
  })),
});

export const TRAITS = {
  0: { name: '貌美', description: '容易觸發感情事件' },
  1: { name: '強壯', description: '武力增加10%' },
  2: { name: '聰穎', description: '修煉速度增加5%' },
  3: { name: '手腳麻利', description: '種植和挖掘數量增加10%' },
  4: { name: '氣運之子', description: '容易觸發正面的修煉事件' },
  5: { name: '身負龍氣', description: '渡劫死亡率減少10%' },
  6: { name: '天生劍骨', description: '武力值增加100%' },
  7: { name: '無垢靈體', description: '修煉速度增加100%' },
  8: { name: '伴生異火', description: '煉丹速度增加100%' },
  9: { name: '貌寢', description: '長相對修煉沒有影響，就這麼告訴自己就行了……' },
  10: { name: '高傲', description: '可能會很難和別人相處吧……' },
  11: { name: '殘疾', description: '武力值整體減少10%' },
  12: { name: '重生', description: '不會觸發任何隨機死亡事件，並有可能在親友遇到隨機死亡事件時拯救他們' },
  13: { name: '多情', description: '可能在私人生活上略為肆意' },
  14: { name: '被退婚', description: '對和異性發展關係變得頗為心灰意冷' },
  15: { name: '修魔', description: '修煉速度整體增加100%' },
  16: { name: '身存魔種', description: '修煉速度增加100%，可能發生墮魔事件' },
  17: { name: '殺妻證道', description: '突破機率永久增加10%，可能發生墮魔事件' },
  18: { name: '殺夫證道', description: '突破機率永久增加10%，可能發生墮魔事件' },
  19: { name: '八面玲瓏', description: '不會和人結仇' },
  20: { name: '龍之主', description: '武力增加100%' },
  21: { name: '鳳之主', description: '武力增加100%' },
  22: { name: '蒼龍血統', description: '修煉速度增加50%' },
  23: { name: '赤鳳血統', description: '修煉速度增加50%' },
  24: { name: '被奪舍', description: '裡邊的芯子不知道是什麼老妖怪' },
  25: { name: '身負血仇', description: '修煉特別認真，修煉速度增加20%' },
};

// root.startgame builds these native initial-trait buttons from dns.tag_start.
// Button callbacks toggle the listed IDs in the new leader's person.tags list.
export const NATIVE_INITIAL_TRAIT_IDS = Object.freeze(
  [...NATIVE_STATIC_FIELD_CANDIDATES.arrays.tag_start.values],
);
// root.cgongde aligns each selected dns.tag_start[i] with dns.tag_gd[i].
// These are only the trait contribution; its root.sf base and lg_gd component
// are separate inputs and are not implied by this list.
export const NATIVE_INITIAL_TRAIT_GONGDE_ADJUSTMENTS = Object.freeze(
  NATIVE_INITIAL_TRAIT_IDS.map((id, index) => Object.freeze({
    id,
    gongdeAdjustment: NATIVE_STATIC_FIELD_CANDIDATES.unmappedArrays.tag_gd.values[index],
  })),
);

export const RESOURCE_META = [
  { id: 'stones', name: '靈石', icon: '◈', unit: '枚' },
  { id: 'herbs', name: '靈草', icon: '❋', unit: '株' },
  { id: 'ore', name: '靈材', icon: '⬡', unit: '份' },
  { id: 'pills', name: '培元丹', icon: '●', unit: '枚' },
  { id: 'protectedPeople', name: '庇護民眾', icon: '♧', unit: '人' },
];
