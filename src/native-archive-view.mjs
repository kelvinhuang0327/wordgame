import {
  NATIVE_HISTORY_RESOURCE_CANDIDATES,
  NATIVE_HISTORY_SHARED_RESOURCES,
} from './native-history-resource-candidates.mjs';
import { NATIVE_PERSON_FACE_TABLES } from './native-person-appearance.mjs';
import { NATIVE_FAMILY_NAMES } from './data.mjs';

export const NATIVE_ARCHIVE_PAGE_SIZE = 50;
const NATIVE_PERSON_EQUIPMENT_SLOT_COUNT = 5;

// These keys are confirmed in infohistory.re branch bodies. person.addhistory
// appends the year-prefixed payload to person.history and serializes an
// ID-prefixed copy into dns.saveinfolog, which root.qsavegame writes to
// persons_log.sa. Removing the ID restores the formatter input shape.
const PERSONAL_FORMATTER_RESOURCE_KEYS = Object.freeze({
  88: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 88 個人記事年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 88 個人記事年份單位' }),
    Object.freeze({ key: 'eventt880', condition: '事件 88 伴侶生育記事連接詞' }),
    Object.freeze({ key: 'eventt881', condition: '事件 88 子女出生記事內容' }),
  ]),
  // Hash-pinned native-event54-personal-history-analysis.json (UnityFramework
  // SHA-256 4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a):
  // infohistory.re branch 0xaf485c formats [year, 54, familyCode, guestPersonId]
  // and emits eventt540 + fami{list[2]} + de, info{list[3]}, eventt541 in order.
  54: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 54 個人記事年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 54 個人記事年份單位' }),
    Object.freeze({ key: 'eventt540', condition: '事件 54 個人記事衝突起句' }),
    Object.freeze({ key: 'fami', condition: '事件 54 依 list[2] 組成 fami{家族碼}', dynamicToken: true }),
    Object.freeze({ key: 'de', condition: '事件 54 個人記事家族尾字' }),
    Object.freeze({ key: 'info', condition: '事件 54 依 list[3] 組成 info{人物 ID}', dynamicToken: true }),
    Object.freeze({ key: 'eventt541', condition: '事件 54 個人記事衝突結果尾句' }),
  ]),
  // Hash-pinned native-event56-personal-history-analysis.json (UnityFramework
  // SHA-256 4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a):
  // infohistory.re branch 0xaf183c formats [year, 56, victim, family, attacker]
  // as date, name{victim}, eventt560 + fami{family} + de, info{attacker}, eventt561.
  56: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 56 個人記事年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 56 個人記事年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 56 以 list[2] 組成受害者姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt560', condition: '事件 56 個人記事受傷起句' }),
    Object.freeze({ key: 'fami', condition: '事件 56 依 list[3] 組成 fami{攻擊者家族碼}', dynamicToken: true }),
    Object.freeze({ key: 'de', condition: '事件 56 個人記事家族尾字' }),
    Object.freeze({ key: 'info', condition: '事件 56 以 list[4] 組成攻擊者姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt561', condition: '事件 56 個人記事受傷結果尾句' }),
  ]),
  // Hash-pinned infohistory.re event-57 formatter. The rows use the same
  // seven-value writer input; the last two values resolve equip{type}_{id}.
  57: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 57 個人記事年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 57 個人記事年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 57 以 list[2] 組成姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt570', condition: '事件 57 受陷害起句' }),
    Object.freeze({ key: 'fami', condition: '事件 57 在 list[3] 不為 -1 時組成 fami{家族碼}', dynamicToken: true }),
    Object.freeze({ key: 'de', condition: '事件 57 在 list[3] 不為 -1 時讀取的家族稱屬助詞' }),
    Object.freeze({ key: 'info', condition: '事件 57 以 list[4] 組成 info{人物 ID}', dynamicToken: true }),
    Object.freeze({ key: 'eventt571', condition: '事件 57 法寶受損前因' }),
    Object.freeze({ key: 'equip', condition: '事件 57 以 list[5]、list[6] 組成 equip{類別}_{法寶 ID}', dynamicToken: true }),
    Object.freeze({ key: 'eventt572', condition: '事件 57 法寶受損結果' }),
  ]),
  29: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 29 個人記事年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 29 個人記事年份單位' }),
    Object.freeze({ key: 'eventt290', condition: '事件 29 個人記事工作起句' }),
    Object.freeze({ key: 'jobt', condition: '事件 29 依 list[2] 組成 jobt{工作類型}', dynamicToken: true }),
    Object.freeze({ key: 'eventt291', condition: '事件 29 個人記事頓悟突破率尾句' }),
  ]),
  30: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 30 個人記事年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 30 個人記事年份單位' }),
    Object.freeze({ key: 'eventt290', condition: '事件 30 個人記事工作起句' }),
    Object.freeze({ key: 'jobt', condition: '事件 30 依 list[2] 組成 jobt{工作類型}', dynamicToken: true }),
    Object.freeze({ key: 'eventt300', condition: '事件 30 個人記事遇敵頓悟突破率尾句' }),
  ]),
  31: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 31 個人記事年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 31 個人記事年份單位' }),
    Object.freeze({ key: 'eventt290', condition: '事件 31 個人記事工作起句' }),
    Object.freeze({ key: 'jobt', condition: '事件 31 依 list[2] 組成 jobt{工作類型}', dynamicToken: true }),
    Object.freeze({ key: 'eventt310', condition: '事件 31 個人記事神果突破率尾句' }),
  ]),
  51: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 51 個人記事無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 51 個人記事無條件讀取的年份單位' }),
    Object.freeze({ key: 'ieventt510', condition: '事件 51 個人記事第一段的年齡與拜入用語' }),
    Object.freeze({ key: 'name', condition: '輸入 Int32[] 長度至少 4 時以 list[3] 組成恩人姓名' }),
    Object.freeze({ key: 'ieventt511', condition: '輸入 Int32[] 長度至少 4 時讀取拜入尾句' }),
  ]),
  52: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 52 個人記事無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 52 個人記事無條件讀取的年份單位' }),
    Object.freeze({ key: 'eventt510', condition: '事件 52 個人記事無條件讀取的事件起句' }),
    Object.freeze({ key: 'name', condition: '事件 52 個人記事依 list[3]、list[2] 順序組成姓名' }),
    Object.freeze({ key: 'eventt511', condition: '事件 52 個人記事無條件讀取的人物敘述' }),
    Object.freeze({ key: 'eventt520', condition: '事件 52 個人記事無條件讀取的接受結果尾句' }),
  ]),
  53: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 53 個人記事第一段的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 53 個人記事第一段的年份單位' }),
    Object.freeze({ key: 'eventt510', condition: '事件 53 個人記事第一段的名叫起句' }),
    Object.freeze({ key: 'info', condition: '事件 53 個人記事以 info{list[3]} 查詢被拒少年姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt511', condition: '事件 53 個人記事的少年自述段' }),
    Object.freeze({ key: 'name', condition: '事件 53 個人記事以 name{list[2]} 組成恩人姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt530', condition: '事件 53 個人記事的掌門拒絕尾句' }),
  ]),
  55: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 55 個人記事無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 55 個人記事無條件讀取的年份單位' }),
    Object.freeze({ key: 'fami', condition: '事件 55 在 list[2] 不為 -1 時組成 fami{list[2]}', dynamicToken: true }),
    Object.freeze({ key: 'de', condition: '事件 55 在 list[2] 不為 -1 時讀取的家族稱屬助詞' }),
    Object.freeze({ key: 'info', condition: '事件 55 以 list[3] 組成 info{人物 ID}', dynamicToken: true }),
    Object.freeze({ key: 'eventt550', condition: '事件 55 輸出第三段的「對」' }),
    Object.freeze({ key: 'name', condition: '事件 55 以 list[4] 組成 name{人物 ID}', dynamicToken: true }),
    Object.freeze({ key: 'eventt551', condition: '事件 55 輸出第五段的贈送法寶敘述' }),
    Object.freeze({ key: 'equip', condition: '事件 55 以 list[5]、list[6] 組成 equip{類別}_{法寶 ID}', dynamicToken: true }),
  ]),
  58: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 58 個人記事第一段的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 58 個人記事第一段的年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 58 以 list[2] 組成 name{心儀人物 ID}', dynamicToken: true }),
    Object.freeze({ key: 'eventt580', condition: '事件 58 輸出第三段的「對」' }),
    Object.freeze({ key: 'fami', condition: '事件 58 以 list[3] 組成 fami{人物家族碼}', dynamicToken: true }),
    Object.freeze({ key: 'de', condition: '事件 58 輸出第三段的家族稱屬助詞' }),
    Object.freeze({ key: 'info', condition: '事件 58 以 list[4] 組成 info{離宗人物 ID}', dynamicToken: true }),
    Object.freeze({ key: 'eventt581', condition: '事件 58 輸出第五段的無果情意敘述' }),
    Object.freeze({ key: 'eventt582', condition: '事件 58 輸出第五段的心境與突破率敘述' }),
  ]),
  70: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 70 個人記事第一段的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 70 個人記事第一段的年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 70 個人記事以 list[2] 組成候選弟子姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt700', condition: '事件 70 個人記事第三段的遇見失蹤弟子敘述' }),
    Object.freeze({ key: 'name', condition: '事件 70 個人記事以 list[3] 組成原離宗弟子姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt701', condition: '事件 70 個人記事第五段的帶回敘述' }),
  ]),
  71: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 71 個人記事第一段的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 71 個人記事第一段的年份單位' }),
    Object.freeze({ key: 'eventt710', condition: '事件 71 個人記事第一段的失踪子嗣敘述' }),
    Object.freeze({ key: 'info', condition: '事件 71 個人記事第二段以 info{list[3]} 查詢子嗣姓名', dynamicToken: true }),
  ]),
  87: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 87 個人記事唯一輸出段的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 87 個人記事唯一輸出段的年份單位' }),
    Object.freeze({ key: 'ieventt870', condition: '事件 87 個人記事唯一輸出段的宗門出生文案' }),
  ]),
  2: Object.freeze([
    Object.freeze({ key: 'eventt20', condition: '事件 2 分支無條件讀取的死亡尾句' }),
  ]),
  7: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 7 分支無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 7 分支無條件讀取的年份單位' }),
    Object.freeze({ key: 'ieventt70', condition: '事件 7 分支無條件讀取的傳承起句' }),
    Object.freeze({ key: 'ieventt71', condition: '事件 7 分支無條件讀取的傳承尾句' }),
  ]),
  // Hash-pinned infohistory.re branch 0xaf61a0 formats the selected prize as
  // date + ieventt140 + relvcolors(level) + equip.get_name + color + ieventt141.
  // get_name returns the saved _name when present; lazy initname consumes two
  // int Range calls and only runs when the formatter receives an explicit RNG.
  14: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 14 個人記事年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 14 個人記事年份單位' }),
    Object.freeze({ key: 'ieventt140', condition: '事件 14 個人記事大比獲得法寶起句' }),
    Object.freeze({ key: 'color', condition: '事件 14 個人記事法寶顏色結束標記' }),
    Object.freeze({ key: 'ieventt141', condition: '事件 14 個人記事拜入尾句' }),
  ]),
  // Hash-pinned infohistory.re branch 0xaf5f28 formats [year, 15, candidateId]
  // as a dated opening, name{list[2]}, and ieventt151 in native slot order.
  15: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 15 個人記事第 0 段的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 15 個人記事第 0 段的年份單位' }),
    Object.freeze({ key: 'ieventt150', condition: '事件 15 個人記事第 0 段的大比收徒起句' }),
    Object.freeze({ key: 'name', condition: '事件 15 以 list[2] 組成候選弟子姓名', dynamicToken: true }),
    Object.freeze({ key: 'ieventt151', condition: '事件 15 個人記事第 2 段的收入門下尾句' }),
  ]),
  17: Object.freeze([
    Object.freeze({ key: 'eventt170', condition: '事件 17 分支無條件讀取的傳承起句' }),
    Object.freeze({ key: 'eventt171', condition: '輸入 Int32[] 長度至少 4 時讀取' }),
  ]),
  18: Object.freeze([
    Object.freeze({ key: 'ieventt180', condition: '事件 18 分支無條件讀取的傳承起句' }),
    Object.freeze({ key: 'ieventt181', condition: '輸入 Int32[] 長度至少 3 時讀取' }),
  ]),
  19: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 19 分支無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 19 分支無條件讀取的年份單位' }),
    Object.freeze({ key: 'ieventt190', condition: '事件 19 分支無條件讀取的傳承起句' }),
    Object.freeze({ key: 'name', condition: '輸入 Int32[] 長度至少 3 時讀取首徒姓名' }),
  ]),
  20: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 20 分支無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 20 分支無條件讀取的年份單位' }),
    Object.freeze({ key: 'ieventt200', condition: '事件 20 分支無條件讀取的無人承接尾句' }),
  ]),
  21: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 21 分支輸出陣列第 0 段的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 21 分支輸出陣列第 2 段的年份單位' }),
    Object.freeze({ key: 'eventt210', condition: '事件 21 分支輸出陣列第 3 段的衝擊用語' }),
    Object.freeze({ key: 'level_l', condition: 'root.relevel 依境界值組成 level_l{境界}' , dynamicToken: true }),
    Object.freeze({ key: 'level_s0', condition: 'root.relevel 在低境界分支依階段組成 level_s0{階段}', dynamicToken: true }),
    Object.freeze({ key: 'level_s1', condition: 'root.relevel 在高境界分支依階段組成 level_s1{階段}', dynamicToken: true }),
    Object.freeze({ key: 'eventt211', condition: '事件 21 分支輸出陣列第 5 段的失敗尾句' }),
  ]),
  22: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 22 分支輸出陣列第 0 段的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 22 分支輸出陣列第 2 段的年份單位' }),
    Object.freeze({ key: 'eventt220', condition: '事件 22 分支輸出陣列第 3 段的成功突破用語' }),
    Object.freeze({ key: 'level_l', condition: 'root.relevel 依境界值組成 level_l{境界}', dynamicToken: true }),
    Object.freeze({ key: 'level_s0', condition: 'root.relevel 在低境界分支依階段組成 level_s0{階段}', dynamicToken: true }),
    Object.freeze({ key: 'level_s1', condition: 'root.relevel 在高境界分支依階段組成 level_s1{階段}', dynamicToken: true }),
  ]),
  23: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 23 分支無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 23 分支無條件讀取的年份單位' }),
    Object.freeze({ key: 'eventt230', condition: '事件 23 分支無條件讀取的飛升尾句' }),
  ]),
  59: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 59 個人記事第一段的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 59 個人記事第一段的年份單位' }),
    Object.freeze({ key: 'fami', condition: '事件 59 依 list[2] 組成 fami{家族碼} 並查詢家族名稱' }),
    Object.freeze({ key: 'de', condition: '事件 59 個人記事第一段的家族尾字' }),
    Object.freeze({ key: 'eventt590', condition: '事件 59 個人記事的事件句' }),
    Object.freeze({ key: 'eventt591', condition: 'list 長度至少 7 且 list[6] 等於 1 時讀取賠償尾句' }),
    Object.freeze({ key: 'eventt592', condition: 'list 長度至少 7 且 list[6] 等於 1 時讀取關係尾句' }),
    Object.freeze({ key: 'wan', condition: 'list 長度至少 7 且 list[6] 等於 1 時讀取金額單位' }),
    Object.freeze({ key: 'money', condition: 'list 長度至少 7 且 list[6] 等於 1 時讀取靈石名稱' }),
  ]),
  35: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 35 分支無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 35 分支無條件讀取的年份單位' }),
    Object.freeze({ key: 'eventt340', condition: '事件 35 分支無條件讀取的遊歷起句' }),
    Object.freeze({ key: 'fami', condition: '事件 35 依 list[2] 組成 fami{伴侶家族碼}', dynamicToken: true }),
    Object.freeze({ key: 'de', condition: '事件 35 個人記事第一段的家族尾字' }),
    Object.freeze({ key: 'name', condition: '事件 35 以 list[2] 組成 name{伴侶 ID}', dynamicToken: true }),
    Object.freeze({ key: 'ieventt350', condition: '事件 35 輸入 Int32[] 長度至少 3 時讀取的接受尾句' }),
  ]),
  36: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 36 個人記事第一段的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 36 個人記事第一段的年份單位' }),
    Object.freeze({ key: 'eventt340', condition: '事件 36 個人記事第一段的遊歷相遇前綴' }),
    Object.freeze({ key: 'fami', condition: '事件 36 依 list[2] 組成 fami{來源人物家族碼}', dynamicToken: true }),
    Object.freeze({ key: 'de', condition: '事件 36 個人記事第一段的家族尾字' }),
    Object.freeze({ key: 'info', condition: '事件 36 以 info{list[2]} 查詢相關人物姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt360', condition: '事件 36 輸出陣列第三段的掌門阻止結侶尾句' }),
  ]),
  37: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 37 分支無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 37 分支無條件讀取的年份單位' }),
    Object.freeze({ key: 'ieventt370', condition: '輸入 Int32[] 長度至少 3 時讀取年齡文案' }),
    Object.freeze({ key: 'name', condition: '事件 37 以 list[3] 組成 name{伴侶 ID}', dynamicToken: true }),
    Object.freeze({ key: 'ieventt371', condition: '輸入 Int32[] 長度至少 3 時讀取宗門搬入尾句' }),
    Object.freeze({ key: 'homename', condition: '事件 37 以 root.help[\'homename\'] 讀取宗門名', dynamicToken: true }),
  ]),
  78: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 78 分支無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 78 分支無條件讀取的年份單位' }),
    Object.freeze({ key: 'eventt780', condition: '事件 78 分支無條件讀取的道侶記事前綴' }),
    Object.freeze({ key: 'ieventt782', condition: '事件 78 分支輸出陣列第三段的接受結果尾句' }),
  ]),
  79: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 79 分支無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 79 分支無條件讀取的年份單位' }),
    Object.freeze({ key: 'eventt780', condition: '事件 79 分支無條件讀取的道侶記事前綴' }),
    Object.freeze({ key: 'fami', condition: '事件 79 在 list[2] 不為 -1 時組成 fami{家族碼}', dynamicToken: true }),
    Object.freeze({ key: 'de', condition: '事件 79 在 list[2] 不為 -1 時讀取家族稱屬助詞' }),
    Object.freeze({ key: 'name', condition: '事件 79 以 list[3] 組成伴侶姓名', dynamicToken: true }),
    Object.freeze({ key: 'ieventt790', condition: '事件 79 分支輸出陣列第三段的拒絕結果尾句' }),
  ]),
  80: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 80 分支無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 80 分支無條件讀取的年份單位' }),
    Object.freeze({ key: 'ieventt800', condition: '事件 80 分支輸出陣列第一段的年齡連接文案' }),
    Object.freeze({ key: 'ieventt801', condition: '事件 80 分支輸出陣列第三段的客卿搬入尾句' }),
  ]),
  83: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 83 分支輸出陣列第 0 段的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 83 分支輸出陣列第 0 段的年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 83 以 list[2] 組成 name{來源人物 ID}', dynamicToken: true }),
    Object.freeze({ key: 'eventt830', condition: '事件 83 輸出陣列第 2 段的「在」' }),
    Object.freeze({ key: 'name', condition: '事件 83 以 list[3] 組成 name{W22 低位元}' , dynamicToken: true }),
    Object.freeze({ key: 'eventt831', condition: '事件 83 輸出陣列第 4 段的心魔敘述' }),
    Object.freeze({ key: 'name', condition: '事件 83 再次以 list[3] 組成 name{W22 低位元}', dynamicToken: true }),
    Object.freeze({ key: 'eventt832', condition: '事件 83 輸出陣列第 6 段的遁入魔域尾句' }),
  ]),
  91: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 91 分支無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 91 分支無條件讀取的年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 91 分支將 list[2]、list[4] 組成 name{ID}', dynamicToken: true }),
    Object.freeze({ key: 'tag', condition: '事件 91 分支將 list[3] 組成 tag{ID}', dynamicToken: true }),
    Object.freeze({ key: 'eventt910', condition: '事件 91 分支輸出陣列第三段的事件前綴' }),
    Object.freeze({ key: 'eventt911', condition: '事件 91 分支輸出陣列第三段的事件尾句' }),
    Object.freeze({ key: 'eventt912', condition: '事件 91 分支輸出陣列第五段的共同前綴' }),
    Object.freeze({ key: 'eventt913', condition: '事件 91 分支輸出陣列第五段的突破結果尾句' }),
  ]),
  92: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 92 分支無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 92 分支無條件讀取的年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 92 分支將 list[2]、list[4] 組成 name{ID}', dynamicToken: true }),
    Object.freeze({ key: 'tag', condition: '事件 92 分支將 list[3] 組成 tag{ID}', dynamicToken: true }),
    Object.freeze({ key: 'eventt910', condition: '事件 92 分支輸出陣列第三段的事件前綴' }),
    Object.freeze({ key: 'eventt911', condition: '事件 92 分支輸出陣列第三段的事件尾句' }),
    Object.freeze({ key: 'eventt912', condition: '事件 92 分支輸出陣列第五段的共同前綴' }),
    Object.freeze({ key: 'eventt920', condition: '事件 92 分支輸出陣列第五段的自斷心脈尾句' }),
  ]),
  47: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 47 分支無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 47 分支無條件讀取的年份單位' }),
    Object.freeze({ key: 'eventt470', condition: '事件 47 分支無條件讀取的關係前綴' }),
    Object.freeze({ key: 'eventt471', condition: '事件 47 輸入長度至少 3 時讀取' }),
    Object.freeze({ key: 'eventt472', condition: '事件 47 輸入長度至少 3 時讀取並串接尾句' }),
  ]),
  48: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 48 分支無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 48 分支無條件讀取的年份單位' }),
    Object.freeze({ key: 'eventt470', condition: '事件 48 分支無條件讀取的關係前綴' }),
    Object.freeze({ key: 'eventt471', condition: '事件 48 輸入長度至少 3 時讀取' }),
    Object.freeze({ key: 'eventt480', condition: '事件 48 輸入長度至少 3 時讀取並串接結果尾句' }),
  ]),
  49: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 49 分支無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 49 分支無條件讀取的年份單位' }),
    Object.freeze({ key: 'eventt470', condition: '事件 49 分支無條件讀取的關係前綴' }),
    Object.freeze({ key: 'eventt471', condition: '事件 49 輸入長度至少 3 時讀取' }),
    Object.freeze({ key: 'eventt490', condition: '事件 49 輸入長度至少 3 時讀取並串接結果尾句' }),
  ]),
  68: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 68 分支無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 68 分支無條件讀取的年份單位' }),
    Object.freeze({ key: 'eventt680', condition: '事件 68 分支無條件讀取的關係前綴' }),
    Object.freeze({ key: 'eventt681', condition: '事件 68 輸入長度至少 3 時讀取' }),
  ]),
  67: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 67 個人記事年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 67 個人記事年份單位' }),
    Object.freeze({ key: 'eventt670', condition: '事件 67 唯一輸出段的失蹤記事文案' }),
  ]),
  93: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 93 個人記事中的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 93 個人記事中的年份單位' }),
    Object.freeze({ key: 'eventt930', condition: '事件 93 分支中無條件讀取' }),
  ]),
  97: Object.freeze([
    Object.freeze({ key: 'eventt970', condition: '事件 97 分支中無條件讀取' }),
  ]),
  102: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 102 分支無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 102 分支無條件讀取的年份單位' }),
    Object.freeze({ key: 'ieventt1020', condition: '事件 102 分支無條件讀取並串入唯一輸出段' }),
  ]),
  103: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 103 分支輸出陣列第 0 段的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 103 分支輸出陣列第 0 段的年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 103 以 list[2] 組成來源人物姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1030', condition: '事件 103 輸出陣列第 2 段的冷落道侶敘述' }),
    Object.freeze({ key: 'name', condition: '事件 103 以 list[3] 組成道侶姓名', dynamicToken: true }),
    Object.freeze({ key: '，', condition: '事件 103 輸出陣列第 4 段的逗號' }),
    Object.freeze({ key: 'name', condition: '事件 103 再以 list[3] 組成道侶姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1031', condition: '事件 103 輸出陣列第 6 段的解除契約敘述' }),
  ]),
  104: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 104 分支輸出陣列第 0 段的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 104 分支輸出陣列第 0 段的年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 104 以 list[2] 組成來源人物姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1030', condition: '事件 104 輸出陣列第 2 段的冷落道侶敘述' }),
    Object.freeze({ key: 'name', condition: '事件 104 以 list[3] 組成道侶姓名', dynamicToken: true }),
    Object.freeze({ key: '，', condition: '事件 104 輸出陣列第 4 段的逗號' }),
    Object.freeze({ key: 'eventt1031', condition: '事件 104 輸出陣列第 6 段的解除契約敘述' }),
    Object.freeze({ key: 'eventt1040', condition: '事件 104 輸出陣列第 8 段的後悔敘述' }),
  ]),
  107: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 107 輸出陣列唯一段的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 107 輸出陣列唯一段的年份單位' }),
    Object.freeze({ key: 'eventt1070', condition: '事件 107 輸出陣列唯一段的獲得蛋敘述' }),
  ]),
  108: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 108 輸出陣列第 0 段的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 108 輸出陣列第 0 段的年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 108 以 list[2] 組成記事人物姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1080', condition: '事件 108 輸出陣列第 2 段的幼龍孵化敘述' }),
    Object.freeze({ key: 'name', condition: '事件 108 再以 list[2] 組成記事人物姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1081', condition: '事件 108 輸出陣列第 4 段的主僕契約敘述' }),
  ]),
  109: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 109 輸出陣列第 0 段的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 109 輸出陣列第 0 段的年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 109 以 list[2] 組成記事人物姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1090', condition: '事件 109 輸出陣列第 2 段的雛鳳孵化敘述' }),
    Object.freeze({ key: 'name', condition: '事件 109 再以 list[2] 組成記事人物姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1081', condition: '事件 109 輸出陣列第 4 段的主僕契約敘述' }),
  ]),
  105: Object.freeze([
    Object.freeze({ key: 'eventt1050', condition: '事件 105 分支中無條件讀取' }),
  ]),
  106: Object.freeze([
    Object.freeze({ key: 'eventt1060', condition: '事件 106 分支中無條件讀取' }),
  ]),
  110: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 110 個人記事年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 110 個人記事年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 110 依 list[2] 組成靈寵姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1100', condition: '事件 110 個人記事尋獲靈髓敘述' }),
    Object.freeze({ key: 'eventt1101', condition: '事件 110 個人記事突破率尾句' }),
  ]),
  111: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 111 個人記事年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 111 個人記事年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 111 依 list[2] 組成靈寵姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1110', condition: '事件 111 個人記事尋髓起句' }),
    Object.freeze({ key: 'eventt1111', condition: '事件 111 個人記事尋獲靈髓敘述' }),
    Object.freeze({ key: 'eventt1101', condition: '事件 111 個人記事突破率尾句' }),
  ]),
  112: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 112 個人與宗門記事年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 112 個人與宗門記事年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 112 組成主人姓名（個人 list[2]／宗門 list[1]）', dynamicToken: true }),
    Object.freeze({ key: 'eventt1120', condition: '事件 112 個人與宗門記事靈寵化形敘述' }),
    Object.freeze({ key: 'name', condition: '事件 112 組成靈寵姓名（個人 list[3]／宗門 list[2]）', dynamicToken: true }),
  ]),
  // Hash-pinned infohistory.re branches 0xAFFF84/0xAFA8C8 format
  // [year, eventId, sourceId, candidateId] into date, source name,
  // conjunction, candidate name, and the accept/refusal result.
  113: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 113 個人記事年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 113 個人記事年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 113 以 list[2] 組成發起者姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1130', condition: '事件 113 個人記事姓名間的「和」' }),
    Object.freeze({ key: 'name', condition: '事件 113 以 list[3] 組成候選者姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1132', condition: '事件 113 個人記事同意結為道侶的結果' }),
  ]),
  114: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 114 個人記事年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 114 個人記事年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 114 以 list[2] 組成發起者姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1130', condition: '事件 114 個人記事姓名間的「和」' }),
    Object.freeze({ key: 'name', condition: '事件 114 以 list[3] 組成候選者姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1140', condition: '事件 114 個人記事掌門拒絕結果' }),
  ]),
  // Hash-pinned event-115 dispatch target 0xAFDFD8 in infohistory.re formats
  // [year, 115, petId, partnerId] into seven ordered output segments.
  115: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 115 個人記事年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 115 個人記事年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 115 以 list[2] 組成靈寵姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1150', condition: '事件 115 個人記事嫉妒敘述' }),
    Object.freeze({ key: 'name', condition: '事件 115 以 list[3] 組成靈寵主人的道侶姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1151', condition: '事件 115 個人記事因果連接詞' }),
    Object.freeze({ key: 'name', condition: '事件 115 再以 list[2] 組成靈寵姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1152', condition: '事件 115 個人記事受傷結果' }),
  ]),
  // events 117/138 share the three terminal resource tokens; the mid phrase
  // distinguishes a deceased spouse from one who has ascended.
  117: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 117 個人記事年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 117 個人記事年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 117 以 list[2] 組成靈寵姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1170', condition: '事件 117 亡故道侶文案' }),
    Object.freeze({ key: 'name', condition: '事件 117 再以 list[2] 組成靈寵姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1171', condition: '事件 117 求而不得文案' }),
    Object.freeze({ key: 'name', condition: '事件 117 以 list[3] 組成主人姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1172', condition: '事件 117 愧疚結果文案' }),
  ]),
  138: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 138 個人記事年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 138 個人記事年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 138 以 list[2] 組成靈寵姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1380', condition: '事件 138 飛升道侶文案' }),
    Object.freeze({ key: 'name', condition: '事件 138 再以 list[2] 組成靈寵姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1171', condition: '事件 138 求而不得文案' }),
    Object.freeze({ key: 'name', condition: '事件 138 以 list[3] 組成主人姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1172', condition: '事件 138 愧疚結果文案' }),
  ]),
  // Hash-pinned infohistory.re dispatch table 0x1A9A452 (UnityFramework
  // SHA-256 4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a):
  // events 118/119 resolve to 0xAFA478/0xAFBA0C and emit seven ordered slots.
  118: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 118 第 0 段年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 118 第 0 段年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 118 以 list[2] 組成首徒姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1180', condition: '事件 118 第 2 段「作為」' }),
    Object.freeze({ key: 'name', condition: '事件 118 以 list[3] 組成師傅姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1181', condition: '事件 118 第 4 段首徒教導敘述' }),
    Object.freeze({ key: 'name', condition: '事件 118 以 list[4] 組成弟子姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1182', condition: '事件 118 第 6 段情網結果' }),
  ]),
  119: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 119 第 0 段年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 119 第 0 段年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 119 以 list[2] 組成告密弟子姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1190', condition: '事件 119 第 2 段告知師傅敘述' }),
    Object.freeze({ key: 'name', condition: '事件 119 以 list[3] 組成違規弟子姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1191', condition: '事件 119 第 4 段私下違規敘述' }),
    Object.freeze({ key: 'name', condition: '事件 119 再以 list[3] 組成受罰弟子姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1192', condition: '事件 119 第 6 段受罰結果' }),
  ]),
  // Hash-pinned person.adday rare-guest route plus raw ARM64 StringLiteral
  // handles in infohistory.re. Resource-key suffixes are independent event
  // codes because the guest messages use the shared pet-type table.
  566: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 566 第 0 段年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 566 第 0 段年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 566 以 list[2] 組成來源人物 name{ID}', dynamicToken: true }),
    Object.freeze({ key: 'eventt5630', condition: '事件 566 第 2 段的遊歷救援敘述' }),
    Object.freeze({ key: 'stype7', condition: '事件 566 以 list[3] 拼成 stype7{type1} 資源鍵', dynamicResourceKey: true }),
  ]),
  568: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 568 第 0 段年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 568 第 0 段年份單位' }),
    Object.freeze({ key: 'eventt5650', condition: '事件 568 第 0 段「尚是一隻」起句' }),
    Object.freeze({ key: 'stype7', condition: '事件 568 以 list[2] 拼成 stype7{type1} 資源鍵', dynamicResourceKey: true }),
    Object.freeze({ key: 'eventt5651', condition: '事件 568 第 0 段「時為」連接句' }),
    Object.freeze({ key: 'name', condition: '事件 568 以 list[3] 組成救命恩人 name{ID}', dynamicToken: true }),
    Object.freeze({ key: 'eventt5652', condition: '事件 568 第 2 段「所救」尾句' }),
  ]),
  121: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 121 輸出陣列第 0 段的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 121 輸出陣列第 0 段的年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 121 以 list[2] 組成來源人物姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1210', condition: '事件 121 輸出陣列第 2 段的單戀弟子用語' }),
    Object.freeze({ key: 'name', condition: '事件 121 以 list[3] 組成弟子姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1201', condition: '事件 121 輸出陣列第 4 段的禁忌戀情尾句' }),
  ]),
  125: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 125 分支無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 125 分支無條件讀取的年份單位' }),
    Object.freeze({ key: 'eventt1250', condition: '事件 125 分支先讀取的前綴' }),
    Object.freeze({ key: 'eventt1251', condition: '輸入 Int32[] 長度至少 4 時讀取' }),
  ]),
  139: Object.freeze([
    Object.freeze({ key: 'eventt1390', condition: '事件 139 分支無條件讀取的掌門交接文案' }),
  ]),
  142: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 142 分支無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 142 分支無條件讀取的年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 142 以 list[2] 組成 name{來源人物 ID}', dynamicToken: true }),
    Object.freeze({ key: 'eventt1420', condition: '事件 142 輸出第三段的「對」' }),
    Object.freeze({ key: 'name', condition: '事件 142 以 list[3] 組成 name{收受人物 ID}', dynamicToken: true }),
    Object.freeze({ key: 'eventt1421', condition: '事件 142 輸出第五段的贈送法器敘述' }),
    Object.freeze({ key: 'equip', condition: '事件 142 以 list[4]、list[5] 組成 equip{類別}_{法器 ID}', dynamicToken: true }),
  ]),
  // Hash-pinned infohistory.re event-179 branch 0x00B01E60 emits the five
  // formatter slots [date, name{list[2]}, eventt1790, name{list[3]},
  // equip{list[4]}_{list[5]}].
  179: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 179 分支讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 179 分支讀取的年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 179 以 list[2] 組成來源人物姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1790', condition: '事件 179 輸出第三段的贈送恩人文案' }),
    Object.freeze({ key: 'name', condition: '事件 179 以 list[3] 組成收受人物姓名', dynamicToken: true }),
    Object.freeze({ key: 'equip', condition: '事件 179 以 list[4]、list[5] 組成 equip{類別}_{法器 ID}', dynamicToken: true }),
  ]),
  143: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 143 分支無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 143 分支無條件讀取的年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 143 以 list[2] 組成候選人物姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1430', condition: '事件 143 輸出第二段的「被」' }),
    Object.freeze({ key: 'name', condition: '事件 143 以 list[3] 組成來源人物姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1431', condition: '事件 143 輸出第四段的亡妻替身敘述' }),
  ]),
  144: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 144 分支無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 144 分支無條件讀取的年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 144 以 list[2] 組成候選人物姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1430', condition: '事件 144 輸出第二段的「被」' }),
    Object.freeze({ key: 'name', condition: '事件 144 以 list[3] 組成來源人物姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1440', condition: '事件 144 輸出第四段的亡夫替身敘述' }),
  ]),
  147: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 147 分支無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 147 分支無條件讀取的年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 147 以 list[2] 組成服藥者姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1470', condition: '事件 147 輸出第三段的甦醒與道侶描述' }),
    Object.freeze({ key: 'name', condition: '事件 147 以 list[3] 組成道侶姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1471', condition: '事件 147 輸出第五段的放手與尋求人生描述' }),
  ]),
  148: Object.freeze([
    Object.freeze({ key: 'event0', condition: '事件 148 分支無條件讀取的年份前綴' }),
    Object.freeze({ key: 'event1', condition: '事件 148 分支無條件讀取的年份單位' }),
    Object.freeze({ key: 'name', condition: '事件 148 以 list[2] 組成來源者姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1480', condition: '事件 148 輸出第二段的「發現」' }),
    Object.freeze({ key: 'name', condition: '事件 148 以 list[3] 組成候選者姓名', dynamicToken: true }),
    Object.freeze({ key: 'eventt1481', condition: '事件 148 輸出第四段的斷契敘述' }),
  ]),
});

