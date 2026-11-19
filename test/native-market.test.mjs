import test from 'node:test';
import assert from 'node:assert/strict';
import { NATIVE_GONGDE_FACILITIES, NATIVE_MARKET_CATALOG, NATIVE_MARKET_SALE_BONUS_KEY, NATIVE_SHOP_CATEGORY_BOUNDS, NATIVE_SHOP_TITLE_RESOURCES, NATIVE_SHOPMA_REWARD_BUNDLES, NATIVE_STATIC_FIELD_CANDIDATES } from '../src/data.mjs';
import { calculateNativeGongdeCost, createGame, getNativeGongdeFacilityStatus, getNativeMarketPreview, getNativeMarketSaleBonusUpgradeStatus, tradeNativeMarketResource, upgradeNativeGongdeFacility, upgradeNativeMarketSaleBonus } from '../src/game.mjs';

test('native market catalog covers all eight grass and eight rock ledger keys', () => {
  assert.equal(NATIVE_MARKET_CATALOG.length, 16);
  assert.deepEqual(NATIVE_MARKET_CATALOG.slice(0, 8).map((item) => item.ledgerKey),
    Array.from({ length: 8 }, (_, index) => `grass${index}`));
  assert.deepEqual(NATIVE_MARKET_CATALOG.slice(8).map((item) => item.ledgerKey),
    Array.from({ length: 8 }, (_, index) => `rock${index}`));
  assert.deepEqual(NATIVE_MARKET_CATALOG.map((item) => item.baseUnitPrice), [
    4, 40, 400, 4000, 40000, 400000, 4000000, 40000000,
    4, 40, 400, 4000, 40000, 400000, 4000000, 40000000,
  ]);
});

test('gongde upgrade cost follows the native float32 loop and ARM64 signed conversion', () => {
  assert.deepEqual([0, 1, 2, 3, 4, 5].map(calculateNativeGongdeCost), [1, 2, 3, 5, 7, 11]);
  assert.equal(calculateNativeGongdeCost(-1), 1);
  assert.equal(calculateNativeGongdeCost(-0x80000000), 1);
  assert.equal(calculateNativeGongdeCost(54), 0x7fffffff,
    'positive float32 values above Int32 saturate under FCVTZS');
  assert.equal(calculateNativeGongdeCost(0x80000000), null,
    'the helper accepts only values representable by the native Int32 parameter');
});

test('鑒寶堂 upgrade debits sf.gongde, increments sf.gd11 and refreshes the native market quote', () => {
  const game = createGame('鑒寶堂升級測試');
  game.nativeFloats = { money: 0, rock1: 1 };
  game.nativeSaveMaps = {
    sf: { gongde: 5, gd11: 2 },
    ints: { gongde: 99 },
    floats: { ...game.nativeFloats },
  };
  game.rootEffect = Array(11).fill(0);
  game.nativeRootEffectKnown = true;

  const status = getNativeMarketSaleBonusUpgradeStatus(game);
  assert.equal(status.known, true);
  assert.equal(status.cost, 3);
  assert.equal(status.currentSaleBonusPercent, 12);
  assert.equal(status.nextSaleBonusPercent, 18);
  assert.equal(status.canUpgrade, true);
  assert.equal(getNativeMarketPreview(game, 'rock', 1).sellUnitPrice, 44);

  const upgraded = upgradeNativeMarketSaleBonus(game);
  assert.equal(upgraded.ok, true);
  assert.equal(upgraded.level, 3);
  assert.equal(upgraded.cost, 3);
  assert.equal(upgraded.balance, 2);
  assert.equal(game.nativeSaveMaps.sf.gd11, 3);
  assert.equal(game.nativeSaveMaps.sf.gongde, 2);
  assert.equal(game.nativeRootEffectKnown, true,
    'the exact-zero rootEffect proof survives this inert gd11 key and zero coefficient');
  assert.equal(game.nativeSaveMaps.ints.gongde, 99,
    'gongde is debited in root.sf, not the separate root.ints map');
  assert.equal(getNativeMarketPreview(game, 'rock', 1).sellUnitPrice, 47);
});

