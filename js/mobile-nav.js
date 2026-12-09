/* 移动端吸顶分段筛选条：菜单 | 分类 | 分组 + 底部弹层。
   段数按真实层级自适应：手绘页有可点击一级画廊 → 3 段；通用页只有二级分组 → 2 段。
   点「菜单」段列出全站九大类做跨库跳转；点「分类 / 分组」段弹出对应层级列表，
   选中后仍触发 #sideNav 原按钮 click，复用 lib.js / handdraw.js 的滚动定位与高亮。
   仅 ≤760px 由 CSS 显示；页头汉堡在移动端内页由 CSS 隐藏，避免两个菜单入口。 */
(function () {
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const sideNav = $('#sideNav');
  const content = $('#content');
  if (!sideNav || !content) return; // 非类目页（如首页）直接跳过

  const CATS = window.__CATS__ || [];
  const curFile = (location.pathname.split('/').pop() || 'index.html') || 'index.html';

  let bar, sheet, scrim, bodyEl, headSmall, headBig;
  let mode = '', currentGroup = null;

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, c =>
      ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  }
  // 取按钮的纯文字（去掉编号与计数两个 span）
  function cleanLabel(btn) {
    const c = btn.cloneNode(true);
    c.querySelectorAll('.nav-no, .nav-count').forEach(x => x.remove());
    return (c.textContent || '').trim();
  }
  function catName() {
    // 优先按当前文件名从全站配置取类目名（手绘页侧栏 h2 无 .side-name，统一走这里更可靠）
    const c = CATS.find(x => x.href === curFile);
    if (c) return c.zh;
    const n = ($('.side-name') || {}).textContent;
    return (n && n.trim()) || '全部分类';
  }
  const hasLv1 = () => $$('.nav-main[data-nav]', sideNav).length > 0;

  // 当前所在的一级分组：优先取选中的二级，其次选中的一级，最后取第一个
  function currentGroupEl() {
    const onSub = $('.nav-sub button.on', sideNav);
    if (onSub) return onSub.closest('.nav-group');
    const onMain = $('.nav-main.on[data-nav]', sideNav);
    if (onMain) return onMain.closest('.nav-group');
    return $('.nav-group', sideNav);
  }

  const CARET = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>';

  // 段模板：kind = menu / lv1 / lv2
  function segTpl(kind, label, value) {
    return '<button type="button" class="mseg mseg-' + kind + '" data-mode="' + kind + '" aria-haspopup="dialog">' +
      '<span class="mseg-mid"><small>' + esc(label) + '</small><b class="mseg-val">' + esc(value) + '</b></span>' +
      '<span class="mseg-caret">' + CARET + '</span></button>';
  }

  function build() {
    if (bar) return;
    bar = document.createElement('div');
    bar.className = 'mcat-bar';
    bar.id = 'mobileCatBar';
    bar.innerHTML = segTpl('menu', '视觉库', catName()) +
      (hasLv1() ? segTpl('lv1', '分类', '—') : '') +
      segTpl('lv2', '分组', '—');
    content.insertBefore(bar, content.firstChild);

    scrim = document.createElement('div');
    scrim.className = 'mcat-scrim';
    scrim.hidden = true;
    document.body.appendChild(scrim);

    sheet = document.createElement('section');
    sheet.className = 'mcat-sheet';
    sheet.id = 'mobileCatSheet';
    sheet.setAttribute('role', 'dialog');
    sheet.setAttribute('aria-modal', 'true');
    sheet.setAttribute('aria-label', '选择分类');
    sheet.hidden = true;
    sheet.innerHTML =
      '<div class="mcat-grab"></div>' +
      '<div class="mcat-sheet-head"><div><small></small><b></b></div>' +
      '<button type="button" class="mcat-sheet-close" aria-label="关闭">' +
      '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg></button></div>' +
      '<div class="mcat-sheet-body"></div>';
    headSmall = $('.mcat-sheet-head small', sheet);
    headBig = $('.mcat-sheet-head b', sheet);
    bodyEl = $('.mcat-sheet-body', sheet);
    document.body.appendChild(sheet);

    // 点段：打开对应层级的弹层
    bar.addEventListener('click', e => {
      const seg = e.target.closest('[data-mode]');
      if (seg) open(seg.dataset.mode);
    });
    $('.mcat-sheet-close', sheet).addEventListener('click', close);
    scrim.addEventListener('click', close);
    sheet.addEventListener('click', e => {
      const a = e.target.closest('a.mcat-cat');
      if (a) { close(); return; }            // 跨库跳转交给链接默认行为
      const btn = e.target.closest('[data-goto]');
      if (!btn) return;
      e.preventDefault();
      const id = btn.dataset.goto;
      // 触发原侧栏按钮 click：复用 lib.js / handdraw.js 既有的定位 + 高亮 + 滚动锁
      const origin = sideNav.querySelector(`[data-nav="${CSS.escape(id)}"]`);
      close();
      if (origin) setTimeout(() => origin.click(), 100);
    });
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && !sheet.hidden) { e.stopPropagation(); close(); }
    });
  }

  // 按当前 mode 渲染弹层内容
  function render() {
    if (mode === 'menu') {
      headSmall.textContent = '视觉库';
      headBig.textContent = '切换到其他分类库';
      bodyEl.innerHTML = '<div class="mcat-cats">' + CATS.map(c =>
        `<a class="mcat-cat${c.href === curFile ? ' on' : ''}" href="${esc(c.href)}" style="--tint:${esc(c.tint || '')}">` +
        `<span class="mcat-cat-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">${c.icon || ''}</svg></span>` +
        `<span class="mcat-cat-txt"><b>${esc(c.zh)}</b><small>${esc(c.en || '')}</small></span></a>`
      ).join('') + '</div>';
      return;
    }

    if (mode === 'lv1') {
      headSmall.textContent = '分类 · 一级';
      headBig.textContent = '选择画廊分区';
      bodyEl.innerHTML = $$('.nav-main[data-nav]', sideNav).map(btn => {
        const no = ($('.nav-no', btn) || {}).textContent || '';
        const count = ($('.nav-count', btn) || {}).textContent || '';
        return `<button type="button" class="mcat-l1${btn.classList.contains('on') ? ' on' : ''}" data-goto="${esc(btn.dataset.nav)}">` +
          `<span class="mcat-no">${esc(no)}</span><b>${esc(cleanLabel(btn))}</b><span class="mcat-count">${esc(count)}</span></button>`;
      }).join('');
      return;
    }

    // lv2：只列当前一级分组下的二级（手绘页按画廊级联；通用页本就只有一个分组）
    headSmall.textContent = '分组 · 二级';
    headBig.textContent = '跳转到细分主题';
    currentGroup = currentGroupEl();
    const head = currentGroup && ($('.nav-main[data-nav]', currentGroup) || $('.nav-main.static', currentGroup));
    const headLabel = head ? cleanLabel(head) : '';
    const subs = currentGroup ? $$('.nav-sub button', currentGroup) : [];
    bodyEl.innerHTML =
      (headLabel ? `<div class="mcat-scope">当前分类 · <b>${esc(headLabel)}</b></div>` : '') +
      (subs.length ? '<div class="mcat-sub">' + subs.map(b =>
        `<button type="button" class="mcat-l2${b.classList.contains('on') ? ' on' : ''}${b.classList.contains('dim') ? ' dim' : ''}" data-goto="${esc(b.dataset.nav)}">` +
        `<span class="mcat-l2-name">${esc(cleanLabel(b))}</span>` +
        `<span class="mcat-count">${esc(($('.nav-count', b) || {}).textContent || '')}</span></button>`
      ).join('') + '</div>' : '<div class="mcat-empty">当前分类暂无细分分组</div>');
  }

  function open(next) {
    build();
    mode = next;
    render();
    // 段高亮
    $$('.mseg', bar).forEach(s => s.classList.toggle('on', s.dataset.mode === mode));
    sheet.hidden = false;
    scrim.hidden = false;
    document.body.classList.add('mcat-open');
    requestAnimationFrame(() => {
      const on = $('.mcat-cat.on, .mcat-l1.on, .mcat-l2.on', sheet);
      if (on) on.scrollIntoView({ block: 'center' });
    });
  }
  function close() {
    if (!sheet) return;
    sheet.hidden = true;
    scrim.hidden = true;
    document.body.classList.remove('mcat-open');
    $$('.mseg', bar).forEach(s => s.classList.remove('on'));
  }

  // 同步三段文字：菜单=库名，分类=当前一级，分组=当前二级
  function syncBar() {
    build();
    const subOn = $('.nav-sub button.on', sideNav);
    const mainOn = $('.nav-main.on[data-nav]', sideNav);
    const btn = subOn || mainOn || $('.nav-sub button', sideNav);
    const menuSeg = $('.mseg-menu .mseg-val', bar);
    if (menuSeg) menuSeg.textContent = catName();
    const l1Seg = $('.mseg-lv1 .mseg-val', bar);
    if (l1Seg) {
      let v = '全部分类';
      if (mainOn) v = cleanLabel(mainOn);
      else if (subOn) {
        const g = subOn.closest('.nav-group');
        const m = g && $('.nav-main[data-nav]', g);
        if (m) v = cleanLabel(m);
      }
      l1Seg.textContent = v;
    }
    const l2Seg = $('.mseg-lv2 .mseg-val', bar);
    if (l2Seg) l2Seg.textContent = subOn ? cleanLabel(subOn) : (btn ? '全部分组' : '—');
    bar.title = [catName(), l1Seg ? l1Seg.textContent : '', l2Seg ? l2Seg.textContent : ''].filter(Boolean).join(' / ');
  }

  // 侧栏 class 变化（lib.js / handdraw.js 的 setActive 会切 .on）→ 同步吸顶条
  const mo = new MutationObserver(() => { syncBar(); if (!sheet.hidden && mode === 'lv2') render(); });
  mo.observe(sideNav, { subtree: true, attributes: true, attributeFilter: ['class'] });
  syncBar();
})();