function personalFormatterResourceBindings(eventCode) {
  const candidates = [
    ...(NATIVE_HISTORY_RESOURCE_CANDIDATES[String(eventCode)] ?? []),
    ...Object.values(NATIVE_HISTORY_RESOURCE_CANDIDATES).flat(),
    ...Object.entries(NATIVE_HISTORY_SHARED_RESOURCES).map(([key, text]) => ({ key, text })),
  ];
  return (PERSONAL_FORMATTER_RESOURCE_KEYS[eventCode] ?? []).flatMap(({ key, condition, dynamicToken, dynamicResourceKey }) => {
    const resource = dynamicToken
      ? { key, text: key, role: 'dynamic-reference-token-prefix' }
      : dynamicResourceKey
        ? { key, text: key, role: 'dynamic-resource-key-prefix' }
        : candidates.find((candidate) => candidate.key === key);
    return resource ? [{ ...resource, condition }] : [];
  });
}

/** Return a single directly bound static phrase, if the event has exactly one. */
export function confirmedPersonalHistoryText(eventCode) {
  const bindings = personalFormatterResourceBindings(eventCode);
  if (bindings.length !== 1 || !bindings[0].condition.includes('無條件')) return null;
  return { resourceKey: bindings[0].key, text: bindings[0].text };
}

export const NATIVE_ARCHIVE_VIEWS = Object.freeze({
  deadPeople: Object.freeze({
    table: 'deadpersons_n_value',
    label: '逝者名冊',
    emptyLabel: '逝者名冊',
  }),
  history: Object.freeze({
    table: 'persons_log',
    label: '原生記事',
    emptyLabel: '原生記事',
  }),
});

function nativeHistoryPersonIndex(archive) {
  const matchesById = new Map();
  const sources = [
    ['live-roster', nativeArchiveLivePersonRecords(archive)],
    ['archived-dead-roster', archive?.deadpersons_n_value?.records],
  ];
  for (const [source, records] of sources) {
    if (!Array.isArray(records)) continue;
    for (const record of records) {
      if (!Number.isSafeInteger(record?.id)) continue;
      const candidates = matchesById.get(record.id) ?? [];
      candidates.push({ source, record });
      matchesById.set(record.id, candidates);
    }
  }
  const index = new Map([...matchesById].map(([personId, matches]) => {
    const candidates = matches.map(({ source, record }) => ({ source, name: nativeArchivePersonName(record) }));
    return [personId, {
      personId,
      status: candidates.length === 1 ? 'unique' : 'ambiguous',
      candidates,
      confidence: 'inferred',
    }];
  }));
  return index;
}

/** Read the decoded native table name, with compatibility for older fixtures. */
export function nativeArchiveLivePersonRecords(archive) {
  const nativeTableRecords = archive?.livepersons_n_value?.records;
  if (Array.isArray(nativeTableRecords)) return nativeTableRecords;
  const legacyAliasRecords = archive?.persons_n_value?.records;
  return Array.isArray(legacyAliasRecords) ? legacyAliasRecords : [];
}

const nativeInt32 = (value) => Number.isInteger(value) && value >= -0x80000000 && value <= 0x7fffffff;
const nativeFloat32 = (value) => typeof value === 'number' && Number.isFinite(value)
  && Number.isFinite(Math.fround(value));

