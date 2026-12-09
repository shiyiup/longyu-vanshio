/* 通用类目视觉库：左侧分组菜单 + 右侧分区滚动 + 详情抽屉 + 一键复制。
   数据来自 window.__LARK__（飞书八类 + 字体），由 body.dataset.cat 决定当前类目。 */
(function () {
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));

  const catId = document.body.dataset.cat;
  const D = window.__LARK__ && window.__LARK__.cats[catId];
  const CAT = window.__CAT_BY_ID__ && window.__CAT_BY_ID__[catId];
  if (!D || !CAT) {
    document.querySelector('.content').innerHTML = '<p class="empty">数据未就绪，请先运行数据管线。</p>';
    return;
  }

  const icon = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round">${CAT.icon}</svg>`;
  // 页面 <title> 已在 HTML 里静态写好（SEO 需要），这里不再覆盖
  $('.side-icon').innerHTML = icon;
  $('.side-eyebrow').textContent = 'CATEGORY ' + CAT.no;
  $('.side-name').textContent = D.zh;
  $('.side-sub').textContent = D.en;
  $('#sideCount').textContent = `${D.items.length} 个词条 · ${D.groups.length} 个子画廊`;
  document.documentElement.style.setProperty('--tint', CAT.tint);

  const heroNo = $('#heroNo');
  if (heroNo) heroNo.textContent = 'CATEGORY ' + CAT.no + ' / ' + D.en.toUpperCase();
  const heroTitle = $('#heroTitle'); if (heroTitle) heroTitle.textContent = D.zh;
  const heroEn = $('#heroEn'); if (heroEn) heroEn.textContent = D.en;
  const heroDesc = $('#heroDesc'); if (heroDesc) heroDesc.textContent = CAT.detail || '';
  const sourceTxt = $('#sourceTxt');
  if (sourceTxt) {
    sourceTxt.textContent = D.source ||
      '本类目数据来自《即梦图片 2.1 模型 · 提示词手册》（飞书公开文档），词条与效果图示意均按原手册整理。';
  }

  // 分组词条数预计算，避免渲染时反复 filter
  const groupCount = {};
  D.items.forEach(x => { groupCount[x.group] = (groupCount[x.group] || 0) + 1; });

  // 左侧菜单
  const nav = $('#sideNav');
  nav.innerHTML = '<div class="nav-group"><div class="nav-main static">' +
    (D.groups.length > 1 ? '细分主题' : '风格词条') + '</div><div class="nav-sub">' +
    D.groups.map((g, i) => `<button data-nav="grp-${i}"><span class="nav-no">${String(i + 1).padStart(2, '0')}</span>${esc(g.name)}<span class="nav-count">${groupCount[g.id] || 0}</span></button>`).join('') +
    '</div></div>';

  // 右侧分区
  const wrap = $('#contentBlocks');
  wrap.innerHTML = D.groups.map((g, gi) => {
    const items = D.items.filter(x => x.group === g.id);
    return `<section class="gallery-sec" id="grp-${gi}">
      <div class="sec-head"><span class="sec-no">${String(gi + 1).padStart(2, '0')}</span>
        <div class="sec-title"><h2>${esc(g.name)}${g.en ? ` <em>${esc(g.en)}</em>` : ''}</h2>
          <p>${esc(g.desc || g.en || '')} · ${items.length} 个词条</p></div></div>
      <div class="grid">${items.map(card).join('')}</div>
    </section>`;
  }).join('');

  // id → 词条索引，搜索与点击都不再线性查找
  const BY_ID = new Map(D.items.map(i => [i.id, i]));
  // 搜索串预计算（名称 + 编号 + 分组 + 完整提示词）
  D.items.forEach(x => { x._ix = (x.name + ' ' + x.id + ' ' + x.group + ' ' + (x.full || '')).toLowerCase(); });

  function card(x) {
    return `<div class="card" role="button" tabindex="0" data-id="${attr(x.id)}" title="${attr(x.name)}">
      <span class="thumb-wrap"><img class="thumb" src="${attr(thumbOf(x.img))}" loading="lazy" decoding="async" alt="${attr(x.name)}"></span>
      <span class="meta"><span class="nm">${esc(x.name)}</span><span class="id">${esc(x.id)}</span></span>
    </div>`;
  }
  // 缩略图档位：assets/lark/TOKEN.webp → assets/lark/thumb/TOKEN.webp（缺失时回退原图）
  function thumbOf(img) {
    const m = /^assets\/lark\/([^/]+)\.webp$/.exec(img || '');
    return m ? 'assets/lark/thumb/' + m[1] + '.webp' : img;
  }
  function attr(s) { return String(s || '').replace(/[&<>"']/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m])); }
  function esc(s) { return attr(s); }

  // 详情抽屉
  const drawer = $('#drawer'), scrim = $('#scrim'), body = $('#drawerBody');

  // 英文提示词 / Midjourney：优先用数据自带字段，否则按中文特征串做轻量转写
  function promptsFor(x) {
    const d = x.desc || '';
    const subject = (x.sample || '').replace(/\*/g, '');
    const isSubject = /画面主体为[^，。]+。/.test(x.full || '') && !/采用.+风格/.test(x.full || '');
    // 中英对照词典（高频词），未命中则保留中文名，保证不丢失信息
    const EN = {
      '水墨画':'ink wash painting','水墨写意':'freehand ink wash','泼墨':'splash ink',
      '工笔画':'gongbi fine-brush painting','白描':'bai miao line drawing',
      '赛博朋克':'cyberpunk','蒸汽朋克':'steampunk','浮世绘':'ukiyo-e',
      '印象派':'impressionism','巴洛克':'baroque','洛可可':'rococo','极简主义':'minimalism',
      '超现实主义':'surrealism','立体主义':'cubism','波普艺术':'pop art',
      '逆光':'backlight','侧光':'sidelight','柔光':'soft light','硬光':'hard light',
      '暖光':'warm light','冷光':'cold light','晨光':'morning light','夕阳':'sunset light',
      '长焦镜头':'telephoto lens','鱼眼镜头':'fisheye lens','特写':'close-up',
      '全景镜头':'wide shot','航拍视角':'aerial view','背景虚化':'background bokeh',
      '高饱和':'high saturation','低饱和':'low saturation','高对比度':'high contrast',
      '黑白灰色系':'black white and gray','暖色调':'warm color tone','冷色调':'cool color tone',
      '3D渲染':'3D render','超真实':'hyperrealistic','照相写实主义':'photorealistic'
    };
    const nameEn = x.nameEn || EN[x.name] || x.name;
    const subjEn = EN[subject] || subject;
    const gp = window.__LARK__ && window.__CAT_BY_ID__ ? (window.__LARK__.cats[catId].groups.find(g => g.id === x.group) || {}).name : '';
    const full = x.full || '';
    const style = x.stylePrompt || (x.name + (d ? '，' + d : ''));
    const list = [];
    list.push({ k: 'zh', label: 'GPT Image 2 · 中文', text: full });
    list.push({ k: 'style', label: '风格词 · 可叠加', text: style });
    // 英文版：字体类用数据自带 promptFull 的英文转写兜底
    if (x.promptFull && x.nameEn) {
      list.push({ k: 'en', label: 'English Prompt', text: `Subject: typography design. Style: ${x.nameEn}. ${x.prompt.replace ? x.prompt.replace(x.name, '') : ''}` });
    } else {
      const en = isSubject
        ? `Subject: ${subjEn} (${x.name}). ${nameEn}, highly detailed, exquisite craftsmanship.`
        : `Subject: ${subjEn}. Style: ${nameEn}. ${nameEn} aesthetic, highly detailed, sharp focus.`;
      list.push({ k: 'en', label: 'English Prompt', text: en });
    }
    list.push({ k: 'mj', label: 'Midjourney', text: `${nameEn}, ${subjEn}, highly detailed --ar 3:4 --style raw --v 7` });
    if (d) list.push({ k: 'raw', label: '风格特征原文', text: d });
    return list;
  }
  function copyText(text, btn) {
    const done = () => {
      btn.classList.add('done'); const old = btn.textContent;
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
    try { document.execCommand('copy'); done(); } catch (e) { alert('复制失败，请手动选择文本'); }
    ta.remove();
  }
  const closeBtn = $('#close');
  let lastTrigger = null;
  // 抽屉打开时把背景区域移出无障碍树与 Tab 序列
  function setInert(on) {
    ['.shell', '.site-head', '.fav-fab', '.to-top'].forEach(sel => { const el = $(sel); if (el) el.inert = on; });
  }
  function trapTab(e) {
    const f = $$('button,[href],input,select,textarea,[tabindex]:not([tabindex="-1"])', drawer)
      .filter(el => !el.disabled && el.offsetParent !== null);
    if (!f.length) return;
    const first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  }
  function open(x, trigger) {
    const extra = x.nameEn ? `<p class="d-ref">${esc(x.nameEn)}</p>` : '';
    const gpName = (D.groups.find(g => g.id === x.group) || {}).name || '';
    const descBlock = x.desc
      ? `<div class="sect"><h3>风格说明</h3><p class="raw">${esc(x.desc)}</p></div>` : '';
    const sampleBlock = x.sample
      ? `<div class="sect"><h3>示例主体</h3><p class="raw">${esc(x.sample)}</p></div>` : '';
    const ps = promptsFor(x);
    body.innerHTML = `<img class="hero" src="${attr(x.img)}" alt="${attr(x.name)}">
      <div class="d-head"><div class="d-id">${esc(x.id)} · ${esc(gpName)}</div>
        <div class="d-name" id="dName">${esc(x.name)}</div>${extra}</div>
      ${descBlock}
      <div class="sect"><h3>一键复制</h3>
        ${ps.map(p => `<div class="prompt"><pre>${esc(p.text)}</pre>
          <button class="copy" data-k="${attr(p.k)}">${esc(p.label)}</button></div>`).join('')}
      </div>
      ${sampleBlock}`;
    body.querySelectorAll('.copy').forEach(btn => btn.onclick = () => copyText(ps.find(p => p.k === btn.dataset.k).text, btn));
    if (trigger) lastTrigger = trigger;
    drawer.hidden = false; scrim.hidden = false; drawer.scrollTop = 0;
    drawer.setAttribute('aria-labelledby', 'dName');
    setInert(true);
    if (closeBtn) closeBtn.focus({ preventScroll: true });
    if (location.hash !== '#' + x.id) history.replaceState(null, '', '#' + x.id);
  }
  function close() {
    if (drawer.hidden) return;
    drawer.hidden = true; scrim.hidden = true;
    setInert(false);
    if (lastTrigger && document.body.contains(lastTrigger)) lastTrigger.focus({ preventScroll: true });
    lastTrigger = null;
    if (location.hash) history.replaceState(null, '', location.pathname + location.search);
  }

  wrap.addEventListener('click', e => {
    const c = e.target.closest('.card');
    if (c) { const x = BY_ID.get(c.dataset.id); if (x) open(x, c); }
  });
  // 卡片改为 div[role=button]，补键盘激活
  wrap.addEventListener('keydown', e => {
    if (e.key !== 'Enter' && e.key !== ' ') return;
    const c = e.target.closest('.card');
    if (!c || e.target.closest('.fav-star')) return;
    e.preventDefault();
    const x = BY_ID.get(c.dataset.id); if (x) open(x, c);
  });
  if (closeBtn) closeBtn.onclick = close;
  scrim.onclick = close;
  document.addEventListener('keydown', e => {
    if (drawer.hidden) return;
    if (e.key === 'Escape') close();
    else if (e.key === 'Tab') trapTab(e);
  });

  // 左侧菜单点击 → 平滑滚动到分区；滚动时高亮跟随
  const content = $('#content');
  let lockUntil = 0;
  const navBtns = $$('#sideNav button[data-nav]');
  function setActive(id) { navBtns.forEach(b => b.classList.toggle('on', b.dataset.nav === id)); }
  const smooth = () => (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth');
  navBtns.forEach(b => b.onclick = () => {
    let el = document.getElementById(b.dataset.nav);
    if (!el) return;
    // 目标分区被搜索过滤掉时，先清空搜索再跳转
    if (el.hidden) {
      const input = $('#q');
      if (input && input.value) { input.value = ''; input.dispatchEvent(new Event('input', { bubbles: true })); }
      el = document.getElementById(b.dataset.nav);
      if (!el || el.hidden) return;
    }
    lockUntil = Date.now() + 800; setActive(b.dataset.nav);
    const top = el.offsetTop - 72;
    content.scrollTo({ top, behavior: smooth() });
  });
  function syncActiveOnScroll() {
    if (Date.now() < lockUntil) return;
    const secs = $$('.gallery-sec', wrap).filter(s => !s.hidden);
    if (!secs.length) return;
    const line = content.getBoundingClientRect().top + 96;
    let cur = secs[0].id;
    secs.forEach(s => { if (s.getBoundingClientRect().top <= line) cur = s.id; });
    if (cur) setActive(cur);
  }
  // scroll 事件按帧节流，避免每次滚动都强制同步布局
  let ticking = false;
  content.addEventListener('scroll', () => {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => { ticking = false; syncActiveOnScroll(); });
  }, { passive: true });
  // 初始即高亮首个分区（桌面侧栏与移动端吸顶条/弹层都依赖它）
  requestAnimationFrame(syncActiveOnScroll);
  window.addEventListener('load', syncActiveOnScroll);

  // 搜索：跨全部分区，隐藏不匹配的卡片与空分区
  const q = $('#q');
  const emptyEl = $('#empty');
  if (q) {
    q.addEventListener('input', () => {
      const kw = q.value.trim().toLowerCase();
      let visible = 0;
      $$('.card', wrap).forEach(c => {
        const x = BY_ID.get(c.dataset.id);
        const hit = !kw || !x || x._ix.includes(kw);
        c.hidden = !hit;
        if (hit) visible++;
      });
      $$('.gallery-sec', wrap).forEach(sec => {
        sec.hidden = !$$('.card:not([hidden])', sec).length;
      });
      if (emptyEl) emptyEl.hidden = visible > 0;
    });
    document.addEventListener('keydown', e => {
      if (e.key === '/' && document.activeElement !== q) { e.preventDefault(); q.focus(); }
    });
  }

  // 深链 + 分区直达
  function fromHash() {
    const h = location.hash.replace('#', '');
    if (!h) return;
    const hit = BY_ID.get(h) || D.items.find(x => x.id.toLowerCase() === h.toLowerCase());
    if (hit) open(hit, wrap.querySelector('.card[data-id="' + CSS.escape(hit.id) + '"]'));
  }
  const params = new URLSearchParams(location.search);
  const scrollTo = params.get('scroll');
  if (scrollTo) {
    const el = document.getElementById(scrollTo);
    if (el) requestAnimationFrame(() => { content.scrollTop = el.offsetTop - 72; setActive(scrollTo); });
  }
  window.addEventListener('hashchange', () => { const h = location.hash.replace('#', ''); if (h) fromHash(); else close(); });
  fromHash();
})();
