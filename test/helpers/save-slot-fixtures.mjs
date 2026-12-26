import { convertNativeSaveToGame } from '../../src/native-save-import.mjs';
import { advanceSeason, createGame, createGamePersistenceSnapshot, migrateGameSave } from '../../src/game.mjs';
import { createNativeUnityRandom, setNativeUnityRandomSource } from '../../src/native-unity-rng.mjs';

const SEED = [11111103, 68888889, 29999997, 88888887];

/** Run `work` with a fixed random sequence, so two runs can be compared. */
export function withSeededRandom(work, seed = SEED) {
  const restore = setNativeUnityRandomSource(createNativeUnityRandom(seed));
  try {
    return work();
  } finally {
    restore();
  }
}

/** The game as it is after a page reload, which fills in fields older saves lack. */
export const reloaded = (game) => migrateGameSave(JSON.parse(JSON.stringify(createGamePersistenceSnapshot(game))));

/** `fresh` has not been reloaded since it was created; `game` has. */
export function plainSave(sectName, xuns = 0) {
  const fresh = withSeededRandom(() => {
    const game = createGame(sectName);
    for (let xun = 0; xun < xuns; xun += 1) advanceSeason(game);
    return game;
  });
  return { fresh, game: reloaded(fresh), archive: null };
}

const effects = () => Array(11).fill(0);
const nativePerson = (id, job, sex, name) => ({
  id, namel: name, namef: '', _level_l: 0, _level_s: 1, _linggen: 2, _job: job, _sex: sex,
  _atk: 9, atkmax: 12, _exp: 4, _feel: 1, _fu: 3, _age: 25, _agecount: 40, _agedrug: 0,
  _dan: 0, _lvupsrate: 63.125, _eventtime: 0, eventnum: 0, _writenum: 0, _guest: false, _fly: false, _leave: false,
  onevent: false, _live: true, nomoney: false, ispet: false, _fami: -1, _legacy: -1,
  _partner0: -1, par0: -1, master: -1, father: -1, mother: -1, partner: -1, enemy0: -1,
  children: [], friends: [], refriends: [], enemy: [], apprentices: [], books: [],
  tags: [2], lgs: [false, false, true, false, false, false, false, false], flags: [],
  _effect0: effects(), _effect1: effects(), _effect2: effects(),
  equip: [-1, -1, -1, -1, -1], _expspeed: 0.5, _work: Array(8).fill(0), _lg_work: Array(8).fill(0),
  type1: 2, facekey: [], facevalue: [], born: true, onchange: true, _onstar: false, _pet: 0, lvuptime: 0,
});
const face = (id, sex) => Array(22).fill(0).with(0, id).with(1, sex);

/** A native import the way the app stores it: the converted game and its source tables. */
export function nativeImport(sectName, historyRows = 1) {
  const tables = {
    livepersons_n_value: { records: [nativePerson(0, 1, 3, `${sectName}掌門`), nativePerson(1, 3, 4, '玄月')] },
    deadpersons_n_value: { records: [] },
    persons_face: { records: [{ re: face(0, 3) }, { re: face(1, 4) }] },
    legacys_n_value: { records: [] },
    books_n_value: { records: [] },
    persons_log: { records: Array.from({ length: historyRows }, (_, index) => ({ re: [0, index, 23] })) },
    ...Object.fromEntries(Array.from({ length: 5 }, (_, category) => [`equips${category}_n_value`, { records: [] }])),
  };
  const maps = Object.fromEntries(Object.entries({
    flags: {}, floats0: {}, floats: { money: 100.5, grass0: 8 }, helps: { homename: sectName },
    ints: { time: 40, job1: 0, writer: -1, w2: 5, w3: 2, w4: 1, w5: 0, w6: 3, def: 10 }, sf: { gamespeed: 2 },
  }).map(([name, entries]) => [name, new Map(Object.entries(entries))]));
  const { game } = convertNativeSaveToGame({ tables, maps });
  game.nativeImportMetadata.archiveStored = true;
  return { fresh: game, game: reloaded(game), archive: tables };
}
