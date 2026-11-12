// These page titles and help fragments are bound to root.showcrect1title in
// build 1.368. Dynamic numbers are mapped to the resolved dns static fields.
export const NATIVE_WORK_PAGE_GUIDES = Object.freeze([
  {
    index: 0,
    titleKey: 'w0',
    title: '主峰',
    fragments: [
      { key: 'helpw00', text: '每個分配去採藥的外門弟子每旬可獲得', dynamicValueAfter: true, dynamicValueText: '0.02', dynamicField: 'work3_grass' },
      { key: 'helpw01', text: '。\n每個分配去挖礦的外門弟子每旬可獲得', dynamicValueAfter: true, dynamicValueText: '0.02', dynamicField: 'work4_rock' },
      { key: 'helpw02', text: '。\n每升級一級屋舍，外門弟子上限、採藥人上限、掘礦人上限增加', dynamicValueAfter: true, dynamicValueText: '30', dynamicField: 'houselvup' },
      { key: 'helpw03', text: '。\n+-按鈕可以長按來快速配置人員。\n護山大陣可以防禦隨機襲來的魔修，太過薄弱的護山大陣會讓魔修突破進來直接攻擊宗門的討伐隊，引起不必要的傷亡。\n撰寫功法需要消耗10年，撰寫完成的功法將會給與宗門內所有符合條件的弟子加成。中途更換撰寫工法的人選，之前的撰寫人的進度依然會保留。', dynamicValueAfter: false },
    ],
  },
  {
    index: 1,
    titleKey: 'w1',
    title: '百寶閣',
    fragments: [
      { key: 'helpw1', text: '在百寶閣可以進行靈草靈材和靈石的交換。\n買賣按鈕可以長按來快速大量買進賣出。', dynamicValueAfter: false },
    ],
  },
  {
    index: 2,
    titleKey: 'w2',
    title: '伏魔峰',
    fragments: [
      { key: 'helpw20', text: '伏魔峰是派遣弟子下山降妖除魔和探索秘境的設施。\n歸屬於伏魔閣的外門弟子將接受各地的請求來清繳魔修，每名外門弟子每旬能為宗門帶來', dynamicValueAfter: true, dynamicValueText: '0.02', dynamicField: 'work2_money' },
      { key: 'helpw21', text: '靈石和', dynamicValueAfter: true, dynamicValueText: '0.02', dynamicField: 'work2_people' },
      { key: 'helpw22', text: '宗門庇護人數。\n+-按鈕可以長按來快速配置人員。\n組建秘境探索隊伍可派遣內門弟子探索秘境，為宗門帶回資源。\n只有在隊長存在的情況下，探索才會進行，不然就會停滯。\n隊伍總武力值包括隊長的武力值和副手們的武力值，總武力值小於秘境要求的最低武力值時，探索將會停滯。\n探索效率包括峰主的效率加成，隊長的效率加成和副手們的效率加成，效率越高，探索完一個秘境帶回資源的速度越快。\n探索完一個秘境前就更換隊伍的探索目標的話，之前秘境的探索進度也會保留，請隨意的進行目標的切換。', dynamicValueAfter: false },
    ],
  },
  {
    index: 3,
    titleKey: 'w3',
    title: '神藥峰',
    fragments: [
      { key: 'helpw3', text: '神藥峰是種植靈草的地方。\n開闢藥田將能夠讓內門弟子種植等級更高的靈草。藥田種植的靈草將會每旬增加到宗門倉庫。\n只有藥田總管存在的情況下，種植才會進行，不然就會停滯。\n種植效率包括峰主的效率加成，總管的效率加成和副手們的效率加成，種植效率越高，每旬收穫的靈草數量越多。', dynamicValueAfter: false },
    ],
  },
  {
    index: 4,
    titleKey: 'w4',
    title: '靈礦峰',
    fragments: [
      { key: 'helpw4', text: '靈礦峰是挖掘靈材的地方。\n開闢礦道將能夠讓內門弟子挖掘等級更高的靈材。在礦道內挖掘的靈材將會每旬增加到宗門倉庫。\n只有礦道總管存在的情況下，挖掘才會進行，不然就會停滯。\n挖掘效率包括峰主的效率加成，總管的效率加成和副手們的效率加成，挖掘效率越高，每旬收穫的靈材數量越多。', dynamicValueAfter: false },
    ],
  },
  {
    index: 5,
    titleKey: 'w5',
    title: '丹鼎峰',
    fragments: [
      { key: 'helpw50', text: '丹鼎峰是門內煉丹的地方。\n歸屬於丹鼎峰的外門弟子每旬將消耗', dynamicValueAfter: true, dynamicValueText: '0.04', dynamicField: 'work5_grass' },
      { key: 'helpw51', text: '為宗門生產', dynamicValueAfter: true, dynamicValueText: '0.01', dynamicField: 'work5_drug' },
      { key: 'helpw52', text: '\n+-按鈕可以長按來快速配置人員。\n開設丹閣將能夠讓內門弟子煉製等級更高的丹藥。\n煉製丹藥時，每旬會扣除固定的素材，素材不足的情況下，煉製將會停滯。\n只有丹閣閣主存在的情況下，煉製才會進行，不然就會停滯。\n煉製效率包括峰主的效率加成，樓主的效率加成和副手們的效率加成，煉製效率越高，煉成丹藥的速度越快，相對每一枚丹藥消耗的靈草越少。\n切換煉丹目標，之前未完成的丹藥進度也會保留，請自由的進行切換。', dynamicValueAfter: false },
    ],
  },
  {
    index: 6,
    titleKey: 'w6',
    title: '百器峰',
    fragments: [
      { key: 'helpw60', text: '百器峰是門內煉器的地方。\n歸屬於百器峰的外門弟子每旬將消耗', dynamicValueAfter: true, dynamicValueText: '0.04', dynamicField: 'work6_rock' },
      { key: 'helpw61', text: '生產低端的法寶換取', dynamicValueAfter: true, dynamicValueText: '0.16', dynamicField: 'work6_money' },
      { key: 'helpw62', text: '靈石\n+-按鈕可以長按來快速配置人員。\n開設器閣將能夠讓內門弟子煉製等級更高，可用於內門弟子裝備的法寶。器閣煉製的法寶將直接歸於宗門倉庫。\n可以對煉製的法寶等級進行設定，但最終出爐的法寶種類是隨機的。\n煉製法寶時，每旬會扣除固定的素材，素材不足的情況下，煉製將會停滯。\n只有器閣閣主存在的情況下，煉製才會進行，不然就會停滯。\n煉製效率包括峰主的效率加成，閣主的效率加成和副手們的效率加成，煉製效率越高，煉成法寶的速度越快，相對每一閣法寶消耗的靈材越少。\n切換煉器目標，之前未完成的法寶進度也會保留，請自由的進行切換。', dynamicValueAfter: false },
    ],
  },
  {
    index: 7,
    titleKey: 'w7',
    title: '功德台',
    fragments: [
      { key: 'helpw7', text: '在功德台可以選擇進入新的輪迴。進入新的輪迴時，天道將根據宗門當前庇護民眾的數量結算增加的功德點數，用以帶到下一個輪迴中去。\n在功德台可以消耗持有的功德點數升級各種設施來對整個宗門進行加成。\n在功德台升級的設施等級在新的輪迴也會保留。', dynamicValueAfter: false },
    ],
  },
]);