/** Overlay only the native scalar fields that have an exact imported counterpart. */
function projectNativePersonScalars(source, person, {
  partnerTargetResolved = false,
  partnerSetterDirty = false,
  partnerSetterSourceId = null,
  partnerSetterTargetAmbiguous = false,
} = {}) {
  const projected = { ...source };
  let changed = false;
  let nativeSetterChanged = false;
  const copyInt32 = (nativeField, localValue, setterMarksDirty = false) => {
    if (!Object.hasOwn(source, nativeField) || !nativeInt32(source[nativeField]) || !nativeInt32(localValue)) return;
    const valueChanged = !Object.is(source[nativeField], localValue);
    if (valueChanged) {
      changed = true;
      if (setterMarksDirty) nativeSetterChanged = true;
    }
    projected[nativeField] = localValue;
    return valueChanged;
  };
  const copyNonnegativeInt32 = (nativeField, localValue, setterMarksDirty = false) => {
    if (!Object.hasOwn(source, nativeField) || !nativeInt32(source[nativeField]) || source[nativeField] < 0
      || !nativeInt32(localValue) || localValue < 0) return;
    const valueChanged = !Object.is(source[nativeField], localValue);
    if (valueChanged) {
      changed = true;
      if (setterMarksDirty) nativeSetterChanged = true;
    }
    projected[nativeField] = localValue;
    return valueChanged;
  };
  const copyFloat32 = (nativeField, localValue, setterMarksDirty = false) => {
    if (!Object.hasOwn(source, nativeField) || !nativeFloat32(source[nativeField]) || !nativeFloat32(localValue)) return;
    const nextValue = Math.fround(localValue);
    const valueChanged = !Object.is(source[nativeField], nextValue);
    if (valueChanged) {
      changed = true;
      if (setterMarksDirty) nativeSetterChanged = true;
    }
    projected[nativeField] = nextValue;
    return valueChanged;
  };
  const copyBoolean = (nativeField, localValue, setterMarksDirty = false) => {
    if (!Object.hasOwn(source, nativeField) || typeof source[nativeField] !== 'boolean'
      || typeof localValue !== 'boolean') return;
    const valueChanged = !Object.is(source[nativeField], localValue);
    if (valueChanged) {
      changed = true;
      if (setterMarksDirty) nativeSetterChanged = true;
    }
    projected[nativeField] = localValue;
    return valueChanged;
  };
  const copyBooleanArray = (nativeField, localValue, length) => {
    if (!Object.hasOwn(source, nativeField) || !Array.isArray(source[nativeField])
      || source[nativeField].length !== length
      || !source[nativeField].every((value) => typeof value === 'boolean')
      || !Array.isArray(localValue) || localValue.length !== length
      || !localValue.every((value) => typeof value === 'boolean')) return;
    if (source[nativeField].some((value, index) => !Object.is(value, localValue[index]))) changed = true;
    projected[nativeField] = [...localValue];
  };
  const copyInt32Array = (nativeField, localValue, length, setterMarksDirty = false) => {
    if (!Object.hasOwn(source, nativeField) || !Array.isArray(source[nativeField])
      || source[nativeField].length !== length || !source[nativeField].every(nativeInt32)
      || !Array.isArray(localValue) || localValue.length !== length || !localValue.every(nativeInt32)) return;
    const valueChanged = source[nativeField].some((value, index) => value !== localValue[index]);
    if (valueChanged) {
      changed = true;
      if (setterMarksDirty) nativeSetterChanged = true;
    }
    projected[nativeField] = [...localValue];
    return valueChanged;
  };
  const copyKnownWorkRates = () => {
    const sourceRates = source._work;
    const localRates = person.nativeWork;
    if (!Object.hasOwn(source, '_work') || !Array.isArray(sourceRates) || sourceRates.length !== 8
      || !sourceRates.every(nativeFloat32) || !Array.isArray(localRates) || localRates.length !== 8
      || !localRates.every(nativeFloat32)) return false;

    let knownIndexes = [];
    if (person.nativeWorkProjectionStatus === 'constructor-default'
      && localRates.every((value) => value === 0)) {
      // person..ctor creates an eight-slot Single[] initialized to zero.
      knownIndexes = Array.from({ length: 8 }, (_, index) => index);
    } else if (person.nativeWorkProjectionStatus === 'partial-cday-refresh'
      && Array.isArray(person.nativeWorkProjectionEstimates)
      && person.nativeWorkProjectionEstimates.length === 8
      && person.nativeWorkProjectionEstimates.every((estimated) => typeof estimated === 'boolean')) {
      // cday's work rates are copied only for indices whose input vectors are
      // complete; preserve the imported value for every estimated index.
      knownIndexes = person.nativeWorkProjectionEstimates.flatMap(
        (estimated, index) => estimated === false ? [index] : [],
      );
    }
    if (knownIndexes.length === 0) return false;

    const nextRates = [...sourceRates];
    let valueChanged = false;
    for (const index of knownIndexes) {
      const nextValue = Math.fround(localRates[index]);
      if (!Object.is(sourceRates[index], nextValue)) valueChanged = true;
      nextRates[index] = nextValue;
    }
    if (valueChanged) {
      changed = true;
      projected._work = nextRates;
    }
    return valueChanged;
  };
  const copyInt32List = (nativeField, localValue, isKnown, allowNegative = false) => {
    const isValidValue = (value) => nativeInt32(value) && (allowNegative || value >= 0);
    if (isKnown !== true || !Object.hasOwn(source, nativeField) || !Array.isArray(source[nativeField])
      || !source[nativeField].every(isValidValue)
      || !Array.isArray(localValue) || !localValue.every(isValidValue)) return false;
    const listChanged = source[nativeField].length !== localValue.length
      || source[nativeField].some((value, index) => value !== localValue[index]);
    if (listChanged) changed = true;
    projected[nativeField] = [...localValue];
    return listChanged;
  };
  const addsInt32ListValue = (nativeField, localValue) => {
    if (!Object.hasOwn(source, nativeField) || !Array.isArray(source[nativeField])
      || !source[nativeField].every(nativeInt32)
      || !Array.isArray(localValue) || !localValue.every(nativeInt32)) return false;
    const sourceCounts = new Map();
    for (const value of source[nativeField]) {
      sourceCounts.set(value, (sourceCounts.get(value) ?? 0) + 1);
    }
    const localCounts = new Map();
    for (const value of localValue) {
      const count = (localCounts.get(value) ?? 0) + 1;
      localCounts.set(value, count);
      if (count > (sourceCounts.get(value) ?? 0)) return true;
    }
    return false;
  };
  const copyWritingProgress = (localValue) => {
    const hasSourceValue = Object.hasOwn(source, '_writenum');
    const sourceValue = hasSourceValue ? source._writenum : 0;
    if (!nativeInt32(sourceValue) || !nativeInt32(localValue)) return false;
    if (sourceValue === localValue) return false;
    // The importer applies the native Int32 default of zero to an omitted
    // counter. Preserve omission while it remains zero, but serialize a later
    // changed value so resumed writing survives the archive projection.
    projected._writenum = localValue;
    changed = true;
    return true;
  };

  const copyRelationshipScalar = (nativeField, localValue, isKnown) => {
    if (isKnown !== true || !Object.hasOwn(source, nativeField)
      || !nativeInt32(source[nativeField]) || source[nativeField] < -1
      || !nativeInt32(localValue) || localValue < -1) return false;
    const valueChanged = source[nativeField] !== localValue;
    if (valueChanged) changed = true;
    projected[nativeField] = localValue;
    return valueChanged;
  };

  // These native setters set onchange=true when the stored value changes.
  copyInt32('_linggen', person.linggenId, true);
  copyInt32('_dan', person.dan, true);
  if (person.nativeLegacyIdKnown === true) copyInt32('_legacy', person.nativeLegacyId, true);
  if (person.nativePartner0Known === true) copyInt32('_partner0', person.partner0, true);
  // Older current-version states only have the aggregate claim; an explicit
  // per-scalar false always wins over this compatibility fallback.
  copyRelationshipScalar('par0', person.par0,
    person.nativePar0Known === true
      || (person.nativePar0Known === undefined && person.nativeRelationshipsKnown === true));
  copyRelationshipScalar('enemy0', person.enemy0,
    person.nativeEnemy0Known === true
      || (person.nativeEnemy0Known === undefined && person.nativeRelationshipsKnown === true));
  copyRelationshipScalar('master', person.masterId, person.nativeMasterKnown);
  copyRelationshipScalar('father', person.fatherId, person.nativeRelationshipsKnown);
  copyRelationshipScalar('mother', person.motherId, person.nativeRelationshipsKnown);
  copyBooleanArray('lgs', person.nativeLinggenFlags, 8);
  // person.cday updates the separately serialized Int32[8] _lg_work cache;
  // _work is a distinct Single[8] cache. Only constructor zeros or cday slots
  // with complete effect inputs are safe to overlay; estimated slots retain
  // their imported values.
  copyInt32Array('_lg_work', person.nativeLinggenWork, 8, true);
  copyKnownWorkRates();
  copyFloat32('_exp', person.exp, true);
  if (person.nativeExpSpeedProjectionKnown === true) {
    // The cday cache is written only when its native inputs are complete and
    // the under-realm/fly branch actually recomputed it. cday marks the row
    // dirty at entry, even when the resulting rate equals the stored value.
    copyFloat32('_expspeed', person.nativeExpSpeed, true);
    if (typeof source.onchange === 'boolean') {
      nativeSetterChanged = true;
      if (source.onchange !== true) changed = true;
    }
  }
  copyFloat32('_lvupsrate', person.nativeLvupsrate, true);
  // person.cday marks the person row dirty before refreshing this cache.
  if (person.nativeLvupdrateKnown === true) {
    copyFloat32('_lvupdrate', person.nativeLvupdrate, true);
  }
  copyInt32('_level_l', person.nativeLevelL, true);
  copyInt32('_level_s', person.nativeLevelS, true);
  copyInt32('lvuptime', person.nativeLvupTime);
  copyInt32('_atk', person.attack, true);
  copyInt32('_feel', person.feel, true);
  copyInt32('_fu', person.fu, true);
  copyInt32('_pet', person.nativePetId, true);
  copyInt32('_job', person.nativeJob, true);
  const familyChanged = Object.hasOwn(source, '_fami')
    && nativeInt32(source._fami) && nativeInt32(person.fami)
    && source._fami !== person.fami;
  copyInt32('_fami', person.fami, true);
  copyNonnegativeInt32('_age', person.age, true);
  copyNonnegativeInt32('_agecount', person.agecount, true);
  copyInt32('_agedrug', person.agedrug, true);
  copyNonnegativeInt32('_eventtime', person.eventTime, true);
  copyInt32('eventnum', person.eventNum);
  if (!partnerSetterTargetAmbiguous && person.nativePartnerKnown === true && Object.hasOwn(source, 'partner')
    && nativeInt32(source.partner) && source.partner >= -1) {
    const localPartnerId = person.partnerId === null ? -1 : person.partnerId;
    if (nativeInt32(localPartnerId) && localPartnerId >= -1) {
      if (!Object.is(source.partner, localPartnerId)) {
        changed = true;
        // person.setpartner marks both people dirty only after its target lookup succeeds.
        // The caller supplies this from the current native-person ID projection.
        if (localPartnerId >= 0 && partnerTargetResolved) nativeSetterChanged = true;
      }
      projected.partner = localPartnerId;
    }
  }
  if (partnerSetterDirty) {
    changed = true;
    nativeSetterChanged = true;
  }
  if (!partnerSetterTargetAmbiguous && nativeInt32(partnerSetterSourceId)
    && partnerSetterSourceId >= 0
    && (!Object.hasOwn(source, 'partner') || nativeInt32(source.partner) && source.partner >= -1)) {
    if (!Object.is(projected.partner, partnerSetterSourceId)) changed = true;
    projected.partner = partnerSetterSourceId;
  }
  const relationshipListsChanged = [
    copyInt32List('friends', person.friends, person.nativeFriendsKnown),
    copyInt32List('refriends', person.refriends, person.nativeRelationshipsKnown),
    copyInt32List('enemy', person.enemies, person.nativeEnemyListKnown),
    copyInt32List('children', person.childrenIds,
      person.nativeChildrenKnown === true
        || (person.nativeChildrenKnown !== false && person.nativeRelationshipsKnown === true)),
    copyInt32List('apprentices', person.apprenticeIds,
      person.nativeApprenticesKnown === true
        || (person.nativeApprenticesKnown !== false && person.nativeRelationshipsKnown === true)),
  ].some(Boolean);
  // person.addflag appends to the native flags list and sets onchange=true.
  // Direct removal callers are not uniformly proven to set the dirty bit, so
  // only a confirmed list addition contributes this setter side effect.
  const nativeFlagAdded = addsInt32ListValue('flags', person.nativeFlags);
  copyInt32List('flags', person.nativeFlags, Array.isArray(person.nativeFlags), true);
  // person.addtag appends to the native tags list and sets onchange=true.
  // Preserve an omitted/malformed imported list as unknown; as with flags, do
  // not infer dirty behavior for removal-only changes.
  const nativeTagAdded = addsInt32ListValue('tags', person.tags);
  const nativeTagsKnown = person.nativeTagsKnown === true
    || (person.nativeTagsKnown === undefined
      && Array.isArray(person.nativeImportedRecord?.tags)
      && person.nativeImportedRecord.tags.every(nativeInt32));
  copyInt32List('tags', person.tags, nativeTagsKnown, true);
  copyInt32List('books', person.nativeBookIds, Array.isArray(person.nativeBookIds));
  const writingProgressChanged = copyWritingProgress(person.nativeBookWriteProgress);
  copyBoolean('_live', person.alive, true);
  copyBoolean('_guest', person.guest, true);
  copyBoolean('_leave', person.leave, true);
  copyBoolean('_fly', person.fly, true);
  copyBoolean('ispet', person.isPet);
  copyBoolean('onevent', person.onevent);
  copyBoolean('nomoney', person.nomoney);
  // Imported dirty bits are authoritative when already set. Some local game
  // snapshots keep nativeOnChange=false after an export, so blindly copying
  // that stale scalar would erase a setter side effect from the archive.
  copyBoolean('onchange', source.onchange === true || person.nativeOnChange);
  copyBoolean('_onstar', person.nativeOnStar);
  if (person.nativeBornKnown !== false) copyBoolean('born', person.nativeBorn);
  copyBoolean('dojob1', person.nativeDojob1);
  // person.set_fami and the mapped relation setters mark onchange. Preserve
  // that side effect when exact family or relation fields change in a copy.
  nativeSetterChanged ||= familyChanged || relationshipListsChanged || writingProgressChanged
    || nativeFlagAdded || nativeTagAdded;
  if (nativeSetterChanged && typeof source.onchange === 'boolean') projected.onchange = true;
  return { record: projected, changed, nativeSetterChanged };
}

function projectNativePersonEquipmentSlots(source, person, equipmentByLocalId, nativeEquipmentRowsByKey) {
  const knownSlots = person?.nativeEquipmentSlotsKnown;
  const localSlots = person?.equipmentIds;
  if (!Array.isArray(source?.equip) || source.equip.length !== 5
    || !source.equip.every((nativeId) => nativeInt32(nativeId) && nativeId >= -1)
    || !Array.isArray(knownSlots) || knownSlots.length !== 5
    || !Array.isArray(localSlots) || localSlots.length !== 5) {
    return {
      record: source,
      changed: false,
      projectedSlots: [],
      skippedSlots: Array.isArray(knownSlots) ? knownSlots.flatMap((known, slot) => known === true ? [slot] : []) : [],
    };
  }

  const equip = [...source.equip];
  const projectedSlots = [];
  const skippedSlots = [];
  for (let slot = 0; slot < 5; slot += 1) {
    if (knownSlots[slot] !== true) continue;
    const localEquipmentId = localSlots[slot];
    let nativeEquipmentId;
    if (localEquipmentId === null) {
      nativeEquipmentId = -1;
    } else {
      if (!nativeInt32(localEquipmentId) || localEquipmentId < 0) {
        skippedSlots.push(slot);
        continue;
      }
      const item = equipmentByLocalId.get(localEquipmentId);
      if (!item || item.categoryId !== slot || !nativeInt32(item.nativeId) || item.nativeId < 0
        || !nativeEquipmentRowsByKey.has(`${slot}:${item.nativeId}`)) {
        skippedSlots.push(slot);
        continue;
      }
      nativeEquipmentId = item.nativeId;
    }
    if (equip[slot] !== nativeEquipmentId) {
      equip[slot] = nativeEquipmentId;
      projectedSlots.push(slot);
    }
  }

  let record = projectedSlots.length > 0 ? { ...source, equip } : source;
  // person.setequip stores the slot and sets onchange=true before rebuilding
  // equipment/legacy effects. Keep that setter side effect with the projected
  // live row when the imported record exposes the native dirty bit.
  if (projectedSlots.length > 0 && typeof source.onchange === 'boolean') {
    record = { ...record, onchange: true };
  }

  return {
    record,
    changed: projectedSlots.length > 0,
    projectedSlots,
    skippedSlots,
  };
}

const NATIVE_EQUIPMENT_CONDITION_LENGTHS = Object.freeze({ c0: 2, c1: 8, c2: 8, c3: 9, c4: 6 });
const NATIVE_EQUIPMENT_SUBTYPE_LIMITS = Object.freeze([4, 4, 4, 4, 6]);

/** Build a complete equip row only for generated gear with explicit native defaults. */
function projectNativeGeneratedEquipmentRecord(item) {
  if (item?.nativeSaveRecordProjectable !== true || item?.nativeMarKnown === false
    || item?.nativeSoulKnown === false || item?.nativeSoulbKnown === false
    || item?.nativeType1Known === false || item?.nativeEquipmentLevelKnown === false
    || !nativeInt32(item.categoryId) || item.categoryId < 0 || item.categoryId >= 5
    || !nativeInt32(item.nativeId) || item.nativeId < 0
    || !nativeInt32(item.nativeType1) || item.nativeType1 < 0 || item.nativeType1 >= NATIVE_EQUIPMENT_SUBTYPE_LIMITS[item.categoryId]
    || !nativeInt32(item.level) || item.level < 0 || item.level > 7
    || !nativeInt32(item.maker) || !nativeInt32(item.nativeOwner) || item.nativeOwner < -2
    || typeof item.name !== 'string' || typeof item.soulname !== 'string'
    || !nativeInt32(item.soul)
    || !['onchange', 'soulb', 'tempcan', 'mar'].every((field) => typeof item[field] === 'boolean')
    || !Array.isArray(item.effects) || item.effects.length !== 11 || !item.effects.every(nativeFloat32)
    || !Array.isArray(item.facekey) || !item.facekey.every((value) => typeof value === 'string')
    || !Array.isArray(item.facevalue) || !item.facevalue.every(nativeInt32)
    || !item.nativeConditions || typeof item.nativeConditions !== 'object'
    || !Object.entries(NATIVE_EQUIPMENT_CONDITION_LENGTHS).every(([field, length]) => (
      Array.isArray(item.nativeConditions[field]) && item.nativeConditions[field].length === length
      && item.nativeConditions[field].every(nativeInt32)
    ))) return null;

  return {
    id: item.nativeId,
    cond: Object.fromEntries(Object.entries(NATIVE_EQUIPMENT_CONDITION_LENGTHS)
      .map(([field]) => [field, [...item.nativeConditions[field]]])),
    effect: item.effects.map(Math.fround),
    onchange: item.onchange,
    soulb: item.soulb,
    type: item.categoryId,
    type1: item.nativeType1,
    tempcan: item.tempcan,
    _owner: item.nativeOwner,
    maker: item.maker,
    mar: item.mar,
    _name: item.name,
    level: item.level,
    soul: item.soul,
    soulname: item.soulname,
    facekey: [...item.facekey],
    facevalue: [...item.facevalue],
  };
}

function sameNativeEquipmentRecord(left, right) {
  if (Object.is(left, right)) return true;
  if (left === null || right === null || typeof left !== typeof right) return false;
  if (Array.isArray(left) || Array.isArray(right)) {
    return Array.isArray(left) && Array.isArray(right) && left.length === right.length
      && left.every((value, index) => sameNativeEquipmentRecord(value, right[index]));
  }
  if (typeof left !== 'object') return false;
  const leftKeys = Object.keys(left);
  const rightKeys = Object.keys(right);
  return leftKeys.length === rightKeys.length
    && leftKeys.every((key) => Object.hasOwn(right, key)
      && sameNativeEquipmentRecord(left[key], right[key]));
}

const NATIVE_STORED_EQUIPMENT_FACE_FIXED_VALUES = Object.freeze({
  3: 1, 12: 140, 16: 0, 17: 0, 18: 190, 19: 0, 20: 0, 21: 0,
});
const NATIVE_STORED_EQUIPMENT_FACE_TABLE_INDEXES = Object.freeze([
  ['c_bodyn', 2], ['c_brown', 4], ['c_eyen', 5], ['c_moun', 6], ['c_bhairn', 7], ['c_fhairn', 8],
]);