test('鑒寶堂 upgrade leaves both native keys unchanged when gongde is insufficient', () => {
  const game = createGame('鑒寶堂功德不足測試');
  game.nativeSaveMaps = { sf: { gongde: 2, gd11: 2 } };
  const result = upgradeNativeMarketSaleBonus(game);
  assert.equal(result.ok, false);
  assert.equal(result.reason, 'insufficient-gongde');
  assert.deepEqual(game.nativeSaveMaps.sf, { gongde: 2, gd11: 2 });
});

test('native gongde facilities preserve localized labels, blank indices and effect coefficients', () => {
  const coefficients = NATIVE_STATIC_FIELD_CANDIDATES.unmappedArrays.gongdeeffect.values;
  assert.deepEqual(NATIVE_GONGDE_FACILITIES.map(({ index }) => index), Array.from({ length: 12 }, (_, index) => index));
  assert.deepEqual(NATIVE_GONGDE_FACILITIES.filter(({ name }) => !name).map(({ index, key, description, effectPercent }) => ({
    index, key, description, effectPercent,
  })), [
    { index: 1, key: 'gd1', description: '', effectPercent: 0 },
    { index: 3, key: 'gd3', description: '', effectPercent: 0 },
  ]);
  assert.equal(NATIVE_GONGDE_FACILITIES.filter(({ name }) => name).length, 10);
  assert.ok(NATIVE_GONGDE_FACILITIES.every(({ index, effectPercent, name, description }) => (
    coefficients[index] === effectPercent && (index === 1 || index === 3 || (name.length > 0 && description.length > 0))
  )));
  assert.equal(getNativeGongdeFacilityStatus({ nativeSaveMaps: { sf: {} } }, 1).known, true,
    'unnamed indices still have callback rows with a verified zero effect coefficient');
  assert.equal(getNativeGongdeFacilityStatus({ nativeSaveMaps: { sf: {} } }, -1).reason, 'unknown-gongde-facility');
});

test('shared gongde facility callback charges the current-level cost and increments each visible gd key', () => {
  for (const facility of NATIVE_GONGDE_FACILITIES) {
    const game = createGame(`${facility.name} 升級測試`);
    game.nativeSaveMaps = { sf: { gongde: 10, [facility.key]: 1 } };
    game.rootEffect = Array(11).fill(0);
    game.nativeRootEffectKnown = true;
    const status = getNativeGongdeFacilityStatus(game, facility.index);
    assert.equal(status.known, true, facility.name);
    assert.equal(status.cost, 2, facility.name);
    assert.equal(status.nextEffectPercent, facility.effectPercent * 2, facility.name);

    const result = upgradeNativeGongdeFacility(game, facility.index);
    assert.equal(result.ok, true, facility.name);
    assert.equal(result.level, 2, facility.name);
    assert.equal(result.cost, 2, facility.name);
    assert.equal(game.nativeSaveMaps.sf[facility.key], 2, facility.name);
    assert.equal(game.nativeSaveMaps.sf.gongde, 8, facility.name);
    assert.equal(game.nativeRootEffectKnown, true,
      `${facility.key} write leaves the last rootEffect cache intact until native ctoday runs`);
  }
});

test('gongde facility transactions preserve safe Int64 levels and balances around Int32 cost conversion', () => {
  const game = createGame('功德 Int64 測試');
  game.nativeSaveMaps = { sf: { gongde: 4_294_967_300, gd0: 4_294_967_296 } };
  const status = getNativeGongdeFacilityStatus(game, 0);
  assert.equal(status.known, true);
  assert.equal(status.cost, 1, 'the W0 Int32 argument is the low 32 bits of the Int64 current level');
  assert.equal(status.nextLevel, 4_294_967_297, 'native X2 increment preserves the 64-bit level');
  assert.equal(status.canUpgrade, true);

  const result = upgradeNativeGongdeFacility(game, 0);
  assert.equal(result.ok, true);
  assert.equal(game.nativeSaveMaps.sf.gd0, 4_294_967_297);
  assert.equal(game.nativeSaveMaps.sf.gongde, 4_294_967_299);

  game.nativeSaveMaps.sf.gd0 = Number.MAX_SAFE_INTEGER;
  assert.equal(getNativeGongdeFacilityStatus(game, 0).reason, 'invalid-native-gongde-level');
  game.nativeSaveMaps.sf.gd0 = 0;
  game.nativeSaveMaps.sf.gongde = Number.MAX_SAFE_INTEGER + 1;
  assert.equal(getNativeGongdeFacilityStatus(game, 0).reason, 'invalid-native-gongde-ledger');
});

