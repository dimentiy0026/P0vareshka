(() => {
  const tg = window.Telegram?.WebApp;
  if (tg) {
    tg.ready();
    tg.expand();
    try { tg.setHeaderColor?.('#0b221b'); } catch (_) {}
    try { tg.setBackgroundColor?.('#0a1c17'); } catch (_) {}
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
    guide: null,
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

  // Иконки в разметке (вместо эмодзи).
  $('#brandMark').innerHTML = Icon('bowl', 22);
  $('#themeBtn').innerHTML = Icon('palette', 19);
  $('#settingsBtn').innerHTML = Icon('settings', 19);
  $('#guestsMinus').innerHTML = Icon('minus', 18);
  $('#guestsPlus').innerHTML = Icon('plus', 18);
  $('#closeSheet').innerHTML = Icon('close', 18);
  $('#closeTheme').innerHTML = Icon('close', 18);
  $('#closeDish').innerHTML = Icon('close', 18);
  $('#closeGuide').innerHTML = Icon('close', 18);
  $('#searchToggle').innerHTML = Icon('search', 18);
  $('#guestsLabel').innerHTML = Icon('users', 15) + '<span>Гости</span><span class="hint" id="guestHint"></span>';
  $('#budgetLabel').innerHTML = Icon('wallet', 15) + '<span>Бюджет</span><span class="hint" id="perGuestHint"></span>';
  $('#storeLabel').innerHTML = Icon('store', 15) + '<span>Магазин</span>';
  $('#compareHead').innerHTML = Icon('chart', 15) + '<span>Где выгоднее купить</span><span id="compareSub"></span>';
  $('#pantryLabel').textContent = 'Учитывать продукты дома';
  document.querySelector('[data-nav="top"]').innerHTML = Icon('bowl', 17) + '<span>Главная</span>';
  document.querySelector('[data-nav="results"]').innerHTML = Icon('sparkles', 17) + '<span>Блюда</span>';
  document.querySelector('[data-nav="settings"]').innerHTML = Icon('settings', 17) + '<span>Настройки</span>';

  // === Снег: большие кучи, сметение пальцем и «завал» при встряхивании ===
  function initSnow() {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const canvas = $('#snowCanvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let w = 0, h = 0, flakes = [], clumps = [], puffs = [], trails = [];
    let sweptCount = 0, stormActive = false, badge = null;

    const makeFlake = (aboveScreen = false) => ({
      x: Math.random() * w,
      y: aboveScreen ? -8 - Math.random() * 90 : Math.random() * h,
      r: 2 + Math.random() * 3,
      speed: 0.35 + Math.random() * 1.05,
      drift: (Math.random() - 0.5) * 0.5,
      sway: Math.random() * Math.PI * 2,
      swaySpeed: 0.008 + Math.random() * 0.015,
      alpha: 0.6 + Math.random() * 0.4,
    });

    const makeClump = (x, y, r) => {
      const radius = r || (16 + Math.random() * 22);
      const bumps = Array.from({ length: 6 }, (_, i) => {
        const a = (i / 6) * Math.PI * 2 + Math.random() * 0.4;
        return { dx: Math.cos(a) * radius * 0.45, dy: Math.sin(a) * radius * 0.35, r: radius * (0.45 + Math.random() * 0.3) };
      });
      return { x, y, r: radius, bumps, alpha: 0.9 + Math.random() * 0.1, phase: Math.random() * 6 };
    };

    const drawClump = (c) => {
      ctx.save();
      ctx.globalAlpha = c.alpha;
      // Мягкая тень под кучей.
      ctx.beginPath();
      ctx.ellipse(c.x, c.y + c.r * 0.55, c.r * 1.15, c.r * 0.35, 0, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(120, 155, 210, 0.28)';
      ctx.fill();
      // Пушистый ореол.
      ctx.beginPath();
      ctx.arc(c.x, c.y, c.r * 1.3, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(220, 235, 255, 0.22)';
      ctx.fill();
      // Основная куча из нескольких «комочков» вязаного снега.
      for (const b of c.bumps) {
        ctx.beginPath();
        ctx.arc(c.x + b.dx, c.y + b.dy, b.r, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(244, 249, 255, 0.95)';
        ctx.fill();
      }
      ctx.beginPath();
      ctx.arc(c.x, c.y - c.r * 0.1, c.r * 0.7, 0, Math.PI * 2);
      ctx.fillStyle = '#ffffff';
      ctx.fill();
      // Нить-петелька на снежке для общего вязального стиля.
      ctx.beginPath();
      ctx.arc(c.x - c.r * 0.25, c.y - c.r * 0.3, c.r * 0.16, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(205, 225, 255, 0.7)';
      ctx.fill();
      ctx.restore();
    };

    const puffBurst = (x, y, r, count) => {
      for (let k = 0; k < count; k++) {
        puffs.push({
          x: x + (Math.random() - 0.5) * r,
          y: y + (Math.random() - 0.5) * r,
          r: Math.max(2, r * (0.18 + Math.random() * 0.25)),
          life: 1,
        });
      }
    };

    const updateBadge = () => {
      if (!stormActive) { if (badge) badge.hidden = true; return; }
      if (!badge) {
        badge = document.createElement('div');
        badge.id = 'snowCounter';
        document.body.appendChild(badge);
      }
      badge.hidden = false;
      badge.textContent = `❄️ Стряхните снег: ${clumps.length} куч`;
    };

    const snowStorm = () => {
      if (!document.body.classList.contains('festive')) return;
      const cols = Math.max(3, Math.round(w / 95));
      const rows = Math.max(5, Math.round(h / 95));
      clumps = [];
      for (let iy = 0; iy < rows; iy++) {
        for (let ix = 0; ix < cols; ix++) {
          const x = (ix + 0.5) * (w / cols) + (Math.random() - 0.5) * 45;
          const y = (iy + 0.5) * (h / rows) + (Math.random() - 0.5) * 45;
          clumps.push(makeClump(x, y, 20 + Math.random() * 20));
        }
      }
      flakes = Array.from({ length: Math.min(160, Math.round(w / 5)) }, () => makeFlake());
      stormActive = true;
      updateBadge();
      toast('Экран засыпало снегом! Проведите пальцем, чтобы стряхнуть ❄️');
    };

    const resize = () => {
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      w = window.innerWidth;
      h = window.innerHeight;
      canvas.width = w * dpr;
      canvas.height = h * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      flakes = Array.from({ length: Math.min(95, Math.max(35, Math.round(w / 11))) }, () => makeFlake());
      clumps = Array.from({ length: 12 }, (_, i) => makeClump(
        Math.random() * w,
        h * (0.2 + Math.random() * 0.85),
        18 + Math.random() * 20,
      ));
      puffs = [];
      trails = [];
    };
    resize();
    window.addEventListener('resize', resize);

    const distanceToSegment = (x1, y1, x2, y2, px, py) => {
      const dx = x2 - x1, dy = y2 - y1;
      const lenSq = dx * dx + dy * dy;
      if (lenSq === 0) return Math.hypot(px - x1, py - y1);
      const t = Math.max(0, Math.min(1, ((px - x1) * dx + (py - y1) * dy) / lenSq));
      return Math.hypot(x1 + t * dx - px, y1 + t * dy - py);
    };

    // Слушаем на window: кнопки и карточки остаются кликабельными.
    const sweep = (x1, y1, x2, y2) => {
      trails.push({ x1, y1, x2, y2, life: 1 });
      if (trails.length > 45) trails.shift();
      for (const f of flakes) {
        if (distanceToSegment(x1, y1, x2, y2, f.x, f.y) < 28) {
          puffBurst(f.x, f.y, f.r * 3, 2);
          Object.assign(f, makeFlake(true));
          sweptCount++;
        }
      }
      const before = clumps.length;
      clumps = clumps.filter((c) => {
        if (distanceToSegment(x1, y1, x2, y2, c.x, c.y) < c.r + 22) {
          puffBurst(c.x, c.y, c.r * 1.6, 9);
          sweptCount++;
          return false;
        }
        return true;
      });
      if (stormActive) {
        if (clumps.length !== before) updateBadge();
        if (!clumps.length) {
          stormActive = false;
          updateBadge();
          toast('Весь снег стряхнут — экран чист ✨');
        }
      }
    };

    // Встряхивание телефона засыпает весь экран снегом.
    let lastAcc = null, lastShake = 0;
    window.addEventListener('devicemotion', (e) => {
      const a = e.accelerationIncludingGravity;
      if (!a || a.x == null) return;
      const now = Date.now();
      if (now - lastShake < 3500) return;
      const mag = Math.hypot(a.x || 0, a.y || 0, a.z || 0);
      if (lastAcc !== null && Math.abs(mag - lastAcc) > 17) {
        lastShake = now;
        snowStorm();
      }
      lastAcc = mag;
    }, { passive: true });

    window.__povareskaSnow = {
      swept: () => sweptCount, clumps: () => clumps.length,
      storm: snowStorm, requestMotion: () => {
        if (typeof DeviceMotionEvent !== 'undefined' && typeof DeviceMotionEvent.requestPermission === 'function') {
          return DeviceMotionEvent.requestPermission();
        }
        return Promise.resolve('granted');
      },
    };

    let mouseDown = false, lastX = 0, lastY = 0;
    window.addEventListener('pointerdown', (e) => {
      if (e.pointerType === 'touch') return;
      mouseDown = true; lastX = e.clientX; lastY = e.clientY;
    }, { passive: true });
    window.addEventListener('pointermove', (e) => {
      if (e.pointerType === 'touch' || !mouseDown) return;
      sweep(lastX, lastY, e.clientX, e.clientY);
      lastX = e.clientX; lastY = e.clientY;
    }, { passive: true });
    window.addEventListener('pointerup', () => { mouseDown = false; }, { passive: true });
    window.addEventListener('pointercancel', () => { mouseDown = false; }, { passive: true });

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
        trails = trails.filter((t) => t.life > 0);
        ctx.lineCap = 'round';
        for (const t of trails) {
          t.life -= 0.025;
          ctx.beginPath();
          ctx.moveTo(t.x1, t.y1); ctx.lineTo(t.x2, t.y2);
          ctx.lineWidth = 52;
          ctx.strokeStyle = `rgba(10, 22, 44, ${t.life * 0.32})`;
          ctx.stroke();
          ctx.beginPath();
          ctx.moveTo(t.x1, t.y1); ctx.lineTo(t.x2, t.y2);
          ctx.lineWidth = 2;
          ctx.setLineDash([4, 5]);
          ctx.strokeStyle = `rgba(246, 196, 83, ${t.life * 0.55})`;
          ctx.stroke();
          ctx.setLineDash([]);
        }
        for (const c of clumps) {
          c.phase += 0.01;
          drawClump(c);
        }
        for (const f of flakes) {
          f.y += f.speed;
          f.sway += f.swaySpeed;
          f.x += f.drift + Math.sin(f.sway) * 0.45;
          if (f.y > h + 6) Object.assign(f, makeFlake(true));
          if (f.x > w + 6) f.x = -6;
          if (f.x < -6) f.x = w + 6;
          ctx.beginPath();
          ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2);
          ctx.fillStyle = `rgba(248, 250, 255, ${f.alpha})`;
          ctx.fill();
        }
        puffs = puffs.filter((p) => p.life > 0);
        for (const p of puffs) {
          p.life -= 0.045;
          p.x += 0.6; p.y -= 0.4;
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
    $('#cookBtn').innerHTML = Icon('sparkles', 18) + (isHoliday() ? 'Подобрать новогодний стол' : 'Подобрать блюда');
    document.querySelectorAll('.store-card').forEach((el) => {
      el.classList.toggle('active', el.dataset.store === state.store_id);
    });
    document.querySelectorAll('.compare-item').forEach((el) => {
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
    const noun = plural(result.affordable_count, 'блюдо', 'блюда', 'блюд');
    const featured = result.recipes.find((r) => r.fits && r.photo) || result.recipes[0];
    const warn = result.price_warning
      ? `<div class="hero-warn">${Icon('info', 14)} ${esc(result.price_warning)}</div>` : '';
    $('#hero').innerHTML = `
      <div class="feature-photo">${featured ? photoHtml(featured.photo, featured.emoji, featured.title) : ''}</div>
      <div class="feature-ticket">
        <div class="feature-kicker">${holiday ? 'Новогодний стол' : 'Подбор на каждый день'} · ${esc(store.name)}</div>
        <div class="feature-title">${result.affordable_count > 0
          ? `${money(result.budget)} на ${guestWord(result.guests)}`
          : 'Бюджета пока не хватает'}</div>
        <div class="feature-sub">${result.affordable_count > 0
          ? `Например, «${esc(featured?.title || '')}» — всё считаем целыми упаковками`
          : `Попробуйте увеличить бюджет до ${money(result.cheapest?.cost || result.budget + 500)}`}</div>
        <div class="feature-row">
          <button class="feature-cta" id="featureCta">${Icon('arrowRight', 16)} Смотреть ${result.affordable_count} ${noun}</button>
          <span class="feature-stat">${guestWord(result.guests)} · ${esc(store.name)}</span>
        </div>
        ${warn}
      </div>`;
    $('#featureCta')?.addEventListener('click', () => {
      $('#resultsSection')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
    $('#recipesCount').textContent = result.recipes.length;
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

  function shoppingText(title, lines, total) {
    const head = `🛒 ${title}\n`;
    const body = lines.map((l) => `• ${l.name} — ${l.amount_label} (${l.packs} уп. × ${money(l.pack_price)}) = ${money(l.cost)}`).join('\n');
    return `${head}${body}\nИтого: ${money(total)}`;
  }

  // Чистый список для вставки в приложения Магнита / Пятёрочки:
  // только названия и количество, без цен и служебного текста.
  function storeShoppingText(lines) {
    return lines.map((l) => `${l.name} — ${l.amount_label}`)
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

  // === Режим «по одному»: копируем продукт и открываем его поиск в магазине ===
  const STORE_SEARCH = {
    magnit: 'https://magnit.ru/search/?q=',
    pyaterochka: 'https://pyaterochka.ru/search/?q=',
    lenta: 'https://lenta.com/search/?q=',
    vkusvill: 'https://vkusvill.ru/search/?q=',
  };

  function openGuide(title, lines) {
    const items = lines.map((l) => ({ name: l.name, label: l.amount_label }))
      .sort((a, b) => a.name.localeCompare(b.name, 'ru'));
    if (!items.length) { toast('Список покупок пуст'); return; }
    state.guide = { title, items, index: 0, done: new Set() };
    $('#guideBackdrop').hidden = false;
    renderGuide();
    haptic();
  }

  function closeGuide() {
    state.guide = null;
    $('#guideBackdrop').hidden = true;
  }

  function renderGuide() {
    const g = state.guide;
    if (!g) return;
    const store = state.bootstrap.stores.find((s) => s.id === state.store_id);
    const item = g.items[g.index];
    const finished = g.index >= g.items.length;
    const remaining = g.items.length - g.done.size;
    $('#guideBody').innerHTML = `
      <div class="info-box">
        <b>${esc(store.name)}</b> · ${esc(g.title)}<br>
        Осталось продуктов: <b>${remaining}</b> из ${g.items.length}.
        Нажимайте «Скопировать и найти» — название скопируется и откроется поиск в магазине.
        Добавьте товар в корзину, затем нажмите «Дальше».
      </div>
      ${finished ? `
        <div class="empty"><div class="emoji">✅</div><h3>Все продукты пройдены</h3>
          <p>Проверьте корзину в приложении магазина.</p></div>
        <div class="sheet-actions">
          <button class="ghost-btn primary" id="guideCopyAll">Скопировать весь список</button>
          <button class="ghost-btn" id="guideRestart">Начать заново</button>
        </div>` : `
        <div class="guide-current">
          <div class="guide-step">Продукт ${g.index + 1} из ${g.items.length}</div>
          <div class="guide-name">${esc(item.name)}</div>
          <div class="guide-amount">Нужно: ${esc(item.label)}</div>
        </div>
        <div class="sheet-actions">
          <button class="ghost-btn primary" id="guideSearch">🔍 Скопировать и найти</button>
          <button class="ghost-btn" id="guideSkip">Пропустить</button>
        </div>
        <div class="sheet-actions">
          <button class="ghost-btn" id="guideNext">✅ Добавлено, дальше</button>
        </div>
        <div class="guide-list">
          ${g.items.map((it, i) => `<div class="guide-row ${g.done.has(i) ? 'done' : ''} ${i === g.index ? 'now' : ''}">
            <span>${esc(it.name)} — ${esc(it.label)}</span>${g.done.has(i) ? '✓' : ''}
          </div>`).join('')}
        </div>`}`;
  }

  function guideAdvance() {
    const g = state.guide;
    if (!g) return;
    g.done.add(g.index);
    g.index++;
    renderGuide();
    haptic();
  }

  const photoSrc = (url) => (window.PovareskaPhotos && url && window.PovareskaPhotos[url]) || (url ? url.replace(/^\//, '') : '');

  function photoHtml(url, emoji, title) {
    if (!url) return `<div class="photo-fallback">${emoji}</div>`;
    const src = photoSrc(url);
    return `<img class="card-photo" src="${esc(src)}" alt="${esc(title)}" loading="lazy"
      onerror="this.replaceWith(Object.assign(document.createElement('div'),{className:'photo-fallback',textContent:'${emoji}'}))">`;
  }

  function recipeCard(item) {
    const key = `r:${item.id}`;
    return `<article class="card dish-card">
      <button class="dish-thumb" data-action="open" data-key="${key}" aria-label="${esc(item.title)}">
        ${photoHtml(item.photo, item.emoji, item.title)}
        <span class="dish-thumb-tag">${esc(item.category)}</span>
      </button>
      <div class="dish-body">
        <div class="dish-head">
          <div class="dish-title-wrap">
            <h3 class="card-title">${esc(item.title)}</h3>
            <div class="dish-meta">
              ${Icon('clock', 13)} ${item.minutes} мин
              <span class="dot-sep">·</span> ${Icon('star', 13)} ${item.rating.toFixed(1)}
              ${item.is_holiday ? '<span class="tag-mini">к столу</span>' : ''}
            </div>
          </div>
          <div class="dish-price">
            <div class="price">${money(item.cost)}</div>
            <span class="pill ${item.fits ? 'green' : 'amber'}">${item.fits ? 'в бюджет' : '+' + money(item.budget_over)}</span>
          </div>
        </div>
        <div class="dish-actions">
          <button class="btn-open" data-action="open" data-key="${key}">${Icon('recipe', 15)} Подробнее</button>
          <button class="btn-icon" data-action="copy_store" data-key="${key}" title="Список для магазина">${Icon('cart', 17)}</button>
          <button class="btn-icon" data-action="share" data-key="${key}" title="Поделиться">${Icon('share', 17)}</button>
        </div>
      </div>
    </article>`;
  }

  function openDish(key) {
    state.dishKey = key;
    const item = state.result?.recipes.find((r) => r.id === key.slice(2));
    if (!item) return;
    $('#dishSheetTitle').textContent = item.title;
    $('#dishBody').innerHTML = `
      <div class="dish-hero-photo">${photoHtml(item.photo, item.emoji, item.title)}</div>
      <div class="dish-sheet-head">
        <div>
          <div class="dish-meta">${Icon('clock', 14)} ${item.minutes} мин · ${Icon('star', 14)} ${item.rating.toFixed(1)} · ${esc(item.difficulty)}</div>
          <p class="dish-sheet-desc">${esc(item.description)}</p>
        </div>
        <div class="dish-price big"><div class="price">${money(item.cost)}</div><span class="pill ${item.fits ? 'green' : 'amber'}">${item.fits ? 'в бюджет' : '+' + money(item.budget_over)}</span></div>
      </div>
      <div class="sheet-actions">
        <button class="ghost-btn primary" data-dish="guide">${Icon('arrowRight', 16)} В магазин по одному</button>
        <button class="ghost-btn" data-dish="copy_store">${Icon('cart', 16)} Скопировать список</button>
      </div>
      <div class="sheet-actions">
        <button class="ghost-btn" data-dish="copy">${Icon('copy', 15)} Чек с ценами</button>
        <button class="ghost-btn" data-dish="share">${Icon('share', 15)} Поделиться</button>
      </div>
      <h4 class="section-head">${Icon('cart', 16)} Что купить на ${guestWord(state.guests)}</h4>
      <ul class="list">${linesHtml(item.lines)}</ul>
      <div class="total-line"><span>Итого в чеке</span><span>${money(item.cost)}</span></div>
      ${item.pantry_cost ? `<div class="hint" style="margin-top:6px">+ ${money(item.pantry_cost)} за базовые продукты дома (не учтены)</div>` : ''}
      <h4 class="section-head">${Icon('recipe', 16)} Подробная инструкция</h4>
      <div class="instructions">
        <div class="instr-block"><b>Продукты на ${guestWord(state.guests)}</b>
          <p>${item.lines.map((l) => `${esc(l.name)} — ${esc(l.amount_label)}`).join(' · ')}</p></div>
        ${(item.detailed_steps || []).map((b) => `<div class="instr-block"><b>${esc(b.title)}</b><p>${esc(b.text)}</p></div>`).join('')}
      </div>`;
    $('#dishBackdrop').hidden = false;
    haptic();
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
      ? `<div class="menu-photos">${photos.map((i) => `<img class="menu-photo" src="${esc(photoSrc(i.photo))}" alt="${esc(i.title)}" loading="lazy">`).join('')}</div>`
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
          <button class="ghost-btn" data-action="guide" data-key="${key}">➡️ По одному</button>
          <button class="ghost-btn" data-action="copy" data-key="${key}">🧾 Чек</button>
          <button class="ghost-btn" data-action="share" data-key="${key}">↗</button>
        </div>
      </div>
      ${details}
    </article>`;
  }

  // === Нативные рекламные слоты ===
  function adHtml(slotName) {
    const ads = window.PovareskaAds;
    if (!ads || !ads.enabled) return '';
    const ad = ads.slots?.[slotName];
    if (!ad) return '';
    ads.onImpression?.(slotName, ad);
    return `<aside class="ad-card" data-ad="${slotName}">
      <div class="ad-top"><span class="ad-label">Реклама</span><span class="ad-brand">${esc(ad.brand)}</span></div>
      <div class="ad-title">${esc(ad.title)}</div>
      <div class="ad-text">${esc(ad.text)}</div>
      <button class="ad-cta" data-ad-click="${slotName}">${esc(ad.cta)} ${Icon('arrowRight', 14)}</button>
    </aside>`;
  }

  function renderAds() {
    $('#adTop').innerHTML = adHtml('top');
    $('#adBottom').innerHTML = adHtml('bottom');
  }

  function renderResults() {
    const result = state.result;
    if (!result) return;
    $('#resultsSection').hidden = false;
    renderHero(result);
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
    if (!items.length) {
      $('#resultsList').innerHTML = `<div class="empty">${Icon('search', 32)}<h3>Ничего не нашлось</h3><p>Снимите часть фильтров или измените запрос.</p></div>`;
      return;
    }
    const cards = items.map((it, idx) => recipeCard(it) + (idx === 3 ? adHtml('feed') : ''));
    $('#resultsList').innerHTML = cards.join('');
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
    for (const name of ['festive', 'dark']) {
      if (document.body.classList.contains(name)) return name;
    }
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
    const info = `
      <div class="info-box">
        <b>Источник цен:</b> ${esc(data.price_source_label)}<br>
        ${data.price_source === 'api'
          ? 'Цены подтягиваются из подключённого API.'
          : 'Прямого публичного API у Магнита и Пятёрочки нет (нужен партнёрский договор). Можно редактировать цены вручную, импортировать прайс ниже или подключить свой фид в <code>config.json</code>.'}
        ${data.price_warning ? `<br><br>⚠️ ${esc(data.price_warning)}` : ''}
      </div>
      <div class="price-import">
        <b style="font-size:13px">📊 Цены из Магнита / Пятёрочки</b>
        <div class="hint">Официального доступа к ценам этих приложений нет. Вставьте JSON с актуальными ценами — они сразу применятся к чеку:</div>
        <textarea id="priceImportText" spellcheck="false" placeholder='{"magnit": {"potato": 69, "milk": 105}, "pyaterochka": {"potato": 72}}'></textarea>
        <div class="sheet-actions" style="margin-top:8px; flex-wrap:wrap">
          <button class="ghost-btn primary" id="importPrices">Импортировать цены</button>
          <button class="ghost-btn" id="examplePrices">Пример</button>
          <button class="ghost-btn" id="templatePrices">Скачать шаблон</button>
        </div>
        <div class="hint" style="margin-top:8px">«Скачать шаблон» даст все 97 продуктов с текущими ценами — поправьте нужные значения и вставьте обратно сюда. Данные сохраняются в этом браузере.</div>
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
    updateControls();
    haptic();
    if (state.result) runRecommend();
  });
  $('#dishSearch').addEventListener('input', (e) => {
    state.dishQuery = e.target.value;
    if (state.result) renderResults();
  });
  $('#pantryToggle').addEventListener('change', (e) => { state.include_pantry = e.target.checked; });
  $('#cookBtn').addEventListener('click', runRecommend);
  $('#resultsList').addEventListener('click', (e) => {
    const btn = e.target.closest('[data-action]');
    if (!btn) return;
    const { action, key } = btn.dataset;
    if (action === 'open') { openDish(key); return; }
    const payload = getPayload(key);
    if (action === 'copy_store') {
      copyText(storeShoppingText(payload.lines), 'Список для магазина скопирован — вставьте в приложение');
      return;
    }
    if (action === 'guide') {
      openGuide(payload.title, payload.lines);
      return;
    }
    const text = shoppingText(payload.title, payload.lines, payload.total);
    if (action === 'copy') copyText(text);
    if (action === 'share') shareText(text);
  });

  // Детальная карточка блюда
  function closeDish() { $('#dishBackdrop').hidden = true; }
  $('#closeDish').addEventListener('click', closeDish);
  $('#dishBackdrop').addEventListener('click', (e) => { if (e.target === $('#dishBackdrop')) closeDish(); });
  $('#dishBody').addEventListener('click', (e) => {
    const btn = e.target.closest('[data-dish]');
    if (!btn || !state.dishKey) return;
    const payload = getPayload(state.dishKey);
    const kind = btn.dataset.dish;
    if (kind === 'copy_store') copyText(storeShoppingText(payload.lines), 'Список для магазина скопирован');
    else if (kind === 'guide') { closeDish(); openGuide(payload.title, payload.lines); }
    else if (kind === 'copy') copyText(shoppingText(payload.title, payload.lines, payload.total));
    else if (kind === 'share') shareText(shoppingText(payload.title, payload.lines, payload.total));
  });
  // Кнопки рекламных карточек
  document.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-ad-click]');
    if (!btn) return;
    const slot = btn.dataset.adClick;
    const ad = window.PovareskaAds?.slots?.[slot];
    if (ad?.url) {
      window.PovareskaAds.onClick?.(slot, ad);
      if (tg?.openLink) tg.openLink(ad.url);
      else window.open(ad.url, '_blank', 'noopener');
    } else {
      toast('Рекламный слот готов к размещению партнёра');
    }
  });

  $('#closeGuide').addEventListener('click', closeGuide);
  $('#guideBackdrop').addEventListener('click', (e) => {
    if (e.target === $('#guideBackdrop')) closeGuide();
  });
  $('#guideBody').addEventListener('click', async (e) => {
    const g = state.guide;
    if (!g) return;
    if (e.target.id === 'guideNext') { guideAdvance(); return; }
    if (e.target.id === 'guideSkip') {
      g.index++;
      renderGuide();
      return;
    }
    if (e.target.id === 'guideRestart') {
      g.index = 0; g.done.clear(); renderGuide(); return;
    }
    if (e.target.id === 'guideCopyAll') {
      copyText(g.items.map((i) => `${i.name} — ${i.label}`).join('\n'));
      return;
    }
    if (e.target.id === 'guideSearch') {
      const item = g.items[g.index];
      if (!item) return;
      await copyText(item.name, `«${item.name}» скопирован — найдите в магазине`);
      const base = STORE_SEARCH[state.store_id] || STORE_SEARCH.pyaterochka;
      const url = base + encodeURIComponent(item.name);
      if (tg?.openLink) tg.openLink(url);
      else window.open(url, '_blank', 'noopener');
    }
  });
  tg?.BackButton?.onClick?.(() => { if (state.guide) closeGuide(); });

  // Быстрый выбор темы
  const THEMES = [
    { id: 'light', ico: '☀️', label: 'Светлая' },
    { id: 'dark', ico: '🌙', label: 'Тёмная' },
    { id: 'festive', ico: '🎄', label: 'Новогодняя' },
  ];
  function renderThemeSheet() {
    const cur = currentTheme();
    $('#themeBody').innerHTML = `<div class="theme-picker">
      ${THEMES.map((t) => `<button class="theme-btn ${t.id === cur ? 'active' : ''}" data-theme="${t.id}">
        <span class="theme-ico">${t.ico}</span><span>${t.label}</span>
      </button>`).join('')}
    </div>
    <div class="hint">В новогодней теме проводьте пальцем по снегу, а при встряхивании экран засыпает целиком.</div>
    <div class="sheet-actions"><button class="ghost-btn" id="themeStormBtn">${Icon('snow', 16)} Засыпать снегом</button></div>`;
  }
  function openThemeSheet() { $('#themeBackdrop').hidden = false; renderThemeSheet(); }
  function closeThemeSheet() { $('#themeBackdrop').hidden = true; }
  $('#themeBtn').addEventListener('click', openThemeSheet);
  $('#closeTheme').addEventListener('click', closeThemeSheet);
  $('#themeBackdrop').addEventListener('click', (e) => { if (e.target === $('#themeBackdrop')) closeThemeSheet(); });
  $('#themeBody').addEventListener('click', (e) => {
    const btn = e.target.closest('[data-theme]');
    if (btn) { setTheme(btn.dataset.theme); renderThemeSheet(); haptic(); return; }
    if (e.target.id === 'themeStormBtn') {
      if (!document.body.classList.contains('festive')) setTheme('festive');
      window.__povareskaSnow?.requestMotion?.();
      window.__povareskaSnow?.storm?.();
      closeThemeSheet();
    }
  });

  $('#searchToggle').addEventListener('click', () => {
    const input = $('#dishSearch');
    input.hidden = !input.hidden;
    if (!input.hidden) input.focus();
    else { input.value = ''; state.dishQuery = ''; if (state.result) renderResults(); }
  });

  // Плавающая нижняя навигация
  document.querySelectorAll('.nav-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.nav-btn').forEach((b) => b.classList.toggle('active', b === btn));
      const target = btn.dataset.nav;
      if (target === 'top') window.scrollTo({ top: 0, behavior: 'smooth' });
      else if (target === 'results') $('#resultsSection')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
      else openSheet();
      haptic();
    });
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
    if (e.target.id === 'examplePrices') {
      const ta = $('#priceImportText');
      if (ta) ta.value = '{\n  "magnit": {"potato": 65, "milk": 105},\n  "pyaterochka": {"potato": 69}\n}';
      return;
    }
    if (e.target.id === 'templatePrices') {
      const store = state.editStore;
      const prices = state.bootstrap.prices[store] || {};
      const payload = {};
      payload[store] = {};
      for (const p of state.bootstrap.products) payload[store][p.id] = prices[p.id];
      const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = `prices-${store}.json`;
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 2000);
      toast('Шаблон цен скачан');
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
    renderAds();
    renderThemeSheet();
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
