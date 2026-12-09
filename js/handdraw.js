(() => {
  const D = window.__VL__;
  const $ = (s) => document.querySelector(s);
  if (!D || !D.styles || !D.layouts || !D.colors || !D.tones) {
    const box = $('.content') || document.body;
    box.insertAdjacentHTML('afterbegin', '<p class="empty">数据加载失败，请刷新页面重试。</p>');
    return;
  }
  const THEME = '【在此替换为你的画面主题】';

  const LAYOUT_CAT = {
    'comic-storyboard': '漫画分镜', 'social-card': '社媒卡片',
    'infographic': '信息图', 'ip-character': 'IP 角色', 'ecommerce': '电商视觉'
  };
  const LAYOUT_ORDER = ['comic-storyboard', 'social-card', 'infographic', 'ip-character', 'ecommerce'];
  const useOrder = ['绘本插画', '漫画分镜', '社媒封面', '商业摄影', '海报主视觉', '品牌IP', '大屏演示', '长图信息图'];

  const state = { q: '', use: 'ALL' };
  const esc = (v) => String(v == null ? '' : v).replace(/[&<>"']/g, c =>
    ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  /* ---------- 索引 ---------- */
  const ITEMS = {};
  [['style', D.styles], ['layout', D.layouts], ['color', D.colors], ['tone', D.tones]].forEach(([type, arr]) => {
    arr.forEach(x => {
      x._type = type;
      x._ix = [x.id, x.name, x.nameZh, x.nameEn, x.ref, x.traits, x.zh, x.en,
        x.descZh, x.descEn, x.quoteZh, x.quoteEn,
        ...Object.values(x.tags || {}).flat().filter(Boolean),
        ...(x.keywords || [])].join(' ').toLowerCase();
      ITEMS[x.id] = x;
    });
  });

  const allUses = (() => {
    const c = {};
    D.styles.forEach(s => (s.tags.use || []).forEach(u => c[u] = (c[u] || 0) + 1));
    return Object.keys(c).sort((a, b) => c[b] - c[a]);
  })();

  /* ---------- 分组定义 ---------- */
  const GROUPS = [
    {
      key: 'styles', title: '风格画廊', sub: D.groups.map(g => ({
        id: 'grp-' + g.id, label: g.zh,
        count: D.styles.filter(s => s.group === g.id).length
      }))
    },
    {
      key: 'layouts', title: '图形画廊', sub: LAYOUT_ORDER.map(c => ({
        id: 'grp-' + c, label: LAYOUT_CAT[c],
        count: D.layouts.filter(l => l.cat === c).length
      }))
    },
    {
      key: 'colors', title: '色彩画廊', sub: [...new Set(D.colors.map(c => c.catZh))].map(c => ({
        id: 'grp-c-' + c, label: c,
        count: D.colors.filter(x => x.catZh === c).length
      }))
    },
    {
      key: 'tones', title: '影调画廊', sub: [...new Set(D.tones.map(t => t.catZh))].map(c => ({
        id: 'grp-t-' + c, label: c,
        count: D.tones.filter(t => t.catZh === c).length
      }))
    }
  ];

  /* ---------- 卡片 ---------- */
  // 卡片用 div[role=button]：内部还要放收藏星标（真 button），button 嵌套 button 是无效 HTML
  function styleCard(s) {
    return `<div class="card" role="button" tabindex="0" data-id="${esc(s.id)}" title="查看风格详情">
      <span class="thumb-wrap">
        <img class="thumb" src="${esc(s.img.thumb)}" alt="${esc(s.name)}" loading="lazy" decoding="async">
        ${s.review ? '<span class="flag" title="标签待复核"></span>' : ''}
      </span>
      <span class="meta"><span class="id">${esc(s.id)}</span>
        <span class="nm">${esc(s.name || s.ref)}</span>
        <span class="rf">${esc([].concat(s.tags.line, s.tags.medium).slice(0, 2).join(' · '))}</span>
      </span></div>`;
  }
  function layoutCard(l) {
    return `<div class="card card-wide" role="button" tabindex="0" data-id="${esc(l.id)}" title="查看图型模板">
      <span class="thumb-wrap tall">
        <img class="thumb" src="${esc(l.img.thumb)}" alt="${esc(l.name)}" loading="lazy" decoding="async">
      </span>
      <span class="meta"><span class="id">${esc(l.id)} · ${esc(LAYOUT_CAT[l.cat] || l.cat)}</span>
        <span class="nm">${esc(l.name)}</span>
        <span class="rf">${esc((l.keywords || []).slice(0, 3).join(' · '))}</span>
      </span></div>`;
  }
  function colorCard(c) {
    return `<div class="card color-card" role="button" tabindex="0" data-id="${esc(c.id)}" title="查看色值与提示词">
      <span class="swatch" style="background:${esc(c.hex)};color:${esc(c.textOn)}">
        <span class="swatch-name">${esc(c.nameZh)}</span>
        <span class="mono swatch-hex">${esc(c.hex)}</span>
      </span>
      <span class="ramp">${c.ramp.map(h => `<i style="background:${esc(h)}"></i>`).join('')}</span>
      <span class="meta"><span class="id">${esc(c.id)} · ${esc(c.catZh)}</span>
        <span class="nm">${esc(c.nameEn)}</span></span></div>`;
  }
  function toneCard(t) {
    return `<div class="card card-wide" role="button" tabindex="0" data-id="${esc(t.id)}" title="查看影调">
      <span class="thumb-wrap wide">
        <img class="thumb" src="${esc(t.img)}" alt="${esc(t.nameZh)}" loading="lazy" decoding="async">
      </span>
      <span class="meta"><span class="id">${esc(t.id)} · ${esc(t.catZh)}</span>
        <span class="nm">${esc(t.nameZh)} <small>${esc(t.nameEn)}</small></span></span></div>`;
  }

  function block(id, label, count, cards) {
    return `<div class="group-block" id="${esc(id)}" data-nav="${esc(id)}">
      <div class="block-head"><h3>${esc(label)}</h3><span class="mono">${count}</span></div>
      <div class="grid">${cards}</div>
    </div>`;
  }

  /* ---------- 渲染 ---------- */
  $('#sideCount').textContent = `${D.styles.length} 风格 · ${D.layouts.length} 图型 · ${D.colors.length} 色 · ${D.tones.length} 影调`;

  $('#sideNav').innerHTML = GROUPS.map((g, i) => `
    <div class="nav-group" data-group="${g.key}">
      <button class="nav-main" data-nav="sec-${g.key}"><span class="nav-no">0${i + 1}</span>${g.title}<span class="nav-count">${g.sub.reduce((a, b) => a + b.count, 0)}</span></button>
      <div class="nav-sub">${g.sub.map(s =>
        `<button data-nav="${esc(s.id)}"><span>${esc(s.label)}</span><span class="nav-count">${s.count}</span></button>`).join('')}</div>
    </div>`).join('');

  $('#stylesBlocks').innerHTML = D.groups.map(g => {
    const list = D.styles.filter(s => s.group === g.id);
    return block('grp-' + g.id, g.zh, list.length, list.map(styleCard).join(''));
  }).join('');

  $('#layoutsBlocks').innerHTML = LAYOUT_ORDER.map(c => {
    const list = D.layouts.filter(l => l.cat === c);
    return block('grp-' + c, LAYOUT_CAT[c], list.length, list.map(layoutCard).join(''));
  }).join('');

  $('#colorsBlocks').innerHTML = [...new Set(D.colors.map(c => c.catZh))].map(c => {
    const list = D.colors.filter(x => x.catZh === c);
    return block('grp-c-' + c, c, list.length, list.map(colorCard).join(''));
  }).join('');

  $('#tonesBlocks').innerHTML = [...new Set(D.tones.map(t => t.catZh))].map(c => {
    const list = D.tones.filter(t => t.catZh === c);
    return block('grp-t-' + c, c, list.length, list.map(toneCard).join(''));
  }).join('');

  $('#useBar').innerHTML = `<span class="use-label">按用途</span>` +
    ['ALL', ...useOrder.filter(u => allUses.includes(u))].map(u =>
      `<button class="use-chip ${state.use === u ? 'on' : ''}" data-use="${esc(u)}">${u === 'ALL' ? '全部' : esc(u)}</button>`).join('');

  /* ---------- 左侧导航：点击滚动 + 滚动高亮 ---------- */
  // 只取侧栏按钮：右侧 .group-block 也带 data-nav，若一并选中会让 navMap 映射到内容块，
  // 导致选中样式加不到菜单项上。
  const navBtns = [...document.querySelectorAll('#sideNav [data-nav]')];
  const navMap = Object.fromEntries(navBtns.map(b => [b.dataset.nav, b]));
  const targets = navBtns.map(b => document.getElementById(b.dataset.nav)).filter(Boolean);
  let activeId = '';
  function clearActive() { navBtns.forEach(b => b.classList.remove('on')); }
  function setActive(id) {
    if (id === activeId) return;
    clearActive();
    activeId = id;
    const btn = navMap[id];
    if (!btn) return;
    btn.classList.add('on');
    // 二级选中时，所属一级画廊同步高亮（手绘页 nav 有两级）
    const group = btn.closest('.nav-group');
    const main = group && group.querySelector('.nav-main[data-nav]');
    if (main && main !== btn) main.classList.add('on');
  }
  let navLocked = false;
  let navUnlockTimer = null;
  navBtns.forEach(b => b.onclick = () => {
    const el = document.getElementById(b.dataset.nav);
    if (!el || el.hidden) return;
    setActive(b.dataset.nav);
    // 平滑滚动期间不要让滚动监听把高亮抢回去
    navLocked = true;
    clearTimeout(navUnlockTimer);
    navUnlockTimer = setTimeout(() => { navLocked = false; }, 1800);
    el.scrollIntoView({ behavior: smooth(), block: 'start' });
  });

  const content = $('#content');
  let ticking = false;
  content.addEventListener('scrollend', () => {
    navLocked = false;
    clearTimeout(navUnlockTimer);
  });
  content.addEventListener('scroll', () => {
    if (ticking || navLocked) return;
    ticking = true;
    requestAnimationFrame(() => {
      const top = content.getBoundingClientRect().top + 96;
      let cur = targets[0];
      for (const t of targets) {
        if (t.hidden) continue;
        if (t.getBoundingClientRect().top <= top) cur = t;
      }
      if (cur) setActive(cur.id);
      ticking = false;
    });
  }, { passive: true });
  setActive('sec-styles');

  /* ---------- 搜索 / 用途筛选 ---------- */
  function match(x) {
    const q = state.q.toLowerCase().split(/\s+/).filter(Boolean);
    if (q.length && !q.every(t => x._ix.includes(t))) return false;
    if (x._type === 'style' && state.use !== 'ALL' && !(x.tags.use || []).includes(state.use)) return false;
    return true;
  }
  function applyFilter() {
    [D.styles, D.layouts, D.colors, D.tones].forEach(arr => arr.forEach(x => x._show = match(x)));
    document.querySelectorAll('.group-block').forEach(el => {
      const n = [...el.querySelectorAll('.card')].filter(c => ITEMS[c.dataset.id]._show).length;
      el.hidden = n === 0;
    });
    document.querySelectorAll('.gallery-sec').forEach(sec => {
      sec.hidden = [...sec.querySelectorAll('.group-block')].every(b => b.hidden);
    });
    navBtns.forEach(b => {
      const el = document.getElementById(b.dataset.nav);
      b.classList.toggle('dim', !!el && el.hidden);
    });
    $('#empty').hidden = ![...document.querySelectorAll('.gallery-sec')].every(s => s.hidden);
  }
  $('#q').oninput = e => { state.q = e.target.value.trim(); applyFilter(); };
  $('#useBar').onclick = e => {
    const b = e.target.closest('[data-use]');
    if (!b) return;
    state.use = b.dataset.use;
    document.querySelectorAll('.use-chip').forEach(x => x.classList.toggle('on', x === b));
    applyFilter();
  };

  /* ---------- 提示词 ---------- */
  function stylePrompts(s) {
    const t = s.traitsPos || s.traits || s.name;
    return {
      gpt2: { label: 'GPT Image 2 · 中文', text:
        `【风格】参考 ${s.ref} 的视觉语言：${s.name}。\n【风格特征】${t}\n【画面主题】${THEME}\n【约束】只提取该风格的线条笔触、媒介质感、色彩关系与构图气质；不要复刻参考图中的具体人物、场景或文字；画面内容以【画面主题】为唯一来源。` },
      gpt2en: { label: 'GPT Image 2 · English', text:
        `Style: in the visual language of ${s.ref} (${s.name}).\nStyle traits: ${t}\nSubject: ${THEME}\nConstraints: extract only the linework, medium texture, color relationships and compositional temperament of this style. Do not reuse any subject, scene or text from the reference. The subject description is the sole source of image content.` },
      mj: { label: 'Midjourney', text: `${s.ref} style, ${s.name}, ${THEME} --ar 3:4 --style raw --v 7` },
      jimeng: { label: '即梦 / 可图', text: `${s.ref}风格，${t}。画面内容：${THEME}` }
    };
  }
  function promptsFor(x) {
    if (x._type === 'style') return stylePrompts(x);
    if (x._type === 'layout') return {
      zh: { label: '图型模板 · 中文', text: x.zh },
      en: { label: 'Layout Template · English', text: x.en }
    };
    if (x._type === 'color') return {
      zh: { label: '色彩提示词 · 中文', text: `${x.promptZh}\n画面主题：${THEME}` },
      en: { label: 'Color Prompt · English', text: `${x.promptEn}\nSubject: ${THEME}` },
      hex: { label: '复制 HEX', text: x.hex }
    };
    return {
      zh: { label: '影调提示词 · 中文', text: `影调：${x.nameZh}（${x.nameEn}）。${x.descZh}。\n画面主题：${THEME}` },
      en: { label: 'Tone Prompt · English', text: `Lighting and tone: ${x.nameEn}. ${x.descEn}.\nSubject: ${THEME}` }
    };
  }

  function copyText(text, btn) {
    const done = () => {
      btn.classList.add('done');
      const old = btn.textContent;
      btn.textContent = '已复制';
      setTimeout(() => { btn.classList.remove('done'); btn.textContent = old; }, 1400);
    };
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(done).catch(() => fallback(text, done));
    } else fallback(text, done);
  }
  function fallback(text, done) {
    const ta = document.createElement('textarea');
    ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select();
    try { document.execCommand('copy'); done(); } catch (e) { if (window.__VANSHIO_TOAST__) window.__VANSHIO_TOAST__('复制失败，请手动选择文本'); }
    ta.remove();
  }

  let lastTrigger = null;
  function setInert(on) {
    ['.shell', '.site-head', '.fav-fab', '.to-top'].forEach(sel => { const el = $(sel); if (el) el.inert = on; });
  }
  function trapTab(e, drawer) {
    const f = [...drawer.querySelectorAll('button,[href],input,select,textarea,[tabindex]:not([tabindex="-1"])')]
      .filter(el => !el.disabled && el.offsetParent !== null);
    if (!f.length) return;
    const first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  }

  function open(x, trigger) {
    let hero = '', head = '', extra = '';
    if (x._type === 'style') {
      const order = ['line', 'medium', 'palette', 'density', 'figure', 'mood', 'use'];
      hero = `<img class="hero" src="${esc(x.img.card)}" alt="${esc(x.name)}">`;
      head = `<div class="d-id">${esc(x.id)} · ${esc(D.groups.find(g => g.id === x.group)?.zh || '')} · 风格画廊</div>
        <h2 class="d-name" id="dName">${esc(x.name || '未命名风格')}</h2>
        <div class="d-ref">参考来源：${esc(x.ref)}</div>
        <div class="tags">${order.flatMap(k => [].concat(x.tags[k] || []).map(v => `<span class="tag">${esc(v)}</span>`)).join('')}</div>`;
      extra = `<div class="sect"><h3>风格原文</h3><p class="raw">${esc(x.traits || '（原库未提供描述，建议直接参考图片与作者）')}</p>
        ${x.negative.length ? `<p class="neg">已剔除的负向句：${esc(x.negative.join('；'))}</p>` : ''}</div>`;
    } else if (x._type === 'layout') {
      hero = `<img class="hero" src="${esc(x.img.card)}" alt="${esc(x.name)}">`;
      head = `<div class="d-id">${esc(x.id)} · ${esc(LAYOUT_CAT[x.cat] || x.cat)} · 图形画廊</div>
        <h2 class="d-name" id="dName">${esc(x.name)}</h2><div class="d-ref">${esc(x.nameEn)}</div>
        <div class="tags">${(x.keywords || []).map(v => `<span class="tag">${esc(v)}</span>`).join('')}</div>`;
    } else if (x._type === 'color') {
      head = `<div class="d-id">${esc(x.id)} · ${esc(x.catZh)} · 色彩画廊</div>
        <h2 class="d-name" id="dName">${esc(x.nameZh)}</h2><div class="d-ref">${esc(x.nameEn)} · ${esc(x.quoteZh)} · ${esc(x.quoteEn)}</div>
        <div class="big-swatch" style="background:${esc(x.hex)};color:${esc(x.textOn)}">${esc(x.hex)}</div>
        <div class="ramp big">${x.ramp.map(h => `<i style="background:${esc(h)}" title="${esc(h)}"></i>`).join('')}</div>`;
      extra = `<div class="sect"><h3>色值</h3><p class="raw mono">HEX ${esc(x.hex)} · HSL ${esc(x.hsl.join(' / '))}<br>阶调 ${esc(x.ramp.join(' → '))}</p></div>`;
    } else {
      hero = `<img class="hero" src="${esc(x.img)}" alt="${esc(x.nameZh)}">`;
      head = `<div class="d-id">${esc(x.id)} · ${esc(x.catZh)} · 影调画廊</div>
        <h2 class="d-name" id="dName">${esc(x.nameZh)}</h2><div class="d-ref">${esc(x.nameEn)}</div>`;
      extra = `<div class="sect"><h3>影调说明</h3><p class="raw">${esc(x.descZh)}<br><span class="dim">${esc(x.descEn)}</span></p></div>`;
    }

    const ps = promptsFor(x);
    const body = $('#drawerBody');
    body.innerHTML = hero + `<div class="d-head">${head}</div>` + extra + `
      <div class="sect"><h3>一键复制</h3>
        ${Object.entries(ps).map(([k, p]) => `<div class="prompt"><pre>${esc(p.text)}</pre>
          <button class="copy" data-k="${esc(k)}">${esc(p.label)}</button></div>`).join('')}
      </div>`;
    body.querySelectorAll('.copy').forEach(btn => btn.onclick = () => copyText(ps[btn.dataset.k].text, btn));
    const drawer = $('#drawer');
    if (trigger) lastTrigger = trigger;
    drawer.hidden = false;
    $('#scrim').hidden = false;
    drawer.scrollTop = 0;
    drawer.setAttribute('aria-labelledby', 'dName');
    setInert(true);
    const cb = $('#close'); if (cb) cb.focus({ preventScroll: true });
    if (location.hash !== '#' + x.id) history.replaceState(null, '', '#' + x.id);
  }
  function close() {
    const drawer = $('#drawer');
    if (drawer.hidden) return;
    drawer.hidden = true;
    $('#scrim').hidden = true;
    setInert(false);
    if (lastTrigger && document.body.contains(lastTrigger)) lastTrigger.focus({ preventScroll: true });
    lastTrigger = null;
    // 保留 ?scroll= 等查询参数，只清掉 hash
    if (location.hash) history.replaceState(null, '', location.pathname + location.search);
  }

  const smooth = () => (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth');
  $('#content').onclick = e => {
    const card = e.target.closest('.card');
    if (card && ITEMS[card.dataset.id]) {
      open(ITEMS[card.dataset.id], card);
      return;
    }
    const chip = e.target.closest('.copy');
    if (chip) copyText(chip.closest('.prompt').querySelector('pre').textContent, chip);
  };
  // 卡片为 div[role=button]，补键盘激活
  $('#content').addEventListener('keydown', e => {
    if (e.key !== 'Enter' && e.key !== ' ') return;
    const card = e.target.closest('.card');
    if (!card || e.target.closest('.fav-star') || !ITEMS[card.dataset.id]) return;
    e.preventDefault();
    open(ITEMS[card.dataset.id], card);
  });
  $('#close').onclick = close;
  $('#scrim').onclick = close;
  document.addEventListener('keydown', e => {
    const drawer = $('#drawer');
    if (e.key === 'Escape' && !drawer.hidden) { close(); return; }
    if (e.key === 'Tab' && !drawer.hidden) { trapTab(e, drawer); return; }
    if (e.key === '/' && document.activeElement !== $('#q')) { e.preventDefault(); $('#q').focus(); }
  });

  /* ---------- 深链 ---------- */
  function fromHash() {
    const id = location.hash.replace('#', '');
    const x = ITEMS[id];
    if (!x) return false;
    applyFilter();
    const card = [...document.querySelectorAll('.card')].find(c => c.dataset.id === x.id);
    open(x, card);
    if (card) card.scrollIntoView({ behavior: 'auto', block: 'center' });
    return true;
  }
  window.addEventListener('hashchange', () => { if (!fromHash()) close(); });
  fromHash();
  applyFilter();

  // 分区直达链接：handdraw.html?scroll=sec-colors / ?scroll=grp-FE
  const jump = new URLSearchParams(location.search).get('scroll');
  if (jump) {
    const el = document.getElementById(jump);
    if (el) {
      navLocked = true;
      setActive(jump);
      el.scrollIntoView({ block: 'start' });
      setTimeout(() => { navLocked = false; }, 200);
    }
  }
})();