test('native shopma reward bundles map each grass and rock key to its exact quantity', () => {
  const quantities = [10000000, 1000, 1000, 1000, 1000, 500, 100, 30];
  const shopma = NATIVE_STATIC_FIELD_CANDIDATES.unmappedArrays.shopma;
  assert.deepEqual(shopma.values, quantities);
  assert.deepEqual(NATIVE_SHOPMA_REWARD_BUNDLES.map(({ group, localizationPrefix, items }) => ({
    group, localizationPrefix,
    ledgerKeys: items.map(({ ledgerKey }) => ledgerKey),
    quantities: items.map(({ quantity }) => quantity),
  })), [
    { group: 'grass', localizationPrefix: 'g', ledgerKeys: quantities.map((_, index) => `grass${index}`), quantities },
    { group: 'rock', localizationPrefix: 'r', ledgerKeys: quantities.map((_, index) => `rock${index}`), quantities },
  ]);
  assert.ok(NATIVE_SHOPMA_REWARD_BUNDLES.every(({ items }) => Object.isFrozen(items)
    && items.every(Object.isFrozen)));
});

test('native shop categories expose the verified exclusive selection bounds and label the lower-bound gap', () => {
  assert.deepEqual(NATIVE_STATIC_FIELD_CANDIDATES.unmappedArrays.shop.values, [3, 3, 10, 10, 10]);
  assert.deepEqual(NATIVE_SHOP_CATEGORY_BOUNDS.map(({ categoryIndex, selectionUpperBound, nonnegativeSelections }) => ({
    categoryIndex, selectionUpperBound, nonnegativeSelections,
  })), [
    { categoryIndex: 0, selectionUpperBound: 3, nonnegativeSelections: [0, 1, 2] },
    { categoryIndex: 1, selectionUpperBound: 3, nonnegativeSelections: [0, 1, 2] },
    { categoryIndex: 2, selectionUpperBound: 10, nonnegativeSelections: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9] },
    { categoryIndex: 3, selectionUpperBound: 10, nonnegativeSelections: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9] },
    { categoryIndex: 4, selectionUpperBound: 10, nonnegativeSelections: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9] },
  ]);
  assert.ok(Object.isFrozen(NATIVE_SHOP_CATEGORY_BOUNDS)
    && NATIVE_SHOP_CATEGORY_BOUNDS.every((category) => Object.isFrozen(category)
      && Object.isFrozen(category.nonnegativeSelections)));
});

test('native shop title resources preserve the exact localized labels without inventing category or price mappings', () => {
  assert.deepEqual(NATIVE_SHOP_TITLE_RESOURCES, [
    { key: 'buy0', label: '靈草全種類包' },
    { key: 'buy1', label: '靈材全種類包' },
    { key: 'buy2', label: '10億靈石' },
  ]);
  assert.ok(Object.isFrozen(NATIVE_SHOP_TITLE_RESOURCES)
    && NATIVE_SHOP_TITLE_RESOURCES.every(Object.isFrozen));
  assert.ok(NATIVE_SHOP_TITLE_RESOURCES.every((resource) => !('categoryIndex' in resource)
    && !('price' in resource)));
});

test('buy clamps quantity to available native money and syncs both float maps', () => {
  const nativeFloats = { money: 100, grass0: 1 };
  const game = createGame('市場買入測試');
  game.nativeFloats = nativeFloats;
  game.nativeSaveMaps = { ints: {}, floats: { ...nativeFloats } };

  const quote = getNativeMarketPreview(game, 'grass', 0);
  assert.equal(quote.buyUnitPrice, 40);
  assert.equal(quote.maxBuyAmount, 2);

  const result = tradeNativeMarketResource(game, 'grass', 0, 'buy', 5);
  assert.equal(result.ok, true);
  assert.equal(result.amount, 2);
  assert.equal(result.total, 80);
  assert.equal(nativeFloats.money, 20);
  assert.equal(nativeFloats.grass0, 3);
  assert.equal(game.nativeSaveMaps.floats.money, 20);
  assert.equal(game.nativeSaveMaps.floats.grass0, 3);
  assert.equal(game.resources.stones, 20);
  assert.equal(game.resources.herbs, 3);
  assert.equal(game.resources.nativeItems[2], 3,
    'the market convenience balance and recipe inventory mirror the same grass0 ledger');
});

