(() => {
  const tg = window.Telegram?.WebApp;
  if (tg) {
    tg.ready();
    tg.expand();
    try { tg.setHeaderColor?.('#0d2c40'); } catch (_) {}
    try { tg.setBackgroundColor?.('#081226'); } catch (_) {}
  }

  const $ = (sel) => document.querySelector(sel);
  const state = {
    guests: 4,
    store_id: 'pyaterochka',
    budget: 1500,
    include_pantry: false,
    filters: { category: 'all' },
    tab: 'recipes',
    bootstrap: null,
    result: null,
    openDetails: new Set(),
    extras: new Set(),
    editStore: 'pyaterochka',
    search: '',
    dishQuery: '',
  };

  const HOLIDAY_GUESTS = [4, 6, 8, 10];
  const HOLIDAY_BUDGETS = [3000, 5000, 8000, 12000];
  const REGULAR_GUESTS = [1, 2, 4, 6];
  const REGULAR_BUDGETS = [800, 1500, 2000, 3000, 5000];

  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  }[c]));
  const money = (n) => `${Math.round(n).toLocaleString('ru-RU')} ₽`;
  const plural = (n, one, few, many) => {
    const m10 = n % 10, m100 = n % 100;
    if (m10 === 1 && m100 !== 11) return one;
    if (m10 >= 2 && m10 <= 4 && (m100 < 12 || m100 > 14)) return few;
    return many;
  };
  const haptic = (type = 'light') => tg?.HapticFeedback?.impactOccurred?.(type);
  const isHoliday = () => Boolean(state.filters.holiday);

  // === Снегопад: проводим пальцем/мышью — снег сбрасывается с этой полосы ===
  function initSnow() {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const canvas = $('#snowCanvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let w = 0, h = 0, flakes = [], puffs = [], trails = [];

    let sweptCount = 0;
    const makeFlake = (aboveScreen = false) => ({
      x: Math.random() * w,
      y: aboveScreen ? -8 - Math.random() * 90 : Math.random() * h,
      r: 2.2 + Math.random() * 3.4,
      speed: 0.35 + Math.random() * 1.05,
      drift: (Math.random() - 0.5) * 0.5,
      sway: Math.random() * Math.PI * 2,
      swaySpeed: 0.008 + Math.random() * 0.015,
      alpha: 0.65 + Math.random() * 0.35,
    });

    const resize = () => {
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      w = window.innerWidth;
      h = window.innerHeight;
      canvas.width = w * dpr;
      canvas.height = h * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const count = Math.min(95, Math.max(35, Math.round(w / 11)));
      flakes = Array.from({ length: count }, () => makeFlake());
      puffs = [];
      trails = [];
    };
    resize();
    window.addEventListener('resize', resize);

    // Расстояние от точки до отрезка пути пальца.
    const distanceToSegment = (x1, y1, x2, y2, px, py) => {
      const dx = x2 - x1, dy = y2 - y1;
      const lenSq = dx * dx + dy * dy;
      if (lenSq === 0) return Math.hypot(px - x1, py - y1);
      const t = Math.max(0, Math.min(1, ((px - x1) * dx + (py - y1) * dy) / lenSq));
      return Math.hypot(x1 + t * dx - px, y1 + t * dy - py);
    };
    // Слушаем на window, а не на холсте: кнопки и карточки остаются кликабельными.
    const sweep = (x1, y1, x2, y2) => {
      trails.push({ x1, y1, x2, y2, life: 1 });
      if (trails.length > 40) trails.shift();
      for (const f of flakes) {
        if (distanceToSegment(x1, y1, x2, y2, f.x, f.y) < 28) {
          for (let k = 0; k < 3; k++) {
            puffs.push({
              x: f.x + (Math.random() - 0.5) * 10,
              y: f.y + (Math.random() - 0.5) * 10,
              r: f.r * (0.7 + Math.random() * 0.6),
              life: 1,
            });
          }
          Object.assign(f, makeFlake(true));
          sweptCount++;
        }
      }
    };
    // Для проверки в браузере: сколько снежинок сметено и сколько их всего.
    window.__povareskaSnow = { swept: () => sweptCount, flakes: () => flakes.length };
    let mouseDown = false, lastX = 0, lastY = 0;
    window.addEventListener('pointerdown', (e) => {
      if (e.pointerType === 'touch') return;
      mouseDown = true;
      lastX = e.clientX; lastY = e.clientY;
    }, { passive: true });
    window.addEventListener('pointermove', (e) => {
      if (e.pointerType === 'touch' || !mouseDown) return;
      sweep(lastX, lastY, e.clientX, e.clientY);
      lastX = e.clientX; lastY = e.clientY;
    }, { passive: true });
    window.addEventListener('pointerup', () => { mouseDown = false; }, { passive: true });
    window.addEventListener('pointercancel', () => { mouseDown = false; }, { passive: true });

    // На телефоне палец сбрасывает снег даже во время прокрутки.
    let touchX = 0, touchY = 0, hasTouch = false;
    window.addEventListener('touchstart', (e) => {
      const t = e.touches[0];
      if (!t) return;
      touchX = t.clientX; touchY = t.clientY; hasTouch = true;
    }, { passive: true });
    window.addEventListener('touchmove', (e) => {
      const t = e.touches[0];
      if (!t || !hasTouch) return;
      sweep(touchX, touchY, t.clientX, t.clientY);
      touchX = t.clientX; touchY = t.clientY;
    }, { passive: true });
    window.addEventListener('touchend', () => { hasTouch = false; }, { passive: true });

    let paused = false;
    document.addEventListener('visibilitychange', () => { paused = document.hidden; });
    const tick = () => {
      if (!paused && document.body.classList.contains('festive')) {
        ctx.clearRect(0, 0, w, h);
        // Видимый след от пальца: полоса, с которой снег сметён.
        trails = trails.filter((t) => t.life > 0);
        ctx.lineCap = 'round';
        for (const t of trails) {
          t.life -= 0.025;
          ctx.beginPath();
          ctx.moveTo(t.x1, t.y1);
          ctx.lineTo(t.x2, t.y2);
          ctx.lineWidth = 44;
          ctx.strokeStyle = `rgba(10, 22, 44, ${t.life * 0.35})`;
          ctx.stroke();
          ctx.beginPath();
          ctx.moveTo(t.x1, t.y1);
          ctx.lineTo(t.x2, t.y2);
          ctx.lineWidth = 2;
          ctx.setLineDash([4, 5]);
          ctx.strokeStyle = `rgba(246, 196, 83, ${t.life * 0.55})`;
          ctx.stroke();
          ctx.setLineDash([]);
        }
        for (const f of flakes) {
          f.y += f.speed;
          f.sway += f.swaySpeed;
          f.x += f.drift + Math.sin(f.sway) * 0.45;
          if (f.y > h + 6) Object.assign(f, makeFlake(true));
          if (f.x > w + 6) f.x = -6;
          if (f.x < -6) f.x = w + 6;
          // Снежок-помпончик из вязальной нити: ореол + пушистое ядро.
          ctx.beginPath();
          ctx.arc(f.x, f.y, f.r * 1.5, 0, Math.PI * 2);
          ctx.fillStyle = `rgba(225, 238, 255, ${f.alpha * 0.22})`;
          ctx.fill();
          ctx.beginPath();
          ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2);
          ctx.fillStyle = `rgba(248, 250, 255, ${f.alpha})`;
          ctx.fill();
          ctx.beginPath();
          ctx.arc(f.x - f.r * 0.3, f.y - f.r * 0.3, f.r * 0.38, 0, Math.PI * 2);
          ctx.fillStyle = `rgba(255, 255, 255, ${Math.min(1, f.alpha + 0.2)})`;
          ctx.fill();
        }
        // Разлетающиеся снежки от смахивания.
        puffs = puffs.filter((p) => p.life > 0);
        for (const p of puffs) {
          p.life -= 0.045;
          p.x += 0.6;
          p.y -= 0.4;
          ctx.beginPath();
          ctx.arc(p.x, p.y, p.r * (1.6 - p.life), 0, Math.PI * 2);
          ctx.fillStyle = `rgba(255, 245, 214, ${p.life * 0.85})`;
          ctx.fill();
        }
      }
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }

  // === Гирлянда ===
  function initGarland() {
    const el = $('#garland');
    if (!el) return;
    const colors = ['#ffd36e', '#ff5c6c', '#6ee7b7', '#93c5fd', '#fde047'];
    const count = 15;
    let bulbs = '';
    for (let i = 0; i < count; i++) {
      const x = 22 + i * (596 / (count - 1));
      const sag = Math.sin((i / (count - 1)) * Math.PI) * 22;
      const y = 14 + sag;
      const color = colors[i % colors.length];
      const delay = (i * 0.19).toFixed(2);
      bulbs += `
        <line x1="${x}" y1="${y}" x2="${x}" y2="${y + 9}" stroke="#d7c49a" stroke-width="1.4" stroke-dasharray="2 2" opacity="0.8"/>
        <circle class="bulb-glow" cx="${x}" cy="${y + 13}" r="13" fill="${color}" opacity="0.42" style="animation-delay:${delay}s"/>
        <circle class="bulb" cx="${x}" cy="${y + 13}" r="5.4" fill="${color}" stroke="rgba(255,255,255,0.5)" stroke-width="1" style="animation-delay:${delay}s"/>
        <path d="M${x - 3} ${y + 10} Q${x} ${y + 14} ${x + 3} ${y + 10}" fill="none" stroke="rgba(255,255,255,0.55)" stroke-width="0.9"/>
        <circle cx="${x - 1.4}" cy="${y + 11.2}" r="1.1" fill="#fff" opacity="0.9"/>`;
    }
    const stars = [
      [58, 38, 1.8], [186, 22, 1.5], [312, 48, 1.9], [452, 24, 1.6], [570, 40, 1.7],
    ].map(([x, y, r], i) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#fff4cf" opacity="0.85" class="bulb" style="animation-delay:${i * 0.4}s"/>`).join('');
    el.innerHTML = `<svg viewBox="0 0 640 58" preserveAspectRatio="none">
      <path d="M0,12 Q160,44 320,36 T640,12" fill="none" stroke="#e7d6ad" stroke-width="3" stroke-dasharray="5 3" opacity="0.85"/>
      <path d="M0,10 Q160,42 320,34 T640,10" fill="none" stroke="#7c5b3b" stroke-width="1.4" stroke-dasharray="3 4" opacity="0.8"/>
      <path d="M0,6 Q160,38 320,30 T640,6" fill="none" stroke="#c99b64" stroke-width="1" opacity="0.6"/>
      ${bulbs}${stars}
    </svg>`;
  }

  // Статический режим: весь подбор и цены считаются локально (engine.js + data.json).
  async function api(path, options = {}) {
    const engine = window.PovareskaEngine;
    if (!engine) throw new Error('Локальный движок не загружен');
    const body = options.body ? JSON.parse(options.body) : {};
    switch (path) {
      case '/api/bootstrap': return engine.bootstrap();
      case '/api/recommend': return engine.recommend(body);
      case '/api/prices': return engine.updatePrice(body.store_id, body.product_id, Number(body.price));
      case '/api/prices/reset': return engine.resetPrices();
      case '/api/prices/refresh': return engine.bootstrap();
      case '/api/prices/import': {
        const payload = body.prices || body;
        let count = 0;
        for (const [key, value] of Object.entries(payload)) {
          if (value && typeof value === 'object') {
            for (const [pid, price] of Object.entries(value)) {
              engine.updatePrice(key, pid, Number(price)); count++;
            }
          } else if (key.includes(':')) {
            const [sid, pid] = key.split(':');
            engine.updatePrice(sid, pid, Number(value)); count++;
          }
        }
        const info = engine.bootstrap();
        return { ok: true, count, prices: info.prices, price_source_label: info.price_source_label };
      }
      default: throw new Error('Неизвестный метод');
    }
  }

  let toastTimer;
  function toast(text) {
    const el = $('#toast');
    el.textContent = text;
    el.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove('show'), 2600);
  }

  function guestWord(n) {
    return `${n} ${plural(n, 'человек', 'человека', 'человек')}`;
  }

  function updateControls() {
    $('#guestsValue').textContent = state.guests;
    $('#guestsRange').value = state.guests;
    $('#guestsMinus').disabled = state.guests <= 1;
    $('#guestsPlus').disabled = state.guests >= 20;
    $('#guestHint').textContent = `на ${guestWord(state.guests)}`;
    $('#budgetInput').value = state.budget;
    $('#perGuestHint').textContent = `${money(state.budget / state.guests)} / чел.`;
    $('#pantryToggle').checked = state.include_pantry;
    $('#cookBtn').textContent = isHoliday() ? '🎄 Подобрать новогодний стол ✨' : '✨ Подобрать блюда';
    document.querySelectorAll('.store-card').forEach((el) => {
      el.classList.toggle('active', el.dataset.store === state.store_id);
    });
    document.querySelectorAll('.chip').forEach((el) => {
      const val = Number(el.dataset.budget ?? el.dataset.guests);
      el.classList.toggle('active', val === (el.dataset.budget ? state.budget : state.guests));
    });
    document.querySelectorAll('.filter-chip').forEach((el) => {
      el.classList.toggle('active', Boolean(state.filters[el.dataset.filter]));
    });
    document.querySelectorAll('.cat-chip').forEach((el) => {
      el.classList.toggle('active', el.dataset.category === (state.filters.category || 'all'));
    });
  }

  function renderPresets() {
    const gList = isHoliday() ? HOLIDAY_GUESTS : REGULAR_GUESTS;
    const bList = isHoliday() ? HOLIDAY_BUDGETS : REGULAR_BUDGETS;
    $('#guestPresets').innerHTML = gList.map((g) => `<button class="chip" data-guests="${g}">${g} чел.</button>`).join('');
    $('#budgetChips').innerHTML = bList.map((b) => `<button class="chip" data-budget="${b}">${money(b)}</button>`).join('');
    document.querySelectorAll('.tab')[1].innerHTML = isHoliday()
      ? '🎄 Готовый стол <span class="tab-count" id="menusCount"></span>'
      : '🍽️ Готовые меню <span class="tab-count" id="menusCount"></span>';
    updateControls();
  }

  function renderBootstrap(data) {
    state.bootstrap = data;
    const user = tg?.initDataUnsafe?.user || data.user;
    $('#greeting').textContent = user?.first_name
      ? `${user.first_name}, что приготовить на ваш бюджет?`
      : `Что приготовить на ваш бюджет — ${data.recipes_count || 146} рецептов с фото`;

    const badge = $('#sourceBadge');
    badge.classList.toggle('warn', Boolean(data.price_warning));
    badge.innerHTML = `<span class="dot"></span>${esc(data.price_source_label || 'Каталог приложения')}`;

    $('#storeGrid').innerHTML = data.stores.map((s) => `
      <button class="store-card ${s.id === state.store_id ? 'active' : ''}" data-store="${s.id}">
        <span class="store-emoji" style="background:${s.bg};color:${s.color}">${s.emoji}</span>
        <span>${esc(s.name)}</span>
      </button>`).join('');

    const cats = data.categories || [];
    $('#categoryChips').innerHTML = `<button class="cat-chip active" data-category="all">✨ Все блюда</button>` +
      cats.map((c) => `<button class="cat-chip" data-category="${c.id}">${c.emoji} ${esc(c.name)}</button>`).join('');
    renderPresets();
  }

  function renderCompare(list) {
    const section = $('#compareSection');
    if (!list?.length) { section.hidden = true; return; }
    section.hidden = false;
    const cheapest = Math.min(...list.map((x) => x.cheapest_main || Infinity));
    const stores = state.bootstrap.stores;
    $('#compareSub').textContent = `• ${guestWord(state.guests)}, ${money(state.budget)}`;
    $('#compareRow').innerHTML = list.map((row) => {
      const store = stores.find((s) => s.id === row.store_id);
      const isBest = row.cheapest_main === cheapest;
      return `<div class="compare-item ${isBest ? 'best' : ''}" data-store="${row.store_id}">
        <div class="c-name">${store.emoji} ${esc(store.name)}</div>
        <div class="c-meta">${row.affordable_count} ${plural(row.affordable_count, 'блюдо', 'блюда', 'блюд')} по бюджету</div>
        <div class="c-badge">${isBest ? '★ выгоднее' : `от ${money(row.cheapest_main)}`}</div>
      </div>`;
    }).join('');
  }

  function renderHero(result) {
    const store = state.bootstrap.stores.find((s) => s.id === result.store_id);
    const holiday = isHoliday();
    const warn = result.price_warning
      ? `<div class="hero-warn">⚠️ ${esc(result.price_warning)}</div>` : '';
    const noun = plural(result.affordable_count, 'блюдо', 'блюда', 'блюд');
    $('#hero').innerHTML = `
      <div class="hero-kicker">${holiday ? '🎄 Новогодний стол' : 'Подбор на каждый день'} · ${guestWord(result.guests)} · ${esc(store.name)}</div>
      <div class="hero-main">${result.affordable_count > 0
        ? (holiday && result.menus.length
          ? `Готовый праздничный стол от ${money(result.menus[0].cost)}`
          : `Можно приготовить ${result.affordable_count} ${noun}`)
        : 'Бюджета пока не хватает'}</div>
      <div class="hero-sub">${result.affordable_count > 0
        ? `${result.affordable_count} ${noun} по карману · ${result.menus.length} ${holiday ? 'вариантов стола' : 'готовых меню'} · бюджет ${money(result.budget)}`
        : `Попробуйте увеличить бюджет до ${money(result.cheapest?.cost || result.budget + 500)}`}</div>
      ${warn}`;
    $('#recipesCount').textContent = result.recipes.length;
    $('#menusCount').textContent = result.menus.length;

    const extrasSection = $('#extrasSection');
    if (result.holiday_extras?.length) {
      extrasSection.hidden = false;
      extrasSection.innerHTML = `<div class="extras-title">🍊 Традиции к столу — можно добавить к списку покупок:</div>
        ${result.holiday_extras.map((x) => `
          <button class="extra-pill ${state.extras.has(x.product_id) ? 'selected' : ''}" data-extra="${x.product_id}">
            ${x.emoji} ${esc(x.title)} · ${money(x.cost)} ${state.extras.has(x.product_id) ? '✓' : '+'}
          </button>`).join('')}`;
    } else {
      extrasSection.hidden = true;
    }
  }

  function linesHtml(lines) {
    if (!lines.length) return '<li><span class="left">Без покупок — всё уже дома</span></li>';
    return lines.map((l) => {
      const packsText = l.packs > 1
        ? `<span class="pack-note">купить ${l.packs} × ${l.pack_size} ${l.unit} по ${money(l.pack_price)}</span>`
        : `<span class="pack-note">1 упаковка ${l.pack_size} ${l.unit} · ${money(l.pack_price)}</span>`;
      return `<li>
        <span class="left"><span>${l.emoji}</span><span><b>${esc(l.name)}</b> — ${esc(l.amount_label)}
          ${packsText}</span></span>
        <span class="sum">${money(l.cost)}</span>
      </li>`;
    }).join('');
  }

  function selectedExtras() {
    if (!state.result?.holiday_extras) return [];
    return state.result.holiday_extras.filter((x) => state.extras.has(x.product_id));
  }

  function shoppingText(title, lines, total) {
    const head = `🛒 ${title}\n`;
    const body = lines.map((l) => `• ${l.name} — ${l.amount_label} (${l.packs} уп. × ${money(l.pack_price)}) = ${money(l.cost)}`).join('\n');
    const extras = selectedExtras();
    const extraText = extras.length
      ? `\n\n🎄 Дополнительно к столу:\n${extras.map((x) => `• ${x.title} — ${money(x.cost)}`).join('\n')}\nИтого с этим: ${money(total + extras.reduce((s, x) => s + x.cost, 0))}`
      : '';
    return `${head}${body}\nИтого: ${money(total)}${extraText}`;
  }

  // Чистый список для вставки в приложения Магнита / Пятёрочки:
  // только названия и количество, без цен и служебного текста.
  function storeShoppingText(lines) {
    const items = lines.map((l) => `${l.name} — ${l.amount_label}`);
    const extras = selectedExtras().map((x) => `${x.title} — 1 шт`);
    return [...items, ...extras]
      .sort((a, b) => a.localeCompare(b, 'ru'))
      .join('\n');
  }

  async function copyText(text, message = 'Список покупок скопирован') {
    try {
      await navigator.clipboard.writeText(text);
      toast(message);
    } catch (_) {
      const ta = document.createElement('textarea');
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand('copy');
      ta.remove();
      toast(message);
    }
  }

  function shareText(text) {
    const url = `https://t.me/share/url?text=${encodeURIComponent(text)}`;
    if (tg?.openTelegramLink) tg.openTelegramLink(url);
    else if (navigator.share) navigator.share({ text }).catch(() => {});
    else copyText(text);
  }

  function photoHtml(url, emoji, title) {
    if (!url) return `<div class="photo-fallback">${emoji}</div>`;
    const src = url.replace(/^\//, '');
    return `<img class="card-photo" src="${esc(src)}" alt="${esc(title)}" loading="lazy"
      onerror="this.replaceWith(Object.assign(document.createElement('div'),{className:'photo-fallback',textContent:'${emoji}'}))">`;
  }

  function recipeCard(item) {
    const key = `r:${item.id}`;
    const open = state.openDetails.has(key);
    const badges = [
      `<span class="pill">⏱ ${item.minutes} мин</span>`,
      `<span class="pill">${esc(item.difficulty)}</span>`,
      ...(item.is_holiday ? ['<span class="pill green">🎄 к столу</span>'] : []),
      ...(item.tags.includes('быстро') ? ['<span class="pill green">⚡ быстро</span>'] : []),
      ...(item.tags.includes('вегетарианское') ? ['<span class="pill green">🥬 без мяса</span>'] : []),
    ].join('');
    const pricePill = item.fits
      ? `<span class="pill green">В бюджет · осталось ${money(item.budget_left)}</span>`
      : `<span class="pill amber">Нужно ещё ${money(item.budget_over)}</span>`;
    const details = open ? `
      <div class="details">
        <h4>🛒 Что купить (${guestWord(state.guests)})</h4>
        <ul class="list">${linesHtml(item.lines)}</ul>
        <div class="total-line"><span>Итого в чеке</span><span>${money(item.cost)}</span></div>
        ${item.pantry_cost ? `<div class="hint" style="margin-top:4px">+ ${money(item.pantry_cost)} за базовые продукты дома (не учтены)</div>` : ''}
        <h4 style="margin-top:14px">👨‍🍳 Как готовить</h4>
        <ol class="steps">${item.steps.map((s) => `<li>${esc(s)}</li>`).join('')}</ol>
      </div>` : '';
    return `<article class="card">
      <div class="card-photo-wrap">
        ${photoHtml(item.photo, item.emoji, item.title)}
        <div class="photo-overlay">
          <span class="photo-badge">${item.emoji} ${esc(item.category)}</span>
          <span class="photo-badge rating">★ ${item.rating.toFixed(1)}</span>
        </div>
      </div>
      <div class="card-body">
        <div class="card-top">
          <div class="card-info">
            <h3 class="card-title">${esc(item.title)}</h3>
            <p class="card-desc">${esc(item.description)}</p>
          </div>
          <div class="card-price"><div class="price">${money(item.cost)}</div><div class="per">${money(item.per_guest)} / чел.</div></div>
        </div>
        <div class="card-meta">${badges}</div>
        <div class="savings-row">${pricePill}</div>
        <div class="card-actions">
          <button class="ghost-btn primary" data-action="toggle" data-key="${key}">${open ? 'Скрыть рецепт' : 'Состав и рецепт'}</button>
          <button class="ghost-btn" data-action="copy_store" data-key="${key}">📱 В магазин</button>
          <button class="ghost-btn" data-action="copy" data-key="${key}">🧾 Чек</button>
          <button class="ghost-btn" data-action="share" data-key="${key}">↗</button>
        </div>
      </div>
      ${details}
    </article>`;
  }

  function menuCard(menu) {
    const key = `m:${menu.id}`;
    const open = state.openDetails.has(key);
    const details = open ? `
      <div class="details">
        <h4>🛒 Общий список покупок</h4>
        <ul class="list">${linesHtml(menu.lines)}</ul>
        <div class="total-line"><span>Итого${menu.holiday ? ' за весь стол' : ''}</span><span>${money(menu.cost)}</span></div>
      </div>` : '';
    const savings = menu.savings > 0
      ? `<span class="pill green">Экономия ${money(menu.savings)} на общих продуктах</span>` : '';
    const photos = menu.items.filter((i) => i.photo).slice(0, 3);
    const strip = photos.length
      ? `<div class="menu-photos">${photos.map((i) => `<img class="menu-photo" src="${esc(i.photo.replace(/^\//, ''))}" alt="${esc(i.title)}" loading="lazy">`).join('')}</div>`
      : '';
    return `<article class="card">
      ${strip}
      <div class="card-body">
        <div class="card-top">
          <div class="card-emoji">${menu.holiday ? '🎄' : '🍽️'}</div>
          <div class="card-info">
            <h3 class="card-title">${menu.holiday ? 'Новогодний стол' : 'Меню'} на ${guestWord(state.guests)}</h3>
            <div class="menu-items">${menu.items.map((i) =>
              `<span class="menu-item-tag">${i.emoji} ${esc(i.title)}</span>`).join('')}</div>
          </div>
          <div class="card-price"><div class="price">${money(menu.cost)}</div><div class="per">${money(menu.per_guest)} / чел.</div></div>
        </div>
        <div class="savings-row">
          <span class="pill">⏱ ~${menu.total_minutes} мин</span>
          <span class="pill green">Осталось ${money(menu.left)}</span>
          ${savings}
        </div>
        <div class="card-actions">
          <button class="ghost-btn primary" data-action="toggle" data-key="${key}">${open ? 'Скрыть покупки' : 'Список покупок'}</button>
          <button class="ghost-btn" data-action="copy_store" data-key="${key}">📱 В магазин</button>
          <button class="ghost-btn" data-action="copy" data-key="${key}">🧾 Чек</button>
          <button class="ghost-btn" data-action="share" data-key="${key}">↗</button>
        </div>
      </div>
      ${details}
    </article>`;
  }

  function renderResults() {
    const result = state.result;
    if (!result) return;
    $('#resultsSection').hidden = false;
    renderHero(result);
    document.querySelectorAll('.tab').forEach((t) => t.classList.toggle('active', t.dataset.tab === state.tab));

    if (state.tab === 'recipes') {
      const q = state.dishQuery.trim().toLowerCase();
      const items = result.recipes
        .filter((r) => !q || [r.title, r.description, r.category, ...r.tags,
          ...(r.lines || []).map((l) => l.name)]
          .some((field) => String(field || '').toLowerCase().includes(q)))
        .map((r) => ({
          ...r,
          budget_left: result.budget - r.cost,
          budget_over: r.cost - result.budget,
        }));
      $('#recipesCount').textContent = items.length;
      $('#resultsList').innerHTML = items.length
        ? items.map(recipeCard).join('')
        : `<div class="empty"><div class="emoji">🍽️</div><h3>Ничего не нашлось</h3><p>Снимите часть фильтров или измените запрос.</p></div>`;
    } else {
      $('#resultsList').innerHTML = result.menus.length
        ? result.menus.map(menuCard).join('')
        : `<div class="empty"><div class="emoji">🍽️</div><h3>Меню не укладывается</h3><p>Попробуйте увеличить бюджет или посмотрите отдельные блюда.</p></div>`;
    }
  }

  let recommendSeq = 0;
  async function runRecommend() {
    const seq = ++recommendSeq;
    const btn = $('#cookBtn');
    btn.disabled = true;
    btn.textContent = 'Подбираем…';
    try {
      const data = await api('/api/recommend', {
        method: 'POST',
        body: JSON.stringify({
          guests: state.guests,
          store_id: state.store_id,
          budget: state.budget,
          include_pantry: state.include_pantry,
          filters: state.filters,
        }),
      });
      if (seq !== recommendSeq) return;
      state.result = data;
      state.openDetails.clear();
      renderCompare(data.compare_stores);
      renderResults();
      haptic('success');
      $('#resultsSection').scrollIntoView({ behavior: 'smooth', block: 'start' });
    } catch (err) {
      toast(err.message);
    } finally {
      btn.disabled = false;
      updateControls();
    }
  }

  function getPayload(key) {
    const [kind, id] = key.split(':', 2);
    if (kind === 'r') {
      const item = state.result.recipes.find((r) => r.id === id);
      return { title: item.title, lines: item.lines, total: item.cost, steps: item.steps };
    }
    const menu = state.result.menus.find((m) => m.id === id);
    return {
      title: `${menu.holiday ? 'Новогодний стол' : 'Меню'}: ${menu.items.map((i) => i.title).join(' + ')}`,
      lines: menu.lines,
      total: menu.cost,
    };
  }

  function currentTheme() {
    if (document.body.classList.contains('festive')) return 'festive';
    if (document.body.classList.contains('dark')) return 'dark';
    return 'light';
  }

  function setTheme(theme) {
    document.body.classList.remove('festive', 'dark', 'light');
    document.body.classList.add(theme);
    localStorage.setItem('theme', theme);
    // Совместимость со старым ключом оформления.
    localStorage.setItem('festive', theme === 'festive' ? '1' : '0');
    document.querySelectorAll('.theme-btn').forEach((btn) => {
      btn.classList.toggle('active', btn.dataset.theme === theme);
    });
  }

  function renderSheet() {
    const data = state.bootstrap;
    const theme = currentTheme();
    const themes = [
      { id: 'light', ico: '☀️', label: 'Светлая' },
      { id: 'dark', ico: '🌙', label: 'Тёмная' },
      { id: 'festive', ico: '🎄', label: 'Новогодняя' },
    ];
    const info = `
      <div class="info-box">
        <b>Источник цен:</b> ${esc(data.price_source_label)}<br>
        ${data.price_source === 'api'
          ? 'Цены подтягиваются из подключённого API.'
          : 'Прямого публичного API у Магнита и Пятёрочки нет (нужен партнёрский договор). Можно редактировать цены вручную, импортировать прайс ниже или подключить свой фид в <code>config.json</code>.'}
        ${data.price_warning ? `<br><br>⚠️ ${esc(data.price_warning)}` : ''}
      </div>
      <div class="field-head" style="margin-bottom:8px"><label>Оформление</label><span class="hint">выбор сохраняется</span></div>
      <div class="theme-picker">
        ${themes.map((t) => `<button class="theme-btn ${t.id === theme ? 'active' : ''}" data-theme="${t.id}">
          <span class="theme-ico">${t.ico}</span><span>${t.label}</span>
        </button>`).join('')}
      </div>
      <div class="hint" style="margin:-6px 0 14px">В новогодней теме проведьте пальцем по снегу — он сметётся ✨</div>
      <div class="price-import">
        <b style="font-size:13px">📊 Цены из Магнита / Пятёрочки</b>
        <div class="hint">Официального доступа к ценам этих приложений нет. Вставьте JSON с актуальными ценами — они сразу применятся к чеку:</div>
        <textarea id="priceImportText" spellcheck="false" placeholder='{"magnit": {"potato": 69, "milk": 105}, "pyaterochka": {"potato": 72}}'></textarea>
        <div class="sheet-actions" style="margin-top:8px">
          <button class="ghost-btn primary" id="importPrices">Импортировать цены</button>
        </div>
      </div>`;
    const storeTabs = `<div class="price-store-tabs">
      ${data.stores.map((s) => `<button class="chip ${s.id === state.editStore ? 'active' : ''}" data-edit-store="${s.id}">${s.emoji} ${esc(s.name)}</button>`).join('')}
    </div>`;
    const query = state.search.trim().toLowerCase();
    const products = data.products.filter((p) =>
      p.name.toLowerCase().includes(query) || p.category.toLowerCase().includes(query));
    const prices = data.prices[state.editStore] || {};
    const rows = products.slice(0, 80).map((p) => `
      <div class="price-row">
        <div><div class="p-name">${p.emoji} ${esc(p.name)}</div>
          <div class="p-pack">${p.pack_size} ${p.unit} · ${esc(p.category)}</div></div>
        <input type="number" min="1" step="1" value="${prices[p.id]}" data-price-product="${p.id}">
      </div>`).join('');
    $('#sheetBody').innerHTML = `${info}
      <input class="price-search" id="priceSearch" placeholder="Поиск продукта…" value="${esc(state.search)}">
      ${storeTabs}
      <div>${rows || '<div class="hint">Ничего не найдено</div>'}</div>
      <div class="sheet-actions">
        <button class="ghost-btn" id="resetPrices">Сбросить правки</button>
        <button class="ghost-btn" id="refreshPrices">Обновить из API</button>
      </div>`;
  }

  function openSheet() {
    $('#sheetBackdrop').hidden = false;
    renderSheet();
    tg?.BackButton?.show?.();
  }
  function closeSheet() {
    $('#sheetBackdrop').hidden = true;
    tg?.BackButton?.hide?.();
  }

  // === События ===
  $('#guestsMinus').addEventListener('click', () => { state.guests = Math.max(1, state.guests - 1); updateControls(); haptic(); });
  $('#guestsPlus').addEventListener('click', () => { state.guests = Math.min(20, state.guests + 1); updateControls(); haptic(); });
  $('#guestsRange').addEventListener('input', (e) => { state.guests = Number(e.target.value); updateControls(); });
  $('#guestPresets').addEventListener('click', (e) => {
    const btn = e.target.closest('[data-guests]');
    if (!btn) return;
    state.guests = Number(btn.dataset.guests);
    updateControls(); haptic();
  });
  $('#budgetInput').addEventListener('input', (e) => {
    const v = Math.max(50, Math.min(100000, Number(e.target.value) || 0));
    state.budget = v;
    $('#perGuestHint').textContent = `${money(v / state.guests)} / чел.`;
    document.querySelectorAll('.chip').forEach((el) => el.classList.toggle('active', Number(el.dataset.budget) === v));
  });
  $('#budgetChips').addEventListener('click', (e) => {
    const btn = e.target.closest('[data-budget]');
    if (!btn) return;
    state.budget = Number(btn.dataset.budget);
    updateControls(); haptic();
  });
  $('#storeGrid').addEventListener('click', (e) => {
    const btn = e.target.closest('[data-store]');
    if (!btn) return;
    state.store_id = btn.dataset.store;
    updateControls(); haptic();
  });
  $('#compareRow').addEventListener('click', (e) => {
    const item = e.target.closest('[data-store]');
    if (!item) return;
    state.store_id = item.dataset.store;
    updateControls();
    toast('Магазин изменён — пересчитайте подбор');
    haptic();
  });
  document.querySelectorAll('.filter-chip').forEach((chip) => {
    chip.addEventListener('click', () => {
      const key = chip.dataset.filter;
      state.filters[key] = !state.filters[key];
      if (key === 'holiday') {
        state.tab = state.filters.holiday ? 'menus' : 'recipes';
        state.extras.clear();
        if (state.filters.holiday && state.budget < 3000) state.budget = 5000;
        if (!state.filters.holiday && state.budget > 5000) state.budget = 1500;
        renderPresets();
      }
      updateControls();
      haptic();
      if (state.result) runRecommend();
    });
  });
  $('#categoryChips').addEventListener('click', (e) => {
    const chip = e.target.closest('[data-category]');
    if (!chip) return;
    state.filters.category = chip.dataset.category;
    state.tab = 'recipes';
    updateControls();
    haptic();
    if (state.result) runRecommend();
  });
  $('#dishSearch').addEventListener('input', (e) => {
    state.dishQuery = e.target.value;
    state.tab = 'recipes';
    if (state.result) renderResults();
  });
  $('#pantryToggle').addEventListener('change', (e) => { state.include_pantry = e.target.checked; });
  $('#cookBtn').addEventListener('click', runRecommend);
  $('#resultTabs').addEventListener('click', (e) => {
    const tab = e.target.closest('[data-tab]');
    if (!tab) return;
    state.tab = tab.dataset.tab;
    renderResults();
    haptic();
  });
  $('#extrasSection').addEventListener('click', (e) => {
    const btn = e.target.closest('[data-extra]');
    if (!btn) return;
    const id = btn.dataset.extra;
    if (state.extras.has(id)) state.extras.delete(id);
    else state.extras.add(id);
    renderHero(state.result);
    haptic();
  });
  $('#resultsList').addEventListener('click', (e) => {
    const btn = e.target.closest('[data-action]');
    if (!btn) return;
    const { action, key } = btn.dataset;
    if (action === 'toggle') {
      if (state.openDetails.has(key)) state.openDetails.delete(key);
      else state.openDetails.add(key);
      renderResults();
      haptic();
      return;
    }
    const payload = getPayload(key);
    if (action === 'copy_store') {
      copyText(storeShoppingText(payload.lines), 'Список для магазина скопирован — вставьте в приложение');
      return;
    }
    const text = shoppingText(payload.title, payload.lines, payload.total);
    if (action === 'copy') copyText(text);
    if (action === 'share') shareText(text);
  });

  $('#settingsBtn').addEventListener('click', openSheet);
  $('#footerPricesBtn').addEventListener('click', openSheet);
  $('#closeSheet').addEventListener('click', closeSheet);
  $('#sheetBackdrop').addEventListener('click', (e) => {
    if (e.target === $('#sheetBackdrop')) closeSheet();
  });
  tg?.BackButton?.onClick?.(() => { if (!$('#sheetBackdrop').hidden) closeSheet(); });

  $('#sheetBody').addEventListener('click', async (e) => {
    const themeBtn = e.target.closest('[data-theme]');
    if (themeBtn) {
      setTheme(themeBtn.dataset.theme);
      haptic();
      return;
    }
    if (e.target.id === 'importPrices') {
      const raw = ($('#priceImportText')?.value || '').trim();
      if (!raw) { toast('Вставьте JSON с ценами'); return; }
      try {
        const payload = JSON.parse(raw);
        const data = await api('/api/prices/import', {
          method: 'POST',
          body: JSON.stringify({ prices: payload }),
        });
        state.bootstrap.prices = data.prices;
        state.bootstrap.price_source_label = data.price_source_label;
        $('#sourceBadge').innerHTML = `<span class="dot"></span>${esc(data.price_source_label)}`;
        $('#priceImportText').value = '';
        toast(`Импортировано цен: ${data.count}. Пересчитайте подбор`);
        if (state.result) runRecommend();
      } catch (err) {
        toast(`Не удалось импортировать: ${err.message}`);
      }
      return;
    }
    // Остальные клики по настройкам обрабатываются ниже.
  });
  $('#sheetBody').addEventListener('input', async (e) => {
    if (e.target.id === 'priceSearch') {
      state.search = e.target.value;
      const pos = e.target.selectionStart;
      renderSheet();
      const input = $('#priceSearch');
      input?.focus();
      input?.setSelectionRange(pos, pos);
      return;
    }
    const pid = e.target.dataset?.priceProduct;
    if (!pid) return;
    const price = Number(e.target.value);
    if (!(price > 0)) return;
    try {
      const data = await api('/api/prices', {
        method: 'PUT',
        body: JSON.stringify({ store_id: state.editStore, product_id: pid, price }),
      });
      state.bootstrap.prices = data.prices;
      state.bootstrap.price_source_label = 'Каталог + ваши цены';
      $('#sourceBadge').innerHTML = '<span class="dot"></span>Каталог + ваши цены';
      toast('Цена сохранена');
    } catch (err) {
      toast(err.message);
    }
  });
  $('#sheetBody').addEventListener('click', async (e) => {
    const tab = e.target.closest('[data-edit-store]');
    if (tab) { state.editStore = tab.dataset.editStore; renderSheet(); return; }
    if (e.target.id === 'resetPrices') {
      const data = await api('/api/prices/reset', { method: 'POST', body: '{}' });
      state.bootstrap.prices = data.prices;
      state.bootstrap.price_source_label = 'Каталог приложения';
      renderSheet();
      toast('Правки сброшены');
    }
    if (e.target.id === 'refreshPrices') {
      try {
        const data = await api('/api/prices/refresh', { method: 'POST', body: '{}' });
        state.bootstrap.prices = data.prices;
        state.bootstrap.price_source_label = data.price_source_label;
        state.bootstrap.price_warning = data.price_warning;
        renderSheet();
        toast(data.price_warning || 'Цены обновлены');
      } catch (err) { toast(err.message); }
    }
  });

  async function init() {
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme && ['light', 'dark', 'festive'].includes(savedTheme)) {
      setTheme(savedTheme);
    } else if (localStorage.getItem('festive') === '0') {
      setTheme('light');
    }
    initSnow();
    initGarland();
    try {
      await window.PovareskaEngine.load();
      const data = await api('/api/bootstrap');
      renderBootstrap(data);
      await runRecommend();
    } catch (err) {
      $('#sourceBadge').textContent = `Ошибка: ${err.message}`;
      toast(err.message);
    }
  }
  init();
})();
