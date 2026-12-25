/* Локальный движок подбора «Поварёшки» — полная копия server/engine.py.
   Работает без сервера: данные из data.json, правки цен в localStorage. */
(function () {
  'use strict';

  const OVERRIDES_KEY = 'povareska_prices';
  let DATA = null;
  let PRODUCTS_BY_ID = {};

  const round2 = (v) => Math.round(v * 100) / 100;
  const totalOf = (lines) => round2(lines.reduce((s, l) => s + l.cost, 0));

  function formatAmount(amount, unit) {
    if (unit === 'шт') {
      return String(parseFloat(amount.toFixed(2))).replace('.', ',') + ' шт';
    }
    return Math.round(amount) + ' ' + unit;
  }

  function calcLine(productId, amount, price) {
    const p = PRODUCTS_BY_ID[productId];
    const packs = Math.max(1, Math.ceil((amount - 1e-9) / p.pack_size));
    return {
      product_id: productId, name: p.name, emoji: p.emoji, unit: p.unit,
      amount: round2(amount), amount_label: formatAmount(amount, p.unit),
      packs, pack_size: p.pack_size, pack_price: round2(price),
      cost: round2(packs * price), pantry: Boolean(p.pantry), category: p.category,
    };
  }

  function aggregateLines(groups, prices, includePantry) {
    const totals = new Map();
    for (const group of groups) {
      for (const ing of group) totals.set(ing.id, (totals.get(ing.id) || 0) + ing.amount);
    }
    const lines = [];
    for (const [pid, amount] of totals) {
      const line = calcLine(pid, amount, prices[pid]);
      if (line.pantry && !includePantry) continue;
      lines.push(line);
    }
    lines.sort((a, b) => (b.cost - a.cost) || a.name.localeCompare(b.name, 'ru'));
    return lines;
  }

  function computeRecipe(recipe, guests, prices, includePantry) {
    const scale = guests / recipe.base_servings;
    const scaled = recipe.ingredients.map((i) => ({ id: i.id, amount: i.amount * scale }));
    const allLines = aggregateLines([scaled], prices, true);
    const lines = includePantry ? allLines : allLines.filter((l) => !l.pantry);
    const pantryCost = totalOf(allLines.filter((l) => l.pantry));
    const cost = totalOf(lines);
    return {
      id: recipe.id, title: recipe.title, emoji: recipe.emoji, category: recipe.category,
      course: recipe.course, minutes: recipe.minutes, difficulty: recipe.difficulty,
      rating: recipe.rating, tags: recipe.tags, description: recipe.description,
      steps: recipe.steps, detailed_steps: recipe.detailed_steps || [],
      photo: DATA.photos[recipe.id] || null,
      base_servings: recipe.base_servings, is_holiday: recipe.tags.includes('новогоднее'),
      cost, pantry_cost: pantryCost, per_guest: round2(cost / guests),
      fits: false, lines,
    };
  }

  function applyFilters(recipe, filters) {
    if (filters.category && filters.category !== 'all' && recipe.category !== filters.category) return false;
    if (filters.vegetarian && !recipe.tags.includes('вегетарианское')) return false;
    if (filters.fast && recipe.minutes > 20) return false;
    if (filters.kid && !recipe.tags.includes('детское')) return false;
    if (filters.holiday && !recipe.tags.includes('новогоднее')) return false;
    if (filters.salad_mayo && recipe.category === 'салат' && !recipe.tags.includes('майонез')) return false;
    if (filters.salad_nomayo && recipe.category === 'салат' && !recipe.tags.includes('без-майонеза')) return false;
    return true;
  }

  function scoreRecipe(recipe, budget) {
    const usage = Math.min(recipe.cost / Math.max(budget, 1), 1.0);
    const bonus = recipe.tags.includes('новогоднее')
      ? ({ main: 2, side: 10, dessert: 3 }[recipe.course] || 0)
      : ({ main: 6, side: 2, dessert: 0 }[recipe.course] || 0);
    return recipe.rating * 25 + (1 - Math.abs(usage - 0.72)) * 18 - recipe.minutes / 12 + bonus;
  }

  function scaleIngredients(guests) {
    const result = {};
    for (const r of DATA.recipes) {
      const scale = guests / r.base_servings;
      result[r.id] = r.ingredients.map((i) => ({ id: i.id, amount: i.amount * scale }));
    }
    return result;
  }

  function menuFromCombo(combo, guests, budget, storePrices, includePantry, scaledMap, holiday) {
    const lines = aggregateLines(combo.map((i) => scaledMap[i.id]), storePrices, includePantry);
    const cost = totalOf(lines);
    if (cost > budget) return null;
    const separate = combo.reduce((s, i) => s + i.cost, 0);
    const savings = round2(separate - cost);
    const avgRating = combo.reduce((s, i) => s + i.rating, 0) / combo.length;
    const saladSnackCount = combo.filter((i) => i.category === 'салат' || i.category === 'закуска').length;
    const score = holiday
      ? avgRating * 30 + saladSnackCount * 8 + combo.length * 5 + savings / 20 - Math.abs(cost / Math.max(budget, 1) - 0.9) * 18
      : avgRating * 25 + combo.length * 8 + savings / 25 - Math.abs(cost / budget - 0.85) * 20;
    return {
      id: combo.map((i) => i.id).join('+'),
      holiday: holiday || undefined,
      items: combo.map((i) => ({
        id: i.id, title: i.title, emoji: i.emoji, category: i.category,
        minutes: i.minutes, photo: i.photo,
      })),
      cost, per_guest: round2(cost / guests), left: round2(budget - cost), savings,
      total_minutes: Math.max(...combo.map((i) => i.minutes)) + 10 * (combo.length - 1),
      score: round2(score), lines,
    };
  }

  function buildMenus(computed, guests, budget, includePantry, storePrices) {
    const byScore = computed.filter((i) => (i.category === 'основное' || i.category === 'суп') && i.cost <= budget)
      .sort((a, b) => scoreRecipe(b, budget) - scoreRecipe(a, budget)).slice(0, 14);
    const sides = computed.filter((i) => i.category === 'салат' && i.cost <= budget)
      .sort((a, b) => a.cost - b.cost).slice(0, 8);
    const desserts = computed.filter((i) => i.category === 'десерт' && i.cost <= budget)
      .sort((a, b) => a.cost - b.cost).slice(0, 6);
    const combos = [];
    for (const main of byScore) {
      for (const side of sides) {
        combos.push([main, side]);
        for (const d of desserts) combos.push([main, side, d]);
      }
      for (const d of desserts) combos.push([main, d]);
    }
    const scaledMap = scaleIngredients(guests);
    const results = [];
    const seen = new Set();
    for (const combo of combos) {
      const key = combo.map((i) => i.id).sort().join('+');
      if (seen.has(key)) continue;
      seen.add(key);
      const m = menuFromCombo(combo, guests, budget, storePrices, includePantry, scaledMap, false);
      if (m) results.push(m);
    }
    results.sort((a, b) => b.score - a.score);
    const picked = [], usedMains = new Set();
    for (const m of results) {
      if (usedMains.has(m.items[0].id) && results.length > picked.length) continue;
      picked.push(m); usedMains.add(m.items[0].id);
      if (picked.length >= 8) break;
    }
    for (const m of results) {
      if (picked.length >= 8) break;
      if (!picked.includes(m)) picked.push(m);
    }
    return picked;
  }

  function buildHolidayMenus(computed, guests, budget, includePantry, storePrices) {
    const pick = (pred, limit, sortKey) => computed
      .filter((i) => pred(i) && i.course !== 'drink' && i.cost <= budget)
      .sort(sortKey).slice(0, limit);
    const mains = pick((i) => i.category === 'основное', 4, (a, b) => scoreRecipe(b, budget) - scoreRecipe(a, budget));
    const mayoPool = pick((i) => i.category === 'салат' && i.tags.includes('майонез'), 4, (a, b) => b.rating - a.rating);
    const freshPool = pick((i) => i.category === 'салат' && i.tags.includes('без-майонеза'), 4, (a, b) => b.rating - a.rating);
    let saladPairs = [];
    if (mayoPool.length && freshPool.length) {
      for (const ms of mayoPool) for (const fs of freshPool) saladPairs.push([ms, fs]);
    } else {
      const pool = mayoPool.length ? mayoPool : freshPool;
      for (let i = 0; i < pool.length; i++) for (let j = i + 1; j < pool.length; j++) saladPairs.push([pool[i], pool[j]]);
      if (!saladPairs.length) saladPairs = pool.map((a) => [a]);
    }
    const snacks = pick((i) => i.category === 'закуска', 5, (a, b) => b.rating - a.rating);
    const desserts = pick((i) => i.category === 'десерт', 3, (a, b) => b.rating - a.rating);
    const drinks = computed.filter((i) => i.course === 'drink' && i.cost <= budget).slice(0, 1);
    const scaledMap = scaleIngredients(guests);
    const combos = [];
    for (const salads of saladPairs) {
      for (const snack of snacks) {
        for (const dessert of desserts) {
          const base = salads.concat([snack, dessert]);
          combos.push(base);
          for (const main of mains) {
            combos.push(base.concat([main]));
            for (const drink of drinks) combos.push(base.concat([main, drink]));
          }
          for (const snack2 of snacks) if (snack2.id !== snack.id) combos.push(base.concat([snack2]));
        }
      }
    }
    const results = [], seen = new Set();
    for (const combo of combos) {
      const key = combo.map((i) => i.id).sort().join('+');
      if (seen.has(key)) continue;
      seen.add(key);
      const m = menuFromCombo(combo, guests, budget, storePrices, includePantry, scaledMap, true);
      if (m) results.push(m);
    }
    results.sort((a, b) => b.score - a.score);
    const picked = [], seenSig = new Set();
    for (const m of results) {
      const core = m.items.filter((i) => i.category === 'салат' || i.category === 'закуска')
        .map((i) => i.id).sort().join('+');
      if (seenSig.has(core)) continue;
      picked.push(m); seenSig.add(core);
      if (picked.length >= 8) break;
    }
    for (const m of results) {
      if (picked.length >= 8) break;
      if (!picked.includes(m)) picked.push(m);
    }
    return picked;
  }

  function holidayExtras(prices) {
    return [
      { product_id: 'tangerine', title: 'Мандарины', emoji: '🍊', amount: 1, unit: 'кг', cost: round2(prices.tangerine) },
      { product_id: 'sparkling', title: 'Игристое вино', emoji: '🥂', amount: 1, unit: 'бутылка', cost: round2(prices.sparkling) },
    ];
  }

  function compareStores(guests, budget, allPrices, includePantry, filters) {
    return DATA.stores.map((store) => {
      const computed = DATA.recipes
        .filter((r) => applyFilters(r, filters))
        .map((r) => computeRecipe(r, guests, allPrices[store.id], includePantry));
      const fitting = computed.filter((i) => i.cost <= budget);
      const mains = computed.filter((i) => i.course === 'main');
      return {
        store_id: store.id,
        affordable_count: fitting.length,
        cheapest_main: mains.length ? Math.min(...mains.map((i) => i.cost)) : 0,
        avg_main: mains.length ? Math.round(mains.reduce((s, i) => s + i.cost, 0) / mains.length) : 0,
      };
    });
  }

  function loadOverrides() {
    try { return JSON.parse(localStorage.getItem(OVERRIDES_KEY) || '{}') || {}; }
    catch (_) { return {}; }
  }
  function saveOverrides(obj) {
    localStorage.setItem(OVERRIDES_KEY, JSON.stringify(obj));
  }
  function getPrices() {
    const prices = {};
    for (const store of DATA.stores) prices[store.id] = Object.assign({}, DATA.prices[store.id]);
    const overrides = loadOverrides();
    for (const key of Object.keys(overrides)) {
      const [sid, pid] = key.split(':');
      if (prices[sid] && pid in prices[sid]) prices[sid][pid] = Number(overrides[key]);
    }
    return prices;
  }

  function bootstrap() {
    const hasOverride = Object.keys(loadOverrides()).length > 0;
    return {
      stores: DATA.stores, products: DATA.products, categories: DATA.categories,
      recipes_count: DATA.recipes_count, prices: getPrices(),
      price_source: 'demo', price_source_label: hasOverride ? 'Каталог + ваши цены' : 'Каталог приложения',
      price_updated_at: DATA.generated_at, price_warning: null,
      auth_required: false, user: null,
    };
  }

  function recommend(body) {
    const guests = Math.max(1, Math.min(30, parseInt(body.guests, 10) || 4));
    const budget = Math.max(50, Math.min(100000, parseInt(body.budget, 10) || 1500));
    const storeId = body.store_id in DATA.prices ? body.store_id : DATA.stores[0].id;
    const includePantry = Boolean(body.include_pantry);
    const filters = body.filters && typeof body.filters === 'object' ? body.filters : {};
    const allPrices = getPrices();
    const storePrices = allPrices[storeId];
    const computed = DATA.recipes
      .filter((r) => applyFilters(r, filters))
      .map((r) => computeRecipe(r, guests, storePrices, includePantry));
    for (const item of computed) item.fits = item.cost <= budget;
    const fitting = computed.filter((i) => i.fits).sort((a, b) => scoreRecipe(b, budget) - scoreRecipe(a, budget));
    const over = computed.filter((i) => !i.fits).sort((a, b) => a.cost - b.cost);
    const holiday = Boolean(filters.holiday);
    const menus = holiday
      ? buildHolidayMenus(computed, guests, budget, includePantry, storePrices)
      : buildMenus(computed, guests, budget, includePantry, storePrices);
    const cheapest = computed.length ? computed.reduce((a, b) => (a.cost <= b.cost ? a : b)) : null;
    const hasOverride = Object.keys(loadOverrides()).length > 0;
    return {
      guests, store_id: storeId, budget, include_pantry: includePantry,
      filters, holiday, affordable_count: fitting.length, total_count: computed.length,
      cheapest, recipes: fitting.concat(over), menus,
      holiday_extras: holiday ? holidayExtras(storePrices) : [],
      compare_stores: compareStores(guests, budget, allPrices, includePantry, filters),
      price_source_label: hasOverride ? 'Каталог + ваши цены' : 'Каталог приложения',
      price_warning: null,
    };
  }

  function updatePrice(storeId, productId, price) {
    const overrides = loadOverrides();
    overrides[`${storeId}:${productId}`] = price;
    saveOverrides(overrides);
    return { ok: true, prices: getPrices() };
  }

  function resetPrices() {
    localStorage.removeItem(OVERRIDES_KEY);
    return { ok: true, prices: getPrices() };
  }

  async function load() {
    if (DATA) return DATA;
    const res = await fetch('data.json', { cache: 'no-cache' });
    if (!res.ok) throw new Error('Не удалось загрузить data.json');
    DATA = await res.json();
    PRODUCTS_BY_ID = {};
    for (const p of DATA.products) PRODUCTS_BY_ID[p.id] = p;
    return DATA;
  }

  window.PovareskaEngine = { load, bootstrap, recommend, updatePrice, resetPrices };
})();