test('sale applies the recovered gd11 level effect, truncates unit price, and clamps to stock', () => {
  const nativeFloats = { money: 0, rock1: 3 };
  const game = createGame('市場賣出測試');
  game.nativeFloats = nativeFloats;
  game.nativeSaveMaps = { sf: { [NATIVE_MARKET_SALE_BONUS_KEY]: 5 }, ints: { gongde: 99 }, floats: { ...nativeFloats } };

  const quote = getNativeMarketPreview(game, 'rock', 1);
  assert.equal(quote.saleBonusLevel, 5, 'root.sale reads root.sf["gd11"], not ints["gongde"]');
  assert.equal(quote.sellUnitPrice, 52); // trunc((100 + 6*5) * 40 / 100)
  assert.equal(quote.maxSellAmount, 3);

  const result = tradeNativeMarketResource(game, 'rock', 1, 'sell', 9);
  assert.equal(result.ok, true);
  assert.equal(result.amount, 3);
  assert.equal(result.total, 156);
  assert.equal(nativeFloats.money, 156);
  assert.equal(nativeFloats.rock1, 0);
  assert.equal(game.nativeSaveMaps.floats.money, 156);
  assert.equal(game.nativeSaveMaps.floats.rock1, 0);
  assert.equal(game.resources.nativeItems[11], 0);
});

test('buy hydrates retained native floats only when transacting and syncs all balance projections', () => {
  const game = createGame('保留原生餘額買入測試');
  game.nativeFloats = null;
  game.nativeSaveMaps = { floats: { money: 100, grass0: 1 } };
  game.resources.stones = 7;
  game.resources.herbs = 99;

  const quote = getNativeMarketPreview(game, 'grass', 0);
  assert.equal(quote.moneyBalance, 100);
  assert.equal(quote.materialBalance, 1);
  assert.equal(quote.balancesFromNativeFloatLedger, true);
  assert.equal(game.nativeFloats, null, 'preview must not hydrate or mutate the live ledger');
  assert.deepEqual(game.nativeSaveMaps.floats, { money: 100, grass0: 1 });
  assert.equal(game.resources.stones, 7);
  assert.equal(game.resources.herbs, 99);

  const result = tradeNativeMarketResource(game, 'grass', 0, 'buy', 1);
  assert.equal(result.ok, true);
  assert.deepEqual(game.nativeFloats, { money: 60, grass0: 2 });
  assert.deepEqual(game.nativeSaveMaps.floats, { money: 60, grass0: 2 });
  assert.equal(game.resources.stones, 60);
  assert.equal(game.resources.herbs, 2);
  assert.equal(game.resources.nativeItems[2], 2);
});

test('sell hydrates retained native floats and uses them instead of stale resource mirrors', () => {
  const game = createGame('保留原生餘額賣出測試');
  game.nativeFloats = null;
  game.nativeSaveMaps = { sf: {}, floats: { money: 10, rock1: 2 } };
  game.resources.stones = 500;
  game.resources.nativeItems[11] = 90;

  const quote = getNativeMarketPreview(game, 'rock', 1);
  assert.equal(quote.moneyBalance, 10);
  assert.equal(quote.materialBalance, 2);
  assert.equal(quote.maxSellAmount, 2);
  assert.equal(quote.balancesFromNativeFloatLedger, true);
  assert.equal(game.nativeFloats, null, 'preview must not hydrate or mutate the live ledger');
  assert.deepEqual(game.nativeSaveMaps.floats, { money: 10, rock1: 2 });

  const result = tradeNativeMarketResource(game, 'rock', 1, 'sell', 1);
  assert.equal(result.ok, true);
  assert.equal(result.total, 40);
  assert.deepEqual(game.nativeFloats, { money: 50, rock1: 1 });
  assert.deepEqual(game.nativeSaveMaps.floats, { money: 50, rock1: 1 });
  assert.equal(game.resources.stones, 50);
  assert.equal(game.resources.nativeItems[11], 1);
});