function validNativeEquipmentFaceVector(vector, nativeId) {
  if (!Array.isArray(vector) || vector.length !== 22
    || !vector.every((value) => nativeInt32(value))
    || vector[0] !== nativeId) return false;
  const typeIndex = vector[1] - 3;
  if (typeIndex < 0 || typeIndex > 1) return false;
  if (!Object.entries(NATIVE_STORED_EQUIPMENT_FACE_FIXED_VALUES)
    .every(([index, expected]) => vector[Number(index)] === expected)) return false;
  if (!NATIVE_STORED_EQUIPMENT_FACE_TABLE_INDEXES.every(([table, index]) => (
    vector[index] >= 0 && vector[index] <= NATIVE_PERSON_FACE_TABLES[table][typeIndex]
  ))) return false;
  const clothMaximum = NATIVE_PERSON_FACE_TABLES.c_clothn[typeIndex];
  return vector[9] === -1 || (vector[9] >= 0 && vector[9] <= clothMaximum);
}

const NATIVE_PERSON_FACE_TABLE_INDEXES = Object.freeze([
  ['c_bodyn', 2], ['c_brown', 4], ['c_eyen', 5], ['c_moun', 6], ['c_bhairn', 7], ['c_fhairn', 8],
]);
const NATIVE_PERSON_FACE_FIXED_RANGES = Object.freeze({
  11: [34, 130], 12: [63, 110], 13: [0, 360], 14: [20, 120], 15: [20, 160],
  16: [0, 360], 17: [20, 120], 18: [20, 160], 19: [0, 360], 20: [20, 120], 21: [20, 160],
});

// Observed on every live-person row in the installed same-build save snapshot.
// This preserves JsonUtility's field-key order for local sparse-repair candidates;
// it does not establish completeness of their values or original-app acceptance.
const NATIVE_PERSON_RECORD_FIELD_ORDER = Object.freeze([
  'onchange', 'namel', 'namef', 'id', 'facekey', 'facevalue', 'enemy0', '_history',
  'type1', 'par0', '_live', '_sex', '_fly', 'nomoney', '_onstar', '_age', '_agedrug', '_agecount',
  'ispet', '_fu', '_linggen', 'lgs', '_job', '_fami', 'master', 'father', 'mother', 'partner',
  'children', 'apprentices', 'books', 'tags', 'equip', '_legacy', '_exp', '_level_l', '_pet',
  'flags', '_level_s', '_atk', '_writenum', '_effect0', '_effect1', '_effect2', '_lvupsrate',
  '_lvupdrate', '_expspeed', 'atkmax', '_work', '_lg_work', '_dan', 'born', 'dojob1', '_leave',
  '_feel', 'onevent', 'friends', 'refriends', 'enemy', '_guest', '_eventtime', 'eventnum',
  '_partner0', 'lvuptime',
]);

function orderNativePersonRecordFields(record) {
  const ordered = {};
  for (const key of NATIVE_PERSON_RECORD_FIELD_ORDER) {
    if (Object.hasOwn(record, key)) ordered[key] = record[key];
  }
  // Keep any future prototype-only metadata visible after the known native fields.
  for (const [key, value] of Object.entries(record)) {
    if (!Object.hasOwn(ordered, key)) ordered[key] = value;
  }
  return ordered;
}

function sparseLoadRepairPersonCandidateRecord(person, { includeDeadSnapshot = false } = {}) {
  const nameParts = person?.nativeNameParts;
  const tags = person?.tags;
  const linggenFlags = person?.nativeLinggenFlags;
  const effects = person?.effects;
  const validEffectVector = (value) => Array.isArray(value)
    && value.length === 11 && value.every(nativeFloat32);
  const completeEffectVectors = person?.nativeEffectsRefreshComplete === true
    && Array.isArray(effects) && effects.length === 3 && effects.every(validEffectVector);
  const sparseRepairEffect0Known = (person?.nativeSparseRepairEffect0Known === true
    || completeEffectVectors) && person?.nativeEffectsRefreshComplete !== false
    && Array.isArray(effects) && validEffectVector(effects[0]);
  const constructorEffectTailKnown = completeEffectVectors
    || (person?.nativeSparseRepairEffectTailKnown === true
      && person?.nativeEffectsRefreshComplete !== false
      && Array.isArray(effects) && effects.length === 3
      && validEffectVector(effects[1]) && validEffectVector(effects[2])
      && effects[1].every((value) => value === 0) && effects[2].every((value) => value === 0));
  const knownConstructorPersonIds = (values, fieldKnown = true) => (
    person?.nativeConstructorListsKnown === true && fieldKnown !== false
      && Array.isArray(values) && values.every((value) => nativeInt32(value) && value >= 0)
  );
  const constructorWorkDefaults = person?.nativeWorkProjectionStatus === 'constructor-default'
    && Array.isArray(person.nativeWork) && person.nativeWork.length === 8
    && person.nativeWork.every((value) => nativeFloat32(value) && value === 0)
    && Array.isArray(person.nativeLinggenWork) && person.nativeLinggenWork.length === 8
    && person.nativeLinggenWork.every((value) => nativeInt32(value) && value === 0);
  const constructorEmptyEquipment = Array.isArray(person?.nativeEquipmentSlotsKnown)
    && person.nativeEquipmentSlotsKnown.length === NATIVE_PERSON_EQUIPMENT_SLOT_COUNT
    && person.nativeEquipmentSlotsKnown.every((known) => known === true)
    && Array.isArray(person.equipmentIds)
    && person.equipmentIds.length === NATIVE_PERSON_EQUIPMENT_SLOT_COUNT
    && person.equipmentIds.every((id) => id === null);
  const constructorFaceListsKnown = person?.nativePersonFaceListsKnown === true
    && Array.isArray(person.nativeFaceKey) && person.nativeFaceKey.every((value) => typeof value === 'string')
    && Array.isArray(person.nativeFaceValue) && person.nativeFaceValue.every(nativeInt32)
    && person.nativeFaceKey.length === person.nativeFaceValue.length;
  const partnerId = person?.partnerId === null ? -1 : person?.partnerId;
  const knownLiveValue = person?.alive === true || (includeDeadSnapshot && person?.alive === false);
  if (person?.nativeCreationCoverage !== 'partial-root-loadgame-creatperson-repair'
    || !knownLiveValue || person.nativeLiveKnown !== true
    || person.nativeOnChange !== true || person.nativeSexKnown !== true || person.sexCode !== 3
    || person.nativeLevelKnown !== true || person.nativeLevelL !== 0 || person.nativeLevelS !== 0
    || person.nativeLinggenDataKnown !== true || !nativeInt32(person.linggenId) || person.linggenId < 0
    || person.nativeTagsKnown !== true || !Array.isArray(tags) || !tags.every(nativeInt32)
    || !Array.isArray(linggenFlags) || linggenFlags.length !== 8
    || !linggenFlags.every((flag) => typeof flag === 'boolean')
    || !nameParts || typeof nameParts.namel !== 'string' || typeof nameParts.namef !== 'string'
    || !nativeInt32(person.id) || person.id < 0 || !nativeInt32(person.nativeJob)
    || !nativeInt32(person.attack) || !nativeInt32(person.maxAttack)
    || !nativeFloat32(person.exp) || !nativeInt32(person.feel)
    || !nativeInt32(person.age) || !nativeInt32(person.agecount) || !nativeInt32(person.agedrug)
    || !nativeInt32(person.dan) || !nativeInt32(person.eventTime) || !nativeInt32(person.eventNum)
    || person.nativeFamiKnown !== true || !nativeInt32(person.fami)) return null;

  const candidate = {
    id: person.id,
    namel: nameParts.namel,
    namef: nameParts.namef,
    _live: person.alive,
    onchange: true,
    _sex: person.sexCode,
    _level_l: person.nativeLevelL,
    _level_s: person.nativeLevelS,
    _linggen: person.linggenId,
    _job: person.nativeJob,
    _atk: person.attack,
    atkmax: person.maxAttack,
    _exp: Math.fround(person.exp),
    _feel: person.feel,
    _age: person.age,
    _agecount: person.agecount,
    _agedrug: person.agedrug,
    _dan: person.dan,
    _eventtime: person.eventTime,
    eventnum: person.eventNum,
    _fami: person.fami,
    ...(person.nativePar0Known === true && nativeInt32(person.par0) && person.par0 >= -1
      ? { par0: person.par0 } : {}),
    ...(person.nativeEnemy0Known === true && nativeInt32(person.enemy0) && person.enemy0 >= -1
      ? { enemy0: person.enemy0 } : {}),
    ...(person.nativeMasterKnown === true && nativeInt32(person.masterId) && person.masterId >= -1
      ? { master: person.masterId } : {}),
    ...(person.nativeFatherKnown === true && nativeInt32(person.fatherId) && person.fatherId >= -1
      ? { father: person.fatherId } : {}),
    ...(person.nativeMotherKnown === true && nativeInt32(person.motherId) && person.motherId >= -1
      ? { mother: person.motherId } : {}),
    ...(knownConstructorPersonIds(person.childrenIds, person.nativeChildrenKnown)
      ? { children: [...person.childrenIds] } : {}),
    ...(knownConstructorPersonIds(person.apprenticeIds, person.nativeApprenticesKnown)
      ? { apprentices: [...person.apprenticeIds] } : {}),
    ...(knownConstructorPersonIds(person.friends, person.nativeFriendsKnown)
      ? { friends: [...person.friends] } : {}),
    ...(knownConstructorPersonIds(person.refriends)
      ? { refriends: [...person.refriends] } : {}),
    ...(knownConstructorPersonIds(person.enemies, person.nativeEnemyListKnown)
      ? { enemy: [...person.enemies] } : {}),
    lgs: [...linggenFlags],
    tags: [...tags],
    ...(sparseRepairEffect0Known ? { _effect0: effects[0].map(Math.fround) } : {}),
    ...(constructorEffectTailKnown ? {
      _effect1: effects[1].map(Math.fround),
      _effect2: effects[2].map(Math.fround),
    } : {}),
    // The pinned root.creatperson repair route starts with person..ctor's
    // empty flags list and has no addflag/list-store in its mapped helpers.
    ...(Array.isArray(person.nativeFlags) && person.nativeFlags.every(nativeInt32)
      ? { flags: [...person.nativeFlags] } : {}),
    // person..ctor creates empty facekey/facevalue lists; the mapped sparse
    // repair creator/helpers and post-repair savenewface queue path have no
    // direct access to these lists. Other indirect/later writers remain unknown.
    // They are separate from persons_face appearance vectors.
    ...(constructorFaceListsKnown ? {
      facekey: [...person.nativeFaceKey],
      facevalue: [...person.nativeFaceValue],
    } : {}),
    // The exact sparse-repair route's person..ctor FieldRVA initializes all
    // five native equipment IDs to -1. Preserve that value only when every
    // local slot is known empty; an occupied or unknown slot suppresses it.
    ...(constructorEmptyEquipment
      ? { equip: Array(NATIVE_PERSON_EQUIPMENT_SLOT_COUNT).fill(-1) } : {}),
    // person.history is a runtime List<Int32[]>; it is absent from every
    // live-person JSON row in the observed same-build native save. Its event
    // payloads use persons_log.sa, so never add a history key to this row.
    // Same-build Cpp2IL Assembly-CSharp source has no direct _history access
    // outside its declaration. Personal events append to runtime history at
    // +0x50 and persons_log, so a constructor-known fresh cache stays empty.
    // Imported non-empty caches and reflection/other-assembly writers remain
    // outside this candidate's provenance.
    ...(person.nativeHistoryContainersKnown === true ? { _history: [] } : {}),
    // These remaining constructor/creator values are emitted only when their
    // current native provenance is independently known. Their absence keeps
    // the row explicitly partial instead of guessing secondary creator data.
    ...(nativeInt32(person.nativeType1) ? { type1: person.nativeType1 } : {}),
    ...(typeof person.nativeOnStar === 'boolean' ? { _onstar: person.nativeOnStar } : {}),
    ...(typeof person.nativeDojob1 === 'boolean' ? { dojob1: person.nativeDojob1 } : {}),
    ...(typeof person.isPet === 'boolean' ? { ispet: person.isPet } : {}),
    ...(typeof person.guest === 'boolean' ? { _guest: person.guest } : {}),
    ...(typeof person.leave === 'boolean' ? { _leave: person.leave } : {}),
    ...(typeof person.onevent === 'boolean' ? { onevent: person.onevent } : {}),
    ...(typeof person.fly === 'boolean' ? { _fly: person.fly } : {}),
    ...(typeof person.nomoney === 'boolean' ? { nomoney: person.nomoney } : {}),
    ...(person.nativePetIdKnown === true && nativeInt32(person.nativePetId) && person.nativePetId >= -1
      ? { _pet: person.nativePetId } : {}),
    ...(person.nativeLegacyIdKnown === true && nativeInt32(person.nativeLegacyId) && person.nativeLegacyId >= -1
      ? { _legacy: person.nativeLegacyId } : {}),
    ...(person.nativeBornKnown !== false
      && (person.nativeBorn === true || person.nativeBorn === false) ? { born: person.nativeBorn } : {}),
    ...(nativeInt32(person.nativeLvupTime) ? { lvuptime: person.nativeLvupTime } : {}),
    ...(person.nativeExpSpeedProjectionKnown === true && nativeFloat32(person.nativeExpSpeed)
      ? { _expspeed: Math.fround(person.nativeExpSpeed) } : {}),
    ...(person.nativeLvupdrateKnown === true && nativeFloat32(person.nativeLvupdrate)
      ? { _lvupdrate: Math.fround(person.nativeLvupdrate) } : {}),
    ...(person.nativeLvupsrateKnown === true && nativeFloat32(person.nativeLvupsrate)
      ? { _lvupsrate: Math.fround(person.nativeLvupsrate) } : {}),
    ...(person.nativePartnerKnown === true && nativeInt32(partnerId) && partnerId >= -1
      ? { partner: partnerId } : {}),
    ...(person.nativePartner0Known === true && nativeInt32(person.partner0) && person.partner0 >= -1
      ? { _partner0: person.partner0 } : {}),
    ...(person.nativeFuKnown === true && nativeInt32(person.fu)
      ? { _fu: person.fu } : {}),
    ...(constructorWorkDefaults ? {
      _work: [...person.nativeWork],
      _lg_work: [...person.nativeLinggenWork],
    } : {}),
    ...(nativeInt32(person.nativeBookWriteProgress)
      ? { _writenum: person.nativeBookWriteProgress } : {}),
    ...(Array.isArray(person.nativeBookIds) && person.nativeBookIds.every(nativeInt32)
      ? { books: [...person.nativeBookIds] } : {}),
  };

  // This is a partial candidate for the local decoded archive. Creator-only
  // fields, face-cache flushes, and app reload acceptance are not inferred.
  return orderNativePersonRecordFields(candidate);
}

function validQueuedNativePersonFaceVector(vector, person) {
  if (!Array.isArray(vector) || vector.length !== 22 || !vector.every(nativeInt32)
    || vector[0] !== person?.id || (vector[1] !== 3 && vector[1] !== 4)
    || vector[1] !== person?.sexCode || vector[3] !== 0 || vector[10] !== 0) return false;
  const typeIndex = vector[1] - 3;
  if (!NATIVE_PERSON_FACE_TABLE_INDEXES.every(([table, index]) => (
    vector[index] >= 0 && vector[index] <= NATIVE_PERSON_FACE_TABLES[table][typeIndex]
  ))) return false;
  return Object.entries(NATIVE_PERSON_FACE_FIXED_RANGES).every(([index, [minimum, maximum]]) => (
    vector[Number(index)] >= minimum && vector[Number(index)] < maximum
  ));
}

/**
 * Overlay only native person fields with exact local counterparts.
 * The archive table is copied; imported source rows and the original App save
 * remain untouched. Unmapped death effects and history timestamps are not synthesized.
 */