test('fresh-game market uses prototype resources and rejects invalid material or quantity', () => {
  const game = createGame('市場新局測試');
  game.resources.stones = 100;
  game.resources.herbs = 0;

  const preview = getNativeMarketPreview(game, 'grass', 0);
  assert.equal(preview.balancesFromNativeFloatLedger, false);
  assert.equal(preview.saleBonusLevel, 0, 'missing root.sf["gd11"] follows mydicint.get_Item zero behavior');
  assert.equal(preview.sellUnitPrice, 4);
  assert.equal(preview.maxBuyAmount, 2);
  const bought = tradeNativeMarketResource(game, 'grass', 0, 'buy', 2);
  assert.equal(bought.ok, true);
  assert.equal(game.resources.stones, 20);
  assert.equal(game.resources.herbs, 2);

  assert.equal(getNativeMarketPreview(game, 'pill', 0).reason, 'unknown-material');
  assert.equal(tradeNativeMarketResource(game, 'grass', 0, 'buy', 0).reason, 'invalid-request');
  assert.equal(tradeNativeMarketResource(game, 'grass', 0, 'barter', 1).reason, 'invalid-request');
});

test('maximum rock7 purchase uses the same Float32 debit as settlement', () => {
  for (const [money, expectedAmount, debit] of [
    [17_200_000_000, 42, 16_800_000_000],
    [17_200_001_023, 42, 16_800_000_000],
    [17_200_001_024, 43, 17_200_001_024],
    [17_999_998_976, 45, 17_999_998_976], // rounded down from 18 billion
  ]) {
    const game = createGame('市場精度測試');
    game.nativeFloats = { money, rock7: 0 };
    game.nativeSaveMaps = { floats: { ...game.nativeFloats } };
    assert.equal(getNativeMarketPreview(game, 'rock', 7).maxBuyAmount, expectedAmount);
    const result = tradeNativeMarketResource(game, 'rock', 7, 'buy', 0x7fffffff);
    assert.equal(result.amount, expectedAmount);
    assert.equal(result.total, debit);
    assert.deepEqual(game.nativeFloats, { money: money - debit, rock7: expectedAmount });
    assert.deepEqual(game.nativeSaveMaps.floats, game.nativeFloats);
    assert.equal(game.resources.stones, money - debit);
    assert.equal(game.resources.nativeItems[17], expectedAmount);
  }
});

test('market accepts a buy independently of an unknown Int64 sale bonus', () => {
  const game = createGame('市場功德精度測試');
  const gd11 = 9_007_199_254_740_992n;
  game.nativeSaveMaps = { sf: { gd11 }, floats: { money: 100.5, grass0: 1 } };
  game.nativeFloats = null;
  const quote = getNativeMarketPreview(game, 'grass', 0);
  assert.equal(quote.maxBuyAmount, 2);
  assert.equal(quote.sellUnitPrice, null);
  assert.equal(quote.maxSellAmount, 0);
  const before = structuredClone(game);
  assert.equal(tradeNativeMarketResource(game, 'grass', 0, 'sell').reason, 'unknown-sale-bonus-level');
  assert.deepEqual(game, before);
  const trade = tradeNativeMarketResource(game, 'grass', 0, 'buy');
  assert.equal(trade.total, 40);
  assert.deepEqual(game.nativeFloats, { money: 60.5, grass0: 2 });
  assert.deepEqual(game.nativeSaveMaps.floats, game.nativeFloats);
  assert.equal(game.resources.herbs, 2);
  assert.equal(game.resources.nativeItems[2], 2);
  assert.equal(game.resources.stones, 60.5);
  assert.equal(game.nativeSaveMaps.sf.gd11, gd11);
});

test('overflow price and insufficient funds or stock reject before ledger hydration or writes', () => {
  for (const live of [true, false]) {
    const game = createGame('市場拒絕交易測試');
    game.nativeSaveMaps = { sf: { gd11: 900 }, floats: { money: 100, rock7: 1 } };
    game.nativeFloats = live ? { ...game.nativeSaveMaps.floats } : null;
    const before = structuredClone(game);
    const quote = getNativeMarketPreview(game, 'rock', 7);
    assert.equal(quote.sellUnitPrice, null);
    assert.equal(quote.maxSellAmount, 0);
    assert.equal(tradeNativeMarketResource(game, 'rock', 7, 'sell').reason, 'sale-price-out-of-range');
    assert.equal(tradeNativeMarketResource(game, 'rock', 7, 'buy').reason, 'insufficient-money');
    assert.equal(tradeNativeMarketResource(game, 'grass', 0, 'sell').reason, 'insufficient-material');
    assert.deepEqual(game, before);
  }
});