export function projectNativeDeadPersonArchive(archive, game) {
  const table = archive?.deadpersons_n_value;
  const sourceRecords = Array.isArray(table?.records) ? table.records : [];
  const sourceDeadRecordEncodings = Array.isArray(table?.recordEncodings)
    && table.recordEncodings.length === sourceRecords.length ? [...table.recordEncodings] : null;
  const queuedIds = Array.isArray(game?.nativeDeadPersonIds) ? [...new Set(game.nativeDeadPersonIds)] : [];
  const queuedIdSet = new Set(queuedIds);
  const projectedIds = new Set();
  const skippedIds = new Set();
  const projectedLivePersonIds = new Set();
  const projectedPartialLivePersonIds = new Set();
  const skippedLivePersonIds = new Set();
  const projectedLiveEquipmentSlotIds = new Set();
  const skippedLiveEquipmentSlotIds = new Set();
  const projectedEquipmentSlotIds = new Set();
  const skippedEquipmentSlotIds = new Set();
  const projectedEquipmentOwnerKeys = new Set();
  const skippedEquipmentOwnerKeys = new Set();
  const projectedEquipmentRepairKeys = new Set();
  const projectedDeathRelationPersonIds = new Set();
  const skippedDeathRelationPersonIds = new Set();
  const projectedPersonalHistoryRows = new Set();
  const skippedPersonalHistoryRows = new Set();
  const projectedPersonFaceIds = new Set();
  const skippedPersonFaceIds = new Set();
  const projectedDeadRecordIndexById = new Map();
  if (!archive) return {
    archive,
    projectedIds,
    skippedIds,
    projectedLivePersonIds,
    projectedPartialLivePersonIds,
    skippedLivePersonIds,
    projectedLiveEquipmentSlotIds,
    skippedLiveEquipmentSlotIds,
    projectedEquipmentSlotIds,
    skippedEquipmentSlotIds,
    projectedEquipmentOwnerKeys,
    skippedEquipmentOwnerKeys,
    projectedEquipmentRepairKeys,
    projectedDeathRelationPersonIds,
    skippedDeathRelationPersonIds,
    projectedPersonalHistoryRows,
    skippedPersonalHistoryRows,
    projectedPersonFaceIds,
    skippedPersonFaceIds,
  };

  const records = [...sourceRecords];
  const liveTableName = Array.isArray(archive.livepersons_n_value?.records)
    ? 'livepersons_n_value'
    : Array.isArray(archive.persons_n_value?.records) ? 'persons_n_value' : null;
  const liveTable = liveTableName ? archive[liveTableName] : null;
  const liveRecords = Array.isArray(liveTable?.records) ? liveTable.records : null;
  const sourceLiveRecordEncodings = Array.isArray(liveTable?.recordEncodings)
    && liveTable.recordEncodings.length === liveRecords?.length ? [...liveTable.recordEncodings] : null;
  const liveTableAppendable = ['re-envelope', 'json-array', 'bare-json-sequence'].includes(liveTable?.format)
    && sourceLiveRecordEncodings !== null;
  const projectedLiveRecords = liveRecords ? [...liveRecords] : null;
  const peopleById = new Map((Array.isArray(game?.disciples) ? game.disciples : [])
    .filter((person) => Number.isInteger(person?.id))
    .map((person) => [person.id, person]));
  const equipmentByNativeKey = new Map((Array.isArray(game?.equipment) ? game.equipment : [])
    .filter((item) => Number.isInteger(item?.categoryId) && item.categoryId >= 0 && item.categoryId < 5
      && Number.isInteger(item?.nativeId) && item.nativeId >= 0)
    .map((item) => [`${item.categoryId}:${item.nativeId}`, item]));
  const equipmentByLocalId = new Map((Array.isArray(game?.equipment) ? game.equipment : [])
    .filter((item) => Number.isInteger(item?.id) && item.id >= 0)
    .map((item) => [item.id, item]));
  const projectedEquipmentTables = new Map();
  const projectedNewEquipmentKeys = new Set();
  const skippedNewEquipmentKeys = new Set();
  const projectedEquipmentFaceKeys = new Set();
  const skippedEquipmentFaceKeys = new Set();
  const projectedDeadRecordEncodings = sourceDeadRecordEncodings;
  const effectiveEquipmentRowsByKey = new Map();
  const sourceEquipmentRowCountsByKey = new Map();
  const effectiveOwnedRowsByPersonId = new Map();
  for (let categoryId = 0; categoryId < 5; categoryId += 1) {
    const tableName = `equips${categoryId}_n_value`;
    const sourceRows = archive[tableName]?.records;
    if (!Array.isArray(sourceRows)) continue;
    const lastIndexById = new Map();
    sourceRows.forEach((row, index) => {
      if (Number.isInteger(row?.id) && row.id >= 0) lastIndexById.set(row.id, index);
    });
    for (const [nativeId, index] of lastIndexById) {
      const row = sourceRows[index];
      const key = `${categoryId}:${nativeId}`;
      const source = { categoryId, nativeId, tableName, index, row };
      effectiveEquipmentRowsByKey.set(key, source);
      if (!Number.isInteger(row?._owner) || row._owner < 0) continue;
      const ownedRows = effectiveOwnedRowsByPersonId.get(row._owner) ?? [];
      ownedRows.push(source);
      effectiveOwnedRowsByPersonId.set(row._owner, ownedRows);
    }
    for (const row of sourceRows) {
      if (!Number.isInteger(row?.id) || row.id < 0) continue;
      const key = `${categoryId}:${row.id}`;
      sourceEquipmentRowCountsByKey.set(key, (sourceEquipmentRowCountsByKey.get(key) ?? 0) + 1);
    }
  }

  // root.createquip constructs complete equip records and root.savenewequip
  // appends them to the category-specific native list as JSON strings. Only
  // generated items tagged with that recovered field/default projection are
  // synthesized; imported and partially mapped items keep their source rows.
  const candidateItems = (Array.isArray(game?.equipment) ? game.equipment : [])
    .filter((item) => item?.nativeSaveRecordProjectable === true);
  const candidateCounts = new Map();
  for (const item of candidateItems) {
    const key = nativeInt32(item?.categoryId) && nativeInt32(item?.nativeId)
      ? `${item.categoryId}:${item.nativeId}` : `local:${item?.id}`;
    candidateCounts.set(key, (candidateCounts.get(key) ?? 0) + 1);
  }
  for (const item of candidateItems) {
    const key = nativeInt32(item?.categoryId) && nativeInt32(item?.nativeId)
      ? `${item.categoryId}:${item.nativeId}` : `local:${item?.id}`;
    const row = projectNativeGeneratedEquipmentRecord(item);
    const tableName = `equips${item.categoryId}_n_value`;
    const sourceTable = archive?.[tableName];
    const encodings = sourceTable?.recordEncodings;
    const validEncodingSource = Array.isArray(sourceTable?.records)
      && Array.isArray(encodings) && encodings.length === sourceTable.records.length
      && encodings.length > 0 && encodings.every((encoding) => encoding === 'json-string');
    if (!row || candidateCounts.get(key) !== 1 || !validEncodingSource) {
      skippedNewEquipmentKeys.add(key);
      continue;
    }
    const existing = effectiveEquipmentRowsByKey.get(key);
    if (existing) {
      const isExactUniqueSourceRow = sourceEquipmentRowCountsByKey.get(key) === 1
        && existing.categoryId === item.categoryId
        && existing.nativeId === item.nativeId
        && existing.tableName === tableName
        && sameNativeEquipmentRecord(existing.row, row);
      if (isExactUniqueSourceRow) continue;
      skippedNewEquipmentKeys.add(key);
      continue;
    }
    let projectedTable = projectedEquipmentTables.get(tableName);
    if (!projectedTable) {
      projectedTable = {
        ...sourceTable,
        records: [...sourceTable.records],
        recordEncodings: [...encodings],
      };
      projectedEquipmentTables.set(tableName, projectedTable);
    }
    const index = projectedTable.records.length;
    projectedTable.records.push(row);
    projectedTable.recordEncodings.push('json-string');
    const source = { categoryId: item.categoryId, nativeId: item.nativeId, tableName, index, row };
    effectiveEquipmentRowsByKey.set(key, source);
    if (nativeInt32(item.nativeOwner) && item.nativeOwner >= 0) {
      const ownedRows = effectiveOwnedRowsByPersonId.get(item.nativeOwner) ?? [];
      ownedRows.push(source);
      effectiveOwnedRowsByPersonId.set(item.nativeOwner, ownedRows);
    }
    projectedNewEquipmentKeys.add(key);
  }

  // The native equipment face table stores each portrait as a JSON-string
  // row with `re: Int32[22]`. Use the current category/ID runtime map, but
  // update only unambiguous matching rows or append when the ID is absent.
  for (const [categoryText, facesById] of Object.entries(game?.nativeEquipmentFacesByCategory ?? {})) {
    const categoryId = Number(categoryText);
    if (!nativeInt32(categoryId) || categoryId < 0 || categoryId >= 5
      || !facesById || typeof facesById !== 'object' || Array.isArray(facesById)) continue;
    const tableName = `equips${categoryId}_face`;
    const sourceTable = archive?.[tableName];
    const encodings = sourceTable?.recordEncodings;
    const validEncodingSource = Array.isArray(sourceTable?.records)
      && Array.isArray(encodings) && encodings.length === sourceTable.records.length
      && encodings.length > 0 && encodings.every((encoding) => encoding === 'json-string');
    for (const [nativeIdText, vector] of Object.entries(facesById)) {
      const nativeId = Number(nativeIdText);
      const key = `${categoryId}:${nativeId}`;
      if (!/^\d+$/.test(nativeIdText) || !nativeInt32(nativeId) || nativeId < 0
        || !equipmentByNativeKey.has(key) || !validNativeEquipmentFaceVector(vector, nativeId)) {
        skippedEquipmentFaceKeys.add(key);
        continue;
      }
      if (!validEncodingSource) {
        skippedEquipmentFaceKeys.add(key);
        continue;
      }
      const matchingIndexes = sourceTable.records.flatMap((row, index) => row?.re?.[0] === nativeId ? [index] : []);
      let projectedTable = projectedEquipmentTables.get(tableName);
      if (matchingIndexes.length > 0) {
        const existingVectors = matchingIndexes.map((index) => sourceTable.records[index]?.re);
        const distinctExisting = new Map(existingVectors.map((existing) => [JSON.stringify(existing), existing]));
        if (distinctExisting.size !== 1 || !validNativeEquipmentFaceVector(existingVectors[0], nativeId)) {
          skippedEquipmentFaceKeys.add(key);
          continue;
        }
        if (JSON.stringify(existingVectors[0]) === JSON.stringify(vector)) continue;
        if (!projectedTable) {
          projectedTable = {
            ...sourceTable,
            records: [...sourceTable.records],
            recordEncodings: [...encodings],
          };
          projectedEquipmentTables.set(tableName, projectedTable);
        }
        for (const index of matchingIndexes) {
          projectedTable.records[index] = { ...projectedTable.records[index], re: [...vector] };
        }
      } else {
        if (!projectedTable) {
          projectedTable = {
            ...sourceTable,
            records: [...sourceTable.records],
            recordEncodings: [...encodings],
          };
          projectedEquipmentTables.set(tableName, projectedTable);
        }
        projectedTable.records.push({ re: [...vector] });
        projectedTable.recordEncodings.push('json-string');
      }
      projectedEquipmentFaceKeys.add(key);
    }
  }

  // root.savenewface serializes the 22-slot Int32 vector into dns.saveface.re.
  // root.qsavegame appends that queue to persons_face.sa, then clears the list.
  // Preserve queued rows even when the same ID is already in the source table:
  // native save output is append-only, including replacement face vectors.
  const personFaceTable = archive?.persons_face;
  const personFaceRecords = Array.isArray(personFaceTable?.records) ? personFaceTable.records : null;
  const personFaceEncodings = Array.isArray(personFaceTable?.recordEncodings)
    && personFaceTable.recordEncodings.length === personFaceRecords?.length
    ? [...personFaceTable.recordEncodings] : null;
  const validPersonFaceEncodingSource = personFaceTable?.format === 'bare-json-sequence'
    && personFaceRecords !== null && personFaceEncodings !== null
    && personFaceEncodings.every((encoding, index) => encoding === 'json-string'
      || (encoding === 'json-value' && personFaceRecords[index] === ''));
  const hasOrderedFaceQueue = Array.isArray(game?.nativeFaceSaveQueue);
  const queuedFaceEntries = hasOrderedFaceQueue
    ? game.nativeFaceSaveQueue.map((entry, index) => ({
      personId: entry?.personId,
      vector: entry?.vector,
      hasVector: Object.hasOwn(entry ?? {}, 'vector'),
      serializedJson: entry?.serializedJson,
      serializationStatus: entry?.serializationStatus,
      rawVector: entry?.rawVector,
      personIndex: index,
    }))
    : (Array.isArray(game?.disciples) ? game.disciples : [])
      .filter((person) => person?.nativeFaceSaveQueued === true)
      .map((person, index) => ({
        personId: person?.id,
        vector: person?.nativeAppearance,
        hasVector: true,
        serializedJson: undefined,
        personIndex: index,
      }));
  let projectedFaces = null;
  for (const {
    personId: id, vector, hasVector, serializedJson,
    serializationStatus, rawVector, personIndex,
  } of queuedFaceEntries) {
    if (!nativeInt32(id) || id < 0) {
      skippedPersonFaceIds.add(`queued:${personIndex}`);
      continue;
    }
    if (serializationStatus === 'unresolved-native-face-vector-json'
      && Array.isArray(rawVector) && rawVector.length >= 1 && rawVector[0] === id) {
      // Preserve the known savenewface call as an unresolved projection so the
      // ZIP export guard can block rather than silently omit this queued row.
      skippedPersonFaceIds.add(id);
      continue;
    }
    if (serializedJson !== undefined) {
      if (serializedJson !== '' || hasVector) {
        skippedPersonFaceIds.add(id);
        continue;
      }
      if (!validPersonFaceEncodingSource) {
        skippedPersonFaceIds.add(id);
        continue;
      }
      if (!projectedFaces) {
        projectedFaces = {
          ...personFaceTable,
          records: [...personFaceRecords],
          recordEncodings: [...personFaceEncodings],
        };
      }
      projectedFaces.records.push(serializedJson);
      projectedFaces.recordEncodings.push('json-value');
      projectedPersonFaceIds.add(id);
      continue;
    }
    const person = { id, sexCode: Array.isArray(vector) ? vector[1] : null };
    if (!validQueuedNativePersonFaceVector(vector, person)) {
      skippedPersonFaceIds.add(id);
      continue;
    }
    if (!validPersonFaceEncodingSource) {
      skippedPersonFaceIds.add(id);
      continue;
    }
    if (!projectedFaces) {
      projectedFaces = {
        ...personFaceTable,
        records: [...personFaceRecords],
        recordEncodings: [...personFaceEncodings],
      };
    }
    projectedFaces.records.push({ re: [...vector] });
    projectedFaces.recordEncodings.push('json-string');
    projectedPersonFaceIds.add(id);
  }

  const lastLiveIndexById = new Map();
  if (liveRecords) liveRecords.forEach((row, index) => {
    if (Number.isInteger(row?.id) && row.id >= 0) lastLiveIndexById.set(row.id, index);
  });
  const partnerSetterDirtyIds = new Set();
  const partnerSetterSourceByTargetId = new Map();
  const partnerSetterAmbiguousTargetIds = new Set();
  for (const person of peopleById.values()) {
    const liveIndex = person.alive === true ? lastLiveIndexById.get(person.id) : undefined;
    const nativeRecord = liveIndex === undefined ? person.nativeImportedRecord : liveRecords[liveIndex];
    if (person.nativePartnerKnown !== true || !nativeRecord || nativeRecord.id !== person.id
      || !Object.hasOwn(nativeRecord, 'partner') || !nativeInt32(nativeRecord.partner) || nativeRecord.partner < -1) continue;
    const localPartnerId = person.partnerId === null ? -1 : person.partnerId;
    if (!nativeInt32(localPartnerId) || localPartnerId < 0 || localPartnerId === nativeRecord.partner
      || !peopleById.has(localPartnerId)) continue;
    partnerSetterDirtyIds.add(person.id);
    partnerSetterDirtyIds.add(localPartnerId);
    if (partnerSetterAmbiguousTargetIds.has(localPartnerId)) continue;
    const previousSourceId = partnerSetterSourceByTargetId.get(localPartnerId);
    if (previousSourceId !== undefined && previousSourceId !== person.id) {
      partnerSetterSourceByTargetId.delete(localPartnerId);
      partnerSetterAmbiguousTargetIds.add(localPartnerId);
    } else {
      partnerSetterSourceByTargetId.set(localPartnerId, person.id);
    }
  }

  // Keep the readable archive view aligned with exact scalar counterparts in
  // the local roster. This is a decoded JSON projection; it does not encode a
  // native save directory or claim that the original app will accept it.
  for (const person of peopleById.values()) {
    // set_live(true) returns before touching dns.deadperson. If a person dies
    // and is revived before qsavegame flushes that queue, the pending death
    // snapshot and the still-live roster row are independent save effects.
    // Keep an existing live source row eligible for projection in that case.
    if (person.alive !== true) continue;
    const index = lastLiveIndexById.get(person.id);
    const source = index === undefined ? null : liveRecords[index];
    if (!source || !person.nativeImportedRecord || person.nativeImportedRecord.id !== person.id) {
      const candidate = liveTableAppendable && projectedLiveRecords
        ? sparseLoadRepairPersonCandidateRecord(person) : null;
      if (candidate) {
        const scalarProjection = projectNativePersonScalars(candidate, person, {
          partnerTargetResolved: Number.isInteger(person.partnerId)
            && person.partnerId >= 0 && peopleById.has(person.partnerId),
        });
        projectedLiveRecords.push(scalarProjection.record);
        sourceLiveRecordEncodings?.push('json-string');
        projectedPartialLivePersonIds.add(person.id);
        continue;
      }
      // Without a matching imported source record, there is no trustworthy
      // complete native row to update or emit. Report every such omission.
      skippedLivePersonIds.add(person.id);
      continue;
    }
    const partnerTargetResolved = Number.isInteger(person.partnerId)
      && person.partnerId >= 0 && peopleById.has(person.partnerId);
    const scalarProjection = projectNativePersonScalars(source, person, {
      partnerTargetResolved,
      partnerSetterDirty: partnerSetterDirtyIds.has(person.id),
      partnerSetterSourceId: partnerSetterSourceByTargetId.get(person.id) ?? null,
      partnerSetterTargetAmbiguous: partnerSetterAmbiguousTargetIds.has(person.id),
    });
    const equipmentProjection = projectNativePersonEquipmentSlots(
      scalarProjection.record,
      person,
      equipmentByLocalId,
      effectiveEquipmentRowsByKey,
    );
    for (const slot of equipmentProjection.projectedSlots) projectedLiveEquipmentSlotIds.add(person.id);
    if (equipmentProjection.skippedSlots.length > 0) skippedLiveEquipmentSlotIds.add(person.id);
    if (scalarProjection.changed || equipmentProjection.changed) {
      projectedLiveRecords[index] = equipmentProjection.record;
      projectedLivePersonIds.add(person.id);
    }
  }

  for (const id of queuedIds) {
    const person = peopleById.get(id);
    let source = person?.nativeImportedRecord;
    if (!source || source.id !== id) {
      // root.qsavegame serializes the queued dns.persons object itself. For
      // the narrow loadgame repair route, reuse the same provenance-gated
      // partial row builder used by the live roster projection.
      source = sparseLoadRepairPersonCandidateRecord(person, { includeDeadSnapshot: true });
    }
    if (!source || source.id !== id) {
      skippedIds.add(id);
      continue;
    }
    const partnerTargetResolved = Number.isInteger(person.partnerId)
      && person.partnerId >= 0 && peopleById.has(person.partnerId);
    const scalarProjection = projectNativePersonScalars(source, person, {
      partnerTargetResolved,
      partnerSetterDirty: partnerSetterDirtyIds.has(person.id),
      partnerSetterSourceId: partnerSetterSourceByTargetId.get(person.id) ?? null,
      partnerSetterTargetAmbiguous: partnerSetterAmbiguousTargetIds.has(person.id),
    });
    const equipmentProjection = projectNativePersonEquipmentSlots(
      scalarProjection.record,
      person,
      equipmentByLocalId,
      effectiveEquipmentRowsByKey,
    );
    if (equipmentProjection.projectedSlots.length > 0) projectedEquipmentSlotIds.add(id);
    const allEquipmentSlotsKnown = Array.isArray(person.nativeEquipmentSlotsKnown)
      && person.nativeEquipmentSlotsKnown.length === 5
      && person.nativeEquipmentSlotsKnown.every((known) => known === true);
    if (equipmentProjection.skippedSlots.length > 0 || !allEquipmentSlotsKnown) {
      skippedEquipmentSlotIds.add(id);
    }
    const projected = {
      ...equipmentProjection.record,
      _live: Boolean(person.alive),
      onchange: scalarProjection.nativeSetterChanged || source.onchange === true
        ? true
        : typeof person.nativeOnChange === 'boolean' ? person.nativeOnChange : true,
    };
    if (nativeInt32(person.attack)) projected._atk = person.attack;
    if (nativeInt32(person.nativeJob)) projected._job = person.nativeJob;

    // Native saves retain prior dead-person snapshots and append each newly
    // flushed ID; they do not rewrite the earlier history rows by ID.
    records.push(projected);
    projectedDeadRecordEncodings?.push('json-string');
    projectedDeadRecordIndexById.set(id, records.length - 1);
    projectedIds.add(id);
  }

  // deadfly updates root equipment objects owned by each deceased. The source
  // archive stores those objects in category tables; root.loadgame resolves
  // duplicate IDs with last-write-wins, so project only the effective row.
  for (const id of projectedIds) {
    for (const { categoryId, nativeId, tableName, index, row } of effectiveOwnedRowsByPersonId.get(id) ?? []) {
      const key = `${categoryId}:${nativeId}`;
      const item = equipmentByNativeKey.get(key);
      const ownerId = item?.nativeOwner;
      if (ownerId === id) continue;
      if (!item || item.nativeOwnerKnown === false || !Number.isInteger(ownerId)
        || ownerId < -1 || ownerId > 0x7fffffff) {
        skippedEquipmentOwnerKeys.add(key);
        continue;
      }
      let projectedTable = projectedEquipmentTables.get(tableName);
      if (!projectedTable) {
        const sourceTable = archive[tableName];
        projectedTable = { ...sourceTable, records: [...sourceTable.records] };
        projectedEquipmentTables.set(tableName, projectedTable);
      }
      projectedTable.records[index] = { ...row, _owner: ownerId };
      projectedEquipmentOwnerKeys.add(key);
    }
  }

  // Imported gear carries its original _owner value separately from the local
  // owner. When gameplay moves a known native item, project that exact owner
  // field into the effective last-write-wins table row.
  for (const item of equipmentByNativeKey.values()) {
    if (item.nativeOwnerKnown !== true || !nativeInt32(item.nativeOwner) || item.nativeOwner < -2) continue;
    const key = `${item.categoryId}:${item.nativeId}`;
    const source = effectiveEquipmentRowsByKey.get(key);
    if (!source || !nativeInt32(source.row?._owner) || source.row._owner < -2
      || item.nativeOwnerRaw !== source.row._owner || item.nativeOwner === source.row._owner) continue;
    let projectedTable = projectedEquipmentTables.get(source.tableName);
    if (!projectedTable) {
      const sourceTable = archive[source.tableName];
      projectedTable = { ...sourceTable, records: [...sourceTable.records] };
      projectedEquipmentTables.set(source.tableName, projectedTable);
    }
    projectedTable.records[source.index] = { ...source.row, _owner: item.nativeOwner };
    projectedEquipmentOwnerKeys.add(key);
  }

  // root.repair clears equip.mar and writes equip.onchange=true. When the
  // imported item's known damage flag has changed from the effective source
  // row's true value to false, project those exact writes into a copied row.
  // Do not touch soulb: the same-build field declaration places it at +0x29,
  // while repair's +0x28 store is equip.onchange.
  for (const item of equipmentByNativeKey.values()) {
    if (item.nativeMarKnown !== true || item.mar !== false) continue;
    const key = `${item.categoryId}:${item.nativeId}`;
    const source = effectiveEquipmentRowsByKey.get(key);
    if (!source || source.row?.mar !== true) continue;
    let projectedTable = projectedEquipmentTables.get(source.tableName);
    if (!projectedTable) {
      const sourceTable = archive[source.tableName];
      projectedTable = { ...sourceTable, records: [...sourceTable.records] };
      projectedEquipmentTables.set(source.tableName, projectedTable);
    }
    const currentRow = projectedTable.records[source.index];
    projectedTable.records[source.index] = {
      ...currentRow,
      mar: false,
      onchange: true,
    };
    projectedEquipmentRepairKeys.add(key);
  }

  // person.reladead writes only _feel for events 48/49, _level_s for event
  // 47, and onchange=true. Apply the final local value to a copied live row or
  // to a newly appended dead snapshot when that relative also died in this
  // save cycle. The source ID links each event to a queued local death.
  const queuedDeathIds = queuedIdSet;
  for (const person of peopleById.values()) {
    const relationEvents = (Array.isArray(person.nativeHistoryEvents) ? person.nativeHistoryEvents : [])
      .filter((event) => [47, 48, 49].includes(event?.eventId)
        && Number.isInteger(event.sourcePersonId) && queuedDeathIds.has(event.sourcePersonId));
    if (relationEvents.length === 0) continue;

    const deadRecordIndex = projectedDeadRecordIndexById.get(person.id);
    let liveRecordIndex = -1;
    if (!Number.isInteger(deadRecordIndex) && projectedLiveRecords) {
      for (let index = 0; index < projectedLiveRecords.length; index += 1) {
        if (projectedLiveRecords[index]?.id === person.id) liveRecordIndex = index;
      }
    }
    const row = Number.isInteger(deadRecordIndex)
      ? records[deadRecordIndex]
      : liveRecordIndex >= 0 ? projectedLiveRecords[liveRecordIndex] : null;
    if (!row || (typeof row.onchange !== 'boolean' && row.onchange !== undefined)) {
      skippedDeathRelationPersonIds.add(person.id);
      continue;
    }

    const updated = { ...row, onchange: true };
    let fieldSkipped = false;
    if (relationEvents.some((event) => event.eventId === 48 || event.eventId === 49)) {
      if (Number.isInteger(row._feel) && Number.isInteger(person.feel)) updated._feel = person.feel;
      else fieldSkipped = true;
    }
    if (relationEvents.some((event) => event.eventId === 47)) {
      if (Number.isInteger(row._level_s) && Number.isInteger(person.layer)) updated._level_s = person.layer;
      else fieldSkipped = true;
    }
    if (Number.isInteger(deadRecordIndex)) records[deadRecordIndex] = updated;
    else projectedLiveRecords[liveRecordIndex] = updated;
    projectedDeathRelationPersonIds.add(person.id);
    if (fieldSkipped) skippedDeathRelationPersonIds.add(person.id);
  }

  // The death queue can still contain an ID after set_live(true); that setter
  // does not remove it. Its pending death snapshot is serialized separately,
  // while a person whose current _live value is true remains on the live roster.
  const liveIdsToRemove = new Set([...projectedIds]
    .filter((id) => peopleById.get(id)?.alive !== true));
  const retainedLiveIndexes = projectedLiveRecords
    ? projectedLiveRecords.map((record, index) => ({ record, index }))
      .filter(({ record }) => !liveIdsToRemove.has(record?.id))
    : [];
  const projectedLiveRoster = projectedLiveRecords ? retainedLiveIndexes.map(({ record }) => record) : null;
  const projectedLiveRecordEncodings = sourceLiveRecordEncodings
    ? retainedLiveIndexes.map(({ index }) => sourceLiveRecordEncodings[index])
    : null;
  const projectedDeadTable = table
    ? {
      ...table,
      records,
      ...(projectedDeadRecordEncodings ? { recordEncodings: projectedDeadRecordEncodings } : {}),
    }
    : queuedIds.length > 0
      ? { format: 'bare-json-sequence', records, recordEncodings: records.map(() => 'json-string') }
      : null;

  const personalHistoryTable = archive.persons_log;
  const personalHistoryRecords = Array.isArray(personalHistoryTable?.records)
    ? personalHistoryTable.records : null;
  const personalHistoryRecordEncodings = Array.isArray(personalHistoryTable?.recordEncodings)
    && personalHistoryTable.recordEncodings.length === personalHistoryRecords?.length
    ? [...personalHistoryTable.recordEncodings] : null;
  const appendableHistoryFormats = new Set(['re-envelope', 'json-array', 'bare-json-sequence']);
  const historyEncodingKnown = personalHistoryRecordEncodings !== null
    && personalHistoryRecordEncodings.every((encoding) => encoding === 'json-string');
  const historyFormatKnown = appendableHistoryFormats.has(personalHistoryTable?.format);
  const appendedPersonalHistoryRows = [];
  for (const [personIndex, person] of (Array.isArray(game?.disciples) ? game.disciples : []).entries()) {
    if (!nativeInt32(person?.id) || person.id < 0 || !Array.isArray(person.nativeHistoryEvents)) continue;
    for (const [eventIndex, event] of person.nativeHistoryEvents.entries()) {
      if (![35, 36, 37, 47, 48, 49, 51, 52, 53, 54, 55, 56, 57, 58, 65, 66, 67, 68, 69, 70, 71, 78, 79, 80, 91, 92, 93, 179,
        87, 88, 112, 115, 117, 118, 119, 121, 122, 123, 125, 138, 139, 142, 143, 144, 147, 148,
        2, 7, 17, 18, 19, 20, 21, 22, 59, 97, 102, 103, 104, 107, 108, 109, 110, 111]
        .includes(event?.eventId)) continue;
      // Imported rows already exist in the retained native archive. Only
      // append new local events; duplicating imported rows changes native order.
      if (Number.isSafeInteger(event.nativeImportedArchiveRowIndex)
        && event.nativeImportedArchiveRowIndex >= 0) continue;
      const nativePayload = event.nativeInputPayload;
      const commonValid = event.nativeYearKnown === true && nativeInt32(event.nativeYear)
        && event.payloadOffset === 1
        && Number.isSafeInteger(event.nativeHistorySequence) && event.nativeHistorySequence >= 0
        && Array.isArray(nativePayload) && nativePayload.length >= 2
        && nativePayload.every(nativeInt32)
        && nativePayload[0] === event.nativeYear;
      const expectedAddayPayloadLength = event.eventId === 103 || event.eventId === 104
        ? 3 : event.eventId === 107 ? 1 : 2;
      const validAddayPayload = commonValid && [103, 104, 107, 108, 109].includes(event.eventId)
        && Array.isArray(event.payload) && event.payload.length === expectedAddayPayloadLength
        && event.payload.every(nativeInt32) && event.payload[0] === event.eventId
        && nativePayload.length === event.payload.length + 1
        && nativePayload.slice(1).every((value, index) => value === event.payload[index])
        && event.payload.slice(1).every((value) => value >= 0)
        && (event.eventId === 103 || event.eventId === 104
          ? event.payload[1] !== event.payload[2] && [event.payload[1], event.payload[2]].includes(person.id)
          : event.eventId === 107 || event.payload[1] === person.id);
      const validAddayPar0GiftPayload = commonValid && event.eventId === 179
        && event.historyKind === 'native-adday-par0-gift'
        && nativePayload.length === 6
        && Array.isArray(event.payload) && event.payload.length === 5
        && event.payload.every(nativeInt32) && event.payload[0] === 179
        && nativeInt32(event.sourcePersonId) && event.sourcePersonId >= 0
        && nativeInt32(event.recipientPersonId) && event.recipientPersonId >= 0
        && event.sourcePersonId !== event.recipientPersonId
        && event.payload[1] === event.sourcePersonId
        && event.payload[2] === event.recipientPersonId
        && nativeInt32(event.equipmentType) && event.payload[3] === event.equipmentType
        && nativeInt32(event.equipmentId) && event.equipmentId >= 0
        && event.payload[4] === event.equipmentId
        && (person.id === event.sourcePersonId || person.id === event.recipientPersonId)
        && event.historyPersonId === person.id
        && nativePayload.slice(1).every((value, index) => value === event.payload[index]);
      const validRelationshipDeparturePayload = commonValid && [68, 125].includes(event.eventId)
        && nativePayload.length === 4
        && nativeInt32(event.relationCode) && [-1, 0, 1, 2, 3, 4, 5].includes(event.relationCode)
        && nativeInt32(event.sourcePersonId) && event.sourcePersonId >= 0
        && nativePayload[1] === event.eventId
        && nativePayload[2] === event.relationCode && nativePayload[3] === event.sourcePersonId;
      const validDeathRelationshipPayload = commonValid && [47, 48, 49].includes(event.eventId)
        && nativePayload.length === 4
        && nativeInt32(event.relatedPersonId) && event.relatedPersonId === person.id
        && nativeInt32(event.relationCode) && [-1, 0, 1, 2, 3, 4, 5].includes(event.relationCode)
        && nativeInt32(event.sourcePersonId) && event.sourcePersonId >= 0
        && nativePayload[1] === event.eventId
        && nativePayload[2] === event.relationCode && nativePayload[3] === event.sourcePersonId;
      const validAutoRecruitmentPersonalPayload = commonValid && [51, 52, 53].includes(event.eventId)
        && nativePayload.length === 4
        && Array.isArray(event.payload) && event.payload.length === 3
        && event.payload.every(nativeInt32) && event.payload[0] === event.eventId
        && event.payload[1] >= 0 && event.payload[2] >= 0
        && nativePayload.slice(1).every((value, index) => value === event.payload[index])
        && (event.eventId === 51
          ? event.payload[2] !== person.id
          : event.payload[1] === person.id && event.payload[2] !== person.id);
      const validRelationshipCallbackPersonalPayload = commonValid
        && [35, 36, 37, 78, 79, 80].includes(event.eventId)
        && nativePayload.length === event.payload?.length + 1
        && Array.isArray(event.payload) && event.payload.every(nativeInt32)
        && event.payload[0] === event.eventId
        && nativePayload.slice(1).every((value, index) => value === event.payload[index])
        && ([35, 36].includes(event.eventId)
          ? event.payload.length === 2 && event.payload[1] >= 0 && event.payload[1] !== person.id
          : [37, 80].includes(event.eventId)
            ? event.payload.length === 3 && event.payload[1] >= 0
              && event.payload[2] >= 0 && event.payload[2] !== person.id
            : event.payload.length === 3
              && (event.payload[1] === -1 || Object.hasOwn(NATIVE_FAMILY_NAMES, event.payload[1]))
              && event.payload[2] >= 0 && event.payload[2] !== person.id);
      const validEvent58Payload = commonValid && event.eventId === 58
        && nativePayload.length === 5
        && Array.isArray(event.payload) && event.payload.length === 4
        && event.payload.every(nativeInt32) && event.payload[0] === 58
        && event.payload[1] === person.id
        && event.payload[2] >= 0 && event.payload[2] <= 7
        && event.payload[3] >= 0
        && nativePayload.slice(1).every((value, index) => value === event.payload[index]);
      const validEvent65Payload = commonValid && event.eventId === 65
        && nativePayload.length === 4
        && Array.isArray(event.payload) && event.payload.length === 3
        && event.payload.every(nativeInt32) && event.payload[0] === 65
        && (event.payload[1] === -1 || Object.hasOwn(NATIVE_FAMILY_NAMES, event.payload[1]))
        && event.payload[2] >= 0 && event.payload[2] !== person.id
        && nativePayload.slice(1).every((value, index) => value === event.payload[index]);
      const validEvent66Payload = commonValid && event.eventId === 66
        && nativePayload.length === 4
        && Array.isArray(event.payload) && event.payload.length === 3
        && event.payload.every(nativeInt32) && event.payload[0] === 66
        && event.payload[1] === -1 && event.payload[2] >= 0 && event.payload[2] !== person.id
        && event.historyPersonId === person.id && event.sourcePersonId === event.payload[2]
        && nativePayload.slice(1).every((value, index) => value === event.payload[index]);
      const validEvent69Payload = commonValid && event.eventId === 69
        && nativePayload.length === 2
        && Array.isArray(event.payload) && event.payload.length === 1
        && event.payload[0] === 69 && nativePayload[1] === 69;
      const validEvent67Payload = commonValid && event.eventId === 67
        && nativePayload.length === 2
        && Array.isArray(event.payload) && event.payload.length === 1
        && event.payload[0] === 67 && nativePayload[1] === 67;
      const validEvent54Payload = commonValid && event.eventId === 54
        && nativePayload.length === 4
        && Array.isArray(event.payload) && event.payload.length === 3
        && event.payload.every(nativeInt32) && event.payload[0] === 54
        && event.payload[1] >= 4 && event.payload[1] <= 6
        && event.payload[2] >= 0 && event.payload[2] !== person.id
        && event.sourcePersonId === person.id
        && event.createdPersonId === event.payload[2]
        && event.familyCode === event.payload[1]
        && event.personId === event.payload[2]
        && nativePayload.slice(1).every((value, index) => value === event.payload[index]);
      const validEvent56Payload = commonValid && event.eventId === 56
        && nativePayload.length === 5
        && Array.isArray(event.payload) && event.payload.length === 4
        && event.payload.every(nativeInt32) && event.payload[0] === 56
        && event.payload[1] === person.id && event.payload[1] >= 0
        && event.payload[2] >= 0 && event.payload[2] <= 7
        && event.payload[3] >= 0 && event.payload[3] !== person.id
        && nativePayload.slice(1).every((value, index) => value === event.payload[index]);
      const validEvent57Payload = commonValid && event.eventId === 57
        && nativePayload.length === 7
        && Array.isArray(event.payload) && event.payload.length === 6
        && event.payload.every(nativeInt32) && event.payload[0] === 57
        && event.payload[1] >= 0
        && (event.payload[2] === -1 || (event.payload[2] >= 0 && event.payload[2] <= 7))
        && event.payload[3] >= 0
        && event.payload[4] >= 0 && event.payload[4] < NATIVE_PERSON_EQUIPMENT_SLOT_COUNT
        && event.payload[5] >= 0
        && nativePayload.slice(1).every((value, index) => value === event.payload[index]);
      const validEvent55Payload = commonValid && event.eventId === 55
        && nativePayload.length === 7
        && Array.isArray(event.payload) && event.payload.length === 6
        && event.payload.every(nativeInt32) && event.payload[0] === 55
        && (event.payload[1] === -1 || Object.hasOwn(NATIVE_FAMILY_NAMES, event.payload[1]))
        && event.payload[2] >= 0 && event.payload[3] === person.id
        && event.payload[2] !== person.id
        && event.payload[4] >= 0 && event.payload[4] < NATIVE_PERSON_EQUIPMENT_SLOT_COUNT
        && event.payload[5] >= 0
        && nativePayload.slice(1).every((value, index) => value === event.payload[index]);
      // Event 55 stores an equipment reference in persons_log. If that ID is
      // a local equipment object, it must resolve to a category-matched native
      // row before the history can be exported. Generated items may use a
      // different local ID, so rewrite the payload only when the projected
      // native row proves the mapping. Never infer a native ID from the local
      // one. Rows with no matching local object retain the imported/native
      // reference behavior used by older archive-only callers.
      let event55EquipmentReferenceValid = true;
      let projectedNativePayload = nativePayload;
      if (validEvent55Payload) {
        const localEquipment = equipmentByLocalId.get(event.payload[5]);
        if (localEquipment) {
          const categoryId = event.payload[4];
          const nativeId = localEquipment.nativeId;
          const nativeKey = `${categoryId}:${nativeId}`;
          const nativeRow = effectiveEquipmentRowsByKey.get(nativeKey);
          event55EquipmentReferenceValid = localEquipment.categoryId === categoryId
            && nativeInt32(nativeId) && nativeId >= 0
            && nativeRow?.categoryId === categoryId && nativeRow.nativeId === nativeId;
          if (event55EquipmentReferenceValid) {
            projectedNativePayload = [...nativePayload];
            projectedNativePayload[projectedNativePayload.length - 1] = nativeId;
          }
        }
      }
      const validEvent93Payload = commonValid && event.eventId === 93
        && nativePayload.length === 2
        && Array.isArray(event.payload) && event.payload.length === 1
        && event.payload[0] === 93 && nativePayload[1] === 93;
      const validLegacyHistoryPayload = commonValid && [7, 17, 18].includes(event.eventId)
        && Array.isArray(event.payload)
        && event.payload.every(nativeInt32)
        && event.payload[0] === event.eventId
        && nativePayload.length === event.payload.length + 1
        && nativePayload.slice(1).every((value, index) => value === event.payload[index])
        && (event.eventId === 7
          ? event.payload.length === 3 && event.payload[1] >= 0 && event.payload[2] >= 0
            && nativeInt32(event.sourcePersonId) && event.sourcePersonId === event.payload[1]
            && event.legacyId === event.payload[2] && event.sourcePersonId !== person.id
          : event.eventId === 17
            ? event.payload.length === 3 && event.payload[1] >= 0 && event.payload[2] >= 0
              && nativeInt32(event.heirPersonId) && event.heirPersonId === event.payload[1]
              && event.legacyId === event.payload[2] && event.heirPersonId !== person.id
            : event.payload.length === 2 && event.payload[1] >= 0
              && event.legacyId === event.payload[1]);
      const validEvent59Payload = commonValid && event.eventId === 59
        && nativePayload.length === 7
        && Array.isArray(event.payload) && event.payload.length === 6
        && event.payload.every(nativeInt32) && event.payload[0] === 59
        && (event.payload[1] === -1 || Object.hasOwn(NATIVE_FAMILY_NAMES, event.payload[1]))
        && event.payload[2] >= 0 && event.payload[3] === person.id
        && event.payload[2] !== event.payload[3]
        && event.payload[4] >= 0 && (event.payload[5] === 0 || event.payload[5] === 1)
        && event.sourcePersonId === event.payload[2]
        && event.targetPersonId === person.id
        && event.relatedPersonId === person.id
        && event.fami === event.payload[1]
        && event.compensationAmount === event.payload[4]
        && event.compensationDisplayFlag === event.payload[5]
        && nativePayload.slice(1).every((value, index) => value === event.payload[index]);
      const validLvupHistoryPayload = commonValid && [21, 22].includes(event.eventId)
        && nativePayload.length === 4
        && Array.isArray(event.payload) && event.payload.length === 3
        && event.payload.every(nativeInt32) && event.payload[0] === event.eventId
        && event.payload[1] >= 0 && event.payload[2] >= 0
        && event.nativeLevel === event.payload[1]
        && event.nativeStage === event.payload[2]
        && nativePayload.slice(1).every((value, index) => value === event.payload[index]);
      const validTag12SurvivalPayload = commonValid && [97, 102].includes(event.eventId)
        && nativePayload.length === 2
        && Array.isArray(event.payload) && event.payload.length === 1
        && event.payload[0] === event.eventId && nativePayload[1] === event.eventId;
      const validDeathFlyHistoryPayload = commonValid && [19, 20].includes(event.eventId)
        && Array.isArray(event.payload)
        && event.payload.every(nativeInt32)
        && event.payload[0] === event.eventId
        && nativePayload.length === event.payload.length + 1
        && nativePayload.slice(1).every((value, index) => value === event.payload[index])
        && nativeInt32(event.relatedPersonId) && event.relatedPersonId === person.id
        && (event.eventId === 19
          ? event.payload.length === 2 && event.payload[1] >= 0 && event.payload[1] !== person.id
            && nativeInt32(event.heirPersonId) && event.heirPersonId === event.payload[1]
          : event.payload.length === 1 && event.heirPersonId === undefined);
      const validEvent2Payload = commonValid && event.eventId === 2
        && nativePayload.length === 2
        && Array.isArray(event.payload) && event.payload.length === 1
        && event.payload[0] === 2 && nativePayload[1] === 2
        && event.relatedPersonId === person.id;
      const validEvent139Payload = event.eventId === 139
        && event.nativeYearKnown === true && nativeInt32(event.nativeYear)
        && event.payloadOffset === 1
        && Array.isArray(event.payload) && event.payload.length === 1 && event.payload[0] === 139
        && Array.isArray(nativePayload) && nativePayload.length === 2
        && nativePayload.every(nativeInt32) && nativePayload[0] === 0 && nativePayload[1] === 139
        && Number.isSafeInteger(event.nativeHistorySequence) && event.nativeHistorySequence >= 0;
      const validEvent142Payload = commonValid && event.eventId === 142
        && nativePayload.length === 6
        && Array.isArray(event.payload) && event.payload.length === 5
        && event.payload.every(nativeInt32) && event.payload[0] === 142
        && nativeInt32(event.sourcePersonId) && event.sourcePersonId >= 0
        && nativeInt32(event.recipientPersonId) && event.recipientPersonId >= 0
        && event.sourcePersonId !== event.recipientPersonId
        && event.payload[1] === event.sourcePersonId
        && event.payload[2] === event.recipientPersonId
        && (person.id === event.sourcePersonId || person.id === event.recipientPersonId)
        && nativeInt32(event.equipmentCategoryId)
        && event.equipmentCategoryId >= 0 && event.equipmentCategoryId < NATIVE_PERSON_EQUIPMENT_SLOT_COUNT
        && event.payload[3] === event.equipmentCategoryId
        && nativeInt32(event.equipmentId) && event.equipmentId >= 0
        && event.payload[4] === event.equipmentId
        && nativePayload.slice(1).every((value, index) => value === event.payload[index]);
      const validPartnerBreakthroughPayload = commonValid && [91, 92].includes(event.eventId)
        && nativePayload.length === 5
        && Array.isArray(event.payload) && event.payload.length === 4
        && event.payload.every(nativeInt32) && event.payload[0] === event.eventId
        && nativeInt32(event.sourcePersonId) && event.sourcePersonId >= 0
        && nativeInt32(event.partnerPersonId) && event.partnerPersonId >= 0
        && event.sourcePersonId !== event.partnerPersonId
        && event.payload[1] === event.sourcePersonId
        && (event.payload[2] === 17 || event.payload[2] === 18)
        && event.tagId === event.payload[2]
        && event.payload[3] === event.partnerPersonId
        && (person.id === event.sourcePersonId || person.id === event.partnerPersonId)
        && nativePayload.slice(1).every((value, index) => value === event.payload[index]);
      const validEvent147Payload = commonValid && event.eventId === 147
        && nativePayload.length === 4
        && Array.isArray(event.payload) && event.payload.length === 3
        && event.payload.every(nativeInt32) && event.payload[0] === 147
        && event.payload[1] >= 0 && event.payload[2] >= 0
        && event.payload[1] !== event.payload[2]
        && (person.id === event.payload[1] || person.id === event.payload[2])
        && nativePayload.slice(1).every((value, index) => value === event.payload[index]);
      const validEvent148Payload = commonValid && event.eventId === 148
        && nativePayload.length === 4
        && Array.isArray(event.payload) && event.payload.length === 3
        && event.payload.every(nativeInt32) && event.payload[0] === 148
        && nativeInt32(event.sourcePersonId) && event.sourcePersonId >= 0
        && nativeInt32(event.candidatePersonId) && event.candidatePersonId >= 0
        && event.sourcePersonId !== event.candidatePersonId
        && event.payload[1] === event.sourcePersonId
        && event.payload[2] === event.candidatePersonId
        && (person.id === event.sourcePersonId || person.id === event.candidatePersonId)
        && nativePayload.slice(1).every((value, index) => value === event.payload[index]);
      const validReplacementSpousePayload = commonValid && [143, 144].includes(event.eventId)
        && nativePayload.length === 4
        && Array.isArray(event.payload) && event.payload.length === 3
        && event.payload.every(nativeInt32) && event.payload[0] === event.eventId
        && nativeInt32(event.candidatePersonId) && event.candidatePersonId >= 0
        && nativeInt32(event.sourcePersonId) && event.sourcePersonId >= 0
        && event.candidatePersonId !== event.sourcePersonId
        && event.payload[1] === event.candidatePersonId
        && event.payload[2] === event.sourcePersonId
        && (person.id === event.candidatePersonId || person.id === event.sourcePersonId)
        && nativePayload.slice(1).every((value, index) => value === event.payload[index]);
      const validEvent70Payload = commonValid && event.eventId === 70
        && nativePayload.length === 4
        && Array.isArray(event.payload) && event.payload.length === 3
        && event.payload.every(nativeInt32) && event.payload[0] === 70
        && event.payload[1] >= 0 && event.payload[2] === person.id
        && event.relatedPersonId === person.id
        && event.payload[1] !== person.id
        && nativePayload.slice(1).every((value, index) => value === event.payload[index]);
      const validBirthPayload = commonValid && (event.eventId === 71 || event.eventId === 87)
        && nativePayload.length === 4
        && nativeInt32(event.sourcePersonId) && event.sourcePersonId >= 0
        && nativeInt32(event.childPersonId) && event.childPersonId >= 0
        && event.sourcePersonId !== event.childPersonId
        && Array.isArray(event.payload) && event.payload.length === 3
        && event.payload.every(nativeInt32)
        && nativePayload.slice(1).every((value, index) => value === event.payload[index])
        && (event.eventId === 71
          ? person.id === event.sourcePersonId
            && event.payload[0] === 71 && event.payload[1] === event.sourcePersonId
            && event.payload[2] === event.childPersonId
          : person.id === event.childPersonId
            && event.payload[0] === 87 && event.payload[1] === 2
            && event.payload[2] === event.sourcePersonId)
        && (event.historyPersonId === undefined || event.historyPersonId === person.id);
      const validAddayPartnerChildBirthPayload = commonValid && event.eventId === 87
        && nativePayload.length === 2
        && nativeInt32(person.id) && person.id >= 0
        && (event.historyPersonId === undefined || event.historyPersonId === person.id)
        && (event.childPersonId === undefined || event.childPersonId === person.id)
        && Array.isArray(event.payload) && event.payload.length === 1
        && event.payload[0] === 87 && nativePayload[1] === 87;
      const validAddayPartnerParentHistoryPayload = commonValid && event.eventId === 88
        && nativePayload.length === 4
        && Array.isArray(event.payload) && event.payload.length === 3
        && event.payload.every(nativeInt32) && event.payload[0] === 88
        && nativePayload.slice(1).every((value, index) => value === event.payload[index])
        && nativeInt32(event.sourcePersonId) && event.sourcePersonId >= 0
        && nativeInt32(event.partnerPersonId) && event.partnerPersonId >= 0
        && nativeInt32(event.childPersonId) && event.childPersonId >= 0
        && event.sourcePersonId !== event.partnerPersonId
        && event.sourcePersonId !== event.childPersonId
        && event.partnerPersonId !== event.childPersonId
        && ((person.id === event.sourcePersonId && event.payload[1] === event.partnerPersonId)
          || (person.id === event.partnerPersonId && event.payload[1] === event.sourcePersonId))
        && (event.historyPersonId === undefined || event.historyPersonId === person.id)
        && event.payload[2] === event.childPersonId;
      const validEvent121Payload = commonValid && event.eventId === 121
        && nativePayload.length === 4
        && person.id >= 0
        && Array.isArray(event.payload) && event.payload.length === 3
        && event.payload.every(nativeInt32) && event.payload[0] === 121
        && event.payload[1] === person.id && event.payload[2] >= 0
        && nativePayload[1] === 121 && nativePayload[2] === person.id
        && nativePayload[3] === event.payload[2];
      const validEvent110Payload = commonValid && event.eventId === 110
        && nativePayload.length === 3
        && Array.isArray(event.payload) && event.payload.length === 2
        && event.payload.every(nativeInt32) && event.payload[0] === 110
        && event.payload[1] === person.id && person.id >= 0
        && event.relatedPersonId === person.id
        && nativePayload[1] === 110 && nativePayload[2] === person.id;
      const validEvent111Payload = commonValid && event.eventId === 111
        && nativePayload.length === 4
        && Array.isArray(event.payload) && event.payload.length === 3
        && event.payload.every(nativeInt32) && event.payload[0] === 111
        && event.payload[1] >= -1 && event.payload[2] === person.id && person.id >= 0
        && event.relatedPersonId === person.id
        && nativePayload[1] === 111 && nativePayload[2] === event.payload[1]
        && nativePayload[3] === person.id;
      const validEvent112Payload = commonValid && event.eventId === 112
        && nativePayload.length === 4
        && Array.isArray(event.payload) && event.payload.length === 3
        && event.payload.every(nativeInt32) && event.payload[0] === 112
        && event.payload[1] === person.id && event.payload[2] >= 0
        && event.relatedPersonId === person.id
        && nativePayload[1] === 112 && nativePayload[2] === person.id
        && nativePayload[3] === event.payload[2];
      const validEvent115Payload = commonValid && event.eventId === 115
        && nativePayload.length === 4
        && Array.isArray(event.payload) && event.payload.length === 3
        && event.payload.every(nativeInt32) && event.payload[0] === 115
        && event.payload[1] >= -1 && event.payload[2] === person.id
        && event.relatedPersonId === person.id
        && nativePayload[1] === 115 && nativePayload[2] === event.payload[1]
        && nativePayload[3] === person.id;
      const validFamilySevenAddayPayload = commonValid && [122, 123].includes(event.eventId)
        && nativePayload.length === 4
        && Array.isArray(event.payload) && event.payload.length === 3
        && event.payload.every(nativeInt32) && event.payload[0] === event.eventId
        && event.payload[1] === person.id && event.payload[2] >= 0
        && nativePayload[1] === event.eventId && nativePayload[2] === person.id
        && nativePayload[3] === event.payload[2];
      const validEvent118Payload = commonValid && event.eventId === 118
        && nativePayload.length === 5
        && Array.isArray(event.payload) && event.payload.length === 4
        && event.payload.every(nativeInt32) && event.payload[0] === 118
        && event.payload.slice(1).every((value) => value >= 0)
        && nativePayload[1] === 118
        && nativePayload.slice(2).every((value, index) => value === event.payload[index + 1])
        && (person.id === event.payload[1]
          ? event.relatedPersonId === event.payload[3]
          : person.id === event.payload[3] && event.relatedPersonId === event.payload[1]);
      const validEvent119Payload = commonValid && event.eventId === 119
        && nativePayload.length === 4
        && Array.isArray(event.payload) && event.payload.length === 3
        && event.payload.every(nativeInt32) && event.payload[0] === 119
        && event.payload[1] >= 0 && event.payload[2] >= 0 && event.payload[1] !== event.payload[2]
        && nativePayload[1] === 119
        && nativePayload.slice(2).every((value, index) => value === event.payload[index + 1])
        && (person.id === event.payload[1] || person.id === event.payload[2])
        && event.candidatePersonId === event.payload[1]
        && event.sourcePersonId === event.payload[2];
      const validEvent117138Payload = commonValid && [117, 138].includes(event.eventId)
        && nativePayload.length === 4
        && Array.isArray(event.payload) && event.payload.length === 3
        && event.payload.every(nativeInt32) && event.payload[0] === event.eventId
        && event.payload[1] >= -1 && event.payload[2] === person.id
        && nativePayload[1] === event.eventId
        && nativePayload[2] === event.payload[1] && nativePayload[3] === person.id;
      const validNativePayload = validEvent139Payload || (commonValid
        && (validRelationshipDeparturePayload || validDeathRelationshipPayload || validAutoRecruitmentPersonalPayload
          || validRelationshipCallbackPersonalPayload
          || validEvent54Payload || (validEvent55Payload && event55EquipmentReferenceValid) || validEvent56Payload || validEvent57Payload || validEvent58Payload || validEvent65Payload || validEvent66Payload || validEvent69Payload || validEvent70Payload || validEvent93Payload
          || validPartnerBreakthroughPayload || validEvent142Payload || validEvent147Payload || validEvent148Payload || validReplacementSpousePayload || validEvent67Payload
          || validLegacyHistoryPayload || validEvent2Payload || validEvent59Payload || validLvupHistoryPayload
          || validTag12SurvivalPayload || validDeathFlyHistoryPayload
          || validBirthPayload || validAddayPartnerChildBirthPayload
          || validAddayPartnerParentHistoryPayload || validEvent121Payload
          || validEvent110Payload || validEvent111Payload || validEvent112Payload || validEvent115Payload || validFamilySevenAddayPayload
          || validEvent117138Payload || validEvent118Payload || validEvent119Payload
          || validAddayPar0GiftPayload
          || validAddayPayload));
      const key = `${personIndex}:${eventIndex}`;
      if (!validNativePayload || !personalHistoryRecords || !historyEncodingKnown || !historyFormatKnown) {
        skippedPersonalHistoryRows.add(key);
        continue;
      }
      appendedPersonalHistoryRows.push({
        row: { re: [person.id, ...(validEvent139Payload ? [event.nativeYear, 139] : projectedNativePayload)] },
        key,
        sequence: event.nativeHistorySequence,
      });
    }
  }
  const historySequenceCounts = new Map();
  for (const { sequence } of appendedPersonalHistoryRows) {
    historySequenceCounts.set(sequence, (historySequenceCounts.get(sequence) ?? 0) + 1);
  }
  const orderedPersonalHistoryRows = appendedPersonalHistoryRows
    .filter(({ key, sequence }) => {
      if (historySequenceCounts.get(sequence) === 1) return true;
      skippedPersonalHistoryRows.add(key);
      return false;
    })
    .sort((left, right) => left.sequence - right.sequence);
  for (const { key } of orderedPersonalHistoryRows) projectedPersonalHistoryRows.add(key);
  const projectedPersonalHistoryTable = orderedPersonalHistoryRows.length > 0
    ? {
      ...personalHistoryTable,
      records: [...personalHistoryRecords, ...orderedPersonalHistoryRows.map(({ row }) => row)],
      recordEncodings: [
        ...personalHistoryRecordEncodings,
        ...orderedPersonalHistoryRows.map(() => 'json-string'),
      ],
    }
    : null;

  return {
    archive: {
      ...archive,
      ...(liveRecords ? {
        [liveTableName]: {
          ...liveTable,
          records: projectedLiveRoster,
          ...(projectedLiveRecordEncodings ? { recordEncodings: projectedLiveRecordEncodings } : {}),
        },
      } : {}),
      ...(projectedDeadTable ? { deadpersons_n_value: projectedDeadTable } : {}),
      ...(projectedPersonalHistoryTable ? { persons_log: projectedPersonalHistoryTable } : {}),
      ...(projectedFaces ? { persons_face: projectedFaces } : {}),
      ...Object.fromEntries(projectedEquipmentTables),
    },
    projectedIds,
    skippedIds,
    projectedLivePersonIds,
    projectedPartialLivePersonIds,
    skippedLivePersonIds,
    projectedLiveEquipmentSlotIds,
    skippedLiveEquipmentSlotIds,
    projectedEquipmentSlotIds,
    skippedEquipmentSlotIds,
    projectedEquipmentOwnerKeys,
    skippedEquipmentOwnerKeys,
    projectedEquipmentRepairKeys,
    projectedNewEquipmentKeys,
    skippedNewEquipmentKeys,
    projectedEquipmentFaceKeys,
    skippedEquipmentFaceKeys,
    projectedDeathRelationPersonIds,
    skippedDeathRelationPersonIds,
    projectedPersonalHistoryRows,
    skippedPersonalHistoryRows,
    projectedPersonFaceIds,
    skippedPersonFaceIds,
  };
}

function historyPersonCandidate(record, index) {
  const payload = nativeArchiveHistoryPayload(record);
  const personId = payload[0];
  if (!Number.isSafeInteger(personId)) return null;
  const existing = index.get(personId);
  if (existing) return existing;
  const unmatched = {
    personId,
    status: 'unmatched',
    candidates: [],
    confidence: 'inferred',
  };
  index.set(personId, unmatched);
  return unmatched;
}

function textForSearch(record, view, personCandidate = null, renderedHistoryText = '') {
  if (!record || typeof record !== 'object') return '';
  if (view === 'history') {
    const payload = Array.isArray(record.re) ? record.re.join(' ') : '';
    const names = personCandidate?.candidates.map(({ name }) => name).join(' ') ?? '';
    return `${payload} ${names} ${renderedHistoryText}`;
  }
  return [
    record.id,
    `${typeof record.namel === 'string' ? record.namel : ''}${typeof record.namef === 'string' ? record.namef : ''}`,
    record.namel,
    record.namef,
    record._level_l,
    record._level_s,
    record._age,
    record.eventnum,
    record._sex,
    record._job,
  ].filter((value) => value !== undefined && value !== null).join(' ');
}

/** Return a bounded, searchable page over one table in the read-only native archive. */
export function getNativeArchiveView(archive, {
  view = 'deadPeople',
  query = '',
  page = 0,
  pageSize = NATIVE_ARCHIVE_PAGE_SIZE,
  historyTextForRecord = null,
} = {}) {
  const descriptor = NATIVE_ARCHIVE_VIEWS[view] ?? NATIVE_ARCHIVE_VIEWS.deadPeople;
  const source = archive?.[descriptor.table]?.records;
  const records = Array.isArray(source) ? source : [];
  const normalizedQuery = String(query ?? '').trim().toLocaleLowerCase();
  const safePageSize = Number.isInteger(pageSize) && pageSize > 0 ? pageSize : NATIVE_ARCHIVE_PAGE_SIZE;
  const historyPersonLookup = view === 'history' ? nativeHistoryPersonIndex(archive) : null;
  let filteredTotal = 0;
  let matchingRows = null;
  if (normalizedQuery) {
    matchingRows = [];
    records.forEach((record, sourceIndex) => {
      const personCandidate = historyPersonLookup
        ? historyPersonCandidate(record, historyPersonLookup)
        : null;
      const renderedHistoryText = view === 'history' && typeof historyTextForRecord === 'function'
        ? historyTextForRecord(record) ?? ''
        : '';
      if (textForSearch(record, view, personCandidate, renderedHistoryText).toLocaleLowerCase().includes(normalizedQuery)) {
        matchingRows.push({ record, sourceIndex, personCandidate });
      }
    });
    filteredTotal = matchingRows.length;
  } else {
    filteredTotal = records.length;
  }
  const pageCount = Math.max(1, Math.ceil(filteredTotal / safePageSize));
  const safePage = Number.isInteger(page) ? Math.max(0, Math.min(page, pageCount - 1)) : 0;
  const start = safePage * safePageSize;
  const pageRecords = matchingRows
    ? matchingRows.slice(start, start + safePageSize)
    : Array.from({ length: Math.min(safePageSize, Math.max(0, records.length - start)) }, (_, offset) => ({
      record: records[start + offset],
      sourceIndex: start + offset,
    })).map((row) => historyPersonLookup
      ? { ...row, personCandidate: historyPersonCandidate(row.record, historyPersonLookup) }
      : row);
  return {
    view,
    descriptor,
    tableName: descriptor.table,
    records: pageRecords,
    total: records.length,
    filteredTotal,
    page: safePage,
    pageCount,
    pageSize: safePageSize,
    query: String(query ?? ''),
  };
}

export function nativeArchivePersonName(record) {
  const name = `${typeof record?.namel === 'string' ? record.namel : ''}${typeof record?.namef === 'string' ? record.namef : ''}`;
  return name || `原生人物 #${Number.isInteger(record?.id) ? record.id : '未知'}`;
}

export function nativeArchiveHistoryPayload(record) {
  return Array.isArray(record?.re) ? record.re : [];
}

/** Decode the confirmed persons_log row schema without interpreting its tail. */
export function nativeArchiveHistoryHeader(record) {
  const payload = nativeArchiveHistoryPayload(record);
  if (payload.length < 3 || !payload.slice(0, 3).every(Number.isSafeInteger)) return null;
  const [personId, nativeYear, eventCode] = payload;
  const personalHistoryPayload = payload.slice(1);
  return {
    personId,
    nativeYear,
    eventCode,
    payloadIndex: 2,
    personalHistoryPayload,
    tailPayload: payload.slice(3),
    personalHistoryEventIndex: 1,
    personalHistoryLayoutConfidence: 'confirmed',
    personsLogBindingConfidence: 'confirmed',
    personalFormatterResourceBindings: personalFormatterResourceBindings(eventCode),
    localizedTextResourceCandidates: NATIVE_HISTORY_RESOURCE_CANDIDATES[String(eventCode)] ?? [],
  };
}

const PERSONAL_HISTORY_TAIL_LENGTHS = Object.freeze({
  54: 2,
  56: 3,
  57: 5,
  51: 2,
  52: 2,
  53: 2,
  55: 5,
  71: 2,
  87: Object.freeze([0, 2]),
  88: 2,
  70: 2,
  2: 0,
  7: 2,
  12: 1,
  14: 4,
  15: 1,
  17: 2,
  18: 1,
  19: 1,
  20: 0,
  21: 2,
  22: 2,
  29: 2,
  30: 2,
  31: 2,
  23: 0,
  59: 5,
  58: 3,
  65: 2,
  66: 2,
  67: 0,
  35: 1,
  36: 1,
  37: 2,
  47: 2,
  48: 2,
  49: 2,
  68: 2,
  69: 0,
  78: 2,
  79: 2,
  80: 2,
  91: 3,
  92: 3,
  103: 2,
  104: 2,
  107: 0,
  108: 1,
  109: 1,
  110: 1,
  111: 2,
  112: 2,
  113: 2,
  114: 2,
  115: 2,
  117: 2,
  118: 3,
  119: 2,
  138: 2,
  93: 0,
  97: 0,
  102: 0,
  105: 0,
  106: 0,
  121: 2,
  122: 2,
  123: 2,
  125: 2,
  139: 0,
  142: 4,
  179: 4,
  83: 2,
  143: 2,
  144: 2,
  147: 2,
  148: 2,
});

/**
 * Adapt only hash-pinned persons_log rows whose personal formatter input and
 * tail-field order are confirmed. The original archive row is never changed.
 */
export function nativeArchivePersonalHistoryRecord(record) {
  const header = nativeArchiveHistoryHeader(record);
  if (!header || !Object.hasOwn(PERSONAL_HISTORY_TAIL_LENGTHS, header.eventCode)) return null;
  const { eventCode, nativeYear, tailPayload, personId } = header;
  const expectedTailLengths = PERSONAL_HISTORY_TAIL_LENGTHS[eventCode];
  const allowedTailLengths = Array.isArray(expectedTailLengths)
    ? expectedTailLengths : [expectedTailLengths];
  if (!allowedTailLengths.includes(tailPayload.length)
    || !tailPayload.every((value) => Number.isSafeInteger(value)
      && value >= -0x80000000 && value <= 0x7fffffff)) return null;

  const historyRecord = {
    eventId: eventCode,
    nativeTimeValue: null,
    nativeTimeKnown: false,
    season: `第${nativeYear}年`,
  };

  if (eventCode === 12) {
    const [bookId] = tailPayload;
    if (bookId < 0) return null;
    const payload = [eventCode, bookId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      bookId,
      payload,
      payloadOffset: 1,
      // person.addhistory stores this event with a zero input year; the
      // formatter reads the separately captured year cache.
      nativeInputPayload: [0, ...payload],
    };
  }
  if (eventCode === 14) {
    const [equipmentCategoryId, equipmentId, masterPersonId, candidateAge] = tailPayload;
    if (equipmentCategoryId < 0 || equipmentCategoryId > 4 || equipmentId < 0
      || masterPersonId < 0 || candidateAge < 0) return null;
    const payload = [eventCode, equipmentCategoryId, equipmentId, masterPersonId, candidateAge];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      equipmentCategoryId,
      equipmentId,
      masterPersonId,
      candidateAge,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 15) {
    const [candidatePersonId] = tailPayload;
    if (candidatePersonId < 0) return null;
    const payload = [eventCode, candidatePersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      candidatePersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 118) {
    const [firstPersonId, sourcePersonId, secondPersonId] = tailPayload;
    if (firstPersonId < 0 || sourcePersonId < 0 || secondPersonId < 0
      || ![firstPersonId, secondPersonId].includes(personId)) return null;
    const relatedPersonId = personId === firstPersonId ? secondPersonId : firstPersonId;
    const payload = [eventCode, firstPersonId, sourcePersonId, secondPersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      relatedPersonId,
      firstPersonId,
      sourcePersonId,
      secondPersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 119) {
    const [candidatePersonId, sourcePersonId] = tailPayload;
    if (candidatePersonId < 0 || sourcePersonId < 0 || candidatePersonId === sourcePersonId
      || ![candidatePersonId, sourcePersonId].includes(personId)) return null;
    const payload = [eventCode, candidatePersonId, sourcePersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      candidatePersonId,
      sourcePersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 19) {
    const [heirPersonId] = tailPayload;
    if (heirPersonId < 0) return null;
    const payload = [eventCode, heirPersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      heirPersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 20) {
    const payload = [eventCode];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 2) {
    const payload = [eventCode];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 93) {
    const payload = [eventCode];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 97) {
    if (!nativeInt32(nativeYear) || !nativeInt32(personId) || personId < 0) return null;
    const payload = [eventCode];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 23) {
    const payload = [eventCode];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 121) {
    const [sourcePersonId, apprenticePersonId] = tailPayload;
    if (sourcePersonId !== personId || sourcePersonId < 0 || apprenticePersonId < 0) return null;
    const payload = [eventCode, sourcePersonId, apprenticePersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      sourcePersonId,
      apprenticePersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 122 || eventCode === 123) {
    const [sourcePersonId, familySevenFriendId] = tailPayload;
    if (sourcePersonId !== personId || sourcePersonId < 0 || familySevenFriendId < 0) return null;
    const payload = [eventCode, sourcePersonId, familySevenFriendId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      sourcePersonId,
      familySevenFriendId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 103 || eventCode === 104) {
    const [sourcePersonId, partnerPersonId] = tailPayload;
    if (sourcePersonId < 0 || partnerPersonId < 0 || sourcePersonId === partnerPersonId
      || ![sourcePersonId, partnerPersonId].includes(personId)) return null;
    const payload = [eventCode, sourcePersonId, partnerPersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      sourcePersonId,
      partnerPersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 107) {
    const payload = [eventCode];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 108 || eventCode === 109) {
    const [sourcePersonId] = tailPayload;
    if (sourcePersonId < 0 || sourcePersonId !== personId) return null;
    const payload = [eventCode, sourcePersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      sourcePersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 69) {
    if (!nativeInt32(nativeYear)) return null;
    const payload = [eventCode];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 66) {
    const [familyCode, sourcePersonId] = tailPayload;
    if (!nativeInt32(nativeYear) || !nativeInt32(personId) || personId < 0
      || familyCode !== -1 || sourcePersonId < 0 || sourcePersonId === personId) return null;
    const payload = [eventCode, familyCode, sourcePersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      historyPersonId: personId,
      sourcePersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 87 && tailPayload.length === 0) {
    if (!nativeInt32(nativeYear) || !nativeInt32(personId) || personId < 0) return null;
    const payload = [eventCode];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      childPersonId: personId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 88) {
    const [partnerPersonId, childPersonId] = tailPayload;
    if (!nativeInt32(nativeYear) || !nativeInt32(personId) || personId < 0
      || partnerPersonId < 0 || childPersonId < 0
      || personId === partnerPersonId || personId === childPersonId || partnerPersonId === childPersonId) return null;
    const payload = [eventCode, partnerPersonId, childPersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      relatedPersonId: partnerPersonId,
      historyPersonId: personId,
      childPersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 110) {
    const [ownerPersonId] = tailPayload;
    if (ownerPersonId !== personId || ownerPersonId < 0) return null;
    const payload = [eventCode, ownerPersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      relatedPersonId: ownerPersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 111) {
    const [petId, ownerPersonId] = tailPayload;
    if (petId < -1 || ownerPersonId !== personId || ownerPersonId < 0) return null;
    const payload = [eventCode, petId, ownerPersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      relatedPersonId: ownerPersonId,
      petId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 112) {
    const [ownerPersonId, petId] = tailPayload;
    if (ownerPersonId !== personId || petId < 0) return null;
    const payload = [eventCode, ownerPersonId, petId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      relatedPersonId: ownerPersonId,
      ownerPersonId,
      petId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 113 || eventCode === 114) {
    const [sourcePersonId, candidatePersonId] = tailPayload;
    if (sourcePersonId < 0 || candidatePersonId < 0 || sourcePersonId === candidatePersonId) return null;
    const payload = [eventCode, sourcePersonId, candidatePersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      sourcePersonId,
      candidatePersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 115) {
    const [petId, partnerPersonId] = tailPayload;
    if (petId < -1 || partnerPersonId !== personId || partnerPersonId < 0) return null;
    const payload = [eventCode, petId, partnerPersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      relatedPersonId: partnerPersonId,
      petId,
      partnerPersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 117 || eventCode === 138) {
    const [petId, ownerPersonId] = tailPayload;
    if (petId < -1 || ownerPersonId !== personId || ownerPersonId < 0) return null;
    const payload = [eventCode, petId, ownerPersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      relatedPersonId: ownerPersonId,
      petId,
      ownerPersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 21 || eventCode === 22) {
    const [nativeLevel, nativeStage] = tailPayload;
    const payload = [eventCode, ...tailPayload];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      nativeLevel,
      nativeStage,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 29 || eventCode === 30 || eventCode === 31) {
    const [nativeJobType, breakthroughChanceIncrease] = tailPayload;
    if (nativeJobType < 0 || breakthroughChanceIncrease < 0) return null;
    const payload = [eventCode, nativeJobType, breakthroughChanceIncrease];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      nativeJobType,
      breakthroughChanceIncrease,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 59) {
    const [familyCode, sourcePersonId, targetPersonId, compensationAmount, compensationDisplayFlag] = tailPayload;
    if (familyCode < 0 || sourcePersonId < 0 || targetPersonId < 0 || compensationAmount < 0
      || (compensationDisplayFlag !== 0 && compensationDisplayFlag !== 1)) return null;
    const payload = [eventCode, ...tailPayload];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 51) {
    const [age, callerPersonId] = tailPayload;
    if (age < 0 || callerPersonId < 0 || callerPersonId === personId) return null;
    const payload = [eventCode, age, callerPersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      age,
      callerPersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 52) {
    const [callerPersonId, newPersonId] = tailPayload;
    if (callerPersonId < 0 || newPersonId < 0
      || callerPersonId !== personId || newPersonId === callerPersonId) return null;
    const payload = [eventCode, callerPersonId, newPersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      callerPersonId,
      newPersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 53) {
    const [callerPersonId, createdPersonId] = tailPayload;
    if (callerPersonId < 0 || createdPersonId < 0
      || callerPersonId !== personId || createdPersonId === callerPersonId) return null;
    const payload = [eventCode, callerPersonId, createdPersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      callerPersonId,
      createdPersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 54) {
    const [familyCode, personIdReference] = tailPayload;
    if (familyCode < 4 || familyCode > 6 || personIdReference < 0) return null;
    const payload = [eventCode, familyCode, personIdReference];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      familyCode,
      personId: personIdReference,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 56) {
    const [victimPersonId, attackerFamilyCode, attackerPersonId] = tailPayload;
    if (victimPersonId < 0 || attackerFamilyCode < 0 || attackerFamilyCode > 7 || attackerPersonId < 0) return null;
    const payload = [eventCode, victimPersonId, attackerFamilyCode, attackerPersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      victimPersonId,
      attackerFamilyCode,
      attackerPersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 57) {
    const [namePersonId, familyCode, infoPersonId, equipmentCategoryId, equipmentId] = tailPayload;
    if (namePersonId < 0 || (familyCode !== -1 && (familyCode < 0 || familyCode > 7))
      || infoPersonId < 0 || equipmentCategoryId < 0 || equipmentCategoryId > 4
      || equipmentId < 0) return null;
    const payload = [eventCode, ...tailPayload];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      namePersonId,
      familyCode,
      infoPersonId,
      equipmentCategoryId,
      equipmentId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 55) {
    const [familyCode, infoPersonId, namePersonId, equipmentCategoryId, equipmentId] = tailPayload;
    if (familyCode < -1 || familyCode > 7 || infoPersonId < 0 || namePersonId < 0
      || equipmentCategoryId < 0 || equipmentCategoryId > 4 || equipmentId < 0) return null;
    const payload = [eventCode, ...tailPayload];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      familyCode,
      infoPersonId,
      namePersonId,
      equipmentCategoryId,
      equipmentId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 58) {
    const [selectedPersonId, expiringPersonFamilyCode, expiringPersonId] = tailPayload;
    if (selectedPersonId < 0 || selectedPersonId !== personId
      || expiringPersonFamilyCode < 0 || expiringPersonFamilyCode > 7
      || expiringPersonId < 0) return null;
    const payload = [eventCode, ...tailPayload];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      selectedPersonId,
      expiringPersonFamilyCode,
      expiringPersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 65) {
    const [familyCode, rescuedById] = tailPayload;
    if ((familyCode !== -1 && !Object.hasOwn(NATIVE_FAMILY_NAMES, familyCode))
      || rescuedById < 0 || rescuedById === personId) return null;
    const payload = [eventCode, familyCode, rescuedById];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      historyPersonId: personId,
      familyCode,
      rescuedById,
      sourcePersonId: rescuedById,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 71) {
    const [sourcePersonId, childPersonId] = tailPayload;
    if (sourcePersonId < 0 || childPersonId < 0) return null;
    const payload = [eventCode, sourcePersonId, childPersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      sourcePersonId,
      childPersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 87) {
    const [birthContextCode, sourcePersonId] = tailPayload;
    if (birthContextCode !== 2 || sourcePersonId < 0) return null;
    const payload = [eventCode, birthContextCode, sourcePersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      sourcePersonId,
      childPersonId: personId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 91 || eventCode === 92) {
    const [sourcePersonId, tagId, partnerPersonId] = tailPayload;
    if (sourcePersonId < 0 || partnerPersonId < 0 || sourcePersonId === partnerPersonId
      || (tagId !== 17 && tagId !== 18)) return null;
    const payload = [eventCode, sourcePersonId, tagId, partnerPersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      sourcePersonId,
      tagId,
      partnerPersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 139) {
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      payload: [139],
      payloadOffset: 1,
      nativeInputPayload: [0, 139],
    };
  }
  if (eventCode === 142) {
    const [sourcePersonId, recipientPersonId, equipmentCategoryId, equipmentId] = tailPayload;
    if (sourcePersonId < 0 || recipientPersonId < 0 || sourcePersonId === recipientPersonId
      || equipmentCategoryId < 0 || equipmentCategoryId > 4 || equipmentId < 0) return null;
    const payload = [eventCode, sourcePersonId, recipientPersonId, equipmentCategoryId, equipmentId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      sourcePersonId,
      recipientPersonId,
      equipmentCategoryId,
      equipmentId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 179) {
    const [sourcePersonId, recipientPersonId, equipmentType, equipmentId] = tailPayload;
    if (sourcePersonId < 0 || recipientPersonId < 0 || sourcePersonId === recipientPersonId
      || equipmentType < 0 || equipmentType > 4 || equipmentId < 0
      || (personId !== sourcePersonId && personId !== recipientPersonId)) return null;
    const payload = [eventCode, sourcePersonId, recipientPersonId, equipmentType, equipmentId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      historyPersonId: personId,
      sourcePersonId,
      recipientPersonId,
      equipmentType,
      equipmentCategoryId: equipmentType,
      equipmentId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 83) {
    const [sourcePersonId, nameTokenPersonId] = tailPayload;
    if (sourcePersonId < 0) return null;
    const payload = [eventCode, sourcePersonId, nameTokenPersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      historyPersonId: personId,
      sourcePersonId,
      nameTokenPersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
      nativeNameReferenceValueKnown: true,
    };
  }
  if (eventCode === 70) {
    const [candidatePersonId, sourcePersonId] = tailPayload;
    if (candidatePersonId < 0 || sourcePersonId < 0 || candidatePersonId === sourcePersonId
      || personId !== sourcePersonId) return null;
    const payload = [eventCode, candidatePersonId, sourcePersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      historyPersonId: personId,
      candidatePersonId,
      sourcePersonId,
      relatedPersonId: candidatePersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 143 || eventCode === 144) {
    const [candidatePersonId, sourcePersonId] = tailPayload;
    if (candidatePersonId < 0 || sourcePersonId < 0 || candidatePersonId === sourcePersonId
      || (personId !== candidatePersonId && personId !== sourcePersonId)) return null;
    const payload = [eventCode, candidatePersonId, sourcePersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      historyPersonId: personId,
      candidatePersonId,
      sourcePersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 147) {
    const [pillUserId, partnerId] = tailPayload;
    if (pillUserId < 0 || partnerId < 0 || pillUserId === partnerId
      || (personId !== pillUserId && personId !== partnerId)) return null;
    const relatedPersonId = personId === pillUserId ? partnerId : pillUserId;
    const payload = [eventCode, pillUserId, partnerId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      historyPersonId: personId,
      relatedPersonId,
      pillUserId,
      partnerId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 67) {
    if (!nativeInt32(nativeYear) || !nativeInt32(personId) || personId < 0) return null;
    const payload = [eventCode];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      historyPersonId: personId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 148) {
    const [sourcePersonId, candidatePersonId] = tailPayload;
    if (sourcePersonId < 0 || candidatePersonId < 0 || candidatePersonId === sourcePersonId
      || (personId !== sourcePersonId && personId !== candidatePersonId)) return null;
    const payload = [eventCode, sourcePersonId, candidatePersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      historyPersonId: personId,
      sourcePersonId,
      candidatePersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 148) {
    const [sourcePersonId, candidatePersonId] = tailPayload;
    if (sourcePersonId < 0 || candidatePersonId < 0 || sourcePersonId === candidatePersonId
      || (personId !== sourcePersonId && personId !== candidatePersonId)) return null;
    const payload = [eventCode, sourcePersonId, candidatePersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      historyPersonId: personId,
      sourcePersonId,
      candidatePersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 102) {
    const payload = [eventCode];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if ([7, 17, 18].includes(eventCode)) {
    if (tailPayload.some((value) => value < 0)) return null;
    if (eventCode === 7) {
      return {
        ...historyRecord,
        nativeYearKnown: true,
        nativeYear,
        sourcePersonId: tailPayload[0],
        legacyId: tailPayload[1],
      };
    }
    if (eventCode === 17) {
      return {
        ...historyRecord,
        nativeYearKnown: true,
        nativeYear,
        heirPersonId: tailPayload[0],
        legacyId: tailPayload[1],
      };
    }
    return { ...historyRecord, nativeYearKnown: true, nativeYear, legacyId: tailPayload[0] };
  }
  if ([47, 48, 49, 68, 125].includes(eventCode)) {
    const [relationCode, sourcePersonId] = tailPayload;
    if (![-1, 0, 1, 2, 3, 4, 5].includes(relationCode) || sourcePersonId < 0) return null;
    return { ...historyRecord, relationCode, sourcePersonId };
  }
  if (eventCode === 35 || eventCode === 36) {
    const [relatedPersonId] = tailPayload;
    if (relatedPersonId < 0 || relatedPersonId === personId) return null;
    const payload = [eventCode, relatedPersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      ...(eventCode === 35 ? { partnerPersonId: relatedPersonId } : { relatedPersonId }),
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if (eventCode === 37) {
    const [age, partnerPersonId] = tailPayload;
    if (age < 0 || partnerPersonId < 0 || partnerPersonId === personId) return null;
    const payload = [eventCode, age, partnerPersonId];
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      age,
      partnerPersonId,
      payload,
      payloadOffset: 1,
      nativeInputPayload: [nativeYear, ...payload],
    };
  }
  if ([78, 79, 80].includes(eventCode)) {
    if (eventCode === 80) {
      const [age, partnerPersonId] = tailPayload;
      if (age < 0 || partnerPersonId < 0 || partnerPersonId === personId) return null;
    } else {
      const [familyCode, partnerPersonId] = tailPayload;
      if ((familyCode !== -1 && !Object.hasOwn(NATIVE_FAMILY_NAMES, familyCode))
        || partnerPersonId < 0 || partnerPersonId === personId) return null;
    }
    return {
      ...historyRecord,
      nativeYearKnown: true,
      nativeYear,
      payload: [eventCode, ...tailPayload],
    };
  }
  return { ...historyRecord };
}

export function nativeArchiveValueText(value) {
  if (Array.isArray(value)) return `[${value.map(nativeArchiveValueText).join(', ')}]`;
  if (value && typeof value === 'object') return JSON.stringify(value);
  if (typeof value === 'boolean') return value ? 'true' : 'false';
  return String(value ?? '');
}
